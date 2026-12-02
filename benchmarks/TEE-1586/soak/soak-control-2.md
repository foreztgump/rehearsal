# Voice benchmark: soak-control-2

- Run: 2026-12-02T07:13:50+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `5b398b920d5d48da0f347b4bdfff09238dc88444`, local untracked: docker-compose.override.yml; harness `5b398b920d5d48da0f347b4bdfff09238dc88444`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1504.7 | 1721.7 | 40 |
| Speech end to agent `thinking` | 839.9 | 884.5 | 40 |
| Agent EOU delay | 695.5 | 745.4 | 40 |
| Agent STT | 35.0 | 42.0 | 40 |
| Agent LLM TTFT | 483.8 | 505.3 | 10 |
| Agent TTS TTFB | 74.3 | 137.9 | 40 |
| Agent e2e (excludes EOU delay) | 562.6 | 861.8 | 40 |

Voice-to-voice P50 target < 1000 ms: **not met** (1504.7 ms, n=40, 0 failed turns).

## VRAM (resident after the run): 6721.0 of 24463.0 MB, peak sampled 8972.0 MB

| Container | MB |
|---|---|
| kokoro | 1252 |
| nemo-stt | 3026 |
| ollama | 2014 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 42 replies

## Persona transcript (voice loop, kokoro audio; 1 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Yeah — that's exactly it, nice. When you talk at length, try to structure it with an introduction, explanation of responsibilities, and then use concrete examples on payments and databases. It will make the points land much better with the listener. Keep practicing for sure. Want to jump into one now?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Mm, yeah, I hear you. So when we go over those payment services you're building, can you walk me through the flow from the user clicking accept to the final transaction record being committed? And if you could give me one specific instance where slow-down in a query cost you a lot of time or money, what kind of issue was it?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mmm — so using JOINs for calculating totals is fine, but when you talk about joining many large transaction tables, how do you handle the latency that comes with making those joins happen frequently? And have you ever considered denormalization or materialized views just to speed up those reads?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Oh my gosh — sorry about that. I’m the Voice Fluency Coach. So basically, it's all about practical spoken practice to help people explain their ideas clearly so they can communicate confidently in real-world scenarios. You know, just getting comfortable with how you present your technical or professional thoughts out loud.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: Yeah — I can. One is slow down. Two is make eye contact when you talk to people. And three is don't worry about making mistakes, just focus on getting the point across clearly and concisely. You know what’s most important there? It should really be that balance between precision and relaxed pace. **[too_long]**
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Oh, for sure — that happens a lot. When you're talking to your manager, you need to focus on the 'why' before the 'how'. Don't jump straight into code logic; start with the business outcome. Frame it around impact and strategy so they understand the value right away. I bet practicing those high-level summaries will make a big difference.
7. User: Tell me something funny about explaining technical things.
   Agent: Hmm — well, there’s an old saying that you should explain your work as if you were talking to your grandmother—but with better vocabulary and no jargon whatsoever. It keeps you focused on the outcome rather than just the implementation detail. I'm sure it sounds silly, but focus stays sharp when you have to translate complexity into simple concepts right away.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Yeah — bet. When designing an API interface, what is the difference between implementing a retry mechanism at the client side versus letting the load balancer or service mesh handle those request retries?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Mm — yeah right. A retry sends the exact same request again—just another attempt—while a timeout is purely about enforcing a hard stop on waiting to prevent thread blocking or resource hogging. The actual implementation varies wildly depending on which layer you’re referring to, though. It's usually an infrastructure-level concern.
10. User: Thanks, that was helpful. What should I work on next?
   Agent: So keep working through those full explanations of your payment services—try presenting and defending the architecture under pressure. And don't forget about practicing just talking for two to three minutes straight without stops or hesitations when you explain a complicated concept like eventual consistency across microservices. You’ve picked up the ball great so far. What feels like your next big gap?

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
