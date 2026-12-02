# Voice benchmark: qwen35-4b-heretic-optin-2

- Run: 2026-12-02T14:16:18+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`, local untracked: docker-compose.override.yml; harness `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`
- LLM tier: **better** `job3-qwen4b`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1286.5 | 1468.1 | 20 |
| Speech end to agent `thinking` | 850.7 | 891.5 | 20 |
| Agent EOU delay | 701.6 | 747.6 | 20 |
| Agent STT | 42.0 | 46.0 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 82.2 | 114.5 | 20 |
| Agent e2e (excludes EOU delay) | 337.3 | 529.8 | 20 |
| STT end of speech to last final (direct WS) | 132.5 | 426.9 | 15 |
| STT end of speech to first final (direct WS) | 132.5 | 426.9 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 58.3 | 105.1 | 10 |
| TTS sentence first audio (direct Kokoro) | 47.1 | 83.8 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1286.5 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8145.0 of 24463.0 MB, peak sampled 8404.0 MB

| Container | MB |
|---|---|
| kokoro | 1442 |
| nemo-stt | 3036 |
| ollama | 3238 |
| ollama model `job3-qwen4b:latest` size_vram | 2929 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 4 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, for sure — let's get into it. Back-end engineers are like the silent conductors of everything online; you're making sure all those pieces actually move and make sense.

So, if we had to describe your day in one sentence without using jargon, how would you put that? Maybe start with what you're building or fixing right now?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah — so payments and databases are your main focus? That makes sense; those are critical pieces for any system we want to trust.

And if you could pick one thing from your day to explain right now, what would that be? Is it more about designing the database structure, or maybe optimizing how fast a payment transaction goes through?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Ah, okay — so you're using SQL joins to aggregate transaction data for reporting? That's actually pretty standard work.

Just to make sure we use clear terms: are you pulling data from multiple tables (like orders and line items) to calculate a single total? And what kind of reports or dashboards does that feed into?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: [chuckle] Ah, good question — let's clear that up first.

I'm your voice fluency coach, here to help you speak clearly and confidently about anything, from tech topics to everyday work stuff. My job is to get you talking through ideas out loud, helping you find just the right words without getting stuck or sounding unsure.

So if you want to practice explaining what you do as a back-end engineer, we can absolutely start there — but only if you're ready to share a bit more about it. What part of your job feels like the one thing you'd want to tell someone? **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: [chuckle] Okay, here are three quick ways to sound more confident when you speak:

First, try to keep your sentences short and focused. Long, winding thoughts can make you lose track, so breaking things down helps you stay clear.

Second, pause before you answer if you need a second. That little moment of thinking doesn't mean you're unsure; it just means you're gathering your thoughts properly.

Third, own your mistakes right away. If you slip up, just say it and move on. People appreciate honesty more than perfection anyway.

How does that sound to you? **[too_long]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: [chuckle] Mm, yeah — that is totally normal. Senior managers often have a lot on their plate, so it's easy to feel like you're running in fast forward while they are just watching the clock.

The key isn't trying to sound like them; it's making sure your point lands clearly without them having to ask "what did you mean?"

So, when you talk to them, what usually feels hardest? Is it getting started because you don't want to look foolish, or is it the part where you have to explain a technical detail that might sound boring to them? **[too_long]**
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] Oh, honestly — the funniest part is usually when I try to explain a concept and end up sounding like I'm reading a manual instead of having a conversation.

Like, you know how people say "it's in the backend"? Well, we all do that, but sometimes I'll start talking about database indexes or ACID properties, and suddenly my own voice sounds like a robot reciting a script.

It's weird because everyone understands the frustration of it — trying to make complex things simple without losing the nuance.

So, when you think about explaining tech stuff to non-tech people, what's one thing that usually trips you up? **[too_long]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: [chuckle] Okay, let's try a quick technical spot-check.

So, imagine your app tries to send a payment request, but the database doesn't answer for five seconds. Do you just wait forever until the server dies, or do you stop waiting after a specific amount of time and then try again later?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: [chuckle] Yeah — that is exactly right. You stop the clock after a set period (the timeout) and then schedule a new attempt (the retry). That pattern keeps your service responsive without hanging forever.

So, to make sure you're clear on this: when you design that flow, do you try multiple times in a row immediately, or do you wait a bit before trying again?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Oh, glad to hear it — but honestly, the next thing we can tackle depends entirely on what feels tricky right now for you.

Are you more worried about getting started when talking to managers, or do you find it harder to explain those technical details once you're in the flow? We should probably pick whichever one is slowing your speaking down the most.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:c858d76d37e4d75446894f6bca07903d1dec920cf955d1d24264a40d744eea15` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
