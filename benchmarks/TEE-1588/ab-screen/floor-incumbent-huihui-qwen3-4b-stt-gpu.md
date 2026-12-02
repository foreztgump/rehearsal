# Voice benchmark: floor-incumbent-huihui-qwen3-4b-stt-gpu

- Run: 2026-12-02T10:31:16+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `rehearsal-floor`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1279.8 | 1523.2 | 20 |
| Speech end to agent `thinking` | 840.6 | 890.0 | 20 |
| Agent EOU delay | 702.1 | 751.5 | 20 |
| Agent STT | 41.5 | 45.2 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 82.3 | 120.2 | 20 |
| Agent e2e (excludes EOU delay) | 379.1 | 643.5 | 20 |
| STT end of speech to last final (direct WS) | 132.7 | 426.8 | 15 |
| STT end of speech to first final (direct WS) | 132.7 | 426.8 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 22.8 | 25.5 | 10 |
| TTS sentence first audio (direct Kokoro) | 30.1 | 36.3 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1279.8 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8229.0 of 24463.0 MB, peak sampled 8488.0 MB

| Container | MB |
|---|---|
| kokoro | 1298 |
| nemo-stt | 3036 |
| ollama | 3466 |
| ollama model `rehearsal-floor:latest` size_vram | 3161 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 10 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, nice — back-end engineer. That’s a solid one. So, you work behind the scenes, right? On the systems, the architecture, the databases, the logic that powers the apps people use, but don’t usually see?  

Can you tell me a bit more — what kind of systems or tools you work with? Like, are you working with something specific — say, cloud platforms, APIs, or maybe databases?  

And how do you see your role fitting into the bigger picture? Like, what does a typical day look like for you? **[too_long]**
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Ah, payments — that’s a big one. People pay every day, so having reliable payment services is key. So you’re building the backbone of that — the service that handles the actual flow of money, right?  

And you spend a lot of time on the database — that makes sense. Databases are where all the data lives — transaction details, user accounts, balances, payment status. So you’re not just storing it, you’re managing how it’s accessed, updated, and synchronized, especially when things go wrong or during peak times.  

So, when someone asks, “What do you do?” — how would you explain it in one or two clear sentences? Just like you’d say it to a friend who’s not technical?  

Try it out — I’ll listen and then build on it. **[too_long]**
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Oh, nice — "database thingy" — that’s warm and real. So you keep a list of all the transactions, and then you join the tables to find the totals.  

That’s exactly it. You’re not just storing data — you’re connecting it, pulling it together, so you can see what’s happening across time, users, or different payment methods.  

So, when someone asks, “What do you do?” — if they hear that, what would they think? A person who builds the quiet engine that makes payments work?  

That’s a good picture. So, how about this:  
*"I’m a back-end engineer who builds payment services and works closely with databases — I keep track of every transaction and join the tables to find totals and get a clear picture of what’s going on."*  

Does that feel natural? Or would you like to tweak it a little — maybe make it shorter or add one more detail?  

I’m happy to help you find the version that sounds most like you. **[markdown, too_long]**
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: [Chuckle] Great question — thanks for asking.  

I’m your Voice Fluency Coach. My job is to help you speak more clearly, confidently, and precisely — especially when you’re explaining what you do.  

I don’t just sit and talk at you — I listen, ask questions, and help you shape your ideas so they come out naturally, like you’re talking to a friend.  

So, when you’re explaining your work — like being a back-end engineer — I’m here to nudge you, refine your words, and help you find the version that feels true and smooth.  

I’m not here to teach you everything — just to help you practice speaking it, so it lands with clarity and confidence.  

So, yeah — I’m the one who listens and helps you sound like you know what you’re doing — without having to rehearse too much.  

Now, back to what you said — that version with the "database thingy" and joining tables? That’s already strong. Want to try it again, with a bit of polish? Or just keep going? **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Hmm — you know, I thought we were just chatting, but you're asking for something practical. So, here’s a quick list — spoken, not written — just like you’d hear it in a real conversation:  

One: **Speak to the person, not at them.**  
Instead of saying, “I think the database handles transactions,” try saying, “So, the database keeps track of every transaction — and when I need to see the totals, I join the tables.” That feels like you’re sharing with someone, not reciting a script.  

Two: **Use real words — even if they’re a little loose.**  
Like “thingy,” “keep a list,” “join the tables.” Those aren’t fancy — they’re clear and human. People remember what sounds like *you*, not what sounds like a textbook.  

Three: **Pause — just a beat — after you finish a sentence.**  
That little pause gives the listener time to catch what you said. It says, “I’m not rushing — I’ve got this.” And it makes your voice feel calm and sure.  

So, try one of these in your next explanation — even just one. It adds up.  

Want to try it with your next **[markdown, too_long]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh — that’s a real one. So you get nervous when you have to explain things to senior managers.  

I hear that. They’re not always looking for the deep technical details — they want to know: *What’s the impact? What’s the outcome? How does this move the business forward?*  

So, when you’re nervous, you might lean into the jargon — or you might feel like you’re trying to prove you know everything — but you’re not quite saying, “Here’s what matters to them.”  

What if you just said:  
*“I build the payment services that keep money flowing — and I work with databases to track every transaction. When things go wrong, I know the system can handle it. And that means the team doesn’t have to worry about missing payments.”*  

That’s simpler. That’s focused. That’s on *them* — not on you.  

Does that feel like something you could say? Or would you like to try it with a little more detail?  

I’m here to help you land it — one sentence at a time. **[markdown, too_long]**
7. User: Tell me something funny about explaining technical things.
   Agent: [Chuckle] Okay — here’s one I’ve been noticing:  

I once heard a back-end engineer say, “We’re syncing the data so it doesn’t get out of sync.”  

And the audience just stared. Then someone asked, “So… what does that mean?”  

And the engineer said, “Well, it means we’re making sure everything stays in line — like a line of people at a checkout.”  

Then another person said, “Oh — so it’s like when the cashier is talking to the register, and they’re both saying the same thing?”  

And the engineer nodded. And then — *laughed*.  

Because that’s exactly it. When you explain technical things, people often hear the *story* — not the *term*.  

So, the funny part? You’re not just explaining the tech — you’re telling a story about how it works — like a scene at a checkout.  

And once you do that, it’s not just clear — it’s relatable.  

And that’s what makes it work.  

So, next time you explain something — try to think: *What’s the scene?* What’s the moment? What’s the person doing?  

That’s where the magic happens. **[markdown, too_long]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure! Here’s your question:  

When a payment service fails — say, because the internet drops or the bank server is busy — how do you handle that?  

What do you do when the system *tries again* after a failure? And when it *waits* too long before giving up?  

Try to answer it — just like you’d tell a colleague.  

I’ll listen and then build on it. **[markdown, too_long]**
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah — that’s exactly it.  

A retry sends a failed request again — like, “Hey, let me try this one more time — maybe the connection just slipped.”  

And a timeout stops waiting after a set amount of time — like, “Okay, I’ve waited long enough — if it’s still not working, I’ll give up and flag it as a problem.”  

So, when a payment fails — you don’t just say “it failed” — you say, “We tried, and we tried again — and if it didn’t work in time, we know it’s something bigger.”  

That’s the story behind the tech.  

And that’s what senior managers care about — not just the terms, but what happens next.  

So, when you explain retries and timeouts — think of them as the system’s way of saying, *“I’m not giving up — I’m just being patient.”*  

Nice. That’s the one. **[markdown, too_long]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Great — you’re already doing well.  

Next, try to **connect your work to business outcomes** — not just the tech.  

Instead of saying, “I build payment services and work with databases,” try adding:  
*“This helps the team know when payments are delayed, so they can act before customers get frustrated.”*  

That’s the kind of thing senior managers care about — not just *what* you do, but *why it matters*.  

So, your next step? Practice explaining one of your services — like a payment service — and end with a sentence that shows its *impact*.  

For example:  
*“I build the payment service that handles every transaction — and when it works smoothly, it means no missed payments, no delays, and no surprise issues for the customers.”*  

Try that in your next conversation — with a manager, a colleague, or even a friend.  

And when you do — just say, *“That’s the one.”*  

You’ve got this. **[markdown, too_long]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
