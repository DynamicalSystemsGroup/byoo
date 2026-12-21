"""WP5b R-4, R-5, R-6: SCAT's 32 rules (31, and SCAT-RECORDS of WP5d) are declared as data; the severity table
is derived from them.

The root environment does not install scat_tools, so SCAT's `checks/problem.py` is loaded from its file
(`scat_problem.py`) and its rule ids are read from the code with the script of D-1.
"""

import importlib.util
import re
from pathlib import Path

import pytest
from scat_problem import RULES_INI, load_problem

ROOT = Path(__file__).resolve().parents[2]
CHECKS = ROOT / "packages" / "scat-tools" / "src" / "scat_tools" / "checks"

# The severity table of `checks/problem.py` as it stood before it was derived (SCAT at ae1ba7d),
# recorded here. "by status" is the marker `BY_STATUS`. The last entry, SCAT-RECORDS, is the one rule added since
# (WP5d, OD2): the 32nd id, a warning.
PRESENT_SEVERITY = {
    "SCAT-FM-PARSE": "error",
    "SCAT-FM-REQUIRED": "error",
    "SCAT-FM-TYPE": "error",
    "SCAT-FM-STATUS": "error",
    "SCAT-FM-CLAIMTYPE": "error",
    "SCAT-FM-KIND": "error",
    "SCAT-FM-SHAPE": "error",
    "SCAT-NAME": "error",
    "SCAT-FIELD": "by status",
    "SCAT-ATTR-DISALLOWED": "error",
    "SCAT-ATTR-LINK": "error",
    "SCAT-ATTR": "by status",
    "SCAT-LINK-DANGLING-BODY": "error",
    "SCAT-LINKPAGE": "error",
    "SCAT-BROADER": "error",
    "SCAT-CAP": "warning",
    "SCAT-MODE-CONFIG": "error",
    "SCAT-CAP-CONFIG": "error",
    "SCAT-OLD-SHAPE": "error",
    "SCAT-NOEDGES": "warning",
    "SCAT-UNCODED": "warning",
    "SCAT-TABLE-HEADER": "by status",
    "SCAT-TABLE-ROW": "by status",
    "SCAT-TABLE-TYPE": "by status",
    "SCAT-TABLE-LAYERS": "by status",
    "SCAT-END-NOLINK": "by status",
    "SCAT-END-NOPAGE": "by status",
    "SCAT-END-NOTNODE": "by status",
    "SCAT-LINK-NOTINTABLE": "by status",
    "SCAT-STATEMENT": "by status",
    "SCAT-NARRATIVE-PARTS": "warning",
    "SCAT-RECORDS": "warning",
}
# The eleven rules whose severity follows status (the `BY_STATUS` marker), and the one rule that exists
# only from the top status (D-1 input 2).
PRESENT_BY_STATUS = [
    "SCAT-ATTR",
    "SCAT-END-NOLINK",
    "SCAT-END-NOPAGE",
    "SCAT-END-NOTNODE",
    "SCAT-FIELD",
    "SCAT-LINK-NOTINTABLE",
    "SCAT-STATEMENT",
    "SCAT-TABLE-HEADER",
    "SCAT-TABLE-LAYERS",
    "SCAT-TABLE-ROW",
    "SCAT-TABLE-TYPE",
]
PRESENT_DONE_ONLY = ["SCAT-NOEDGES"]


@pytest.fixture(scope="module")
def problem():
    return load_problem()


def code_ids() -> set[str]:
    """The rule ids the registered rule functions of SCAT emit (the D-1 script's reading of the code)."""
    spec = importlib.util.spec_from_file_location(
        "domain_rules_script", ROOT / "docs" / "domain-rules.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _, emitters, _ = mod.registry()
    return set(emitters)


def test_the_present_table_is_32_rules():
    assert len(PRESENT_SEVERITY) == 32
    assert sorted(k for k, v in PRESENT_SEVERITY.items() if v == "by status") == PRESENT_BY_STATUS


def test_derived_severity_equals_the_present_table(problem):
    assert problem.SEVERITY == PRESENT_SEVERITY
    assert list(problem.SEVERITY) == list(PRESENT_SEVERITY)  # the order too
    assert problem.BY_STATUS == "by status"


def test_severity_is_not_a_literal_in_the_code():
    src = (CHECKS / "problem.py").read_text(encoding="utf-8")
    assert not re.search(r'"SCAT-[A-Z-]+"\s*:', src)


def test_the_registry_ids_equal_the_ids_of_the_registered_rule_functions(problem):
    assert set(problem.REGISTRY.rules) == code_ids()
    assert set(problem.REGISTRY.rules) == set(PRESENT_SEVERITY)


def test_by_status_list(problem):
    """The registry holds no status behaviour; the pairing's coupling declarations name the rules (OD1(a))."""
    cpl = problem.coupling
    assert sorted(cpl.LADDERED) == PRESENT_BY_STATUS
    by_kind = {
        c.constraint: c.kind for c in cpl.COUPLINGS if c.constraint in problem.REGISTRY.rules
    }
    assert sorted(by_kind) == sorted(PRESENT_BY_STATUS + PRESENT_DONE_ONLY)
    assert by_kind["SCAT-NOEDGES"] == "threshold"
    assert by_kind["SCAT-FIELD"] == "ladder"
    assert {by_kind[i] for i in PRESENT_BY_STATUS} == {"ladder"}


def test_the_registry_reads_no_status(problem):
    """A rule declaration has no status key: `status` and the `status_*` options are refused as unknown keys."""
    assert not hasattr(problem.REGISTRY.rules["SCAT-FIELD"], "status")
    assert "status" not in vars(type(problem.REGISTRY.rules["SCAT-FIELD"]))["__dataclass_fields__"]


def test_status_is_declared_as_an_opaque_string(problem):
    """The status each declaration names is the top of the pairing's status set, held as the name it is."""
    cpl = problem.coupling
    top = cpl.STATUSES.names[-1]
    for c in cpl.COUPLINGS:
        if c.kind == "ladder":
            assert c.constraint in PRESENT_BY_STATUS
            assert c.ladder[-1].status == top, c.id
        if c.constraint in PRESENT_DONE_ONLY:
            assert c.threshold == top, c.id
        if c.kind == "threshold" and c.constraint == "SCAT-FIELD":
            assert c.threshold == top, c.id


def test_every_rule_has_a_kind_a_tier_and_a_sense(problem):
    for r in problem.REGISTRY.rules.values():
        assert r.tier in {"error", "warning"} and r.sense in {"hard", "soft"}
        if (
            r.id not in problem.coupling.LADDERED
        ):  # SCAT declares no sense: error is hard, warning is soft (D-1)
            assert r.sense == ("hard" if r.tier == "error" else "soft"), r.id
        assert PRESENT_SEVERITY[r.id] in {r.tier, "by status"}


def test_a_status_following_rule_is_an_error_at_the_top_and_a_warning_below(problem):
    """The rule's own tier is the top one (error, soft: C-1); its ladder gives the warning below the top status."""
    names = problem.coupling.STATUSES.names
    for rid in PRESENT_BY_STATUS:
        r = problem.REGISTRY.rules[rid]
        assert (r.tier, r.sense) == ("error", "soft")
        assert problem.coupling.tier_at(rid, names[-1]) == "error"
        assert problem.coupling.tier_at(rid, names[1]) == "warning"
    assert problem.REGISTRY.rules["SCAT-NOEDGES"].tier == "warning"


def test_the_rule_ids_have_the_classification_of_d1(problem):
    """Kind, severity and status behaviour agree with the table of docs/domain-rules.md."""
    rows = {}
    for line in (ROOT / "docs" / "domain-rules.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| `SCAT-"):
            c = [x.strip().strip("`") for x in line.strip().strip("|").split("|")]
            rows[c[0]] = {"severity": c[2], "status": c[3], "kind": c[4]}
    assert set(rows) == set(problem.REGISTRY.rules)
    slug = {
        "field presence": "field-presence",
        "value in value set": "value-in-set",
        "reference cardinality": "reference-cardinality",
        "reference resolves": "reference-resolves",
        "edge ends match declared pair": "edge-ends",
        "identity unique within scope": "identity-unique",
        "completeness: reference resolution": "completeness-reference-resolution",
        "completeness: connectivity": "completeness-connectivity",
        "completeness: coverage": "completeness-coverage",
        "written form": "written-form",
        "configuration": "configuration",
        "exception": "exception",
    }
    for rid, row in rows.items():
        r = problem.REGISTRY.rules[rid]
        assert r.kind == slug[row["kind"]], rid
        assert PRESENT_SEVERITY[rid] == row["severity"], rid
        kind = {c.constraint: c.kind for c in problem.coupling.COUPLINGS}.get(rid)
        # the table words the old declaration: `threshold` and `ladder` are the rules graded by status, which the
        # pairing declares as ladders; `done-only` is the rule that exists only from the top status, a threshold
        form = {"ladder": "graded", "threshold": "done-only", None: "none"}[kind]
        assert form == {"threshold": "graded", "ladder": "graded"}.get(
            row["status"], row["status"]
        ), rid


def test_the_declaration_file_ships_with_the_package():
    assert RULES_INI.is_file() and RULES_INI.suffix == ".ini"
