# nemo-stt — GPU STT server image.
#
# Base on a CUDA-12.8+ Blackwell-capable NeMo image. This matters: the Kokoro
# precedent (docker-compose.yml:122-124) documents that stock PyTorch builds ship
# sm_50..sm_90 kernels only and crash on Blackwell (RTX 50-series, sm_120) at
# startup with "no kernel image is available for execution on the device". A
# CUDA-12.8 base is REQUIRED. nemo-speech:26.07.00 ships NeMo Speech 3.0.0 (parakeet-unified
# needs NeMo >= 2.7.3) and an sm_120-capable torch preinstalled; booted on an RTX 5090 Laptop
# (benchmarks/TEE-1587). Pinned by tag AND index digest so the base cannot drift.
FROM nvcr.io/nvidia/nemo-speech:26.07.00@sha256:b8b1c094f1bbd1a28acec4a742ae8984f420c021293dd68e7cadb21ac2963ef0

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends bash bzip2 ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

# Single-sourced model tag (default: streaming parakeet-unified; no hardcoded literal in this Dockerfile body — the
# Compose build.args supplies it from the single-sourced STT_MODEL env, AGENTS.md).
ARG STT_MODEL
# Revision pin (15a Item 2a). No default literal here (mirrors ARG STT_MODEL) — the
# single-sourced value comes from Compose build.args (a commit SHA, never `main`), so a
# bare `docker build` without the arg fails LOUD at snapshot_download and the baked weights
# never drift.
ARG STT_MODEL_REVISION

# Server deps the base image does not already ship (torch/CUDA/NeMo come from the
# base — see requirements.txt). Use pip (this base is not uv-managed).
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Bake the GPU STT .nemo into the image at build (the NeMo equivalent of
# agent/Dockerfile's `download-files`) so the container starts offline-capable
# with no first-run download (local-first). References ARG STT_MODEL → no
# hardcoded tag.
# Snapshot-download the EXACT pinned commit into the HF cache (huggingface_hub has a
# documented `revision` arg; NeMo's from_pretrained does not), print the resolved commit so
# the operator can confirm it, and expose the .nemo at a fixed path. NeMo 3's from_pretrained
# asks the Hub for `main` even offline (and a SHA snapshot has no `main` ref), so the
# backends restore from STT_MODEL_FILE instead.
RUN python -c "import glob, os; from huggingface_hub import snapshot_download; p = snapshot_download(repo_id='${STT_MODEL}', revision='${STT_MODEL_REVISION}'); os.makedirs('/models', exist_ok=True); os.symlink(glob.glob(p + '/*.nemo')[0], '/models/stt.nemo'); print('baked snapshot commit dir:', p)"
ENV STT_MODEL_FILE=/models/stt.nemo
# Fail the build now, not at first boot, if the baked file does not restore.
RUN HF_HUB_OFFLINE=1 python -c "from nemo.collections.asr.models import ASRModel; ASRModel.restore_from('${STT_MODEL_FILE}')"

# Runtime tag == bake tag so the loaded model never drifts from the baked weights.
# (STT_MODEL_REVISION is build-only — the pin is already baked into the .nemo above;
# a runtime ENV for it would be dead state, so it is intentionally not set.)
ENV STT_MODEL=${STT_MODEL}
# Runtime loads ONLY from the baked, pinned file — never reaches the Hub.
ENV HF_HUB_OFFLINE=1
# NeMo's own streaming scripts set this: variable-length windows otherwise fragment the allocator
# (fp32, 464 LibriSpeech utterances: 2640 MB reserved with it, 3062 MB without).
ENV PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

# Sherpa-onnx int8 bundle baked offline for legacy hybrid correction; the GPU engines
# (unified, buffered) load the baked STT_MODEL through NeMo instead.
ENV STT_PARAKEET_MODEL=/models/parakeet-unified-en-0.6b-onnx-int8
COPY fetch_parakeet_onnx.sh ./fetch_parakeet_onnx.sh
RUN bash ./fetch_parakeet_onnx.sh "${STT_PARAKEET_MODEL}"

# Code last: it changes far more often than the multi-GB weights baked above, so a code edit
# rebuilds one layer instead of re-downloading them.
# server.py imports the selected backend by STT_ENGINE/STT_RUNTIME.
COPY server.py backend_common.py backend_nemo.py backend_parakeet.py backend_parakeet_nemo.py backend_parakeet_unified.py ./

EXPOSE 8000

# Generous start_period — the model load is slow. Use a python urllib probe (NOT
# curl, which is not guaranteed in the NeMo base image — a missing-curl check
# would never pass and the agent would hang forever on service_healthy). This is
# the SAME command the Compose healthcheck uses (docker-compose.yml).
HEALTHCHECK --start-period=180s --interval=10s --timeout=5s --retries=30 \
    CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health').status==200 else 1)"]

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
