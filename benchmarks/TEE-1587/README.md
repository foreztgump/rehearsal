# TEE-1587: GPU speech recognition on the unified Parakeet (NeMo Speech 26.07)

Host: fedora-cf (RTX 5090 Laptop, 24463 MB, driver 620.73.04). Everything below is **measured** unless marked **inferred**. The voice-to-voice benchmark (`scripts/bench-voice.sh`, 20 turns, repeats, v2 control) was started and then stopped on the user's directive (no more benchmarking), so there is **no voice-to-voice comparison against v2**. The one turn in `smoke/` is a smoke check, not a benchmark.

## Image

`nvcr.io/nvidia/nemo-speech:26.07.00@sha256:b8b1c094...3ef0`: Python 3.13.14, NeMo 3.0.0, torch 2.12.0+cu132, numpy 2.4.4, arch list includes `sm_120`. A CUDA kernel ran on the RTX 5090 Laptop (`smoke/base-image-inspect.txt`). The built `rehearsal-nemo-stt` image is 37.4 GB on disk. Boot log: `smoke/stt-boot.log` (model loaded and healthy).

## Accuracy: LibriSpeech sample, in-process, same 464 utterances for every row

Every 12th utterance of test-clean (219) and test-other (245), 3227 s of audio. Streaming rows feed 320 ms chunks plus 640 ms of trailing silence, as the server does. WER uses the repo normaliser (`scripts/stt-wer.py`). Reproduce with `eval_ls.py` (`wer/*.json` hold the rows).

| Run | WER clean % | WER other % | Final decode P50 ms | Note |
|---|---|---|---|---|
| v2 buffered (old default) | 1.72 | 3.28 | 23.8 / 21.7 | `transcribe()` of the whole turn |
| unified, whole-file `transcribe()` | 1.68 | 3.00 | 35.3 / 32.9 | offline reference for the model |
| unified streamed text as the final, 160/400 ms fp32 | 2.06 | 3.77 | 14.7 / 14.8 | worse than v2 by 0.34 / 0.49 points |
| same, 160/800 ms | 1.86 | 3.51 | 14.1 / 14.2 | still worse than v2 |
| same, 320/640 ms, 560/560 ms | 1.97 / 2.02 | 3.56 / 3.47 | 14.2 | still worse than v2 |
| **unified, offline re-decode as the final, fp32 (shipped logic)** | **1.63** | **3.02** | 31.4 / 29.2 | better than v2 by 0.09 / 0.26 points |
| **same, bf16 (shipped default)** | **1.63** | **3.05** | 35.3 / 31.9 | |

The streamed text alone loses to v2, so the shipped final re-decodes the whole turn once with full attention (the model's offline mode) and keeps the streamed text for the partials. That makes the final about 8 to 12 ms slower than v2's, not faster: the streaming gain is the partial transcripts, not a quicker final.

5-clip fixture set (`tests/fixtures/asr`): streamed-text final scored 0.0278 against v2's 0.000 in the baseline, one token, "flour-fattened", which the normaliser fuses into one word (hyphen-split normalisation: 0.000). The shipped offline-final config was not run on the fixtures (**inferred** equal to the whole-file unified decode TEE-1583 measured at 2.78%, the same token).

## Streaming and memory

- Partials stream: a 6.6 s clip through the live websocket gave 8 deltas then 1 final, `smoke/ws-clip.txt` ("stuff it into", ..., final "Stuff it into you his belly counselled him", server-stamped 23 ms).
- Step cost: one 160 ms window takes about 12 ms, so continuous decode uses roughly 7% of one GPU stream (24 ms per 320 ms of audio).
- STT container resident VRAM in the stack, `nvidia-smi`: **1782 MiB** (bf16) in `smoke/vram.txt`. In-process, fp32 with `expandable_segments`: 3046 MiB, bf16: 1784 MiB (`wer/*offlinefinal*`). Budget `STT_GPU_MB` is 3200; the v2 container read 3036 MB in the committed baseline.
- First step after load took 16 s without a warm-up (CUDA graph setup); the engine now warms up at load.

## Smoke (one spoken turn, whole stack, Fast tier)

`smoke/smoke.md`: Kokoro speech "Hi there. I want to practice explaining what I do. I work as a backend engineer." was heard as "Hi there, I want to practice explaining what I do. I work as a backend engineer" (5 interim transcripts, then the final), and the agent replied. Single sample: client voice-to-voice 1009.7 ms, agent `stt_ms` 37 ms. Not a benchmark, no conclusion drawn from it.

## Not measured

Voice-to-voice P50 against v2 (stopped), `--compare` against the baseline, the Better tier, CPU fixtures with the shipped config, long-turn (over 60 s) behaviour, more than one concurrent stream.
