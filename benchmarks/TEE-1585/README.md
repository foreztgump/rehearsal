# TEE-1585: Ollama 0.30.11 to 0.40.19

Host: fedora-cf (RTX 5090 Laptop, 24463 MB). Flags as the baseline: `--turns 20 --warmup-turns 2 --stt-reps 3 --stt gpu --turn-audio kokoro`. Stack otherwise as the baseline (livekit-server v1.10.1 pinned in a bench-only override, kokoro v0.5.0-cu128). The agent image was rebuilt from master `0af5a87` (TEE-1649 metrics). The `rehearsal-nemo-stt` image ID differs from the baseline's because another owner rebuilt the shared tag; STT P50 and WER are unchanged.

## Results (client v2v, direct LLM, per-container VRAM)

| Run | v2v P50 / P95 ms | LLM TTFT direct P50 / P95 ms | ollama VRAM MB | persona flags |
|---|---|---|---|---|
| baseline Fast (0.30.11, committed) | 1512 / 1732 | 282 / 307 | 2016 | 1 |
| 0.30.11 same-day Fast | 1552 / 1933 | 293 / 1355 | 2016 | 3 |
| 0.40.19 Fast | 1053 / 1188 | 20 / 658 | 1968 | 1 |
| 0.40.19 Fast repeat | 1072 / 1263 | 20 / 641 | 1968 | 1 |
| baseline Better (0.30.11, committed) | 1645 / 1950 | 312 / 327 | 3524 | 4 |
| 0.30.11 same-day Better | 1634 / 1857 | 302 / 322 | 3524 | 7 |
| 0.40.19 Better | 1222 / 1375 | 31 / 48 | 3602 | 8 |
| 0.40.19 Better repeat | 1248 / 1460 | 31 / 39 | 3602 | 7 |

Agent `e2e_ms` P50 (TEE-1649 fixed, every turn logged, n=20): Fast 148 and 147 ms, Better 309 and 290 ms. The same-day 0.30.11 runs read 728 and 720 ms.

## `--compare` against the committed baseline JSONs

All four runs exit 1. Each failure has a cause that is not the engine:

- Fast, LLM TTFT P95 (658 and 641 ms against 307): one turn in ten, always the 7th of the script, takes about 1.2 s. The same-day 0.30.11 Fast run has the same turn at 2163 ms (P95 1355). The in-loop agent TTFT max is 75 ms (n=12). P50 improved 14 times.
- Fast repeat, GPU memory used (+263 against +256 MB): per-container numbers are lower (kokoro 1290 against 1378, ollama 1968 against 2016); the rest is non-container use of the GPU on a shared host.
- Better, persona flagged turns (8 and 7 against 4): the same-day 0.30.11 Better run flags 7. All flags are `*emphasis*` asterisks and long replies, the baseline's own failure mode.

Against the same-day 0.30.11 runs: both Fast runs and the Better repeat pass; Better run 1 fails by one persona flag (8 against 7).

## Gate (`ollama/verify-build.sh`) on 0.40.19, one log per tier in `gate-logs/`

| Tier | Tag | Result |
|---|---|---|
| Fast | `evalengine/unbound-e2b:latest` | PASS |
| Fast stock | `gemma4:e2b` | PASS |
| Better | `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest` | PASS |
| Better stock | `gemma4:e4b` | PASS |
| Floor 1, as pinned (template grafted) | `rehearsal-floor` | PASS |
| Floor 1, raw GGUF | `hf.co/mradermacher/Huihui-Qwen3-4B-Instruct-2507-abliterated-GGUF:Q4_K_M` | FAIL by design: broken template, the reason for the graft |
| Floor 2 | `hf.co/bartowski/mlabonne_Qwen3-1.7B-abliterated-GGUF:Q4_K_M` | PASS, but see below |
| Floor 3 | `qwen3.5:2b-q4_K_M` | PASS |

`probe-*.json` re-asks the gate's reasoning-bait prompt over the agent's own path (`/v1`, `reasoning_effort: none`, `max_tokens: 256`, no temperature) and records any reasoning delta or marker: zero for every tier but Floor 2. Floor 2 prints its chain of thought into `content` with thinking off, and the gate misses it because the reasoning has not reached a marker by token 256. The same happens on 0.30.11 (`diag/old-*`), so it is not an upgrade regression.

The real `ollama/pull-and-pin.sh` (no `VERIFY_BUILD_SCRIPT` wrapper, TEE-1650 fix) exits 0 and pins all three tiers: `gate-logs/bench/pull-and-pin.err`.
