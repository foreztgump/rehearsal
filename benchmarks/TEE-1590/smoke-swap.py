"""Release smoke, not a benchmark: one spoken turn on Fast, switch to Better mid-session, one more turn.

Reuses the client loop of scripts/bench-voice.py. Run through its uv pins:

    uv run --no-project --python 3.12 --with livekit==1.3.0 --with livekit-api==2.0.1 \
      --with websockets==17.4 --with httpx==0.29.0 --with jiwer==4.0.0 --with numpy==2.5.5 \
      python3 benchmarks/TEE-1590/smoke-swap.py --repo . --tier fast \
      --skip stt llm tts --label smoke --out <dir> [endpoint flags]
"""
import importlib.util
import json
import sys
from pathlib import Path

from livekit import rtc

REPO = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("bench_voice", REPO / "scripts" / "bench-voice.py")
bv = importlib.util.module_from_spec(spec)
sys.modules["bench_voice"] = bv
spec.loader.exec_module(bv)

rooms: list = []
_room_init = rtc.Room.__init__
_say = bv.Mic.say
turns_spoken = 0
swap_failed = False


def _track_room(self, *a, **k):
    _room_init(self, *a, **k)
    rooms.append(self)


async def say_with_swap(self, pcm):
    global turns_spoken, swap_failed
    turns_spoken += 1
    if turns_spoken == 2:
        room = rooms[-1]
        swap_failed = True
        agent = next(p for p in room.remote_participants.values()
                     if p.kind == rtc.ParticipantKind.PARTICIPANT_KIND_AGENT)
        reply = await room.local_participant.perform_rpc(
            destination_identity=agent.identity, method="model.update",
            payload=json.dumps({"choice": "better"}), response_timeout=15)
        if reply != "applied":
            raise RuntimeError(f"model.update(better) returned {reply!r}")
        swap_failed = False
        print("[smoke] model.update better -> applied", flush=True)
    return await _say(self, pcm)


rtc.Room.__init__ = _track_room
bv.Mic.say = say_with_swap

if __name__ == "__main__":
    # The swap is keyed to spoken turns, so the turn counts are fixed here (argparse keeps the last value).
    # bench-voice's section() swallows the loop exception and exits 0, so surface a failed swap here.
    rc = bv.main(sys.argv[1:] + ["--warmup-turns", "0", "--turns", "2"])
    sys.exit(1 if swap_failed or turns_spoken < 2 else rc)
