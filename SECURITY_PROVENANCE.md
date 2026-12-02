# Security Provenance

This project is distributed as source. Users build and run it locally.

This document tracks non-source artifacts and dependency inputs that deserve extra
provenance scrutiny before public access.

## Current Trust Claim

- Source is scanned locally with `./scripts/security-check.sh`.
- Optional malicious-package heuristics run locally with `./scripts/guarddog-check.sh`.
- npm dependencies are installed from `web/package-lock.json` with registry integrity metadata.
- Python dependencies are currently resolved from requirement ranges and scanned at runtime.
- Docker images are tag-pinned; the GPU STT base (`nemo-speech`) is also digest-pinned.
- Model artifacts are fetched from named upstreams; the STT weights are pinned by Hugging Face commit SHA.

## Known Pinning Gaps

| Area | Current state | Smallest next step |
| --- | --- | --- |
| Python packages | Requirement ranges in `agent/`, `stt/`, and `requirements-dev.txt` (`stt/requirements-cpu.txt` pins `sherpa-onnx==1.13.8` exactly). | Generate per-runtime hash lockfiles with `uv pip compile --generate-hashes` if exact Python artifact traceability becomes required. |
| Docker images | Tags are pinned; digests are not pinned. | Replace tags with `tag@sha256:<digest>` after the public baseline is green. |
| Ollama community models | Ladder rung-1s use `:latest`/remote GGUF refs, BUT `pull-and-pin.sh` now records each resolved tier's manifest digest (`OLLAMA_MODEL_*_DIGEST`, sha256 from `/api/tags`) at install and runs `ollama/verify-build.sh` on the community rungs (FAIL → stock rung) — F20. | Replace the community `:latest` refs with immutable `@sha256` references once Ollama exposes a stable one for the source; diff the recorded digest across installs to detect upstream repoints. |
| Vendored browser assets | Assets are committed under `web/public/vendor/`; upstream/version is known from project research. | Add per-file checksums if those files change again. |
| Vendored avatar GLBs | 3D faces committed under `web/public/avatars/`; per-file source + non-commercial license recorded in `web/public/avatars/ATTRIBUTION.md`, and TalkingHead compatibility (rig/visemes/blendshapes, no meshopt) is enforced by `scripts/verify-avatars.mjs`. | Add per-file sha256 checksums before a public release, and pin the upstream example-set commit the faces were sourced from. |
| Native macOS Kokoro (source) | `scripts/kokoro-native-macos.sh` clones `remsky/Kokoro-FastAPI` at the `v0.5.0` tag (same source as the pinned CPU/GPU images) and `uv pip install -e ".[cpu]"` builds its Python deps from PyPI ranges on the host — macOS-only, never in a shipped image. | Pin the clone to the tag's commit SHA (`git clone` then `git checkout <sha>`) and add `--generate-hashes` lock for its deps if host-side traceability becomes required. |

## Docker Images

| Image | Where used | Upstream | Pin status | Notes |
| --- | --- | --- | --- | --- |
| `livekit/livekit-server:v1.13.11` | `docker-compose.yml` | https://hub.docker.com/r/livekit/livekit-server | tag-pinned | Self-hosted LiveKit server (Apache-2.0). v1.13.11 index digest `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20`, recorded 2026-12-01 for audit; compose pins the tag. |
| `ollama/ollama:0.40.19` | `docker-compose.yml` | https://hub.docker.com/r/ollama/ollama | tag-pinned | Local model server (Gemma 4 support). 0.40.19 index digest `sha256:7e8c7ba387b11b09dcce1eff1118b1ab433564ed263434a7730c209f2ee346f4` (amd64 `sha256:937b59fe…`), recorded 2026-12-01 for audit; compose pins the tag. |
| `ollama/ollama:0.40.19-rocm` | `docker-compose.amd.yml` | https://hub.docker.com/r/ollama/ollama | tag-pinned | AMD ROCm local model server override. 0.40.19-rocm index digest `sha256:4f73cdd3226204f3778e1c81f87c0b10ed92fd33270ccfcc815ffffc0b2600cd` (amd64 `sha256:5b9a8bad…`), recorded 2026-12-01 for audit. |
| `ghcr.io/remsky/kokoro-fastapi-gpu:v0.5.0-cu128` | `docker-compose.yml` | https://github.com/remsky/Kokoro-FastAPI | tag-pinned | NVIDIA CUDA 12.8 TTS image. |
| `ghcr.io/remsky/kokoro-fastapi-cpu:v0.5.0` | `docker-compose.cpu-tts.yml` | https://github.com/remsky/Kokoro-FastAPI | tag-pinned | CPU TTS override. |
| `ghcr.io/remsky/kokoro-fastapi-rocm:v0.5.0` | `docker-compose.amd.yml` | https://github.com/remsky/Kokoro-FastAPI | tag-pinned | AMD ROCm TTS override. |
| `ghcr.io/astral-sh/uv:python3.12-bookworm-slim@sha256:e5b65587…` | `agent/Dockerfile` | https://github.com/astral-sh/uv | digest-pinned | Agent base image (F34: pinned by @sha256 — the bare tag floats uv + the python patch). |
| `nvcr.io/nvidia/nemo-speech:26.07.00@sha256:b8b1c094f1bbd1a28acec4a742ae8984f420c021293dd68e7cadb21ac2963ef0` | `stt/Dockerfile` | https://catalog.ngc.nvidia.com/orgs/nvidia/containers/nemo-speech | digest-pinned (index digest; amd64 manifest `sha256:8b5b7e616aba612d26ab1d2d2b654aec0336d7e3c5f10d06c0a14a9a6e44cb89`), recorded 2026-12-02 | GPU STT runtime base (NeMo Speech 3.0.0, needed by parakeet-unified). |
| `nvcr.io/nvidia/nemo:25.11` | `stt/Dockerfile.cpu` export stage | https://catalog.ngc.nvidia.com/orgs/nvidia/containers/nemo | tag-pinned | Legacy Nemotron ONNX export builder only (off by default, `STT_INCLUDE_LEGACY_ONNX=1`). |
| `python:3.11-slim` | `stt/Dockerfile.cpu` runtime stage | https://hub.docker.com/_/python | tag-pinned | CPU STT runtime base. |
| `node:24.23.0-bookworm-slim` | `web/Dockerfile` | https://hub.docker.com/_/node | tag-pinned | Next.js build/runtime base. |
| `alpine:3.21` | `docker-compose.windows-amd.yml`, `docker-compose.macos.yml` | https://hub.docker.com/_/alpine | tag-pinned | Windows AMD / macOS no-op stub (Ollama, plus Kokoro on macOS). |
| `caddy:2.11.4` | `docker-compose.proxy.yml` | https://hub.docker.com/_/caddy | tag-pinned | Optional LAN TLS reverse proxy (terminates the mkcert cert on 443/7443). |

## Downloaded Model And Tarball Artifacts

| Artifact | Where used | Upstream | Pin/check status | Notes |
| --- | --- | --- | --- | --- |
| `nvidia/parakeet-unified-en-0.6b` | `STT_MODEL`, GPU streaming STT (`STT_GPU_ENGINE=unified`) | https://huggingface.co/nvidia/parakeet-unified-en-0.6b | commit `fe53cd885760c96b6a5f51a0bfd362cb4584a98b` (`STT_MODEL_REVISION` default); `.nemo` sha256 `ec23ed9150c8fde49072c3e2d61678ab903dbcef389d658db833420cbc1da35b` | Baked into the STT image with `huggingface_hub.snapshot_download`. Licence: NVIDIA Open Model License (accepted for this project; v2 was CC-BY-4.0). Needs NeMo >= 2.7.3. |
| `nvidia/parakeet-tdt-0.6b-v2` | `STT_MODEL`, GPU buffered fallback (`STT_GPU_ENGINE=buffered`) | https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2 | commit `c00e38779b028d48624b08ab3d9909952db43901` (set `STT_MODEL_REVISION` to it with this model); `.nemo` sha256 `d99e39955c9d3d0350d8fb7c75e40c64a2b2eaeb003883d7c941fd2e8747b28c` | Opt-in fallback; CC-BY-4.0. Baked with `huggingface_hub.snapshot_download`. |
| `nvidia/nemotron-speech-streaming-en-0.6b` | legacy streaming ONNX export source | https://huggingface.co/nvidia/nemotron-speech-streaming-en-0.6b | commit `ebe59e5a817142986528bbbee5dba8db7b38ed50` (`STT_ONNX_SOURCE_MODEL_REVISION` default); `.nemo` sha256 `283638054c44f6794e74fe9af9048d78a6d9d6c058c12131856c7859a62ac9cd` | Legacy/manual comparison path. |
| `sherpa-onnx-nemo-parakeet-unified-en-0.6b-int8-non-streaming.tar.bz2` (from `nvidia/parakeet-unified-en-0.6b`) | `stt/fetch_parakeet_onnx.sh`, CPU STT | https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-unified-en-0.6b-int8-non-streaming.tar.bz2 | sha256 checked in script (the release tag is mutable, so the hash is the pin) | Expected sha256: `99f63605b3a85a54c250c0869670a687b7d6598a47bf2421515e1f839a76e150` (501,350,460 bytes, released 2026-04-27). Licence: NVIDIA Open Model License (https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/), accepted for this project; the bundle ships its own `bias.md`/`explainability.md`/`privacy.md`/`safety.md`. Replaces `sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2` (CC-BY-4.0, sha256 `157c157b…e1ad`), whose release asset was re-uploaded on 2026-11-07 (now `6fc4426b…f714`), which broke that pin. |
| Silero VAD, embedded in `livekit-local-inference==0.3.2` | `agent/main.py` (`livekit.agents.inference.VAD`) | https://pypi.org/project/livekit-local-inference/ | exact PyPI pin in `agent/requirements.txt`; nothing fetched at build or run time | LiveKit Model License (use only with LiveKit Agents; `MODEL_LICENSE` in the wheel). Replaces the `livekit-plugins-silero` wheel (its bundled model was never loaded on 1.6.4 either). |
| `livekit/turn-detector` `v0.4.1-intl` (`model_q8.onnx`, sha256 `bd2c3077…`) and `v1.2.2-en` | `python -m livekit.agents download-files` in `agent/Dockerfile` | https://huggingface.co/livekit/turn-detector | revisions fixed by `livekit-plugins-turn-detector==1.9.0` (`models.py`); the plugin fetches both, the agent uses the multilingual one | Same revisions as 1.6.4. |

## Ollama Model Ladders

| Choice | Source tags | Pin/check status | Notes |
| --- | --- | --- | --- |
| Fast | `evalengine/unbound-e2b:latest`, fallback `gemma4:e2b` | tag + manifest digest recorded during install; community rung gated by `ollama/verify-build.sh` (FAIL → stock rung) — F20 | Community first rung, official fallback. |
| Better | `defyma85/gemma-4-E4B-it-ultra-uncensored-heretic-Q4_K_M_gguf:latest`, fallback `gemma4:e4b` | tag + manifest digest recorded during install; community rung gated by `ollama/verify-build.sh` (FAIL → stock rung) — F20 | Community first rung, official fallback. |
| Floor | `hf.co/mradermacher/Huihui-Qwen3-4B-Instruct-2507-abliterated-GGUF:Q4_K_M`, `hf.co/bartowski/mlabonne_Qwen3-1.7B-abliterated-GGUF:Q4_K_M`, fallback `qwen3.5:2b-q4_K_M` | tag resolved during install | First rung is rebuilt as `rehearsal-floor` with the local Modelfile template fix. |

## Vendored Browser Assets

| Path | Upstream | Version/status | Notes |
| --- | --- | --- | --- |
| `web/public/vendor/three/` | https://github.com/mrdoob/three.js | Three.js r0.180.0 per stack research | Vendored to avoid CDN runtime dependency. |
| `web/public/vendor/three/addons/libs/draco/` | https://github.com/mrdoob/three.js/tree/dev/examples/jsm/libs/draco | version bundled with Three.js r0.180.0 | Includes `draco_decoder.wasm`; treat as vendored binary. |
| `web/public/vendor/talkinghead/` | https://github.com/met4citizen/TalkingHead | TalkingHead 1.7.0 / HeadAudio path per stack research | Vendored to avoid CDN runtime dependency. |

## Local Check Command

Run before public access:

```bash
./scripts/security-check.sh
```

Run the optional deep supply-chain scan when adding or changing dependencies:

```bash
./scripts/guarddog-check.sh
```

Reports are written to `security/reports/` and are intentionally ignored by git.
