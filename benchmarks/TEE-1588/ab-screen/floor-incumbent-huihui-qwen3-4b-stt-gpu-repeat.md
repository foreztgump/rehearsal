# Voice benchmark: floor-incumbent-huihui-qwen3-4b-stt-gpu-repeat

- Run: 2026-12-02T11:48:47+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`, local untracked: docker-compose.override.yml; harness `491a8dae30407f96bf8adfe7a40cc1f721f59d8c`
- LLM tier: **better** `rehearsal-floor`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1289.8 | 1481.0 | 20 |
| Speech end to agent `thinking` | 848.5 | 887.2 | 20 |
| Agent EOU delay | 697.2 | 754.5 | 20 |
| Agent STT | 41.0 | 45.2 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 81.3 | 172.8 | 20 |
| Agent e2e (excludes EOU delay) | 381.2 | 617.7 | 20 |
| STT end of speech to last final (direct WS) | 131.6 | 427.7 | 15 |
| STT end of speech to first final (direct WS) | 131.6 | 427.7 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 22.8 | 25.7 | 10 |
| TTS sentence first audio (direct Kokoro) | 33.1 | 125.5 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1289.8 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 8291.0 of 24463.0 MB, peak sampled 8550.0 MB

| Container | MB |
|---|---|
| kokoro | 1360 |
| nemo-stt | 3036 |
| ollama | 3466 |
| ollama model `rehearsal-floor:latest` size_vram | 3161 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 9 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, nice — back-end engineer. That’s a solid one. So, you’re the kind of person who works behind the scenes, right? Like, the engine of the system, the parts that don’t show up on the screen but keep everything running smoothly.  

So, can you tell me — what kind of systems or apps you work on? Like, is it something that serves customers, or maybe it’s internal, like supporting other teams?  

And when you say “back-end,” what does that actually mean in your day-to-day? Like, what’s one thing you do that shows that? **[too_long]**
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Ah, payments — that’s such a key part of any business. So you’re not just building the interface, you’re building the *heart* of how money moves through the system.  

And the database — that’s where all the data lives, right? Like, all the transactions, customer details, balances, all stored and organized. You spend a lot of time there — so you’re not just storing data, you’re shaping how it’s accessed, updated, and used across different parts of the app.  

So, when someone says, “How does the payment system work?” — what’s one thing you’d want them to understand about how your database supports that?  

Or, maybe, how a transaction goes from being clicked to being confirmed?  

You know — like, what happens behind the scenes when a customer pays? **[markdown, too_long]**
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah — that’s exactly it. The database keeps a list of all the transactions. And when you join the tables, you’re pulling together different pieces — like, order details, customer info, payment info — and then you can see the full picture.  

So it’s not just about counting entries. It’s about connecting the dots so you can answer questions like, “How much did this customer spend this month?” or “What’s the total for this order?”  

That’s powerful — because instead of just storing data, you’re making it meaningful.  

So, when someone asks, “How do we know what’s been paid?” — you can point to that joined view and say, “We pull the transaction records and connect them to the customer and the order.”  

That’s clean, clear. Nice.  

Now, what about the payments themselves — when a customer clicks “Pay” — what’s the next step after that? What does your service do right after the click?  

You know, kind of like a sequence.  

So, we can build that story from start to finish. **[too_long]**
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: [Chuckle] Great question — you’re absolutely right. I’m your Voice Fluency Coach.  

So, I’m here to help you practice explaining what you do — clearly, confidently, and with a natural, spoken rhythm.  

I don’t write long reports or give lectures. I just listen, ask focused questions, and help you build the story out loud — like you’re talking to a friend or a client.  

Right now, you’re a back-end engineer who builds payment services and works closely with databases.  

So, I’m here to help you shape that into a clear, confident, and natural explanation — one that someone could understand without needing a tech background.  

And we’ll keep going — we’re not stopping until it feels easy and real.  

So, back to your question: when a customer clicks “Pay,” what happens next?  

What’s the first thing your service does after that click? **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Hmm — I see you’re thinking about structure now. But let’s keep it spoken, not bullet-heavy.  

Here’s how I’d say it, like I’m talking to you:  

First — **pause before you speak**. Don’t rush. Just take a beat. That pause lets the listener catch up, and it makes you feel in control.  

Second — **use plain language**. Instead of saying “we architect the data flow,” try “we make sure the money moves smoothly from the customer to the business.” That’s what people hear and remember.  

Third — **name the outcome**. When you explain what you do, don’t just describe the work — say *what the result is*. Like, “So when a customer pays, we know exactly how much they’ve spent, and we update the account in real time.” That turns description into value.  

So, when you speak — just pause, keep it simple, and say what happens *because* of your work.  

That’s how you sound confident — not because you’re perfect, but because you’re clear and grounded.  

Nice. That’s the one. **[markdown, too_long]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah — that’s really common. I’ve seen so many engineers feel that way.  

It’s not about being nervous — it’s about *what* you’re saying and *how* you’re saying it. Senior managers don’t need deep technical jargon. They want to know: *What’s the result? How does this matter?*  

So, when you’re talking to them — just think: what’s one thing they’d care about?  

Like, if you’re explaining payments — maybe it’s reliability. “We’ve never lost a payment.” Or maybe it’s speed. “It takes under 30 seconds to confirm.”  

So, instead of saying, “I build services that handle payments and work with databases,” try saying:  
*“We make sure every payment goes through — every time — without missing a beat.”*  

That’s simple, clear, and it speaks directly to what matters to managers.  

And when you do that — your nervousness starts to feel like a strength. Because you’re bringing focus, not just facts.  

So, next time you talk to a senior manager — just start with one of those results.  

That’s where the confidence grows.  

Yeah — that’s exactly it. **[markdown, too_long]**
7. User: Tell me something funny about explaining technical things.
   Agent: [Chuckle] Oh, here’s one — I’ve seen engineers say, “We just updated the database” — and then the person listening goes, “Wait, so… what changed?”  

And the engineer says, “It’s just a small update.”  

Then the listener says, “But it’s been three weeks since then — and I still haven’t seen a new invoice.”  

So, the funny part? The *small update* became a *big gap* in the customer experience — because no one noticed it was there.  

It’s like when you explain something technical — you think it’s clear, but the listener might be wondering, “Where’s the action?”  

So, the real magic isn’t just explaining — it’s making sure the listener sees the *impact*.  

And that’s something you’re already doing — just by naming the results.  

That’s the funny part — we often explain what we do, but the listener still has to *feel* it.  

So, you’re not just saying the words — you’re making them *happen*.  

Nice. That’s actually good. **[markdown, too_long]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Absolutely.  

Here’s your question:  

When a customer tries to pay, but the payment fails — like, the page says “Payment failed” — what’s one thing you’d do behind the scenes to make sure it doesn’t just bounce and the customer gives up?  

Think about retries and timeouts — what happens after that first failure?  

Just answer it out loud — no need to be perfect.  

You know — like, what’s the next step?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah — that’s exactly it.  

A retry sends the failed request again — like, “Okay, let’s try this one more time.” And if the system is just busy or the connection is slow, it often works after the first go.  

And a timeout — that’s when you say, “Alright, I’m going to stop waiting here. If it doesn’t respond in, say, 10 seconds, then I’ll move on and let the customer know.”  

So, when a payment fails — you don’t just say “It failed.” You say, “We’re trying again — and if it still doesn’t work, we’ll let you know.”  

That’s how you turn a failure into a smooth experience.  

Nice. That’s the one.  

So, when the customer sees “Payment failed,” they now know — *we’re not done*. We’re just being proactive.  

That’s powerful.  

And that’s something you already do — just by building that in. **[markdown, too_long]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Great — you’re already on your way.  

Next, I’d suggest working on **telling a story** — not just explaining what you do, but showing the journey.  

So, instead of saying, “I build payment services,” try saying:  
*“When a customer clicks ‘Pay,’ we start the process — we send the request, we check the database, we try again if it fails, and then we update their account — all without them having to do anything.”*  

That’s the story — it starts, it moves, and it ends with a clear result.  

And when you do that — you’re not just sharing facts. You’re showing how your work *moves* things.  

So, next time you explain it — try to include one or two of those steps.  

You can even pause and say, “Here’s what happens behind the scenes —” and then start the story.  

That’s how you build confidence — not by being perfect, but by being clear and flowing.  

And you’ve already done that.  

So, keep going.  

That’s the next step. **[markdown, too_long]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:1fa49edcfdba9b3578c2e7bbea68a6c7ad63ea15ac9aca92a27f52cecd9aea8f` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
