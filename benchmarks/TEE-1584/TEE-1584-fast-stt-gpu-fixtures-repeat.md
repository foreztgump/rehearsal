# Voice benchmark: TEE-1584-fast-stt-gpu-fixtures-repeat

- Run: 2026-12-02T03:10:12+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`, local untracked: benchmarks/TEE-1584/TEE-1584-better-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-better-stt-gpu.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat2.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat2.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.md, benchmarks/TEE-1584/mid-session-swap.json, docker-compose.override.yml; harness `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1080.0 | 3093.6 | 5 |
| Speech end to agent `thinking` | 638.0 | 752.6 | 5 |
| Agent EOU delay | 697.7 | 935.0 | 6 |
| Agent STT | 28.0 | 48.0 | 6 |
| Agent LLM TTFT | 360.9 | 360.9 | 1 |
| Agent TTS TTFB | 64.2 | 76.0 | 6 |
| Agent e2e (excludes EOU delay) | 445.3 | 2303.2 | 6 |
| STT end of speech to last final (direct WS) | 132.8 | 426.7 | 15 |
| STT end of speech to first final (direct WS) | 132.8 | 426.7 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 278.5 | 293.3 | 10 |
| TTS sentence first audio (direct Kokoro) | 38.3 | 86.1 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1080.0 ms, n=5, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6927.0 of 24463.0 MB, peak sampled 7187.0 MB

| Container | MB |
|---|---|
| kokoro | 1354 |
| nemo-stt | 3128 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 17 replies

## Persona transcript (voice loop, fixtures audio; 0 flagged of 5)

1. User: he hoped there would be stew for dinner turnips and carrots and bruised potatoes and fat mutton pieces to be ladled out in thick peppered flour fattened sauce
   Agent: So what was the actual outcome? Is there any way you can articulate what he actually experienced with that much food?
2. User: stuff it into you his belly counselled him
   Agent: Right — so I have to put that in context a little more clearly. You're talking about someone eating a stew made of turnips carrots potatoes and mutton, all cooked up in a thick sauce—and what happened because of that?
3. User: after early nightfall the yellow lamps would light up here and there the squalid quarter of the brothels
   Agent: Oh, wow. So the stew was dinner, then later on those weak yellow lamps lit up the seedy quarters of the brothels around him?
4. User: hello bertie any good in your mind
   Agent: Umm, well I don't remember anyone named Bertie. Where are you pulling that name from? Is there something specific about this person connected to a Bertie?
5. User: number ten fresh nelly is waiting on you good night husband
   Agent: Mm, yeah, goodnight. So everything that just happened—the stew and the squalid district—was the culmination of what I’m supposed to have now—number ten fresh Nelly being waiting for me in my mind? Tell me more about how those things link up, so we can see it clearly.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent:tee1584 | `sha256:fe228d0aab86e7ec24ae57e78270caeee737d09310a7a822cefed9521c36af8a` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
