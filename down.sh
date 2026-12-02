#!/usr/bin/env bash
#
# down.sh — clean stop for the Rehearsal stack. Stops and removes the compose services
# (containers + default network), leaving named volumes (pulled models, caches) intact.
# Always passes --remove-orphans, so services started from an -f override this call
# does not name (docker-compose.proxy.yml's `proxy`) are removed too and the network
# is not left "still in use".
#
#   ./down.sh             # stop + remove containers
#   ./down.sh -v          # ALSO remove named volumes (models re-pull next boot)
#
# Surfaced by install.sh's closing message and the README.
set -euo pipefail
cd "$(dirname "$0")"

if [ "${1:-}" = "-v" ]; then
  printf 'This also removes named volumes — pulled models + caches will re-download.\n'
fi

exec docker compose down --remove-orphans "$@"
