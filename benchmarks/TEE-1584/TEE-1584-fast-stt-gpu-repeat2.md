# Voice benchmark: TEE-1584-fast-stt-gpu-repeat2

- Run: 2026-12-02T02:58:41+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`, local untracked: benchmarks/TEE-1584/TEE-1584-better-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-better-stt-gpu.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-fixtures.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu-repeat.md, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.md, benchmarks/TEE-1584/mid-session-swap.json, docker-compose.override.yml; harness `d9ed24a1477a540ef8a9dfba983b03b5326e1dae`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1426.8 | 1593.3 | 20 |
| Speech end to agent `thinking` | 841.4 | 898.0 | 20 |
| Agent EOU delay | 690.0 | 745.8 | 20 |
| Agent STT | 29.0 | 39.0 | 20 |
| Agent LLM TTFT | 406.1 | 439.0 | 2 |
| Agent TTS TTFB | 72.2 | 98.6 | 20 |
| Agent e2e (excludes EOU delay) | 480.9 | 624.0 | 20 |
| STT end of speech to last final (direct WS) | 126.5 | 420.3 | 15 |
| STT end of speech to first final (direct WS) | 126.5 | 420.3 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 292.6 | 310.0 | 10 |
| TTS sentence first audio (direct Kokoro) | 39.0 | 80.1 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1426.8 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6853.0 of 24463.0 MB, peak sampled 7113.0 MB

| Container | MB |
|---|---|
| kokoro | 1352 |
| nemo-stt | 3056 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, for sure — let's get into it! First things first, since you mentioned payment services—when you build those services, are you building the actual API endpoints and business logic yourself?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, that's exactly right. So when you focus on the databases, what is the main purpose of storing the payment data in there, besides just keeping track of transactions? Is it for auditing or something more complex?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah — that's exactly it, nice. So when you join tables to get those totals, are there any specific challenges with data integrity that come up often? For example, how do you ensure that once an entry is in the database, no other process can alter it until a transaction is fully complete?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh — well, I'm your Voice Fluency Coach. We're gonna work on explaining ideas clearly so you sound more confident when communicating. You know, building confidence in speaking about technical stuff is important for your career path. That’s it. Let’s keep going! So back to those database security concerns... **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Mm, the main thing is practicing out loud—get comfortable with yourself articulating these concepts without hesitation. I'd add in being ready to explain things in simple terms as well; that shows real mastery. And practice explaining your work to people outside tech sometimes, so you can adjust your tone and pace for different audiences.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Yeah — totally understandable. The key is breaking down that complex information into a clear roadmap. For instance, instead of dumping technical details on them, focus on the business impact—how does this feature make money or save time? Then, you can use those SQL joins and architecture details as backing proof during Q&A if they dig deeper.
7. User: Tell me something funny about explaining technical things.
   Agent: [laugh] okay, that’s actually good. So I once tried to explain distributed systems to my grandma; she just kept asking if the server ate the food. It really highlights how we often forget to tailor our language to our audience.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Of course. Say this out loud for me: When designing payment services, what is the primary goal of setting both retries and timeouts correctly within a system with eventual consistency? What do you mean by that when explaining it?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah, that’s basically true, but there’s more to the story. The actual goal of setting those correctly is to avoid compounding state changes; you don't want an operation succeeding once and then retrying incorrectly causing further failures or duplicates. It stops the cascading errors, so try explaining it like that next time.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well, focus on explaining tradeoffs—how every technical choice has both pros and cons in terms of risk, cost, and latency for your listeners. That'll really boost your confidence. We can also look at articulating architectural migration plans or code review feedback next time if you want to tackle that.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent:tee1584 | `sha256:fe228d0aab86e7ec24ae57e78270caeee737d09310a7a822cefed9521c36af8a` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
