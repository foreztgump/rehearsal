# Voice benchmark: better-qwen35-heretic-stt-gpu

- Run: 2026-12-02T10:18:22+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `q35-heretic`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1352.4 | 1704.1 | 20 |
| Speech end to agent `thinking` | 847.3 | 885.9 | 20 |
| Agent EOU delay | 696.8 | 749.3 | 20 |
| Agent STT | 36.0 | 42.2 | 20 |
| Agent LLM TTFT | 94.6 | 279.1 | 5 |
| Agent TTS TTFB | 87.9 | 167.0 | 20 |
| Agent e2e (excludes EOU delay) | 416.4 | 811.4 | 20 |
| STT end of speech to last final (direct WS) | 126.1 | 419.9 | 15 |
| STT end of speech to first final (direct WS) | 126.1 | 419.9 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 57.2 | 104.9 | 10 |
| TTS sentence first audio (direct Kokoro) | 27.5 | 37.2 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1352.4 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8571.0 of 24463.0 MB, peak sampled 8830.0 MB

| Container | MB |
|---|---|
| kokoro | 1294 |
| nemo-stt | 3036 |
| ollama | 3812 |
| ollama model `q35-heretic:latest` size_vram | 3153 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 2 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, nice—let's get into that. So you're building the stuff that powers websites and apps, right? That's the engine room of the digital world. Tell me, when someone asks, "What exactly do you do?", how would you start your answer out loud? Go ahead and try it for me. **[too_long]**
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, you're building the critical payment infrastructure and managing the data that backs it all up. That's the backbone of e-commerce, actually. But wait—when someone asks about your work out loud, do you lead with "I build services," or do you focus more on the payments part first? Try saying which one feels more natural for you right now.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Oh, nice—so you're keeping a ledger of every single transaction and using joins to crunch the totals? That's actually a very precise way to put it, no "thingy" needed there. [chuckle] And tell me, if someone interrupts you mid-sentence with, "That sounds complicated," how do you respond without over-explaining? Try it out loud for me.
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, right—let's circle back to that first. I'm just your practice partner, here to help you speak clearly and confidently about your work. So if someone interrupts you mid-sentence with "That sounds complicated," how do you respond without over-explaining? Try it out loud for me.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Oh, sure—let's get those three things straight: First, speak slower when your brain is racing; second, pause before you answer so you can find the right word; and third, own what you're saying instead of hedging. So if you say "I think," "maybe," or "sort of," that's a red flag. [chuckle] Try out loud: "Here's how I see it: the database holds the ledger, and joins crunch the totals." Say that one again without any qualifiers.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, take a breath—that's totally normal when you're talking to people who know the whole picture. [chuckle] So, instead of freezing up, how about you just slow your pace and own the facts without hedging? Like, "I see it this way," instead of "I think..." Try saying that one out loud for me.
7. User: Tell me something funny about explaining technical things.
   Agent: [laugh] Oh, you know how it is—you're trying to explain a complex microservice architecture, and the only thing they understand is "it's complicated," which sounds exactly like your codebase. [chuckle] Honestly, if I could just say "I build payments" without anyone asking for the diagram, that'd be nice. How about you? When was the last time you had to translate a technical concept into plain English?
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Wait, so you're talking about making sure your requests don't just hang forever? That's a good start. But tell me—when does the system actually decide to try again versus when it says "give up"? What specific metric do you look at to make that call out loud?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Exactly—that's the core distinction. [chuckle] So when you say "stop waiting," do you mean the client cuts off, or does the server give up on processing? And if someone asks, "How long should that wait be?" what's your go-to answer out loud?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Mm, you're doing great—so let's lock in the next step. Instead of focusing on just the logic, try practicing how to explain *why* those settings matter when people are worried about cost or speed. [chuckle] So if they ask, "Why not just make everything instant?" how would you answer without getting defensive? Try it out loud for me. **[markdown]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
