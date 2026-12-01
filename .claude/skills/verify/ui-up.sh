#!/usr/bin/env bash
# UI tier launch: a throwaway LiveKit server + the Next.js dev server on side ports,
# so it never collides with a real stack on 3000/7880. No agent, STT, LLM or TTS.
# Usage: bash .claude/skills/verify/ui-up.sh   (repo root; needs docker, node 22, web/node_modules)
set -euo pipefail
cd "$(dirname "$0")/../../.."

STATE="${VERIFY_STATE:-/tmp/rehearsal-verify}"
WEB_PORT="${VERIFY_WEB_PORT:-13000}"
LK_PORT="${VERIFY_LK_PORT:-17880}"
LK_NAME="rehearsal-verify-livekit"
mkdir -p "$STATE"

if docker ps -a --format '{{.Names}}' | grep -qx "$LK_NAME"; then
  echo "verify: $LK_NAME already exists; run ui-down.sh first" >&2; exit 1
fi
if ss -ltn 2>/dev/null | grep -q ":$WEB_PORT "; then
  echo "verify: port $WEB_PORT is taken; set VERIFY_WEB_PORT" >&2; exit 1
fi

[ -d web/node_modules ] || npm --prefix web ci --no-audit --no-fund

KEY="verify"
SECRET="$(openssl rand -hex 32)"
LK_IMAGE="$(grep -m1 -oE 'livekit/livekit-server:[^[:space:]]+' docker-compose.yml)"

docker run -d --rm --name "$LK_NAME" \
  -e "LIVEKIT_KEYS=$KEY: $SECRET" \
  -v "$PWD/livekit.yaml:/etc/livekit.yaml:ro" \
  -p "127.0.0.1:$LK_PORT:7880" \
  "$LK_IMAGE" --config /etc/livekit.yaml --node-ip 127.0.0.1 >/dev/null

# next dev reads NEXT_PUBLIC_* at startup, so the side LiveKit port reaches the browser.
(
  cd web
  LIVEKIT_API_KEY="$KEY" LIVEKIT_API_SECRET="$SECRET" \
  NEXT_PUBLIC_LIVEKIT_URL="ws://localhost:$LK_PORT" \
  setsid nohup npx next dev -p "$WEB_PORT" >"$STATE/web.log" 2>&1 &
  echo $! >"$STATE/web.pid"  # setsid: this pid is the process-group id
)

for _ in $(seq 1 90); do
  if curl -fsS "http://localhost:$WEB_PORT/api/token" >/dev/null 2>&1; then
    echo "verify: UI ready at http://localhost:$WEB_PORT (LiveKit ws://localhost:$LK_PORT)"
    exit 0
  fi
  sleep 1
done
echo "verify: web did not answer /api/token within 90s; see $STATE/web.log" >&2
exit 1
