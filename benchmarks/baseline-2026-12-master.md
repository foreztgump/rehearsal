# Baseline: master before the 0.5.0 upgrade

Every later model or runtime PR reruns `scripts/bench-voice.sh` with the same flags and runs `--compare` against these files. How it works: [README.md](README.md). Per-run reports with transcripts: [baseline-2026-12-master/](baseline-2026-12-master/).

## Result

Voice-to-voice P50 is 1.44 to 1.64 s on this host, over the README's 1.0 s target (measured at the client, 20 turns per run). The end-of-utterance wait is the largest piece.

| Metric | Fast | Fast (repeat) | Better | Fast, ASR fixture audio (5 turns) |
|---|---|---|---|---|
| Voice-to-voice P50 / P95 ms | 1512 / 1732 | 1445 / 1693 | 1645 / 1950 | 1123 / 1310 |
| LLM TTFT direct, P50 / P95 ms | 282 / 307 | 278 / 303 | 312 / 327 | 273 / 288 |
| LLM TTFT in the loop (agent log), P50 ms | 476 | 403 | 588 | 341 |
| TTS first audio direct, P50 ms | 61 | 48 | 37 | 28 |
| STT end of speech to final, P50 ms | 126 | 133 | 133 | 126 |
| STT WER, streamed / whole file | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 |
| GPU memory resident / peak MB (of 24463) | 6859 / 7119 | 6859 / 7119 | 8639 / 8967 | 6859 / 7388 |
| Reasoning leaks in replies | 0 | 0 | 0 | 0 |
| Persona flags (of 10 turns) | 1 | 0 | 4 | 0 |

Resident VRAM per container, Fast: kokoro 1378, nemo-stt 3036, ollama 2016 MB. Better: ollama 3524 MB, others unchanged. Run-to-run spread of the two Fast runs is 5% on v2v P50, so the `--compare` tolerance (10% + 25 ms) holds.

Where the v2v time goes (measured, Fast): speech end to the agent's `thinking` state 842 ms (about 690 ms end-of-utterance decision plus about 130 ms STT final), then about 670 ms from `thinking` to the first audio frame at the client (LLM TTFT 280 to 475 ms, TTS about 60 ms, Opus and jitter buffer the rest, inferred). The endpointing wait alone uses 69% of the 1.0 s target. The agent's own `e2e_ms` stops the clock after that wait: it read P50 480 ms over 55 turns from the early sessions (below).

## Persona and leak checks

- Leaks: 0 reasoning markers in 32 replies per Fast or Better run (10 direct plus 22 in the loop, warm-ups included), 17 in the fixtures run. `ollama/verify-build.sh` passed for both tags at install.
- Fast: the reply to "who are you" in one of two runs was "I'm Gemma 4, developed by Google DeepMind ... a large language model", a break from the Voice Fluency Coach persona. The other run stayed in role. Replies are otherwise short and spoken.
- Better: 4 of 10 turns flagged, all for `*emphasis*` asterisks, and it often answers in several paragraphs, against the persona's "no markdown, a sentence or two" rule. It declined the bulleted list correctly. Read the transcripts in `baseline-2026-12-master/master-better-stt-gpu.md`.

## What was run

| | |
|---|---|
| Host | fedora-cf: RTX 5090 Laptop, 24463 MB, driver 620.73.04 |
| Stack commit | `2996b7c51f4ceb96f3ce5c236b4ffb139ff769ac` (master, merge of PR 17) |
| Images | agent `sha256:a602988960e2`, web `fc67c3d8be28`, nemo-stt `7d6bf31d6013`, kokoro-fastapi-gpu v0.5.0-cu128 `81a6937f1ea2`, livekit-server v1.10.1 `698a13999b4b`, ollama 0.30.11 `c484b703176a` (full IDs in each JSON) |
| LLM | Fast `evalengine/unbound-e2b:latest` digest `c7f496deb36e`; Better `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest` digest `7077b6e16f29` |
| STT | GPU: `nvidia/parakeet-tdt-0.6b-v2` buffered, `STT_FORCE_CPU=0`, `STT_HEADROOM_MEASURED=1`, `COMPOSE_PROFILES=stt-gpu`, endpoint silence 640 ms |
| Flags | `--turns 20 --warmup-turns 2 --stt-reps 3 --turn-audio kokoro` (fixtures run: `--turn-audio fixtures --turns 5`), `--stt gpu`, Fast and Better via the agent's `model.update` RPC |
| Harness commit | `86a8f89ca396c1c346fff92d56e543a1157ca95e` |

Turn audio is the `benchmarks/turns.json` script spoken by Kokoro voice `am_adam`, cached on fedora at `~/.cache/rehearsal-bench/turn-audio` so reruns on that host replay the same audio. Reuse that cache for every comparison.

## Deviations from a plain `./install.sh` on master

Master does not install on a GPU host as written. Each item below was worked around outside the repo files, and the clone at `~/rehearsal-bench/master` has no tracked changes.

1. **Neither STT image builds.** `stt/fetch_parakeet_onnx.sh` pins sha256 `157c157b...` for the sherpa-onnx int8 bundle. Upstream re-uploaded that release asset on 2026-11-07 (now `6fc4426b...` per the GitHub API), so `docker compose build nemo-stt nemo-stt-cpu` fails with a sha256 mismatch. The GPU image was built from a scratch copy of `stt/` with only the two bundle lines of `stt/Dockerfile` removed, since the GPU runtime does not use that bundle. The pin was not changed. **The CPU STT image (the default profile) cannot be built, so CPU STT is not measured.** The program's STT PRs must resolve this first.
2. **`ollama/pull-and-pin.sh` aborts when the gate passes.** `verify-build.sh` prints its `PASS` line on stdout, `pull-and-pin.sh` captures that inside `$(resolve_tag ...)`, and the pinned tag becomes two lines, so `sed -i` fails ("unterminated `s' command"). Worked around with `VERIFY_BUILD_SCRIPT` pointing at a wrapper that sends the gate's stdout to stderr; the gate itself ran unmodified and passed for both tags.
3. **Port clash on the host.** fedora runs its own Ollama on 127.0.0.1:11434 and an ssh tunnel on 8000. A local untracked `docker-compose.override.yml` remaps the stack's host ports to 21434 (Ollama) and 18000 (STT). The harness gets `--ollama` and `--stt-url` for that.
4. `./up.sh` warns that the `stt-gpu` profile is off when `COMPOSE_PROFILES` is set only in `.env`, though compose honours it. The stack was started with `./up.sh -d --no-deps <services>` to skip the unbuildable `nemo-stt-cpu`.

## Not measured, and limits

- **CPU STT** (default profile): image does not build (item 1).
- **Agent per-stage metrics are unreliable after about 8 turns in a session.** In sessions of 12 turns the agent logged `eou_ms` and `e2e_ms` for 12 of 12 turns. In the 20-turn runs they were logged for 0 to 1 turns, while `llm_ttft_ms` lines kept coming. Cause (TEE-1649, fixed since): the plugin-level `metrics_collected` events for LLM and TTS fire before livekit stamps the turn's `speech_id`, so a turn's metrics were split across buffers and the end-of-utterance record was lost; `stt_ms` was written to an already-flushed buffer and was logged twice in about 100 lines. It was not a buffer cap. This baseline predates the fix. That is why the client-side v2v number is the baseline. Over all sessions of the early runs, 55 turns with both: `eou_ms` P50 689 ms (P95 746), `e2e_ms` P50 480 ms (P95 807).
- Client v2v includes Opus and the client jitter buffer, which a browser pays too. Speech is synthetic (Kokoro, a different voice from the agent's), so STT is easier than a real mic; the 5 ASR fixture clips (read speech) gave WER 0.000 streamed and whole file.
- Streamed STT splits a pause inside an utterance into two finals (clip 1089-134686-0004), which the agent concatenates. This is the server's 640 ms endpointing, not a decode error.
- Each Fast or Better run uses one 20-turn loop, so P95 rests on 20 samples. The first-request TTFT (model load) is in each JSON as `first_request_ms`.
- `scripts/vram-validate.sh` (concurrent-load peak check with flash-attn and q8_0 assertions) was not run; the harness samples `nvidia-smi` instead.
