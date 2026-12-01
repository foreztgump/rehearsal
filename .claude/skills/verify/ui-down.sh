#!/usr/bin/env bash
# UI tier cleanup: stops only what ui-up.sh started. Evidence in $VERIFY_EVIDENCE is kept.
set -uo pipefail
STATE="${VERIFY_STATE:-/tmp/rehearsal-verify}"

if [ -f "$STATE/web.pid" ]; then
  pid="$(cat "$STATE/web.pid")"
  # ui-up.sh started next dev under setsid, so its pid is the group id. Kill the group
  # only if that pid is still our next dev (a stale file may hold a recycled pid).
  if ps -p "$pid" -o args= 2>/dev/null | grep -q 'next dev'; then
    kill -TERM -- "-$pid" 2>/dev/null
  fi
  rm -f "$STATE/web.pid"
fi
docker rm -f rehearsal-verify-livekit >/dev/null 2>&1
echo "verify: UI tier stopped (logs kept in $STATE)"
