"""Avatar-ON gate truth table for captioned TTS (AVTR-12). Pure stdlib, no LiveKit."""
import base64
import json
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "agent"))

import captioned_gate  # noqa: E402


def test_avatar_on_requests_timestamps():
    body = captioned_gate.captioned_request_body("hi", "af_bella", 1.0, avatar_enabled=True)
    assert body["return_timestamps"] is True
    assert body["input"] == "hi" and body["voice"] == "af_bella"


def test_avatar_off_suppresses_timestamps():
    body = captioned_gate.captioned_request_body("hi", "af_bella", 1.0, avatar_enabled=False)
    assert body["return_timestamps"] is False


def test_words_drop_empty_and_map_fields():
    raw = [
        {"word": "hello", "start_time": 0.0, "end_time": 0.4},
        {"word": "", "start_time": 0.4, "end_time": 0.5},
    ]
    words = captioned_gate.lipsync_words(raw)
    assert words == [{"w": "hello", "s": 0.0, "e": 0.4}]


def test_captured_kokoro_response_parses():
    """A real /dev/captioned_speech reply from Kokoro-FastAPI v0.10.0 (sentence "Hi there.",
    avatar on), parsed the way agent/captioned_tts.py does. Kokoro writes a streaming WAV
    header (RIFF size 0xFFFFFFFF); the emitter must still see 24 kHz mono 16-bit PCM."""
    path = os.path.join(os.path.dirname(__file__), "fixtures", "kokoro", "captioned_speech_v0.10.0.json")
    with open(path) as f:
        data = json.load(f)
    assert {"audio", "audio_format", "timestamps"} <= set(data)
    assert data["audio_format"] == "audio/wav"
    wav = base64.b64decode(data["audio"])
    assert wav[:4] == b"RIFF" and wav[8:16] == b"WAVEfmt "
    _, channels, rate, _, _, bits = struct.unpack("<HHIIHH", wav[20:36])
    assert (rate, channels, bits) == (24000, 1, 16)
    words = captioned_gate.lipsync_words(data["timestamps"])
    assert [w["w"] for w in words] == ["Hi", "there", "."]
    assert all(w["e"] >= w["s"] for w in words)


if __name__ == "__main__":
    test_avatar_on_requests_timestamps()
    test_avatar_off_suppresses_timestamps()
    test_words_drop_empty_and_map_fields()
    test_captured_kokoro_response_parses()
    print("ok: captioned gate truth table")
