#!/usr/bin/env bash
# UI tier cleanup: stops only what ui-up.sh started. Evidence in $VERIFY_EVIDENCE is kept.
set -uo pipefail
STATE="${VERIFY_STATE:-/tmp/rehearsal-verify}"

if [ -f "$STATE/web.pid" ]; then
  pid="$(cat "$STATE/web.pid")"
  # next dev forks next-server; ui-up.sh started it under setsid, so kill that group.
  kill -TERM -- "-$pid" 2>/dev/null
  rm -f "$STATE/web.pid"
fi
docker rm -f rehearsal-verify-livekit >/dev/null 2>&1
echo "verify: UI tier stopped (logs kept in $STATE)"
