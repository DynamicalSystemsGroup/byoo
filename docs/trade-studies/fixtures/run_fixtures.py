"""Runs check_studies.py on the good fixture and on every defective one (WP2 R-15).

The defective fixtures are made from the good one by one named edit each, in a scratch directory,
so each is one defect and the good one stays the single source. Each must make the checker exit
non-zero with a FAIL line of the expected rule and message; the good one must pass.

Run: uv run python docs/trade-studies/fixtures/run_fixtures.py [--show] [--keep DIR] [NAME ...]
  --show    print the checker output of every case
  --keep D  write each defective fixture under D/<name>/ and stop (to run the checker by hand)
Exit status is non-zero when a defect goes undetected or the good fixture fails.
"""

import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKER = HERE.parent / "check_studies.py"
GOOD = HERE / "good"
STUDY, SCRIPT, README = "ts1-fixture.md", "ts1_scoring.py", "README.md"


def sub(files, name, old, new="", count=1):
    text = files[name]
    if old not in text:
        raise SystemExit(f"fixture edit target not found in {name}: {old!r}")
    files[name] = text.replace(old, new) if count == 0 else text.replace(old, new, count)


def drop_line(files, name, containing):
    lines = files[name].split("\n")
    keep = [x for x in lines if containing not in x]
    if len(keep) == len(lines):
        raise SystemExit(f"no line containing {containing!r} in {name}")
    files[name] = "\n".join(keep)


# name -> (edit, (rule, message substring), extra checker arguments)
CASES = {}


def case(name, rule, text, args=()):
    def deco(fn):
        CASES[name] = (fn, (rule, text), tuple(args))
        return fn

    return deco


@case("missing-heading", "R-1", "Robustness")
def _(f):
    drop_line(f, STUDY, "## Robustness")


@case("misordered-headings", "R-1", "order")
def _(f):
    sub(f, STUDY, "## Result", "## @@")
    sub(f, STUDY, "## Scores and reasons", "## Result")
    sub(f, STUDY, "## @@", "## Scores and reasons")


@case("one-alternative", "R-2", "at least two")
def _(f):
    drop_line(f, STUDY, "| B | Own rule catalogue")


@case("no-reuse-as-is", "R-2", "reuse as is")
def _(f):
    sub(f, STUDY, "| reuse as is |", "| reuse with modification |")


@case("no-version", "R-2", "version")
def _(f):
    sub(f, STUDY, "example 1.0.0 |", "example |")


@case("no-build-and-no-reason", "R-2", "No build alternative")
def _(f):
    sub(f, STUDY, "| build |", "| reuse as is |")


@case("stability-field-empty", "R-3", "Released")
def _(f):
    sub(f, STUDY, "1.0.0 on 2026-06-01, quarterly", "")


@case("stability-row-missing", "R-3", "no stability record for A")
def _(f):
    drop_line(f, STUDY, "| A | 1.0.0 on")


@case("stability-date-bad", "R-3", "Accessed")
def _(f):
    sub(f, STUDY, "| 2026-12-20 | `uv run", "| yesterday | `uv run")


@case("install-not-pinned", "R-3", "Install")
def _(f):
    sub(f, STUDY, "--with example==1.0.0", "--with example")


@case("weights-not-sum-to-one", "R-4", "sum")
def _(f):
    sub(f, STUDY, "| 0.25 | oracle |", "| 0.30 | oracle |")


@case("weight-not-positive", "R-4", "positive")
def _(f):
    sub(f, STUDY, "| 0.25 | oracle |", "| 0.30 | oracle |")
    sub(f, STUDY, "| 0.05 | other |", "| 0.00 | other |")


@case("unknown-cited-id", "R-4", "X-999")
def _(f):
    sub(f, STUDY, "mission G3, mission R-4", "mission G3, X-999, mission R-4")


@case("unqualified-mission-id", "R-4", "R-12")
def _(f):
    sub(f, STUDY, "| mission R-12 |", "| R-12 |")


@case("unknown-mission-goal", "R-4", "G9")
def _(f):
    sub(f, STUDY, "mission G3,", "mission G9,")


@case("unknown-review-item", "R-4", "K9")
def _(f):
    sub(f, STUDY, "review K5", "review K9")


@case("empty-cites", "R-4", "cites")
def _(f):
    sub(f, STUDY, "| review K5 |", "|  |")


@case("criterion-kind-missing", "R-4", "reversibility")
def _(f):
    sub(f, STUDY, "| reversibility |", "| other |")


@case("no-gates-line", "R-4", "Gates")
def _(f):
    drop_line(f, STUDY, "Gates:")


@case("weights-not-marked-aces", "R-4", "ACE")
def _(f):
    drop_line(f, STUDY, "the ACE's to change")


@case("uncited-evidence-id", "R-5", "X-5")
def _(f):
    sub(f, STUDY, "X-1 to X-12", "X-1 to X-4", count=0)


@case("no-question-line", "R-5", "Question:")
def _(f):
    drop_line(f, STUDY, "Question: TS-1")


@case("score-table-differs-from-script", "R-6", "scores differs")
def _(f):
    sub(f, STUDY, "requiredFrom needs a SPARQL constraint", "requiredFrom is easy")


@case("cell-without-reason", "R-6", "reason")
def _(f):
    sub(f, STUDY, "| 4: reports are graphs that sort |", "| 4 |")


@case("script-weights-invalid", "R-6", "invalid study")
def _(f):
    sub(f, SCRIPT, '"Diff-ability of results", 0.05', '"Diff-ability of results", 0.06')


@case("script-missing", "R-6", "script")
def _(f):
    del f[SCRIPT]


@case("script-line-missing", "R-6", "Script:")
def _(f):
    drop_line(f, STUDY, "Script: ts1_scoring.py")


@case("no-robustness-verdict", "R-7", "Robustness verdict")
def _(f):
    drop_line(f, STUDY, "Robustness verdict:")


@case("verdict-not-last", "R-7", "Robustness verdict")
def _(f):
    sub(f, STUDY, "then B leads.", "then B leads.\n\nMore text after the verdict.")


@case("robustness-block-missing", "R-7", "robustness")
def _(f):
    drop_line(f, STUDY, "<!-- robustness:begin -->")


@case("decision-line-decided", "R-8", "Decision")
def _(f):
    sub(f, STUDY, "Decision: pending", "Decision: A")


@case("decided-wording", "R-8", "decided")
def _(f):
    sub(f, STUDY, "highest weighted score", "the ACE decided on A")


@case("recommendation-wording-missing", "R-8", "recommendation")
def _(f):
    sub(
        f,
        STUDY,
        "This is a recommendation, not a decision: the ACE decides, and records",
        "Notes: records",
    )


@case("revisit-trigger-missing", "R-8", "trigger")
def _(f):
    sub(f, STUDY, "| ANT needs fewer than three rule tiers |", "|  |")


@case("loser-not-listed", "R-8", "B")
def _(f):
    drop_line(f, STUDY, "| B | not recommended")


@case("source-bad-form", "R-9", "form")
def _(f):
    sub(f, STUDY, "https://example.org/validator/repo", "example.org/validator/repo")


@case("fewer-than-two-sources", "R-9", "at least 2")
def _(f):
    drop_line(f, STUDY, "https://example.org/validator/repo")


@case("source-without-access-date", "R-9", "access")
def _(f):
    sub(f, STUDY, "validator/releases accessed 2026-12-20", "validator/releases")


@case("repo-path-does-not-resolve", "R-9", "does not resolve")
def _(f):
    sub(f, STUDY, "ontology/scat.ttl", "ontology/no-such-file.ttl")


@case("index-lacks-file", "R-13", "ts1_scoring.py")
def _(f):
    drop_line(f, README, "ts1_scoring.py")


@case("index-unlisted-extra-file", "R-13", "extra.txt")
def _(f):
    f["extra.txt"] = "x\n"


@case("index-command-missing", "R-13", "ts9_scoring.py")
def _(f):
    sub(f, README, "good/ts1_scoring.py --check", "good/ts9_scoring.py --check")


@case("index-status-missing", "R-13", "pending the ACE")
def _(f):
    sub(f, README, "pending the ACE's decision", "settled")


@case("non-stdlib-import", "R-14", "numpy")
def _(f):
    sub(f, SCRIPT, "import tradelib", "import numpy\nimport tradelib")


@case("storage-items-missing", "R-12", "source content")
def _(f):
    sub(f, STUDY, "Question: TS-1", "Question: TS-2")


@case("joint-consistency-missing", "R-11", "joint-consistency.md", args=["--require-joint"])
def _(f):
    pass


def materialise(files, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (dest / name).write_text(text)


def good_files():
    return {p.name: p.read_text() for p in sorted(GOOD.iterdir()) if p.is_file()}


def run_checker(root, args=()):
    cmd = [sys.executable, str(CHECKER), "--root", str(root), *args]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    return p.returncode, p.stdout + p.stderr


def run_case(name):
    edit, (rule, text), args = CASES[name]
    files = good_files()
    edit(files)
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "root"
        materialise(files, root)
        code, out = run_checker(root, args)
    fails = [x for x in out.splitlines() if x.startswith(f"FAIL {rule} ")]
    hit = any(text.lower() in x.lower() for x in fails)
    ok = code != 0 and hit and "checker error" not in out
    return name, ok, code, out, rule, text


def run_empty():
    with tempfile.TemporaryDirectory() as d:
        c1, o1 = run_checker(d)
        c2, o2 = run_checker(d, ["--allow-empty"])
    ok = c1 != 0 and "no studies yet" in o1 and c2 == 0 and "no studies yet" in o2
    return (
        "empty-root",
        ok,
        (c1, c2),
        o1 + o2,
        "-",
        "no studies yet; exit 0 only with --allow-empty",
    )


def main(argv):
    show = "--show" in argv
    argv = [a for a in argv if a != "--show"]
    if argv[:1] == ["--keep"]:
        dest = Path(argv[1])
        for name, (edit, _, _) in CASES.items():
            files = good_files()
            edit(files)
            materialise(files, dest / name)
        print(f"{len(CASES)} defective fixtures written under {dest}")
        return 0
    names = [a for a in argv if a in CASES] or list(CASES)
    results = []
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "good"
        materialise(good_files(), root)
        code, out = run_checker(root)
        print(f"good: exit {code}: {'GREEN' if code == 0 else 'NOT GREEN'}")
        if show or code != 0:
            print(out)
    bad = code != 0
    gcode = code
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(run_case, names))
    if not argv:
        results.append(run_empty())
    for name, ok, code, out, rule, text in results:
        status = "RED (detected)" if ok else "NOT DETECTED"
        print(f"{name}: exit {code}: expected {rule} '{text}': {status}")
        if show or not ok:
            print(re.sub(r"^", "    ", out, flags=re.MULTILINE))
        bad = bad or not ok
    detected = sum(1 for r in results if r[1])
    print(
        f"{detected} of {len(results)} defects detected; good fixture "
        f"{'passes' if gcode == 0 else 'FAILS'}"
    )
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
