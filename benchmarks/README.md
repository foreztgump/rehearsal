# Voice benchmark

`scripts/bench-voice.sh` measures the running stack on a GPU host and writes `<label>.json` and `<label>.md`. Every model or runtime PR reruns it unchanged and compares against the committed baseline (`baseline-2026-12-master.md`).

## Run

```bash
./up.sh -d                                     # the stack under test
scripts/bench-voice.sh --tier fast             # -> benchmarks/results/fast-stt-<gpu|cpu>.{json,md}
scripts/bench-voice.sh --tier better --label pr-12-better
scripts/bench-voice.sh --compare benchmarks/baseline-2026-12-master/master-fast-stt-gpu.json \
                                 benchmarks/results/fast-stt-gpu.json    # exit 1 if worse
scripts/bench-voice.sh --summary a.json b.json # one table over several runs
```

Needs `uv`, `docker`, `nvidia-smi` and a stack that is up with the tier's Ollama tag pulled. Options:

| Flag | Meaning |
|---|---|
| `--tier fast\|better` | LLM tier. The loop switches to it with the agent's own `model.update` RPC; the tag comes from `OLLAMA_MODEL_<TIER>` in `.env`. |
| `--stt auto\|gpu\|cpu` | STT runtime. `auto` uses `agent/placement.py`, as the agent does. |
| `--repo PATH` | Checkout the stack runs from (`.env`, compose project, git SHA). Default: this checkout. |
| `--turns N`, `--warmup-turns N` | Measured and unmeasured loop turns (the 10-line script in `turns.json` cycles). |
| `--turn-audio kokoro\|fixtures` | Speak the script with Kokoro (cached under `~/.cache/rehearsal-bench/turn-audio`, so reruns reuse the same audio), or replay `tests/fixtures/asr`. |
| `--ollama`, `--kokoro`, `--stt-url`, `--livekit-url` | Endpoints, when host ports are remapped. |
| `--skip loop stt llm tts` | Leave sections out; they are listed under "Not measured". |

## What is measured

| Section | Method |
|---|---|
| Voice-to-voice | A LiveKit participant publishes the scripted speech in real time. It times the last spoken sample to the first loud agent audio frame it receives. Includes endpointing, STT, LLM, TTS, Opus and the client jitter buffer. |
| Agent stages | `agent/metrics.py` JSON lines from `docker compose logs agent` during the measured turns. Its `e2e_ms` stops the clock at the end-of-utterance decision, so it leaves out `eou_ms`. The README's "P50 < 1.0s" is judged on the agent's own e2e; the client number is stricter. Stage fields the agent fails to attribute to a turn are absent (small `n`). |
| STT | WER over `tests/fixtures/asr` through the live STT websocket, real time, finals joined (what the agent runs), and over a whole-file POST. Normalisation from `scripts/stt-wer.py`. |
| LLM | TTFT over the 10-turn script with the agent's system prompt and request options (`/v1`, `reasoning_effort: none`, `max_tokens: 256`). |
| TTS | The agent's `/dev/captioned_speech` request for reply-sized sentences; non-streaming, so first audio is the whole request. |
| VRAM | `nvidia-smi` compute apps mapped to compose services, peak sampled each second during the loop, plus Ollama `/api/ps`. |
| Leaks, persona | Reasoning markers (`ollama/verify-build.sh` list plus template tokens) in every reply, and mechanical in-persona flags (markdown, emoji, spelled laughter, AI disclaimer, too long) with the full 10-turn transcript. Read the transcript; the flags only catch the obvious breaks. |

`--compare` tolerances: latency +10% and +25 ms, WER +0.01, GPU memory +256 MB, leaks and flagged persona turns no more than the base. Compare runs with the same `--tier`, `--stt` and `--turn-audio`.

A section that cannot run is recorded under `not_measured` with its error. A number is never filled in.
