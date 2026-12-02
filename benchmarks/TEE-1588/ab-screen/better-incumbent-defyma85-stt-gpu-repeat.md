# Voice benchmark: better-incumbent-defyma85-stt-gpu-repeat

- Run: 2026-12-02T11:04:56+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1239.8 | 1420.7 | 20 |
| Speech end to agent `thinking` | 863.7 | 915.9 | 20 |
| Agent EOU delay | 697.7 | 715.6 | 20 |
| Agent STT | 40.5 | 44.1 | 20 |
| Agent LLM TTFT | 48.9 | 48.9 | 1 |
| Agent TTS TTFB | 93.1 | 117.8 | 20 |
| Agent e2e (excludes EOU delay) | 301.5 | 480.8 | 20 |
| STT end of speech to last final (direct WS) | 132.3 | 426.8 | 15 |
| STT end of speech to first final (direct WS) | 132.3 | 426.8 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 30.3 | 35.6 | 10 |
| TTS sentence first audio (direct Kokoro) | 32.7 | 41.5 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1239.8 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8365.0 of 24463.0 MB, peak sampled 8624.0 MB

| Container | MB |
|---|---|
| kokoro | 1298 |
| nemo-stt | 3036 |
| ollama | 3602 |
| ollama model `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest` size_vram | 3180 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 7 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: So, when you say you build services that handle payments, could you walk me through, in simple terms, what happens *under the hood* when a customer clicks that "purchase" button on a website? Like, what's your service actually doing? **[markdown]**
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Gotcha. Payments and databases, that's definitely some mission-critical work.

So, when a user hits that 'purchase' button, and we're talking about your services—can you walk me through, step by step, what your system is doing behind the scenes? Try to keep it away from jargon, like talking to, say, a marketing director who just wants to know it works smoothly.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm, yeah, so the database is definitely the record-keeper for everything. Joining tables to find totals makes sense for reporting, for sure.

But when that button gets pressed—the actual *transaction* itself—are you just looking up totals, or is your service actually authorizing or capturing the money somewhere? What's the immediate action your code takes after that user click? **[markdown]**
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, good question. I'm your Voice Fluency Coach. Basically, I'm here to help you practice talking out loud. We'll work on explaining complex things, whether it's your job, a technical concept, or even just telling a story—all while making sure you sound clear, confident, and super precise.

No lecture notes, just real-time conversation. Ready to jump back into payments when you are? **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: [chuckle] You know, I don't really do bullet points, because I prefer keeping things conversational, but I can absolutely give you a couple of quick tips for sounding more confident in our talk.

Honestly, for me, it comes down to slowing down. When we talk about something important, taking a tiny extra beat before answering can make you sound like you know exactly what you're saying. And maybe thinking about *why* you're saying something, rather than just *what* you're saying.

How does that sound? **[markdown]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: I hear you. That's a really common spot to feel yourself tense up, especially with senior folks watching.

What kind of things usually make you feel the most nervous when you're explaining your work to them? Is it the technical depth, or is it more about the pressure of their reaction?
7. User: Tell me something funny about explaining technical things.
   Agent: Hmm, well, I don't really have a perfect anecdote, but I can picture it. I bet sometimes you get so deep into explaining a data model or some API endpoint, and you realize you've been talking for like five minutes straight, and you finally stop, and the senior manager just blinks slowly at you.

[chuckle] You're left in this moment of pure, slightly awkward silence, and you're like, "Uh... so, that's the transaction logic."

How does that hit? Does that kind of moment resonate with what you usually go through? **[too_long]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Absolutely, we can hit that. Let's do it.

So, conceptually, what's the primary difference between implementing a retry mechanism and setting a hard timeout when designing a service that calls an external payment gateway?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: That's accurate on the surface—you nailed the definitions. Retry = try again; Timeout = stop waiting. Nice.

But let's dig just a tiny bit deeper, because this is where the *strategy* comes in. If you have a retry mechanism, what common pitfall or anti-pattern should you be *most* careful about avoiding, especially when dealing with things like payment processing? **[markdown]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well, you've done great with defining concepts like retries and you're already showing a good handle on describing complex workflows like payments.

If you want to keep building that confidence for those high-stakes meetings, maybe we could practice something that requires you to *persuade* someone? Like, if you needed to convince a product manager to change the way your system handles failure states, how would you structure that explanation? **[markdown]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
