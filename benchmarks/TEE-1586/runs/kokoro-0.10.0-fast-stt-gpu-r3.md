# Voice benchmark: kokoro-0.10.0-fast-stt-gpu-r3

- Run: 2026-12-02T02:18:04+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `00b7898ca32b23f2acc125a32c4233d7f161287a`, local untracked: docker-compose.override.yml; harness `00b7898ca32b23f2acc125a32c4233d7f161287a`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1462.5 | 1558.3 | 20 |
| Speech end to agent `thinking` | 841.6 | 890.3 | 20 |
| Agent EOU delay | 696.9 | 754.6 | 20 |
| Agent STT | 37.5 | 44.2 | 20 |
| Agent LLM TTFT | 437.2 | 479.2 | 3 |
| Agent TTS TTFB | 70.4 | 95.0 | 20 |
| Agent e2e (excludes EOU delay) | 558.5 | 640.6 | 20 |
| STT end of speech to last final (direct WS) | 126.0 | 420.0 | 15 |
| STT end of speech to first final (direct WS) | 126.0 | 420.0 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 283.7 | 1327.1 | 10 |
| TTS sentence first audio (direct Kokoro) | 38.3 | 47.1 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1462.5 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6757.0 of 24463.0 MB, peak sampled 7017.0 MB

| Container | MB |
|---|---|
| kokoro | 1278 |
| nemo-stt | 3036 |
| ollama | 2014 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 2 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Ah well thanks for clarifying. So when you say “back-end” are we talking about building and maintaining the infrastructure behind a website or application so users can interact with it? Tell me how that connects to your role.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Right so you focus mostly on payment services and the databases there too. And when you say "build," do you mean developing new features like a user dashboard or more about setting up the core logic for how those things work? Give me some examples from your experience so I can follow along better.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm yeah that’s exactly it you keep track of all transactions in the database and use joins to calculate customer totals. So when you say “join the tables” how do you ensure that the data is always accurate and consistent so there are no errors in those calculations or reports?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh well I’m an AI language model. You can call me your voice fluency coach for spoken practice. My goal is to help you explain things clearly confidently like a real person should when speaking in front of others. No pressure at all just so we get the practice started. Are you comfortable with that? **[ai_disclaimer]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Right I can’t do lists right now but if you want to know my top three things — focus and slow down be yourself always be prepared. So practice speaking in full sentences don't stumble on words or use filler sounds. Take it one step at a time start by building your sentence structure with my feedback.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm yeah that’s totally normal. So what do you feel is the biggest source of that nervousness? Is it the risk of being wrong or something else maybe presenting your ideas clearly or dealing with direct questions?
7. User: Tell me something funny about explaining technical things.
   Agent: Well, I don't have much material. But imagine if you’re trying to explain a complex SQL query to someone who speaks only in emojis. That’s kind of the feeling! [chuckle]
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Uh let’s put it this way: what exactly is the difference between request re-tries and session timeouts versus hard service shutdowns as they apply to your payment services? Explain that back to me in your own words.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Hmm yeah that’s the basic idea but when talking technically you want to be much more precise. When we talk about retries it's an automatic mechanism where the system tries to send the same request multiple times if it fails with a transient error like a connection drop. A timeout, on the other hand, is usually triggered after a predefined time limit without receiving a response, which signals that the upstream service has gone silent or is stuck in a slow state. So you know there's an important distinction between those two concepts. **[too_long]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Next focus would be on structuring your explanations using the pattern we worked through right now. Take some of those concepts about payments and databases you mentioned earlier and try to explain them out loud three different ways for an imaginary audience like a junior dev team, then a product manager, and finally senior management. Start with one and see how it flows.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:e03372023f78f7adea69f09260f80deaf32a3aae6c75c0e014c567709481abb7` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu | `sha256:f34ba8c18ad2694f4e0cdd08554d3d2e3164220df70c2271bd68f0dce3731094` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:c4aa981403f9fcfb003b4946bbd8ee0804c438e3e7e4d1918fac78d3a825684e` |
