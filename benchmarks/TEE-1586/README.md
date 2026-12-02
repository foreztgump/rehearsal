# TEE-1586 final gate: merged head (Ollama 0.40.19, livekit-agents 1.9), Kokoro v0.10.0 vs v0.5.0 control

Two alternating pairs, same flags as below, files in `final/`. `--compare` against `baseline-2026-12-master/master-fast-stt-gpu.json`:

| Run | v2v P50 | v2v P95 | agent e2e P50 | direct TTS first audio P50 | direct LLM TTFT P95 | `--compare` vs baseline |
|---|---|---|---|---|---|---|
| control v0.5.0 final1 | 1027.3 | 1142.8 | 107.9 | 40.4 | 660.9 | exit 1 (LLM TTFT P95 only) |
| v0.10.0 final1 | 1075.5 | 1151.2 | 133.4 | 43.0 | 643.2 | exit 1 (LLM TTFT P95 only) |
| control v0.5.0 final2 | 1111.5 | 1233.7 | 157.2 | 39.2 | 638.1 | exit 1 (LLM TTFT P95 only) |
| v0.10.0 final2 | 1051.4 | 1131.4 | 115.7 | 36.9 | 639.3 | exit 1 (LLM TTFT P95 only) |

The one failing metric is the 10-sample direct LLM TTFT P95 (about 640 ms vs 307 ms), one cold prompt-cache turn. It is identical with Kokoro v0.5.0 and in master's own Ollama 0.40.19 runs (`benchmarks/TEE-1585/`: 641 and 658 ms), so it is not from this change. Every other row passes, including v2v P50 and P95.

The sections below are the earlier runs on the pre-merge base (Ollama 0.30.11), kept as the longer sample.

# TEE-1586 regression runs: Kokoro-FastAPI v0.10.0 vs the v0.5.0 control

Fast tier, GPU STT, 20 measured turns, 2 warmup, 3 STT reps, cached Kokoro turn audio: the baseline
flags of `benchmarks/baseline-2026-12-master.md`. Host fedora. Each run is a fresh `up.sh -d`; arms alternate.
The control is the same checkout and images with only `kokoro` swapped back to `v0.5.0-cu128`.
`warm` runs load the Ollama model with one `/api/generate` before measuring; `cold` runs do not.
Per-run md and json are in `runs/`.

| Run | v2v P50 v0.5.0 | v2v P50 v0.10.0 | v2v P95 v0.5.0 | v2v P95 v0.10.0 | v2v max v0.5.0 | v2v max v0.10.0 | agent TTS TTFB P50 v0.5.0 | agent TTS TTFB P50 v0.10.0 |
|---|---|---|---|---|---|---|---|---|
| cold1 | 1507.9 | 1571.4 | 1684.6 | 1944.0 | 1723.1 | 3216.7 | 104.3 | 111.5 |
| cold2 | 1565.0 | 1609.0 | 1767.5 | 1936.2 | 1919.9 | 3874.6 | 103.7 | 94.5 |
| cold3 | 1524.7 | 1462.5 | 1721.9 | 1558.3 | 1759.8 | 1577.6 | 83.7 | 70.4 |
| warm1 | 1499.7 | 1486.1 | 1623.0 | 2219.6 | 1689.7 | 3141.8 | 79.4 | 81.3 |
| warm2 | 1444.7 | 1461.8 | 1739.6 | 1760.2 | 1739.8 | 1836.7 | 75.8 | 63.5 |
| mean | 1508.4 | 1518.2 | 1707.3 | 1883.7 | 1766.5 | 2729.5 | 89.4 | 84.2 |

Baseline (`master-fast-stt-gpu.json`, Kokoro v0.5.0, older base): v2v P50 1512.5, P95 1732.2, direct LLM TTFT P95 306.6, agent TTS TTFB P50 79.1.

## Reading

- v2v P50 and agent TTS TTFB P50 do not separate the arms; the run-to-run spread inside one arm (v2v P50 about 1445 to 1609, TTS TTFB P50 about 64 to 119) is larger than the gap between arms.
- `--compare` against the baseline exits 1 in every run of BOTH arms. The metric that fails each time is direct LLM TTFT P95 (about 1.3 s vs 0.31 s). One turn, "Tell me something funny...", takes about 2.1 s on this checkout with Kokoro v0.5.0 too (`llm.turns` in every json), where it took 0.28 s in the baseline. It is an Ollama or base-checkout shift, not Kokoro. Not touched here.
- `--compare` control to new passes in 2 of 5 pairs. The other failures are v2v P95 (cold1 +259 ms, warm1 +597 ms) and flagged persona turns (LLM sampling). The slow turns are LLM-side stalls (agent `llm_ttft_ms` 1.9 s in cold1, 1.8 s in warm1); the soak below shows the same stall class in the control arm.

## Soak: 40 turns per run, loop only, two runs per arm

| Run | v2v P50 | v2v P95 | v2v max | turns over 2.5 s | agent TTS TTFB P50 | agent e2e P50 |
|---|---|---|---|---|---|---|
| control-1 | 1534 | 1752 | 3703 | 1 | 76.1 | 632.0 |
| control-2 | 1509 | 1740 | 3380 | 1 | 74.3 | 562.6 |
| new-1 | 1524 | 3414 | 3424 | 4 | 73.8 | 595.9 |
| new-2 | 1676 | 1875 | 3605 | 1 | 118.9 | 808.6 |

One turn at the same position in the run stalls for 2.3 to 2.8 s in all four soak runs, both arms (LLM, `llm_ttft_ms` 2.3 to 2.5 s where attributed).

The extra slow turns in new-1 are inside Ollama: its own request log shows four 2.5 to 2.7 s chat completions in new-1 against one in each of the other three soak runs, so the time is spent generating the reply, before Kokoro is asked for audio (agent TTS TTFB for those turns is 55 to 94 ms). Over all runs the stall counts still lean to the new arm, so this is not proven noise; repeat on a quiet host before trusting a P95 at n=20.

TTS first-audio A/B on identical sentences: `tts-ab.md`. TTS to STT round trip (8 sentences, mean WER 0.0 for both images): `roundtrip/`.

## Rerun

```bash
uv run --no-project --python 3.12 --with httpx==0.29.0 python3 benchmarks/TEE-1586/ab_tts.py http://127.0.0.1:18880 <label> out.json [--capture resp.json]
uv run --no-project --python 3.12 --with httpx==0.29.0 --with jiwer==4.0.0 python3 benchmarks/TEE-1586/tts_roundtrip.py http://127.0.0.1:8880 http://127.0.0.1:18000 out.json
```

`tts_roundtrip.py` uses `audioop`, so it needs Python 3.12 or older.
