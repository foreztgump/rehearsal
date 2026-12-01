#!/usr/bin/env python3
"""Silero VAD threshold sweep (TEE-1582).

Replays the repo's speech fixtures (plus deterministic quiet / noisy / noise-only
variants built from them) through Silero ONNX models, runs livekit's VAD state
machine at several activation thresholds, and prints one row per configuration:
speech onsets, segments, onset recall vs a reference, and false triggers.

Needs only numpy + onnxruntime (the agent image already ships both). The optional
`livekit-local-inference` wheel adds the `native-bundled` backend, i.e. the Rust path
livekit-plugins-silero 1.6.4 takes today when no `onnx_file_path` is given.

  python3 scripts/vad_threshold_sweep.py \
      --model v6.0=/path/v6.0.onnx --model v6.3=/path/v6.3.onnx \
      --reference native-bundled@0.6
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
        assert w.getframerate() == SR and w.getnchannels() == 1 and w.getsampwidth() == 2, path
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()


def _rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(x.astype(np.float64))))) or 1.0


def _to_i16(x: np.ndarray) -> np.ndarray:
    return np.clip(np.rint(x), -32768, 32767).astype(np.int16)


def _gap(rng: np.random.RandomState, seconds: float, level: float) -> np.ndarray:
    return rng.normal(0.0, level, int(seconds * SR))


def build_scenarios(clips: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    rng = np.random.RandomState(1582)
    names = sorted(clips)
    floor = 3.0  # int16 RMS of the room-noise floor between utterances
    gaps = [0.15, 0.30, 0.50, 0.70, 1.0]  # pause after each clip; 0.55 s splits a segment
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
    pink = np.cumsum(rng.normal(0.0, 1.0, SR * 12))  # brown-ish: low-frequency rumble
    pink -= np.convolve(pink, np.ones(SR // 4) / (SR // 4), mode="same")
    hum = np.sin(2 * np.pi * 120 * np.arange(SR * 12) / SR) * level
    clicks = np.zeros(SR * 12)
    clicks[:: SR // 3] = level * 8  # keyboard-like transients, 3 per second
    scenarios["noise-only:rumble"] = _to_i16(pink / _rms(pink) * level)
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
        assert got == ({"input", "state", "sr"}, ["output", "stateN"]), f"unexpected I/O {got}"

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
    """The Rust path livekit-plugins-silero 1.6.4 takes with the bundled model."""

    def __init__(self) -> None:
        from livekit.local_inference import VAD

        self._cls = VAD

    def probs(self, audio: np.ndarray) -> list[float]:
        vad = self._cls()
        return [
            float(vad.predict(audio[i * WINDOW : (i + 1) * WINDOW]))
            for i in range(len(audio) // WINDOW)
        ]


def segment(probs: list[float], activation: float) -> list[tuple[float, float]]:
    """livekit VADStream state machine; returns (onset, end) seconds per speech segment."""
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
    """(reference onsets matched, unmatched candidate onsets, onset delays in seconds).

    A reference onset matches the nearest candidate onset within ONSET_TOLERANCE_S; a
    positive delay means the candidate heard the speaker later than the reference did.
    """
    delays = []
    for r in ref:
        near = [g[0] - r[0] for g in got if abs(g[0] - r[0]) <= ONSET_TOLERANCE_S]
        if near:
            delays.append(min(near, key=abs))
    extra = sum(not any(abs(g[0] - r[0]) <= ONSET_TOLERANCE_S for r in ref) for g in got)
    return len(delays), extra, delays


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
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

    probs = {
        (b, s): backend.probs(audio)  # type: ignore[attr-defined]
        for b, backend in backends.items()
        for s, audio in scenarios.items()
    }
    ref_backend, _, ref_thr = args.reference.partition("@")
    ref = {s: segment(probs[(ref_backend, s)], float(ref_thr)) for s in scenarios}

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
    print(f"\nCPU per 32 ms window, 1 thread (audio replayed: {audio_s:.0f} s)")
    for b, backend in backends.items():
        t0 = time.perf_counter()
        for a in scenarios.values():
            backend.probs(a)  # type: ignore[attr-defined]
        dt = time.perf_counter() - t0
        print(f"{b:16} {1000 * dt / (audio_s / WINDOW_S):.3f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
