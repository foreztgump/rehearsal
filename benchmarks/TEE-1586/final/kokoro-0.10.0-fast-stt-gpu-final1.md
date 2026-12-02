# Voice benchmark: kokoro-0.10.0-fast-stt-gpu-final1

- Run: 2026-12-02T08:58:50+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `a8c25e54452d4faf6ac3d767d273754c2ac9cc06`, local untracked: docker-compose.override.yml; harness `a8c25e54452d4faf6ac3d767d273754c2ac9cc06`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1075.5 | 1151.2 | 20 |
| Speech end to agent `thinking` | 851.5 | 904.8 | 20 |
| Agent EOU delay | 694.4 | 707.5 | 20 |
| Agent STT | 36.0 | 43.1 | 20 |
| Agent LLM TTFT | 55.6 | 66.1 | 5 |
| Agent TTS TTFB | 85.6 | 99.5 | 20 |
| Agent e2e (excludes EOU delay) | 133.4 | 202.2 | 20 |
| STT end of speech to last final (direct WS) | 126.7 | 419.9 | 15 |
| STT end of speech to first final (direct WS) | 126.7 | 419.9 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 19.7 | 643.2 | 10 |
| TTS sentence first audio (direct Kokoro) | 43.0 | 60.6 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1075.5 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6807.0 of 24463.0 MB, peak sampled 7066.0 MB

| Container | MB |
|---|---|
| kokoro | 1374 |
| nemo-stt | 3036 |
| ollama | 1968 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1590 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, nice. Yeah, so you're a back-end engineer. When you say that, what's the main thing you focus on day-to-day?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: So, you build services for payments and focus on the database. When you talk about spending a lot of time there, what exactly does that look like in your work?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Right. So you handle transactions and join tables to find totals. When you explain that to someone who doesn't know about databases, how would you explain it simply?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: That's a fair question. I'm a Voice Fluency Coach, and I'm here to help you practice speaking in a more clear, confident, and precise way. So, we're gonna work on how you explain your ideas out loud.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Oh, for sure — one of the main things is to slow down when you speak. And you know, use clear and deliberate articulation. Then, focus on articulating the main point first, and then the supporting details.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that's a common feeling. So, when you're explaining something to senior managers, what kind of things do you find most nerve-wracking? Is it making a mistake, or something else?
7. User: Tell me something funny about explaining technical things.
   Agent: Well, i find that I always get nervous when trying to explain something technical to someone who doesn't have a tech background. It's like trying to explain Quantum Physics to my mom. I'd probably end up using too much jargon and confusing her for fun. [chuckle]
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Alright, I can do that. So, tell me, in your experience, what would be the biggest difference between a retry mechanism and a timeout when handling payment requests?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah, that's a good start, but you know, the difference is deeper. A timeout is stopping the process entirely after a set amount of time has passed. A retry is trying to send the request again after the timeout has expired. I think you could explain that a bit more clearly.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: So, next, we can practice explaining your project's architecture more in detail. Or, we could work on structuring your answers so you sound more confident and in control. What sounds best to you?

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:68786e6a97207644f1eb9abea807b6ffdcba867c7296a90b0e3fdcbfa528dee3` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu | `sha256:f34ba8c18ad2694f4e0cdd08554d3d2e3164220df70c2271bd68f0dce3731094` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
| web | rehearsal-web | `sha256:c5b2d383b21ff7954e2f2166e9f5960a8158fcc3c84ab05ca5eb0fc04a64ec2e` |
