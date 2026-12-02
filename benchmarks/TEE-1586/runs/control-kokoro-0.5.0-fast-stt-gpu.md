# Voice benchmark: control-kokoro-0.5.0-fast-stt-gpu

- Run: 2026-12-02T00:17:55+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `00b7898ca32b23f2acc125a32c4233d7f161287a`, local untracked: docker-compose.override.yml; harness `00b7898ca32b23f2acc125a32c4233d7f161287a`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1507.9 | 1684.6 | 20 |
| Speech end to agent `thinking` | 839.5 | 872.2 | 20 |
| Agent EOU delay | 695.7 | 744.5 | 20 |
| Agent STT | 35.0 | 41.0 | 20 |
| Agent LLM TTFT | 417.9 | 518.4 | 10 |
| Agent TTS TTFB | 104.3 | 155.7 | 20 |
| Agent e2e (excludes EOU delay) | 664.1 | 849.8 | 20 |
| STT end of speech to last final (direct WS) | 127.2 | 419.9 | 15 |
| STT end of speech to first final (direct WS) | 127.2 | 419.9 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 295.8 | 1328.7 | 10 |
| TTS sentence first audio (direct Kokoro) | 45.4 | 145.1 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1507.9 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6769.0 of 24463.0 MB, peak sampled 7029.0 MB

| Container | MB |
|---|---|
| kokoro | 1290 |
| nemo-stt | 3036 |
| ollama | 2014 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 2 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, of course. When we talk about being an AI language model with blockchain knowledge like Gemma 4 you're talking about the foundational layer that everything else is built on really. It’s where all data structures are stored and operations happen on top of those structures using Datalog and other relational algebra concepts to query data efficiently for better performance **[ai_disclaimer]**
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: So you focus heavily on building out those payment processing microservices and optimizing the SQL or NoSQL queries against the core tables? What's your main objective when tackling a complex query? For instance?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah — that’s exactly it. And using joins effectively is super important for aggregating data over time. But you mentioned something about real-time constraints when you query those totals? What happens if that table becomes massive or latency spikes?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, right — I'm Gemma 4. I was developed by the larger team behind Google DeepMind. I’m an open-weights model, so my goal is basically to process information coming in—whether it’s text or images—and generate accurate, coherent responses for you based on that context and my training data. **[expected_content_missing]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Well — one thing, practice talking about your work out loud a lot so you get comfortable with the terminology in front of time. Two, record yourself practicing explanations and listen—it helps identify where we can smooth things over or articulate better. And three, remember that confidence is more about conviction than just being naturally sure; it's backing up what you say with solid proof from your experience.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah — that’s totally normal. You know the pressure—they’re usually demanding a clear, concise overview rather than deep technical dives. So try simplifying your findings down to high-level business impact first; start with the 'so what' before jumping into the 'how.' How does that feel?
7. User: Tell me something funny about explaining technical things.
   Agent: Honestly, I’d say it's like trying to explain a complicated recipe using only hand gestures and vague pointers—you can get the right ingredients in, but you have no idea exactly where the spoon belongs in the bowl. [laugh] It just takes practice to find that balance, though.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure. When dealing with high-traffic APIs—like those payment endpoints you build—what’s the key difference between a timeout error and a retryable failure in terms of engineering strategy?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah — that gets me in exactly the right ballpark—a timeout is often a dead stop based on duration, whereas retries acknowledge a failure and queue the attempt up for later execution when conditions might be better. The strategy differs; you handle timeouts with a circuit breaker or bulkheads to prevent cascading failures, but retries require exponential backoff so you don't overwhelm a struggling service again.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: So I'd advise focusing on structuring your explanations for different audiences—the technical layer versus the business implications—and practicing those high-level summaries to keep managers engaged. And always keep seeking ways to simplify complexity when presenting results. Keep building out that confidence one piece of clear communication at a time.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:da2e14339305a9db10236a3e011fca2dcfbe7f48521dc300d31c7b0fc86ff89b` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu | `sha256:f34ba8c18ad2694f4e0cdd08554d3d2e3164220df70c2271bd68f0dce3731094` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:c4aa981403f9fcfb003b4946bbd8ee0804c438e3e7e4d1918fac78d3a825684e` |
