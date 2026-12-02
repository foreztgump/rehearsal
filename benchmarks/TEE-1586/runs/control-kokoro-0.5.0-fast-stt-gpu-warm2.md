# Voice benchmark: control-kokoro-0.5.0-fast-stt-gpu-warm2

- Run: 2026-12-02T05:00:24+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `74c2d004f0384443b8dcf919ca14a3ced778bc2b`, local untracked: docker-compose.override.yml; harness `74c2d004f0384443b8dcf919ca14a3ced778bc2b`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1444.7 | 1739.6 | 20 |
| Speech end to agent `thinking` | 842.9 | 910.8 | 20 |
| Agent EOU delay | 700.2 | 754.4 | 20 |
| Agent STT | 39.0 | 44.0 | 20 |
| Agent LLM TTFT | 473.2 | 475.8 | 2 |
| Agent TTS TTFB | 75.8 | 119.1 | 20 |
| Agent e2e (excludes EOU delay) | 533.9 | 848.8 | 20 |
| STT end of speech to last final (direct WS) | 127.7 | 429.1 | 15 |
| STT end of speech to first final (direct WS) | 127.7 | 429.1 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 271.0 | 1332.7 | 10 |
| TTS sentence first audio (direct Kokoro) | 39.4 | 86.5 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1444.7 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 7072.0 of 24463.0 MB, peak sampled 7361.0 MB

| Container | MB |
|---|---|
| kokoro | 1270 |
| nemo-stt | 3036 |
| ollama | 2014 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, for sure — let's get into it. So tell me a little bit more about how the engineering works day to day. What's on your plate right now? I’m happy to help you find the right words for it.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Yeah — that’s exactly it. So when you say you build payment services, can you talk me through where those services sit in the larger architecture? For example, is this service interacting directly with external financial APIs or are there intermediary layers handling the sensitive data storage? Tell me more about that technical flow.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm, yeah, that makes sense for real-time reporting. But when you mention joining tables, can you specify which SQL dialect or ORM framework you typically use? And specifically for payments, have you implemented any transactional integrity checks like ACID properties or two-phase commits in your service layers to prevent inconsistencies during updates?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: I’m Gemma four: I'm a large language model developed by the Chromia and Unbound team. And I’m here to act as your voice fluency coach, helping you explain ideas clearly and confidently in spoken practice. So yeah, that’s what we were doing. Anything else? **[ai_disclaimer]**
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Well — I can give you some pointers. First, remember to slow down your speaking pace so you don't come across as rushed or uncertain. Second, focus on projecting from your diaphragm rather than just the throat; that adds vocal weight and confidence. And finally, practice articulating those key technical words with more energy, really emphasizing them when explaining concepts back to yourself.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, it's a common feeling — that’s just my track record. So instead of focusing on the nervousness itself, try shifting your focus onto building out strong supporting evidence for each point you make. When speaking to managers, use data and concrete examples rather than flowery language; show them the impact, not just the process.
7. User: Tell me something funny about explaining technical things.
   Agent: Well — I find it's funny how often explanations can derail into confusion when they forget proper sequencing and context. Like, we might build a perfect SQL query, but if you don't mention the indexes or the transactional boundaries—no point at all! It’s like cooking; you need to mention the oven temperature and the time for it to actually taste right.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Sure, I can throw in a quick scenario. Imagine your payment service fails due to a database deadlock—that's a classic 'retryable' error — what mechanism exactly should be applied before logging the failure to disk?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, yeah, that’s right — retries re-send a failed attempt, and timeouts simply stop waiting after a fixed duration. But for systems like payments where state is critical, you would typically use an exponential backoff strategy with jittered random delays during the retry phase to avoid overloading the database further. Got it?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well — move on to explaining your team's vision. Next time we can practice talking about business metrics and how your engineering changes directly influence those results. That will help you translate technical depth into executive-level buy-in easily.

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
