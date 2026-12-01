#!/usr/bin/env python3
"""Drive the real NemoSTT stream (livekit-agents 1.9.0 base classes, no stubs) against a fake
nemo-stt websocket and check the events the framework sees.

Run with the agent's pinned deps installed, from anywhere:
  python3 -I benchmarks/TEE-1584/check_nemo_stt_stream.py

Checks: NemoSTT does not declare manual_flush (so the 1.9.0 turn-boundary flush is never sent to
it); each server `final` surfaces as exactly one FINAL_TRANSCRIPT, in order, with no repeat, no drop
and no final made from a delta; a dropped websocket is retried and later finals still arrive; the only flush the server sees
is the one end_input() queues at session close.
"""

import asyncio
import json
import sys
from pathlib import Path

import numpy as np
from aiohttp import WSMsgType, web
from livekit import rtc
from livekit.agents import DEFAULT_API_CONNECT_OPTIONS, APIConnectOptions, stt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "agent"))
from nemo_stt import NemoSTT  # noqa: E402

FINALS = ["Hello there.", "How are you today?", "Second turn, one more final."]
FRAME = 160  # 10 ms at 16 kHz


async def handler(request: web.Request) -> web.WebSocketResponse:
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    request.app["connections"] += 1
    drop_first = request.app["connections"] == 1
    bytes_in, flushes, mine = 0, 0, 0
    async for msg in ws:
        if msg.type == WSMsgType.TEXT and json.loads(msg.data).get("type") == "flush":
            flushes += 1
        elif msg.type == WSMsgType.BINARY:
            bytes_in += len(msg.data)
            sent = request.app["sent"]
            if bytes_in >= 32000 * (mine + 1) and sent < len(FINALS):  # one final per second of audio
                await ws.send_json({"type": "delta", "text": FINALS[sent][:5]})
                await ws.send_json({"type": "final", "text": FINALS[sent], "dur_ms": 100})
                request.app["sent"] += 1
                mine += 1
                if drop_first:
                    await ws.close()
                    break
    request.app["flushes"] += flushes
    return ws


async def main() -> int:
    app = web.Application()
    app["connections"], app["flushes"], app["sent"] = 0, 0, 0
    app.router.add_get("/ws", handler)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = site._server.sockets[0].getsockname()[1]  # type: ignore[union-attr]

    engine = NemoSTT(ws_url=f"ws://127.0.0.1:{port}/ws")
    assert engine.capabilities.manual_flush is False, "NemoSTT must not opt into manual_flush"
    stream = engine.stream(conn_options=APIConnectOptions(max_retry=2, retry_interval=0.1, timeout=10))
    for _ in range(500):  # 5 s of audio
        stream.push_frame(rtc.AudioFrame(np.zeros(FRAME, np.int16).tobytes(), 16000, 1, FRAME))
        await asyncio.sleep(0.005)
    await asyncio.sleep(0.5)
    stream.end_input()
    events = [ev async for ev in stream]
    await stream.aclose()
    await runner.cleanup()

    finals = [e.alternatives[0].text for e in events if e.type == stt.SpeechEventType.FINAL_TRANSCRIPT]
    print("events:", [(e.type.name, e.alternatives[0].text if e.alternatives else "") for e in events])
    print("connections:", app["connections"], "flushes seen by server:", app["flushes"])
    assert finals == FINALS, f"finals {finals!r} != {FINALS!r}"
    assert app["connections"] >= 2, "the dropped websocket was not retried"
    # end_input() itself queues one flush (session close); nothing flushes at a turn boundary.
    assert app["flushes"] == 1, f"expected only the end_input flush, saw {app['flushes']}"
    print("ok: exactly one final per server final, in order, across a reconnect")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
