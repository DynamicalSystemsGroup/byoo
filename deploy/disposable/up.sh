#!/usr/bin/env bash
# Bring the disposable environment up on this machine: the service and its proxy, published on 127.0.0.1
# only. Makes throwaway bearer values for the three test identities (in deploy/disposable/run/, which git
# ignores), prints them, and waits until the service is healthy. Uses the image built beforehand: it never
# fetches or builds anything (deploy/README.md says how to build the image once). It returns only when the
# published address accepts a connection (a runtime that runs in a VM opens it a moment after the containers
# are healthy): BYOO_UP_ADDRESS is that address (default 127.0.0.1:8443), BYOO_UP_WAIT_SECONDS how long to
# wait for it (default 30).
#
#   up.sh                       the default form: the tests' synthetic `crates` pairing (instance crates-1).
#   up.sh --entries ant,scat    the entries form: the service serves the named entries, the instance
#                               `<first name>-1` runs the first, bound by operator/bindings-entries.json. The
#                               names: ant, scat, agentic-glossary, heavy-glossary, glossary and agentic (the
#                               last two are an entry with one side only, read by name and not run).
#   up.sh --entry-folder DIR    the maker's form: the service serves the one entry declared in DIR, in a registry
#                               entry's own form (a pyproject.toml naming it in the entry-point group
#                               byoo_surface.entries, its module beside it or under src/), as the instance
#                               `maker-1`, bound by operator/bindings-entries.json. DIR is mounted read-only. A DIR
#                               that is not such an entry is refused before anything starts, naming what is missing.
#   up.sh --help                this usage, no docker needed.
set -euo pipefail

names="ant|scat|agentic-glossary|heavy-glossary|glossary|agentic"
usage="usage: up.sh [--entries NAME[,NAME...] | --entry-folder DIR]   (NAME is one of ${names//|/, }; the first runs the instance NAME-1; DIR's one entry runs maker-1)"
entries=""
folder=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    -h | --help)
      echo "${usage}"
      exit 0
      ;;
    --entries)
      [ "$#" -ge 2 ] || {
        echo "up.sh: --entries needs a value. ${usage}" >&2
        exit 2
      }
      entries="$2"
      shift 2
      ;;
    --entries=*)
      entries="${1#--entries=}"
      shift
      ;;
    --entry-folder)
      [ "$#" -ge 2 ] || {
        echo "up.sh: --entry-folder needs a value. ${usage}" >&2
        exit 2
      }
      folder="$2"
      shift 2
      ;;
    --entry-folder=*)
      folder="${1#--entry-folder=}"
      shift
      ;;
    *)
      echo "up.sh: unknown switch: $1. ${usage}" >&2
      exit 2
      ;;
  esac
done

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
compose_files=(--file "${here}/../compose.yaml")
if [ -n "${entries}" ]; then
  if [[ ! "${entries}" =~ ^(${names})(,(${names}))*$ ]]; then
    echo "up.sh: --entries names only the entries this form lists, comma-separated, not: ${entries}. ${usage}" >&2
    exit 2
  fi
  first="${entries%%,*}"
  export BYOO_SURFACE_INSTALLED="${entries}" BYOO_SURFACE_ENTRY="${first}" BYOO_SURFACE_INSTANCE="${first}-1"
  compose_files+=(--file "${here}/compose.entries.yaml")
fi
if [ -n "${folder}" ]; then
  [ -z "${entries}" ] || {
    echo "up.sh: give --entries or --entry-folder, not both. ${usage}" >&2
    exit 2
  }
  # the entry DIR declares: its name, its module's root under DIR ("" or "/src") and its `module:attribute`, |-separated
  read -r -d '' check <<'PY' || true
import re, sys
from pathlib import Path

folder, group = Path(sys.argv[1]), "byoo_surface.entries"
def refuse(missing):
    sys.exit(f"up.sh: --entry-folder {folder} is not an entry the surface can load: {missing}")
if not folder.is_dir():
    refuse("no such folder")
if not (folder / "pyproject.toml").is_file():
    refuse("no pyproject.toml in it")
text = (folder / "pyproject.toml").read_text()
try:
    import tomllib
    points = tomllib.loads(text).get("project", {}).get("entry-points", {}).get(group, {})
except ImportError:  # a python3 before 3.11: the group's table read line by line
    table = re.split(r'^\[project\.entry-points\."byoo_surface\.entries"\]\s*$', text, flags=re.M)[1:]
    body = re.split(r"^\[", table[0], flags=re.M)[0] if table else ""
    points = dict(re.findall(r'^\s*"?([\w.-]+)"?\s*=\s*"([^"]*)"', body, flags=re.M))
if not points:
    refuse(f'no entry declared under [project.entry-points."{group}"] in pyproject.toml')
if len(points) > 1:
    refuse(f"more than one entry declared under {group} ({', '.join(sorted(points))}): it serves one")
((name, reference),) = points.items()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name) or not re.fullmatch(r"[A-Za-z_][\w.]*:[A-Za-z_]\w*", reference):
    refuse(f"the entry {name} = {reference!r} is not a name = \"module:attribute\"")
module = reference.split(":")[0].replace(".", "/")
for root in ("/src", ""):
    base = folder / root.lstrip("/")
    if (base / f"{module}.py").is_file() or (base / module / "__init__.py").is_file():
        print(f"{name}|{root}|{reference}")
        break
else:
    refuse(f"no module {reference.split(':')[0]} in it or in its src/ folder")
PY
  found="$(python3 -c "${check}" "${folder}")" || exit 2
  IFS="|" read -r name root reference <<<"${found}"
  export BYOO_SURFACE_INSTALLED="${reference}" BYOO_SURFACE_ENTRY="${name}" BYOO_SURFACE_INSTANCE="maker-1"
  BYOO_UP_ENTRY_FOLDER="$(cd "${folder}" && pwd)" BYOO_UP_ENTRY_ROOT="/opt/byoo-surface/maker${root}"
  export BYOO_UP_ENTRY_FOLDER BYOO_UP_ENTRY_ROOT
  compose_files+=(--file "${here}/compose.entries.yaml" --file "${here}/compose.maker.yaml")
fi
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

docker compose --project-name byoo-surface-disposable "${compose_files[@]}" up --detach --wait --pull never --no-build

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
if [ -n "${folder}" ]; then
  echo "up: entry ${BYOO_SURFACE_ENTRY} from ${BYOO_UP_ENTRY_FOLDER} (read-only); instance ${BYOO_SURFACE_INSTANCE} runs ${BYOO_SURFACE_ENTRY} (bound by operator/bindings-entries.json)"
elif [ -n "${entries}" ]; then
  echo "up: entries ${entries}; instance ${BYOO_SURFACE_INSTANCE} runs ${BYOO_SURFACE_ENTRY} (bound by operator/bindings-entries.json)"
fi
echo "up: ${resource} (on ${address}; the proxy's local root certificate is in its data volume)"
