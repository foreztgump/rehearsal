"""Smoke check, not a benchmark: stream one fixture clip to the live GPU STT, print partials and the final."""
import asyncio
import json
import sys
import time
import wave

import websockets

URL = "ws://127.0.0.1:18000/v1/audio/stream"
CLIP = sys.argv[1]


async def main():
    with wave.open(CLIP) as w:
        pcm = w.readframes(w.getnframes())
    events = []
    async with websockets.connect(URL, max_size=None) as ws:
        await ws.send(json.dumps({"type": "config", "language": "en"}))
        while json.loads(await asyncio.wait_for(ws.recv(), 30)).get("type") != "ready":
            pass
        t0 = time.monotonic()

        async def rx():
            async for raw in ws:
                m = json.loads(raw)
                events.append((round(time.monotonic() - t0, 2), m.get("type"), m.get("text"), m.get("dur_ms")))

        task = asyncio.create_task(rx())
        step = 16000 * 100 // 1000 * 2
        for i, off in enumerate(range(0, len(pcm) + 16000 * 2, step)):
            await ws.send(pcm[off:off + step] if off < len(pcm) else bytes(step))
            await asyncio.sleep(max(0.0, t0 + (i + 1) * 0.1 - time.monotonic()))
        await asyncio.sleep(0.5)
        task.cancel()
    deltas = [e for e in events if e[1] == "delta"]
    finals = [e for e in events if e[1] == "final"]
    print(f"deltas={len(deltas)} finals={len(finals)} errors={[e for e in events if e[1] == 'error']}")
    for e in deltas[:3] + deltas[-1:]:
        print("delta", e)
    for e in finals:
        print("final", e)


asyncio.run(main())
