# Voice benchmark: AB-master-2

- Run: 2026-12-02T05:41:49+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`, local untracked: benchmarks/TEE-1584/AB-master-1.json, benchmarks/TEE-1584/AB-master-1.md, benchmarks/TEE-1584/AB-tee1584-1.json, benchmarks/TEE-1584/AB-tee1584-1.md, benchmarks/TEE-1584/TEE-1584-better-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-better-stt-gpu.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures-repeat.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures-repeat.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat2.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat2.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.md, benchmarks/TEE-1584/mid-session-swap.json, docker-compose.override.yml; harness `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1439.7 | 1590.7 | 20 |
| Speech end to agent `thinking` | 845.3 | 884.3 | 20 |
| Agent EOU delay | 695.7 | 741.1 | 20 |
| Agent STT | 35.5 | 44.7 | 20 |
| Agent LLM TTFT | 436.1 | 482.1 | 3 |
| Agent TTS TTFB | 69.8 | 102.4 | 20 |
| Agent e2e (excludes EOU delay) | 486.8 | 710.2 | 20 |
| STT end of speech to last final (direct WS) | 125.3 | 419.2 | 15 |
| STT end of speech to first final (direct WS) | 125.3 | 419.2 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 264.8 | 279.3 | 10 |
| TTS sentence first audio (direct Kokoro) | 41.8 | 79.7 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1439.7 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 7281.0 of 24463.0 MB, peak sampled 7638.0 MB

| Container | MB |
|---|---|
| kokoro | 1394 |
| nemo-stt | 3036 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Yeah — that’s exactly right! So basically you write code on my systems. Right now tell me about one of those payment services and how the database fits in—how would you explain that simply?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah — so when people ask what your job is, you could say something like this: "I’m building software that handles online payments—like Stripe or Square for some companies. And part of it is making sure all that transaction data is stored safely and reliably in the database." Does that sound right? Try running that one out loud for me now.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: That's better. Yeah — you’re essentially connecting different pieces of information in the database to make sure everything adds up when someone makes a payment. So, for instance, if they pay twice or three times in a minute, the system checks all those entries together to confirm the final amount is correct for each user? Try explaining that part with some specifics.
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: I’m Unboundedly — I’m a voice fluency coach. So my job is to help people get better at speaking clearly and confidently in spoken language. We practice explaining complex ideas or just practicing everyday professional talk. You know, making it sound natural—and sometimes precise.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Yeah — I can definitely do that. One is to remember where your feet are when you speak and keep your hands visible if possible. Two is focusing on the message rather than your physical delivery, so let go of trying to be perfect. Three is just putting yourself in front of people a few times; even small amounts of exposure build up the muscle memory.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Yeah — that’s super common. When you feel that way, try and think about what they really need to know—the bottom line is usually clear value or risk management. Focus on structuring your answer in three parts: summary first; then the details; and finally a request for action. Try practicing an elevator pitch with me for one of your services right now.
7. User: Tell me something funny about explaining technical things.
   Agent: Oh, nothing too crazy. I once spent an hour trying to explain blockchain transactions to my grandpa—he just kept nodding and asked if the block was big enough to fit in his wallet! [laugh] Okay so it’s a classic case of needing analogies for abstract ideas; ditch the technical jargon and find real-world comparisons.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Oh, sure — I can quiz you on that. When talking to engineers or managers, how would you concisely explain the difference between a retry mechanism and a timeout in terms of system reliability right now?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm — yeah that’s okay. But tell me why that distinction matters for systems; what happens when you don't properly tune those two things up? Focus on that impact.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Next, focus on connecting your technical expertise to business outcomes—show how good back-end coding translates into real revenue or saved time for the company you're supporting. Try practicing explaining one of those concepts aloud in a conversational way soon.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent:latest | `sha256:e03372023f78f7adea69f09260f80deaf32a3aae6c75c0e014c567709481abb7` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
