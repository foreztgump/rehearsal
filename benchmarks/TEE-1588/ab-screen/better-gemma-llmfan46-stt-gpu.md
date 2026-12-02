# Voice benchmark: better-gemma-llmfan46-stt-gpu

- Run: 2026-12-02T10:04:18+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `rehearsal-b-gemma`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1216.3 | 1367.2 | 20 |
| Speech end to agent `thinking` | 849.8 | 903.8 | 20 |
| Agent EOU delay | 696.5 | 761.1 | 20 |
| Agent STT | 36.5 | 47.1 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 91.5 | 109.4 | 20 |
| Agent e2e (excludes EOU delay) | 284.4 | 465.4 | 20 |
| STT end of speech to last final (direct WS) | 132.4 | 427.0 | 15 |
| STT end of speech to first final (direct WS) | 132.4 | 427.0 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 30.7 | 36.6 | 10 |
| TTS sentence first audio (direct Kokoro) | 34.1 | 80.6 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1216.3 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 9455.0 of 24463.0 MB, peak sampled 9714.0 MB

| Container | MB |
|---|---|
| kokoro | 1294 |
| nemo-stt | 3036 |
| ollama | 4696 |
| ollama model `rehearsal-b-gemma:latest` size_vram | 3324 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 5 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Hey there! No problem at all. So, you're a back-end engineer. When you're talking about your job, it's helpful to think about the 'why' behind what you build.

Like, what part of a website or app do *you* work on that the user actually interacts with, even if they don't know it's there? **[markdown]**
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Okay, so payments and databases. That sounds like you're handling a lot of sensitive, core stuff!

If you had to boil it down to one sentence for a non-technical person, how would you say that makes money or keeps the system running smoothly? Try to keep it really simple.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah, so you're keeping track of all the money flowing through the system, basically. That's really important stuff.

When you say you "join the tables to find the totals," could you walk me through that just a little bit? Like, if a customer pays with a credit card, what are the different "tables" that need to talk to each other for you to confirm that payment worked?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, good question. Well, I'm a Voice Fluency Coach. I'm here to help you practice talking about your ideas—anything from your job to a tricky concept—so you can explain it clearly, confidently, and precisely. We're just having a natural conversation, really.

Does that make sense?
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Hmm, I could give you a list, but honestly, I think practicing in conversation is way better. How about this instead? Instead of a list, we can focus on a couple of key things right now, maybe just keeping it conversational.

For instance, when you explain something technical, try pausing just a beat before you say the most important word. It gives you a little moment to gather your thought, and it makes you sound really deliberate. What do you think about trying that? **[too_long]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh, I hear you. That's totally normal. Talking to senior managers can feel like a whole different performance!

When you get nervous, does it tend to make you speed up, or does it make you trail off a little? Knowing what your physical reaction is can help us practice beating that habit.
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] Well, I don't actually have any material, but you know what? Sometimes I think explaining something *too* technical is like trying to describe the color blue to someone who's never seen color before.

It's cute, but you just can't really map it out! So, let's get back to you—what's the hardest part about explaining your work when you're nervous? Is it the *content*, or is it the *audience*? **[markdown]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure thing, we can do that. No pressure, just a quick think.

Okay, here's a scenario: Imagine you've written a piece of code that calls an external payment API. That API is known to be flaky, sometimes responding with a timeout error intermittently. What's the most crucial, fundamental concept you need to implement in that code to handle the API failing gracefully, rather than just crashing?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: That's a spot-on definition of both terms. You nailed what they *are*.

But let's pivot just a tiny bit, okay? Since you're talking about writing robust code—like making sure the payment process doesn't just crash—how would you explain *why* you combine them? Specifically, if you implement a retry, but you *don't* respect the initial timeout window, what's the risk you run? **[markdown]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: No problem at all, glad it was helpful. Honestly, you did really well there. You understood the concepts quickly.

Since you feel good about the technical definitions, maybe we can shift gears? How about we practice explaining your *value*—not just what you build, but what that work *achieves* for the business? We could focus on translating that technical jargon into business impact. Sound good? **[markdown, too_long]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
