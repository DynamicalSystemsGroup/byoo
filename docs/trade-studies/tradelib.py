"""Shared scoring library for the WP2 trade studies. Standard library only (WP2 R-14).

A study's scoring script holds its criteria, weights, scores and reasons, validates them, and
renders the tables that sit in the study between marked lines:

    <!-- scores:begin -->       the scores table, one reasoned cell per alternative and criterion
    <!-- scores:end -->
    <!-- result:begin -->       the weighted totals and the rank
    <!-- result:end -->
    <!-- robustness:begin -->   the weight sweep, random-weight and score-error runs, the most
    <!-- robustness:end -->     uncertain cell varied

Minimal script (see docs/trade-studies/fixtures/good/ts1_scoring.py):

    import sys
    import tradelib

    STUDY = tradelib.make_study(
        criteria=[("C1", "Fit to SCAT", 0.6), ("C2", "Reversibility", 0.4)],
        alternatives=[("A", "Existing validator"), ("B", "Own rules")],
        scores={"A": [(5, "reason"), (3, "reason")], "B": [(2, "reason"), (4, "reason")]},
    )

    if __name__ == "__main__":
        sys.exit(
            tradelib.run_cli(
                STUDY, "ts1-conformance-engine.md", uncertain=("B", "C2", [3, 4, 5])
            )
        )

Run modes of the script (`run_cli`): no argument prints the blocks; `--check` regenerates them and
diffs them with the study (exit 1 on any difference or missing marker); `--write` splices them into
the study. The study path is relative to the script when not absolute.

Scores are integers 1 to 5, higher better. Random runs use random.Random with fixed seeds, and
Dirichlet(1) weights come from random.gammavariate, so every number is reproducible.
"""

import difflib
import random
import sys
from collections import namedtuple
from pathlib import Path

Criterion = namedtuple("Criterion", "id name weight")
Alternative = namedtuple("Alternative", "id name")
Study = namedtuple("Study", "criteria alternatives scores")

DEFAULT_DRAWS = 50_000
DEFAULT_SEED = 0
SWEEP_MAX = 0.8
SWEEP_STEPS = 800  # steps of 0.001 from 0 to 0.8
BLOCKS = ("scores", "result", "robustness")
TIE = 1e-12


class ValidationError(ValueError):
    """The study's criteria, weights or scores break a rule."""


def make_study(criteria, alternatives, scores):
    """criteria: [(id, name, weight)]; alternatives: [(id, name)];
    scores: {alt id: [(score, reason), ...] in criteria order}."""
    return Study(
        [Criterion(*c) for c in criteria],
        [Alternative(*a) for a in alternatives],
        {k: [tuple(cell) for cell in v] for k, v in scores.items()},
    )


def validate(study):
    problems = []
    crits, alts = study.criteria, study.alternatives
    if len(crits) < 2:
        problems.append("at least two criteria are needed")
    for label, ids in (
        ("criterion", [c.id for c in crits]),
        ("alternative", [a.id for a in alts]),
    ):
        for i in sorted({x for x in ids if ids.count(x) > 1}):
            problems.append(f"duplicate {label} id {i}")
    if len(alts) < 2:
        problems.append("at least two alternatives are needed")
    for c in crits:
        if not isinstance(c.weight, (int, float)) or isinstance(c.weight, bool) or c.weight <= 0:
            problems.append(f"weight of {c.id} must be positive, got {c.weight!r}")
    try:
        total = sum(c.weight for c in crits)
        if abs(total - 1.0) > 1e-9:
            problems.append(f"weights must sum to 1, they sum to {total!r}")
    except TypeError:
        pass
    for a in alts:
        cells = study.scores.get(a.id)
        if cells is None:
            problems.append(f"no scores for alternative {a.id}")
            continue
        if len(cells) != len(crits):
            problems.append(f"{a.id} needs {len(crits)} scores, has {len(cells)}")
            continue
        for c, cell in zip(crits, cells):
            where = f"{a.id} on {c.id}"
            score, reason = cell
            if not isinstance(score, int) or isinstance(score, bool):
                problems.append(f"score of {where} must be an integer, got {score!r}")
            elif not 1 <= score <= 5:
                problems.append(f"score of {where} must be 1 to 5, got {score}")
            if not isinstance(reason, str) or not reason.strip():
                problems.append(f"{where} needs a reason")
            elif "|" in reason or "\n" in reason:
                problems.append(f"reason of {where} must not hold a pipe or a newline")
    for k in study.scores:
        if k not in [a.id for a in alts]:
            problems.append(f"scores for unknown alternative {k}")
    if problems:
        raise ValidationError("; ".join(problems))


def _matrix(study):
    return [[cell[0] for cell in study.scores[a.id]] for a in study.alternatives]


def _weights(study):
    return [c.weight for c in study.criteria]


def _totals(matrix, weights):
    return [sum(s * w for s, w in zip(row, weights)) for row in matrix]


def _argmax(values):
    best = 0
    for i, v in enumerate(values):
        if v > values[best] + TIE:
            best = i
    return best


def totals(study):
    t = _totals(_matrix(study), _weights(study))
    return {a.id: v for a, v in zip(study.alternatives, t)}


def winner(study):
    ids = [a.id for a in study.alternatives]
    return ids[_argmax(_totals(_matrix(study), _weights(study)))]


def weight_sweep(study, max_weight=SWEEP_MAX, step=0.001):
    """One weight at a time, the others rescaled in proportion. Returns
    {criterion id: [(weight, winner id), ...]}, the first entry at weight 0 and one more
    wherever the winner changes."""
    ids = [a.id for a in study.alternatives]
    matrix, base = _matrix(study), _weights(study)
    n = round(max_weight / step)
    out = {}
    for i, c in enumerate(study.criteria):
        points, prev = [], None
        for k in range(n + 1):
            wi = round(k * step, 10)
            scale = (1 - wi) / (1 - base[i])
            ws = [w * scale for w in base]
            ws[i] = wi
            win = ids[_argmax(_totals(matrix, ws))]
            if win != prev:
                points.append((wi, win))
                prev = win
        out[c.id] = points
    return out


def _dirichlet(rng, n):
    g = [rng.gammavariate(1.0, 1.0) for _ in range(n)]
    s = sum(g)
    return [x / s for x in g]


def _shares(study, counts, draws):
    return {a.id: counts[i] / draws for i, a in enumerate(study.alternatives)}


def random_weight_shares(study, draws=DEFAULT_DRAWS, seed=DEFAULT_SEED):
    """Share of Dirichlet(1) weight draws each alternative wins, scores as given."""
    rng = random.Random(seed)
    matrix, n = _matrix(study), len(study.criteria)
    counts = [0] * len(study.alternatives)
    for _ in range(draws):
        counts[_argmax(_totals(matrix, _dirichlet(rng, n)))] += 1
    return _shares(study, counts, draws)


def score_error_shares(study, draws=DEFAULT_DRAWS, seed=DEFAULT_SEED, random_weights=False):
    """Share of draws each alternative wins when every cell moves by -1, 0 or +1 (kept within 1
    to 5), at the base weights or, with random_weights, at Dirichlet(1) weights."""
    rng = random.Random(seed)
    matrix, base, n = _matrix(study), _weights(study), len(study.criteria)
    counts = [0] * len(study.alternatives)
    for _ in range(draws):
        pert = [[min(5, max(1, s + rng.randint(-1, 1))) for s in row] for row in matrix]
        w = _dirichlet(rng, n) if random_weights else base
        counts[_argmax(_totals(pert, w))] += 1
    return _shares(study, counts, draws)


def cell_variation(study, alt_id, crit_id, values):
    """Vary one cell over values. Returns [(value, totals by alt id, winner id)]."""
    ids = [a.id for a in study.alternatives]
    ai = ids.index(alt_id)
    ci = [c.id for c in study.criteria].index(crit_id)
    base, w = _matrix(study), _weights(study)
    out = []
    for v in values:
        m = [list(r) for r in base]
        m[ai][ci] = v
        t = _totals(m, w)
        out.append((v, dict(zip(ids, t)), ids[_argmax(t)]))
    return out


def _alt_label(a):
    return f"{a.id} {a.name}"


def _crit_label(c):
    return f"{c.id} {c.name}"


def render_scores(study):
    validate(study)
    head = ["Criterion", "Weight"] + [_alt_label(a) for a in study.alternatives]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for i, c in enumerate(study.criteria):
        cells = [
            f"{study.scores[a.id][i][0]}: {study.scores[a.id][i][1]}" for a in study.alternatives
        ]
        lines.append("| " + " | ".join([_crit_label(c), f"{c.weight:.3f}"] + cells) + " |")
    return "\n".join(lines)


def render_result(study):
    validate(study)
    t = totals(study)
    lines = ["| Alternative | Weighted score | Rank |", "|---|---|---|"]
    for a in study.alternatives:
        rank = 1 + sum(1 for b in study.alternatives if t[b.id] > t[a.id] + TIE)
        name, score = _alt_label(a), f"{t[a.id]:.2f}"
        if rank == 1:
            name, score = f"**{name}**", f"**{score}**"
        lines.append(f"| {name} | {score} | {rank} |")
    return "\n".join(lines)


def _pct(shares, study):
    return "; ".join(f"{a.id} {100 * shares[a.id]:.1f}%" for a in study.alternatives)


def render_robustness(study, uncertain=None, draws=DEFAULT_DRAWS, seed=DEFAULT_SEED):
    validate(study)
    names = {a.id: a.name for a in study.alternatives}
    base = winner(study)
    out = [
        f"Winner at the base weights: {base} {names[base]}.",
        "",
        (
            "One weight at a time (the weight of one criterion from 0.00 to "
            f"{SWEEP_MAX:.2f} in steps of 0.001, the others rescaled in proportion); "
            "the winner from each weight on:"
        ),
        "",
    ]
    for c in study.criteria:
        pts = weight_sweep(study)[c.id]
        out.append(f"- {_crit_label(c)}: " + "; ".join(f"{w:.2f} {win}" for w, win in pts))
    out += [
        "",
        f"Random weights (Dirichlet(1), {draws} draws, seed {seed}): "
        + _pct(random_weight_shares(study, draws, seed), study)
        + ".",
        f"Random score error (plus or minus 1 per cell, base weights, {draws} draws, "
        f"seed {seed + 1}): " + _pct(score_error_shares(study, draws, seed + 1), study) + ".",
        f"Both perturbed ({draws} draws, seed {seed + 2}): "
        + _pct(score_error_shares(study, draws, seed + 2, random_weights=True), study)
        + ".",
    ]
    if uncertain:
        alt_id, crit_id, values = uncertain
        crit = next(c for c in study.criteria if c.id == crit_id)
        out += [
            "",
            (
                f"Most uncertain cell ({alt_id} {names[alt_id]} on {_crit_label(crit)}), "
                f"varied over {min(values)} to {max(values)}:"
            ),
            "",
        ]
        head = ["Score"] + [_alt_label(a) for a in study.alternatives] + ["Winner"]
        out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for v, t, win in cell_variation(study, alt_id, crit_id, values):
            row = [str(v)] + [f"{t[a.id]:.2f}" for a in study.alternatives] + [win]
            out.append("| " + " | ".join(row) + " |")
    return "\n".join(out)


def build_blocks(study, uncertain=None, draws=DEFAULT_DRAWS, seed=DEFAULT_SEED):
    return {
        "scores": render_scores(study),
        "result": render_result(study),
        "robustness": render_robustness(study, uncertain, draws, seed),
    }


def markers(name):
    return f"<!-- {name}:begin -->", f"<!-- {name}:end -->"


def extract(text, name):
    """The text between the marked lines of a block, or None when a marker is missing."""
    begin, end = markers(name)
    lines = text.split("\n")
    try:
        i = lines.index(begin)
        j = lines.index(end, i + 1)
    except ValueError:
        return None
    return "\n".join(lines[i + 1 : j])


def splice(text, name, body):
    begin, end = markers(name)
    lines = text.split("\n")
    try:
        i = lines.index(begin)
        j = lines.index(end, i + 1)
    except ValueError:
        raise ValidationError(f"marked lines for {name} not found") from None
    return "\n".join(lines[: i + 1] + body.split("\n") + lines[j:])


def run_cli(study, study_path, uncertain=None, draws=DEFAULT_DRAWS, seed=DEFAULT_SEED, argv=None):
    """Entry point for a per-study scoring script. Returns the exit code."""
    argv = sys.argv[1:] if argv is None else argv
    try:
        validate(study)
    except ValidationError as e:
        print(f"invalid study: {e}", file=sys.stderr)
        return 1
    blocks = build_blocks(study, uncertain, draws, seed)
    if not argv:
        for name in BLOCKS:
            b, e = markers(name)
            print(f"{b}\n{blocks[name]}\n{e}")
        return 0
    path = Path(study_path)
    if not path.is_absolute():
        path = Path(sys.argv[0]).resolve().parent / path
    if argv == ["--check"]:
        text = path.read_text()
        bad = 0
        for name in BLOCKS:
            have = extract(text, name)
            if have is None:
                print(f"{path.name}: marked lines for {name} not found", file=sys.stderr)
                bad = 1
            elif have != blocks[name]:
                diff = difflib.unified_diff(
                    have.split("\n"), blocks[name].split("\n"), "study", "script", lineterm=""
                )
                print(f"{path.name}: {name} differs from the script output", file=sys.stderr)
                print("\n".join(diff), file=sys.stderr)
                bad = 1
        if not bad:
            print(f"{path.name}: tables equal the script output")
        return bad
    if argv == ["--write"]:
        text = path.read_text()
        try:
            for name in BLOCKS:
                text = splice(text, name, blocks[name])
        except ValidationError as e:
            print(f"{path.name}: {e}", file=sys.stderr)
            return 1
        path.write_text(text)
        print(f"{path.name}: tables written")
        return 0
    print("usage: <script> [--check | --write]", file=sys.stderr)
    return 2
