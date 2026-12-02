# Voice benchmark: better-gemma-shipped-2

- Run: 2026-12-02T13:52:51+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`, local untracked: docker-compose.override.yml; harness `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`
- LLM tier: **better** `job3-gemma`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1239.6 | 1340.3 | 20 |
| Speech end to agent `thinking` | 856.7 | 918.7 | 20 |
| Agent EOU delay | 702.5 | 755.8 | 20 |
| Agent STT | 41.0 | 43.2 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 84.3 | 109.8 | 20 |
| Agent e2e (excludes EOU delay) | 264.9 | 388.6 | 20 |
| STT end of speech to last final (direct WS) | 131.4 | 427.5 | 15 |
| STT end of speech to first final (direct WS) | 131.4 | 427.5 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 31.1 | 36.3 | 10 |
| TTS sentence first audio (direct Kokoro) | 32.2 | 83.9 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1239.6 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8509.0 of 24463.0 MB, peak sampled 8768.0 MB

| Container | MB |
|---|---|
| kokoro | 1442 |
| nemo-stt | 3036 |
| ollama | 3602 |
| ollama model `job3-gemma:latest` size_vram | 3180 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 7 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, wait, are you just jumping back in? No worries at all. So, you're a back-end engineer, right?

When you're explaining what you do, are you usually talking to folks who are super technical, or is it more of a mixed group, like management or sales?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Gotcha. Payments and the database—that's really central stuff.

When you're talking to people who aren't engineers, like maybe the business side folks, what's the one thing you want them to walk away remembering about what you do?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Right, the database is the record keeper. That makes sense.

When you say you "join the tables to find the totals," that's a key technical action. Can you walk me through what that actually *means* for a non-technical person? Like, if a user asked, "How do I know how much Sarah spent last month?", how would you explain the 'joining tables' part without using SQL? **[markdown, too_long]**
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, my bad. You totally deserve a quick rundown.

I'm Gemma, a large language model, and right now, I'm acting as your fluency coach. So, my job is pretty simple: I'm here to help you practice speaking your ideas out loud. We're gonna focus on making sure you can explain complex stuff—like what you do as an engineer—clearly, confidently, and with a natural, everyday rhythm.

Does that make sense? Are you ready to jump back into talking about the database, or should we circle back to something else? **[ai_disclaimer, too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Hmm, I know why you'd ask for a list, 'cause it feels structured. But, honestly, for something like sounding more confident, I think it's way more natural if we just *practice* it.

How 'bout this instead? Let's try an exercise right now. Think of a topic you know really well—maybe something from your payment services work. I'll ask you three questions about it, and just tell me your answers out loud, like you're explaining it over coffee. How does that sound? **[markdown, too_long]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Ah, that's super common. Feeling the pressure from senior managers can really trip you up. It's definitely a different energy than talking to peers.

But hey, the fact that you noticed that's half the battle right there. So, when you do talk to them, what kind of questions do they usually ask you? Knowing the trigger can help us prepare for it. **[too_long]**
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] Well, I don't have a funny story right off the top of my tongue, but I can tell you this: sometimes it feels like you're translating an alien language... the language of the machine.

But seriously, you know what *is* funny? When you're trying to explain something complex, and you accidentally give a really simple analogy that totally clicks for everyone in the room. That's a good moment!

So, back to the managers—when they ask you a tough question, what's your natural instinct to do? Do you tend to rush your answer, or do you freeze up a bit? **[markdown, too_long]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Yeah, I can do that. Let's do it.

Here's a scenario for you: Imagine one of your payment services is talking to a third-party bank API, and that connection keeps timing out intermittently. What's the primary pattern or strategy you'd recommend implementing to keep the payment flow stable without actually breaking security or causing duplicate transactions? Take a shot at explaining that.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah, you nailed the definitions. That's spot on for what they *are*.

But for the context of the failing API, we gotta get more tactical, you know? It's not just about *what* they are, but *how* you use them together to prevent problems.

If you were designing the whole system to handle that intermittent failure, what's the next critical step *after* you've identified the retry/timeout mechanism? What's the big guardrail you put in place to make sure retrying doesn't cause a disaster? **[markdown, too_long]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Oh, for sure — let's get into it. You're doing really well, especially remembering to define those concepts first.

Since we talked a bit about performance and failure handling—retries, timeouts—maybe next we can focus on framing those technical fixes. How would you explain *why* implementing a back-off strategy in your retries is better than just retrying immediately? Let's practice translating that technical *solution* into persuasive *language*. **[markdown]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:c858d76d37e4d75446894f6bca07903d1dec920cf955d1d24264a40d744eea15` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
