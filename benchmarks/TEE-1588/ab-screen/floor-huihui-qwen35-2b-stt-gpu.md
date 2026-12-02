# Voice benchmark: floor-huihui-qwen35-2b-stt-gpu

- Run: 2026-12-02T10:54:25+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `h2b-built`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1057.3 | 1448.1 | 20 |
| Speech end to agent `thinking` | 838.1 | 890.6 | 20 |
| Agent EOU delay | 688.4 | 743.1 | 20 |
| Agent STT | 34.5 | 38.2 | 20 |
| Agent LLM TTFT | 73.3 | 106.5 | 9 |
| Agent TTS TTFB | 63.3 | 98.1 | 20 |
| Agent e2e (excludes EOU delay) | 126.0 | 554.0 | 20 |
| STT end of speech to last final (direct WS) | 132.4 | 426.7 | 15 |
| STT end of speech to first final (direct WS) | 132.4 | 426.7 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 26.9 | 49.1 | 10 |
| TTS sentence first audio (direct Kokoro) | 40.3 | 63.5 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1057.3 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 7033.0 of 24463.0 MB, peak sampled 7292.0 MB

| Container | MB |
|---|---|
| kokoro | 1298 |
| nemo-stt | 3036 |
| ollama | 2270 |
| ollama model `h2b-built:latest` size_vram | 1617 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Nice. That's the one. Okay, tell me more about your backend work. What kind of things do you build?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: So, mostly payments and databases. That sounds like it's all part of one big system. How about you tell me more about the specific types of services you build? Like, is it something like credit card processing or payment gateway stuff?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: "Joining tables sounds exactly right for that."

"That's the way you'd put it in SQL. You're filtering the transaction data to sum up the money."

"Exactly. So your backend isn't just writing code; it's managing the financial records and ensuring everything balances out correctly." **[too_long]**
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Mm, yeah, I'm a voice fluency coach. My job is to help you practice explaining ideas clearly and confidently. So, let's get into it!
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: "Okay, so here are three quick things to do: 1) Slow down your words when you're nervous. 2) Use simple words instead of fancy ones. And 3) Make eye contact with the room."
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that makes sense. Senior managers are used to this, so it's not a huge deal for them, but you can still feel pressure. How do you usually react? Do you try to be extra clear?
7. User: Tell me something funny about explaining technical things.
   Agent: "Okay, so here is that one: I once told a senior dev that the database was 'too slow.' He laughed and said, 'No, it's just optimized for queries.' It took him a second to get used to the phrase 'optimized for queries,' but now he knows exactly what I mean."
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: "Okay, so here is that one: How do you handle a request that times out?"
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: "That's exactly right! So, when it times out, the system waits for that fixed period before giving up."

"Now, what happens if you decide to retry? Does it just send the same request over again?"
10. User: Thanks, that was helpful. What should I work on next?
   Agent: "Okay, so since we've cracked the code on retries and timeouts, let's try one more thing: explain a common tech term to a non-technical person."

"How about you describe what 'scalability' means to me in your own words?"

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
