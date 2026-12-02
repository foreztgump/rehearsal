# Voice benchmark: better-qwen35-heretic-stt-gpu-repeat

- Run: 2026-12-02T11:32:52+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `q35-heretic`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1357.4 | 1659.2 | 20 |
| Speech end to agent `thinking` | 856.4 | 899.3 | 20 |
| Agent EOU delay | 701.3 | 755.5 | 20 |
| Agent STT | 41.0 | 44.0 | 20 |
| Agent LLM TTFT | 200.1 | 315.1 | 4 |
| Agent TTS TTFB | 70.2 | 100.3 | 20 |
| Agent e2e (excludes EOU delay) | 401.1 | 715.1 | 20 |
| STT end of speech to last final (direct WS) | 132.5 | 427.3 | 15 |
| STT end of speech to first final (direct WS) | 132.5 | 427.3 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 58.5 | 104.4 | 10 |
| TTS sentence first audio (direct Kokoro) | 44.9 | 85.9 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1357.4 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8635.0 of 24463.0 MB, peak sampled 8894.0 MB

| Container | MB |
|---|---|
| kokoro | 1358 |
| nemo-stt | 3036 |
| ollama | 3812 |
| ollama model `q35-heretic:latest` size_vram | 3153 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 4 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Nice to meet you too. That's a great role to explain because it touches so many different parts of how things work together.

So, when someone asks "what do you do?", where would you usually start? Maybe talk about the specific part of the system you build?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, that makes sense. Payments are high-stakes work where reliability is everything, so it's no surprise you're leaning hard into the database side.

So, if someone asked you to explain your day in three sentences, how would you start without getting bogged down in jargon? Do you focus on "making sure money moves correctly," or do you talk about "managing the data behind the scenes"?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Ah, so you're talking about aggregating transaction records by joining tables to calculate those running totals? That's actually a pretty standard pattern for reporting.

But here's the key thing: when people ask "what do you do?", they usually don't care about the specific SQL join syntax first. They want to know *why* that data matters. So, if you had to say one sentence about your job before talking about tables and joins, what would be the most important part of those totals? Is it just the numbers, or is it about making sure those numbers are accurate for everyone involved? **[markdown, too_long]**
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: [chuckle] Oh, good question. I'm Gemma 4, your practice partner for talking clearly and confidently.

My job is to help you shape those ideas into something people actually understand. We're going to work through it together—no lectures, just honest conversation about how you say things out loud. So, tell me again: what's the one thing that matters most when someone asks "what do you do?" **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: [chuckle] Oh, sure—no need to overcomplicate it. First, just say the thing you know without apologizing; second, imagine the person listening is curious rather than judging; and third, remember that taking a breath before answering isn't hesitation, it's you giving yourself space to be precise. How does that land for you?
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that makes total sense. Senior managers are a different beast because they often care more about the "so what" than the technical details, which can make your brain go quiet if you feel like you're not speaking their language.

So, when that happens, does your mind tend to jump straight into the jargon—like listing tables and joins—to try and sound smart? Or does it sometimes get so stuck in the fear that you forget to actually say anything at all?
7. User: Tell me something funny about explaining technical things.
   Agent:  **[empty]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: [chuckle] Okay, let's try that. So here goes: when a service fails to talk to another one and needs to try again later, do you call that a "retry," or is there a more precise term like "reconnect logic" that fits better in your head?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Exactly right—you nailed the core difference. A retry is just about trying again, while a timeout is the rule that tells the system when to stop waiting entirely.

So, here's where it gets interesting: what happens if you have a slow network and you keep hitting your timeout limit? Does your approach usually involve adjusting those time limits dynamically based on how busy the system is?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Oh, for sure—that's a great place to be. Since you just nailed the difference between retries and timeouts, maybe we could zoom out a bit.

When people ask "what do you do?", they rarely want to hear about the specific timeout algorithms. They usually care more about the *outcome*. So, if you had to say one sentence about why your payment service stays up during those network hiccups, would you focus on "preventing money from getting lost," or "making sure users never see a blank screen"? **[markdown, too_long]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
