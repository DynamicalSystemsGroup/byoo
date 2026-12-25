"""Mission R-11, with a coupling declared (WP5c R-30; unit U13): exactly the findings the law names change.

On a pairing that declares a coupling, the findings with the declaration in force and with it removed differ
in exactly the rules the declaration names (a threshold, CC-3; a ladder, CC-4), at the statuses it names, each
finding saying which law fired and at which status (CC-7d); a rule the declaration does not name has the
identical findings with and without it, at every status of the set.

Each claim is shown by a case that must change and a case that must not, and by a planted defect it catches:

- the pairs are U12's (`factors_pairs.py`: the shelf domain with WP5a's process pairing, and `garden`), each
  with one threshold and one ladder declared on two of its rules; the check is `exact_coupling_fixtures.py`,
  with the expected tier of every named rule at every status written out by hand (it does not ask the evaluator);
- the sampling is `random.Random(SEED)`: one uniform assignment per status, then mixed ones; each assignment is
  listed (`pytest -s`) and is run against every subset of the declarations, so the named set is the subset's;
- the check is non-vacuous: every named rule differs at some status and is identical at another, the ladder
  lowers a finding and not only drops it, and the un-named rules have findings that stand through every change;
- each planted defect (a scratch copy of the base under `tmp_path`; the real `src/byoo` is never written) is
  caught by the same probe that passes the real base: a declaration that also changes an un-named rule, a
  threshold off by one, a finding that does not say which law fired, a law that leaks to another rule.

The SCAT clause (same check on SCAT's declarations over the corpus, with the findings in force equal to the
goldens of U0) waits on WP5c-U4 and is skipped until `scat_tools/coupling.py` exists; see the end of this file.
"""

import configparser
import gzip
import json
import os
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest
from exact_coupling_fixtures import (
    CONFIG,
    INVALID,
    INVENTED,
    LAW_NOT_SAID,
    N_RANDOM,
    OUTSIDE_LAW,
    PAIR_NAMES,
    REMOVED_DIFFERS,
    SEED,
    STATUS_READ,
    UNNAMED_CHANGED,
    build,
    run_check,
    run_in_force,
    sample_assignments,
)
from factors_scratch import REAL_SRC, copy_base, plant

HERE = Path(__file__).resolve().parent
TESTS = HERE.parent
ROOT = TESTS.parent
FIXTURES = HERE / "exact_coupling_fixtures.py"


def run_probe_on(root: Path, pair: str) -> dict:
    """The probe in a fresh interpreter whose `byoo` is the one under `root`."""
    done = subprocess.run(
        [sys.executable, str(FIXTURES), str(root), pair],
        check=False,
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def listing(report: dict) -> str:
    lines = [f"pair {report['pair']}, seed {report['seed']}, statuses {report['statuses']}"]
    lines += [f"  assignment {i}: {json.dumps(a)}" for i, a in enumerate(report["assignments"])]
    lines += [f"  declarations run: {s}" for s in report["subsets"]]
    return "\n".join(lines)


@pytest.fixture(scope="module", params=PAIR_NAMES)
def report(request) -> dict:
    return run_probe_on(REAL_SRC, request.param)


# --- the real base ------------------------------------------------------------------------------------------


def test_exact_coupling_only_the_named_findings_change(report):
    print(listing(report))
    assert report["base"] == str(REAL_SRC / "byoo"), "the probe must run on the real base"
    assert report["violations"] == [], listing(report)


def test_exact_coupling_the_check_is_not_vacuous(report):
    s = report["sensitivity"]
    assert s["removed findings"] > 0
    assert s["findings of un-named rules"] > 0, "un-named rules must have findings that stand"
    for rule, t in s["by named rule"].items():
        assert t["differs"] > 0, f"{rule}: a case that must change never changed"
        assert t["same"] > 0, f"{rule}: a case that must not change never occurred"
        assert t["dropped"] > 0, f"{rule}: the law never silenced a finding"
    ladders = [c[2] for c in CONFIG[report["pair"]]["couplings"] if c[1] == "ladder"]
    for rule in ladders:
        assert s["by named rule"][rule]["lowered"] > 0, f"{rule}: the ladder never lowered a tier"
    assert len(report["assignments"]) == len(report["statuses"]) + N_RANDOM
    assert report["seed"] == SEED


def test_exact_coupling_the_listed_assignments_are_the_ones_that_ran(report):
    b = build(report["pair"])
    assert report["assignments"] == sample_assignments(b, random.Random(SEED))
    uniform = [a for a in report["assignments"] if len(set(a.values())) == 1]
    assert {next(iter(a.values())) for a in uniform} == set(report["statuses"])


@pytest.mark.parametrize("name", PAIR_NAMES)
def test_exact_coupling_in_process_agrees_with_the_probe(name):
    """The same check called in this interpreter (the base is the installed one) reports no violation."""
    got = run_check(name)
    assert got["base"] == str(REAL_SRC / "byoo")
    assert got["violations"] == []


@pytest.mark.parametrize("name", PAIR_NAMES)
def test_exact_coupling_the_declarations_are_well_formed(name):
    """The declaration the check puts in force is a valid one (CC-9): the check is not run on a refused one."""
    from byoo.coupling import verify_couplings

    b = build(name)
    assert verify_couplings(b.couplings, b.facts) == ()
    assert {c.kind for c in b.couplings} == {"threshold", "ladder"}


# --- one case, read off by hand -----------------------------------------------------------------------------


def test_exact_coupling_shelf_one_case_with_the_diff_written_out():
    """Every book at `checked`: the ladder lowers LIB-SHELF from gate to advisory (a change), the threshold on
    LIB-GENRE is in force and gives its own tier (no change), the un-named LIB-UNIQUE is untouched."""
    from byoo.domain import run

    b = build("shelf-lab")
    at = dict.fromkeys(b.bearing, "checked")
    removed = run(b.registry, b.pair.domain, b.records)
    found, graded, _ = run_in_force(b, b.couplings, at)

    def rows(fs):
        return {(f.rule, f.record): f.tier for f in fs}

    r, f = rows(removed), rows(found)
    changed = {k: (r[k], f.get(k)) for k in r if f.get(k) != r[k]}
    assert changed == {
        ("LIB-SHELF", "b2"): ("gate", "advisory"),
        ("LIB-SHELF", "b4"): ("gate", "advisory"),
    }
    assert {k for k in r if k[0] == "LIB-GENRE"} == {k for k in f if k[0] == "LIB-GENRE"} != set()
    assert (
        {k: v for k, v in r.items() if k[0] == "LIB-UNIQUE"}
        == {k: v for k, v in f.items() if k[0] == "LIB-UNIQUE"}
        != {}
    )
    for rec in ("b2", "b4"):
        (g,) = graded[("LIB-SHELF", rec)]
        assert (g.law, g.status, g.tier) == ("CPL-SHELF", "checked", "advisory")
    # at `open` the same declarations silence both rules' findings and still change nothing else
    at_open = dict.fromkeys(b.bearing, "open")
    found_open, _, _ = run_in_force(b, b.couplings, at_open)
    gone = {k for k in r if k not in rows(found_open)}
    assert gone == {k for k in r if k[0] in ("LIB-GENRE", "LIB-SHELF")}
    assert {k for k in rows(found_open)} == {k for k in r if k[0] == "LIB-UNIQUE"}


# --- the check catches a planted defect ---------------------------------------------------------------------

EVAL = "byoo/coupling/evaluate.py"


def lines(*ls: str) -> str:
    return "\n".join(ls) + "\n"


# (name, the edits to the scratch copy of evaluate.py, the kinds of violation the probe must report)
PLANTED = [
    (
        "declaration drops an un-named rule when a threshold is declared",
        [
            (
                EVAL,
                "            return Graded(f.constraint, f.record, own)  # CC-8(d), CC-1: no status read\n",
                lines(
                    "            if self._threshold:  # planted",
                    "                return None",
                    "            return Graded(f.constraint, f.record, own)",
                ),
            )
        ],
        {UNNAMED_CHANGED},
    ),
    (
        "declaration lowers an un-named rule when a ladder is declared",
        [
            (
                EVAL,
                "            return Graded(f.constraint, f.record, own)  # CC-8(d), CC-1: no status read\n",
                lines(
                    "            return Graded(  # planted",
                    "                f.constraint, f.record, self.facts.tiers.names[-1] if self._ladder else own",
                    "            )",
                ),
            )
        ],
        {UNNAMED_CHANGED},
    ),
    (
        "law leaks: an un-named rule is graded by another rule's threshold",
        [
            (
                EVAL,
                "        th = self._threshold.get(f.constraint)\n",
                lines(
                    "        th = self._threshold.get(f.constraint) or next(  # planted",
                    "            iter(self._threshold.values()), None",
                    "        )",
                ),
            )
        ],
        {
            STATUS_READ
        },  # on a pair whose un-named rule also finds on a record with no status, only this
    ),
    (
        "threshold off by one: silent at the status it names",
        [
            (
                EVAL,
                "        if rank < sset.rank(th.threshold):  # CC-8(c)\n",
                "        if rank <= sset.rank(th.threshold):  # planted\n",
            )
        ],
        {OUTSIDE_LAW},
    ),
    (
        "ladder finding does not say which law fired",
        [
            (
                EVAL,
                "            return Graded(f.constraint, f.record, rung.tier, ld.id, status, ld.reason)\n",
                "            return Graded(f.constraint, f.record, rung.tier, None, status, ld.reason)\n",
            )
        ],
        {LAW_NOT_SAID},
    ),
]


@pytest.mark.parametrize("name", PAIR_NAMES)
def test_exact_coupling_control_unplanted_scratch_copy_is_clean(tmp_path, name):
    root = copy_base(tmp_path)
    got = run_probe_on(root, name)
    assert got["base"] == str(root / "byoo"), "the probe must run on the scratch copy"
    assert got["violations"] == []


@pytest.mark.parametrize("name", PAIR_NAMES)
@pytest.mark.parametrize(("what", "edits", "kinds"), PLANTED, ids=[p[0] for p in PLANTED])
def test_exact_coupling_planted_defect_is_caught(tmp_path, name, what, edits, kinds):
    root = copy_base(tmp_path)
    plant(root, edits)
    got = run_probe_on(root, name)
    assert got["base"] == str(root / "byoo")
    seen = {v["kind"] for v in got["violations"]}
    assert kinds <= seen, (what, seen)
    assert INVENTED not in seen and REMOVED_DIFFERS not in seen and INVALID not in seen, seen
    first = got["violations"][0]
    print(f"{name}: {what}: {len(got['violations'])} violations; first: {first}")
    # the defect is in the scratch copy only
    assert (root / EVAL).read_text() != (REAL_SRC / EVAL).read_text()
    assert "planted" not in (REAL_SRC / EVAL).read_text()


# --- the SCAT clause ----------------------------------------------------------------------------------------

SCAT_SRC = ROOT / "packages" / "scat-tools" / "src"
SCAT_COUPLING = SCAT_SRC / "scat_tools" / "coupling.py"
GOLDEN = TESTS / "coupling" / "golden"
CAPTURE = TESTS / "coupling" / "capture_findings.py"
U4_MERGED = SCAT_COUPLING.is_file()
FULL_TIER = os.environ.get("BYOO_FULL") == "1"
SCAT_SKIP = (
    "WP5c-U4 has not merged"
    if not U4_MERGED
    else None
    if FULL_TIER
    else "slow (about 74 s): runs under scripts/check.sh --full, BYOO_FULL=1"
)
needs_u4 = pytest.mark.skipif(SCAT_SKIP is not None, reason=SCAT_SKIP or "")

# The rules SCAT's status behaviour names at the baseline (`rules.ini` status_form keys at `dev` 770df442:
# eleven graded by status and the one that exists only from the top status; `SCAT-FIELD` also carries the
# field thresholds of `requiredFrom`). U4's declarations must name these and no other rule.
SCAT_NAMED = frozenset(
    {
        "SCAT-FIELD",
        "SCAT-ATTR",
        "SCAT-NOEDGES",
        "SCAT-TABLE-HEADER",
        "SCAT-TABLE-ROW",
        "SCAT-TABLE-TYPE",
        "SCAT-TABLE-LAYERS",
        "SCAT-END-NOLINK",
        "SCAT-END-NOPAGE",
        "SCAT-END-NOTNODE",
        "SCAT-LINK-NOTINTABLE",
        "SCAT-STATEMENT",
    }
)
NUMERIC = (
    "line",
    "column",
    "repeat",
)  # fields the golden format leaves as numbers, not string indexes


def capture_into(src_root: Path, out: Path) -> None:
    """U0's capture (`tests/coupling/capture_findings.py`) over the corpus, run in a fresh interpreter whose
    `scat_tools` is the one under `src_root`; one file per golden, written to `out`."""
    code = (
        "import importlib.util, os, sys\n"
        "root, path, out = sys.argv[1:4]\n"
        "sys.path.insert(0, root)\n"
        "sys.path.append(os.path.join(os.path.dirname(path), os.pardir, 'support'))  # the capture's helper\n"
        "import scat_tools\n"
        "assert scat_tools.__file__.startswith(root), scat_tools.__file__\n"
        "spec = importlib.util.spec_from_file_location('capture_findings', path)\n"
        "mod = importlib.util.module_from_spec(spec)\n"
        "sys.modules['capture_findings'] = mod\n"
        "spec.loader.exec_module(mod)\n"
        "for name, data in mod.capture().items():\n"
        "    open(out + '/' + name, 'wb').write(data)\n"
    )
    out.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(
        [sys.executable, "-c", code, str(src_root), str(CAPTURE), str(out)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stderr


def decode(data: bytes) -> list[Counter]:
    """A golden file as one counter of findings per row (a call or a vault), strings resolved. Each capture
    tables its strings in its own first-seen order, so only decoded rows compare across captures."""
    doc = json.loads(gzip.decompress(data))
    strings, fields = doc["strings"], doc["fields"]
    numeric = {fields.index(n) for n in NUMERIC}
    return [
        Counter(
            tuple(
                v if (i in numeric or type(v) is not int) else strings[v] for i, v in enumerate(f)
            )
            for f in row
        )
        for row in doc["rows"]
    ]


def differing_rules(base: list[Counter], other: list[Counter]) -> Counter:
    """For each rule, the number of rows (calls, vaults) in which its findings differ between the two."""
    out: Counter = Counter()
    for a, b in zip(base, other, strict=True):
        if a == b:
            continue
        rules = {f[0] for f in (a - b) + (b - a)}
        out.update(rules)
    return out


def read_ini(path: Path) -> configparser.ConfigParser:
    """`coupling.ini` read the way SCAT's reader does: `=` only, `#` comments, no interpolation."""
    ini = configparser.ConfigParser(
        interpolation=None, delimiters=("=",), comment_prefixes=("#",), inline_comment_prefixes=None
    )
    ini.optionxform = str
    ini.read(path, encoding="utf-8")
    return ini


def scat_coupling_ini(src: Path) -> Path:
    inis = list((src / "scat_tools").rglob("coupling.ini"))
    assert len(inis) == 1, f"expected one coupling.ini under scat_tools, found {inis}"
    return inis[0]


def scat_declared_rules() -> set[str]:
    """The rule ids the declarations name: the `constraint` of each section that is a rule and not a `field:`
    requirement (the field requirements are the rule SCAT-FIELD's, which a ladder names as well)."""
    ini = read_ini(scat_coupling_ini(SCAT_SRC))
    return {
        sec["constraint"]
        for sec in ini.values()
        if "constraint" in sec and not sec["constraint"].startswith("field:")
    }


def scat_without_declarations(dest: Path) -> Path:
    """A scratch copy of scat_tools in which no coupling is in force; returns the root to put first on
    `sys.path`. The package on `dev` is never written.

    `coupling.ini` keeps `[fields]` (the own tier of a field requirement, which the TBox needs) and the
    section of every field requirement, each moved to the least status (`stub`), which is "in force at every
    status" and so no coupling; every other section (the ladders, the thresholds of rules) is removed."""
    import shutil

    root = dest / "src"
    shutil.copytree(
        SCAT_SRC / "scat_tools", root / "scat_tools", ignore=shutil.ignore_patterns("__pycache__")
    )
    shutil.copytree(
        SCAT_SRC.parent / "ontology", dest / "ontology"
    )  # the TBox is read from beside src/
    shutil.copytree(
        SCAT_SRC.parent / "contracts", dest / "contracts"
    )  # and the lifecycle document, which the process instance (read for the fix steps) is built from
    path = scat_coupling_ini(root)
    ini = read_ini(path)
    for name in ini.sections():
        if name in ("fields", "steps") or ini[name].get("kind") in ("wording", "status-words"):
            continue  # not couplings: the words of a text (WP5c-U6), which are in force whatever the couplings
        if "field" in ini[name]:
            ini[name]["from"] = "stub"
        else:
            ini.remove_section(name)
    with path.open("w", encoding="utf-8") as f:
        f.write("# declarations removed by tests/factors/test_exact_coupling.py\n")
        ini.write(f)
    return root


@needs_u4
def test_exact_coupling_scat_declarations_name_the_baseline_rules():
    assert scat_declared_rules() == SCAT_NAMED


@pytest.fixture(scope="module")
def scat_captures(tmp_path_factory):
    base = tmp_path_factory.mktemp("scat")
    in_force, removed = base / "in-force", base / "removed"
    capture_into(SCAT_SRC, in_force)
    capture_into(scat_without_declarations(base / "scratch"), removed)
    return in_force, removed


@needs_u4
def test_exact_coupling_scat_findings_in_force_equal_todays(scat_captures):
    """Findings with the declarations in force equal the goldens of U0 (taken at `dev` before the first SCAT
    edit), file by file, byte for byte."""
    in_force, _ = scat_captures
    names = sorted(p.name for p in GOLDEN.iterdir())
    assert sorted(p.name for p in in_force.iterdir()) == names
    for name in names:
        assert (in_force / name).read_bytes() == (GOLDEN / name).read_bytes(), name


@needs_u4
def test_exact_coupling_scat_only_the_named_rules_differ_when_removed(scat_captures):
    """With the declarations removed, the findings that differ over the corpus, at every status, are those of
    the rules the declarations name, and each such rule is changed somewhere (the check is not vacuous)."""
    _, removed = scat_captures
    named = scat_declared_rules()
    seen: Counter = Counter()
    for golden in sorted(GOLDEN.glob("*.json.gz")):
        got = differing_rules(
            decode(golden.read_bytes()), decode((removed / golden.name).read_bytes())
        )
        print(f"{golden.name}: rows differing by rule {dict(sorted(got.items()))}")
        assert set(got) <= named, (
            f"{golden.name}: differ outside the named rules: {set(got) - named}"
        )
        seen.update(got)
    assert {"SCAT-FIELD", "SCAT-NOEDGES"} <= set(seen), seen
    assert len(set(seen) & named) >= 3, seen
    unchanged = named - set(seen)
    print(f"named rules never changed over the corpus: {sorted(unchanged)}")
