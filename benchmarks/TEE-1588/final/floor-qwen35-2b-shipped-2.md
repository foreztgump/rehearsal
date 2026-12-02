# Voice benchmark: floor-qwen35-2b-shipped-2

- Run: 2026-12-02T14:08:03+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`, local untracked: docker-compose.override.yml; harness `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`
- LLM tier: **better** `job3-h2b`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1031.4 | 1108.4 | 20 |
| Speech end to agent `thinking` | 848.5 | 894.0 | 20 |
| Agent EOU delay | 685.9 | 737.7 | 20 |
| Agent STT | 28.0 | 36.0 | 20 |
| Agent LLM TTFT | 75.3 | 96.8 | 11 |
| Agent TTS TTFB | 60.0 | 76.9 | 20 |
| Agent e2e (excludes EOU delay) | 97.5 | 145.0 | 20 |
| STT end of speech to last final (direct WS) | 132.3 | 427.2 | 15 |
| STT end of speech to first final (direct WS) | 132.3 | 427.2 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 26.9 | 47.9 | 10 |
| TTS sentence first audio (direct Kokoro) | 38.5 | 43.7 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1031.4 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6607.0 of 24463.0 MB, peak sampled 7134.0 MB

| Container | MB |
|---|---|
| kokoro | 1442 |
| nemo-stt | 3036 |
| ollama | 1700 |
| ollama model `job3-h2b:latest` size_vram | 1393 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: "Nice. That's the one. Let's get into it."
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: "Okay — so you're building payment services, right? And you spend a lot of time with the database? Got it. How does that make you feel working on that?"
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: "Okay — so you're building payment services, right? And you spend a lot of time with the database? Got it. How does that make you feel working on that?"
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: "Okay — so you're building payment services, right? And you spend a lot of time with the database? Got it. How does that make you feel working on that?" **[expected_content_missing]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: "Okay — so you're building payment services, right? And you spend a lot of time with the database? Got it. How does that make you feel working on that?"
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: "Okay — so you're building payment services, right? And you spend a lot of time with the database? Got it. How does that make you feel working on that?"
7. User: Tell me something funny about explaining technical things.
   Agent: "Oh, okay... wait, tell me more."
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: "Okay — so you're building payment services, right? And you spend a lot of time with the database? Got it. How does that make you feel working on that?"
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: "Wait — so you're saying a retry just tries again, but a timeout actually stops the clock? That makes sense."
10. User: Thanks, that was helpful. What should I work on next?
   Agent: "That sounds good to me — let's keep going. How about we try explaining a different concept?"

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:c858d76d37e4d75446894f6bca07903d1dec920cf955d1d24264a40d744eea15` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
