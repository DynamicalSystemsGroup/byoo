"""The disposable hosted form lists the glossary domain entry, the agentic process entry and the two glossary
pairings, so that a hosted run reads each of them by name.

The disposable form's entries are listed by `deploy/disposable/up.sh --entries NAMES` (the names it accepts;
the first name runs the instance `<name>-1`) and bound by `deploy/disposable/operator/bindings-entries.json`
(the three test identities on each instance an entry runs). The names come from the scope: the hosted runs read
`glossary`, `agentic`, `agentic-glossary` (SC-3.1, SC-3.3) and `heavy-glossary` (SC-3.2). The roles each
identity is bound in come from the pairing's own process (two persons in a person role, the agent in a machine
role: protocol section 3), never from the deploy files.

The script is run with no container command on its path, so it stops at its check for one: an accepted name
reaches that check, a refused one stops before it with a usage error. Nothing is started.

`glossary` (a domain) and `agentic` (a process) are each one side of a pairing: they are listed to be read by
name and run no instance, so they have no binding. `up.sh` checks that each name is one the form lists, not
which one can run; named first, either is refused by the service at its start, in one line naming
`BYOO_SURFACE_ENTRY` (the installed pairing is refused), and `up.sh` then stops when the service is not
healthy. That is by design, as for any entry the surface refuses, and is not changed here.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from byoo_surface.layer.registry import Registry

from byoo.process import RoleKind

ROOT = Path(__file__).resolve().parents[2]
DISPOSABLE = ROOT / "deploy" / "disposable"
UP = DISPOSABLE / "up.sh"
BINDINGS = DISPOSABLE / "operator" / "bindings-entries.json"

DOMAIN, PROCESS = "glossary", "agentic"
PAIRINGS = ("agentic-glossary", "heavy-glossary")
LISTED = (DOMAIN, PROCESS, *PAIRINGS)
PERSONS, AGENT = ("ana", "bo"), "bot"
NO_CONTAINER_COMMAND = 1
USAGE = 2


def up_with_no_container_command(tmp_path: Path, names: str) -> subprocess.CompletedProcess:
    """`up.sh --entries names` with only `dirname` on its path: it stops before anything is started."""
    tools = tmp_path / "bin"
    tools.mkdir(exist_ok=True)
    dirname = shutil.which("dirname")
    assert dirname, "no dirname on this machine"
    if not (tools / "dirname").exists():
        (tools / "dirname").symlink_to(dirname)
    bash = shutil.which("bash")
    assert bash, "no bash on this machine"
    return subprocess.run(
        [bash, str(UP), "--entries", names],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env={"PATH": str(tools), "HOME": str(tmp_path)},
        cwd=tmp_path,
    )


@pytest.mark.parametrize("name", LISTED)
def test_the_disposable_form_accepts_each_glossary_and_agentic_name(tmp_path, name):
    done = up_with_no_container_command(tmp_path, name)
    assert done.returncode == NO_CONTAINER_COMMAND, (done.returncode, done.stderr)
    assert "no docker command" in done.stderr, done.stderr


def test_the_disposable_form_accepts_them_together_with_the_entries_it_listed_before(tmp_path):
    done = up_with_no_container_command(
        tmp_path, ",".join((*PAIRINGS, DOMAIN, PROCESS, "ant", "scat"))
    )
    assert done.returncode == NO_CONTAINER_COMMAND, (done.returncode, done.stderr)


def test_the_disposable_form_still_refuses_a_name_it_does_not_list(tmp_path):
    done = up_with_no_container_command(tmp_path, "agentic-glossary,unlisted")
    assert done.returncode == USAGE, (done.returncode, done.stderr)


def test_the_disposable_binding_file_binds_the_test_identities_on_each_glossary_pairing():
    rows = json.loads(BINDINGS.read_text())["bindings"]
    registry = Registry.load(PAIRINGS)
    for name in PAIRINGS:
        entry = registry.lookup(name)
        assert entry.accepted, (name, entry.outcome, entry.problems)
        kinds = {r.name: r.kind for r in entry.installed.pairing.process.roles}
        bound = {r["subject"]: r for r in rows if r["instance"] == f"{name}-1"}
        assert set(bound) == {*PERSONS, AGENT}, (name, sorted(bound))
        for who, row in bound.items():
            wanted = RoleKind.MACHINE if who == AGENT else RoleKind.PERSON
            assert kinds.get(row["role"]) is wanted, (name, who, row["role"], kinds)
            assert row["test"] is True and row["clients"] == [f"{who}-client"], (name, row)


def test_under_the_user_test_flag_each_glossary_pairing_binds_the_union_exactly():
    # Without the flag the form binds the shipped set (above); with it, the run's binding file binds that set
    # and the user-test file's rows on the instance, no more and no fewer, each in a role of its pairing.
    usertest = DISPOSABLE / "operator" / "bindings-usertest.json"
    assert usertest.is_file(), f"{usertest}: missing"
    shipped, extra = (json.loads(p.read_text())["bindings"] for p in (BINDINGS, usertest))
    registry = Registry.load(PAIRINGS)
    for name in PAIRINGS:
        kinds = {r.name: r.kind for r in registry.lookup(name).installed.pairing.process.roles}
        added = {r["subject"]: r for r in extra if r["instance"] == f"{name}-1"}
        assert not set(added) & {*PERSONS, AGENT}, (name, sorted(added))
        bound = [r["subject"] for r in (*shipped, *extra) if r["instance"] == f"{name}-1"]
        assert sorted(bound) == sorted({*PERSONS, AGENT, *added}), (name, bound)
        for who, row in added.items():
            assert row["role"] in kinds, (name, who, row["role"], kinds)
            assert row["test"] is True and row["clients"] == [f"{who}-client"], (name, row)
