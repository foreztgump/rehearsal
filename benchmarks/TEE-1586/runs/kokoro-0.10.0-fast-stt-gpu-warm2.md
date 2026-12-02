# Voice benchmark: kokoro-0.10.0-fast-stt-gpu-warm2

- Run: 2026-12-02T04:45:13+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `74c2d004f0384443b8dcf919ca14a3ced778bc2b`, local untracked: docker-compose.override.yml; harness `74c2d004f0384443b8dcf919ca14a3ced778bc2b`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1461.8 | 1760.2 | 20 |
| Speech end to agent `thinking` | 843.4 | 879.1 | 20 |
| Agent EOU delay | 691.8 | 720.9 | 20 |
| Agent STT | 35.0 | 45.2 | 20 |
| Agent LLM TTFT | 493.3 | 506.7 | 3 |
| Agent TTS TTFB | 63.5 | 102.3 | 20 |
| Agent e2e (excludes EOU delay) | 543.9 | 889.9 | 20 |
| STT end of speech to last final (direct WS) | 127.0 | 419.8 | 15 |
| STT end of speech to first final (direct WS) | 127.0 | 419.8 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 276.2 | 1312.7 | 10 |
| TTS sentence first audio (direct Kokoro) | 38.5 | 57.5 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1461.8 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6809.0 of 24463.0 MB, peak sampled 7224.0 MB

| Container | MB |
|---|---|
| kokoro | 1320 |
| nemo-stt | 3036 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, that sounds like fun. So the key is breaking down complex ideas into something easy—like telling your story clearly and precisely. We're looking at how you communicate your technical expertise so it’s understood by anyone involved.

So let’s start with what you do as a back-end engineer in simple terms, how would you explain that to say, just for fun?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah — building microservices for payments is pretty clear on its own. You handle all the business logic and making sure transactions happen smoothly without glitches. And working with the database means you’re keeping track of everything happening in real-time—like user accounts, transaction history, or payment status. That's a lot to focus on in terms of data integrity.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Yeah — that’s exactly it. You take those flat lists from different parts of your database and actually make sense of them using joins so you can pull out exact figures—like summing up all pending payments. And then you update things based on those calculated results, right? That's handling the full transaction lifecycle pretty much in real time. Nice.
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh — I’m Unbound—the model by me Chromia. And well, my purpose is to help people communicate things better with more fluency and precision through spoken practice sessions like this one. You know, just making sure the ideas come out clearly and confidently when speaking them aloud. So there you go.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Of course — I can offer some pointers for that confidence boost. One is to slow down your speech so it sounds intentional, not rushed by nervousness. Two is making eye contact when speaking, even if it’s just into the camera lens. And finally, you should practice articulating ideas out loud regularly—just like we're doing now—to make sure the material moves easily from thought to delivery.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah that’s totally normal; those interactions are high-stakes but they usually aren't an actual threat. So try preparing notes or a simple presentation outlining the key outcomes rather than trying to memorize every technical detail word for word. And when speaking—take short pauses between points and trust that your experience will shine through, not just the fancy words.
7. User: Tell me something funny about explaining technical things.
   Agent: [laugh] okay — I remember one time when a team lead was trying to explain a database schema migration to an executive board. He started talking very fast and ended up using terminology that sounded like he was reading off the back of a napkin, so they all just sat in silence until someone else summarized it nicely. So sometimes being clearer is funnier than being deep technically.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Of course — let's try that out. For retries and timeouts, when making an API call and it fails due to a temporary network error—what’s the difference between an exponential backoff strategy versus a fixed sleep duration in terms of overall reliability over extended failures? Explain that for me.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah — that’s the basic function of each. But when we talk about exponential backoff versus fixed sleep—it’s all about managing cascading failures. A fixed sleep duration means retries are sent at predictable intervals; exponential backoff sends them further apart as they fail more times to give the service more breathing room, which tends to be safer for brittle systems.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: So right now you've built up a solid foundation speaking about technical concepts under pressure; but it would be good to practice shifting smoothly between topics and using more evocative language. Focus on making your explanations sound conversational rather than purely instructional, so you sound less like a textbook and more like an expert who is actively talking to someone in the room.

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
