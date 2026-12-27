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

# Entries the decisions' `serves` lists quote as free text. The key is a short alias; the text stays in `source_text`.
QUOTED = {
    "quoted-logical-5-1": "logical.md section 5.1",
    "quoted-mission-r12": "MISSION-2.md R-12",
    "quoted-wp15-deps": "WP15 scope",
    "quoted-mcp-image-p1": "mcp-image.md P1",
    "quoted-rs5-options": 'RS5 "Options for D-2 and D-4"',
    "quoted-wp15-d4-image": "WP15 scope D-4",
    "quoted-wp15-image-base": "the image's base",
}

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
    "C-6": (
        "boundaries.md section 4, C-6: a redeclaration takes effect only as a new version, and a past entry keeps its version",
        C(
            "WP17",
            "boundaries.md marks it custodian-owned, physical level, as K-5 (section 7's metric-version paragraph names them together); no PD realises it, so it travels with K-5: where versions are kept and published is one component design; test-design CT-CM-1 already states the check",
        ),
    ),
    "LR-17": (
        "requirements.md LR-17: an undeclared policy, metric or schema version is refused by the custodian, at the physical level",
        C(
            "WP17",
            "not settled-logical: the logical half (each envelope names the versions in force it was given) is tested, but the refusal is custodian-owned and listed for the physical level, and WP14d's ruling 5 lists it with K-5 and C-6; the refusal is K-5's design",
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
    "quoted-logical-5-1": (
        "architecture/logical.md section 5.1: core runtime dependencies",
        S("PD-8", "rdflib and pyshacl move to the extra `byoo[rdf]`"),
    ),
    "quoted-mission-r12": (
        "MISSION-2.md R-12: the dependency and line limits",
        S(
            "PD-8",
            "no core runtime dependency after the split; the line count is shown under both readings",
        ),
    ),
    "quoted-wp15-deps": (
        "WP15 scope, 'Agent's defaults': rdflib and pySHACL",
        S("PD-8", "as above"),
    ),
    "quoted-mcp-image-p1": (
        "trade-studies/mcp-image.md P1: the image's base",
        S("PD-9", "distroless Python on the locked venv, uid 65532"),
    ),
    "quoted-rs5-options": (
        "RS5, 'Options for D-2 and D-4'",
        S("PD-9", "the image options RS5 lists are scored in S9"),
    ),
    "quoted-wp15-d4-image": (
        "WP15 scope D-4: the image",
        S("PD-9", "the image definition is the surface's"),
    ),
    "quoted-wp15-image-base": (
        "WP15 scope, 'Agent's defaults': the image's base",
        S("PD-9", "as above"),
    ),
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
        "deployment.md gap 3: the command line's placement (a second writer on the roots, or stores of its own)",
        C(
            "WP17",
            "PD-4 and PD-5 allow one owning process per root and the inventory marks the placement `carried`; which reading holds is a design call, taken with gap 18",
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
        C(
            "WP17",
            "PD-1 names PD-5 as the owner of the lock's kind and PD-5 disclaims it and carries the kind to phase 4 (default an asyncio lock); the records agree it is undecided, and who decides is a design call",
        ),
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
        "deployment.md gap 12: no PD realises K-5 (policy versions published, fingerprinted, refused if undeclared)",
        C(
            "WP17",
            "K-5 is its own row, and C-6 and LR-17 travel with it; the clock source moved to gap 16",
        ),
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
    "gap-16": (
        "deployment.md gap 16: the clock source in a container",
        C(
            "phase-4",
            "as flag-7: the sensor's physical source is carried to phase 4 (deployment.md section 7); PD-4 and PD-5 use the bound clock's `instant()`",
        ),
    ),
    "gap-17": (
        "deployment.md gap 17: PID 1 and the init",
        C(
            "phase-4",
            "PD-9 asks for both an exec-form entrypoint as PID 1 and an init that reaps a job's children; the image's phase-4 unit reconciles them",
        ),
    ),
    "gap-18": (
        "deployment.md gap 18: the command line in a distroless image (a second entrypoint, a second image, or `docker exec`)",
        C(
            "WP17",
            "which start is used is a design call; `docker exec` is a second writer, so it is decided with gap 3; mission R-2 needs the command line to run each example from the image",
        ),
    ),
    "gap-19": (
        "deployment.md gap 19: two instances and the volumes (mission R-14)",
        C(
            "WP17",
            "the rule that instances never share a volume, and a check that enforces it, are a design call; PD-9 only says two instances are two containers",
        ),
    ),
    "gap-20": (
        "deployment.md gap 20: the surface's git store against the distroless final stage",
        C(
            "WP17",
            "whether `stores/git.py` stays is a design call needed before phase 4; PD-9's reopening says to re-run the spike if it does",
        ),
    ),
    "gap-21": (
        "deployment.md gap 21: keys, backup and restore of the two volumes",
        C(
            "WP17",
            "no record places keys or orders a restore against a log that is ahead of the held state (PD-5's divergence); a design call with gaps 10 and 14",
        ),
    ),
    "gap-22": (
        "deployment.md gap 22: schema upgrades and migrations of existing volumes",
        C(
            "WP17",
            "PD-5's `user_version` and PD-2's `byooschema` version the stores, and no record says who migrates an older volume; a design call",
        ),
    ),
    "gap-23": (
        "deployment.md gap 23: where the diagnostic log goes",
        C(
            "WP17",
            "PD-1 and PD-7 write the typed 401 and 503 to a diagnostic log no record defines; under `--read-only` with two volumes it needs a named home, a design call",
        ),
    ),
    "gap-24": (
        "deployment.md gap 24: restart and crash behaviour, and what `/healthz` reports",
        C(
            "WP17",
            "no record gives a restart policy, a health meaning or a shutdown beyond PD-4's `fsync` and PD-5's `synchronous=FULL`; a design call (the route itself is gap 7)",
        ),
    ),
    "gap-25": (
        "deployment.md gap 25: egress network and DNS",
        C(
            "phase-4",
            "as the world boundary's network placement, which deployment.md section 8 carries to phase 4; no PD fixes a network",
        ),
    ),
}

D8 = [
    (
        "d8-permit-clock-data",
        ["PD-10"],
        "clock-reading guards",
        "the permit gains its clock-reading guards' names and the values they read; the permit's hash and log entry change with it",
    ),
    (
        "d8-staleness-propositions",
        ["PD-10"],
        "Proposition",
        "spec 4.9 DEP-11 and Propositions 3 and 7a revised for the re-check at landing and the inform-only estimate outside the stale test; placement.md section 4 and P-1, P-2 struck",
    ),
    (
        "d8-issuer-in-who",
        ["PD-7", "PD-3"],
        "issuer",
        "the issuer becomes a first-class field of `Who`; today it rides in `Who.subject` as `<iss>#<sub>`",
    ),
    (
        "d8-missing-token-in-trail",
        ["PD-1", "PD-7"],
        "401",
        "an absent token over HTTP is a bare 401 outside the trail, a gap against C-B5.2 and C-P4.1",
    ),
    (
        "d8-count-script-exclusion",
        ["PD-6", "PD-7", "PD-8"],
        ["count-script", "count_core"],
        "`scripts/count_core.py` excludes the modules of an extra from the R-12 count (the chief engineer's call)",
    ),
    (
        "d8-listing-mode-flag",
        ["PD-6"],
        "listing-mode",
        "an explicit listing-mode flag through `listing._reading`, `binding.observe` and the flight filling, the alternative to the `apart` copy",
    ),
    ("d8-clock-volatile", ["PD-6"], "volatile", "`ClockSensor` gains a `volatile` attribute"),
    (
        "d8-k2-startup-guard-reading",
        ["PD-5"],
        "K-2",
        "K-2 is read as: no check reads a store; the startup guard comparing the log's `last_n()` with the held `n` is not a check",
    ),
    (
        "d8-jobs-release-hook",
        ["PD-5"],
        "release",
        "a `release(handle)` hook on `Jobs`, called for each expired job",
    ),
    (
        "d8-surface-package-name",
        ["PD-1"],
        "byoo-surface",
        "settle `byoo-surface` against the mission's 'No byoo-surface' (an amendment to MISSION-2.md or to PD-1 and PD-9)",
    ),
]

# What a decision's Traces cite as handed on but its yaml `serves` omits: kept in table B, and flagged.
EXTRA_TRACES = {
    "PD-5": [
        (
            "7.3-row-11",
            "PD-5's Traces cite `handed-on: 7.3-row-11 (held-state side)` but its serves yaml omits it; table B records the PD-5 side",
        )
    ],
}
# Map rows whose `logical` id their decision does not serve: the links the decision does serve (the adapters read
# and land a world's state, rows 10 and 11), where the map cites LB12, which PD-8 serves.
MAP_LINKS = {
    f"adapter_{n}": ["7.3-row-10", "7.3-row-11"]
    for n in ("flight", "sqlite", "sysml", "rdf", "mongo")
}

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
    extra = {"source_text": QUOTED[i]} if i in QUOTED else {}
    handed.append(dict(id=i, **extra, source=src, **d))
d8 = [dict(id=i, origin=o, subject=s, what=w) for i, o, s, w in D8]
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

# Table B also holds what the records leave out of a decision's `serves`, and every row of the component map.
FLAGGED = []
for entry in phys:
    for ident, why in EXTRA_TRACES.get(entry["id"], []):
        entry["traces"] = [*entry["traces"], ident]
        FLAGGED.append(dict(id=entry["id"], what=why))

ID_LIKE = re.compile(
    r"^(LR-\d+|7\.3-row-\d+|P-\d+|K-\d+|C-B\d+\.\d+|WP13-D\d+|LB\d+|CN-\d+|OB\d+)$"
)
map_text = (PHYSICAL / "component-map.md").read_text(encoding="utf-8")
map_rows = yaml.safe_load(re.findall(r"```yaml\n(component_map:.*?)```", map_text, re.DOTALL)[-1])[
    "component_map"
]["rows"]
for r in map_rows:
    entry = dict(id=f"map:{r['id']}", pd=r["pd"], logical=r["logical"], traces=[r["logical"]])
    if r["pd"] == "default":
        entry["default_ref"] = r["default_ref"]
    elif ID_LIKE.match(str(r["logical"])) and str(r["logical"]) not in serving[r["pd"]]:
        links = MAP_LINKS[r["id"]]
        entry["traces"] = links
        entry["note"] = (
            f"the map cites {r['logical']} under {r['pd']}, whose serves does not hold it; "
            f"the trace holds the links {r['pd']} serves: {', '.join(links)}"
        )
        FLAGGED.append(dict(id=entry["id"], what=entry["note"]))
    phys.append(entry)

doc = yaml.safe_dump(
    {"trace": {"handed_on": handed, "d8_proposals": d8, "physical": phys, "flagged": FLAGGED}},
    sort_keys=False,
    width=100000,
    allow_unicode=True,
)


def esc(s):
    return str(s).replace("|", "\\|")


out = []
out.append("""# Trace: handed-on items and physical items (WP15-D7)

This file is generated by `spec/physical/trace.py` (`PYTHONPATH=spec uv run python -m physical.trace`; `--check` compares) and is never edited by hand.\n\nEvery item the logical level handed on has a disposition below, and every physical item (each decision record, each process of `deployment.md`) traces to a logical or handed-on item. `tests/physical/test_physical_trace.py` finds the handed-on items by scanning `boundaries.md` (section 7's rows, `P-1` to `P-4` and two named paragraphs, the contracts it marks physical level (`C-6`, `K-5`), section 8's flagged list), `requirements.md` (a requirement that says "at the physical level"), WP14d's ruling on what goes to the physical level, `deployment.md` section 9's gaps and the decision records' `serves` lists, and checks each is here exactly once. The yaml block at the end is the source of truth; the tables repeat it.

Dispositions:

- `settled`: a decision record settles it; the record's `serves` includes the id.
- `settled-logical`: the logical record settled it and leaves the physical level nothing to add (boundaries.md says so).
- `carried`: not settled here; carried to a named later package, with the reason. `WP17` is the detailed design (the scope's D-8 proposes folding it into WP15; the carry then moves with it). `phase-4` is the core build.
- `proposed-revision`: the fix is a change to a logical, functional or mission record, proposed in D-8 (table A2); this package does not edit those records.

Table B also holds every row of `component-map.md` (D-1), as `map:<id>`: a row traces to the id its decision record serves, to a logical item (a block, store or type name) that exists, or, for a default row, to its paragraph. Where the map cites an id its record does not serve (the five adapters cite `LB12` under PD-6, whose `serves` holds rows 10 and 11), the trace holds the links the record does serve and the row is flagged. The yaml's `flagged` list is for the PM: records this package may not edit.

Entries whose id is an alias (`quoted-...`) are references the decisions' `serves` lists quote as free text, not ids of any record; `source_text` holds the text as quoted, and a reader should take it as a pointer to the document it names.

## A. Handed-on items

| Id | Item | Disposition | Where | Reason |
|---|---|---|---|---|""")
for h in handed:
    where = h.get("pd") or h.get("to") or h.get("d8") or "boundaries.md"
    out.append(
        f"| `{h['id']}` | {esc(h['source'])}{' (quoted as `' + h['source_text'] + '`)' if 'source_text' in h else ''} | {h['disposition']} | {where} | {esc(h['reason'])} |"
    )
out.append("""
### A2. Proposed revisions for D-8

| Id | Raised by | Subject | Proposal |
|---|---|---|---|""")
for d in d8:
    subject = d["subject"] if isinstance(d["subject"], str) else " or ".join(d["subject"])
    out.append(f"| `{d['id']}` | {', '.join(d['origin'])} | {esc(subject)} | {esc(d['what'])} |")
out.append("""
## B. Physical items

Each traces to the logical items and handed-on ids its decision record serves; a deployment process traces to the records that host it; a map row (`map:<id>`) traces to its `logical` item.

| Item | Traces to |
|---|---|""")
for p in phys:
    out.append(f"| `{p['id']}` | {', '.join(str(x) for x in p['traces'])} |")
out.append("""
### B2. Flagged for the PM

Records outside this package's blast zone (decision records, the map) that disagree with each other; the trace records the actual link and does not edit them.

| Item | What |
|---|---|""")
for f in FLAGGED:
    out.append(f"| {f['id']} | {esc(f['what'])} |")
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
