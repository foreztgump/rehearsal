# Voice benchmark: AB-master-1

- Run: 2026-12-02T05:14:14+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`, local untracked: benchmarks/TEE-1584/TEE-1584-better-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-better-stt-gpu.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures-repeat.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures-repeat.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat2.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat2.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.md, benchmarks/TEE-1584/mid-session-swap.json, docker-compose.override.yml; harness `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1492.5 | 3488.8 | 20 |
| Speech end to agent `thinking` | 854.4 | 875.9 | 20 |
| Agent EOU delay | 700.6 | 746.7 | 20 |
| Agent STT | 42.0 | 49.1 | 20 |
| Agent LLM TTFT | 499.8 | 2145.2 | 3 |
| Agent TTS TTFB | 83.0 | 145.2 | 20 |
| Agent e2e (excludes EOU delay) | 610.2 | 2583.7 | 20 |
| STT end of speech to last final (direct WS) | 126.2 | 424.0 | 15 |
| STT end of speech to first final (direct WS) | 126.2 | 424.0 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 276.9 | 1316.5 | 10 |
| TTS sentence first audio (direct Kokoro) | 38.8 | 53.6 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1492.5 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6869.0 of 24463.0 MB, peak sampled 7156.0 MB

| Container | MB |
|---|---|
| kokoro | 1390 |
| nemo-stt | 3036 |
| ollama | 2014 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Yeah — so you build the stuff on behind the scenes that people don't see right? And now when we talk about these payment services and databases it all adds up. So if you were explaining this role to someone who's not tech-savvy how would you describe what you actually do in three easy sentences or less?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, that makes sense — building those payment services and managing the databases is pretty key to everything. But give me an example—so when you were working on a recent feature in your team what was involved? Let's take it line by line so we can polish up how you say things technically but clearly.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah — that’s exactly the core function then—managing transaction history through those joins is crucial for accurate financial reporting. Okay so can you tell me about one specific time you had to debug an issue with that database setup and how you handled it step by step?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Of course — I'm Gemma 4, my team came up behind the scenes of me. So, as your voice fluency coach right now our goal is practice explaining complex ideas out loud clearly and confidently use natural conversation while building upon your answers. Ready for that?
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: No problem — I can share some quick points then: Speak slower people naturally do it right And make sure your content is accurate so you don't stumble. Well let’s get back to those payment services and try explaining one step in detail that way we know the flow. Sound good?
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh, mm yeah, it’s a common thing—the technical depth vs the high-level business view gap is a real one for many engineers. So what do you think stops you from feeling confident about communicating that complexity up there? Is it fear of getting asked unexpected detailed questions or something else going on back there?
7. User: Tell me something funny about explaining technical things.
   Agent: Well, I can tell you I once overheard a senior engineer trying to explain server latency to his manager using an analogy about traffic jams—and the manager actually got it but thought the delay was caused by Friday football foot traffic [laugh] so sometimes those analogies work better than actual math. It's all a long shot though! Now back to your presentation or maybe we can practice explaining database optimization next?
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Ah, nice, that’s exactly the right focus—retries and timeouts are critical points where things often go wrong. So for a service handling payments if a request to an external bank API times out what logic do you build in for dealing with that failure correctly without creating duplicate charges or data inconsistency?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah—that’s the basic concept but not quite the full implementation context. So when you implement that logic do you account for exponential backoff so you don't overwhelm the external service each time it retries? And what about idempotency? How do you ensure a repeated retry doesn't result in duplicate work, especially with payment transactions?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well—practice articulating your past projects out loud without notes focusing on the outcomes and lessons learned. That builds confidence quickly because you’re talking about real stuff that impacted actual business results. Focus on explaining the 'why' behind the choices you made in those services instead of just focusing on the coding itself!

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent:latest | `sha256:e03372023f78f7adea69f09260f80deaf32a3aae6c75c0e014c567709481abb7` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
