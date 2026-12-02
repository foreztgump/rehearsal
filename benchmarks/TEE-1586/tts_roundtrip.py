#!/usr/bin/env python3
"""Speak the A/B sentences through Kokoro /dev/captioned_speech, then transcribe the audio with the
stack's own STT (whole-file POST) and report word error rate against the sentence. A TTS that
returns the right shape but garbled speech fails here.

  uv run --no-project --python 3.12 --with httpx==0.29.0 --with jiwer==4.0.0 \
    python3 benchmarks/TEE-1586/tts_roundtrip.py http://127.0.0.1:8880 http://127.0.0.1:18000 out.json
"""
from __future__ import annotations

import audioop  # noqa: deprecated, removed in 3.13; the bench runs 3.12
import base64
import json
import re
import struct
import sys
from pathlib import Path

import httpx
import jiwer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ab_tts import SENTENCES  # noqa: E402  (also puts agent/ on sys.path)
from captioned_gate import captioned_request_body  # noqa: E402
from persona import DEFAULT_PERSONA  # noqa: E402


def stt_wav(audio: bytes) -> bytes:
    """Kokoro's 24 kHz streaming-header WAV as the 16 kHz mono WAV the STT accepts."""
    pcm = audio[audio.index(b"data") + 8:]
    pcm, _ = audioop.ratecv(pcm, 2, 1, 24000, 16000, None)
    return (b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 16000, 32000, 2, 16)
            + b"data" + struct.pack("<I", len(pcm)) + pcm)


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9' ]", "", text.lower()).strip()


def main(kokoro: str, stt: str, out: str) -> None:
    rows = []
    with httpx.Client(timeout=120) as c:
        for text in SENTENCES:
            r = c.post(f"{kokoro}/dev/captioned_speech", headers={"x-raw-response": "stream"},
                       json=captioned_request_body(text, DEFAULT_PERSONA.voice_id, 1.0, avatar_enabled=False))
            r.raise_for_status()
            wav = stt_wav(base64.b64decode(r.json()["audio"]))
            t = c.post(f"{stt}/v1/audio/transcriptions", files={"file": ("tts.wav", wav, "audio/wav")},
                       data={"model": "stt"})
            t.raise_for_status()
            heard = t.json().get("text", "")
            rows.append({"said": text, "heard": heard, "wer": round(jiwer.wer(norm(text), norm(heard)), 3)})
    report = {"mean_wer": round(sum(x["wer"] for x in rows) / len(rows), 4), "rows": rows}
    Path(out).write_text(json.dumps(report, indent=1))
    print("round-trip mean WER", report["mean_wer"], [x["wer"] for x in rows])


if __name__ == "__main__":
    main(*sys.argv[1:4])
