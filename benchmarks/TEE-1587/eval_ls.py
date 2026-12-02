"""TEE-1587: WER of a GPU STT backend over a fixed LibriSpeech sample, in-process.

Env: STT_WER_BACKEND (backend_parakeet_unified | backend_parakeet_nemo), STT_MODEL, STT_MODEL_FILE,
LS_ROOT (dir with test-clean/ and test-other/), LS_STEP (take every Nth utterance), OUT (json path).
Streaming backends are fed 320 ms chunks + 640 ms trailing silence, as the server feeds them live.
"""
import glob
import importlib
import json
import os
import re
import statistics
import sys
import time

import numpy as np
import soundfile as sf

REPO = os.environ.get("REPO", "/work")
sys.path.insert(0, os.path.join(REPO, "stt"))
b = importlib.import_module(os.environ.get("STT_WER_BACKEND", "backend_parakeet_unified"))
import jiwer  # noqa: E402
import torch  # noqa: E402

ROOT = os.environ["LS_ROOT"]
STEP = int(os.environ.get("LS_STEP", "9"))
PUNCT = re.compile(r"[^\w\s]")


def norm_repo(t):  # scripts/stt-wer.py normalize
    return PUNCT.sub("", t.lower()).strip()


def norm_space(t):  # hyphens split words instead of fusing them
    return PUNCT.sub("", t.lower().replace("-", " ")).strip()


def utterances(subset):
    items = []
    for trans in sorted(glob.glob(f"{ROOT}/{subset}/*/*/*.trans.txt")):
        d = os.path.dirname(trans)
        for line in open(trans):
            uid, text = line.strip().split(" ", 1)
            items.append((f"{d}/{uid}.flac", text))
    return items[::STEP]


model = b.load_model()
torch.cuda.synchronize()
print(f"loaded {b.__name__}; alloc={torch.cuda.memory_allocated() / 2**20:.0f}MB reserved={torch.cuda.memory_reserved() / 2**20:.0f}MB",
      flush=True)
result = {"backend": b.__name__, "sets": {}}
for subset in ("test-clean", "test-other"):
    refs, hyps, step_ms, fin_ms, durs = [], [], [], [], []
    t_start = time.time()
    for path, text in utterances(subset):
        audio, sr = sf.read(path, dtype="int16")
        assert sr == 16000
        pcm = audio.tobytes()
        state = b.new_stream_state(model)
        if b.STREAMS:
            pcm += b"\x00\x00" * (16000 * 640 // 1000)
            step = 16000 * 320 // 1000 * 2
            for off in range(0, len(pcm), step):
                ts = time.perf_counter()
                b.decode_chunk(model, state, pcm[off:off + step])
                step_ms.append((time.perf_counter() - ts) * 1000)
        else:
            state["_turn_pcm"] = bytearray(pcm)
        ts = time.perf_counter()
        hyp = b.finalize(model, state)
        fin_ms.append((time.perf_counter() - ts) * 1000)
        refs.append(text)
        hyps.append(hyp)
        durs.append(len(audio) / 16000)
    row = {
        "n": len(refs),
        "audio_s": round(sum(durs)),
        "wer_repo_norm": round(jiwer.wer([norm_repo(r) for r in refs], [norm_repo(h) for h in hyps]), 5),
        "wer_hyphen_split": round(jiwer.wer([norm_space(r) for r in refs], [norm_space(h) for h in hyps]), 5),
        "finalize_ms_p50": round(statistics.median(fin_ms), 1),
        "step_ms_p50": round(statistics.median(step_ms), 1) if step_ms else None,
        "wall_s": round(time.time() - t_start),
    }
    result["sets"][subset] = row
    print(subset, json.dumps(row), flush=True)
result["peak_alloc_mb"] = round(torch.cuda.max_memory_allocated() / 2**20)
result["reserved_mb"] = round(torch.cuda.memory_reserved() / 2**20)
import subprocess
print("SMI", subprocess.run(["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip())
print("PEAK alloc MB", result["peak_alloc_mb"], "reserved MB", result["reserved_mb"])
json.dump(result, open(os.environ["OUT"], "w"), indent=1)
