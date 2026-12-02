# Voice benchmark: smoke

- Run: 2026-12-02T19:51:13+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `aadc4875d946edf598fb82a638600a46cb375804`, local untracked: docker-compose.override.yml; harness `aadc4875d946edf598fb82a638600a46cb375804`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.40.19

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1113.1 | 1113.1 | 1 |
| Speech end to agent `thinking` | 894.5 | 894.5 | 1 |
| Agent EOU delay | 756.3 | 756.3 | 1 |
| Agent STT | 44.0 | 44.0 | 1 |
| Agent LLM TTFT | 24.4 | 24.4 | 1 |
| Agent TTS TTFB | 50.8 | 50.8 | 1 |
| Agent e2e (excludes EOU delay) | 125.8 | 125.8 | 1 |

Voice-to-voice P50 target < 1000 ms: **not met** (1113.1 ms, n=1, 0 failed turns).

## VRAM (resident after the run): 5164.0 of 24463.0 MB, peak sampled 5423.0 MB

| Container | MB |
|---|---|
| kokoro | 1054 |
| nemo-stt | 1712 |
| ollama | 1968 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1590 |

## Reasoning leaks: 0 in 1 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 1)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Okay, good. So tell me in your own words what it is you do day to day.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:79ea87a9452d6b4a2db2ee9acbf80be8d35c11b81da9d547f3721578ced5dc74` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt:tee1587 | `sha256:1e6c1864e61f6c33904c17d529ed279b1dc7b40abe5822849279ee5fac9dc7e9` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu:tee1587 | `sha256:a75a7c6d06d83fcb1a8ba77be699e5f49730d458f968e300d8babf3e1f9c829e` |
| ollama | ollama/ollama:0.40.19 | `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` |
