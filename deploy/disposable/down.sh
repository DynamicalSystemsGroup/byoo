#!/usr/bin/env bash
# Stop the disposable environment. The store's volume is kept, so a later up.sh finds the same instance;
# reset.sh throws it away.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
docker compose --file "${here}/../compose.yaml" down
