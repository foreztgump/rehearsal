# Voice benchmark: TEE-1584-fast-stt-gpu-repeat

- Run: 2026-12-02T02:46:38+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`, local untracked: benchmarks/TEE-1584/TEE-1584-better-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-better-stt-gpu.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.md, benchmarks/TEE-1584/mid-session-swap.json, docker-compose.override.yml; harness `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1472.7 | 1744.8 | 20 |
| Speech end to agent `thinking` | 838.5 | 887.3 | 20 |
| Agent EOU delay | 695.2 | 741.4 | 20 |
| Agent STT | 36.5 | 44.2 | 20 |
| Agent LLM TTFT | 437.2 | 488.1 | 9 |
| Agent TTS TTFB | 80.5 | 181.1 | 20 |
| Agent e2e (excludes EOU delay) | 560.2 | 813.4 | 20 |
| STT end of speech to last final (direct WS) | 126.0 | 428.4 | 15 |
| STT end of speech to first final (direct WS) | 126.0 | 428.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 307.2 | 1369.3 | 10 |
| TTS sentence first audio (direct Kokoro) | 38.3 | 55.2 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1472.7 ms, n=20, 0 failed turns).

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
| kokoro | 1350 |
| nemo-stt | 3056 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 2 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Mm, yeah, sounds right. So basically managing those payment services and working heavily with relational or NoSQL databases, hmm? Tell me more about one project you worked on recently concerning payments—how did the team structure the API access layer there?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Okay so if you were explaining this to someone who wasn't technical, how would you phrase it simply? Give me your best crack at it right away.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Nice. That makes sense—you use SQL joins on transaction tables to calculate payment aggregates after storing data in Postgres. But how do you think that approach would change if the volume increased by ten times over next quarter?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Well I'm Gemma 4, the Large Language Model developed by Google DeepMind. And I’m here to give you a coach-like experience. We just practiced explaining things out loud; I help people practice speaking clearly and confidently. So we’re working on your spoken fluency. Make sense? **[ai_disclaimer]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Yeah that would be interesting. One is to use stronger verbs in your sentence structure instead of relying too much on adverbs; the action should carry the load. You know, I’m also working on focusing eye contact when you speak to avoid looking down or darting around. And finally so practice it out loud a few times a day by recording yourself and listening back—you’ll spot your body language cues more easily that helps build in confidence.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm yeah that's totally fair. Honesty is the first step though. So maybe you could start by outlining the main conclusion right upfront rather than diving into technical details before they ask? That way your managers don't get lost and I focus on keeping the explanation high level then getting down there when asked.
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] okay so, you know that sometimes explanations end up sounding like a really drawn-out Wikipedia entry with too many nested commas—it’s my favorite kind of humor I guess, so it makes them actually slow down and pay attention.] Tell me if that lands okay for your style.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Alright I can do that. So imagine you have a microservice making an external API call and the response time is highly variable—what's the most effective strategy for handling both retries and setting appropriate timeouts to avoid cascading failures, actually? Take your time and try explaining what you’d build there in plain language.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm yeah that gets the basic concept across—retry is trying again, timeout is stopping when things slow down—but focusing on *exponential backoff* for retries and setting timeouts based on historical latency rather than fixed values really keeps those systems from collapsing under high load, you know? The system shouldn't just keep hammering a failing endpoint. **[markdown]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Since we talked payments and now we've discussed communication strategies where you need to be clear about technical concepts—maybe practice explaining complex database architectures or system design principles out loud for your managers would be the most beneficial next step. It builds both confidence speaking and precision with technical details simultaneously. What do you think?

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent:tee1584 | `sha256:fe228d0aab86e7ec24ae57e78270caeee737d09310a7a822cefed9521c36af8a` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
