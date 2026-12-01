#!/usr/bin/env python3
"""Kokoro /dev/captioned_speech A/B probe (TEE-1586): shape check plus first-audio timing.

Sends the agent's own request body (agent/captioned_gate.py) for a fixed sentence list, so two
Kokoro images are timed on identical input. Run once per image, then compare the JSON files.

  uv run --no-project --python 3.12 --with httpx==0.29.0 \
    python3 benchmarks/TEE-1586/ab_tts.py http://127.0.0.1:18880 v0.10.0-gpu out.json [--capture resp.json]
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import statistics
import sys
import time
import struct
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "agent"))
from captioned_gate import captioned_request_body, lipsync_words  # noqa: E402
from persona import DEFAULT_PERSONA  # noqa: E402

SENTENCES = [
    "That makes sense.",
    "Tell me more about that.",
    "I hear you, and that sounds really frustrating.",
    "Let's try that one more time, a little slower.",
    "What do you think the interviewer was really asking you there?",
    "Good start, but your answer ran long, so try opening with the result.",
    "Take a breath, then walk me through the situation and what you personally decided to do.",
    "You said you led the project, so tell me about the hardest disagreement on the team and how it ended.",
]
CAPTURE_TEXT = "Hi there."


def pct(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, round(q * (len(xs) - 1)))]


def check_shape(data: dict, text: str) -> dict:
    """Parse a captioned response the way agent/captioned_tts.py does, plus WAV sanity."""
    assert set(data) >= {"audio", "timestamps"}, f"keys: {sorted(data)}"
    audio = base64.b64decode(data["audio"])
    # Kokoro writes a streaming WAV header (RIFF and data sizes 0xFFFFFFFF), which `wave` cannot
    # size, so read the format chunk and take the length from the bytes.
    assert audio[:4] == b"RIFF" and audio[8:12] == b"WAVE" and audio[12:16] == b"fmt "
    _, ch, rate, _, _, bits = struct.unpack("<HHIIHH", audio[20:36])
    width = bits // 8
    start = audio.index(b"data") + 8
    frames = (len(audio) - start) // (width * ch)
    assert (rate, ch, width) == (24000, 1, 2), f"wav fmt {rate} Hz {ch} ch {width} B"
    words = lipsync_words(data["timestamps"])
    assert words, "no timestamps"
    dur = frames / rate
    spoken = re.findall(r"[A-Za-z']+", text)
    assert all(w["e"] >= w["s"] for w in words) and words[-1]["e"] <= dur + 0.25
    return {"keys": sorted(data), "audio_format": data.get("audio_format"), "wav_rate": rate,
            "wav_channels": ch, "wav_bytes": len(audio), "audio_s": round(dur, 3),
            "words": [w["w"] for w in words], "spoken_words": len(spoken), "last_end_s": words[-1]["e"],
            "timestamp_keys": sorted(data["timestamps"][0])}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("label")
    ap.add_argument("out")
    ap.add_argument("--reps", type=int, default=15)
    ap.add_argument("--capture", help="write the raw avatar-on response for a short sentence here")
    a = ap.parse_args()
    voice = DEFAULT_PERSONA.voice_id
    hdr = {"x-raw-response": "stream"}
    rep: dict = {"label": a.label, "voice": voice, "reps": a.reps, "avatar_off": {}, "avatar_on": {}}
    with httpx.Client(timeout=120) as c:
        voices = [v["id"] for v in c.get(f"{a.base}/v1/audio/voices").json()["voices"]]
        used = ["af_bella", "af_heart", "af_kore", "af_nicole", "af_sarah", "am_adam", "am_fenrir",
                "am_michael", "am_puck", "bf_alice", "bf_emma", "bm_daniel", "bm_george"]
        rep["voices_total"] = len(voices)
        rep["voices_missing"] = [v for v in used if v not in voices]
        for avatar, key in ((False, "avatar_off"), (True, "avatar_on")):
            post = lambda t: c.post(f"{a.base}/dev/captioned_speech", headers=hdr,  # noqa: E731
                                    json=captioned_request_body(t, voice, 1.0, avatar_enabled=avatar))
            for _ in range(3):  # warm-up: model and phonemizer caches
                post("Warm up.").raise_for_status()
            allms: list[float] = []
            for text in SENTENCES:
                ms = []
                for _ in range(a.reps):
                    t0 = time.perf_counter()
                    r = post(text)
                    ms.append((time.perf_counter() - t0) * 1000.0)
                    r.raise_for_status()
                data = r.json()
                if avatar:
                    rep["avatar_on"].setdefault("shape", {})[text] = check_shape(data, text)
                else:
                    assert data["audio"] and (data.get("timestamps") in (None, [])), "avatar-off shape"
                    rep[key].setdefault("content_type", r.headers.get("content-type"))
                rep[key].setdefault("per_sentence", {})[text] = {
                    "chars": len(text), "p50": round(statistics.median(ms), 1), "p95": round(pct(ms, 0.95), 1)}
                allms += ms
            rep[key]["p50"], rep[key]["p95"], rep[key]["n"] = (
                round(statistics.median(allms), 1), round(pct(allms, 0.95), 1), len(allms))
        if a.capture:
            r = c.post(f"{a.base}/dev/captioned_speech", headers=hdr,
                       json=captioned_request_body(CAPTURE_TEXT, voice, 1.0, avatar_enabled=True))
            r.raise_for_status()
            Path(a.capture).write_text(json.dumps(r.json(), indent=1))
            rep["capture"] = check_shape(r.json(), CAPTURE_TEXT)
    Path(a.out).write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: rep[k] for k in ("label", "voices_total", "voices_missing")}),
          "off", rep["avatar_off"]["p50"], rep["avatar_off"]["p95"], "on", rep["avatar_on"]["p50"], rep["avatar_on"]["p95"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
