#!/usr/bin/env bash
# Add one real person, the walker, to the disposable environment, for a walk under their own identity: every
# act they make is recorded under their own actor, never a `synthetic:` one (protocol section 3). Run by the
# recorder before up.sh, never committed: it writes walker.json into deploy/disposable/run/, which git ignores:
# the person's subject, actor and client, ROLE and INSTANCE, and the sha256 of a throwaway bearer value. The
# value itself is printed once, here, and never written to disk. up.sh,
# finding it, writes the run's binding file beside it (the form's committed rows, each a test identity, and the
# person's one row, "test": false) and lays compose.walker.yaml over the form, which points the service at
# that file; the operator module's hook gives the person's bearer an unmarked claim. Run again, it replaces
# the person (one at most: the form refuses to start with two rows that are not test identities, and names the
# one it serves in a line at start). reset.sh keeps walker.json; delete it to end the walk's identity.
#
#   walker.sh NAME ROLE INSTANCE    e.g. walker.sh "Orla Quennby" ethnographer ant-1 (subject orla-quennby)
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
import hashlib, json, os, re, secrets, sys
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
rows = []  # every committed row, the user-test runs' too, to refuse a test identity's name
for path in sorted((here / "operator").glob("bindings*.json")):
    for row in json.loads(path.read_text())["bindings"]:
        if row.get("test") is not True:
            refused(f"{path.name} has a row that is not a test identity: committed rows are test rows")
        rows.append(row)
if subject in {r["subject"] for r in rows} or name.lower() in {r["actor"].lower() for r in rows}:
    refused(f"{name!r} is a test identity's name: the walker is a real person under their own")
client = f"{subject}-client"
made = secrets.token_urlsafe(32)
person = {"subject": subject, "actor": name, "client": client, "role": role, "instance": instance}
run = here / "run"
run.mkdir(exist_ok=True)
digest = hashlib.sha256(made.encode()).hexdigest()  # the service side holds the digest only
(run / "walker.json").write_text(json.dumps({**person, "bearer_sha256": digest}, indent=1) + "\n")
os.chmod(run / "walker.json", 0o644)  # read by the service's own user inside the container
print(f"walker: {name} as {subject} ({role} on {instance}), not a test identity")
print(f"{subject}: {made}")
PY
