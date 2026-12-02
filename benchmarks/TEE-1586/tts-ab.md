# Kokoro-FastAPI v0.5.0 vs v0.10.0: TTS first audio (TEE-1586)

Host: fedora (RTX 5090 Laptop, driver 620.73.04). Request: the agent's own `/dev/captioned_speech` body
(`agent/captioned_gate.py`, voice `af_bella`, `wav`, non-streaming), 8 fixed sentences x 15 reps (GPU) or
x 5 reps (CPU) after 3 warm-up posts, one container at a time on port 18880, order v0.5.0, v0.10.0, v0.5.0,
v0.10.0. Probe: `benchmarks/TEE-1586/ab_tts.py`. Raw JSON in `tts-ab/`. All numbers measured.

## GPU (image `-gpu:<tag>-cu128`), ms, P50 / P95 over all sentences (n=120 per cell)

| Request | v0.5.0 run 1 | v0.10.0 run 1 | v0.5.0 run 2 | v0.10.0 run 2 |
|---|---|---|---|---|
| avatar off (agent default, no timestamps) | 29.2 / 40.1 | 29.4 / 39.9 | 29.3 / 40.3 | 29.1 / 39.9 |
| avatar on (word timestamps) | 29.6 / 40.4 | 29.0 / 40.5 | 29.3 / 39.3 | 29.0 / 40.2 |

## GPU per sentence, avatar off, ms P50 (mean of the two runs)

| Sentence | chars | v0.5.0 | v0.10.0 |
|---|---|---|---|
| That makes sense. | 17 | 23.6 | 23.2 |
| Tell me more about that. | 24 | 24.1 | 24.1 |
| I hear you, and that sounds really frustrating. | 47 | 28.5 | 28.6 |
| Let's try that one more time, a little slower. | 46 | 28.8 | 28.5 |
| What do you think the interviewer was really asking you there? | 62 | 29.2 | 29.5 |
| Good start, but your answer ran long, so try opening with the result. | 69 | 34.8 | 34.6 |
| Take a breath, then walk me through the situation and what you personally decided to do. | 88 | 37.0 | 37.1 |
| You said you led the project, so tell me about the hardest disagreement on the team and how it ended. | 101 | 39.8 | 39.4 |

## CPU image on fedora's CPU (`-cpu:<tag>`), ms, P50 / P95 (n=40 per cell)

| Request | v0.5.0 | v0.10.0 |
|---|---|---|
| avatar off | 840.5 / 1357.7 | 831.2 / 1119.0 |
| avatar on | 747.4 / 1269.0 | 838.2 / 1140.1 |

## Response shape

Both versions, GPU and CPU: top-level keys `audio`, `audio_format`, `timestamps`; `audio_format` is
`audio/wav`; audio is 24 kHz mono 16-bit PCM in a streaming WAV header (RIFF and data sizes `0xFFFFFFFF`,
same in v0.5.0); timestamps are `[{word, start_time, end_time}]` and are identical for the capture
sentence; avatar off returns no timestamps. Voices listed by `/v1/audio/voices`: 67 in v0.5.0, 72 in
v0.10.0; all 13 voice ids the app uses are present in both. Audio bytes are not identical between
versions (rms difference 6% of signal, GPU length differs by 42 samples).
