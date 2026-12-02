# Voice benchmark: TEE-1584-fast-stt-gpu-fixtures

- Run: 2026-12-02T01:10:07+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `8c42a182e804c7192c6b05d9af55664f532d892b`, local untracked: benchmarks/TEE-1584/TEE-1584-better-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-better-stt-gpu.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.md, benchmarks/TEE-1584/mid-session-swap.json, docker-compose.override.yml; harness `8c42a182e804c7192c6b05d9af55664f532d892b`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1121.6 | 2499.6 | 5 |
| Speech end to agent `thinking` | 508.7 | 715.0 | 5 |
| Agent EOU delay | 659.0 | 683.5 | 6 |
| Agent STT | 31.5 | 38.2 | 6 |
| Agent LLM TTFT | 327.9 | 327.9 | 1 |
| Agent TTS TTFB | 82.6 | 128.3 | 6 |
| Agent e2e (excludes EOU delay) | 484.6 | 1647.6 | 6 |
| STT end of speech to last final (direct WS) | 125.6 | 419.2 | 15 |
| STT end of speech to first final (direct WS) | 125.6 | 419.2 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 296.2 | 324.1 | 10 |
| TTS sentence first audio (direct Kokoro) | 35.4 | 48.5 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1121.6 ms, n=5, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6853.0 of 24463.0 MB, peak sampled 7113.0 MB

| Container | MB |
|---|---|
| kokoro | 1354 |
| nemo-stt | 3054 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 17 replies

## Persona transcript (voice loop, fixtures audio; 0 flagged of 5)

1. User: he hoped there would be stew for dinner turnips and carrots and bruised potatoes and fat mutton pieces to be ladled out in thick peppered flour fattened sauce
   Agent: Well — this dish isn't just about sustenance actually it’s all tied up with sentimentality and nostalgia from the time period that they were growing up. It’s a comfort food thing I guess because those specific ingredients bring back memories of simpler times and family gatherings then. Does that make sense?
2. User: stuff it into you his belly counselled him
   Agent: Yeah — that’s exactly what I mean actually. It speaks to the primal human need for connection and warmth, right? The feeling of security when all those things are put together in a comfortable way gives us a sense of being cared for.
3. User: after early nightfall the yellow lamps would light up here and there the squalid quarter of the brothels
   Agent: Oh wow — that sets such a vivid scene right there. Those small pools of light in those older areas really draw your attention to the contrast between what was happening outside and what people were living inside with all those hopes and dreams. What about that image speaks most strongly to you? The contrast itself, or maybe the feeling conveyed by it?
4. User: hello bertie any good in your mind
   Agent: Mm, I think it makes sense—that juxtaposition really emphasizes the themes of opportunity versus reality during that time. It's a powerful visual metaphor for those social divisions. Does focusing on just one aspect feel more comfortable than trying to capture everything right now? No rush at all; take your time.
5. User: number ten fresh nelly is waiting on you good night husband
   Agent: Yeah — that works fine for me too. It's nice to end the day with a sense of closure and peace before settling down. I hope it was an interesting chat. Sweet dreams.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent:tee1584 | `sha256:beb23a72352a8586009593d684ed171163a32248186f6c53f61d66ffa065c3af` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
