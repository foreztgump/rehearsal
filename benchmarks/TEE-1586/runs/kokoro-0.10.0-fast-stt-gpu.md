# Voice benchmark: kokoro-0.10.0-fast-stt-gpu

- Run: 2026-12-02T00:03:16+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `00b7898ca32b23f2acc125a32c4233d7f161287a`, local untracked: docker-compose.override.yml; harness `00b7898ca32b23f2acc125a32c4233d7f161287a`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1571.4 | 1944.0 | 20 |
| Speech end to agent `thinking` | 860.0 | 885.5 | 20 |
| Agent EOU delay | 689.9 | 748.2 | 20 |
| Agent STT | 35.0 | 41.2 | 20 |
| Agent LLM TTFT | 481.2 | 1355.7 | 9 |
| Agent TTS TTFB | 111.5 | 179.1 | 20 |
| Agent e2e (excludes EOU delay) | 688.5 | 1088.5 | 20 |
| STT end of speech to last final (direct WS) | 126.9 | 420.1 | 15 |
| STT end of speech to first final (direct WS) | 126.9 | 420.1 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 296.5 | 1344.9 | 10 |
| TTS sentence first audio (direct Kokoro) | 40.3 | 122.3 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1571.4 ms, n=20, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6915.0 of 24463.0 MB, peak sampled 7175.0 MB

| Container | MB |
|---|---|
| kokoro | 1434 |
| nemo-stt | 3036 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 32 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Right. So I'm a back-end engineer. Which means on the backend of systems for building applications and setting up databases and other software infrastructure. It is all about making sure that all of this runs smoothly and stays secure while managing the data flow, especially when we talk payments stuff where accuracy matters so much. Not exactly huh? Did I explain it clearly enough? **[too_long]**
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, you hit the core there—building those payment-related services is important — but so how would you expand on that for someone who might not know what SQL or APIs are? Try to use everyday language so we can make sure people get it.
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Hmm, yeah — joining them together is key for finding the right totals across everything, that’s really important when you're working with payments data so it looks right in all accounts. But there's more than just keeping a list—do you manage some of the other stuff like access control or error handling too?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Im Gemma four — so I was developed by Google DeepMind. And my job is to help people practice their speaking skills. Basically, it’s all about coaching you on fluency expression in a practical way so that you can speak clearly confidently and precisely whatever topic we talk about. Nice. That's the one.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Absolutely — stick to your message keep it clear and concise and practice speaking out loud often when you find yourself nervous take notes on what people do correctly just focus on improving that area rather than perfection. That's the key so don’t worry about being perfect.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah — nervousness is totally normal there So for those higher-ups you need to move away from just throwing data and focus back on what it means for the business the outcomes you know? Try framing everything in terms of how your work directly impacts revenue or efficiency instead of talking about technical implementation details. That always grabs attention much better than deep technical specs.
7. User: Tell me something funny about explaining technical things.
   Agent: Well, one time I was trying to explain a server migration to some business stakeholders — it turned into an actual argument over whether "redundant" meant "back-up or unnecessary overhead" and ended up confusing everyone with buzzwords like 'latency' versus 'throughput'. So it became more of a comedy than a serious discussion for sure. [laugh]
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Okay — I’ll hit you with one on those. Suppose we have an API endpoint that takes 5 seconds to respond; what would be the appropriate setting for a timeout when designing robust back-end services? What would've you chosen, considering network instability or sudden spikes?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah — that’s exactly it — on the first part with retries it's about trying to send the request again if there was a transient error like a network glitch or temporary server overload where you want to try living with failure for better or worse results. And the timeout stops waiting after a set period of time so your application doesn’t hang indefinitely waiting for a response that might never come back, which prevents resource locks from happening unnecessarily. So it's about graceful error handling in both cases.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well — since you've got the technical stuff down focus next on how to present those findings clearly and confidently when you’re talking to your clients or management think about creating structured communication flows for every project result. And practice summarizing the impact before launching into the details That will save you a lot of time and headaches later on, I promise.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:da2e14339305a9db10236a3e011fca2dcfbe7f48521dc300d31c7b0fc86ff89b` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu | `sha256:f34ba8c18ad2694f4e0cdd08554d3d2e3164220df70c2271bd68f0dce3731094` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:c4aa981403f9fcfb003b4946bbd8ee0804c438e3e7e4d1918fac78d3a825684e` |
