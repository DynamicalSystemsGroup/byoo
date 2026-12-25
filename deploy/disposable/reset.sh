#!/usr/bin/env bash
# Throw the disposable environment away: stop it, delete its volumes (the store and the proxy's local
# certificates) and this run's bearer values.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
docker compose --project-name byoo-surface-disposable --file "${here}/../compose.yaml" down --volumes --remove-orphans
rm -f "${here}/run/bearers.json" "${here}/run/harness/bearers.json"
