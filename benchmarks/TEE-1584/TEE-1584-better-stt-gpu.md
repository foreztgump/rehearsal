# Voice benchmark: TEE-1584-better-stt-gpu

- Run: 2026-12-02T00:55:48+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `8c42a182e804c7192c6b05d9af55664f532d892b`, local untracked: benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.json, benchmarks/TEE-1584/TEE-1584-fast-stt-gpu.md, benchmarks/TEE-1584/mid-session-swap.json, docker-compose.override.yml; harness `8c42a182e804c7192c6b05d9af55664f532d892b`
- LLM tier: **better** `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1597.8 | 1781.0 | 20 |
| Speech end to agent `thinking` | 852.9 | 900.9 | 20 |
| Agent EOU delay | 696.1 | 746.6 | 20 |
| Agent STT | 36.0 | 43.1 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 78.7 | 96.3 | 20 |
| Agent e2e (excludes EOU delay) | 665.0 | 808.9 | 20 |
| STT end of speech to last final (direct WS) | 132.5 | 426.8 | 15 |
| STT end of speech to first final (direct WS) | 132.5 | 426.8 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 289.5 | 318.0 | 10 |
| TTS sentence first audio (direct Kokoro) | 37.2 | 48.3 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1597.8 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8361.0 of 24463.0 MB, peak sampled 8621.0 MB

| Container | MB |
|---|---|
| kokoro | 1354 |
| nemo-stt | 3054 |
| ollama | 3524 |
| ollama model `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest` size_vram | 3122 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 4 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, for sure—let's get into it. Back-end engineering sounds really interesting.

So, if you had to explain your role to someone who doesn't know anything about tech—maybe like a friend from way back in school—how would you start explaining what you do?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, building payment services and working with databases. That makes sense; keeping transactions and data safe is critical.

So, when you say you "build services," are we talking about creating application programming interfaces, or APIs? And if so, what's the main job of an API in the context of payments?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah, keeping track of every transaction is super important. You're talking about ensuring data integrity there, right?

When you mention "joining tables to find the totals," are you dealing with relational databases—like SQL—or something else for that kind of data structure work? Tell me a bit more about *how* you're making those joins. **[markdown]**
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, good question! Well, I'm actually your practice partner today. My job is just to help you feel super confident when you need to talk about your work—like explaining your role at the office or talking to a new client.

We'll just chat through what you do until it feels really natural for you. How's that sound?
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Hmm, while I could totally hand out a list, I think it might be more helpful if we just chat through some things instead.

But yeah, if you want to nail that super-confident tone when talking shop, one thing's always really key: practice *explaining the why*. Don't just say what you do; explain why it matters. Like, instead of "I write payment APIs," try "I build payment APIs so that users can complete transactions securely and instantly." See how adding that impact part helps? **[markdown]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh, I hear you. That pressure with senior management stuff is real enough—they expect you to know it all!

What usually makes you feel the most nervous about those kinds of discussions? Is it the technical depth they ask for, or maybe something else entirely?
7. User: Tell me something funny about explaining technical things.
   Agent: Well [chuckle], I don't have a specific anecdote ready, but I do know that sometimes the funniest part is when you realize you used jargon all day long and then have to explain it to someone who keeps nodding politely but has no idea what you just said.

But hey, speaking of explaining things, let's get back to those manager talks for a sec. When you feel that nervousness creeping in, where do you tend to pause or rush your words the most?
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Yep, I can totally do that. It's a good way to keep things focused.

Okay, so imagine you're building out a user profile service, right? If an external dependency—say, another core service you rely on for user preferences—is starting to time out under heavy load, how would you architect your local code to handle that gracefully without crashing the whole profile fetch operation? Focus on retries and timeouts specifically.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah—that's a solid definition. You nailed what they *are*.

But for those managers, they might be listening for the "how" and "when." If you implement retries, say, three times, what mechanism do you put in between those retries? Wouldn't hammering that failing service instantly just make it worse? Should we talk about **exponential backoff** here? **[markdown, too_long]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Oh, glad that helped! You did really well applying the concepts under pressure.

Since you're comfortable defining those core patterns already, maybe we can focus on *framing* it. Next time, how about role-playing a scenario where you have to explain this whole retry/timeout strategy—maybe to the Product Manager who just cares about "the user experience"? How does that sound? **[markdown]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent:tee1584 | `sha256:beb23a72352a8586009593d684ed171163a32248186f6c53f61d66ffa065c3af` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
