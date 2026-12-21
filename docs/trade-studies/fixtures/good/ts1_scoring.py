"""Scoring script of the minimal good fixture study (a pair with ts1-fixture.md).

Run with tradelib on the path: PYTHONPATH=docs/trade-studies python good/ts1_scoring.py [--check]
"""

import sys

import tradelib

STUDY = tradelib.make_study(
    criteria=[
        ("C1", "Fit to SCAT behaviour", 0.25),
        ("C2", "Fit to ANT needs", 0.25),
        ("C3", "Reuse, stability and maintenance", 0.20),
        ("C4", "Reversibility", 0.15),
        ("C5", "Expressing a coupling constraint", 0.10),
        ("C6", "Diff-ability of results", 0.05),
    ],
    alternatives=[("A", "Existing validator"), ("B", "Own rule catalogue")],
    scores={
        "A": [
            (3, "shapes can state most of SCAT's rules, fixes stay in code"),
            (5, "ANT's tiers are already shapes"),
            (4, "released and maintained, but a new dependency"),
            (4, "rules are data, so a swap costs a rewrite of shapes"),
            (3, "requiredFrom needs a SPARQL constraint"),
            (4, "reports are graphs that sort"),
        ],
        "B": [
            (5, "SCAT's own rules, no translation"),
            (2, "ANT's shapes would need a second rule form"),
            (3, "our code, no outside release to track"),
            (2, "rules sit in code that every caller imports"),
            (5, "a function can read status directly"),
            (3, "results are Python objects"),
        ],
    },
)

if __name__ == "__main__":
    sys.exit(
        tradelib.run_cli(STUDY, "ts1-fixture.md", uncertain=("A", "C5", [2, 3, 4]), draws=2000)
    )
