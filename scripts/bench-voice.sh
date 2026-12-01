#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

exec uv run --no-project --python 3.12 \
  --with livekit==1.3.0 --with livekit-api==2.0.1 --with websockets==17.4 \
  --with httpx==0.29.0 --with jiwer==4.0.0 --with numpy==2.5.5 \
  python3 scripts/bench-voice.py "$@"
