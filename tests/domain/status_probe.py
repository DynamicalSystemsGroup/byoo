"""Probe for WP5b U6 (tests/domain/test_status_readers.py): SCAT's status readers, run through SCAT's checks API.

The root environment does not install scat_tools, so the test runs this script in the scat-tools environment
(`uv run --frozen --package scat-tools python tests/domain/status_probe.py`) and compares its JSON output with
the values it pins. The script builds vaults from SCAT's own fixture helpers (packages/scat-tools/tests/checks/
helpers.py, imported, not edited), runs the existing checks API and prints what each reader does today.
Nothing here changes any SCAT file. `SCAT_SRC` (an environment variable, read by the test) points the import
at another copy of SCAT, to show that a changed reader makes the test fail. Each vault is built in a folder of its
own under `--scratch DIR` (the test's `tmp_path`), or without it under a temporary folder removed when the run
ends.
"""

import argparse
import contextlib
import itertools
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCAT = ROOT / "packages" / "scat-tools"
if (
    __name__ == "__main__"
):  # a program, run in SCAT's environment: it reaches SCAT's fixture helpers
    sys.path.insert(0, str(SCAT / "tests" / "checks"))

import helpers
from scat_tools.checks import check_page, check_page_at_done, check_vault
from scat_tools.checks.ctx import Ctx
from scat_tools.checks.problem import BY_STATUS, SEVERITY
from scat_tools.tbox import TBOX
from scat_tools.vault import read_vault

STATUSES = ("stub", "draft", "done")
DESK = helpers.DESK
C = "concern/safe-handling.md"
GHOST = helpers.row("holds", "staff", "ghost")
# the folder the vaults are built in, given once by the program (`--scratch DIR`), and a count of those built
SCRATCH: list[Path] = []
MADE = itertools.count()


def make(files: dict[str, str]):
    root = SCRATCH[0] / f"vault-{next(MADE)}"
    root.mkdir(parents=True)
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return read_vault(root)


def vault_with(overrides: dict[str, str]):
    files = helpers.base()
    files.update(overrides)
    return make(files)


def brief(report, with_what=False):
    return [
        [p.rule, p.severity, p.file, p.where] + ([p.what] if with_what else [])
        for p in report.problems
    ]


def required_from():
    return {
        k: {f.key: f.required_from for f in t.required}
        for k, t in TBOX.page_types.items()
        if t.required
    }


def fm_required_by_status():
    """A page with no `title`, and one with no `status`, judged at each status (the five at the least status)."""
    out = {}
    for s in STATUSES:
        page = f'---\ntype: concern\nstatus: {s}\ndescription: "D"\n---\n'
        out[f"no-title/{s}"] = brief(check_page(vault_with({C: page}), C))
    page = '---\ntype: concern\ntitle: "S"\ndescription: "D"\n---\n'
    out["no-status"] = brief(check_page(vault_with({C: page}), C))
    return out


def description_by_status():
    """`description` (required from `done`, silent at `stub`): a node page and a narrative at each status."""
    out = {}
    for s in STATUSES:
        v = vault_with({C: helpers.doc("concern", "Safe handling", status=s, description=None)})
        out[f"concern/{s}"] = brief(check_page(v, C), True)
        v = vault_with({DESK: helpers.narrative(status=s, description=None)})
        out[f"narrative/{s}"] = brief(check_page(v, DESK), True)
    # a status that is not one: the page is not judged by status rules, only the status error is reported
    v = vault_with({C: helpers.doc("concern", "Safe handling", status="bogus", description=None)})
    out["concern/bogus"] = brief(check_page(v, C), True)
    return out


def as_done():
    """The page judged as it would stand at `done`, whatever its status says (the substitution)."""
    out = {}
    for s in STATUSES:
        v = vault_with({DESK: helpers.narrative(status=s, description=None, rows=(GHOST,))})
        out[s] = {
            "at_done": brief(check_page_at_done(v, DESK)),
            "as_is": brief(check_page(v, DESK)),
        }
    return out


def severity_function():
    """`Ctx.severity` of each rule that follows status, for a page at each status, a bad one and an unknown file."""
    by_status = sorted(r for r, s in SEVERITY.items() if s == BY_STATUS)
    out = {"rules": by_status, "marker": BY_STATUS, "fixed": {}, "graded": {}}
    for s in (*STATUSES, "bogus", None):
        v = vault_with({DESK: helpers.narrative(status=s)})
        ctx = Ctx(v)
        out["graded"][str(s)] = sorted({ctx.severity(r, DESK) for r in by_status})
        page = ctx.page("desk-day")
        out.setdefault("status_of", {})[str(s)] = ctx.status_of(page)
        out.setdefault("by_status", {})[str(s)] = ctx.by_status(page, "SCAT-END-NOPAGE")
        done_ctx = Ctx(v, as_done=page)
        out.setdefault("status_of_as_done", {})[str(s)] = done_ctx.status_of(page)
    out["unknown_file"] = Ctx(vault_with({})).severity(by_status[0], "no/such/file.md")
    out["fixed"] = {
        r: sorted({Ctx(vault_with({})).severity(r, DESK)})
        for r in ("SCAT-FM-REQUIRED", "SCAT-NOEDGES", "SCAT-CAP")
    }
    return out


def end_rule_by_status():
    """A row whose end has no page (SCAT-END-NOPAGE): graded by the narrative's status; none at a bad status."""
    out = {}
    for s in (*STATUSES, "bogus"):
        v = vault_with({DESK: helpers.narrative(status=s, rows=(GHOST,))})
        out[s] = brief(check_page(v, DESK))
    return out


def noedges_only_from_done():
    """A coded narrative that tells no edge: SCAT-NOEDGES exists only from `done` (and is a warning there)."""
    out = {}
    for s in STATUSES:
        page = helpers.narrative(
            status=s,
            section=helpers.NOTHING_YET + helpers.table(),
            account="The desk was busy.\n",
        )
        out[s] = brief(check_page(vault_with({DESK: page}), DESK))
    return out


def notintable_wording():
    """The link-not-in-table fix words the steps through `draft` (`through_draft`) only at `done`."""
    out = {}
    for s in STATUSES:
        files = {DESK: helpers.narrative(status=s, account="Only the [[staff]] spoke.\n", rows=())}
        rep = check_page(vault_with(files), DESK)
        out[s] = {
            "problems": brief(rep),
            "through_draft": ["refuses a `done` narrative" in p.fix for p in rep.problems],
        }
    return out


def attribution_required():
    """SCAT-ATTR in required mode, a narrative with no contributor: severity by status, wording by status."""
    out = {}
    for s in STATUSES:
        page = helpers.narrative(status=s)
        files = {
            "scat.toml": "attribution = 'required'\nlink_suggestions = true\n\n[caps]\nstakeholder = 3\n",
            DESK: page,
            "contributor/ada-quill.md": helpers.doc(
                "contributor", "Ada Quill", status="done", description=None
            ),
        }
        rep = check_page(vault_with(files), DESK)
        out[s] = brief(rep, True)
    return out


def linkpage_wording():
    """SCAT-LINKPAGE for a node no row ends at: the fix mentions `draft` first only when the narrative is `done`."""
    out = {}
    for s in STATUSES:
        link = '---\ntype: link\nnarrative: "[[desk-day]]"\nnode: "[[briefing]]"\n---\n\nNotes.\n'
        v = vault_with({DESK: helpers.narrative(status=s), "link/desk-day-briefing.md": link})
        rep = check_vault(v)
        out[s] = [
            "refuses a `done` narrative" in p.fix for p in rep.problems if p.rule == "SCAT-LINKPAGE"
        ]
    return out


def status_value_set():
    """SCAT-FM-STATUS reads the value set the process side declares (`TBOX.statuses`)."""
    out = {"statuses": list(TBOX.statuses)}
    for bad in ("bogus", "drfat", "Done"):
        v = vault_with({C: helpers.doc("concern", "Safe handling", status=bad)})
        out[bad] = brief(check_page(v, C), True)
    return out


def undeclared_threshold():
    """A field with no declared threshold has none: `tbox.py` reads the declaration and holds no default (CC-3)."""
    from scat_tools import coupling
    from scat_tools.tbox import load

    saved = dict(coupling.FIELD_THRESHOLDS)
    del coupling.FIELD_THRESHOLDS["description"]
    try:
        load()
    except KeyError as e:
        return {"refused": "KeyError", "field": e.args[0]}
    finally:
        coupling.FIELD_THRESHOLDS.update(saved)
    return {"refused": None}


def tbox_view_reads():
    """The TBox view prints each required field's threshold and the statuses in order (tbox_view.py)."""
    from scat_tools import tbox_view

    lines = tbox_view.page().splitlines()
    reqs = sorted(
        {line.split("|")[3].strip() for line in lines if line.startswith("| ") and "`" in line}
        & {"from `stub`", "from `done`"}
    )
    n_stub = sum(1 for line in lines if "| from `stub` |" in line)
    n_done = sum(1 for line in lines if "| from `done` |" in line)
    return {
        "thresholds": reqs,
        "from_stub": n_stub,
        "from_done": n_done,
        "order": [l for l in lines if l.startswith("`stub`")],
    }


def carries_status():
    return {k: t.carries_status for k, t in TBOX.page_types.items()}


SCENARIOS = {
    "required_from": required_from,
    "fm_required_by_status": fm_required_by_status,
    "description_by_status": description_by_status,
    "as_done": as_done,
    "severity_function": severity_function,
    "end_rule_by_status": end_rule_by_status,
    "noedges_only_from_done": noedges_only_from_done,
    "notintable_wording": notintable_wording,
    "attribution_required": attribution_required,
    "linkpage_wording": linkpage_wording,
    "status_value_set": status_value_set,
    "undeclared_threshold": undeclared_threshold,
    "tbox_view_reads": tbox_view_reads,
    "carries_status": carries_status,
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", help="the folder the vaults are built in (else a temporary one)")
    a = ap.parse_args()
    with (
        contextlib.nullcontext(a.scratch)
        if a.scratch
        else tempfile.TemporaryDirectory(prefix="status-probe-")
    ) as scratch:
        SCRATCH.append(Path(scratch))
        print(json.dumps({k: f() for k, f in SCENARIOS.items()}, indent=1, sort_keys=True))
