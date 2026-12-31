# ruff: noqa: C408
"""Generate ``notes/mission-2/physical/component-map.md`` (WP15-D1).

The rows, dependencies and prose live in this file; the figures come from the decisions' yaml. The record is never edited
by hand::

    PYTHONPATH=spec uv run --frozen python -m physical.component_map          # write it
    PYTHONPATH=spec uv run --frozen python -m physical.component_map --check  # compare it
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PHYSICAL = ROOT / "notes" / "mission-2" / "physical"
OUT = PHYSICAL / "component-map.md"


BOARD = "notes/mission-2/logical/board.md#4-consistency-with-the-tier"
ENGINE_WHY = (
    "The base's own computation (board.md section 2); no library implements a byoo block. "
    "No decision estimates its lines: they are the kept core or phase 4's rewrite, already in the 15,029 baseline"
)

rows = []


def row(id, logical, basis, kind, location, pd, **kw):
    r = {"id": id, "logical": logical, "basis": basis, "kind": kind, "location": location, "pd": pd}
    r.update(kw)
    rows.append(r)


def engine(id, logical, why_extra="", note=None):
    kw = dict(
        why_not_import=ENGINE_WHY,
        lines=0,
        default_ref=BOARD,
    )
    if note:
        kw["note"] = note
    row(id, logical, "block", "thin", "core", "default", **kw)


# ---- the twenty blocks ----
row(
    "b-request",
    "request",
    "block",
    "via",
    "adapter",
    "PD-1",
    realised_by=["adapter_seam"],
    note="The agent's credential and draft arrive as MCP tool calls (stdio, Streamable HTTP) or the command line",
)
row(
    "b-disturbance-input",
    "disturbance input",
    "block",
    "via",
    "core",
    "PD-6",
    realised_by=["adapter_contract"],
    note="byoo ships no source of outside change: the change signal of the systems of record is the adapter's `changed`; the emulated world of the tests and the examples is test support, not a component of byoo",
)
row(
    "b-receipt-input",
    "receipt input",
    "block",
    "via",
    "core",
    "PD-6",
    realised_by=["adapter_contract"],
    note="byoo ships no source of receipts: an actuator's receipt for an earlier actuation reaches the next resolution through the adapter's `receipts`; the emulated actuators of the tests are test support",
)
engine("b-intake", "intake")
row(
    "b-identify",
    "identify",
    "block",
    "via",
    "core",
    "PD-7",
    realised_by=["roles_slot_core", "s-authority-state", "authority_http_wrapper"],
    note="Contract and typed outcomes in the core; verifier supplied by the adopter (none shipped)",
)
row(
    "b-role-assignment",
    "role assignment",
    "block",
    "via",
    "core",
    "PD-7",
    realised_by=["roles_slot_core"],
)
row(
    "b-observation", "observation", "block", "via", "core", "PD-6", realised_by=["adapter_contract"]
)
row("b-role-check", "role check", "block", "via", "core", "PD-7", realised_by=["roles_slot_core"])
engine(
    "b-state-check",
    "state check",
    note="PD-10's permissible-decision data and actuation re-check are their own row (staleness_recheck)",
)
engine("b-measure-inputs", "measure inputs")
row(
    "b-oracle-calls",
    "oracle calls",
    "block",
    "via",
    "core",
    "PD-5",
    realised_by=["s-oracle-jobs"],
    note="The oracle itself is the adopter's (OB2); byoo's side is the hook, the ticket and the job table",
)
engine("b-metric-evaluation", "metric evaluation")
engine(
    "b-rule-check",
    "rule check",
    note="PD-10's compared and uncompared reads are in staleness_recheck",
)
engine("b-decide", "decide", note="PD-10 adds the permissible decision's clock data, counted in ")
row(
    "b-actuate",
    "actuate",
    "block",
    "via",
    "core",
    "PD-6",
    realised_by=["adapter_contract", "staleness_recheck"],
)
engine("b-advance", "advance")
engine("b-raise-events", "raise events")
engine("b-ledger-rules", "ledger rules")
row(
    "b-ledger-pipeline",
    "ledger pipeline",
    "block",
    "via",
    "core",
    "PD-4",
    realised_by=["s-ledger-stores"],
)
engine(
    "b-reply",
    "reply",
    note="The base's reply; the envelope that carries it to a caller is the adapter's (adapter_seam)",
)

# ---- listing evaluation, stores, the clock adapter ----
row(
    "l-listing-evaluation",
    "listing evaluation",
    "listing",
    "via",
    "adapter",
    "PD-1",
    realised_by=["adapter_seam"],
    note="Rows reach the caller as the catalogue and the envelope's `listing`; the rows' computation is the core's operations interface (LB13), which no decision estimates",
)
row(
    "s-ledger-stores",
    "ledger_stores",
    "store",
    "thin",
    "core",
    "PD-4",
    lines=265,
    why_not_import="Standard-library `os`, `json`, `hashlib`, `datetime` only; the rotating loggers have no case partition, append outcome or read, and no store library is in scope (S4: the mission's default, files by date and case)",
    reason="Partitioned JSON Lines files, the mission's default log store, kept by weighted maximum (4.18 against 3.97 for SQLite per date)",
    serves=[
        "ledger_stores",
        "K-2",
        "7.3-row-4",
        "7.3-row-7",
        "7.3-row-6",
        "log-partition",
    ],
    note="One adapter serves both stores; the 265 lines are counted once, here",
)
row(
    "s-held-state",
    "held_state",
    "store",
    "stdlib",
    "hookup",
    "PD-5",
    library="sqlite3 (standard library)",
    range="SQLite minimum 3.8.8",
    licence="public domain (SQLite); PSF (module)",
    reason="Conditional write is one SQL statement, which the stale test of actuate needs (S5: 4.35 against 4.20 and 3.40)",
    hookup_lines=120,
    why_not_import="The import is the standard library's; the lines are the shared helper (50, counted once, here), the version map and commit (25), the resolution lock, order and startup guard (30), the batched read (15)",
    dependency=["sqlite3"],
    serves=["held_state", "LR-13", "K-4", "P-4", "7.3-row-6", "7.3-row-11"],
    note="The SQLite hookup of the held state, outside the base: the base ships an in-memory default (no estimate in PD-5) and the hookup is no pip extra, as `sqlite3` is standard library",
)
row(
    "s-world-state",
    "world_state",
    "store",
    "via",
    "core",
    "PD-6",
    realised_by=["adapter_contract"],
    note="byoo carries no copy of the state of the systems of record; only observation and actuate dereference the handle",
)
row(
    "s-authority-state",
    "authority_state",
    "store",
    "thin",
    "core",
    "PD-7",
    lines=50,
    why_not_import="A read-only file of verified claim sets keyed by the digest of the credential, for tests and local use; no authority library is in scope and the SDK ships no verifier",
    reason="The file stand-in; an assertion, not an authentication",
    serves=["authority_state", "identify.credential", "identify.actor", "identify.verdict"],
    note="PD-7 gives the stand-in as about 50 of its 100 core lines; the other 50 are roles_slot_core",
)
row(
    "s-oracle-jobs",
    "oracle_jobs",
    "store",
    "stdlib",
    "hookup",
    "PD-5",
    library="sqlite3 (standard library)",
    range="SQLite minimum 3.8.8",
    licence="public domain (SQLite); PSF (module)",
    reason="A separate `jobs.db`: the oracle's data has its own lifecycle (S5)",
    hookup_lines=35,
    why_not_import="The import is the standard library's; the lines are the jobs table, ticket issue, lookup, expiry and purge",
    dependency=["sqlite3"],
    serves=["oracle_jobs"],
    note="The SQLite hookup of the oracle jobs, outside the base, with the held state's hookup (the helper is counted once, there)",
)
row(
    "f-clock-sensor",
    "clock sensor",
    "adapter",
    "via",
    "core",
    "PD-6",
    realised_by=["adapter_contract", "staleness_recheck"],
    note="An adapter bound through observation: a `ClockSensor` is one more sensor, which `bind` gives an entry (PD-6), and the actuation re-read (PD-10)",
)

# ---- FA-1's additions ----
row(
    "a-w54",
    "W-54",
    "fa1",
    "via",
    "adapter",
    "PD-1",
    realised_by=["adapter_seam"],
    note="`metric evaluation.processed` to `reply.processed`: the envelope's `processed`",
)
row(
    "a-w55",
    "W-55",
    "fa1",
    "thin",
    "core",
    "default",
    lines=0,
    why_not_import="An engine wire inside the core, crossing no boundary; no library applies",
    default_ref="notes/mission-2/logical/FA-1.md#4-new-wires-types-and-declarations",
    note="The record reaches the stores only as persisted events (ledger_stores)",
)
row(
    "a-cl5",
    "CL-5",
    "fa1",
    "via",
    "adapter",
    "PD-1",
    realised_by=["adapter_seam"],
    note="`listing evaluation.listing` to `reply.listing`: the envelope's `listing`",
)
row(
    "a-w25-w26",
    "W-25, W-26 (existing)",
    "fa1",
    "thin",
    "core",
    "default",
    lines=0,
    why_not_import="Engine wires inside the core; present with an execute even where C-K3 and C-K4 are null",
    default_ref="notes/mission-2/logical/FA-1.md#4-new-wires-types-and-declarations",
)
row("a-processed", "Processed", "fa1", "via", "core", "PD-2", realised_by=["wire_codec"])
row("a-listing", "Listing", "fa1", "via", "core", "PD-2", realised_by=["wire_codec"])
row(
    "a-measureinputs",
    "MeasureInputs, widened",
    "fa1",
    "via",
    "core",
    "PD-2",
    realised_by=["wire_codec"],
)
row("a-measures", "Measures, widened", "fa1", "via", "core", "PD-2", realised_by=["wire_codec"])
row(
    "a-listing-rows",
    "Listing's rows, widened",
    "fa1",
    "via",
    "core",
    "PD-2",
    realised_by=["wire_codec"],
)
row(
    "a-result",
    "Result, widened",
    "fa1",
    "via",
    "core",
    "PD-2",
    realised_by=["wire_codec", "adapter_seam"],
)
row(
    "a-rel",
    "$\\mathrm{Rel}_a$",
    "fa1",
    "via",
    "core",
    "PD-3",
    realised_by=["canonical_hash"],
    note="A declaration of the rules; part of the data fingerprinted by PD-3's tagged tree",
)
row(
    "a-action-kind",
    "each action's kind",
    "fa1",
    "via",
    "core",
    "PD-3",
    realised_by=["canonical_hash"],
)
row(
    "a-execute-hooks",
    "each execute's hooks",
    "fa1",
    "via",
    "core",
    "PD-3",
    realised_by=["canonical_hash"],
    note="The hooks' callables are fingerprinted as `ref` tags; the hosted oracle is the adopter's",
)

# ---- physical items with no board id: they trace to a requirement or a handed-on item ----
row(
    "adapter_seam",
    "LR-7",
    "cross",
    "import",
    "adapter",
    "PD-1",
    library="mcp",
    range=">=2.4.1,<3",
    licence="MIT",
    reason="2.x speaks the current stateless revision and is the actively released line; 1.x is in maintenance (S1: 3.90 against 2.75 and 2.40)",
    why_not_import="The SDK serves a tool list, but not byoo's catalogue from declarations, the envelope or the outcome mapping; one seam file holds every `mcp` import",
    adapter_lines=550,
    dependency=["mcp", "starlette", "uvicorn"],
    serves=[
        "LR-7",
        "LR-8",
        "LR-23",
        "LR-26",
        "LR-30",
        "LR-33",
        "7.3-row-9",
        "7.3-row-14",
        "WP13-D4",
        "7.3-row-8",
        "P-4",
    ],
    note="The MCP seam, the envelope and the verifier hook, in `byoo-surface`; the command line is a separate adapter that imports no `mcp`",
)
row(
    "wire_codec",
    "LR-2",
    "cross",
    "thin",
    "core",
    "PD-2",
    lines=130,
    why_not_import="msgspec and pydantic would each be a new core dependency and still need the tagged layer (about half the code); the standard library's `json` is the import",
    reason="The logical dataclasses are the data standard; JSON, UTF-8, one value per message and per store line",
    serves=["7.3-row-9", "7.3-row-5", "7.3-row-8", "LR-2", "LR-25"],
)
row(
    "wire_schema_builder",
    "LR-25",
    "cross",
    "import",
    "adapter",
    "PD-2",
    library="pydantic",
    range="as locked with mcp (2.x); not a byoo pin",
    licence="MIT (the package's own metadata, not re-verified here)",
    reason="`TypeAdapter` derives the envelope's one schema from the same dataclasses; pydantic is present with the SDK anyway",
    why_not_import="The lines are the schema builder around `TypeAdapter`; the codec itself is wire_codec",
    note="The adapter imports pydantic directly but declares it only as transitive via mcp (deliberately, since the SDK pins it); whether the adapter's pyproject should declare it is a call for the adapter package, flagged and not made here",
    dependency=["pydantic"],
    adapter_lines=15,
    serves=["LR-25"],
)
row(
    "canonical_hash",
    "7.3-row-5",
    "cross",
    "thin",
    "core",
    "PD-3",
    lines=55,
    why_not_import="`rfc8785` is pure Python and could be imported, but it would be one new core runtime dependency (after PD-8 the core has none; the R-12 limit is two); the saving is about 45 lines against a new core dependency, a minimal-dependencies call (PD-3); `hashlib` is the import for the digest",
    reason="SHA-256 over a JCS-style serialisation of the tagged tree under the domain tag `byoo.entry/1`",
    serves=["7.3-row-5"],
)
row(
    "hash_oracle_test",
    "7.3-row-5",
    "cross",
    "import",
    "test",
    "PD-3",
    library="rfc8785",
    range="0.1.4",
    licence="Apache-2.0 (per its README)",
    reason="An oracle for the serialiser's tests, not a dependency of the core",
    dependency=["rfc8785"],
)
row(
    "adapter_contract",
    "LB12",
    "cross",
    "thin",
    "core",
    "PD-6",
    lines=330,
    why_not_import="No library supplies what stays an adapter's beyond the contract: the claims, name and key map, `sense` and `news`, `actuate` (the stale test by token, the refused and unreachable move results, the `world` it hands back), the clock exclusion in that stale test, and its own optional `apart()`; the kit's copying cannot be reused (S6). `bind` supplies `observation`'s body and the clock sensor's entry, so the adapter keeps neither. The 330 stands as PD-6 states it (estimate not revisited by the carve); the closing plan folds into the one `bind` the separate path for real systems of record that the first estimate had, and this record subtracts nothing",
    reason="The adapter contract and the sensor and actuator fillings (sense, actuate) that an adapter binds by the one `bind`, under `byoo.adapters`; estimate not revisited by the carve",
    serves=["P-3", "7.3-row-10", "7.3-row-11", "WP13-D4"],
)
row(
    "adapter_sqlite",
    "LB12",
    "cross",
    "stdlib",
    "hookup",
    "PD-6",
    library="sqlite3 (standard library)",
    range="SQLite minimum 3.8.8",
    licence="public domain (SQLite); PSF (module)",
    reason="The world adapter for the SQLite file of a system of record's owner; two connections, the reader `mode=ro`",
    hookup_lines=100,
    why_not_import="The import is the standard library's; the lines are the token and refusal contract; the 50-line helper is counted once in PD-5 (s-held-state)",
    dependency=["sqlite3"],
    note="A concrete hookup outside the base, bound by the one `bind`; no pip extra (`sqlite3` is standard library)",
)
row(
    "adapter_sysml",
    "LB12",
    "cross",
    "stdlib",
    "hookup",
    "PD-6",
    library="urllib.request, json (standard library)",
    range="API version 1.0",
    licence="spec: OMG Systems Modeling API 1.0; code: standard library, PSF",
    reason="A client over the standard library against the OMG API's OpenAPI (S6 sub-study)",
    hookup_lines=400,
    why_not_import="No maintained Python client for the OMG API with users beyond its author: flexo-sysml, sysml2kit, mbse4u-sysmlv2-helpers and the reference client were declined (PD-6, RS1)",
    note="A concrete hookup outside the base, bound by the one `bind`; no pip extra (standard library only)",
)
row(
    "adapter_rdf",
    "LB12",
    "cross",
    "import",
    "extra:rdf",
    "PD-6",
    library="rdflib",
    range=">=7.6,<8",
    licence="BSD-3-Clause",
    reason="The RDF world adapter: token by canonical description digest, whole-document write",
    why_not_import="rdflib is the import; the lines are the token and refusal contract around it",
    extra_lines=170,
    dependency=["rdflib"],
)
row(
    "adapter_mongo",
    "LB12",
    "cross",
    "import",
    "extra:mongo",
    "PD-6",
    library="pymongo",
    range=">=4.20,<5",
    licence="Apache-2.0",
    reason="The MongoDB world adapter: version-field filter on write, change stream where a replica set exists",
    why_not_import="pymongo is the import; the lines are the token and refusal contract around it",
    extra_lines=120,
    dependency=["pymongo", "dnspython"],
)
row(
    "roles_slot_core",
    "LR-9",
    "cross",
    "thin",
    "core",
    "PD-7",
    lines=50,
    why_not_import="The role check is a set lookup (a pure function, LR-9); pycasbin would add a second policy format and two dependencies (S7a: direct 450, pycasbin 305)",
    reason="The role check and mapping, the identify contract and glue, in the core",
    serves=["LR-9", "LR-10", "LR-16", "K-3", "C-B4.6", "WP13-D3"],
    note="The remaining 50 of PD-7's 100 core lines",
)
row(
    "authority_http_wrapper",
    "LR-16",
    "cross",
    "thin",
    "adapter",
    "PD-7",
    adapter_lines=80,
    why_not_import="The SDK's `TokenVerifier` is only a protocol and stock middleware answers only 401; the adapter needs its own `BearerAuthBackend` subclass and an `on_error` for 503",
    reason="HTTP path of identify: 401 not verified, 503 authority unreachable (ruling R-J)",
    dependency=["mcp", "starlette"],
)
row(
    "core_import_split",
    "LB12",
    "cross",
    "thin",
    "core",
    "PD-8",
    lines=65,
    why_not_import="This is the split of byoo's own code: the three loader imports, `judge.py` and the four `__init__` files; no import does it",
    reason="Neither rdflib nor pyshacl is a core runtime dependency (S8: `move_both` 4.70)",
    serves=["LB12", "LB3", "CN-34", "logical.md section 5.1", "MISSION-2.md R-12", "WP15 scope"],
)
row(
    "rdf_representation",
    "CN-34",
    "cross",
    "thin",
    "extra:rdf",
    "PD-8",
    extra_lines=1045,
    moved=True,
    why_not_import="Moved, not new: the loader, conformance runner, locality, Turtle view and `RegionJudge` leave the core for `byoo[rdf]` (1,025 lines in six files, less the 110 model lines that stay, plus the 130-line `RegionJudge`)",
    reason="The RDF representation under the extra; the core calls `conform` only through the domain contract",
    dependency=["rdflib", "pyshacl"],
)
row(
    "image_definition",
    "OB5",
    "cross",
    "thin",
    "image",
    "PD-9",
    lines=0,
    why_not_import="A container file of about 40 lines under `deploy/`, not Python and not counted; no import exists for it",
    reason="Distroless final stage from a slim Python builder, one process per deployment (S9: 4.25 against 4.05 and 3.45)",
    dependency=["uv"],
    serves=[
        "OB5",
        "mcp-image.md P1",
        'RS5 "Options for D-2 and D-4"',
        "WP15 scope D-4",
        "the image's base",
    ],
)
row(
    "staleness_recheck",
    "LR-42",
    "cross",
    "thin",
    "core",
    "PD-10",
    lines=65,
    why_not_import="The stale test, the conditions and the permissible decision are byoo's own and the clock is the rig's sensor; nothing to import",
    reason="The permissible decision's data for clock-reading guards, the re-check at actuation, and the compared/uncompared split of reads",
    serves=["LR-42", "LR-43", "P-1", "P-2"],
)

deps = [
    dict(
        name="mcp",
        range=">=2.4.1,<3",
        licence="MIT",
        scope="adapter",
        status="added",
        pd="PD-1",
        also_pd=["PD-7"],
        note="moves from `>=1.30,<2` in packages/byoo-surface; not in the core",
    ),
    dict(
        name="starlette",
        range="transitive of mcp",
        licence="BSD-3-Clause (package metadata, not re-verified here)",
        scope="adapter",
        status="transitive",
        pd="PD-1",
        also_pd=["PD-7"],
    ),
    dict(
        name="uvicorn",
        range="transitive of mcp",
        licence="BSD-3-Clause (package metadata, not re-verified here)",
        scope="adapter",
        status="transitive",
        pd="PD-1",
    ),
    dict(
        name="pydantic",
        range="transitive of mcp",
        licence="MIT (package metadata, not re-verified here)",
        scope="adapter",
        status="transitive",
        pd="PD-2",
    ),
    dict(
        name="rdflib",
        range=">=7.6,<8",
        licence="BSD-3-Clause",
        scope="extra:rdf",
        status="moved",
        pd="PD-8",
        also_pd=["PD-6"],
        note="leaves [project].dependencies",
    ),
    dict(
        name="pyshacl",
        range=">=0.40.2,<0.41",
        licence="Apache-2.0",
        scope="extra:rdf",
        status="moved",
        pd="PD-8",
        note="leaves [project].dependencies; pulls owlrl and rdflib[html]",
    ),
    dict(
        name="pymongo",
        range=">=4.20,<5",
        licence="Apache-2.0",
        scope="extra:mongo",
        status="added",
        pd="PD-6",
    ),
    dict(
        name="dnspython",
        range=">=2.7,<3",
        licence="ISC",
        scope="extra:mongo",
        status="added",
        pd="PD-6",
    ),
    dict(
        name="sqlite3",
        range="SQLite minimum 3.8.8",
        licence="public domain (SQLite)",
        scope="stdlib",
        status="stdlib",
        pd="PD-5",
        also_pd=["PD-6"],
    ),
    dict(
        name="rfc8785",
        range="0.1.4",
        licence="Apache-2.0 (per its README)",
        scope="test",
        status="test",
        pd="PD-3",
    ),
    dict(
        name="uv",
        range="0.14.0",
        licence="MIT or Apache-2.0",
        scope="build",
        status="added",
        pd="PD-9",
        note="build-time only, in the builder stage",
    ),
]

decisions = {
    p.name.split("-", 2)[0] + "-" + p.name.split("-", 2)[1]: yaml.safe_load(
        __import__("re").findall(r"```yaml\n(decision:.*?)```", p.read_text(), __import__("re").S)[
            -1
        ]
    )
    for p in (PHYSICAL / "decisions").glob("PD-*.md")
}
core = sum(y["thin_code_lines"] for y in decisions.values())
hookups = sum(y.get("hookup_lines", 0) for y in decisions.values())
adapter = sum(y.get("adapter_lines", 0) for y in decisions.values())
extra = sum(y.get("extra_lines", 0) for y in decisions.values())
moved = sum(r.get("extra_lines", 0) for r in rows if r.get("moved"))
new_extra = extra - moved
BASE, LIM = 15029, 14998
counted = BASE + core + hookups + new_extra
excluded = BASE - moved + core + hookups
arith = dict(
    baseline_lines=BASE,
    limit_lines=LIM,
    baseline_over_limit=BASE - LIM,
    core_lines_added=core,
    hookup_lines=hookups,
    adapter_lines=adapter,
    extra_lines_new=new_extra,
    extra_lines_moved=moved,
    extras_counted_total=counted,
    extras_excluded_total=excluded,
    extras_counted_over_limit=counted - LIM,
    extras_excluded_over_limit=excluded - LIM,
)
loc = Counter(r["location"] for r in rows)
kinds = Counter(r["kind"] for r in rows)
f = lambda n: f"{n:,}"

# ---- R-12 net size: what the first mission's modules the records replace would take away (WP15-Ua) ----
REPLACES = Path(__file__).with_name("replaces.yaml")
_rep = yaml.safe_load(REPLACES.read_text(encoding="utf-8"))
replaces = _rep["replaces"]
kept_unreplaced = _rep["kept_unreplaced"]
COUNTED_CERTAINTIES = dict(
    firm=("firm only", {"firm"}),
    firm_plus_likely=("firm and likely", {"firm", "likely"}),
    all=("all (firm, likely and possible)", {"firm", "likely", "possible"}),
)
GAP = lambda n: f"+{n:,}" if n > 0 else f"\u2212{-n:,}" if n < 0 else "0"


def removed_by(certainties):
    """Lines of replaced modules whose certainty is among ``certainties``; a moved module's lines are moved, not removed."""
    return sum(
        m["lines"]
        for e in replaces
        if "moved" not in e
        for m in e["modules"]
        if m["certainty"] in certainties
    )


net_figures = []
for certainty_counted, (_, certainties) in COUNTED_CERTAINTIES.items():
    rem = removed_by(certainties)
    for reading, total in (
        ("extras_counted", BASE + core + hookups + new_extra - rem),
        ("extras_excluded", BASE - moved + core + hookups - rem),
    ):
        net_figures.append(
            dict(
                reading=reading,
                certainty_counted=certainty_counted,
                removed=rem,
                total=total,
                gap_to_limit=total - LIM,
            )
        )
net_size = dict(
    removed_by_certainty={t: removed_by({t}) for t in ("firm", "likely", "possible")},
    figures=net_figures,
)

order = [
    "id",
    "logical",
    "basis",
    "kind",
    "library",
    "range",
    "licence",
    "reason",
    "why_not_import",
    "lines",
    "adapter_lines",
    "extra_lines",
    "hookup_lines",
    "moved",
    "location",
    "pd",
    "default_ref",
    "realised_by",
    "dependency",
    "serves",
    "note",
]
rows_y = [{k: r[k] for k in order if k in r} for r in rows]
y = yaml.safe_dump(
    {
        "component_map": {
            "rows": rows_y,
            "dependencies": deps,
            "arithmetic": arith,
            "counts_by_location": dict(loc),
            "net_size": net_size,
            "replaces": replaces,
            "kept_unreplaced": kept_unreplaced,
        }
    },
    sort_keys=False,
    width=110,
    allow_unicode=True,
)


def _n(r):
    """The estimated lines a row carries, whichever field holds them."""
    return (
        r.get("lines", 0)
        or r.get("hookup_lines", 0)
        or r.get("adapter_lines", 0)
        or r.get("extra_lines", 0)
    )


def realisation(r):
    if r["kind"] == "via":
        return "via " + ", ".join(f"`{x}`" for x in r["realised_by"])
    if r["kind"] in ("import", "stdlib"):
        s = f"{'import' if r['kind'] == 'import' else 'stdlib'} `{r['library']}` {r['range']}, {r['licence']}"
        n = _n(r)
        return s + (f"; wrapper {n} lines" if n else "")
    n = _n(r)
    if r.get("moved"):
        return f"thin code, moved {n} lines"
    if n:
        return f"thin code, {n} lines"
    if r["pd"] == "default":
        return "thin code, not estimated (kept core)"
    return "thin code, 0 counted lines"


def where(r):
    return r["location"]


def rec(r):
    return (
        r["pd"]
        if r["pd"] != "default"
        else "default (board.md 4)"
        if r["basis"] == "block"
        else "default (FA-1.md 4)"
    )


def replaced(r):
    """The first-mission modules a row replaces, with lines and certainty; empty for a row with no entry."""
    e = next((e for e in replaces if e["component"] == r["id"]), None)
    if e is None:
        return ""
    if not e["modules"]:
        return "none"
    cell = "; ".join(f"`{m['path']}` {m['lines']} ({m['certainty']})" for m in e["modules"])
    if "moved" in e:
        cell += f"; moved to the extra, not removed ({f(e['moved'])} lines)"
    return cell


tbl = "| Id | Logical item | Realisation | Where | Record | Replaces |\n|---|---|---|---|---|---|\n"
for r in rows:
    tbl += f"| `{r['id']}` | {r['logical'].replace('|', '/')} | {realisation(r)} | {where(r)} | {rec(r)} | {replaced(r)} |\n"

net_rows = ""
for n in net_figures:
    label = COUNTED_CERTAINTIES[n["certainty_counted"]][0]
    rd = "Extras counted" if n["reading"] == "extras_counted" else "Extras excluded"
    arith_n = (
        f"{f(BASE)} + {f(core)} + {f(hookups)} + {f(new_extra)} - {f(n['removed'])}"
        if n["reading"] == "extras_counted"
        else f"{f(BASE)} + {f(core)} + {f(hookups)} - {f(moved)} - {f(n['removed'])}"
    )
    verdict = "meets" if n["gap_to_limit"] <= 0 else "over"
    net_rows += (
        f"| {rd} | {label} | {arith_n} | {f(n['total'])} | {GAP(n['gap_to_limit'])} | {verdict} |\n"
    )
n_met = sum(1 for n in net_figures if n["gap_to_limit"] <= 0)
not_met = [
    f"{'extras counted' if n['reading'] == 'extras_counted' else 'extras excluded'}, {COUNTED_CERTAINTIES[n['certainty_counted']][0]} ({GAP(n['gap_to_limit'])})"
    for n in net_figures
    if n["gap_to_limit"] > 0
]
met = [
    f"{'extras counted' if n['reading'] == 'extras_counted' else 'extras excluded'}, {COUNTED_CERTAINTIES[n['certainty_counted']][0]} ({GAP(n['gap_to_limit'])})"
    for n in net_figures
    if n["gap_to_limit"] <= 0
]
firm_c = next(
    n for n in net_figures if n["certainty_counted"] == "firm" and n["reading"] == "extras_counted"
)
firm_x = next(
    n for n in net_figures if n["certainty_counted"] == "firm" and n["reading"] == "extras_excluded"
)
firm_sentence = (
    f"**On the firm basis the net is over the limit in both readings** (firm only: {GAP(firm_c['gap_to_limit'])} lines extras counted, {GAP(firm_x['gap_to_limit'])} extras excluded). "
    "Any reading that meets the limit does so only by counting possible removals."
    if firm_c["gap_to_limit"] > 0 and firm_x["gap_to_limit"] > 0
    else "On the firm basis the net meets the limit in at least one reading."
)
n_met_on_possible = sum(
    1 for n in net_figures if n["gap_to_limit"] <= 0 and n["certainty_counted"] == "all"
)
claimed_lines = sum(m["lines"] for e in replaces for m in e["modules"])
kept_lines = sum(k["lines"] for k in kept_unreplaced)
removed_cert = net_size["removed_by_certainty"]
audit_removed = [k for k in kept_unreplaced if k["audit_verdict"] == "removed"]
candidates = sorted(
    [
        (m["lines"], m["path"], "possible")
        for e in replaces
        for m in e["modules"]
        if m["certainty"] == "possible"
    ]
    + [
        (
            k["lines"],
            k["path"],
            f"unreplaced, audit: {k['audit_verdict']}"
            + (
                "; unquantified (a partial removal no record sizes, counted as 0)"
                if k.get("unquantified")
                else ""
            ),
        )
        for k in kept_unreplaced
    ],
    reverse=True,
)[:10]
cand_rows = "".join(f"| `{p}` | {f(n)} | {why} |\n" for n, p, why in candidates)

n_core_rows = sum(1 for r in rows if r.get("lines"))
n_hookup_rows = sum(1 for r in rows if r.get("hookup_lines"))
doc = f"""# Component map (WP15-D1)

This file is generated by `spec/physical/component_map.py` (`PYTHONPATH=spec uv run python -m physical.component_map`; `--check` compares) and is never edited by hand; its test is `tests/physical/test_physical_generators.py`.\n\nEvery physical item of byoo's core, adapter and extras, derived from the logical records and the decision records PD-1 to PD-10. Nothing here is decided: each figure is taken from a decision's yaml or prose, and a row without a record is a finding. The test `tests/physical/test_physical_component_map.py` checks this file against `notes/mission-2/logical/board.md`, `boundaries.md` section 6, `FA-1.md` section 4, the decisions' yaml and `pyproject.toml` (requirements R-1, R-2, R-3, R-6).

## 1. How to read it

- **One row per logical component.** The twenty blocks of the board, `listing evaluation`, the five stores, the clock sensor adapter, and the thirteen items of FA-1's additions list (basis `block`, `listing`, `store`, `adapter`, `fa1`). Each appears once.
- **Cross rows** (basis `cross`) are the physical items that realise several logical items or none of the board's ids: the MCP seam, the codec, the hash, the adapters, the roles-slot core and the rest. They trace to a requirement (`LR-n`), a handed-on item (`7.3-row-n`, `P-n`, `WP13-Dn`) or a logical block (`LB`, `OB`, `CN`). Lines are counted on the cross row that holds the code; the logical rows it serves say `via` and count none, so no estimate is counted twice.
- **Kinds.** `import` (a library from outside the standard library), `stdlib` (the standard library's module, with wrapper lines), `thin` (byoo's own code, with why no import does the job), `via` (realised by the rows it names).
- **Where.** `core` is the base's own code, `.py` under `src/byoo`; `hookup` is a concrete hookup outside the base that is not a pip extra (the SQLite and SysML adapters and the SQLite held state and job stores: standard library only, `.py` under `src/byoo/adapters` and `src/byoo/stores`, each bound by the one `bind`; the ruling of 28 Dec 2026); `adapter` is the MCP and command-line adapter, `packages/byoo-surface` (PD-1); `extra:rdf` and `extra:mongo` are the pip extras of the one `byoo` distribution (PD-6, PD-8; `extra:` always means a pip extra); `test` is a test group; `image` is the container file (PD-9).
- **Record.** The decision, or `default` with its paragraph. A default row is a block whose code no decision estimates: its lines are the kept core or phase 4's rewrite, inside the baseline.
- **Lines** are estimated code lines (ruling R-O), not measured, and are exactly the decisions' yaml figures: `thin_code_lines` (core), `hookup_lines` (hookups), `adapter_lines`, `extra_lines`.

## 2. The map

{tbl}
The machine-readable table, with each row's library, range, licence, reason and `why_not_import`, is in section 6.

## 3. Summary

**Rows.** {len(rows)} in all, by location: {", ".join(f"{k} {v}" for k, v in sorted(loc.items()))}. By kind: {", ".join(f"{k} {v}" for k, v in sorted(kinds.items()))}. Rows carrying core lines: {n_core_rows}.

**Core runtime dependencies: none.** After PD-8 the core's `[project].dependencies` is empty (it is `rdflib` and `pyshacl` today, both moved to the extra `rdf`). The extras are `rdf` (`rdflib>=7.6,<8`, `pyshacl>=0.40.2,<0.41`) and `mongo` (`pymongo>=4.20,<5`, `dnspython>=2.7,<3`). The adapter package imports `mcp>=2.4.1,<3` (with `starlette`, `uvicorn` and `pydantic` in its tree). `rfc8785` 0.1.4 is a test-group oracle and `uv` 0.14.0 a build-time tool. `sqlite3` is the standard library. No decision adds a core runtime dependency, so mission R-12's allowance for the MCP SDK in the core goes unused.

**R-12, stated once, per rulings R-O and R-K.** The baseline is the first mission's engine, read at `b19acf7a` (the last state of that engine, before the pruning deleted it), counted by `scripts/count_core.py` at {f(BASE)} lines; the limit is mission R-12's {f(LIM)} lines in `src/byoo` at `5dc1b1a0`. The script counts every `.py` under `src/byoo` (the base, the hookups' modules and the extras' modules alike). All figures are estimated code lines, except the baseline, which is measured. MISSION-3.md R-12 says the core imports no library of a representation, an adapter or a standard tool, so the four hookup rows are not core here (the ACE's call of 28 Dec 2026): the core, the hookups and the extras are shown apart. What the count script counts toward R-12 is the chief engineer's open item; this record states what the script counts and does not rule.

The first mission's engine is already over the limit before any decision adds a line: it counts {f(BASE)} lines against a limit of {f(LIM)}, {BASE - LIM} over. The decisions' lines are then added on top of a limit that is already passed, and the new estimate sums over it in both readings below. This is not hidden anywhere: PD-4, PD-5, PD-6, PD-7 and PD-10 each say it of their own additions.

| Quantity | Lines |
|---|---|
| Baseline: the first mission's engine at `b19acf7a` (`scripts/count_core.py`) | {f(BASE)} |
| Limit (mission R-12) | {f(LIM)} |
| Baseline over the limit | {BASE - LIM} |
| Core lines added by the decisions (sum of yaml `thin_code_lines`) | {f(core)} |
| Hookup lines, outside the base (sum of yaml `hookup_lines`: the SQLite and SysML adapters 500, PD-6; the SQLite held state and job stores 155, PD-5) | {f(hookups)} |
| New extra lines: RDF adapter 170 and MongoDB adapter 120 (PD-6) | {f(new_extra)} |
| Moved lines, core to the extra `rdf` (PD-8) | {f(moved)} |
| Adapter lines, outside the count (`adapter_lines`: PD-1 550, PD-2 15, PD-7 80) | {f(adapter)} |

Each part against the limit, apart (the estimates as the decisions state them; each part alone is below the limit, and the next table adds them to a baseline that has already passed it):

| Part | Lines | Against {f(LIM)} |
|---|---|---|
| Core: the base's own rows, {n_core_rows} of them (PD-2, PD-3, PD-4, PD-6's {f(next(r["lines"] for r in rows if r["id"] == "adapter_contract"))} for the contract and its fillings, PD-7, PD-8's {f(next(r["lines"] for r in rows if r["id"] == "core_import_split"))}, PD-10) | {f(core)} | below {f(LIM)} |
| Hookups: {n_hookup_rows} rows outside the base, no pip extra | {f(hookups)} | below {f(LIM)} |
| Extras: the new RDF and MongoDB adapters (PD-6), pip extras | {f(new_extra)} | below {f(LIM)} |
| Extras: the lines moved to `rdf` (PD-8), pip extra | {f(moved)} | below {f(LIM)} |

| Reading | Calculation | Total | Over {f(LIM)} |
|---|---|---|---|
| Extras counted (today's script; the moved lines stay in `src/byoo`) | {f(BASE)} + {f(core)} + {f(hookups)} + {f(new_extra)} | {f(counted)} | {f(counted - LIM)} |
| Extras excluded (a count-script rule: a proposed revision for D-8, the chief engineer's call, not assumed) | {f(BASE)} - {f(moved)} + {f(core)} + {f(hookups)} | {f(excluded)} | {f(excluded - LIM)} |

Both readings carry the hookups' {f(hookups)} as a stated term, because PD-5 and PD-6 count their lines on top of the baseline and their modules sit under `src/byoo`, which the script counts; the totals are the same as before the hookups were shown apart.

In neither reading does the total meet the limit. The core rows' estimates on their own sum to {f(core)} and the hookups' to {f(hookups)}, each below {f(LIM)} (R-3 read alone), but they are additions to a baseline that has already passed it; the figure that bears on R-12 is the total. Closing the gap is carried to D-8 as the chief engineer's call: a count rule, a net reduction in phase 4, or a change of the limit. This record does not resolve it.

**The estimates stand as stated.** Beside each of the four estimates that the closing plan (`work-packages/MISSION-2-closing-plan.md`) revises is what the plan folds or removes; none of it is subtracted above and no new figure is derived from it. Each is an estimate not revisited by the carve:

- PD-6's 330 for the adapter contract and its sensor and actuator fillings (core): the closing plan folds into the one `bind` the separate path for real systems of record that the first estimate had; the 330 is counted as stated.
- PD-8's 65 for the lazy-import split (core): the split goes once RDF leaves the core, since a base built from the logical specification has no module that imports `rdflib` or `pyshacl` to split.
- The SQLite and SysML adapters, 500 (PD-6, hookups): concrete hookups outside the base, not parts of the core, counted as stated.
- PD-5's 155 for the SQLite held state and job stores (hookups): a hookup behind an in-memory default of the base, for which no record gives a line estimate.

## 4. R-12 net core size

Section 3 adds the decisions' lines (the core's, the hookups' and the extras') to the first mission's engine. This section also takes away the lines of the first mission's modules that the records replace or make removable. The data is `spec/physical/replaces.yaml` (an analyst's read of the records and `notes/mission-2/research/concept-audit.md`, one entry per component, each module with its line count and a certainty); the full data is in section 6. Every figure is an estimated code line except today's {f(BASE)}, which is measured, and each module's lines, which are newline counts that the test checks against the files.

Certainty: **firm** means a record states the replacement; **likely** means a decision record itself states that the function is removed or replaced, without naming the module (after WP15-Uf's review no module meets that test, so likely is {f(removed_cert["likely"])} lines and the "firm and likely" rows equal the "firm only" rows); **possible** means the concept audit's disposition and a record's function point the same way but no decision record removes the module (the audit's disposition alone, or a kept module importing it, is not a basis for more); Moved lines (PD-8's {f(moved)}) are moved, not removed: they leave only in the extras-excluded reading, and are never in the removed column. Lines removed: firm {f(removed_cert["firm"])}, likely {f(removed_cert["likely"])}, possible {f(removed_cert["possible"])}.

| Reading | Certainty counted | Arithmetic | Total | Gap to {f(LIM)} | Limit |
|---|---|---|---|---|---|
{net_rows}
The gap is the total less the limit: `+` is over, `\u2212` is under. **The limit is met in {n_met} of the six cases and not in {6 - n_met}.** The cases that do not meet it: {"; ".join(not_met) if not_met else "none"}. The cases that meet it: {"; ".join(met) if met else "none"}. {n_met_on_possible} of the {n_met} cases that meet it count possible removals, which are a guess about modules no record names; none of the cases that meet it is firm only.

{firm_sentence}

`step/state.py` ({f(next(k["lines"] for k in kept_unreplaced if k["path"] == "step/state.py"))} lines) is **unquantified**: the audit says part of it moves to the domain adapters and most of it is hardening that stays, no record sizes the part, so none of it is counted in any figure and it is listed in the cutting candidates below. `records/reconcile.py` is kept (audit CN-62, block).

The first-mission modules that no record replaces ({f(kept_lines)} lines in {len(kept_unreplaced)} files, the `kept_unreplaced` list; the replaced modules are {f(claimed_lines)} lines in {sum(len(e["modules"]) for e in replaces)} files, and the two sums make the {f(BASE)}) are assumed to be rewritten at today's size, because no record estimates them: the twenty blocks' own code has no estimate (finding 1). A phase 4 rewrite that is smaller would lower every figure above and one that is larger would raise it; neither is claimed. Spec code under `spec/` is not in `src/byoo` and, if phase 4 lifts it into the core, is new core lines no record estimates. Nothing is claimed "far below" the limit: every total is a sum of estimates against a measured baseline that was already over it.

For the chief engineer: the candidates for cutting, if the limit is to be met on figures that do not rest on possible removals. They are the biggest modules that are either possible removals or in no record at all. The audit's own disposition of each is shown; whether any leaves `src/byoo` is the chief engineer's call (D-8).

| Module | Lines | Status |
|---|---|---|
{cand_rows}
The audit marks {" and ".join(f"`{k['path']}`" for k in audit_removed)} ({f(sum(k["lines"] for k in audit_removed))} lines) as removed at the logical level while no physical component takes the function over; they are in the unreplaced sum and in no figure above as a removal.

## 5. Findings of this derivation

1. **The twenty blocks' own code has no estimate.** No decision sizes the base's engine blocks (intake, state check, decide and the rest): those rows are `default`, with 0 lines. The sums therefore count only what the decisions add or move, against the measured baseline.
2. **The decisions' yaml names no dependencies.** The yaml carries only `core_runtime_deps_added`; libraries are named in each record's prose. The test reads the named record's text for each dependency.
3. **Licence of `starlette`, `uvicorn` and `pydantic`** is stated in no decision; the table gives the packages' own metadata, marked not re-verified.
4. **Odd `serves` entries.** PD-8's and PD-9's yaml `serves` hold free-text references (for example `"WP15 scope"`), not ids. They are copied verbatim on the rows so the trace holds; the test cannot check them as ids.
5. **Handed-on ids.** `WP13-D3` and `WP13-D4` are WP13's deliverables D-3 and D-4 (`work-packages/WP13-scope-of-work.md`); `K-n` and `C-B4.6` are the contracts' ids, carried in `serves` and not verified as ids by the test.

## 6. Machine-readable table

```yaml
{y}```
"""

TEXT = doc


def main(argv: Sequence[str] | None = None) -> int:
    """Write the component map, or with ``--check`` compare it with the file on disk."""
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
