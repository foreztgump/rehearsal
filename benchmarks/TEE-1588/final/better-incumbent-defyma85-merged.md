# Voice benchmark: better-incumbent-defyma85-merged

- Run: 2026-12-02T12:33:00+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`, local untracked: docker-compose.override.yml; harness `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`
- LLM tier: **better** `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1237.5 | 1358.2 | 20 |
| Speech end to agent `thinking` | 843.0 | 876.6 | 20 |
| Agent EOU delay | 699.5 | 755.5 | 20 |
| Agent STT | 41.0 | 45.0 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 98.5 | 111.9 | 20 |
| Agent e2e (excludes EOU delay) | 304.4 | 423.5 | 20 |
| STT end of speech to last final (direct WS) | 126.3 | 420.7 | 15 |
| STT end of speech to first final (direct WS) | 126.3 | 420.7 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 30.1 | 704.6 | 10 |
| TTS sentence first audio (direct Kokoro) | 41.7 | 113.0 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1237.5 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8381.0 of 24463.0 MB, peak sampled 8640.0 MB

| Container | MB |
|---|---|
| kokoro | 1314 |
| nemo-stt | 3036 |
| ollama | 3602 |
| ollama model `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest` size_vram | 3180 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 4 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, I think we covered that, but I'm happy to run through it again! So, you build services that handle payments and you're really deep in the database stuff.

To keep digging in, let's focus on the process. When a user tries to make a purchase, what's the very first thing your service has to validate or check before it even talks to a payment processor? Walk me through that initial handshake.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Okay, so payments and databases. Got it.

When we talk about "services" in this context, are we talking about building standalone APIs, or are these more integrated pieces that talk to other company systems? What's the typical architecture like for one of these payment services you build?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Right, the database is your source of truth for transactions, and you pull the totals by joining tables. That sounds solid.

But when you're joining those tables to calculate a total—say, to make sure the amount charged matches what was supposed to be charged—are you just running a simple SQL query, or is there more logic built around the joins?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, I totally get why you'd ask that. So, well, I'm your Voice Fluency Coach.

Basically, I'm here to be a speaking practice partner. We'll work on getting you to explain your ideas—whether it's about engineering, business stuff, or just everyday things—more clearly, more confidently, and with the right precision when you say it out loud.

So, how's that for an intro? Ready to jump back into those transactions? **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: You know, while I can give you a list, I think it'd be way better if we just practiced it. But, if you want a couple quick things to chew on, I'd say focusing on slowing down your pace, using deliberate pauses, and really filling out your explanations—like taking time to explain the *why* behind a technical choice—will really help.

So, does that resonate? Or would you rather we just tackle the payments process again? **[markdown]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that's a really common feeling, actually. Those high-stakes conversations can make anyone stumble a bit.

What usually happens when you get nervous in those meetings? Does your pace speed up, or do you find yourself using filler words more?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] Well, sometimes I think of these stories where someone gets so deep into explaining a niche technical detail—like talking about transaction isolation levels—that they just completely lose track of where they started. It gets into that zone where you're basically narrating the internal workings of a database to people who just want to know if the website will actually load.

So, does that ring a bell? Or are you ready to tackle another scenario for explaining your back-end work?
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure thing. Let's warm up your technical recall with something practical.

If your payment service calls an external API, and that API starts returning timeouts, what's the key concept you'd implement to handle that gracefully, and what's the main risk if you don't implement it correctly?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah, you nailed the definitions there. Retry sends it again, and timeout stops waiting. Nice.

But, since we're talking about payments, let's dig a little deeper into the *pattern*. When you're implementing a retry mechanism for a payment failure, what's the critical guardrail you *must* put on it, otherwise, you could accidentally double-charge someone? What kind of backoff strategy do you need? **[markdown, too_long]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well, for next, I think you've got a solid handle on defining concepts and describing processes like retries.

Maybe we should pivot a little bit. How about we tackle *risk communication*? Let's pretend you found a major bug—something that could impact payments, maybe. How would you explain that bug, its impact, and your proposed fix to a non-technical stakeholder, like a marketing manager? **[markdown]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:c858d76d37e4d75446894f6bca07903d1dec920cf955d1d24264a40d744eea15` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
