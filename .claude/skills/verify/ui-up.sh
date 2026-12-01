#!/usr/bin/env bash
# UI tier launch: a throwaway LiveKit server + the Next.js dev server on side ports,
# so it never collides with a real stack on 3000/7880-7882. No agent, STT, LLM or TTS.
# Usage: bash .claude/skills/verify/ui-up.sh   (repo root; needs docker, node 22, web/node_modules)
set -euo pipefail
cd "$(dirname "$0")/../../.."

STATE="${VERIFY_STATE:-/tmp/rehearsal-verify}"
WEB_PORT="${VERIFY_WEB_PORT:-13000}"
LK_PORT="${VERIFY_LK_PORT:-17880}"
RTC_TCP=$((LK_PORT + 1))
RTC_UDP=$((LK_PORT + 2))
LK_NAME="rehearsal-verify-livekit"
mkdir -p "$STATE"

port_taken() {
  ss -ltnu 2>/dev/null | grep -q ":$1 " || lsof -nP -i :"$1" 2>/dev/null | grep -q .
}
if docker ps -a --format '{{.Names}}' | grep -qx "$LK_NAME"; then
  echo "verify: $LK_NAME already exists; run ui-down.sh first" >&2; exit 1
fi
for port in "$WEB_PORT" "$LK_PORT" "$RTC_TCP" "$RTC_UDP"; do
  if port_taken "$port"; then
    echo "verify: port $port is taken; set VERIFY_WEB_PORT / VERIFY_LK_PORT" >&2; exit 1
  fi
done

[ -d web/node_modules ] || npm --prefix web ci --no-audit --no-fund

KEY="verify"
SECRET="$(openssl rand -hex 32)"
LK_IMAGE="$(grep -m1 -oE 'livekit/livekit-server:[^[:space:]]+' docker-compose.yml)"

# ICE candidates advertise the configured RTC ports, so host and container ports must
# match: copy livekit.yaml with the media ports moved to the side range.
sed -e "s/^\(  tcp_port:\).*/\1 $RTC_TCP/" -e "s/^\(  udp_port:\).*/\1 $RTC_UDP/" \
  livekit.yaml >"$STATE/livekit.yaml"

docker run -d --rm --name "$LK_NAME" \
  -e "LIVEKIT_KEYS=$KEY: $SECRET" \
  -v "$STATE/livekit.yaml:/etc/livekit.yaml:ro" \
  -p "127.0.0.1:$LK_PORT:7880" \
  -p "127.0.0.1:$RTC_TCP:$RTC_TCP/tcp" \
  -p "127.0.0.1:$RTC_UDP:$RTC_UDP/udp" \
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
bash "$(dirname "$0")/ui-down.sh" >/dev/null
exit 1
