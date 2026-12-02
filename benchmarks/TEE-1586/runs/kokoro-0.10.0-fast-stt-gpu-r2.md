# Voice benchmark: kokoro-0.10.0-fast-stt-gpu-r2

- Run: 2026-12-02T01:49:06+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `00b7898ca32b23f2acc125a32c4233d7f161287a`, local untracked: docker-compose.override.yml; harness `00b7898ca32b23f2acc125a32c4233d7f161287a`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1609.0 | 1936.2 | 20 |
| Speech end to agent `thinking` | 844.4 | 891.6 | 20 |
| Agent EOU delay | 698.5 | 751.6 | 20 |
| Agent STT | 40.0 | 48.1 | 20 |
| Agent LLM TTFT | 483.9 | 526.1 | 7 |
| Agent TTS TTFB | 94.5 | 160.1 | 20 |
| Agent e2e (excludes EOU delay) | 757.2 | 1137.2 | 20 |
| STT end of speech to last final (direct WS) | 133.4 | 428.4 | 15 |
| STT end of speech to first final (direct WS) | 133.4 | 428.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 303.1 | 1361.3 | 10 |
| TTS sentence first audio (direct Kokoro) | 38.0 | 60.0 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1609.0 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6859.0 of 24463.0 MB, peak sampled 7119.0 MB

| Container | MB |
|---|---|
| kokoro | 1378 |
| nemo-stt | 3036 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, nice — working as a back-end engineer is a great field. So tell me a little bit about your specific role now that you're talking through it out loud. And let us pick up where we left off with the database part—what exactly are you finding most interesting to pull out with those SQL or NoSQL queries right now?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Yeah — that makes sense, dealing with payments definitely requires high transaction integrity. When you're talking about your time spent there what exactly are you focusing on in terms of indexing or query optimization? For example when should performance be my biggest concern—at checkout when latency really matters?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: That sounds like solid table joining for transaction tracking — keeping that data normalized is smart. But tell me more about how you handle locking or concurrency issues when multiple users are updating those records simultaneously on the database side? That's where things can get messy quickly.
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Mm, yeah — I'm Unbound like in your prompt—a voice fluency coach. My job is just to help us build communication skills over the phone. No agenda other than getting you speaking with full confidence and precision, right? You don't have to think of it too hard; just speak naturally about our stuff.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Well — I can do that—for sure. One: Practice your explanations in front of the mirror or record yourself and review them, but another thing is focus on clarity over speed and just take time to state complex ideas clearly without rushing into the next thought. And three one’s keep practicing out loud regularly so you feel comfortable with whatever topic pops up. Try that out for an explanation about your payments service now—I'm all ears.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh, I totally hear you — explaining technical details to non-technical folks can be a real challenge! So what happens when you realize they don't follow along right away in your presentation? What's a common mistake that trips people up when talking about tech concepts?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] well — I have to be honest, the funniest part is usually realizing how much more complex words are built upon simple math, so you always have to take a deep breath and keep it light when you explain SQL joins or threading—it’s like translating a foreign script, not just reading lines.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure thing — the q is this: In a payment service that needs high reliability what's the difference between exponential backoff and simple linear backoff when dealing with API calls to third-party processors and why would you choose one over the other for managing those risks? Take your time and give me your thoughts.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah — in simplest terms a retry is just sending out that exact same request over and over until the server replies, but a timeout is about setting an absolute limit on how long you’re willing to wait before giving up and treating it as a failure, stopping the process completely. So for high reliability I'd lean toward exponential backoff—it handles rate limiting better by spacing out the immediate retries more gradually than linear backoff which can cause thundering herds on the downstream endpoint—what do you think about that?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Oh, for sure — keep focusing on structuring your explanations; use models like the 'Tell-Show-Ask' method to make complex topics flow well and sound confident rather than rambling in long paragraphs. And naturally practice explaining business impact over just technical implementation—show how that database detail translates directly into user experience or system uptime so you can communicate with managers effectively.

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
