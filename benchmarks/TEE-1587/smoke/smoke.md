# Voice benchmark: smoke

- Run: 2026-12-02T20:15:29+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `5210aca7455ac84418f743161dc2c0b423b90d7e`, local untracked: docker-compose.override.yml; harness `5210aca7455ac84418f743161dc2c0b423b90d7e`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1046.4 | 1046.4 | 1 |
| Speech end to agent `thinking` | 853.4 | 853.4 | 1 |
| Agent EOU delay | 706.4 | 706.4 | 1 |
| Agent STT | 45.0 | 45.0 | 1 |
| Agent LLM TTFT | 30.7 | 30.7 | 1 |
| Agent TTS TTFB | 73.6 | 73.6 | 1 |
| Agent e2e (excludes EOU delay) | 90.0 | 90.0 | 1 |

Voice-to-voice P50 target < 1000 ms: **not met** (1046.4 ms, n=1, 0 failed turns).

## VRAM (resident after the run): 5182.0 of 24463.0 MB, peak sampled 5441.0 MB

| Container | MB |
|---|---|
| kokoro | 1072 |
| nemo-stt | 1712 |
| ollama | 1968 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1590 |

## Reasoning leaks: 0 in 1 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 1)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: So I totally get it. Tell me a bit about what you actually do in your day to day.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:2553c6d64e877d602886549712af5e4be804fa7eecc051d0b13c7c9beff1a765` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt:tee1587 | `sha256:b6b8ea9ea7d66b2f6dbae5723d5a398739df74e81916f3d696d4178ee8dae022` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu:tee1587 | `sha256:81f00bb19b39658ea6847376cbd355d351f9ceb2844792ea1eb2fbeb07fcf9d8` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
