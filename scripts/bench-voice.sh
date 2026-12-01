#!/usr/bin/env bash
#
# bench-voice.sh — voice-loop benchmark on a GPU host with the stack up (TEE-1579).
#
#   ./up.sh -d                                   # the stack under test
#   scripts/bench-voice.sh --tier fast           # -> benchmarks/results/fast-stt-<gpu|cpu>.{json,md}
#   scripts/bench-voice.sh --tier better
#   scripts/bench-voice.sh --compare benchmarks/baseline-2026-12-master-fast-stt-gpu.json NEW.json
#
# Pass --repo <checkout> when the stack runs from a different checkout than this script.
# Needs uv (https://docs.astral.sh/uv/), nvidia-smi and docker. Options: --help.
# Dependencies are pinned exactly and live only in this uv run (host tooling, not baked
# into any image).
set -euo pipefail
cd "$(dirname "$0")/.."

exec uv run --no-project --python 3.12 \
  --with livekit==1.3.0 --with livekit-api==2.0.1 --with websockets==17.4 \
  --with httpx==0.29.0 --with jiwer==4.0.0 --with numpy==2.5.5 \
  python3 scripts/bench-voice.py "$@"
