# Voice benchmark: master-fast-stt-gpu-repeat

- Run: 2026-12-01T22:20:52+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `2996b7c51f4ceb96f3ce5c236b4ffb139ff769ac`, local untracked: docker-compose.override.yml; harness `86a8f89ca396c1c346fff92d56e543a1157ca95e`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1444.8 | 1692.6 | 20 |
| Speech end to agent `thinking` | 843.8 | 893.5 | 20 |
| Agent EOU delay | None | None | 0 |
| Agent STT | None | None | 0 |
| Agent LLM TTFT | 402.9 | 500.0 | 20 |
| Agent TTS TTFB | 60.4 | 112.6 | 59 |
| Agent e2e (excludes EOU delay) | None | None | 0 |
| STT end of speech to last final (direct WS) | 132.7 | 427.4 | 15 |
| STT end of speech to first final (direct WS) | 132.7 | 427.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 277.5 | 303.3 | 10 |
| TTS sentence first audio (direct Kokoro) | 47.6 | 105.9 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1444.8 ms, n=20, 0 failed turns).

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

## Persona transcript (voice loop; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Yeah — that’s exactly it. So when you talk about building services that handle payments and focusing on the database, how do you explain the importance of that work to someone who doesn't know tech? Think simple terms; like saying what your specific function at their core is.
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Right. So payments service — you want to explain why it matters beyond just taking money. What's one big benefit for the business when it runs correctly?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Mm, yeah, that makes sense. So you're basically making sure everything stays accounted for and accurate by joining related data points into one consistent record. That's key, so when you talk about database optimization there, what are some common bottlenecks in payment handling?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: Well — for sure. I’m a voice fluency coach. I just pull learners into spoken conversations and help them articulate their thoughts clearly over time using specific prompts like that. We're going to practice talking about any topic you want—tech, business, anything at all. There are no right or wrong answers; it’s really about getting the words flowing naturally.
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: So I see. Instead of just listing them, let's talk through one of those ideas in more detail first. Which one are you most curious about right now? Like maybe practicing your opening lines or how to handle technical questions?
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that’s totally normal. But actually, having experience is the main confidence booster, you know? When you already build those payments services and manage databases, there's solid ground under your feet. So what if this week we focus on phrasing explanations more concisely for a broader audience? We can work through some practice sentences next time—how about that?
7. User: Tell me something funny about explaining technical things.
   Agent: [laugh] okay, I’m going to try and get the point across without using too many obscure YAML concepts with my explanations. It’s less about making your manager a developer. More like you're translating SQL into business value—like saying "we saved time" instead of just listing query plans.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Oh, no problem at all — let’s hit that topic. So, in your experience building those payment services, what's the primary difference between implementing a retry mechanism and setting a timeout when handling external API calls?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: Yeah — that’s exactly it, nice. A retry is about attempting the request multiple times over a failure, whereas a timeout simply prevents your service from hanging indefinitely if the response stalls—it’s more immediate risk mitigation than an actual data re-submission. Does that distinction make sense?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Mm, well — practice explanations of complex workflows in simple terms will be a solid next step for you. We can drill down into how to connect the dots between your backend work and its ultimate effect on the whole business pipeline. You’ll feel more confident explaining things when you see those connections clearly laid out.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:a602988960e27fd07a178dced19b6f65ddbca77b96fbc5b313187960459c4c1d` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:7d6bf31d6013d33d8d2c29a85dfc70feab4d744615f4b4b9e996f272285938ba` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:fc67c3d8be289ba6e61931f540d94bfa39970ef0b2ba0a2c4186ccc4d30a99af` |
