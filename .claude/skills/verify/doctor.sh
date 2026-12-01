#!/usr/bin/env bash
# Read-only: is the instance worth driving? Checks the UI tier, and the full stack if up.
# Usage: bash .claude/skills/verify/doctor.sh [ui|stack]   (default ui)
set -uo pipefail
cd "$(dirname "$0")/../../.." || exit 1
mode="${1:-ui}"
fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }

if [ "$mode" = ui ]; then
  WEB_PORT="${VERIFY_WEB_PORT:-13000}"; LK_PORT="${VERIFY_LK_PORT:-17880}"
  check "livekit container running" "docker ps --format '{{.Names}}' | grep -qx rehearsal-verify-livekit"
  check "livekit answers on :$LK_PORT" "curl -fsS http://localhost:$LK_PORT/"
  # shellcheck disable=SC2034  # read inside the eval of check()
  PID_FILE="${VERIFY_STATE:-/tmp/rehearsal-verify}/web.pid"
  check "web pid alive" "kill -0 \"\$(cat \"\$PID_FILE\")\""
  check "/api/token mints a JWT" "curl -fsS http://localhost:$WEB_PORT/api/token | grep -q '\"token\":\"ey'"
else
  for s in livekit-server agent ollama web; do
    check "service $s running" "docker compose ps --status running --services | grep -qx $s"
  done
  check "STT service running (cpu or gpu)" "docker compose ps --status running --services | grep -Eq '^(nemo-stt-cpu|nemo-stt)$'"
  check "kokoro running (or native on macOS)" "docker compose ps --status running --services | grep -qx kokoro || curl -fsS http://localhost:8880/v1/models"
  check "web :3000 mints a token" "curl -fsS http://localhost:3000/api/token | grep -q '\"token\":\"ey'"
  check "ollama :11434 lists models" "curl -fsS http://localhost:11434/api/tags | grep -q '\"name\"'"
  check "agent registered a worker" "docker compose logs --tail=200 agent 2>&1 | grep -qi 'registered worker'"
fi
exit "$fail"
