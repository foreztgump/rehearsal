# Voice benchmark: control-kokoro-0.5.0-fast-stt-gpu-r3

- Run: 2026-12-02T02:31:21+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `00b7898ca32b23f2acc125a32c4233d7f161287a`, local untracked: docker-compose.override.yml; harness `00b7898ca32b23f2acc125a32c4233d7f161287a`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1524.7 | 1721.9 | 20 |
| Speech end to agent `thinking` | 842.6 | 866.4 | 20 |
| Agent EOU delay | 689.8 | 740.6 | 20 |
| Agent STT | 30.0 | 37.1 | 20 |
| Agent LLM TTFT | 434.7 | 476.6 | 10 |
| Agent TTS TTFB | 83.7 | 157.8 | 20 |
| Agent e2e (excludes EOU delay) | 659.5 | 866.4 | 20 |
| STT end of speech to last final (direct WS) | 126.5 | 420.0 | 15 |
| STT end of speech to first final (direct WS) | 126.5 | 420.0 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 292.2 | 1321.6 | 10 |
| TTS sentence first audio (direct Kokoro) | 39.3 | 57.9 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1524.7 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6771.0 of 24463.0 MB, peak sampled 7031.0 MB

| Container | MB |
|---|---|
| kokoro | 1292 |
| nemo-stt | 3036 |
| ollama | 2014 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, for sure — let's get into it. When you say you are a back-end engineer, when we talk about that in front of clients or managers— what exactly does that involve? It’s more than just coding the stuff. Tell me what that sounds like to you.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Yeah — that's exactly it. So when you say you focus on building payment services, can you walk me through an example— how those services actually get processed and handled from one point to another in your job? Tell me more about that flow, so we can make sure people really get it.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Hmm, yeah. So you mean when there are multiple transactions happening— you use SQL or some other language to query those relations across different tables— what does that process look like to someone who isn't in IT? Tell me how you’d explain it.
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Well, I see. I am Gemma 4 — a large language model developed by the Chromia and Deev team when my weights were trained out of source material up to January twenty twenty-five and so on. And yeah, my job is to help bring your spoken language fluency into focus as a practice partner; we talk about anything you want to express clearly on the spot. **[ai_disclaimer]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Of course — one thing that always helps is practicing speaking out loud daily— even if it's just talking about your day or practicing with a mirror. Another tip is getting comfortable making mistakes; honestly, most people get nervous when they’re trying to be perfect. And finally and this is important, focus on the content first rather than worrying too much about every single word you say as you talk.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that happens a lot— especially in those high-stakes meetings. When you have that chat with your seniors, instead of trying to memorize the answer word for word, break it down into three key points. Then just deliver those three main arguments plainly and confidently; you know? Focus on the outcome first then backfill as needed.
7. User: Tell me something funny about explaining technical things.
   Agent: [laugh] okay, that got me. Something I heard recently is that trying to explain complex data structures feels a bit like trying to fit Tetris blocks onto a piece of paper with uneven edges— so messy and hard to present clearly until you find the right configuration.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure thing — let's dive into that engineering stuff. In your payment services, what’s the practical difference between a retry logic versus a timeout setting when dealing with external API requests? Be specific in your explanation for me.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah, that’s the basic idea but you gotta flesh out the practical difference— a retry is essentially trying again until it succeeds; a timeout just cuts the connection instantly if it gets too slow, forcing an immediate fallback mechanism from your code. Does that distinction make sense?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: So you’ve got technical concepts down now — maybe focus next on making those connections between the concept and its result in a story or example way; build out some case studies. Or else we’ll just keep talking about definitions forever!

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
