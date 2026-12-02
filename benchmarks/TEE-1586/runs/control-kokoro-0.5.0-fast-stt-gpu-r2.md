# Voice benchmark: control-kokoro-0.5.0-fast-stt-gpu-r2

- Run: 2026-12-02T02:03:21+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `00b7898ca32b23f2acc125a32c4233d7f161287a`, local untracked: docker-compose.override.yml; harness `00b7898ca32b23f2acc125a32c4233d7f161287a`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1565.0 | 1767.5 | 20 |
| Speech end to agent `thinking` | 847.0 | 882.9 | 20 |
| Agent EOU delay | 702.8 | 753.0 | 20 |
| Agent STT | 41.5 | 57.2 | 20 |
| Agent LLM TTFT | 460.4 | 555.0 | 7 |
| Agent TTS TTFB | 103.7 | 152.3 | 20 |
| Agent e2e (excludes EOU delay) | 683.8 | 895.8 | 20 |
| STT end of speech to last final (direct WS) | 125.9 | 427.4 | 15 |
| STT end of speech to first final (direct WS) | 125.9 | 427.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 289.0 | 1343.5 | 10 |
| TTS sentence first audio (direct Kokoro) | 40.2 | 127.1 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1565.0 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6813.0 of 24463.0 MB, peak sampled 7073.0 MB

| Container | MB |
|---|---|
| kokoro | 1332 |
| nemo-stt | 3036 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: So well, if you’re focused on payments and the database, can you explain how that translates into making sure those transactions are secure and efficient? Give me an example of a time someone asked you for a specific security measure or optimization.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Right, so building payment services involves more than just coding; it requires understanding transaction integrity and keeping data safe from attacks, especially since money is involved. You build these services—for example, using technologies like SQL or NoSQL databases—and you have to make sure each payment flows correctly without errors or security breaches. It’s about reliability and speed at the same time so people can trust the system.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm, yeah, that makes sense, but 'joining' tables is what happens most often in relational databases like SQL when you query information across related entities like invoices or amounts. When you say ‘transaction record,’ are you referring to an immutable log of events? And how do you handle the consistency and speed when multiple users might be accessing those totals simultaneously?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh, nice. So I’m your Voice Fluency Coach. We're here to practice speaking things out loud so you can communicate ideas clearly, confidently, and precisely in a wide range of work scenarios. Basically, we use spoken conversation as the sandbox for practicing complex topics across anything from tech terms like that back-end stuff to everyday professional language.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Well, one is always start with what you know—I mean, be clear about your context right away before diving into the details and practice. The next thing is paying attention to your speech pace; don't rush it like you’re trying to finish a race, let every point land thoughtfully. And finally, try practicing explanations out loud in front of a mirror or even record yourself—it helps build that muscle memory for smooth delivery over time.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Yeah — that’s exactly it; nervousness often comes from feeling underprepared to answer tough questions quickly and accurately. So, maybe I can practice simulating those high-stakes explanations with you, where we focus on clarity and impact rather than speed? Should we try something like explaining a complex payment logic simply, just so you can get comfortable with the structure?
7. User: Tell me something funny about explaining technical things.
   Agent: [chuckle] well, i don’t have any actual jokes that come up often; but there is this joke where a guy tries to explain his job to his grandmother and ends up using so much acronyms and jargon she just stares blankly at him asking if he means 'the whole thing you spend all day coding.'
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Of course. So, in the context of building those payment services, when you're dealing with external calls—say to a third-party API for authorization—what’s the practical difference between implementing exponential backoff for retries versus using a fixed timeout limit? Try explaining that trade-off clearly.
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm, okay, that’s the basic mechanical difference. But where do you see the practical impact on the system performance or risk profile? Specifically, how does setting one versus the other affect latency during high-volume load or when external services are experiencing intermittent failures? Try to bring in a real example of where using backoff specifically helps avoid overwhelming the downstream service.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Mm — you can focus on refining your explanation flow as I mentioned; making sure every technical term flows smoothly into the next concept without stumbling. And if you want to push further, try practicing explaining the data schema of one of those tables in detail; it helps build that visual and linear communication skill you need for senior managers.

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
