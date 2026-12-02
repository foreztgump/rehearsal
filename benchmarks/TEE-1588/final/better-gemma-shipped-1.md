# Voice benchmark: better-gemma-shipped-1

- Run: 2026-12-02T13:11:52+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`, local untracked: docker-compose.override.yml; harness `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`
- LLM tier: **better** `job3-gemma`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1254.0 | 1372.4 | 20 |
| Speech end to agent `thinking` | 842.5 | 913.4 | 20 |
| Agent EOU delay | 695.3 | 747.2 | 20 |
| Agent STT | 34.0 | 36.0 | 20 |
| Agent LLM TTFT | 72.4 | 72.4 | 1 |
| Agent TTS TTFB | 83.8 | 124.7 | 20 |
| Agent e2e (excludes EOU delay) | 287.6 | 409.6 | 20 |
| STT end of speech to last final (direct WS) | 125.7 | 420.0 | 15 |
| STT end of speech to first final (direct WS) | 125.7 | 420.0 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 30.8 | 36.3 | 10 |
| TTS sentence first audio (direct Kokoro) | 34.1 | 41.7 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1254.0 ms, n=20, 0 failed turns).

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

## Persona transcript (voice loop, kokoro audio; 5 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, I think I got you covered on the setup. So, to make it super clear for non-tech people, maybe we can think of it like this: if a website were a restaurant, what part of the restaurant would you say you're building, and what's the database's role in that scenario?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, payments and databases. That's a pretty solid core. So, think about that restaurant analogy for a sec. If the whole website is the restaurant, and the front-end is what the customer sees—like the dining room—what do you think the back-end services you build are doing? Where does that happen in the restaurant?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah, exactly. Keeping track of everything, that ledger of transactions. Joining tables to get totals—that sounds like you're making sure the books are perfectly balanced.

But just so I'm getting the picture right for someone who's never heard of a database before, when you say you "join the tables," what's the *result* for the business? Like, if someone asked, "So what does that mean for our sales team?" what would you tell them? **[markdown, too_long]**
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, right, good point. Sorry about that! I'm just a voice fluency coach. I'm here to help you practice explaining ideas out loud—like making sure you sound super clear, confident, and precise, no matter if it's a super technical thing or just everyday work talk.

So, are you ready to jump back into talking about building those payment services?
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Hmm, well, I think we're gonna do better with *talking* through it, rather than looking at a list. But yeah, if I had to give you a general idea right now, I'd say focus on slowing down your pace.

And also, I like it when you pause a little bit before answering, just to gather your thoughts.

How does that sound for a start? Should we try practicing those two things with the engineering stuff? **[markdown]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh, I hear you. That's really common; it's like a different audience for every presentation, isn't it? They've got different expectations.

When you think about those meetings with senior managers, what's the thing that usually trips you up the most? Is it the technical detail, or is it something else?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] Hmm, well, I don't have any actual jokes up my sleeve, but I will say this: I think sometimes the funniest thing is when someone gets *really* deep into the weeds of a concept, like explaining distributed transactions, and you just have to pause and say, "Okay, so to summarize for the non-engineers, what we're *actually* doing is making sure the money actually moves."

So, does that give you a general sense of the *vibe* when you need to simplify? **[markdown]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Yeah, absolutely. Let's do it. Since we were talking about payments, how would you explain the necessity of having both retry logic and timeouts in a payment processing service, specifically to a risk manager who cares about uptime?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: That's a textbook definition, really solid. You got the mechanics down perfectly.

But remember what we talked about earlier? We need to make this resonate with the *business* person, the risk manager. They don't care *how* it works; they care *if* it works, and *why* it's safe. So, can you build on that—why do we *need* both of those mechanisms to satisfy a risk manager? What's the risk if we only have retries, or only have timeouts? **[markdown, too_long]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well, you nailed the definitions, and you even got comfortable discussing a tricky topic like retries. Honestly, you're doing great with explaining things conceptually.

Since you mentioned feeling nervous with senior managers, maybe next time we focus on crafting your "elevator pitch" for your work. How can you frame your backend role to *them*—to make them nod along and say, "Oh, I get it"? Sound good? **[markdown]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:c858d76d37e4d75446894f6bca07903d1dec920cf955d1d24264a40d744eea15` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
