# Voice benchmark: master-fast-stt-gpu

- Run: 2026-12-01T22:07:21+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `2996b7c51f4ceb96f3ce5c236b4ffb139ff769ac`, local untracked: docker-compose.override.yml; harness `86a8f89ca396c1c346fff92d56e543a1157ca95e`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1512.5 | 1732.2 | 20 |
| Speech end to agent `thinking` | 841.8 | 902.3 | 20 |
| Agent EOU delay | None | None | 0 |
| Agent STT | None | None | 0 |
| Agent LLM TTFT | 475.9 | 522.3 | 20 |
| Agent TTS TTFB | 79.1 | 128.7 | 52 |
| Agent e2e (excludes EOU delay) | None | None | 0 |
| STT end of speech to last final (direct WS) | 125.8 | 420.0 | 15 |
| STT end of speech to first final (direct WS) | 125.8 | 420.0 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 281.5 | 306.6 | 10 |
| TTS sentence first audio (direct Kokoro) | 60.6 | 96.7 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1512.5 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6859.0 of 24463.0 MB, peak sampled 7119.0 MB

| Container | MB |
|---|---|
| kokoro | 1378 |
| nemo-stt | 3036 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Okay — so your focus is on payments and handling databases for those services. Right, let's take that into account. When you build payment features—like using something like Stripe or Square—what are the key security considerations when developing those new features? And for the database side—how do you make sure that data stays secure both when it's sitting there and also while it moves around in transmission?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: I see — so building payment-handling services and focusing heavily on the database, yeah. When you say securing those payments, what specific methods do you use to ensure things like PCI compliance or data encryption are managed correctly through your development pipeline? And for the databases—what kind of security measures are in place regarding access control and data governance there?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm, so you’re keeping a list of all the transactions and using SQL JOINs to aggregate the totals out of the multiple tables in your relational database? Yeah — that makes sense for totaling things up. When you combine those tables, what steps do you take specifically inside the query language to prevent reading or altering only the data required for that specific report?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Mm, well — I’m Gemma 4. I was developed by the Chromia team; I'm an open weights Large Language Model which means so many folks can build on top of me. As for what I'm here to do—I'm your coach in spoken fluency—to help you explain ideas clearly, confidently and precisely when we talk about things like back-end engineering or anything else professional. **[ai_disclaimer]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: So one thing is to prepare your explanations really well; practice them out loud in front of the mirror until you feel you can talk through every detail smoothly. Then, practice listening carefully while you speak; make sure what you're saying matches what people are actually asking so there’s no room for confusion. And honestly, most importantly—don't fear being wrong when practicing; just treat it as a lesson and get back to working on your fluency moving ahead.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Yeah — that’s totally common. So what I’d suggest is focusing on delivering clear and concise value first—get straight to the point with the main takeaway before diving into smaller details. Then, frame your explanations around impact; talk about how those technical decisions affect the business bottom line or project timeline rather than just describing the code itself. And lastly, prepare for questions proactively; anticipate what management will ask in terms of resource allocation and risk assessment—just be ready to connect your technical work directly to their priorities.
7. User: Tell me something funny about explaining technical things.
   Agent: Hmm — well, I once had a developer explain how an API endpoint actually works to a non-technical manager. He used analogies of the road and the speed limit signs and it only took five minutes but ended up being funnier than most slides in his presentation.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure — so I’ll ask you one thing—when dealing with a microservice that relies on an external service, what are the main downsides of setting aggressive retry limits versus allowing longer waits for more stable systems?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah — that’s right; one just repeats the action, but another prevents system freezes by stopping further attempts if it’s clearly dead in its tracks. But the downside comes when you don't configure exponential backoff or introduce jitter—retry storms can overload an already struggling service and actually slow down recovery instead of speeding it up for systems that have experienced transient failures.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: So, definitely keep drilling the connection between technical detail and business context; focus on making sure you can translate architecture into impact fluently in your weekly or monthly reports. And since we talked about building confidence—keep those practice sessions going so that explanation comes naturally every time you see the need to talk tech at a senior level.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:a602988960e27fd07a178dced19b6f65ddbca77b96fbc5b313187960459c4c1d` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:7d6bf31d6013d33d8d2c29a85dfc70feab4d744615f4b4b9e996f272285938ba` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:fc67c3d8be289ba6e61931f540d94bfa39970ef0b2ba0a2c4186ccc4d30a99af` |
