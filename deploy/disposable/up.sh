#!/usr/bin/env bash
# Bring the disposable environment up on this machine: the service and its proxy, published on 127.0.0.1
# only. Makes throwaway bearer values for the three test identities (in deploy/disposable/run/, which git
# ignores), prints them, and waits until the service is healthy. Uses the image built beforehand: it never
# fetches or builds anything (deploy/README.md says how to build the image once). It returns only when the
# published address accepts a connection (a runtime that runs in a VM opens it a moment after the containers
# are healthy): BYOO_UP_ADDRESS is that address (default 127.0.0.1:8443), BYOO_UP_WAIT_SECONDS how long to
# wait for it (default 30).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
compose_file="${here}/../compose.yaml"
run_dir="${here}/run"
resource="https://surface.test:8443/mcp"

command -v docker >/dev/null 2>&1 || {
  echo "up.sh: no docker command on this machine" >&2
  exit 1
}

mkdir -p "${run_dir}"
python3 - "${run_dir}/bearers.json" "${resource}" <<'PY'
import json, os, secrets, sys

path, audience = sys.argv[1], sys.argv[2]
made = {secrets.token_urlsafe(24): who for who in ("ana", "bo", "bot")}
with open(path, "w") as f:
    json.dump({"audience": audience, "bearers": made}, f)
os.chmod(path, 0o644)  # read by the service's own user inside the container
for value, who in made.items():
    print(f"{who}: {value}")
PY

docker compose --project-name byoo-surface-disposable --file "${compose_file}" up --detach --wait --pull never --no-build

address="${BYOO_UP_ADDRESS:-127.0.0.1:8443}"
wait_seconds="${BYOO_UP_WAIT_SECONDS:-30}"
python3 - "${address}" "${wait_seconds}" <<'PY' || {
import socket, sys, time

host, _, port = sys.argv[1].rpartition(":")
deadline = time.monotonic() + float(sys.argv[2])
while True:
    try:
        socket.create_connection((host, int(port)), timeout=1).close()
        sys.exit(0)
    except OSError:
        if time.monotonic() >= deadline:
            sys.exit(1)
        time.sleep(0.5)
PY
  echo "up.sh: ${address} does not accept a connection after ${wait_seconds} s: the runtime's port forward is probably not up" >&2
  exit 1
}
echo "up: ${resource} (on ${address}; the proxy's local root certificate is in its data volume)"
