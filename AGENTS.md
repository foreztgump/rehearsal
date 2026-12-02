# Rehearsal

Local-first voice practice app: a browser UI (Next.js + LiveKit) talks to a Python LiveKit agent that chains local STT, an Ollama LLM and Kokoro TTS, all run by Docker Compose on the user's machine or LAN.

## Commands

| Task | Command |
| --- | --- |
| Install / first boot | `./install.sh` (Windows: `.\install.ps1`; `--expressive` adds Chatterbox TTS) |
| Run the stack | `./up.sh -d` (GPU doctor preflight, then `docker compose up`); stop with `./down.sh` |
| Lint (Python) | `uvx --from ruff==0.17.6 ruff check .` |
| Typecheck (Python) | `uvx --from basedpyright==1.40.2 basedpyright` |
| Test (Python, CI) | `python3 -m pytest tests/ -q` |
| Test (STT stubs, CI) | `python3 stt/test_engine.py && python3 stt/test_dispatch.py` |
| Test (web, CI) | `cd web && node --test app/*.test.mjs` |
| Typecheck (web, CI) | `cd web && npm ci && npm run typecheck` |
| Test (shell harnesses, CI) | `bash scripts/test_install.sh`, `bash scripts/test_pull_and_pin.sh`, `bash scripts/test_compose_topology.sh` |
| Shellcheck (CI) | `shellcheck -S error install.sh up.sh down.sh ollama/*.sh scripts/test_*.sh` |
| Build web | `npm --prefix web run build` |
| Voice benchmark (GPU host, stack up; see `benchmarks/README.md`) | `scripts/bench-voice.sh --tier fast` |
| Security scan (before release-sensitive changes) | `./scripts/security-check.sh` |

CI (`.github/workflows/ci.yml`) runs every row marked CI, with no Docker build and no GPU.

## Runtime gotchas

- Python tests need only `pytest httpx aiohttp numpy`; they stub `livekit` and `sherpa_onnx` through `sys.modules`. Do not install the livekit stack to run them.
- `livekit-agents` is pinned exactly because `agent/main.py` mutates the private `session.llm._opts`; `tests/test_livekit_pin_guard.py` fails on a loose pin. Bump it only with that surface re-checked.
- Web typecheck needs `web/next-env.d.ts`, which is gitignored and written by `next dev`/`next build`; CI writes it by hand before `tsc`.
- `scripts/test_compose_topology.sh` needs a `.env`; copy `.env.example`, which is a complete secretless template.
- Every published port binds `${LAN_BIND_IP:-127.0.0.1}`: web 3000, LiveKit 7880 (7881/tcp, 7882/udp RTC), Ollama 11434, STT 8000/8001, Kokoro 8880, Chatterbox 8004. Never bind them to the WAN; LAN use goes through `docs/lan-exposure.md`.
- Use Chromium or Chrome. Firefox blocks loopback WebRTC candidates, so the call never connects.
- GPU STT (`STT_FORCE_CPU=0` + `STT_HEADROOM_MEASURED=1`) also needs `COMPOSE_PROFILES=stt-gpu`; without it the agent hangs on "Listening to you..." with `Connection error.`.
- The GPU STT service reads `STT_GPU_ENGINE` (default `unified`); `STT_ENGINE` only drives the CPU service. NeMo 3's `from_pretrained` calls the Hub even with `HF_HUB_OFFLINE=1`, so the GPU image bakes the pinned `.nemo` and the backends restore `STT_MODEL_FILE`; `STT_MODEL_REVISION` must be a commit SHA of `STT_MODEL`.
- `up.sh` passes args after `up`, so `--profile` cannot be passed; set `COMPOSE_PROFILES` instead. `SKIP_DOCTOR=1` skips the GPU preflight.
- AMD and no-GPU Linux hosts run with `COMPOSE_FILE` layering `docker-compose.cpu-llm.yml` + `docker-compose.cpu-tts.yml`; they will not meet the voice-to-voice P50 < 1.0s target.
- The full stack needs Docker and, for live latency, an NVIDIA GPU; the STT image base alone is ~19 GB. Don't build images in a sandbox to check a change.
- `docs/` is gitignored except `docs/lan-exposure.md`, `docs/adr/`, `docs/assets/` and `docs/macos-tts-benchmark-results.md`; a new doc elsewhere in `docs/` is silently untracked.

## Layout

- `agent/` — LiveKit voice agent (Python): session wiring (`main.py`), personas, interview flow, endpointing, emotion, TTS adapters, local KB ingest (`kb/`, `kb_ingest.py`).
- `stt/` — STT server (Python, WebSocket): streaming parakeet-unified (`STT_ENGINE=unified`, GPU) plus buffered Parakeet and legacy Nemotron backends for GPU (NeMo) and CPU (ONNX via sherpa-onnx); `test_*.py` are self-check scripts, not pytest.
- `web/` — Next.js 16 / React 19 browser UI, LiveKit token route, TalkingHead 3D avatar (`web/public/avatars/`); tests are `web/app/*.test.mjs`.
- `tests/` — pytest suite for `agent/` plus source-inspection guards on Dockerfiles, compose and pins.
- `ollama/` — model pull, pin and verify scripts.
- `proxy/`, `certs/`, `docker-compose.proxy.yml` — optional TLS reverse proxy for LAN exposure.
- `scripts/` — GPU doctor, security and guarddog checks, VRAM and STT WER tools, and the shell/PowerShell test harnesses.
- `docker-compose*.yml` — base topology plus AMD, CPU-LLM, CPU-TTS, Windows-AMD and proxy overrides.
- `docs/adr/` — architecture decision records.

## Conventions

- Commits use Conventional Commits, and user-visible changes go under `## [Unreleased]` in `CHANGELOG.md` (Keep a Changelog).
- Ruff only gates syntax and undefined names (`E9`, `F821-F823`); match the surrounding style, line length 100, Python 3.11 target.
- Code that imports `livekit` at module level (`agent/main.py`) is tested by source inspection, not by import; follow `tests/test_agent_session_options.py`.
- Fix and finding IDs from reviews (`F17`, `G4`, `O7`) appear in comments and commit subjects; keep them when touching that code.
- Pin new dependencies exactly or with `~=`, and record artifact provenance in `SECURITY_PROVENANCE.md`.

Workflow, review, memory and research rules come from the agent profile, not from this file.
