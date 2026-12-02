# Voice benchmark: soak-new-2

- Run: 2026-12-02T06:53:11+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `5b398b920d5d48da0f347b4bdfff09238dc88444`, local untracked: docker-compose.override.yml; harness `5b398b920d5d48da0f347b4bdfff09238dc88444`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1675.3 | 1856.5 | 40 |
| Speech end to agent `thinking` | 856.2 | 904.2 | 40 |
| Agent EOU delay | 696.2 | 745.4 | 40 |
| Agent STT | 33.5 | 45.0 | 40 |
| Agent LLM TTFT | 485.6 | 515.9 | 34 |
| Agent TTS TTFB | 118.9 | 149.6 | 40 |
| Agent e2e (excludes EOU delay) | 808.6 | 1029.2 | 40 |

Voice-to-voice P50 target < 1000 ms: **not met** (1675.3 ms, n=40, 0 failed turns).

## VRAM (resident after the run): 6919.0 of 24463.0 MB, peak sampled 8866.0 MB

| Container | MB |
|---|---|
| kokoro | 1398 |
| nemo-stt | 3076 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 42 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Yeah — that's exactly it, nice. so besides payments and the database part can you tell me about your deployment pipeline process how are things typically put into production?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Hmm yeah payment systems need to be super reliable So when you focus on those databases what's your typical approach to sharding or partitioning for scaling purposes?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm yeah that part sounds like standard SQL operations. But when dealing with high transaction volumes does it ever become an issue with read-write contention or locking mechanisms?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, thanks for asking — I’m Gemma 4 built the Unbound AI by me. The goal is all about speaking practice so you can explain complex ideas clearly and precisely in a real conversation setting. Pretty straightforward though. Do you feel that makes sense?
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Yeah — I can definitely do that; there are three things: first be mindful when you speak don’t rush and take your time second practice articulation out loud regularly so it becomes second nature and third remember good posture it really helps with presence. How does that sound?
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm yeah That's totally normal Don't forget your technical knowledge is what matters most; they want you to be sharp and accurate not necessarily fluent in every single thing but confident in the stuff you know. Do you find that focusing on just articulating the facts instead of trying to sound like a robot helps reduce the pressure?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] okay sometimes it’s a whole affair not I'm going to give you an actual joke but think of it like when you try to explain complex infrastructure decisions to folks who only care about shipping trucks they go "wow" mostly because your map and the road are pretty clear even if they don't know where the intersection is.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Oh, for sure — let’s test that knowledge then I'll ask: what's the difference between a retry mechanism and a timeout in system architecture terms? Take your time while you think about it.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm yeah that’s generally true but there are nuances You gotta remember that a retry usually comes with exponential backoff so the client doesn't hammer the server immediately while the timeout is just an absolute kill switch if something hangs for too long. Make sure to articulate that 'exponential backoff' part when speaking about resilience patterns; it shows you look past the surface level.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Next time we can focus on using more vivid language and avoiding vague phrases like "somehow" or "a lot of"—we want you to articulate *why* things happened not just state the facts. Try explaining a recent project bottleneck in three specific sentences instead of one long paragraph. What do you say? **[markdown]**

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:e03372023f78f7adea69f09260f80deaf32a3aae6c75c0e014c567709481abb7` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu | `sha256:f34ba8c18ad2694f4e0cdd08554d3d2e3164220df70c2271bd68f0dce3731094` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:c4aa981403f9fcfb003b4946bbd8ee0804c438e3e7e4d1918fac78d3a825684e` |
