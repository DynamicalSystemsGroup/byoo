# ruff: noqa: C408
"""Generate ``notes/mission-2/physical/trace.md`` (WP15-D7).

The dispositions live in this file; the ids served come from the decisions' yaml. The record is never edited
by hand::

    PYTHONPATH=spec uv run --frozen python -m physical.trace          # write it
    PYTHONPATH=spec uv run --frozen python -m physical.trace --check  # compare it
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PHYSICAL = ROOT / "notes" / "mission-2" / "physical"
OUT = PHYSICAL / "trace.md"


S = lambda pd, why, via=None: dict(
    disposition="settled", pd=pd, **({"via": via} if via else {}), reason=why
)
SL = lambda why: dict(disposition="settled-logical", reason=why)
C = lambda to, why: dict(disposition="carried", to=to, reason=why)
R = lambda d8, why: dict(disposition="proposed-revision", d8=d8, reason=why)

H = {
    "7.3-row-1": (
        "spec 7.3 row 1: revision of the records each departure names",
        C("WP14d", "the revisions are WP14d's D-9; no physical choice is open"),
    ),
    "7.3-row-2": (
        "spec 7.3 row 2: revision of the records for the gap readings",
        C("WP14d", "carried by WP14d's D-9 as row 1 is"),
    ),
    "7.3-row-3": (
        "spec 7.3 row 3 / G-11: the parameterised listing form (a row evaluated for named parameters; `unevaluated`)",
        C(
            "WP17",
            "boundaries.md sets the whole-listing form as the default and the parameterised form as physical and future; PD-6 finds it no adapter matter (same reads under its clause 6), so it is a component design, not a library choice",
        ),
    ),
    "7.3-row-4": (
        "spec 7.3 row 4: the predecessor link of an entry",
        S("PD-4", "no link field is kept; no hash chain; deletion detection reopens it"),
    ),
    "7.3-row-5": (
        "spec 7.3 row 5: the schema version and the hash's byte form",
        S(
            "PD-3",
            "`byooschema` `byoo.entry/1` selects the hash rule; the byte form is RFC 8785 text over a type-tagged tree",
        ),
    ),
    "7.3-row-6": (
        "spec 7.3 row 6: the refusal type for a store that declines an append",
        S(
            "PD-4",
            "no new type: a declined or failed append is cannot-be-determined on `entries`, naming the store, the action staying permitted; PD-5 gives the committed-after-landing case",
        ),
    ),
    "7.3-row-7": (
        "spec 7.3 row 7: the partition of the measurement's and refusal's events",
        S("PD-4", "the `no-case` partition by date, `date=<UTC date>/no-case/`"),
    ),
    "7.3-row-8": (
        "spec 7.3 row 8: the transport of a class's declarations to a bound fill",
        S(
            "PD-1",
            "the server's mechanism: the declarations travel as the read-only versioned view handed at binding; PD-2 gives their wire form",
        ),
    ),
    "7.3-row-9": (
        "spec 7.3 row 9: the wire format and encoding of each wire's type",
        S(
            "PD-2",
            "stdlib `json` codec over a tagged layer for the 19 types that cross; PD-1 carries them in the envelope",
        ),
    ),
    "7.3-row-10": (
        "spec 7.3 row 10: the form of World, a handle",
        S(
            "PD-6",
            "the adapters are the handle; the read contract keeps the dereference to observe and land",
        ),
    ),
    "7.3-row-11": (
        "spec 7.3 row 11: observe's read set; batching and caching",
        S(
            "PD-6",
            "batched read per adapter under the read contract; the held-state side is PD-5's batched read",
        ),
    ),
    "7.3-row-12": (
        "spec 7.3 row 12: the source of the metric's version",
        SL(
            "the metric vector declares its own version; refusing an undeclared one is K-5, traced separately"
        ),
    ),
    "7.3-row-13": (
        "spec 7.3 row 13: the reduced step is the class with its instance's settings",
        SL("the class with the binding's settings; no physical content"),
    ),
    "7.3-row-14": (
        "spec 7.3 row 14: how the surface gathers the result and the entries",
        S("PD-1", "one JSON envelope: `outcome`, `result`, `entries`"),
    ),
    "metric-version-source": (
        "boundaries.md section 7, 'The metric version's source'",
        SL(
            "settled in the paragraph: declared by the metric vector, fingerprinted with the declarations; the refusal is K-5"
        ),
    ),
    "log-partition": (
        "boundaries.md section 7, 'The log's partition': storage keys, indexes, retention",
        S(
            "PD-4",
            "`<root>/<store>/date=<UTC date>/case=<slug>~<hash>/entries.jsonl`; the directory is the index; retention deletes whole date directories",
        ),
    ),
    "P-1": (
        "boundaries.md section 7, P-1: clock-reading guards and the stale test",
        S(
            "PD-10",
            "re-check clock-reading guards at landing; the permit carries their names and the values they read (see d8-permit-clock-data)",
        ),
    ),
    "P-2": (
        "boundaries.md section 7, P-2: tolerance-based staleness",
        S(
            "PD-10",
            "an inform-only estimate's reads stay in the permit but leave the stale test (see d8-staleness-propositions)",
        ),
    ),
    "P-3": (
        "boundaries.md section 7, P-3: listing reads of a stateful source",
        S(
            "PD-6",
            "the sensor read contract: a read starts nothing; a listing consumes nothing; `volatile` is the only exemption",
        ),
    ),
    "P-4": (
        "boundaries.md section 7, P-4: jobs of the hosted processors (tickets)",
        S(
            "PD-5",
            "`jobs.db`; `secrets.token_urlsafe(16)` tickets, bound to the case, to the actor where private; PD-1 gives the surface side",
        ),
    ),
    "K-5": (
        "boundaries.md section 5, K-5: policy versions declared, published and refused if undeclared",
        C(
            "WP17",
            "custodian-owned and physical, and no PD realises it (deployment.md section 9, gap 12): the design of where versions are published and fingerprinted is a component design",
        ),
    ),
    "flag-1": (
        "boundaries.md section 8, flag 1: rows 1 and 2 are record revisions",
        C("WP14d", "as rows 1 and 2"),
    ),
    "flag-2": (
        "boundaries.md section 8, flag 2: Entries whole or only the append outcome",
        S(
            "PD-1",
            "the envelope carries the entries, each PD-4's stored line, per row 14",
            via="7.3-row-14",
        ),
    ),
    "flag-3": (
        "boundaries.md section 8, flag 3: listing evaluation placed at the operators' boundary",
        SL("the ACE's reading of a boundary placement; no physical content"),
    ),
    "flag-4": (
        "boundaries.md section 8, flag 4: `held_state` assigned to the custodian's storage fitting",
        S("PD-5", "`held.db`, in the custodian's state volume", via="held_state"),
    ),
    "flag-5": (
        "boundaries.md section 8, flag 5: command's views and their read path",
        C(
            "WP17",
            "the access path is undecided (deployment.md gap 11); scope D-4 allows read actions only, so the reader is a component design",
        ),
    ),
    "flag-6": (
        "boundaries.md section 8, flag 6: `land.world` names two ports",
        SL("a counting convention for a logical test; no physical content"),
    ),
    "flag-7": (
        "boundaries.md section 8, flag 7: the clock sensor, a fitting not a block",
        C(
            "phase-4",
            "its physical source is carried to phase 4 (deployment.md section 7); PD-4 and PD-5 use the bound clock's `instant()`",
        ),
    ),
    "flag-8": (
        "boundaries.md section 8, flag 8: the clock-guard exception (P-1)",
        S("PD-10", "as P-1", via="P-1"),
    ),
    "flag-9": (
        "boundaries.md section 8, flag 9: tolerance staleness (P-2)",
        S("PD-10", "as P-2", via="P-2"),
    ),
    "flag-10": (
        "boundaries.md section 8, flag 10: listing reads of a stateful source (P-3)",
        S("PD-6", "as P-3", via="P-3"),
    ),
    "WP13-D4": (
        "WP13's items left to D-4: the MCP SDK line and the envelope",
        S("PD-1", "`mcp>=2.4.1,<3` in the surface, none in the core; one JSON envelope"),
    ),
    "WP13-D3": (
        "WP13's role-policy authority study (trade-studies/role-policy-authority.md), recommendation A",
        S("PD-7", "the role check is thin core code; the verifier is the adopter's"),
    ),
    "authority_state": (
        "boundaries.md section 6: `authority_state`",
        S("PD-7", "owned by PD-7 alone (ruling R-B); a stand-in file for tests and local use"),
    ),
    "identify.credential": (
        "boundaries.md section 6: identify's credential port",
        S("PD-7", "the credential reaches identify and is never kept (K-3)"),
    ),
    "identify.actor": (
        "boundaries.md section 6: identify's actor port",
        S("PD-7", "`Who.subject` is `<iss>#<sub>`"),
    ),
    "identify.verdict": (
        "boundaries.md section 6: identify's verdict port",
        S("PD-7", "the one output leading to decide"),
    ),
    "logical.md section 5.1": (
        "architecture/logical.md section 5.1: core runtime dependencies",
        S("PD-8", "rdflib and pyshacl move to the extra `byoo[rdf]`"),
    ),
    "MISSION-2.md R-12": (
        "MISSION-2.md R-12: the dependency and line limits",
        S(
            "PD-8",
            "no core runtime dependency after the split; the line count is shown under both readings",
        ),
    ),
    "WP15 scope": ("WP15 scope, 'Agent's defaults': rdflib and pySHACL", S("PD-8", "as above")),
    "mcp-image.md P1": (
        "trade-studies/mcp-image.md P1: the image's base",
        S("PD-9", "distroless Python on the locked venv, uid 65532"),
    ),
    'RS5 "Options for D-2 and D-4"': (
        "RS5, 'Options for D-2 and D-4'",
        S("PD-9", "the image options RS5 lists are scored in S9"),
    ),
    "WP15 scope D-4": (
        "WP15 scope D-4: the image",
        S("PD-9", "the image definition is the surface's"),
    ),
    "the image's base": ("WP15 scope, 'Agent's defaults': the image's base", S("PD-9", "as above")),
    "gap-1": (
        "deployment.md gap 1: package name `byoo-surface` against 'No `byoo-surface`'",
        R(
            "d8-surface-package-name",
            "MISSION-2.md and PD-1/PD-9 disagree; amending either is outside this package",
        ),
    ),
    "gap-2": (
        "deployment.md gap 2: MCP line against the workspace lock",
        C(
            "phase-4",
            "the lock resolution is a build step; PD-1 states the move and PD-9 the packages",
        ),
    ),
    "gap-3": (
        "deployment.md gap 3: the command line against the single writer",
        C(
            "WP17",
            "PD-4 and PD-5 allow one owning process per root; which process the CLI is needs a design call",
        ),
    ),
    "gap-4": (
        "deployment.md gap 4: ports and environment names",
        C("phase-4", "the surface build fixes them; no choice is open in the architecture"),
    ),
    "gap-5": (
        "deployment.md gap 5: the existing Containerfile against PD-9",
        C("phase-4", "PD-9 routes the replacement to its phase-4 unit"),
    ),
    "gap-6": (
        "deployment.md gap 6: Python 3.13 in the image, 3.12 in CI",
        C("phase-4", "PD-9 flags it; CI and image move together at build"),
    ),
    "gap-7": (
        "deployment.md gap 7: `/healthz` and authentication",
        C("phase-4", "the route belongs to the surface's Starlette app built there"),
    ),
    "gap-8": (
        "deployment.md gap 8: the step lock's owner",
        C("WP17", "PD-1 and PD-5 each name the other; a design call between them"),
    ),
    "gap-9": (
        "deployment.md gap 9: where the stand-in file sits",
        C("WP17", "PD-7 owns it, PD-9's two volumes do not hold it; a layout call"),
    ),
    "gap-10": (
        "deployment.md gap 10: reconciliation of a divergence",
        C("WP17", "PD-5 requires the custodian to reconcile and no record gives the procedure"),
    ),
    "gap-11": (
        "deployment.md gap 11: command's read path and the log volume's mount",
        C("WP17", "as flag-5"),
    ),
    "gap-12": (
        "deployment.md gap 12: no PD realises K-5 or the clock's physical source",
        C("WP17", "K-5 as its own row; the clock source is flag-7, carried to phase 4"),
    ),
    "gap-13": (
        "deployment.md gap 13: mounts for the RDF temp file and a SQLite world file",
        C("phase-4", "the image's phase-4 unit fixes the mounts, with PD-9's volumes"),
    ),
    "gap-14": (
        "deployment.md gap 14: secret delivery for world systems and the stdio credential",
        C("WP17", "no record decides it"),
    ),
    "gap-15": (
        "deployment.md gap 15: the `rdf` extra pulls pyshacl for an adapter that does not need it",
        C("phase-4", "PD-8 accepts the cost; the split's build measures it"),
    ),
}

D8 = [
    (
        "d8-permit-clock-data",
        ["PD-10"],
        "the permit gains its clock-reading guards' names and the values they read; the permit's hash and log entry change with it",
    ),
    (
        "d8-staleness-propositions",
        ["PD-10"],
        "spec 4.9 DEP-11 and Propositions 3 and 7a revised for the re-check at landing and the inform-only estimate outside the stale test; placement.md section 4 and P-1, P-2 struck",
    ),
    (
        "d8-issuer-in-who",
        ["PD-7", "PD-3"],
        "the issuer becomes a first-class field of `Who`; today it rides in `Who.subject` as `<iss>#<sub>`",
    ),
    (
        "d8-missing-token-in-trail",
        ["PD-1", "PD-7"],
        "an absent token over HTTP is a bare 401 outside the trail, a gap against C-B5.2 and C-P4.1",
    ),
    (
        "d8-count-script-exclusion",
        ["PD-6", "PD-7", "PD-8"],
        "`scripts/count_core.py` excludes the modules of an extra from the R-12 count (the chief engineer's call)",
    ),
    (
        "d8-listing-mode-flag",
        ["PD-6"],
        "an explicit listing-mode flag through `listing._reading`, `binding.observe` and the flight filling, the alternative to the `apart` copy",
    ),
    ("d8-clock-volatile", ["PD-6"], "`ClockSensor` gains a `volatile` attribute"),
    (
        "d8-k2-startup-guard-reading",
        ["PD-5"],
        "K-2 is read as: no check reads a store; the startup guard comparing the log's `last_n()` with the held `n` is not a check",
    ),
    (
        "d8-jobs-release-hook",
        ["PD-5"],
        "a `release(handle)` hook on `Jobs`, called for each expired job",
    ),
    (
        "d8-surface-package-name",
        ["PD-1"],
        "settle `byoo-surface` against the mission's 'No byoo-surface' (an amendment to MISSION-2.md or to PD-1 and PD-9)",
    ),
]

serving = {}
for p in sorted((PHYSICAL / "decisions").glob("PD-*.md")):
    parts = p.name.split("-", 2)
    block = re.findall(r"```yaml\n(decision:.*?)```", p.read_text(encoding="utf-8"), re.DOTALL)
    serving[f"{parts[0]}-{parts[1]}"] = [str(s) for s in yaml.safe_load(block[-1])["serves"]]


def key(i):
    return i


order = list(H)
handed = []
for i in order:
    src, d = H[i]
    handed.append(dict(id=i, source=src, **d))
d8 = [dict(id=i, origin=o, what=w) for i, o, w in D8]
dep = yaml.safe_load(
    re.findall(
        r"```yaml\n(deployment:.*?)```",
        (PHYSICAL / "deployment.md").read_text(encoding="utf-8"),
        re.DOTALL,
    )[-1]
)["deployment"]["processes"]


def num(k):
    return int(k.split("-")[1])


phys = [dict(id=k, traces=serving[k]) for k in sorted(serving, key=num)]
phys += [dict(id=f"deployment:{p['id']}", traces=p["pd"]) for p in dep]

doc = yaml.safe_dump(
    {"trace": {"handed_on": handed, "d8_proposals": d8, "physical": phys}},
    sort_keys=False,
    width=100000,
    allow_unicode=True,
)


def esc(s):
    return str(s).replace("|", "\\|")


out = []
out.append("""# Trace: handed-on items and physical items (WP15-D7)

This file is generated by `spec/physical/trace.py` (`PYTHONPATH=spec uv run python -m physical.trace`; `--check` compares) and is never edited by hand.\n\nEvery item the logical level handed on has a disposition below, and every physical item (each decision record, each process of `deployment.md`) traces to a logical or handed-on item. `tests/physical/test_physical_trace.py` finds the handed-on items by scanning `boundaries.md` (section 7's rows, `P-1` to `P-4` and two named paragraphs, `K-5`, section 8's flagged list), `deployment.md` section 9's gaps and the decision records' `serves` lists, and checks each is here exactly once. The yaml block at the end is the source of truth; the tables repeat it.

Dispositions:

- `settled`: a decision record settles it; the record's `serves` includes the id.
- `settled-logical`: the logical record settled it and leaves the physical level nothing to add (boundaries.md says so).
- `carried`: not settled here; carried to a named later package, with the reason. `WP17` is the detailed design (the scope's D-8 proposes folding it into WP15; the carry then moves with it). `phase-4` is the core build.
- `proposed-revision`: the fix is a change to a logical, functional or mission record, proposed in D-8 (table A2); this package does not edit those records.

`component-map.md` (D-1) did not exist when this was written; table B traces the decision records and `deployment.md` only. A row of the map traces to its decision record, so the map's rows join table B when it lands.

## A. Handed-on items

| Id | Item | Disposition | Where | Reason |
|---|---|---|---|---|""")
for h in handed:
    where = h.get("pd") or h.get("to") or h.get("d8") or "boundaries.md"
    out.append(
        f"| `{h['id']}` | {esc(h['source'])} | {h['disposition']} | {where} | {esc(h['reason'])} |"
    )
out.append("""
### A2. Proposed revisions for D-8

| Id | Raised by | Proposal |
|---|---|---|""")
for d in d8:
    out.append(f"| `{d['id']}` | {', '.join(d['origin'])} | {esc(d['what'])} |")
out.append("""
## B. Physical items

Each traces to the logical items and handed-on ids its decision record serves; a deployment process traces to the records that host it.

| Item | Traces to |
|---|---|""")
for p in phys:
    out.append(f"| `{p['id']}` | {', '.join(str(x) for x in p['traces'])} |")
out.append("\n```yaml\n" + doc + "```\n")

TEXT = "\n".join(out)


def main(argv: Sequence[str] | None = None) -> int:
    """Write the trace, or with ``--check`` compare it with the file on disk."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the file on disk")
    args = parser.parse_args(argv)
    text = TEXT
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT.name} is stale: run without --check", file=sys.stderr)
            return 1
        return 0
    OUT.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
