#!/usr/bin/env python3
"""Compare speech-onset timing of the VAD backends the agent could run on livekit-agents 1.9.0.

Replays real turns (the cached bench turn audio plus the LibriSpeech ASR fixtures) through each
backend's own `stream()` and reads the START_OF_SPEECH events, so the segmentation state machine
is the framework's, not a re-implementation. Audio is fed as fast as possible and an onset is the
audio position of the event (`samples_index`), so the numbers are model/state-machine timing, not
wall-clock. Per-window inference cost is timed separately.

  native            livekit.agents.inference.VAD(model="silero")  (livekit-local-inference)
  plugin            livekit.plugins.silero.VAD.load()             (onnxruntime, bundled model)
  plugin+<name>     the same plugin with onnx_file_path=<name>.onnx   (--onnx NAME=PATH)

Reference onset: first 32 ms window of the clean clip whose RMS passes 10% of the clip's
95th-percentile window RMS. A turn is "missed" when no START_OF_SPEECH lands within
[-0.3 s, +1.0 s] of it.

  python3 scripts/vad_onset_compare.py --audio-cache ~/.cache/rehearsal-bench/turn-audio \
      --onnx v6.3=silero_vad_v6.3.onnx --json out.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import time
import wave
from pathlib import Path

import numpy as np
from livekit import rtc
from livekit.agents import inference
from livekit.agents.vad import VADEventType
from livekit.plugins import silero

ROOT = Path(__file__).resolve().parents[1]
SR = 16000
FRAME = 160  # 10 ms
THRESHOLD = 0.6  # agent/main.py VAD_ACTIVATION_THRESHOLD
MIN_SILENCE_S = 0.55  # the plugin default the agent has always run with
WIN = 512


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (SR, 1, 2), path
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()


def load_clips(audio_cache: Path, asr_dir: Path) -> dict[str, np.ndarray]:
    clips = {f"turn:{p.stem}": np.load(p).astype(np.int16) for p in sorted(audio_cache.glob("*.npy"))}
    clips |= {f"asr:{p.stem}": read_wav(p) for p in sorted(asr_dir.glob("*.wav"))}
    return clips


def _i16(x: np.ndarray) -> np.ndarray:
    return np.clip(np.rint(x), -32768, 32767).astype(np.int16)


def reference_onset(clip: np.ndarray) -> float:
    n = len(clip) // WIN
    rms = np.sqrt(np.mean(clip[: n * WIN].reshape(n, WIN).astype(np.float64) ** 2, axis=1))
    return float(np.argmax(rms > 0.1 * np.percentile(rms, 95))) * WIN / SR


def scenarios(clips: dict[str, np.ndarray]) -> dict[str, tuple[np.ndarray, float | None]]:
    rng = np.random.RandomState(1584)
    lead, tail = int(1.0 * SR), int(1.5 * SR)
    out: dict[str, tuple[np.ndarray, float | None]] = {}
    for name, clip in clips.items():
        ref = reference_onset(clip) + lead / SR
        rms = float(np.sqrt(np.mean(clip.astype(np.float64) ** 2)))
        for tag, gain, snr_db in (("clean", 1.0, None), ("-20dB", 0.1, None), ("-30dB", 0.0316, None), ("snr10", 1.0, 10)):
            sig = clip.astype(np.float64) * gain
            floor = 3.0 if snr_db is None else rms / 10 ** (snr_db / 20)
            noise = lambda n: rng.normal(0.0, floor, n)  # noqa: E731
            out[f"{tag}|{name}"] = (_i16(np.concatenate([noise(lead), sig + (noise(len(sig)) if snr_db else 0), noise(tail)])), ref)
    for tag, level in (("white", 600.0), ("white-low", 150.0)):
        out[f"noise-only|{tag}"] = (_i16(rng.normal(0.0, level, SR * 12)), None)
    return out


async def starts(vad, audio: np.ndarray) -> list[float]:
    stream = vad.stream()
    for i in range(0, len(audio) - FRAME + 1, FRAME):
        stream.push_frame(rtc.AudioFrame(audio[i : i + FRAME].tobytes(), SR, 1, FRAME))
    stream.end_input()
    found = []
    async for ev in stream:
        if ev.type == VADEventType.START_OF_SPEECH:
            found.append(ev.samples_index / SR)
    await stream.aclose()
    return found


async def evaluate(name: str, vad, scen) -> dict:
    rows = {}
    t0 = time.perf_counter()
    for key, (audio, ref) in scen.items():
        rows[key] = await starts(vad, audio)
    secs = sum(len(a) for a, _ in scen.values()) / SR
    cost = 1000 * (time.perf_counter() - t0) / (secs * SR / WIN)
    return {"name": name, "starts": rows, "ms_per_window": round(cost, 3)}


def summarise(res: dict, scen, native: dict | None) -> dict:
    delays: dict[str, list[float]] = {}
    missed: dict[str, int] = {}
    total: dict[str, int] = {}
    extra = 0
    noise_only = 0
    vs_native: list[float] = []
    for key, found in res["starts"].items():
        group, _, _ = key.partition("|")
        ref = scen[key][1]
        if ref is None:
            noise_only += len(found)
            continue
        total[group] = total.get(group, 0) + 1
        near = [t for t in found if -0.3 <= t - ref <= 1.0]
        extra += len(found) - len(near)
        if near:
            delays.setdefault(group, []).append(near[0] - ref)
            if native and native["starts"][key]:
                n_near = [t for t in native["starts"][key] if -0.3 <= t - ref <= 1.0]
                if n_near:
                    vs_native.append(near[0] - n_near[0])
        else:
            missed[group] = missed.get(group, 0) + 1
    out = {"ms_per_window": res["ms_per_window"], "extra_starts": extra,
           "starts_in_noise_only": noise_only, "groups": {}}
    for g, n in total.items():
        d = np.array(delays.get(g, [0.0])) * 1000
        out["groups"][g] = {"turns": n, "missed": missed.get(g, 0), "onset_after_ref_p50_ms": round(float(np.percentile(d, 50))),
                            "p95_ms": round(float(np.percentile(d, 95)))}
    if vs_native:
        v = np.array(vs_native) * 1000
        out["vs_native_ms"] = {"mean": round(float(v.mean()), 1), "p50": round(float(np.percentile(v, 50)), 1),
                               "p95": round(float(np.percentile(v, 95)), 1), "n": len(v)}
    return out


async def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--audio-cache", type=Path, required=True)
    ap.add_argument("--asr-dir", type=Path, default=ROOT / "tests" / "fixtures" / "asr")
    ap.add_argument("--onnx", action="append", default=[], metavar="NAME=PATH")
    ap.add_argument("--thresholds", type=float, nargs="+", default=[THRESHOLD])
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()

    clips = load_clips(args.audio_cache.expanduser(), args.asr_dir)
    scen = scenarios(clips)
    print(f"{len(clips)} real turns ({sum(k.startswith('turn:') for k in clips)} bench, "
          f"{sum(k.startswith('asr:') for k in clips)} LibriSpeech) -> {len(scen)} scenarios")
    report: dict[str, dict] = {}
    for thr in args.thresholds:
        backends = {
            "native": inference.VAD(model="silero", activation_threshold=thr, min_silence_duration=MIN_SILENCE_S),
            "plugin": silero.VAD.load(activation_threshold=thr),
        }
        for spec in args.onnx:
            n, _, p = spec.partition("=")
            backends[f"plugin+{n}"] = silero.VAD.load(onnx_file_path=p, activation_threshold=thr)
        results = {n: await evaluate(n, v, scen) for n, v in backends.items()}
        for n, r in results.items():
            report[f"{n}@{thr}"] = summarise(r, scen, None if n == "native" else results["native"])
    for k, s in report.items():
        print(f"\n{k}: {s['ms_per_window']} ms/window, extra starts (after in-turn pauses) {s['extra_starts']}, "
              f"starts in noise-only {s['starts_in_noise_only']}, vs native {s.get('vs_native_ms', '-')}")
        for g, v in s["groups"].items():
            print(f"  {g:7} turns {v['turns']:3} missed {v['missed']:2} onset after ref p50 {v['onset_after_ref_p50_ms']:4} ms "
                  f"p95 {v['p95_ms']:4} ms")
    if args.json:
        args.json.write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
