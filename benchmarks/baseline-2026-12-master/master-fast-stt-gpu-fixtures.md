# Voice benchmark: master-fast-stt-gpu-fixtures

- Run: 2026-12-01T22:46:04+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `2996b7c51f4ceb96f3ce5c236b4ffb139ff769ac`, local untracked: docker-compose.override.yml; harness `86a8f89ca396c1c346fff92d56e543a1157ca95e`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1123.3 | 1310.4 | 5 |
| Speech end to agent `thinking` | 487.7 | 746.9 | 5 |
| Agent EOU delay | None | None | 0 |
| Agent STT | None | None | 0 |
| Agent LLM TTFT | 340.9 | 356.4 | 6 |
| Agent TTS TTFB | 67.9 | 85.7 | 19 |
| Agent e2e (excludes EOU delay) | None | None | 0 |
| STT end of speech to last final (direct WS) | 126.4 | 419.4 | 15 |
| STT end of speech to first final (direct WS) | 126.4 | 419.4 | 15 |
| LLM TTFT (direct /v1, agent prompt) | 272.6 | 287.6 | 10 |
| TTS sentence first audio (direct Kokoro) | 27.9 | 45.4 | 10 |

Voice-to-voice P50 target < 1000 ms: **not met** (1123.3 ms, n=5, 0 failed turns).

## STT WER: streamed 0.0, whole-file 0.0 over 5 clips

| Clip | WER streamed | WER whole-file | Finals | Trailing drop |
|---|---|---|---|---|
| 1089-134686-0000.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0001.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0002.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0003.wav | 0.0 | 0.0 | 1 | False |
| 1089-134686-0004.wav | 0.0 | 0.0 | 2 | False |

## VRAM (resident after the run): 6859.0 of 24463.0 MB, peak sampled 7388.0 MB

| Container | MB |
|---|---|
| kokoro | 1378 |
| nemo-stt | 3036 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 17 replies

## Persona transcript (voice loop; 0 flagged of 5)

1. User: he hoped there would be stew for dinner turnips and carrots and bruised potatoes and fat mutton pieces to be ladled out in thick peppered flour fattened sauce
   Agent: Right then — so you use that long sentence structure when you are deliberately trying to paint a picture with food? The focus should be on the texture and smell implied by those adjectives you used, especially "fattened" and "peppered." It's about getting stuck in that sensory language while still flowing naturally.
2. User: stuff it into you his belly counselled him
   Agent: Yeah — that short phrase is much punchier. When you’re trying to achieve a specific tone, just distill the core emotion or idea and let the delivery carry the rest. See how a direct statement lands with less effort than a long descriptive block? You nailed it there; concise wins.
3. User: after early nightfall the yellow lamps would light up here and there the squalid quarter of the brothels
   Agent: Oh, I see what you mean — that phrasing gives that exact sense of dimness and decay immediately. Instead of saying "light up," it’s more precise to say they were casting shadows or bleeding through the grimy windows. Does that sound right? Make sure you practice bringing out those specific visual details in your voice on purpose, just for a moment.
4. User: hello bertie any good in your mind
   Agent: Wait — is 'Bertie' referring to someone else or something in the text? You should always pause briefly before asking a rhetorical question like that until you’ve made sure there isn't an answer right in front of you. We need to make the listener wait, so I’ll just ask: what would be worth knowing about him personally?
5. User: number ten fresh nelly is waiting on you good night husband
   Agent: Mm, yeah — that settles it with a definitive tone. The key here was dropping right into the conclusion so there wasn't any ambiguity left for them to pull apart. Good work; you kept that final sentence crisp and powerful.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:a602988960e27fd07a178dced19b6f65ddbca77b96fbc5b313187960459c4c1d` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128 | `sha256:81a6937f1ea24cd4a729de517385074cb4ee113ed9ba70bde0557ac912451712` |
| livekit-server | livekit/livekit-server:v1.10.1 | `sha256:698a13999b4b2285866a32903724884b1e10c03259526391d9b3a72d9b73bbb4` |
| nemo-stt | rehearsal-nemo-stt | `sha256:7d6bf31d6013d33d8d2c29a85dfc70feab4d744615f4b4b9e996f272285938ba` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:fc67c3d8be289ba6e61931f540d94bfa39970ef0b2ba0a2c4186ccc4d30a99af` |
