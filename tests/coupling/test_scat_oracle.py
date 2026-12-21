"""WP5c-U4 (R-7, R-9, R-24; D-1 inputs 1, 2, 22): SCAT's thresholds and ladders are declarations of its pairing,
read by the base's evaluator, and SCAT's findings are unchanged.

Two kinds of test:

- The oracle. The capture of `capture_findings.py` is run again on the code as it stands, and every finding
  (rule id, severity, file, line, column, field, where, message, repeat, the fix as data and as text) is compared
  with the golden U0 took on unchanged `dev`: for every call of the corpus of WP5b's differential test (the
  calls SCAT's suite makes) as recorded, and for every vault of it with every page set to `stub`, `draft`,
  `done` and to an invalid status. The fix texts are compared on their own as well (R-10), and so are the
  recorded calls that judge a page as done (R-8: U5 keeps them).
- The declarations. SCAT's pairing declares the field thresholds (five at the least status, `description` from
  the top, and the four optional fields, which carried the old default), the eleven rules graded by status, and
  the rule that exists only from the top status, each with a reason; the base's evaluator accepts them; SCAT's
  checks read them (a changed declaration changes the findings); and SCAT's domain files hold no copy
  (`scat.ttl` has no `scat:requiredFrom`, `rules.ini` no `status_*` key, `tbox.py` no default for a threshold,
  and no check of `checks/` compares a status to a name where a declaration holds the law).
- The fix texts that follow status (R-10, form F10; WP5c-U6): the wording per rung, the steps that make an action
  admissible at a status, and the words that name each status are declarations of the pairing, and each place
  that emits them reads the declaration (a changed declaration changes the text; the text itself is the golden's).

It runs in the root environment with the workspace installed (`uv run --frozen --all-packages pytest`).
"""

import ast
import configparser
import gzip
import importlib
import importlib.util
import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "tests/coupling/golden"
CAPTURE = ROOT / "tests/coupling/capture_findings.py"
SCAT = ROOT / "packages/scat-tools"
SRC = SCAT / "src/scat_tools"
CHECKS = SRC / "checks"

# The eleven rules whose severity follows status (the former `status_form` of `threshold` and `ladder`), the one
# that exists only from the top status (the former `only-from`).
GRADED = (
    "SCAT-FIELD",
    "SCAT-ATTR",
    "SCAT-TABLE-HEADER",
    "SCAT-TABLE-ROW",
    "SCAT-TABLE-TYPE",
    "SCAT-TABLE-LAYERS",
    "SCAT-END-NOLINK",
    "SCAT-END-NOPAGE",
    "SCAT-END-NOTNODE",
    "SCAT-LINK-NOTINTABLE",
    "SCAT-STATEMENT",
)
ONLY_FROM_TOP = "SCAT-NOEDGES"
LEAST_FIELDS = ("type", "status", "title", "narrative", "node")  # required at every status
TOP_FIELDS = ("description",)  # required from the top status
OPTIONAL_FIELDS = (
    "claim_type",
    "kind",
    "attributed_to",
    "broader",
)  # declared, as the old default was

# the fields the golden stores as an index into its table of strings (numbers stay numbers)
STRING_FIELDS = {"rule", "severity", "file", "field", "where", "what", "fix", "text"}
GOLDENS = ("recorded", "status-stub", "status-draft", "status-done", "status-invalid")


# ---- the oracle


def _load_capture():
    spec = importlib.util.spec_from_file_location("capture_findings_under_test", CAPTURE)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def captured():
    """The capture of today's code: file name -> bytes, as `capture_findings.py` would write them."""
    return _load_capture().capture()


def decode(data: bytes) -> list[list[tuple]]:
    """A golden as rows of findings, each finding a tuple of its fields with the strings spelled out."""
    doc = json.loads(gzip.decompress(data))
    strings, fields = doc["strings"], doc["fields"]
    return [
        [
            tuple(
                strings[v] if k in STRING_FIELDS and isinstance(v, int) else v
                for k, v in zip(fields, f, strict=True)
            )
            for f in row
        ]
        for row in doc["rows"]
    ]


def golden(name: str) -> bytes:
    return (GOLDEN / f"{name}.json.gz").read_bytes()


@pytest.mark.parametrize("name", GOLDENS)
def test_findings_equal_the_golden(captured, name):
    """R-7: rule id, severity, file, location, message and fix of every finding, at every status."""
    got, want = decode(captured[f"{name}.json.gz"]), decode(golden(name))
    assert len(got) == len(want)
    bad = [(i, g, w) for i, (g, w) in enumerate(zip(got, want, strict=True)) if g != w]
    assert not bad, f"{len(bad)} of {len(want)} differ; first: {bad[0]}"
    assert captured[f"{name}.json.gz"] == golden(name)  # and the bytes, which the manifest hashes


@pytest.mark.parametrize("name", GOLDENS)
def test_fix_text_equals_the_golden(captured, name):
    """R-10: the text of every fix, rendered and as data, byte for byte (U6 moved the wording; it did not change it)."""
    got, want = decode(captured[f"{name}.json.gz"]), decode(golden(name))
    fields = json.loads(gzip.decompress(golden(name)))["fields"]
    keep = [fields.index("fix"), fields.index("text")]
    for row_got, row_want in zip(got, want, strict=True):
        assert [[f[k] for k in keep] for f in row_got] == [[f[k] for k in keep] for f in row_want]


def test_as_done_calls_equal_the_golden(captured):
    """R-8: the recorded calls that judge a page as it would stand at the top status (U5 keeps them)."""
    corpus = json.loads(gzip.decompress(_load_capture().CORPUS.read_bytes()))["calls"]
    at_done = [n for n, call in enumerate(corpus) if call["as_done"]]
    assert at_done  # the corpus holds such calls
    got, want = decode(captured["recorded.json.gz"]), decode(golden("recorded"))
    assert [got[n] for n in at_done] == [want[n] for n in at_done]


def test_the_golden_is_the_one_u0_took():
    manifest = json.loads((GOLDEN / "manifest.json").read_text(encoding="utf-8"))
    assert set(manifest["files"]) == {f"{n}.json.gz" for n in GOLDENS}


# ---- the declarations


@pytest.fixture(scope="module")
def coupling():
    """SCAT's coupling declarations (`scat_tools.coupling`)."""
    return importlib.import_module("scat_tools.coupling")


def by_constraint(coupling, kind: str) -> dict:
    return {c.constraint: c for c in coupling.COUPLINGS if c.kind == kind}


def test_the_field_thresholds_are_declared(coupling):
    """Five fields are required at the least status, `description` from the top; every field has a declaration."""
    least, top = coupling.STATUSES.names[0], coupling.STATUSES.names[-1]
    got = coupling.FIELD_THRESHOLDS
    assert {k: v for k, v in got.items() if k in LEAST_FIELDS} == dict.fromkeys(LEAST_FIELDS, least)
    assert {k: v for k, v in got.items() if k in TOP_FIELDS} == dict.fromkeys(TOP_FIELDS, top)
    assert {k: v for k, v in got.items() if k in OPTIONAL_FIELDS} == dict.fromkeys(
        OPTIONAL_FIELDS, top
    )
    from rdflib import RDF, Graph, Namespace

    ns = Namespace("https://w3id.org/scat#")
    g = Graph().parse(SCAT / "ontology/scat.ttl", format="turtle")
    keys = {str(g.value(f, ns.key)) for f in g.subjects(RDF.type, ns.Field)}
    assert set(got) == keys  # every field of the TBox, no other


def test_the_eleven_graded_rules_are_ladders_with_a_reason(coupling):
    ladders = by_constraint(coupling, "ladder")
    assert set(ladders) == set(GRADED)
    least, top = coupling.STATUSES.names[0], coupling.STATUSES.names[-1]
    for rule, c in ladders.items():
        assert c.reason.strip(), rule
        for status in coupling.STATUSES.names:
            want = "error" if status == top else "warning"
            if rule == "SCAT-FIELD" and status == least:
                want = None  # a field required from the top is not asked of the least status
            assert coupling.tier_at(rule, status) == want, (rule, status)
    assert coupling.LADDERED == frozenset(GRADED)


def test_the_rule_that_exists_only_from_the_top_status_is_a_threshold(coupling):
    c = by_constraint(coupling, "threshold")[ONLY_FROM_TOP]
    top = coupling.STATUSES.names[-1]
    assert c.threshold == top
    assert c.reason.strip()
    assert ONLY_FROM_TOP not in coupling.LADDERED
    for status in coupling.STATUSES.names:
        assert coupling.tier_at(ONLY_FROM_TOP, status) == ("warning" if status == top else None)


def test_every_declaration_has_a_reason_and_the_base_accepts_them(coupling):
    from byoo.coupling import check

    assert all(c.reason.strip() for c in coupling.COUPLINGS)
    check(coupling.COUPLINGS, coupling.FACTS)  # raises CouplingError with every reason when invalid
    assert len({c.id for c in coupling.COUPLINGS}) == len(coupling.COUPLINGS)
    assert {c.kind for c in coupling.COUPLINGS} == {"threshold", "ladder"}  # CC-3 and CC-4


def test_a_declaration_the_base_refuses_is_refused(coupling):
    """The module builds its evaluator from the declarations, so a bad one cannot load (CC-9)."""
    from byoo.coupling import CouplingError, Evaluator, Rung

    bad = [
        replace(c, ladder=(*c.ladder, Rung(c.ladder[0].status, "error")))
        if c.constraint == "SCAT-ATTR"
        else c
        for c in coupling.COUPLINGS
    ]
    with pytest.raises(CouplingError) as e:
        Evaluator(bad, coupling.FACTS)
    assert "RR-65" in str(e.value)


# ---- the checks read the declarations


def make_vault(tmp_path, status: str):
    """A narrative whose table row ends at a name that has no page (SCAT-END-NOPAGE), and one that tells no edge."""
    from scat_tools.vault import read_vault

    for rel, text in {
        "stakeholder/a.md": "---\ntype: stakeholder\nstatus: done\ntitle: A\ndescription: d\n---\n",
        "narrative/n.md": (
            f"---\ntype: narrative\nstatus: {status}\ntitle: N\ndescription: d\n---\n\n"
            "## Edges told\n\n| from | type | to | note |\n|---|---|---|---|\n| [[a]] | holds | [[nowhere]] | |\n"
        ),
        "narrative/m.md": (
            f"---\ntype: narrative\nstatus: {status}\ntitle: M\ndescription: d\n---\n\n"
            "The desk was busy.\n\n## Edges told\n\nNothing is recorded yet for [[a]].\n\n"
            "| from | type | to | note |\n|---|---|---|---|\n"
        ),
    }.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return read_vault(tmp_path)


def severities(tmp_path, status: str) -> dict[str, set[str]]:
    from scat_tools.checks import run

    out: dict[str, set[str]] = {}
    for p in run.check_vault(make_vault(tmp_path, status)).problems:
        out.setdefault(p.rule, set()).add(p.severity)
    return out


def test_a_changed_ladder_changes_the_severity(coupling, tmp_path, monkeypatch):
    """The severity of SCAT-END-NOPAGE is read from its ladder: make the middle status an error and it follows."""
    from byoo.coupling import Evaluator, Rung

    assert severities(tmp_path / "a", "draft")["SCAT-END-NOPAGE"] == {"warning"}
    names = coupling.STATUSES.names
    earlier = [
        replace(c, ladder=(Rung(names[0], "warning"), Rung(names[1], "error")))
        if c.constraint == "SCAT-END-NOPAGE"
        else c
        for c in coupling.COUPLINGS
    ]
    monkeypatch.setattr(coupling, "EVALUATOR", Evaluator(earlier, coupling.FACTS))
    coupling.tier_at.cache_clear()
    try:
        assert severities(tmp_path / "b", "draft")["SCAT-END-NOPAGE"] == {"error"}
    finally:
        monkeypatch.undo()
        coupling.tier_at.cache_clear()


def test_a_changed_threshold_changes_which_findings_exist(coupling, tmp_path, monkeypatch):
    """SCAT-NOEDGES is silent below its threshold: lower the threshold and it appears at the status below."""
    from byoo.coupling import Evaluator

    assert "SCAT-NOEDGES" not in severities(tmp_path / "a", "draft")
    names = coupling.STATUSES.names
    lowered = [
        replace(c, threshold=names[1]) if c.constraint == "SCAT-NOEDGES" else c
        for c in coupling.COUPLINGS
    ]
    monkeypatch.setattr(coupling, "EVALUATOR", Evaluator(lowered, coupling.FACTS))
    coupling.tier_at.cache_clear()
    try:
        assert severities(tmp_path / "b", "draft")["SCAT-NOEDGES"] == {"warning"}
    finally:
        monkeypatch.undo()
        coupling.tier_at.cache_clear()


# ---- the by-status sense comes through the coupling (ACE, U4 review)
#
# Before U4 the registry held `status_sense_from = hard` for each of the eleven graded rules, and `conform._sense`
# turned it into the sense of a finding: hard at and above the threshold status, soft below it. The base now
# holds no status law, so that sense comes from the tier the coupling grades the finding at. SCAT reads its top tier
# as hard and the other tiers as soft (D-1, the header of `rules.ini`); the ladders sit on soft constraints, as
# RR-68 requires, so their lower rungs are legal.


def sense_at(coupling, evaluator, rule: str, status: str) -> str | None:
    """The sense of a finding of `rule` on a page at `status`, as the coupling grades it; None when silent."""
    from byoo.coupling import Finding

    graded = evaluator.evaluate([Finding(rule, "page")], lambda _record: status)
    if not graded:
        return None
    return "hard" if graded[0].tier == coupling.TIERS.names[0] else "soft"


@pytest.mark.parametrize("rule", GRADED)
def test_a_graded_rule_reads_hard_at_and_above_its_threshold_and_soft_below(coupling, rule):
    names = coupling.STATUSES.names
    threshold = names[-1]  # the old `status_from`, `done`, for each of the eleven
    assert rule in coupling.LADDERED
    for status in names:
        got = sense_at(coupling, coupling.EVALUATOR, rule, status)
        if names.index(status) >= names.index(threshold):
            assert got == "hard", (rule, status)
        elif rule == "SCAT-FIELD" and status == names[0]:
            assert got is None, (rule, status)  # silent: no finding to read a sense from
        else:
            assert got == "soft", (rule, status)


def test_a_ladder_reads_the_sense_rung_by_rung(coupling):
    """All rungs of one ladder: SCAT-FIELD is silent, soft, then hard along stub, draft, done."""
    got = [sense_at(coupling, coupling.EVALUATOR, "SCAT-FIELD", s) for s in coupling.STATUSES.names]
    assert got == [None, "soft", "hard"]
    got = [
        sense_at(coupling, coupling.EVALUATOR, "SCAT-TABLE-ROW", s) for s in coupling.STATUSES.names
    ]
    assert got == ["soft", "soft", "hard"]


def test_the_rule_that_exists_only_from_the_top_status_is_never_hard(coupling):
    """SCAT-NOEDGES is silent below its threshold and soft (a warning) from it: it was soft in `rules.ini`."""
    got = [
        sense_at(coupling, coupling.EVALUATOR, ONLY_FROM_TOP, s) for s in coupling.STATUSES.names
    ]
    assert got == [None, None, "soft"]


def test_the_sense_follows_a_changed_declaration(coupling):
    """A mutant: swap the tiers of a ladder, or move the threshold, and the sense read changes."""
    from byoo.coupling import Evaluator, Rung

    names = coupling.STATUSES.names
    swapped = [
        replace(
            c, ladder=(Rung(names[0], "error"), Rung(names[1], "error"), Rung(names[2], "warning"))
        )
        if c.constraint == "SCAT-TABLE-ROW"
        else replace(c, threshold=names[1])
        if c.constraint == ONLY_FROM_TOP
        else c
        for c in coupling.COUPLINGS
    ]
    mutant = Evaluator(swapped, coupling.FACTS)
    got = [sense_at(coupling, mutant, "SCAT-TABLE-ROW", s) for s in names]
    assert got == ["hard", "hard", "soft"]
    got = [sense_at(coupling, mutant, ONLY_FROM_TOP, s) for s in names]
    assert got == [None, "soft", "soft"]


# ---- SCAT's domain files hold no copy (R-9)


def test_scat_ttl_declares_no_threshold():
    ttl = (SCAT / "ontology/scat.ttl").read_text(encoding="utf-8")
    assert "requiredFrom" not in ttl


def test_rules_ini_declares_no_status_behaviour():
    cp = configparser.ConfigParser(interpolation=None, delimiters=("=",), comment_prefixes=("#",))
    cp.optionxform = str
    cp.read_string((CHECKS / "rules.ini").read_text(encoding="utf-8"))
    assert not {k for s in cp.sections() for k in cp[s] if k.startswith("status_")}


def test_the_base_registry_parses_no_status_behaviour():
    from byoo.domain import registry

    assert not hasattr(registry, "StatusBehaviour")
    assert "status" not in registry._RULE_KEYS


def test_tbox_has_no_default_threshold():
    src = (SRC / "tbox.py").read_text(encoding="utf-8")
    assert '"done"' not in src and "'done'" not in src


def status_comparisons(path: Path, names: set[str]) -> list[int]:
    """The lines at which a module compares something with a status name (a literal)."""
    out = []
    for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(n, ast.Compare):
            for x in (n.left, *n.comparators):
                if isinstance(x, ast.Constant) and x.value in names:
                    out.append(n.lineno)
    return sorted(out)


# What remains: nothing. The places that chose the wording of a message or a fix by the status (form F10, R-10) are
# declarations now (WP5c-U6): `docs/coupling-build.md` rows SR-09, SR-11, SR-28, SR-32, SR-33, SR-34.
F10_LEFT: dict[str, int] = {}


def test_no_check_compares_a_status_to_a_name_where_a_declaration_holds_the_law(coupling):
    names = set(coupling.STATUSES.names)
    found = {
        p.name: len(lines)
        for p in sorted(CHECKS.glob("*.py"))
        if (lines := status_comparisons(p, names))
    }
    assert found == F10_LEFT


def test_the_scan_catches_a_seeded_comparison(tmp_path, coupling):
    p = tmp_path / "seeded.py"
    p.write_text('def f(status):\n    return status != "done"\n', encoding="utf-8")
    assert status_comparisons(p, set(coupling.STATUSES.names)) == [2]


# ---- the fix texts that follow status are declarations of the pairing (R-10, WP5c-U6)
#
# The emitted text is the golden's (`test_fix_text_equals_the_golden` above, byte for byte). These tests show where
# each text comes from: change the declaration and the emitted text changes, so no check holds a copy. Each is run
# on a vault whose finding is at the place named.

HELPERS = SCAT / "tests/checks/helpers.py"
DESK = "narrative/desk-day.md"
CONCERN = "concern/safe-handling.md"
MARK = "<<declared>>"


def _helpers():
    spec = importlib.util.spec_from_file_location("scat_check_helpers", HELPERS)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(HELPERS.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(HELPERS.parent))
    return mod


def findings(tmp_path, over: dict[str, str], rule: str):
    """The problems of `rule` on SCAT's clean fixture vault with the files of `over` put in."""
    from scat_tools.checks import check_vault
    from scat_tools.vault import read_vault

    files = {**_helpers().base(), **over}
    for rel, text in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return [p for p in check_vault(read_vault(tmp_path)).problems if p.rule == rule]


def at_done(coupling) -> str:
    return coupling.STATUSES.names[-1]


def desk(status: str, **kw) -> dict[str, str]:
    return {DESK: _helpers().narrative(status=status, **kw)}


def link_page() -> dict[str, str]:
    link = '---\ntype: link\nnarrative: "[[desk-day]]"\nnode: "[[briefing]]"\n---\n\nNotes.\n'
    return {"link/desk-day-briefing.md": link}


def attribution_required(status: str) -> dict[str, str]:
    h = _helpers()
    return {
        "scat.toml": "attribution = 'required'\nlink_suggestions = true\n\n[caps]\nstakeholder = 3\n",
        DESK: h.narrative(status=status),
        "contributor/ada-quill.md": h.doc(
            "contributor", "Ada Quill", status="done", description=None
        ),
    }


def test_fix_text_wording_is_declared_for_every_rung_that_gives_a_finding(coupling):
    """SCAT-FIELD and SCAT-ATTR carry wording for each tier their ladder gives and no other (a declaration the
    ladder does not match is refused when the module loads)."""
    for rule in ("SCAT-FIELD", "SCAT-ATTR"):
        ladder = by_constraint(coupling, "ladder")[rule].ladder
        tiers = {r.tier for r in ladder if r.tier is not None}
        assert {t for (r, t) in coupling.WORDING if r == rule} == tiers, rule
        for (r, t), w in coupling.WORDING.items():
            if r == rule:
                assert w.what.strip() and w.tail.strip(), (r, t)


def test_fix_text_wording_names_a_tier_of_the_ladder(coupling):
    """A wording for a tier its ladder lacks, or a ladder tier left without wording, is refused at load."""
    text = coupling.COUPLING_FILE.read_text(encoding="utf-8")
    wrong = text.replace(
        "tier = warning\nwhat = missing (required once",
        "tier = notice\nwhat = missing (required once",
        1,
    )
    assert wrong != text
    with pytest.raises(ValueError, match="SCAT-FIELD"):
        coupling.load_wording(wrong, coupling.COUPLINGS)


@pytest.mark.parametrize(
    ("rule", "tier", "over", "key"),
    [
        (
            "SCAT-FIELD",
            "warning",
            lambda: {
                CONCERN: _helpers().doc(
                    "concern", "Safe handling", status="draft", description=None
                )
            },
            "description",
        ),
        (
            "SCAT-FIELD",
            "error",
            lambda: {
                CONCERN: _helpers().doc("concern", "Safe handling", status="done", description=None)
            },
            "description",
        ),
        ("SCAT-ATTR", "warning", lambda: attribution_required("draft"), "attributed_to"),
        ("SCAT-ATTR", "error", lambda: attribution_required("done"), "attributed_to"),
    ],
)
def test_fix_text_wording_per_rung_is_what_the_check_emits(
    coupling, tmp_path, monkeypatch, rule, tier, over, key
):
    """R-10 (SR-09, SR-11): the message, the tail of the fix and the choice to offer the way out of `done` are
    read from the wording of the rung the evaluator gives the finding."""
    old = coupling.WORDING[(rule, tier)]
    new = replace(old, what=f"{old.what} {MARK}", tail=f"{old.tail} {MARK}", later=not old.later)
    monkeypatch.setitem(coupling.WORDING, (rule, tier), new)
    got = [p for p in findings(tmp_path, over(), rule) if p.file in (DESK, CONCERN)]
    assert [p.severity for p in got] == [tier]
    (p,) = got
    assert p.what == f"{old.what} {MARK}"
    assert f"{old.tail} {MARK}" in p.fix
    assert (" if the page is not finished" in p.fix) is (not old.later)


def test_fix_text_wording_follows_the_ladder_not_a_status_name(coupling, tmp_path, monkeypatch):
    """The page is a `draft`; a ladder that makes `draft` an error gives it the wording of the error rung."""
    from byoo.coupling import Evaluator, Rung

    names = coupling.STATUSES.names
    ladder = (Rung(names[0], None), Rung(names[1], "error"), Rung(names[2], "error"))
    changed = [
        replace(c, ladder=ladder) if c.constraint == "SCAT-FIELD" and c.kind == "ladder" else c
        for c in coupling.COUPLINGS
    ]
    monkeypatch.setattr(coupling, "EVALUATOR", Evaluator(changed, coupling.FACTS))
    coupling.tier_at.cache_clear()
    try:
        page = _helpers().doc("concern", "Safe handling", status="draft", description=None)
        (p,) = findings(tmp_path, {CONCERN: page}, "SCAT-FIELD")
    finally:
        monkeypatch.undo()
        coupling.tier_at.cache_clear()
    assert p.severity == "error"
    assert p.what == coupling.WORDING[("SCAT-FIELD", "error")].what


STEP_CASES = {
    # form of the declared words -> (rule it is read for, the files of a vault where it is emitted)
    "with-middle": (
        "SCAT-LINK-NOTINTABLE",
        lambda: desk("done", account="Only the [[staff]] spoke.\n", rows=()),
    ),
    "advisory": ("SCAT-UNCODED", lambda: desk("done", account="Nobody.\n", section="", rows=())),
    "named": ("SCAT-LINKPAGE", lambda: {**desk("done"), **link_page()}),
}


def test_fix_text_steps_words_are_declared_for_each_form(coupling):
    assert set(coupling.STEPS_WORDS) == set(STEP_CASES) | {"with-middle"}
    assert all(w.strip() for w in coupling.STEPS_WORDS.values())


@pytest.mark.parametrize("form", sorted(STEP_CASES))
def test_fix_text_steps_words_are_what_the_check_emits(coupling, tmp_path, monkeypatch, form):
    """R-10 (SR-28, SR-32, SR-33, SR-34): the words around the steps are read from the declaration."""
    rule, over = STEP_CASES[form]
    monkeypatch.setitem(coupling.STEPS_WORDS, form, f"{coupling.STEPS_WORDS[form]} {MARK}")
    got = findings(tmp_path, over(), rule)
    assert got and all(MARK in p.fix for p in got)


def test_fix_text_steps_of_noedges_read_the_same_declaration(coupling, tmp_path, monkeypatch):
    """SCAT-NOEDGES and SCAT-LINK-NOTINTABLE word their steps with the one form that has a middle step."""
    h = _helpers()
    monkeypatch.setitem(
        coupling.STEPS_WORDS, "with-middle", f"{coupling.STEPS_WORDS['with-middle']} {MARK}"
    )
    over = desk("done", section=h.NOTHING_YET + h.table(), account="The desk was busy.\n")
    got = findings(tmp_path, over, "SCAT-NOEDGES")
    assert got and all(MARK in p.fix for p in got)


@pytest.mark.parametrize("form", sorted(STEP_CASES))
def test_fix_text_steps_follow_the_admissibility_table(coupling, tmp_path, monkeypatch, form):
    """The status to go away to is read from the process instance's admissibility: let `record_edge` and
    `record_statement` be refused at the status below the top as well, and the steps go through the one below."""
    from scat_tools.process import instance

    names = coupling.STATUSES.names
    real = instance.refuses_status
    locked = {"record_edge", "record_statement"}
    monkeypatch.setattr(
        instance,
        "refuses_status",
        lambda action, status: real(action, status) or (action in locked and status == names[-2]),
    )
    rule, over = STEP_CASES[form]
    got = findings(tmp_path, over(), rule)
    assert got
    for p in got:
        assert f"scat set-status desk-day {names[0]}" in p.fix
        assert f"scat set-status desk-day {names[-2]}" not in p.fix


def test_fix_text_steps_are_not_offered_where_the_action_is_admitted(coupling, tmp_path):
    """Below the top status the action is not refused and the text says only what to run."""
    got = findings(
        tmp_path,
        desk("draft", account="Only the [[staff]] spoke.\n", rows=()),
        "SCAT-LINK-NOTINTABLE",
    )
    assert got and all("refuses" not in p.fix for p in got)


def test_fix_text_steps_with_no_way_round_is_an_error(coupling, monkeypatch):
    """If no status below admits the action there is no path to derive: the text is not made up."""
    from scat_tools.process import instance

    monkeypatch.setattr(instance, "refuses_status", lambda action, status: True)
    with pytest.raises(ValueError, match="record_edge"):
        coupling.steps("record_edge", at_done(coupling))


@pytest.mark.parametrize(
    ("case", "rule", "over"),
    [
        (
            "missing",
            "SCAT-FM-REQUIRED",
            lambda: {CONCERN: _helpers().doc("concern", "Safe handling", status=None)},
        ),
        (
            "invalid",
            "SCAT-FM-STATUS",
            lambda: {CONCERN: _helpers().doc("concern", "Safe handling", status="bogus")},
        ),
    ],
)
def test_fix_text_status_words_are_what_the_check_emits(
    coupling, tmp_path, monkeypatch, case, rule, over
):
    """R-10 (V-1, V-2): the words that name each status in the options of a missing or misspelt `status`."""
    words = coupling.STATUS_WORDS[case]
    assert [s for s, _ in words] == list(coupling.STATUSES.names)
    monkeypatch.setitem(coupling.STATUS_WORDS, case, tuple((s, f"{w} {MARK}") for s, w in words))
    (p,) = findings(tmp_path, over(), rule)
    assert p.fix.count(MARK) == len(words)


def test_fix_text_born_with_status_is_the_initial_status_of_the_process_instance(
    coupling, tmp_path, monkeypatch
):
    """R-10 (V-3): the status written into a typeless file's front matter is the one the process ontology says a
    page is born with."""
    from scat_tools.process.status import STATUS_SCHEME

    assert coupling.INITIAL == STATUS_SCHEME.initial
    over = {
        CONCERN: _helpers().doc("concern", "Safe handling", body="See [[ghost]].\n"),
        "ghost.md": "No type here.\n",
    }
    (p,) = findings(tmp_path / "a", over, "SCAT-LINK-DANGLING-BODY")
    assert f"`status: {coupling.INITIAL}`" in p.fix
    monkeypatch.setattr(coupling, "INITIAL", coupling.STATUSES.names[1])
    (p,) = findings(tmp_path / "b", over, "SCAT-LINK-DANGLING-BODY")
    assert f"`status: {coupling.STATUSES.names[1]}`" in p.fix


def test_fix_text_reopened_status_is_read_from_the_admissibility_table(coupling, monkeypatch):
    """The status a `done` page is reopened to (the remedy of `set-status` and of the locked edge operations): the
    nearest one below the top at which none of the four locks applies."""
    from scat_tools.process import instance

    names = coupling.STATUSES.names
    assert coupling.reopened() == names[-2]
    real = instance.refuses_status
    monkeypatch.setattr(instance, "refuses_status", lambda a, s: real(a, s) or s == names[-2])
    coupling.reopened.cache_clear()
    try:
        assert coupling.reopened() == names[0]
    finally:
        monkeypatch.undo()
        coupling.reopened.cache_clear()


FIX_TEXT_PLACES = {
    "attribution.py": ["attr_missing"],
    "completeness.py": ["done_and_draft"],
    "linkpage.py": ["link_page"],
    "frontmatter.py": ["fm_required", "fm_status"],
    "noedges.py": ["around_lock", "lock_steps", "uncoded"],
    "ends.py": ["_notintable"],
    "dangling.py": ["typeless_edit"],
}


def status_words_left(source_of) -> dict[str, int]:
    """The strings in the functions that held the wording (docstrings left out) that name a status; every
    function named must exist (a renamed one fails the scan instead of leaving it)."""
    import re

    word = re.compile(r"\b(stub|draft|done)\b")
    left: dict[str, int] = {}
    for module, names in FIX_TEXT_PLACES.items():
        tree = ast.parse(source_of(module))
        found = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
        assert set(names) <= found, (module, sorted(set(names) - found))
        for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name in names):
            doc = ast.get_docstring(fn, clean=False)
            for n in ast.walk(fn):
                is_text = isinstance(n, ast.Constant) and isinstance(n.value, str)
                if is_text and n.value != doc and word.search(n.value):
                    left[f"{module}:{fn.name}"] = left.get(f"{module}:{fn.name}", 0) + 1
    return left


def test_fix_text_scan_finds_no_status_word_in_the_moved_places():
    """No string of the functions that held the wording names a status any more (their words are declarations);
    what is left is listed by name and count, each with its reason in `docs/coupling-build.md`."""
    assert (
        status_words_left(lambda m: (CHECKS / m).read_text(encoding="utf-8")) == FIX_TEXT_WORDS_LEFT
    )


def test_fix_text_scan_fails_on_a_status_literal_seeded_in_a_helper():
    """Red on a `(draft)` literal put in `around_lock` (the helper the steps go through)."""

    def seeded(module: str) -> str:
        text = (CHECKS / module).read_text(encoding="utf-8")
        if module == "noedges.py":
            old = 'or f"run {middle}"'
            assert old in text
            text = text.replace(old, 'or f"run {middle} (draft)"')
        return text

    assert status_words_left(seeded) == {**FIX_TEXT_WORDS_LEFT, "noedges.py:around_lock": 1}


# the `scat stub` operation is named in the second option of SCAT-UNCODED (an operation, not a status)
FIX_TEXT_WORDS_LEFT: dict[str, int] = {"noedges.py:uncoded": 1}


def test_fix_text_status_words_in_the_wrong_order_are_refused_at_load(coupling):
    text = coupling.COUPLING_FILE.read_text(encoding="utf-8")
    old = "stub = just started\ndraft = being written\ndone = finished\n"
    assert old in text
    swapped = text.replace(old, "draft = being written\nstub = just started\ndone = finished\n")
    with pytest.raises(ValueError, match="in order"):
        coupling.load_wording(swapped, coupling.COUPLINGS)


def test_fix_text_a_missing_steps_form_is_refused_at_load(coupling):
    text = coupling.COUPLING_FILE.read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines(keepends=True) if not ln.startswith("named = ")]
    assert len(lines) == len(text.splitlines(keepends=True)) - 1
    with pytest.raises(ValueError, match="steps"):
        coupling.load_wording("".join(lines), coupling.COUPLINGS)


def test_fix_text_an_unknown_steps_form_is_refused_at_load(coupling):
    """A form no check uses is refused as well as a missing one: the file and the checks name the same forms."""
    text = coupling.COUPLING_FILE.read_text(encoding="utf-8")
    old = "\n[steps]\n"
    assert old in text
    with pytest.raises(ValueError, match=r"\[steps\]: the forms are .*'extra'"):
        coupling.load_wording(
            text.replace(old, old + "extra = words no check uses\n"), coupling.COUPLINGS
        )
