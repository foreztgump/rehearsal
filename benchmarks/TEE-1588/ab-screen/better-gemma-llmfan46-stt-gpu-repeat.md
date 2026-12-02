# Voice benchmark: better-gemma-llmfan46-stt-gpu-repeat

- Run: 2026-12-02T11:18:59+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `rehearsal-b-gemma`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1221.9 | 1452.8 | 20 |
| Speech end to agent `thinking` | 857.2 | 894.5 | 20 |
| Agent EOU delay | 700.3 | 751.2 | 20 |
| Agent STT | 41.0 | 46.0 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 79.9 | 132.2 | 20 |
| Agent e2e (excludes EOU delay) | 283.2 | 548.3 | 20 |
| STT end of speech to last final (direct WS) | 132.9 | 427.4 | 15 |
| STT end of speech to first final (direct WS) | 132.9 | 427.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 30.6 | 36.0 | 10 |
| TTS sentence first audio (direct Kokoro) | 28.6 | 46.3 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1221.9 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 9459.0 of 24463.0 MB, peak sampled 9718.0 MB

| Container | MB |
|---|---|
| kokoro | 1298 |
| nemo-stt | 3036 |
| ollama | 4696 |
| ollama model `rehearsal-b-gemma:latest` size_vram | 3324 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 6 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: No worries, we can start right back in! Back-end engineer, got it.

When you talk about what you do, are you picturing explaining it to a friend, or maybe to someone in management who just wants the big picture? Knowing that helps me tailor the questions.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Okay, payments and databases—that gives me a good starting point.

When you say you build "services that handle payments," what's the biggest chunk of the magic happening there? Like, are you worried about security, or maybe speed? What's the core challenge you solve for the user's money?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm, yeah, keeping track of transactions and joining tables to find totals. That's the mechanics of it.

But let's zoom out just a touch, okay? When you join those tables to find a total, what's the *reason* the user needs that total? Like, is it for an audit trail, or are they checking their balance? What's the *business* need behind that data retrieval? **[markdown, too_long]**
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, I totally get why you'd ask that.

I'm a Voice Fluency Coach. Basically, I'm here to chat with you and help you practice explaining things out loud—whether it's a technical concept, a work project, or just your weekend plans. I'll ask you questions and we'll just talk it through until you feel really confident saying it clearly and naturally.

How does that sound? Ready to jump back into the backend stuff? **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Hmm, I can definitely give you tips, but I feel like it'd be more natural if we kept it conversational, you know? I mean, instead of a list, how 'bout we try something different?

Maybe we could focus on just *one* thing for a bit? Like, if we focus just on describing your payment system, I can give you real-time feedback as you talk, that feels more like practice. What do you think? **[markdown]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh, I hear you. That's so relatable. Those high-stakes conversations can really trip you up, even when you know the material inside and out.

So, when you're in that meeting with senior managers, what usually happens right before you feel that nervousness kick in? Like, is it the silence, or is it the scope of the topic?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] Well, honestly, the funniest part is usually when you try to explain something super complex, like container orchestration, to someone who just keeps nodding really politely while you're going on and on. And you just know they aren't actually following a word, but you keep going anyway.

So, back to those senior managers—when you feel that nerves creeping up, what's one thing you *want* them to walk away understanding about your work, even if you stumble getting there? **[markdown]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure thing. Let's do it.

So, if one of your payment microservices calls another service, and that second service is just slow—say, it times out—what's the difference, in a high-level sense, between implementing a retry mechanism versus just having a hard timeout?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah — that's exactly it, nice. You nailed the basic definitions.

But, just to dig a bit deeper, because this is what matters when talking to managers—if you *only* implemented a retry with no mechanism to detect exponential backoff, what's the biggest potential problem you'd create for the service you're calling? **[markdown]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: No problem at all! I'm glad it helped.

Hmm, so we touched on communication nerves, and we hit a good technical spot with retries. Why don't we pivot back to that initial goal? Can you take a minute and explain your entire payment service responsibility, but this time, pretend you're talking to the Head of Marketing? They know nothing about databases. What do you say? **[too_long]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
