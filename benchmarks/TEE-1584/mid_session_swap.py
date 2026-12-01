#!/usr/bin/env python3
"""AC2: one live session, a spoken turn on Fast, the picker's `model.update` RPC to Better, a
second spoken turn. Prints, per turn, what the browser would get over `lk.transcription` text
streams (the user's final and the agent's reply) and which model Ollama has resident.

Reuses the bench harness's mic, token and text-stream handling. Run through its uv wrapper
deps (see scripts/bench-voice.sh), from the repo root of a running stack:

  uv run --no-project --python 3.12 --with livekit==1.3.0 --with livekit-api==2.0.1 \
    --with websockets==17.4 --with httpx==0.29.0 --with jiwer==4.0.0 --with numpy==2.5.5 \
    python3 benchmarks/TEE-1584/mid_session_swap.py --ollama http://127.0.0.1:21434
"""

import argparse
import asyncio
import importlib.util
import json
import time
import urllib.request
import uuid
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("bench_voice", ROOT / "scripts" / "bench-voice.py")
bench = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bench)


def ollama_resident(base: str) -> list[str]:
    with urllib.request.urlopen(f"{base}/api/ps", timeout=10) as r:
        return [m["name"] for m in json.load(r).get("models", [])]


async def main() -> int:
    from livekit import api, rtc

    ap = argparse.ArgumentParser()
    ap.add_argument("--livekit-url", default="ws://127.0.0.1:7880")
    ap.add_argument("--ollama", default="http://127.0.0.1:11434")
    ap.add_argument("--audio-cache", default="~/.cache/rehearsal-bench/turn-audio")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()

    env = bench.load_env(ROOT / ".env")
    key, secret = env.get("LIVEKIT_API_KEY", "devkey"), env.get("LIVEKIT_API_SECRET", "")
    turns = json.loads((ROOT / "benchmarks" / "turns.json").read_text())
    clips = await bench.build_turn_audio(
        argparse.Namespace(turn_audio="kokoro", audio_cache=args.audio_cache, speaker_voice="am_adam",
                           kokoro="http://127.0.0.1:8880"), turns)

    token = (api.AccessToken(key, secret).with_identity(f"user-swap-{uuid.uuid4().hex[:6]}")
             .with_grants(api.VideoGrants(room_join=True, room=f"swap-{uuid.uuid4()}", can_publish=True,
                                          can_subscribe=True)).to_jwt())
    room = rtc.Room()
    states: list[str] = []
    streams: list[dict] = []
    my_track: dict[str, str] = {}

    @room.on("participant_attributes_changed")
    def _attrs(changed, p):
        if p.kind == rtc.ParticipantKind.PARTICIPANT_KIND_AGENT and "lk.agent.state" in changed:
            states.append(changed["lk.agent.state"])

    async def read_text(reader):
        text = await reader.read_all()
        attrs = reader.info.attributes or {}
        streams.append({"t": time.monotonic(), "text": text,
                        "who": "user" if attrs.get("lk.transcribed_track_id") == my_track.get("sid") else "agent",
                        "final": attrs.get("lk.transcription_final") == "true"})

    pending: list[asyncio.Task] = []
    room.register_text_stream_handler(
        "lk.transcription", lambda reader, identity: pending.append(asyncio.create_task(read_text(reader))))
    await room.connect(args.livekit_url, token)
    source = rtc.AudioSource(bench.STT_RATE, 1, queue_size_ms=200)
    pub = await room.local_participant.publish_track(
        rtc.LocalAudioTrack.create_audio_track("swap-mic", source),
        rtc.TrackPublishOptions(source=rtc.TrackSource.SOURCE_MICROPHONE))
    my_track["sid"] = pub.sid
    mic = bench.Mic(source, rtc)
    mic_task = asyncio.create_task(mic.run())

    async def wait_listening(timeout=90):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if states and states[-1] == "listening":
                return True
            await asyncio.sleep(0.2)
        return False

    async def turn(label: str, clip: np.ndarray, said: str) -> dict:
        mark = len(streams)
        await asyncio.sleep(1.0)
        assert await wait_listening(), f"{label}: agent not listening"
        await mic.say(clip)
        end = time.monotonic() + 60
        while time.monotonic() < end and "speaking" not in states[-8:]:
            await asyncio.sleep(0.2)
        assert await wait_listening(), f"{label}: agent never finished replying"
        await asyncio.sleep(1.5)
        await asyncio.gather(*pending)
        new = streams[mark:]
        return {"turn": label, "said": said,
                "heard_final": [s["text"] for s in new if s["who"] == "user" and s["final"]],
                "agent_reply": " ".join(s["text"] for s in new if s["who"] == "agent" and s["text"]).strip(),
                "resident_model": ollama_resident(args.ollama)}

    out: dict = {"turns": []}
    try:
        end = time.monotonic() + 120
        agent = None
        while agent is None and time.monotonic() < end:
            agent = next((p for p in room.remote_participants.values()
                          if p.kind == rtc.ParticipantKind.PARTICIPANT_KIND_AGENT), None)
            await asyncio.sleep(0.5)
        assert agent is not None, "no agent joined"
        if "lk.agent.state" in agent.attributes:
            states.append(agent.attributes["lk.agent.state"])
        assert await wait_listening(120), "agent never listened after the greeting"
        for choice, i in (("fast", 0), ("better", 1)):
            rpc = await room.local_participant.perform_rpc(
                destination_identity=agent.identity, method="model.update",
                payload=json.dumps({"choice": choice}), response_timeout=15)
            out["turns"].append({"rpc": f"model.update({choice})", "reply": rpc})
            out["turns"].append(await turn(f"{choice} turn", clips[i][0], clips[i][1]))
    finally:
        mic.stop = True
        await asyncio.gather(mic_task, return_exceptions=True)
        await room.disconnect()
    text = json.dumps(out, indent=2)
    print(text)
    if args.out:
        args.out.write_text(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
