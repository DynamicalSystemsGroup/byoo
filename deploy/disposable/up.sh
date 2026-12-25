#!/usr/bin/env bash
# Bring the disposable environment up on this machine: the service and its proxy, published on 127.0.0.1
# only. Makes throwaway bearer values for the three test identities, prints them, and waits until the service
# is healthy. In deploy/disposable/run/, which git ignores and the service reads, it writes only their sha256
# (bearers.json); the values themselves go to the harness's own copy, harness/bearers.json (mode 0600, in a
# folder of mode 0700, also ignored by git), outside every folder the containers mount. Uses the image built
# beforehand: it never fetches or builds anything (deploy/README.md says how to build the image once). It
# returns only when the published address accepts a connection (a runtime that runs in a VM opens it a moment
# after the containers are healthy): BYOO_UP_ADDRESS is that address (default 127.0.0.1:8443),
# BYOO_UP_WAIT_SECONDS how long to wait for it (default 30).
#
#   up.sh                       the default form: the tests' synthetic `crates` pairing (instance crates-1).
#   up.sh --entries ant,scat    the entries form: the service serves the named entries, the instance
#                               `<first name>-1` runs the first, bound by operator/bindings-entries.json. The
#                               names: ant, scat, agentic-glossary, heavy-glossary, glossary and agentic (the
#                               last two are an entry with one side only, read by name and not run).
#   up.sh --entry-folder DIR    the maker's form: the service serves the one entry declared in DIR, in a registry
#                               entry's own form (a pyproject.toml naming it in the entry-point group
#                               byoo_surface.entries, its module beside it or under src/), as the instance
#                               `maker-1`. operator/bindings-entries.json has no row for maker-1, so no one is
#                               bound there unless BYOO_DISPOSABLE_USERTEST=1 adds operator/bindings-usertest.json's
#                               (ana) or walker.sh a walker on it. DIR is mounted read-only. A DIR
#                               that is not such an entry is refused before anything starts, naming what is missing,
#                               and so is a DIR that is, holds or lies inside harness/ (never mounted).
#   up.sh --help                this usage, no docker needed.
#
# Two additions read from the runtime folder and the environment, each absent by default:
#   run/walker.json             one real person, written by walker.sh: the run's binding file (run/bindings.json:
#                               the form's committed rows and the person's one row, not a test identity) is
#                               written beside it and compose.walker.yaml points the service at it.
#   BYOO_DISPOSABLE_USERTEST=1  set by the user-test run harness: operator/bindings-usertest.json's test
#                               identities join the run's binding file, each gets a bearer value too, and the
#                               bearer file says so ("usertest": true), so the hook names them. Unset, the form
#                               is the one shipped.
set -euo pipefail

names="ant|scat|agentic-glossary|heavy-glossary|glossary|agentic"
usage="usage: up.sh [--entries NAME[,NAME...] | --entry-folder DIR]   (NAME is one of ${names//|/, }; the first runs the instance NAME-1; DIR's one entry runs maker-1)"
entries=""
folder=""
folder_given=""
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
      folder="$2" folder_given=1
      shift 2
      ;;
    --entry-folder=*)
      folder="${1#--entry-folder=}" folder_given=1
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
if [ -n "${folder_given}" ] && [ -z "${folder}" ]; then
  echo "up.sh: --entry-folder needs a folder, not an empty name. ${usage}" >&2
  exit 2
fi
if [ -n "${folder}" ]; then
  [ -z "${entries}" ] || {
    echo "up.sh: give --entries or --entry-folder, not both. ${usage}" >&2
    exit 2
  }
  # DIR's pyproject.toml is read with tomllib: python3 if it has it, else python3.12, python3.11, or uv's Python
  reader=()
  for candidate in python3 python3.12 python3.11; do
    if command -v "${candidate}" >/dev/null 2>&1 && "${candidate}" -c "import tomllib" >/dev/null 2>&1; then
      reader=("${candidate}")
      break
    fi
  done
  uv_python=(uv run --no-project --no-python-downloads --python ">=3.11" python)
  if [ "${#reader[@]}" -eq 0 ] && command -v uv >/dev/null 2>&1 \
    && "${uv_python[@]}" -c "import tomllib" >/dev/null 2>&1; then
    reader=("${uv_python[@]}")
  fi
  [ "${#reader[@]}" -gt 0 ] || {
    echo "up.sh: --entry-folder: reading DIR's pyproject.toml needs Python 3.11 or later (python3, python3.12 or python3.11 on the PATH, or uv)" >&2
    exit 2
  }
  # the entry DIR declares: its name, its module's root under DIR ("" or "/src") and its `module:attribute`,
  # |-separated; the attribute is looked for in the module's source, which is read and never imported
  read -r -d '' check <<'PY' || true
import ast, re, sys, tomllib
from pathlib import Path

folder, harness, group = Path(sys.argv[1]), Path(sys.argv[2]), "byoo_surface.entries"
def refuse(missing):
    sys.exit(f"up.sh: --entry-folder {folder} is not an entry the surface can load: {missing}")
def bound(body):  # the names a module's top level binds (not inside its functions or classes)
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield node.name
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            yield from (a.asname or a.name.split(".")[0] for a in node.names)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            for target in getattr(node, "targets", [getattr(node, "target", None)]):
                yield from (n.id for n in ast.walk(target) if isinstance(n, ast.Name))
        else:
            for field in ("body", "orelse", "finalbody", "handlers"):
                yield from bound(getattr(node, field, []))
if not folder.is_dir():
    refuse("no such folder")
mounted, private = folder.resolve(), harness.resolve()  # symlinks resolved: the folder compose would mount
if private.is_relative_to(mounted) or mounted.is_relative_to(private):
    sys.exit(f"up.sh: --entry-folder {folder} is, holds or lies inside {private}, the harness's own folder, which no container may see")
if not (folder / "pyproject.toml").is_file():
    refuse("no pyproject.toml in it")
try:
    points = tomllib.loads((folder / "pyproject.toml").read_text(encoding="utf-8"))
except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
    refuse(f"its pyproject.toml is not valid TOML ({str(exc).splitlines()[0][:200]})")
for key in ("project", "entry-points", group):
    points = points.get(key, {}) if isinstance(points, dict) else {}
if not points or not isinstance(points, dict):
    refuse(f'no entry declared under [project.entry-points."{group}"] in pyproject.toml')
if len(points) > 1:
    refuse(f"more than one entry declared under {group} ({', '.join(sorted(points))}): it serves one")
((name, reference),) = points.items()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name) or not isinstance(reference, str) \
        or not re.fullmatch(r"[A-Za-z_][\w.]*:[A-Za-z_]\w*", reference):
    refuse(f"the entry {name} = {reference!r} is not a name = \"module:attribute\"")
module, attribute = reference.split(":")
for root in ("/src", ""):
    base = folder / root.lstrip("/") / module.replace(".", "/")
    source = next((p for p in (base.with_suffix(".py"), base / "__init__.py") if p.is_file()), None)
    if source is not None:
        break
else:
    refuse(f"no module {module} in it or in its src/ folder")
try:
    names = set(bound(ast.parse(source.read_bytes()).body))
except (SyntaxError, ValueError) as exc:
    refuse(f"its module {module} does not parse ({type(exc).__name__}, line {getattr(exc, 'lineno', '?')})")
if not names & {attribute, "*", "__getattr__"}:  # a star import or a module __getattr__ may supply it
    refuse(f"its module {module} defines no {attribute} (the entry {reference})")
print(f"{name}|{root}|{reference}")
PY
  found="$("${reader[@]}" -c "${check}" "${folder}" "${here}/harness")" || exit 2
  IFS="|" read -r name root reference <<<"${found}"
  export BYOO_SURFACE_INSTALLED="${reference}" BYOO_SURFACE_ENTRY="${name}" BYOO_SURFACE_INSTANCE="maker-1"
  BYOO_UP_ENTRY_FOLDER="$(cd "${folder}" && pwd)" BYOO_UP_ENTRY_ROOT="/opt/byoo-surface/maker${root}"
  export BYOO_UP_ENTRY_FOLDER BYOO_UP_ENTRY_ROOT
  compose_files+=(--file "${here}/compose.entries.yaml" --file "${here}/compose.maker.yaml")
fi
run_dir="${here}/run"
resource="https://surface.test:8443/mcp"
case "${BYOO_DISPOSABLE_USERTEST:-}" in
  "") usertest="" ;;
  1) usertest="${here}/operator/bindings-usertest.json" ;;
  *)
    echo "up.sh: BYOO_DISPOSABLE_USERTEST is 1 or unset, not: ${BYOO_DISPOSABLE_USERTEST}" >&2
    exit 2
    ;;
esac

command -v docker >/dev/null 2>&1 || {
  echo "up.sh: no docker command on this machine" >&2
  exit 1
}

mkdir -p "${run_dir}"
python3 - "${run_dir}" "${here}/harness" "${resource}" "${usertest}" <<'PY'
import hashlib, json, os, secrets, sys

run, harness, audience, usertest = sys.argv[1:5]
who = ["ana", "bo", "bot"]
if usertest:  # each user-test run identity too, once
    with open(usertest) as f:
        who += sorted({r["subject"] for r in json.load(f)["bindings"]} - set(who))
made = {secrets.token_urlsafe(24): w for w in who}
flag = {"usertest": True} if usertest else {}
digests = {hashlib.sha256(v.encode()).hexdigest(): w for v, w in made.items()}
path = os.path.join(run, "bearers.json")
with open(path, "w") as f:
    json.dump({"audience": audience, "bearers": digests, **flag}, f)
os.chmod(path, 0o644)  # read by the service's own user inside the container: digests only
os.makedirs(harness, mode=0o700, exist_ok=True)
os.chmod(harness, 0o700)
path = os.path.join(harness, "bearers.json")
with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
    os.fchmod(f.fileno(), 0o600)
    json.dump({"audience": audience, "bearers": made, **flag}, f)
for value, w in made.items():
    print(f"{w}: {value}")
PY
form="${here}/operator/bindings.json"
[ -z "${entries}${folder}" ] || form="${here}/operator/bindings-entries.json"
binding="${form}"
if [ -n "${usertest}" ] || [ -f "${run_dir}/walker.json" ]; then
  binding="${run_dir}/bindings.json"
  python3 - "${form}" "${usertest}" "${run_dir}/walker.json" "${run_dir}/bindings.json" <<'PY'
import json, os, sys

form, usertest, walker, path = sys.argv[1:5]
rows = []
for given in (form, usertest):
    if given:
        with open(given) as f:
            rows += json.load(f)["bindings"]
if os.path.isfile(walker):
    with open(walker) as f:
        p = json.load(f)
    person = {k: p[k] for k in ("instance", "subject", "actor", "role")}
    rows.append({**person, "clients": [p["client"]], "test": False})
    print(f"up: walker {p['actor']} as {p['subject']} ({p['role']} on {p['instance']}), not a test identity")
with open(path, "w") as f:
    json.dump({"bindings": rows}, f, indent=1)
os.chmod(path, 0o644)
PY
  compose_files+=(--file "${here}/compose.walker.yaml")
fi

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
if [ -n "${entries}${folder}" ]; then
  # who the binding file the service reads binds on the instance, each row with the file it came from
  bound="$(python3 - "${binding}" "${BYOO_SURFACE_INSTANCE}" "${form}" "${usertest}" <<'PY'
import json, os, sys

binding, instance, *sources = sys.argv[1:]
def shown(path):
    return "/".join(path.split(os.sep)[-2:])
def rows(path):
    with open(path) as f:
        return [r for r in json.load(f)["bindings"] if r["instance"] == instance]
if not os.path.isfile(binding):  # a copy of the script alone, without the binding files: name the file only
    print(f"binding file {shown(binding)}")
    sys.exit(0)
origin = {}
for source in filter(None, sources):
    for r in rows(source):
        origin.setdefault(r["subject"], shown(source))
names = []
for r in rows(binding):
    came = origin.get(r["subject"], "run/walker.json") if r.get("test") is True else "run/walker.json"
    names.append(r["subject"] if came == shown(binding) else f"{r['subject']} from {came}")
if names:
    print(f"bound by {shown(binding)}: {', '.join(names)}")
else:
    print(f"no one bound: {shown(binding)} has no row for {instance}")
PY
)"
  if [ -n "${folder}" ]; then
    echo "up: entry ${BYOO_SURFACE_ENTRY} from ${BYOO_UP_ENTRY_FOLDER} (read-only); instance ${BYOO_SURFACE_INSTANCE} runs ${BYOO_SURFACE_ENTRY} (${bound})"
  else
    echo "up: entries ${entries}; instance ${BYOO_SURFACE_INSTANCE} runs ${BYOO_SURFACE_ENTRY} (${bound})"
  fi
fi
echo "up: ${resource} (on ${address}; the proxy's local root certificate is in its data volume)"
