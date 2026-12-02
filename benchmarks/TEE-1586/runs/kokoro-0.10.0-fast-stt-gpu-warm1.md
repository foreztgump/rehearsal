# Voice benchmark: kokoro-0.10.0-fast-stt-gpu-warm1

- Run: 2026-12-02T04:17:25+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `74c2d004f0384443b8dcf919ca14a3ced778bc2b`, local untracked: docker-compose.override.yml; harness `74c2d004f0384443b8dcf919ca14a3ced778bc2b`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1486.1 | 2219.6 | 20 |
| Speech end to agent `thinking` | 845.8 | 873.0 | 20 |
| Agent EOU delay | 697.0 | 751.8 | 20 |
| Agent STT | 39.5 | 44.7 | 20 |
| Agent LLM TTFT | 499.1 | 1211.5 | 10 |
| Agent TTS TTFB | 81.3 | 190.9 | 20 |
| Agent e2e (excludes EOU delay) | 584.2 | 1480.8 | 20 |
| STT end of speech to last final (direct WS) | 127.1 | 420.4 | 15 |
| STT end of speech to first final (direct WS) | 127.1 | 420.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 272.8 | 1312.9 | 10 |
| TTS sentence first audio (direct Kokoro) | 39.7 | 106.0 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1486.1 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6987.0 of 24463.0 MB, peak sampled 7246.0 MB

| Container | MB |
|---|---|
| kokoro | 1498 |
| nemo-stt | 3036 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Thanks for chiming in over again. So when you say payments and databases, that's where it gets interesting. Can you break down how one impacts the other? For example, using SQL or NoSQL—and why you choose one over the other.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Okay then back to what you just said about building payment handling services and spending most of your time on the database. Can you tell me something specific? For instance in which language or framework are you currently working when developing these?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Right so you're using SQL for that relational data—that makes sense for keeping track of things like transaction history. And how do you handle concurrent updates or deadlocks when multiple requests hit those sums at the same time?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh yeah right of course I'm your AI coach. We get into practicing speaking clearer more confidently about tricky subjects so you can articulate your ideas precisely and effectively in any professional or everyday setting. So next time just focus on being clear and precise about the details—no need for all that extra context now.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Sure, I can do that. First one practice with yourself or a mirror; it helps build recognition. Second consciously slow down when speaking to reduce the urgeiness and focus on pacing out your thoughts instead of rushing in information so you don't omit details. And finally deliver your ideas by stating the main point first then supporting it with specifics—start with the bigger picture before diving into the nitty-gritty details that'll keep the listener engaged but also make complex ideas much clearer. Try those three out and see how it feels in a bit of time. **[too_long]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Well often that nervousness stems from feeling underprepared or worried about getting yelled at when you present up there. How do you think being over-prepared could help reduce some of that anxiety?
7. User: Tell me something funny about explaining technical things.
   Agent: So I’ll tell you a story. There was this programmer who built an app to record music and it kept crashing all the time but he never told his boss until the app had crashed for 24 hours straight and the boss ended up kicking him out for not keeping honest reports or something like that—it's usually true there's always a funny technical mishap lurking around.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure thing let's test this knowledge; when designing an API service what are the key elements of setting up retry mechanisms that balance reliability against resource drain. What would you explain to a junior dev working on your stack?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm yeah that’s the basic function but when talking about retries you have to specify whether it’s an immediate or delayed backoff—that's the key part where many developers get tripped up. A good explanation would involve setting an exponential backoff strategy with jitter included so other requests don't all hit at once and overwhelm your downstream system, which is way more precise than just saying "send again."
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Oh for sure focusing next on those soft skills—managing up and presenting your output clearly. You could try role-playing a tough Q&A session with yourself or ask a colleague to grill you hard on your projects so you get used to the pressure. That's often where the greatest growth happens in those kinds of scenarios.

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
