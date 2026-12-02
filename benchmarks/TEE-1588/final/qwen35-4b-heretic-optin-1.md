# Voice benchmark: qwen35-4b-heretic-optin-1

- Run: 2026-12-02T13:36:50+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`, local untracked: docker-compose.override.yml; harness `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`
- LLM tier: **better** `job3-qwen4b`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1294.5 | 1492.8 | 20 |
| Speech end to agent `thinking` | 860.8 | 895.5 | 20 |
| Agent EOU delay | 703.5 | 750.5 | 20 |
| Agent STT | 41.5 | 45.2 | 20 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 68.3 | 119.0 | 20 |
| Agent e2e (excludes EOU delay) | 356.5 | 533.5 | 20 |
| STT end of speech to last final (direct WS) | 125.9 | 419.4 | 15 |
| STT end of speech to first final (direct WS) | 125.9 | 419.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 65.5 | 106.0 | 10 |
| TTS sentence first audio (direct Kokoro) | 40.0 | 48.4 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1294.5 ms, n=20, 0 failed turns).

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

## Persona transcript (voice loop, kokoro audio; 6 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, for sure — let's get into it. That is a great place to start.

So you mentioned building services that handle payments and working closely with the database. Those are two really critical parts of backend engineering.

When you say "services," do you mean the APIs that connect to front-end apps? And regarding the database part... is that where you spend your days writing SQL queries or designing the schema itself? **[too_long]**
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, that's actually really sharp. Handling payments means you're dealing with money moving around, which is high-stakes work. And spending a lot of time on the database... that tells me you care deeply about how data is stored and retrieved.

So when you say "services," do you mean the APIs that front-end apps talk to? And regarding the database part... are you mostly writing SQL queries or designing the schema itself? **[too_long]**
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Ah, okay, so you're talking about transactional ledgers where you use joins to aggregate those numbers. That makes perfect sense—building a reliable total is exactly what you'd want to get right with money moving around.

So if someone asked you how you make sure that total never gets messed up... would you say something like "we use ACID properties" or maybe talk about specific indexing strategies?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Ah, good question. I'm your Voice Fluency Coach. My job is just to help you practice explaining ideas clearly and confidently—whether it's technical stuff like payments or something more everyday. We'll talk out loud, I'll ask focused questions, and we'll build on what you say so you feel ready for any conversation.

So tell me: if someone walked up to you now and asked "what do you actually do?", what is the first thing that comes to your mind? **[too_long]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: [chuckle] Oh, sure. But let's keep this spoken-friendly, no lists or bullets—just three real thoughts you can carry in your head. First, pause before you answer; that half-second gap stops the nervous rush and lets you land on something solid. Second, focus on what you're trying to say rather than how it sounds; people care more about the idea than the perfect grammar. Third, remember that being wrong is okay—it's just part of getting clear, so speak out loud even if your voice shakes a little. How does that land? **[too_long]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that's totally normal. Senior managers are busy, and it can feel like you're on a tightrope where one slip-up means the whole presentation falls down. And honestly, the fear often comes from wanting to sound perfect rather than just being clear.

So, when that feeling hits, what is the first thing you do? Do you try to memorize every single word beforehand, or does your mind start racing through scenarios of what could go wrong?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] Oh, honestly, there's a classic one: I once heard an engineer describe a database deadlock as "two people trying to hold the same key at the exact same time."

So imagine this: one developer is holding up their hand with three fingers, and the other tries to take that exact same hand. They're both locked in place until someone decides to let go. It's so simple once you say it out loud, but then you realize... wait, no, actually, that was just a joke I told myself.

But here's the real funny part: explaining APIs often involves telling people "it talks to itself," which sounds like magic until you remember that most of us have seen something talk to itself before in our lives.

So, how does that land with you? Does it help clarify things when you explain tech stuff? **[too_long]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: [chuckle] Okay, fair enough—let's test that confidence right now.

Here's the question: When a payment service fails to connect to the bank's API, do you just give up immediately, or is there a pattern you follow to try again? If you have a pattern, what are the two main things you usually control in those retries?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: [chuckle] Exactly right—those are the two pillars. A retry tries to recover from the hiccup, while the timeout sets a hard limit so you don't wait forever on a broken connection.

So if I asked you: "What happens if you set a timeout of 5 seconds but keep retrying until success?" How would that work in practice? Do you back off—wait longer between tries—or do you just keep trying every second?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: [chuckle] Oh, glad it stuck. You know, the real test isn't just knowing what happens when a timeout fails—that's the easy part. The hard part is explaining *why* you chose those specific times and how much money that decision might save or cost.

So if someone asked you, "How do you decide how long to wait before retrying?" instead of giving me a technical answer, tell me what kind of trade-off you're balancing? Are you thinking about server load, user experience, or maybe just keeping the bank happy? **[markdown, too_long]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:c858d76d37e4d75446894f6bca07903d1dec920cf955d1d24264a40d744eea15` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
