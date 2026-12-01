# Voice benchmark: master-better-stt-gpu

- Run: 2026-12-01T22:32:27+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `2996b7c51f4ceb96f3ce5c236b4ffb139ff769ac`, local untracked: docker-compose.override.yml; harness `86a8f89ca396c1c346fff92d56e543a1157ca95e`
- LLM tier: **better** `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1644.7 | 1949.5 | 20 |
| Speech end to agent `thinking` | 847.6 | 909.2 | 20 |
| Agent EOU delay | None | None | 0 |
| Agent STT | None | None | 0 |
| Agent LLM TTFT | 588.3 | 628.1 | 20 |
| Agent TTS TTFB | 79.7 | 123.3 | 69 |
| Agent e2e (excludes EOU delay) | None | None | 0 |
| STT end of speech to last final (direct WS) | 132.6 | 426.7 | 15 |
| STT end of speech to first final (direct WS) | 132.6 | 426.7 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 311.6 | 327.4 | 10 |
| TTS sentence first audio (direct Kokoro) | 37.3 | 43.2 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1644.7 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8639.0 of 24463.0 MB, peak sampled 8967.0 MB

| Container | MB |
|---|---|
| kokoro | 1378 |
| nemo-stt | 3036 |
| ollama | 3524 |
| ollama model `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest` size_vram | 3122 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop; 4 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, sorry! We were just chatting about it.

But circling back a moment—you mentioned building payment services and spending time on the database. Hmm, when you're working with payments specifically, what are some of the biggest technical hurdles or considerations you usually have to tackle? Like, security, scalability, or something else entirely?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, so it sounds like payment processing is your wheelhouse.

When we talk about handling actual money—payments—the security part always comes to mind first. Can you walk me through how much emphasis there is placed on things like PCI compliance or general data encryption when you're designing those services?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Right, so tracking the transaction history in the database and then aggregating that data by joining tables for reporting—that makes perfect sense.

When you say "join the tables," are you talking about complex SQL joins, or is there also a lot of that logic happening at the application layer using whatever framework you're on?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, good question. I'm actually a Voice Fluency Coach.

Basically, my job is to help folks like you—to get really comfortable explaining complex ideas out loud. We'll just chat, but the main goal is for me to keep asking you questions so that you can practice articulating exactly what you do, how it works, and why it matters, all while sounding natural and confident. How does that sound?
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Well, I actually don't have a set list of tips like that, because I think the best way to learn is messy practice! But if I had to give you one thing right now, it would be this: just keep explaining stuff out loud.

When we talk about sounding confident, honestly? It usually comes down to knowing your material so well that you don't *have* to plan every word in advance. We'll work on making your explanations flow naturally. **[markdown]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh, I hear you. That is such a common feeling—the stakes feel higher with management, right? It can be daunting.

So, when you picture explaining something complex like your database work to a senior manager, what part of the process usually trips you up the most? Is it translating the 'how' into 'why,' or maybe just speaking about the technical jargon?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] Well, I don't have any instant jokes on hand...

But honestly, one thing that always seems to happen when people *do* explain technical stuff is they get really caught up in the weeds with acronyms and jargon. It's like having a secret code language that only other engineers speak! You gotta remember to pause after dumping all those terms and see if you can bring it back down to something anyone can follow. **[markdown]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Okay, let's shift gears a bit then. Retries and timeouts—that’s key when services talk to each other without proper guardrails.

So, if your payment service fails to connect to an external bank API because of a temporary network blip, what's the critical difference in how you should architect the retry mechanism versus just setting a hard timeout?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah — that's exactly right on the basic definition. You got the core difference down.

But since we're talking about systems that handle money—things *really* sensitive—can you elaborate just a bit more? If a request fails because of an external service, should retries always be instant, or do you ever build in some kind of strategic delay? **[markdown]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well, since we nailed the technical concept with the retry strategy, maybe we can pivot back to those management presentations for a bit?

If senior managers are always asking about business impact—the *why* behind the database changes or service builds—how would you reframe that deep dive into join logic so it speaks directly to things like reducing operational overhead or improving reconciliation time? **[markdown]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:a602988960e27fd07a178dced19b6f65ddbca77b96fbc5b313187960459c4c1d` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:7d6bf31d6013d33d8d2c29a85dfc70feab4d744615f4b4b9e996f272285938ba` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:fc67c3d8be289ba6e61931f540d94bfa39970ef0b2ba0a2c4186ccc4d30a99af` |
