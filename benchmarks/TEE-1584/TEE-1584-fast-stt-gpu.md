# Voice benchmark: TEE-1584-fast-stt-gpu

- Run: 2026-12-02T00:42:36+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `8c42a182e804c7192c6b05d9af55664f532d892b`, local untracked: benchmarks/TEE-1584/mid-session-swap.json, docker-compose.override.yml; harness `8c42a182e804c7192c6b05d9af55664f532d892b`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1542.6 | 3443.8 | 20 |
| Speech end to agent `thinking` | 840.2 | 889.2 | 20 |
| Agent EOU delay | 693.4 | 754.5 | 20 |
| Agent STT | 39.5 | 48.1 | 20 |
| Agent LLM TTFT | 398.4 | 2120.5 | 5 |
| Agent TTS TTFB | 74.5 | 171.4 | 20 |
| Agent e2e (excludes EOU delay) | 612.9 | 2530.4 | 20 |
| STT end of speech to last final (direct WS) | 125.9 | 420.4 | 15 |
| STT end of speech to first final (direct WS) | 125.9 | 420.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 310.0 | 1489.9 | 10 |
| TTS sentence first audio (direct Kokoro) | 41.8 | 115.9 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1542.6 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6851.0 of 24463.0 MB, peak sampled 7111.0 MB

| Container | MB |
|---|---|
| kokoro | 1352 |
| nemo-stt | 3054 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: So no problem at all! I'm happy to help you sharpen how you explain your role and those complex areas like payments and databases. So tell me again where you’d like to start? Maybe something specific you were working on recently?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Right, so most of your focus is building payment services and spending a good bit of time on the database stuff. Okay. So when you say those services for payments, what does that actually entail in terms of how they communicate with each other or with the rest of the system?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah—that's exactly it. So you’re using SQL joins across multiple transaction tables to aggregate data and calculate totals in real-time. That sounds like solid relational modeling for tracking payment history with proper normalization, right? How do you ensure that those queries remain performant as the tables grow larger over time?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Mm, yeah. I’m Gemma 4, a Large Language Model developed by the Google DeepMind team. And my purpose is to be your spoken practice partner; to help you articulate ideas clearly and confidently in a natural conversation. So we can start practicing your explanations now since that's what you asked for earlier? **[ai_disclaimer]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Sure thing! One is practice regularly, so keep talking to yourself or recording your answers. Two involves focusing on one concept at a time instead of trying to cram everything into one long answer. And finally, speak slowly; that helps you deliver clearer and more deliberate words. See how that works for you—try saying something complex out loud using those tips.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh totally understandable. That’s a very common thing with technical details that need to translate into business outcomes, so don't stress about it! When you're going to present something important, remember your audience—managers care most about the impact on revenue or process flow rather than all the nitty-gritty SQL syntax. Try framing your database work in terms of efficiency gains or cost savings instead of just talking about table joins and indexes.
7. User: Tell me something funny about explaining technical things.
   Agent: Hmm, well one classic example is when you try to explain how a complicated software system works using only analogies related to mundane objects, like describing microservices as little departments in an office building, which sometimes sounds absurdly funny if done right. It gets funnier the more abstract the comparison becomes, I guess!
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure thing. So when dealing with external API calls that need to happen quickly—say for a payment service—what's the practical difference between configuring automatic retry logic versus implementing manual timeout settings, especially in terms of handling transient network failures?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah — that’s exactly it. Retry means the system attempts to send the same request repeatedly until one succeeds, while timeout sets a hard limit on how long the client will wait before giving up and declaring failure; so no more than the specified duration unless you override it with some compensation mechanism like exponential backoff to handle retries properly. That's just standard practice in service development right?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well, based on our talk and your tendency to explain concepts clearly, maybe focus next on practicing setting clear boundaries when explaining technical risks—showing managers the potential impact of failure rather than just listing out the code details. That seems like the natural next step for building management confidence, you know?

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent:tee1584 | `sha256:beb23a72352a8586009593d684ed171163a32248186f6c53f61d66ffa065c3af` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
