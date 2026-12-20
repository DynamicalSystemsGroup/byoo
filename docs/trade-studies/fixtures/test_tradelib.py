"""Tests of tradelib.py, written before the library (WP2 R-15). Standard library only.

Run: uv run python docs/trade-studies/fixtures/test_tradelib.py
"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import tradelib


def small(**over):
    criteria = [("C1", "One", 0.6), ("C2", "Two", 0.4)]
    alts = [("A", "Alpha"), ("B", "Beta")]
    scores = {
        "A": [(5, "why a1"), (1, "why a2")],
        "B": [(2, "why b1"), (4, "why b2")],
    }
    spec = {"criteria": criteria, "alternatives": alts, "scores": scores}
    spec.update(over)
    return tradelib.make_study(**spec)


class Validation(unittest.TestCase):
    def check_bad(self, text, **over):
        with self.assertRaises(tradelib.ValidationError) as cm:
            tradelib.validate(small(**over))
        self.assertIn(text, str(cm.exception))

    def test_good(self):
        tradelib.validate(small())

    def test_weights_must_sum_to_one(self):
        self.check_bad("sum to 1", criteria=[("C1", "One", 0.6), ("C2", "Two", 0.3)])

    def test_weights_must_be_positive(self):
        self.check_bad("positive", criteria=[("C1", "One", 1.2), ("C2", "Two", -0.2)])

    def test_score_range(self):
        bad = {"A": [(6, "x"), (1, "y")], "B": [(2, "x"), (4, "y")]}
        self.check_bad("1 to 5", scores=bad)

    def test_score_must_be_int(self):
        bad = {"A": [(4.5, "x"), (1, "y")], "B": [(2, "x"), (4, "y")]}
        self.check_bad("integer", scores=bad)
        bad = {"A": [(True, "x"), (1, "y")], "B": [(2, "x"), (4, "y")]}
        self.check_bad("integer", scores=bad)

    def test_reason_required(self):
        bad = {"A": [(5, ""), (1, "y")], "B": [(2, "x"), (4, "y")]}
        self.check_bad("reason", scores=bad)

    def test_reason_no_pipe_or_newline(self):
        bad = {"A": [(5, "a|b"), (1, "y")], "B": [(2, "x"), (4, "y")]}
        self.check_bad("reason", scores=bad)

    def test_cell_count(self):
        bad = {"A": [(5, "x")], "B": [(2, "x"), (4, "y")]}
        self.check_bad("2 scores", scores=bad)

    def test_missing_alternative_scores(self):
        self.check_bad("no scores", scores={"A": [(5, "x"), (1, "y")]})

    def test_duplicate_ids(self):
        self.check_bad("duplicate", alternatives=[("A", "Alpha"), ("A", "Beta")])

    def test_two_criteria_at_least(self):
        self.check_bad(
            "at least two",
            criteria=[("C1", "One", 1.0)],
            scores={"A": [(5, "x")], "B": [(2, "x")]},
        )


class Arithmetic(unittest.TestCase):
    def test_totals_and_winner(self):
        s = small()
        t = tradelib.totals(s)
        self.assertAlmostEqual(t["A"], 3.4)
        self.assertAlmostEqual(t["B"], 2.8)
        self.assertEqual(tradelib.winner(s), "A")

    def test_tie_goes_to_first_declared(self):
        s = small(criteria=[("C1", "One", 0.5), ("C2", "Two", 0.5)])
        self.assertEqual(tradelib.winner(s), "A")

    def test_sweep_change_points(self):
        sweep = tradelib.weight_sweep(small())
        c1 = sweep["C1"]
        self.assertEqual(c1[0], (0.0, "B"))
        self.assertEqual(c1[1][1], "A")
        self.assertTrue(0.499 <= c1[1][0] <= 0.502, c1)
        c2 = sweep["C2"]
        self.assertEqual(c2[0], (0.0, "A"))
        self.assertEqual(c2[1][1], "B")
        self.assertTrue(0.499 <= c2[1][0] <= 0.502, c2)

    def test_sweep_is_stable_where_nothing_flips(self):
        s = small(
            scores={
                "A": [(5, "x"), (5, "y")],
                "B": [(1, "x"), (1, "y")],
            }
        )
        for points in tradelib.weight_sweep(s).values():
            self.assertEqual(points, [(0.0, "A")])


class RandomRuns(unittest.TestCase):
    def test_shares_sum_to_one_and_deterministic(self):
        s = small()
        a = tradelib.random_weight_shares(s, draws=2000, seed=0)
        b = tradelib.random_weight_shares(s, draws=2000, seed=0)
        self.assertEqual(a, b)
        self.assertAlmostEqual(sum(a.values()), 1.0)
        self.assertEqual(list(a), ["A", "B"])

    def test_symmetric_case_is_near_half(self):
        # A wins iff w1 > 0.5; with Dirichlet(1) over two criteria w1 is uniform.
        a = tradelib.random_weight_shares(small(), draws=20000, seed=0)
        self.assertTrue(0.45 < a["A"] < 0.55, a)

    def test_dominated_never_wins(self):
        s = small(
            alternatives=[("A", "Alpha"), ("B", "Beta"), ("Z", "Zed")],
            scores={
                "A": [(5, "x"), (5, "y")],
                "B": [(4, "x"), (4, "y")],
                "Z": [(1, "x"), (1, "y")],
            },
        )
        a = tradelib.random_weight_shares(s, draws=2000, seed=3)
        self.assertEqual(a["Z"], 0.0)
        b = tradelib.score_error_shares(s, draws=2000, seed=3)
        self.assertEqual(b["Z"], 0.0)

    def test_score_error_deterministic_and_clipped(self):
        s = small()
        a = tradelib.score_error_shares(s, draws=2000, seed=1)
        self.assertEqual(a, tradelib.score_error_shares(s, draws=2000, seed=1))
        self.assertAlmostEqual(sum(a.values()), 1.0)
        both = tradelib.score_error_shares(s, draws=2000, seed=2, random_weights=True)
        self.assertAlmostEqual(sum(both.values()), 1.0)

    def test_only_stdlib_random_is_used(self):
        src = (Path(tradelib.__file__)).read_text()
        self.assertIn("gammavariate", src)
        self.assertNotIn("numpy", src)


class CellVariation(unittest.TestCase):
    def test_variation(self):
        rows = tradelib.cell_variation(small(), "B", "C2", [1, 3, 5])
        self.assertEqual([r[0] for r in rows], [1, 3, 5])
        # B on C2 = 1: B total 2*.6+1*.4=1.6, A wins; B on C2 = 5: 1.2+2.0=3.2 vs 3.4, A wins
        self.assertEqual([r[2] for r in rows], ["A", "A", "A"])
        self.assertAlmostEqual(rows[2][1]["B"], 3.2)
        rows = tradelib.cell_variation(small(), "A", "C1", [1, 5])
        self.assertEqual([r[2] for r in rows], ["B", "A"])


class Rendering(unittest.TestCase):
    def test_scores_table_exact(self):
        want = "| Criterion | Weight | A Alpha | B Beta |\n|---|---|---|---|\n| C1 One | 0.600 | 5: why a1 | 2: why b1 |\n| C2 Two | 0.400 | 1: why a2 | 4: why b2 |"
        self.assertEqual(tradelib.render_scores(small()), want)

    def test_result_table_exact(self):
        want = "| Alternative | Weighted score | Rank |\n|---|---|---|\n| **A Alpha** | **3.40** | 1 |\n| B Beta | 2.80 | 2 |"
        self.assertEqual(tradelib.render_result(small()), want)

    def test_robustness_text(self):
        text = tradelib.render_robustness(small(), uncertain=("B", "C2", [3, 4, 5]), draws=500)
        for needle in (
            "Winner at the base weights: A Alpha.",
            "One weight at a time",
            "- C1 One: 0.00 B; ",
            "Dirichlet(1), 500 draws, seed 0",
            "plus or minus 1 per cell",
            "Most uncertain cell (B Beta on C2 Two)",
            "| Score | A Alpha | B Beta | Winner |",
        ):
            self.assertIn(needle, text)
        self.assertEqual(text, tradelib.render_robustness(small(), ("B", "C2", [3, 4, 5]), 500))

    def test_splice_and_extract(self):
        doc = "head\n<!-- scores:begin -->\nold\n<!-- scores:end -->\ntail\n"
        new = tradelib.splice(doc, "scores", "NEW\nROWS")
        self.assertEqual(new, "head\n<!-- scores:begin -->\nNEW\nROWS\n<!-- scores:end -->\ntail\n")
        self.assertEqual(tradelib.extract(new, "scores"), "NEW\nROWS")
        self.assertIsNone(tradelib.extract(doc, "result"))
        with self.assertRaises(tradelib.ValidationError):
            tradelib.splice(doc, "result", "x")


class Cli(unittest.TestCase):
    def run_cli(self, path, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tradelib.run_cli(small(), path, argv=argv, draws=300)
        return code, out.getvalue(), err.getvalue()

    def make_doc(self, path, ok):
        s = small()
        blocks = tradelib.build_blocks(s, uncertain=None, draws=300, seed=0)
        parts = []
        for name in ("scores", "result", "robustness"):
            body = blocks[name] if ok or name != "result" else blocks[name] + "x"
            parts.append(f"<!-- {name}:begin -->\n{body}\n<!-- {name}:end -->")
        path.write_text("intro\n" + "\n".join(parts) + "\nend\n")

    def test_default_prints_blocks(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.md"
            p.write_text("")
            code, out, _ = self.run_cli(p, [])
            self.assertEqual(code, 0)
            self.assertIn("| C1 One | 0.600 |", out)
            self.assertIn("<!-- scores:begin -->", out)

    def test_check_passes_on_matching_study(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.md"
            self.make_doc(p, ok=True)
            code, _, _ = self.run_cli(p, ["--check"])
            self.assertEqual(code, 0)

    def test_check_fails_on_difference(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.md"
            self.make_doc(p, ok=False)
            code, _, err = self.run_cli(p, ["--check"])
            self.assertNotEqual(code, 0)
            self.assertIn("result", err)

    def test_check_fails_when_markers_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.md"
            p.write_text("no markers\n")
            code, _, err = self.run_cli(p, ["--check"])
            self.assertNotEqual(code, 0)
            self.assertIn("scores", err)

    def test_write_then_check(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.md"
            self.make_doc(p, ok=False)
            self.assertEqual(self.run_cli(p, ["--write"])[0], 0)
            self.assertEqual(self.run_cli(p, ["--check"])[0], 0)

    def test_invalid_study_fails_before_anything(self):
        bad = small(criteria=[("C1", "One", 0.6), ("C2", "Two", 0.3)])
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = tradelib.run_cli(bad, Path("/nonexistent.md"), argv=["--check"], draws=10)
        self.assertNotEqual(code, 0)
        self.assertIn("sum to 1", err.getvalue())


if __name__ == "__main__":
    unittest.main()
