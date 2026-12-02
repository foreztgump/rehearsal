# Voice benchmark: control-kokoro-0.5.0-fast-stt-gpu-warm1

- Run: 2026-12-02T04:31:46+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `74c2d004f0384443b8dcf919ca14a3ced778bc2b`, local untracked: docker-compose.override.yml; harness `74c2d004f0384443b8dcf919ca14a3ced778bc2b`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1499.7 | 1623.0 | 20 |
| Speech end to agent `thinking` | 854.0 | 904.8 | 20 |
| Agent EOU delay | 694.7 | 747.8 | 20 |
| Agent STT | 40.0 | 49.4 | 20 |
| Agent LLM TTFT | 358.2 | 416.4 | 4 |
| Agent TTS TTFB | 79.4 | 150.3 | 20 |
| Agent e2e (excludes EOU delay) | 567.9 | 734.9 | 20 |
| STT end of speech to last final (direct WS) | 125.8 | 429.5 | 15 |
| STT end of speech to first final (direct WS) | 125.8 | 429.5 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 278.1 | 1316.4 | 10 |
| TTS sentence first audio (direct Kokoro) | 46.6 | 69.3 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1499.7 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 7159.0 of 24463.0 MB, peak sampled 7543.0 MB

| Container | MB |
|---|---|
| kokoro | 1330 |
| nemo-stt | 3036 |
| ollama | 2014 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Well, I get it. So you focus on payments services and database work. When you mention building those systems, have you thought about using a specific cloud provider like AWS or Azure? And how did that affect your team's ability to deploy services quickly?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: So when you're talking about those payment services you mentioned, can you explain how transactional integrity is maintained at scale while spending so much time in the database? How do you account for potential deadlocks or race conditions there?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm, yeah, that's one way you describe it. But just making sure we use the right terminology. Do you mean using SQL transaction blocks or perhaps something more relational like PostgreSQL? Tell me how your team structures that ledger data across different services?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, for sure — I'm your Voice Fluency Coach. Basically, I help you practice talking things out loud so you can explain your ideas clearly and confidently in any setting. We just focus on speaking naturally and precisely.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: I don't have a specific list right there, but generally I always recommend focusing on clear structure—say exactly what you mean—and using conversational intonation instead of monotone delivery. That usually makes speaking sound much smoother.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that's a very common barrier. So when facing up to those managers, what do you find yourself worrying about most? Is it the technical jargon or maybe the lack of visibility into how they will react to your ideas?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] that’s a great question. I think the funniest thing is when you try to explain a complex algorithm using only analogies. It's like trying to describe quantum physics by pointing at magnets and telling people they are "superposition"—it just doesn't compute.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure, let’s test that understanding then. In a microservices context, what’s the best practice for implementing exponential backoff when dealing with service retries to prevent overwhelming downstream systems during repeated failures? Take your time and explain it in detail.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah, that’s the mechanism—the request goes out again if it fails, and the timeout is just the wall clock stopping the wait. But when you talk about exponential backoff, what are you doing with those retry attempts in relation to each other? Are you increasing the delay incrementally between subsequent retries?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: So build on this—next time let's look at how to structure a technical presentation. Focus on keeping slides minimal and using visual aids over dense text. Have you ever done doing a practice run with friends or family for mock Q&A sessions?

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:e03372023f78f7adea69f09260f80deaf32a3aae6c75c0e014c567709481abb7` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu | `sha256:f34ba8c18ad2694f4e0cdd08554d3d2e3164220df70c2271bd68f0dce3731094` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:c4aa981403f9fcfb003b4946bbd8ee0804c438e3e7e4d1918fac78d3a825684e` |
