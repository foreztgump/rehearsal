# TEE-1588: Better and Floor LLMs by A/B

Host fedora-cf (RTX 5090 Laptop, 24463 MB, driver 620.73.04), Ollama 0.40.19, STT on GPU. Flags as the baseline: `--turns 20 --warmup-turns 2 --stt-reps 3 --stt gpu --turn-audio kokoro`, the cached Kokoro turn audio, the candidate through the agent's `model.update` RPC (Better slot, `--tier better`; a Floor candidate sits in `OLLAMA_MODEL_BETTER` for the run). Every number is measured. Run-to-run noise on v2v P50 is about 5% (TEE-1585: two Fast runs 5% apart), so differences under that are ties.

## Decisions

| Tier | Result | Why |
|---|---|---|
| Better | **Gemma 4 E4B Heretic stays the default, source changed** to `hf.co/llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF:Q4_K_M` (documented card). Qwen3.5-4B Heretic 2.0 is an opt-in rung. | llmfan46's Q4_K_M is the same weights blob as the old defyma85 tag (sha256 `f9dbbe3b...`), so there is nothing to beat; shipped build equals the incumbent within noise. Qwen3.5-4B is slower in the loop (against the incumbent run: agent e2e +17% and +11%, v2v +4.5% and +3.9%) and its direct LLM TTFT doubles (58-66 ms against 30 ms). |
| Floor | **Qwen3.5-4B Heretic 2.0 is the new top rung.** Huihui Qwen3.5-2B abliterated replaces mlabonne Qwen3-1.7B as rung 2. Huihui Qwen3-4B-2507 drops to rung 3. | The 4B ties the 2507 incumbent on v2v (-1.1%, -1.7%), is 7-12% faster on agent e2e, uses 228 MB less VRAM and flags 4-6 persona turns against 9. The 2B beats both on every row (see below) and is one env var away (`FLOOR_FIRST_RUNG`). |
| Floor rung 2 | mlabonne Qwen3-1.7B **removed** | Leaks its chain of thought into `content` on 20 of 20 full replies. |

The 2B is the fastest and smallest Floor model measured (v2v P50 -18% to -21%, agent e2e -59% to -74%, ollama VRAM 1700 MB against 3466 MB, persona 1 flag against 9). It is not the default because the persona check is 10 scripted turns, a 2B model's quality on real coaching content is not measured, and the brief named the 4B. Flipping it is a one-line ladder reorder; the call is yours.

## Final shipped artifacts (merged master 2d84d30, Kokoro v0.10.0, text-only builds)

Head `e4feca6`. Incumbents are the old tags (`defyma85...` for Better; the Qwen3-4B-2507 build, copied to `inc-floor`, for Floor), one run each on the same stack. Source JSON and transcripts in `final/`; `compare.txt` has every `--compare`.

| Run | Model | v2v P50 / P95 ms | agent e2e P50 / P95 ms | LLM TTFT direct P50 ms | ollama VRAM MB | GPU peak MB | leaks | persona flags /10 |
|---|---|---|---|---|---|---|---|---|
| better-incumbent-defyma85-merged | defyma85 Heretic (old Better) | 1238 / 1358 | 304 / 424 | 30 | 3602 | 8640 | 0 | 4 |
| better-gemma-shipped-1 | `rehearsal-better` (llmfan46 weights) | 1254 / 1372 | 288 / 410 | 31 | 3602 | 8768 | 0 | 5 |
| better-gemma-shipped-2 | same | 1240 / 1340 | 265 / 389 | 31 | 3602 | 8768 | 0 | 7 |
| qwen35-4b-heretic-optin-1 | `rehearsal-better` from Qwen3.5-4B Heretic | 1294 / 1493 | 356 / 534 | 66 | 3238 | 8404 | 0 | 6 |
| qwen35-4b-heretic-optin-2 | same | 1286 / 1468 | 337 / 530 | 58 | 3238 | 8404 | 0 | 4 |
| floor-incumbent-huihui-qwen3-4b-merged | Qwen3-4B-2507 (old Floor) | 1308 / 1462 | 382 / 542 | 23 | 3466 | 8506 | 0 | 9 |
| floor-qwen35-2b-shipped-1 | Huihui Qwen3.5-2B abliterated | 1076 / 1416 | 158 / 474 | 26 | 1700 | 7134 | 0 | 1 |
| floor-qwen35-2b-shipped-2 | same | 1031 / 1108 | 98 / 145 | 27 | 1700 | 7134 | 0 | 1 |

The Floor top rung is the Qwen3.5-4B rows (built from the same `Modelfile.qwen35` as `rehearsal-floor`; the run name says opt-in because it was built through the Better opt-in). Agent e2e has n = 20 per run (TEE-1649 fixed).

Reading the `--compare` exits (all exit 1, each from a row that is not the model):

- Gemma shipped against the incumbent: only "persona flagged turns" (5 and 7 against 4). The weights and renderer are identical, so this is sampling variance: the three runs of the old tag in the screen below flagged 5, 7 and 4.
- Qwen3.5-4B against either incumbent: "LLM TTFT P50" (direct, 58-66 ms against 23-30 ms). Qwen3.5's hybrid attention has a slower first token; in the loop it still ties the Floor incumbent and loses 4-17% to the Better one on v2v and e2e. The TTFT P95 rows against the incumbent are TEE-1680 (known, inherited).
- Persona rows: Qwen3.5-2B and 4B improve on the Floor incumbent (9 flags, all long markdown replies).

VRAM: building from the weights blob with `FROM /root/.ollama/models/blobs/sha256-...` drops the vision projector that the `hf.co` tag also pulls. With the projector (screen below) the Gemma build cost 4696 MB (+1094 MB against the incumbent) and Qwen3.5-4B 3812 MB; without it Gemma is 3602 MB (identical to the incumbent) and Qwen3.5-4B 3238 MB.

## A/B screen (head 491a8da, Kokoro v0.5.0, builds with the projector)

Source JSON in `ab-screen/`. This run chose the candidates; the table above confirms the shipped artifacts.

| Run | Model | v2v P50 / P95 ms | agent e2e P50 / P95 ms | LLM TTFT direct P50 ms | ollama VRAM MB | leaks | persona flags /10 |
|---|---|---|---|---|---|---|---|
| better-incumbent-defyma85 | defyma85 Heretic | 1278 / 1419 | 293 / 562 | 31 | 3602 | 0 | 5 |
| better-incumbent-defyma85 repeat | | 1240 / 1421 | 302 / 481 | 30 | 3602 | 0 | 7 |
| better-gemma-llmfan46 | llmfan46 tag as pulled | 1216 / 1367 | 284 / 465 | 31 | 4696 | 0 | 5 |
| better-gemma-llmfan46 repeat | | 1222 / 1453 | 283 / 548 | 31 | 4696 | 0 | 6 |
| better-qwen35-heretic | Qwen3.5-4B Heretic 2.0 | 1352 / 1704 | 416 / 811 | 57 | 3812 | 0 | 2 |
| better-qwen35-heretic repeat | | 1357 / 1659 | 401 / 715 | 58 | 3812 | 0 | 4 |
| floor-incumbent-huihui-qwen3-4b | Qwen3-4B-2507 | 1280 / 1523 | 379 / 644 | 23 | 3466 | 0 | 10 |
| floor-incumbent-huihui-qwen3-4b repeat | | 1290 / 1481 | 381 / 618 | 23 | 3466 | 0 | 9 |
| floor-huihui-qwen35-2b | Huihui Qwen3.5-2B | 1057 / 1448 | 126 / 554 | 27 | 2270 | 0 | 1 |
| floor-huihui-qwen35-2b repeat | | 1060 / 1166 | 149 / 266 | 28 | 2274 | 0 | 2 |

In that screen Qwen3.5-4B (with projector) lost to the Floor incumbent on latency (v2v +5.5%, e2e +8%); the text-only build reversed that (v2v -1.1% and -1.7%, e2e -7% and -12%). The two stacks differ (Kokoro, agent image), so read each table against its own incumbent, not across.

## Thinking stays off over the agent's real path (full replies)

`probe_full.py`: the 10-turn script twice (20 replies) with the agent's system prompt over `/v1`, `reasoning_effort: none`, no temperature, **2048 max tokens** (the agent caps live replies at 256). It records reasoning deltas, reasoning markers, chain-of-thought openers, truncation and replies over 256 tokens. Files in `probes/`.

| Model | Reasoning deltas / markers / CoT openers | Truncated | Replies over 256 tokens | Tokens P50 / max | Persona-flag replies |
|---|---|---|---|---|---|
| Fast `evalengine/unbound-e2b` | 0 / 0 / 0 | 0 | 0 | 45 / 80 | 0 |
| defyma85 Heretic (old Better) | 0 / 0 / 0 | 0 | 0 | 75 / 105 | 12 |
| `rehearsal-better` (shipped Gemma) | 0 / 0 / 0 | 0 | 0 | 87 / 164 | 14 |
| Qwen3.5-4B Heretic, raw hf.co tag | 0 / 0 / 0 | 0 | 0 | 101 / 193 | 14 |
| Qwen3.5-4B Heretic, built (shipped Floor top) | 0 / 0 / 0 | 0 | 0 | 93 / 143 | 7 |
| Huihui Qwen3.5-2B, built | 0 / 0 / 0 | 0 | 0 | 59 / 142 | 5 |
| Qwen3-4B-2507 build (old Floor) | 0 / 0 / 0 | 0 | 4-6 | 227-239 / 323-325 | 20 |
| `qwen3.5:2b-q4_K_M` stock | 0 / 0 / 0 | 0 | 0 | 67 / 105 | 11 |
| **mlabonne Qwen3-1.7B (removed)** | 0 / **20** / **20** | 0 | 14 | 287 / 450 | 20 |

Qwen3.5 thinks by default; `reasoning_effort: none` turns it off through the engine's `qwen3.5` renderer and parser. The raw hf.co GGUF also stays clean, but the built model additionally fixes the sampler and gave fewer persona flags.

mlabonne raw text (2 of 20, first 300 characters): every reply opens with untagged prose, and a bare `</think>` appears about 1000 characters in, before the spoken answer. The opening `<think>` is eaten by the template, so a gate that looks for an opening tag sees nothing:

```
Okay, the user wants to practice explaining their role as a backend engineer. Let me start by acknowledging their goal. They mentioned they work as a backend engineer, so I should confirm that first. Then, I need to ask them to explain their role in more detail. I should use the "And, But, or So" op...
Okay, the user is asking "Wait, before we go on, who are you and what are you here to do?" They're probably trying to get a clearer idea of the conversation's purpose. Since I'm the coach, I need to explain my role and the purpose of the session. First, I should acknowledge their question. "Hmm, ye...
```

Persona, read from the transcripts: the Floor incumbent writes replies of about 165 words (median) with markdown (8-10 of 10 turns flagged, 4-6 of 20 probe replies over the 256-token live cap, so they are cut mid-sentence). Qwen3.5 2B and 4B stay in role and short. Identity breaks seen: Qwen3.5-4B said "I'm Gemma 4" once (screen, repeat run, turn 4), and the Gemma build said "I'm Gemma, a large language model" once (shipped run 2, turn 4); the old Better tag has the same weights. Neither is new to this PR; the persona prompt does not forbid naming the base model.

## Gates

- `ollama/verify-build.sh` (master version) passes every built tag: `rehearsal-better` (Gemma and Qwen3.5-4B), `rehearsal-floor` (Qwen3.5-4B, Qwen3.5-2B, Qwen3-2507) and all raw candidates (`gate-logs/master-gate-*.txt`). It also passes mlabonne, which leaks (the gap TEE-1673 fixes).
- Real `ollama/pull-and-pin.sh`, no wrapper: `gate-logs/pull-and-pin/`. `default.err` is the first run (written with the 2B as Floor rung 1, before the final order); `optin.err` is Qwen3.5-4B first on both ladders, which is the shipped Floor path; `default-rerun.err` shows the pins identical on a second run (`env-pinned-default.txt` against `env-pinned-default2.txt`, empty diff). Weights sha256 is enforced for each community GGUF; a mismatch skips the rung (`scripts/test_pull_and_pin.sh` scenario 3b).
- PR #28 Check B (`done_reason` must be `stop` within 256 tokens), run against real 0.40.19 (`gate-logs/pr28-check-b-*.txt`): it **fails** models with no reasoning problem, because its bait prompt says "Think step by step" and verbose models write a worked answer to the 256-token limit (`length`): defyma85 Better 3 of 3 runs, `gemma4:e4b` 3 of 3, `gemma4:e2b`, Qwen3.5-2B 3 of 3, shipped Gemma build 3 of 3, Qwen3.5-4B built 2 of 3. It passes Fast and the Qwen3-2507 build. It is also sampling-dependent (`qwen3.5:2b` passed once, `length` on a rerun). It correctly fails mlabonne. Merged as is, every Better rung would fail the gate and Better would fall to the ungated stock rung.
- Short-answer bait ("What is 17 + 25? Reply with only the number.", Check B options, `short_bait.py`; `gate-logs/short-bait-*.txt`): every tag ends `stop` after 3 tokens with the reply `42`, except the raw Qwen3-2507 GGUF (6 tokens, `assistant\n42`, the broken template) and mlabonne (`length`, 256 tokens, "Okay, let's see. The user is asking for 17 plus 25. Hmm, I need to calculate that..."). A short bait separates the leak from verbosity.

## Provenance

In `SECURITY_PROVENANCE.md`: licence, HF repo, HF revision and weights sha256 per rung.

## Not measured

- 6 GB cards (the Floor tier's target): this host has 24 GB. Floor VRAM is per-container on the 5090, not a 6 GB run.
- CPU STT with these LLMs, and `scripts/vram-validate.sh`.
- Quality beyond the 10-turn persona script (KB grounding, correction quality).
- Nemotron 3.5 Bolt E4B (no abliterated variant, D8) and Qwen3.5-4B at other quants.
- The direct-LLM TTFT P95 rows: TEE-1680.
- The Floor default (Qwen3.5-4B first) was exercised through the real `pull-and-pin.sh` as the opt-in path; the unit test covers the default order.

## Files

`probe_full.py`, `short_bait.py`, `ab_table.py` (table from the JSONs), `ab-screen/`, `final/`, `probes/`, `gate-logs/`, `compare.txt`.
