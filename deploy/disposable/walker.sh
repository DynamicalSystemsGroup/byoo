#!/usr/bin/env bash
# Add one real person, the walker, to the disposable environment, for a walk under their own identity: every
# act they make is recorded under their own actor, never a `synthetic:` one (protocol section 3). Run by the
# recorder before the walk, never committed: it writes into deploy/disposable/run/, which git ignores,
#   walker.json     the person's subject, actor, client and a throwaway bearer value (printed);
#   bindings.json   every row of the committed operator/bindings*.json (each a test identity), and the
#                   person's one row on INSTANCE in ROLE, with "test": false.
# The form reads that binding file with compose.walker.yaml laid over its compose files, and the operator
# module's hook gives the person's bearer an unmarked claim. Run again, it replaces the person (one at most:
# the form refuses to start with two rows that are not test identities, and names the one it serves in a
# line at start). reset.sh keeps both files; delete them to end the walk's identity.
#
#   walker.sh NAME ROLE INSTANCE    e.g. walker.sh "Grace Hopper" ethnographer ant-1 (subject grace-hopper)
#   walker.sh --help                this usage.
set -euo pipefail

usage="usage: walker.sh NAME ROLE INSTANCE   (NAME the person's own, not a test identity's; ROLE and INSTANCE small words)"
case "${1-}" in
  -h | --help)
    echo "${usage}"
    exit 0
    ;;
esac
[ "$#" -eq 3 ] || {
  echo "walker.sh: three arguments. ${usage}" >&2
  exit 2
}

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 - "${here}" "$1" "$2" "$3" <<'PY'
import json, os, re, secrets, sys
from pathlib import Path

here, name, role, instance = Path(sys.argv[1]), *sys.argv[2:]
usage = "usage: walker.sh NAME ROLE INSTANCE"


def refused(why):
    print(f"walker.sh: {why}. {usage}", file=sys.stderr)
    sys.exit(2)


if not re.fullmatch(r"[A-Za-z][A-Za-z .'-]{0,62}", name):
    refused(f"NAME is letters, spaces, dots, hyphens and apostrophes, not {name!r}")
for what, value in (("ROLE", role), ("INSTANCE", instance)):
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,62}", value):
        refused(f"{what} is small letters, digits and hyphens, not {value!r}")
subject = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
rows = []
for path in sorted((here / "operator").glob("bindings*.json")):
    for row in json.loads(path.read_text())["bindings"]:
        if row.get("test") is not True:
            refused(f"{path.name} has a row that is not a test identity: committed rows are test rows")
        rows.append(row)
if subject in {r["subject"] for r in rows} or name.lower() in {r["actor"].lower() for r in rows}:
    refused(f"{name!r} is a test identity's name: the walker is a real person under their own")
client = f"{subject}-client"
person = {"instance": instance, "subject": subject, "actor": name, "role": role}
rows.append({**person, "clients": [client], "test": False})
run = here / "run"
run.mkdir(exist_ok=True)
made = secrets.token_urlsafe(32)
for file, held in (
    ("walker.json", {"subject": subject, "actor": name, "client": client, "bearer": made}),
    ("bindings.json", {"bindings": rows}),
):
    (run / file).write_text(json.dumps(held, indent=1) + "\n")
    os.chmod(run / file, 0o644)  # read by the service's own user inside the container
print(f"walker: {name} as {subject} ({role} on {instance}), not a test identity")
print(f"{subject}: {made}")
PY
