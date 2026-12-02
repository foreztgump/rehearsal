# Voice benchmark: control-kokoro-0.5.0-fast-stt-gpu-final1

- Run: 2026-12-02T09:10:38+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `a8c25e54452d4faf6ac3d767d273754c2ac9cc06`, local untracked: docker-compose.override.yml; harness `a8c25e54452d4faf6ac3d767d273754c2ac9cc06`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1027.3 | 1142.8 | 20 |
| Speech end to agent `thinking` | 835.5 | 881.0 | 20 |
| Agent EOU delay | 659.7 | 731.2 | 20 |
| Agent STT | 30.0 | 37.1 | 20 |
| Agent LLM TTFT | 52.2 | 64.1 | 6 |
| Agent TTS TTFB | 82.5 | 104.7 | 20 |
| Agent e2e (excludes EOU delay) | 107.9 | 223.9 | 20 |
| STT end of speech to last final (direct WS) | 127.5 | 420.3 | 15 |
| STT end of speech to first final (direct WS) | 127.5 | 420.3 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 20.8 | 660.9 | 10 |
| TTS sentence first audio (direct Kokoro) | 40.4 | 53.8 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1027.3 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6585.0 of 24463.0 MB, peak sampled 6844.0 MB

| Container | MB |
|---|---|
| kokoro | 1152 |
| nemo-stt | 3036 |
| ollama | 1968 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1590 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, for sure — let's get into it. So, you build services that handle payments and spend a lot of time on the database. That sounds interesting. What kind of payments are we talking about?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Right. When you say payments, are we talking about things like direct debit, credit card processing, or something else? And what specifically in the database do you focus on the most?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: I see. So you manage the transaction history and use table joins to calculate the totals. How does that interact with the services you build? Do you worry about latency or data consistency when querying those totals?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, well, I'm the Voice Fluency Coach. I'm here to help you explain your ideas clearly and confidently. I'm not going to lecture you. I'll just ask you questions and build on what you say.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Sure. One, practice out loud. Two, use active voice. Three, be precise in your terminology. Just try to explain your ideas in a straightforward way and I'll give you plenty of feedback.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, I hear you. That's pretty common. Have you ever tried preparing a few slides beforehand or practicing in front of a mirror? Some people find that helps a lot.
7. User: Tell me something funny about explaining technical things.
   Agent: Well, I once heard a developer try to explain the world's hardest problem to a manager and ended up just staring into the middle distance for a full three minutes. I mean, the more you dive deep, the more your brain tends to short circuit sometimes, you know?
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Of course. I'll ask you something focused. So, if you're building a payment service and you need to handle failed requests, what kind of retry mechanism would you use to prevent duplicate processing?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah, that's the basic idea. But for payments, you'd probably want to use something like an exponential backoff retry with a timeout to prevent overwhelming the downstream service. It's more nuanced than just sending it again.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: You should focus on structuring your explanations more clearly. I say, try to explain the 'what,' 'how,' and 'why' of your work in a way that's easy for anyone to understand. And remember to practice out loud to build that confidence.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:68786e6a97207644f1eb9abea807b6ffdcba867c7296a90b0e3fdcbfa528dee3` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu | `sha256:f34ba8c18ad2694f4e0cdd08554d3d2e3164220df70c2271bd68f0dce3731094` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
| web | rehearsal-web | `sha256:c5b2d383b21ff7954e2f2166e9f5960a8158fcc3c84ab05ca5eb0fc04a64ec2e` |
