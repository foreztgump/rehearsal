# Voice benchmark: floor-qwen35-2b-shipped-1

- Run: 2026-12-02T13:25:46+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`, local untracked: docker-compose.override.yml; harness `e4feca60d2d5d4bdf9d4f1002758c5d01f345492`
- LLM tier: **better** `job3-h2b`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1076.5 | 1416.4 | 20 |
| Speech end to agent `thinking` | 840.6 | 880.5 | 20 |
| Agent EOU delay | 683.9 | 743.1 | 20 |
| Agent STT | 30.5 | 35.0 | 20 |
| Agent LLM TTFT | 66.0 | 2854.0 | 9 |
| Agent TTS TTFB | 78.7 | 92.0 | 20 |
| Agent e2e (excludes EOU delay) | 157.9 | 473.7 | 20 |
| STT end of speech to last final (direct WS) | 126.8 | 419.9 | 15 |
| STT end of speech to first final (direct WS) | 126.8 | 419.9 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 26.4 | 47.4 | 10 |
| TTS sentence first audio (direct Kokoro) | 36.4 | 49.3 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1076.5 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6607.0 of 24463.0 MB, peak sampled 7134.0 MB

| Container | MB |
|---|---|
| kokoro | 1442 |
| nemo-stt | 3036 |
| ollama | 1700 |
| ollama model `job3-h2b:latest` size_vram | 1393 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Got it — so your main job is building services like payment systems and databases, right? That sounds exactly like the role you described. So you're really focused on reliability and security there?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: That's spot-on. You're handling critical infrastructure for all user experiences, so your work directly impacts how much money gets processed and how fast things go.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: That's a solid way to put it — you're querying data from your database. So what does that mean for the system?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Okay, so I'm your voice fluency coach, basically here to help you speak up in professional situations without sounding stiff. You want to sound confident? Then let's try explaining something from your daily life or work with me right now. What's on your mind?
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Okay, so you want three quick tips to sound more confident in your own voice? Here we go: first, speak up even when you feel nervous; second, keep sentences short and punchy so they land clearly; third, focus on being clear about what you mean rather than trying to be perfect. So those are the points I'm looking at right now.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: That's a real challenge — senior managers want clarity and confidence in every word. You know what you mean? Speak up even if it feels shaky, but keep your sentences short so they land clearly. That's exactly how you handle it.
7. User: Tell me something funny about explaining technical things.
   Agent: Okay, so let's try a joke about that. Imagine trying to explain a database query to a friend who doesn't know computers. You say, "I'm joining the tables to find the totals." They look at you like you're lost in space and ask, "So what?" You say, "Yeah, I mean, summing up the data." And they laugh because they finally get it! So that's how you turn a dry technical term into something relatable and human. **[too_long]**
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Okay, so let's try a quick one on your own. How many times would you retry a failed request if it fails once? And how many if it fails twice?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: That's a solid way to put it — you're handling failures gracefully by either retrying or stopping the clock. So how do you decide which path to take when something goes wrong?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Okay, so if we keep this up, what's your next move? Want to drill down into a specific code snippet, or maybe try explaining how a caching layer works in plain English? Let me know where you want to focus!

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:c858d76d37e4d75446894f6bca07903d1dec920cf955d1d24264a40d744eea15` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:0789ce2d0e8328718556ad02ee28293162bd275e2fdc868546d45aa5b2732b1f` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
