#!/usr/bin/env python3
"""Silero VAD threshold sweep: replay speech fixtures through ONNX models and the livekit
VAD state machine at several activation thresholds.

Needs numpy + onnxruntime. The optional `livekit-local-inference` wheel adds the
`native-bundled` backend, the native path livekit-plugins-silero 1.6.4 takes today when no
`onnx_file_path` is given.

  python3 scripts/vad_threshold_sweep.py --model v6.0=a.onnx --model v6.3=b.onnx
"""

from __future__ import annotations

import argparse
import sys
import time
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 16000
WINDOW = 512
CONTEXT = 64
WINDOW_S = WINDOW / SR
# livekit-plugins-silero 1.6.4 VAD.load defaults, which the agent keeps.
MIN_SPEECH_S = 0.05
MIN_SILENCE_S = 0.55
EXP_FILTER_ALPHA = 0.35  # legacy onnxruntime path smooths p; the native path does not.
ONSET_TOLERANCE_S = 0.5


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (SR, 1, 2):
            raise ValueError(f"expected 16 kHz mono 16-bit wav, got {path}")
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()


def _rms(x: np.ndarray) -> float:
    rms = float(np.sqrt(np.mean(np.square(x.astype(np.float64)))))
    if rms <= 0.0:
        raise ValueError("RMS is zero; cannot calibrate scenario levels")
    return rms


def _to_i16(x: np.ndarray) -> np.ndarray:
    return np.clip(np.rint(x), -32768, 32767).astype(np.int16)


def _gap(rng: np.random.RandomState, seconds: float, level: float) -> np.ndarray:
    return rng.normal(0.0, level, int(seconds * SR))


def build_scenarios(clips: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    rng = np.random.RandomState(1582)
    names = sorted(clips)
    floor = 3.0
    gaps = [0.15, 0.30, 0.50, 0.70, 1.0]
    scenarios: dict[str, np.ndarray] = {}
    for name in names:
        scenarios[f"clean:{name}"] = _to_i16(
            np.concatenate([_gap(rng, 1.0, floor), clips[name], _gap(rng, 1.0, floor)])
        )
    parts = [_gap(rng, 1.0, floor)]
    for i, name in enumerate(names):
        parts.append(clips[name].astype(np.float64))
        parts.append(_gap(rng, gaps[i % len(gaps)], floor))
    joined = np.concatenate(parts)
    scenarios["pauses:joined"] = _to_i16(joined)
    scenarios["quiet:-20dB"] = _to_i16(joined * 0.1)
    scenarios["quiet:-30dB"] = _to_i16(joined * 0.0316)
    noise = rng.normal(0.0, _rms(joined) / (10 ** (10 / 20)), joined.size)
    scenarios["noisy:SNR10dB"] = _to_i16(joined + noise)
    level = _rms(joined) / 3.0
    scenarios["noise-only:white"] = _to_i16(rng.normal(0.0, level, SR * 12))
    rumble = np.cumsum(rng.normal(0.0, 1.0, SR * 12))
    rumble -= np.convolve(rumble, np.ones(SR // 4) / (SR // 4), mode="same")
    hum = np.sin(2 * np.pi * 120 * np.arange(SR * 12) / SR) * level
    clicks = np.zeros(SR * 12)
    clicks[:: SR // 3] = level * 8
    scenarios["noise-only:rumble"] = _to_i16(rumble / _rms(rumble) * level)
    scenarios["noise-only:hum+clicks"] = _to_i16(hum + clicks + rng.normal(0.0, floor, SR * 12))
    return scenarios


class OrtBackend:
    """livekit-plugins-silero legacy path: onnxruntime + ExpFilter(0.35) on p."""

    def __init__(self, path: Path) -> None:
        import onnxruntime as ort

        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        opts.inter_op_num_threads = 1
        self.sess = ort.InferenceSession(
            str(path), providers=["CPUExecutionProvider"], sess_options=opts
        )
        got = ({i.name for i in self.sess.get_inputs()}, [o.name for o in self.sess.get_outputs()])
        if got != ({"input", "state", "sr"}, ["output", "stateN"]):
            raise ValueError(f"unexpected model I/O {got}")

    def probs(self, audio: np.ndarray) -> list[float]:
        ctx = np.zeros((1, CONTEXT), dtype=np.float32)
        state = np.zeros((2, 1, 128), dtype=np.float32)
        sr = np.array(SR, dtype=np.int64)
        out: list[float] = []
        filtered: float | None = None
        for i in range(len(audio) // WINDOW):
            x = audio[i * WINDOW : (i + 1) * WINDOW].astype(np.float32) / 32767.0
            buf = np.concatenate([ctx, x[None, :]], axis=1)
            p, state = self.sess.run(None, {"input": buf, "state": state, "sr": sr})
            ctx = buf[:, -CONTEXT:]
            raw = float(p.item())
            filtered = (
                raw
                if filtered is None
                else EXP_FILTER_ALPHA * filtered + (1 - EXP_FILTER_ALPHA) * raw
            )
            out.append(filtered)
        return out


class NativeBackend:
    """The native path livekit-plugins-silero 1.6.4 takes with the bundled model."""

    def __init__(self) -> None:
        from livekit.local_inference import VAD

        self._vad = VAD()

    def probs(self, audio: np.ndarray) -> list[float]:
        vad = self._vad
        vad.reset()
        return [
            float(vad.predict(audio[i * WINDOW : (i + 1) * WINDOW]))
            for i in range(len(audio) // WINDOW)
        ]


def segment(probs: list[float], activation: float) -> list[tuple[float, float]]:
    deactivation = max(activation - 0.15, 0.01)
    speaking, speech_acc, silence_acc = False, 0.0, 0.0
    start = 0.0
    segs: list[tuple[float, float]] = []
    for i, p in enumerate(probs):
        t = (i + 1) * WINDOW_S
        if p >= activation or (speaking and p > deactivation):
            speech_acc += WINDOW_S
            silence_acc = 0.0
            if not speaking and speech_acc >= MIN_SPEECH_S:
                speaking, start = True, t
        else:
            silence_acc += WINDOW_S
            speech_acc = 0.0
            if speaking and silence_acc >= MIN_SILENCE_S:
                speaking = False
                segs.append((start, t))
    if speaking:
        segs.append((start, len(probs) * WINDOW_S))
    return segs


def compare(
    ref: list[tuple[float, float]], got: list[tuple[float, float]]
) -> tuple[int, int, list[float]]:
    delays = []
    for r in ref:
        near = [g[0] - r[0] for g in got if abs(g[0] - r[0]) <= ONSET_TOLERANCE_S]
        if near:
            delays.append(min(near, key=abs))
    extra = sum(not any(abs(g[0] - r[0]) <= ONSET_TOLERANCE_S for r in ref) for g in got)
    return len(delays), extra, delays


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--model", action="append", default=[], metavar="NAME=PATH")
    ap.add_argument("--thresholds", type=float, nargs="+", default=[0.5, 0.55, 0.6])
    ap.add_argument("--wav-dir", type=Path, default=ROOT / "tests" / "fixtures" / "asr")
    ap.add_argument("--reference", default="native-bundled@0.6", metavar="BACKEND@THRESHOLD")
    ap.add_argument("--no-native", action="store_true")
    ap.add_argument("--per-scenario", action="store_true")
    args = ap.parse_args()

    clips = {p.stem: read_wav(p) for p in sorted(args.wav_dir.glob("*.wav"))}
    if not clips:
        sys.exit(f"no wav files in {args.wav_dir}")
    scenarios = build_scenarios(clips)

    backends: dict[str, object] = {}
    if not args.no_native:
        try:
            backends["native-bundled"] = NativeBackend()
        except ImportError:
            print("note: livekit-local-inference missing, skipping native-bundled", file=sys.stderr)
    for spec in args.model:
        name, _, path = spec.partition("=")
        backends[f"ort-{name}"] = OrtBackend(Path(path))

    ref_backend, _, ref_thr = args.reference.partition("@")
    try:
        ref_threshold = float(ref_thr)
    except ValueError:
        sys.exit(f"--reference must be BACKEND@THRESHOLD, got {args.reference!r}")
    if ref_backend not in backends:
        sys.exit(f"reference backend {ref_backend!r} not loaded; have: {sorted(backends) or 'none'}")

    probs = {
        (b, s): backend.probs(audio)
        for b, backend in backends.items()
        for s, audio in scenarios.items()
    }
    ref = {s: segment(probs[(ref_backend, s)], ref_threshold) for s in scenarios}

    speech = [s for s in scenarios if not s.startswith("noise-only")]
    print(f"reference {args.reference}: {sum(len(ref[s]) for s in speech)} segments over "
          f"{len(speech)} speech scenarios\n")
    print(f"{'backend':16} {'thr':>5} {'segs':>5} {'onsets kept':>12} {'extra':>6} "
          f"{'mean dly ms':>12} {'worst dly ms':>13} {'speech s':>9} {'noise-only segs':>16}")
    for b in backends:
        for thr in args.thresholds:
            segs = {s: segment(probs[(b, s)], thr) for s in scenarios}
            kept = extra = n_ref = 0
            delays: list[float] = []
            for s in speech:
                m, e, d = compare(ref[s], segs[s])
                kept, extra, n_ref = kept + m, extra + e, n_ref + len(ref[s])
                delays += d
            mean_d = 1000 * float(np.mean(delays)) if delays else 0.0
            worst_d = 1000 * max(delays, default=0.0)
            n_segs = sum(len(segs[s]) for s in speech)
            secs = sum(e - st for s in speech for st, e in segs[s])
            noise = sum(len(segs[s]) for s in scenarios if s.startswith("noise-only"))
            print(f"{b:16} {thr:>5} {n_segs:>5} {kept:>6}/{n_ref:<5} {extra:>6} "
                  f"{mean_d:>12.0f} {worst_d:>13.0f} {secs:>9.1f} {noise:>16}")
    if args.per_scenario:
        print("\nper-scenario segments (backend@threshold: count)")
        for s in scenarios:
            row = "  ".join(
                f"{b}@{thr}:{len(segment(probs[(b, s)], thr))}"
                for b in backends
                for thr in args.thresholds
            )
            print(f"{s:22} {row}")
    audio_s = sum(len(a) for a in scenarios.values()) / SR
    print(
        "\nCPU per 32 ms window (ort backends pinned to 1 thread, native uses its own; "
        f"audio replayed: {audio_s:.0f} s)"
    )
    for b, backend in backends.items():
        t0 = time.perf_counter()
        for a in scenarios.values():
            backend.probs(a)
        dt = time.perf_counter() - t0
        print(f"{b:16} {1000 * dt / (audio_s / WINDOW_S):.3f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
