# Voice benchmark: kokoro-0.10.0-fast-stt-gpu-final2

- Run: 2026-12-02T09:22:04+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `a8c25e54452d4faf6ac3d767d273754c2ac9cc06`, local untracked: docker-compose.override.yml; harness `a8c25e54452d4faf6ac3d767d273754c2ac9cc06`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1051.4 | 1131.4 | 20 |
| Speech end to agent `thinking` | 837.4 | 869.0 | 20 |
| Agent EOU delay | 685.6 | 745.4 | 20 |
| Agent STT | 29.5 | 41.6 | 20 |
| Agent LLM TTFT | 52.5 | 70.5 | 6 |
| Agent TTS TTFB | 76.2 | 89.6 | 20 |
| Agent e2e (excludes EOU delay) | 115.7 | 179.5 | 20 |
| STT end of speech to last final (direct WS) | 126.7 | 420.4 | 15 |
| STT end of speech to first final (direct WS) | 126.7 | 420.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 20.7 | 639.3 | 10 |
| TTS sentence first audio (direct Kokoro) | 36.9 | 57.5 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1051.4 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6611.0 of 24463.0 MB, peak sampled 6870.0 MB

| Container | MB |
|---|---|
| kokoro | 1178 |
| nemo-stt | 3036 |
| ollama | 1968 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1590 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: mm, yeah, you want to practice explaining your work. Well, I'll start with how you would explain that you work as a back-end engineer. Go ahead.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: So you build the services that handle payments, and you spend time on the database. That's one way to put it. But if you were talking to someone new, how would you explain the importance of the back-end in relation to the front-end?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm, yeah. So you build the services that handle payments, and you spend time on the database. That’s the part that keeps all the transactions listed and you join the tables to figure out the totals. Is that right?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, for sure. I’m your voice fluency coach. And I’m here to help you practice explaining ideas clearly, confidently, and precisely through spoken practice. I want to make sure you can express yourself effectively in any topic you choose.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: I'd actually rather not give you a bulleted list, because the best tip is to just practice speaking out loud a lot. That builds confidence faster than any list.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Yeah, that’s totally normal. So, what’s one concrete thing you can do to reduce that nervous feeling when you're up there presenting your work?
7. User: Tell me something funny about explaining technical things.
   Agent: [laugh] okay, I can’t give you a joke right this second. But you could try remembering that explaining a complex system in simple terms is like giving directions to a friend who’s only ever seen the map on a screen, you know? It's about taking those details and making them easy to follow.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: So, imagine a system is building up a large payment amount. If the database is slow, what’s the difference between retries and timeouts in that scenario?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah — that's exactly it. A retry sends the failed request again, and a timeout stops waiting after a set amount of time. Now, if the request eventually succeeds after a retry, what happens to the original connection that timed out?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Mm, yeah. I'd suggest trying to explain your projects in a step-by-step process. Use simple, clear language, and build confidence by practicing in front of a mirror or with a friend first.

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
