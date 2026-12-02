# Voice benchmark: soak-control-1

- Run: 2026-12-02T06:32:18+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `5b398b920d5d48da0f347b4bdfff09238dc88444`, local untracked: docker-compose.override.yml; harness `5b398b920d5d48da0f347b4bdfff09238dc88444`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1533.5 | 1743.4 | 40 |
| Speech end to agent `thinking` | 842.2 | 891.3 | 40 |
| Agent EOU delay | 697.1 | 741.7 | 40 |
| Agent STT | 37.5 | 46.2 | 40 |
| Agent LLM TTFT | 489.1 | 1799.1 | 8 |
| Agent TTS TTFB | 76.1 | 124.0 | 40 |
| Agent e2e (excludes EOU delay) | 632.0 | 845.2 | 40 |

Voice-to-voice P50 target < 1000 ms: **not met** (1533.5 ms, n=40, 0 failed turns).

## VRAM (resident after the run): 6871.0 of 24463.0 MB, peak sampled 8818.0 MB

| Container | MB |
|---|---|
| kokoro | 1352 |
| nemo-stt | 3074 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 42 replies

## Persona transcript (voice loop, kokoro audio; 2 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, for sure — let's get into it. So when you say services that handle payments could you walk me through exactly how that works? And then tell me more about your database responsibilities, what are the key things you focus on there. Take your time and explain away.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, I hear you. So when you say services that handle payments could you walk me through exactly how that works? Like, what’s the flow from user to payment processing? And then tell me more about your database responsibilities, what are the key things you focus on there.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Good start. Yeah — that’s exactly it. You build services that handle payments and spend time with the database where you keep transaction records and use JOINs to calculate totals. But when you say ‘join', what sort of SQL or ORM syntax are you typically using for those queries?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, that’s a good question. Well, I'm Gemma 4 I'm an open weights language model developed by Google DeepMind. And here, my purpose is just to be your voice fluency coach. To help you practice explaining ideas clearly and confidently in spoken conversation across various topics. So what do you want to cover now? **[ai_disclaimer]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Okay, I can give you that. First, think about the nouns and verbs in your sentence—be specific with your vocabulary instead of using vague language. Second, focus on pacing; slow down and allow pauses when you need to gather your thoughts. And third, rehearse out loud constantly so that it becomes second nature during actual conversation.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: That’s totally normal, yeah. So here's the thing with senior management is they usually want to see the high-level impact not all the fine details. Instead of diving into every semicolon and function, summarize your work in terms of business outcomes like revenue or efficiency gained from those payments you build. Does that sound right?
7. User: Tell me something funny about explaining technical things.
   Agent: [laugh] okay, I’m going to tell you a quick one — remember when someone used to explain their website's latency in milliseconds and then stopped because the audience just stared blankly? That’s the danger zone where your brain knows everything but your mouth forgets how to turn it into something digestible.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure thing. Okay, imagine a payment microservice that needs to call an external banking API. If the request doesn't resolve within its defined timeout, what's the proper pattern for handling it so sure we don't lose data on our side?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah, that’s the basic mechanic. But when you talk to senior managers you gotta explain *why* you chose one over the other — perhaps you use an exponential backoff with retries but a hard stop on timeouts is better for immediate operational feedback. You understand why you pick and place your bets on those configurations right? **[markdown]**
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well, based on what we’ve covered focusing on those technical concepts, maybe practice explaining more abstract system design ideas or business metrics when talking to non-technical people. You start by mapping your technical knowledge onto something concrete like revenue impact. Stick to that for a few sessions and see how you feel about articulating the value of your code under pressure.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:e03372023f78f7adea69f09260f80deaf32a3aae6c75c0e014c567709481abb7` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu | `sha256:f34ba8c18ad2694f4e0cdd08554d3d2e3164220df70c2271bd68f0dce3731094` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:c4aa981403f9fcfb003b4946bbd8ee0804c438e3e7e4d1918fac78d3a825684e` |
