# Voice benchmark: control-kokoro-0.5.0-fast-stt-gpu-final2

- Run: 2026-12-02T09:33:27+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `a8c25e54452d4faf6ac3d767d273754c2ac9cc06`, local untracked: docker-compose.override.yml; harness `a8c25e54452d4faf6ac3d767d273754c2ac9cc06`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1111.5 | 1233.7 | 20 |
| Speech end to agent `thinking` | 836.1 | 883.5 | 20 |
| Agent EOU delay | 690.7 | 741.2 | 20 |
| Agent STT | 30.5 | 34.0 | 20 |
| Agent LLM TTFT | 46.3 | 85.9 | 9 |
| Agent TTS TTFB | 85.8 | 171.7 | 20 |
| Agent e2e (excludes EOU delay) | 157.2 | 382.2 | 20 |
| STT end of speech to last final (direct WS) | 126.8 | 420.5 | 15 |
| STT end of speech to first final (direct WS) | 126.8 | 420.5 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 20.3 | 638.1 | 10 |
| TTS sentence first audio (direct Kokoro) | 39.2 | 47.6 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1111.5 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6703.0 of 24463.0 MB, peak sampled 6962.0 MB

| Container | MB |
|---|---|
| kokoro | 1270 |
| nemo-stt | 3036 |
| ollama | 1968 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1590 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Yeah — that's exactly it. Back-end engineer, that sounds like a solid role. So, when you tell people about your work, what are the main things you want them to understand about your day-to-day responsibilities?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Right. So, when you're talking to someone who's not in tech, you'd say the payments service part sounds like something that makes sure people get their money safely, and the database work is the heavy lifting behind that. Does that sound about right?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: So, you're talking about relational databases, like PostgreSQL or MySQL, and you're making sure to use indexes and proper query optimization to keep up with the transaction volume without slow downs?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Mm, yeah, I'm your voice fluency coach. I'm here to help you explain your ideas clearly, confidently, and precisely out loud. So, I ask questions, and you explain the concepts back to me, and we build from there.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: So, here are three things you can try: start by telling your story clearly, focus on using actual examples rather than just abstract concepts, and practice talking to imaginary audiences to get used to projecting confidence.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that's really common. You know, there's a difference between talking to a peer and talking to senior management. When you present to them, instead of just showing them the code, focus on the business impact—how your work ties directly to the company's goals and bottom line. That'll make you sound much more authoritative, I think.
7. User: Tell me something funny about explaining technical things.
   Agent: I've got one. When you're explaining a complex algorithm to someone who doesn't code, it's like trying to describe the instruction manual for an engine using only simple analogies; you've got to really strip it down to the essentials without losing the key function. It takes a lot of patience and a good sense of timing, don't it?
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: So, in the context of building payment services, how do you set up a retry mechanism to handle temporary network failures, and what's the ideal timeout setting for a payment transaction?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah, that's the basic concept. But you have to be more specific, don't you? You need to factor in things like exponential backoff for retries and ensure your timeout is generous enough to account for real-world network latencies, especially in cross-region payments.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: So, I'd recommend working on articulating the 'why' behind your decisions. Don't just state 'what' you did; always be prepared to explain the business context and the trade-offs you considered. That's what really sets a senior engineer apart.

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
