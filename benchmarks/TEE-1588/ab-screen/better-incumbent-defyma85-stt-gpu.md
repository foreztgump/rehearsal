# Voice benchmark: better-incumbent-defyma85-stt-gpu

- Run: 2026-12-02T09:49:34+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1277.7 | 1418.6 | 20 |
| Speech end to agent `thinking` | 868.0 | 930.0 | 20 |
| Agent EOU delay | 700.0 | 760.2 | 20 |
| Agent STT | 39.5 | 45.0 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 100.2 | 128.4 | 20 |
| Agent e2e (excludes EOU delay) | 292.6 | 561.8 | 20 |
| STT end of speech to last final (direct WS) | 126.9 | 419.8 | 15 |
| STT end of speech to first final (direct WS) | 126.9 | 419.8 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 30.6 | 727.8 | 10 |
| TTS sentence first audio (direct Kokoro) | 42.0 | 53.0 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1277.7 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8357.0 of 24463.0 MB, peak sampled 8616.0 MB

| Container | MB |
|---|---|
| kokoro | 1290 |
| nemo-stt | 3036 |
| ollama | 3602 |
| ollama model `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest` size_vram | 3180 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 5 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: So, you mentioned building services that handle payments and spending time on the database. To dig a little deeper, when you say you build payment services, are you talking about integrating with external payment gateways, or are you more focused on the internal logic of how the money moves within your system?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Okay, so payment services and databases. Got it.

When you're working on those payment services, are you usually dealing with the entire payment lifecycle—meaning, from the customer initiating the payment all the way through to the final settlement—or is your role more focused on one specific part of that process?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah, so the database keeps the transaction records, and you're joining tables to calculate totals. That makes sense.

But wait, when you say you're "joining tables to find the totals," are you talking about running big, complex SQL queries, or are you using something more like a dedicated data warehouse or reporting tool for that? What kind of querying are we talking about here?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, good question. I'm a Voice Fluency Coach. My job is pretty straightforward: I'm here to help you practice talking out loud. We'll work on making sure that whatever topic you're explaining—whether it's super technical like your back-end work, or maybe something more everyday—you can articulate it clearly, confidently, and precisely.

So, think of me as a sounding board who's here to give you gentle feedback as you speak. How does that sound? **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Well, I could give you a list, but I think it'd be much better if we kept it conversational. How 'bout we try something different?

Instead of a list, why don't we try this: let's focus on one thing. When you explain a complex idea, like your payment services, what's one thing you *want* people to remember about it? We can build the perfect explanation around that main takeaway. **[markdown]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that's a really common spot to get tripped up. It's a different pressure than explaining things to peers, isn't it?

So, when you think about talking to a senior manager, what's the main thing you feel nervous about? Is it sounding too technical, or maybe not anticipating their questions?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] Well, I don't know any jokes, but I bet it often involves someone using a super technical word—like "asynchronous" or something—and then realizing *everyone* in the room has no idea what it means!

But seriously, going back to the nervousness with senior managers—you mentioned getting nervous. When you *do* get nervous, what usually happens with your explanation? Do you speed up, or do you tend to ramble? **[markdown]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure thing. Let's dive into it.

Suppose you have an external API call that's critical for a payment, and it's flaky—it fails intermittently due to transient network issues. What's the technical difference between implementing a retry mechanism and setting an aggressive timeout in your code, and how might using both incorrectly create a bigger problem?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah, that's a perfect, textbook definition of both. Spot on.

But since we're talking about how they interact—that tricky part—let's build on that. Say your system is designed to retry, right? If you set a retry delay that's *shorter* than the external API's internal rate limit, what's the likely outcome, even though you *think* you're handling the failure gracefully? **[markdown]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: You're very welcome! You handled that last concept really well—you clearly understand the mechanics.

Honestly, because you nailed the theory behind retries and timeouts, I think what would be most helpful next is practicing framing it. Let's switch gears slightly. Can you try explaining that entire retry/timeout scenario—the *why* and *how*—to me again, but this time, imagine I'm a CEO who knows nothing about microservices? How would you simplify it? **[markdown, too_long]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
