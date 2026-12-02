# Voice benchmark: smoke

- Run: 2026-12-02T19:25:59+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `441aaeccf3ff2665b4ebaff39bf9ac18b2c2e423`, local untracked: docker-compose.override.yml; harness `441aaeccf3ff2665b4ebaff39bf9ac18b2c2e423`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1009.7 | 1009.7 | 1 |
| Speech end to agent `thinking` | 800.1 | 800.1 | 1 |
| Agent EOU delay | 671.5 | 671.5 | 1 |
| Agent STT | 37.0 | 37.0 | 1 |
| Agent LLM TTFT | None | None | 0 |
| Agent TTS TTFB | 68.0 | 68.0 | 1 |
| Agent e2e (excludes EOU delay) | 114.4 | 114.4 | 1 |

Voice-to-voice P50 target < 1000 ms: **not met** (1009.7 ms, n=1, 0 failed turns).

## VRAM (resident after the run): 5377.0 of 24463.0 MB, peak sampled 5637.0 MB

| Container | MB |
|---|---|
| kokoro | 1198 |
| nemo-stt | 1782 |
| ollama | 1968 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1590 |

## Reasoning leaks: 0 in 1 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 1)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Oh, nice. Let's start there. Can you tell me in your own words what exactly you do as a backend engineer?

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:ca0076caa28a712e3ef6ab151f7bfcf09550959ea4d81b2b7671a945a9d19d68` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt:tee1587 | `sha256:a4058f985c77b52a77b01dd13f02e6f3c5bb288b97dcf4bba1e20136f6f7e31c` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
