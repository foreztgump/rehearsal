# Voice benchmark: floor-huihui-qwen35-2b-stt-gpu-repeat

- Run: 2026-12-02T12:12:02+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `h2b-built`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1060.0 | 1166.0 | 20 |
| Speech end to agent `thinking` | 851.5 | 899.5 | 20 |
| Agent EOU delay | 688.5 | 743.8 | 20 |
| Agent STT | 35.0 | 41.2 | 20 |
| Agent LLM TTFT | 77.5 | 114.4 | 6 |
| Agent TTS TTFB | 72.3 | 95.8 | 20 |
| Agent e2e (excludes EOU delay) | 148.8 | 266.3 | 20 |
| STT end of speech to last final (direct WS) | 126.5 | 419.9 | 15 |
| STT end of speech to first final (direct WS) | 126.5 | 419.9 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 28.1 | 46.8 | 10 |
| TTS sentence first audio (direct Kokoro) | 38.2 | 93.7 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1060.0 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 7099.0 of 24463.0 MB, peak sampled 7358.0 MB

| Container | MB |
|---|---|
| kokoro | 1360 |
| nemo-stt | 3036 |
| ollama | 2274 |
| ollama model `h2b-built:latest` size_vram | 1617 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 2 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Haha, nice. That's exactly it—building services and handling payments. So, if someone asked you to explain your job in three sentences, how would you put that on paper? What comes to mind first? **[spelled_laugh]**
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: So you're building payment services and focusing heavily on the database. That's a solid mix—payments are all about data integrity. What's the one thing that keeps your brain from spinning when you think about a transaction?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm, okay, so the database holds all those transactions in a table. And you join the tables together to figure out the totals. That's exactly right—connecting the dots is what makes it work. So, if someone asked you to explain how your job works, how would you say it?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, okay, so you want to know who I am? Well, I'm a Voice Fluency Coach. And my job is to help you speak more clearly and confidently. So, if you're nervous about explaining your work, or if you just want to practice being heard better, that's exactly what I do here.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: So, you want three tips for sounding more confident? Alright, let's get straight into it. First, slow down your pace so you don't rush. Second, use short sentences to land points without sounding rushed. Third, take a breath before speaking. How does that sound? **[too_long]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, okay, so you're nervous about talking to senior managers. That's totally normal—after all, you're dealing with big decisions and high stakes. So, what do you do when the nerves start to creep in? Do you try to slow down your pace or take a breath first?
7. User: Tell me something funny about explaining technical things.
   Agent: Okay, so explaining technical things to others is tricky—sometimes it feels like trying to explain water flow through pipes that aren't even real. And if you try too hard, people get confused instead of laughing. So, how do you keep your brain from spinning when you think about a complicated system?
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Okay, so you want to quiz me on retries and timeouts? Got it. What is the first time someone calls a timeout?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, okay, so you're saying a retry re-sends a failed request, and a timeout stops waiting after a set period. That's exactly right—retrying means giving the server another shot, while a timeout is like saying "I've been waiting too long." So, if something fails, what happens next? Do you just wait for the retry to happen, or do you try to handle the failure yourself?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Okay, so if you're ready to keep this going, how about we try one more quick explanation? Let's say you explain what a "cloud-native" app actually means in three simple words. Ready? Go ahead.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
