"""Scoring script of the TS-1 study (conformance engine): ts1-conformance-engine.md.

Run with tradelib on the path: PYTHONPATH=docs/trade-studies uv run python docs/trade-studies/ts1_scoring.py [--check]
"""

import sys

import tradelib

STUDY = tradelib.make_study(
    criteria=[
        ("C1", "Fit to SCAT behaviour", 0.18),
        ("C2", "Fit to ANT needs", 0.18),
        ("C3", "Reuse, stability and maintenance", 0.14),
        ("C4", "Reversibility", 0.12),
        ("C5", "Expressing a coupling constraint", 0.12),
        ("C6", "Rules stated as data", 0.10),
        ("C7", "Tiers and waivers", 0.08),
        ("C8", "Toolchain and dependency weight", 0.08),
    ],
    alternatives=[
        ("A", "pySHACL as is"),
        ("B", "SCAT rule catalogue as is"),
        ("C", "Mixture: pySHACL plus one declared rule form"),
        ("D", "rudof (pyrudof)"),
        ("E", "Apache Jena SHACL"),
    ],
    scores={
        "A": [
            (
                3,
                "the spike reproduces the requiredFrom rule, but 31 rule ids with fixes and the as-done run stay code",
            ),
            (
                4,
                "ANT's own shapes already run on it; tiers are severities; waivers and cross references stay code",
            ),
            (
                4,
                "release and commit 2026-10-28, Apache-2.0, 1,236 dependent repositories; one main maintainer",
            ),
            (
                4,
                "shapes are W3C data, so another SHACL engine replaces it at the cost of re-running the shapes",
            ),
            (
                4,
                "the spike matches the oracle on 10 of 10 cases, with SHACL-SPARQL, three shapes and the status rewrite in code",
            ),
            (
                3,
                "shapes are data; cross-record checks such as dangling references are SPARQL or code (G-5)",
            ),
            (
                3,
                "sh:severity gives the tiers natively; a waiver has no SHACL form and ANT applies it to the report in code",
            ),
            (
                4,
                "a pure Python wheel that installs and imports with uv; adds pyshacl, owlrl and prettytable beside rdflib",
            ),
        ],
        "B": [
            (5, "it is the oracle itself: no translation"),
            (
                1,
                "the rules read Markdown pages and one chain of layers; ANT has scopes and n-ary records",
            ),
            (2, "no release, no licence file in the repository, no user beyond the authors"),
            (2, "rule ids, severities and fixes sit in code that every caller imports"),
            (
                2,
                "the done and stub thresholds are literals in code (X-10, X-11, X-12); no ordered status",
            ),
            (1, "every rule is a registered function; a second pairing cannot state its own (G-5)"),
            (2, "severity follows status, there is no waiver and no tier rule (G-4, G-10)"),
            (4, "already pydantic, PyYAML and rdflib; no new engine"),
        ],
        "C": [
            (
                4,
                "SCAT's rules move to rule records with the by-status severity declared once; the port is the risk",
            ),
            (
                4,
                "ANT's shapes run unchanged and its cross references and waivers become one mechanism; the mechanism is not built",
            ),
            (
                3,
                "pySHACL and rdflib are reused; the rule record and its runner are ours to maintain",
            ),
            (
                3,
                "the engines swap behind the runner, but the declared rule form is ours and callers depend on it",
            ),
            (
                4,
                "declared threshold and status order checked by one mechanism; the SHACL half is measured, the runner is not built",
            ),
            (
                4,
                "two rule forms, one declared record that names the tier, the threshold and the form",
            ),
            (
                5,
                "tier and waiver sit on the rule record for both forms; ANT's waiver logic exists to move (verify.py:201-240, 384-404)",
            ),
            (3, "adds the pySHACL stack and a runner of our own"),
        ],
        "D": [
            (
                2,
                "SHACL-SPARQL is new in rudof (a paper of 2026-11-09) and no requiredFrom case was run on it",
            ),
            (
                3,
                "standard SHACL, but ANT's shapes were not run on it and the Python binding was not exercised",
            ),
            (
                2,
                "58 releases in 12 months and a notice against 0.2.19 to 0.3.0; pre-1.0; the import failure here may be a fault of this host",
            ),
            (4, "shapes are W3C data, so the engine swaps as for A"),
            (2, "SHACL-SPARQL support is recent and the list walk of the spike was not run on it"),
            (3, "shapes are data; cross-record checks as for A"),
            (3, "severity as for A; no waiver form"),
            (
                1,
                "a Rust extension wheel that failed to import on this host (it links a Homebrew libssl.4); a host or packaging fault, not shown to be a design fault",
            ),
        ],
        "E": [
            (
                3,
                "SHACL Core and SPARQL constraints per its documentation; the spike was not run on it",
            ),
            (
                3,
                "standard SHACL and a CLI, but ANT's shapes were not run on it and a JVM boundary sits between",
            ),
            (
                5,
                "Apache project, release 6.4.0 on 2026-12-12, commit on 2026-12-20, Apache-2.0, large user base",
            ),
            (4, "shapes are W3C data, so the engine swaps as for A"),
            (3, "SHACL-SPARQL is documented; the list walk was not run on it"),
            (3, "shapes are data; cross-record checks as for A"),
            (3, "severity as for A; no waiver form"),
            (2, "a Java runtime and a subprocess boundary outside the Python and Rust toolchain"),
        ],
    },
)

if __name__ == "__main__":
    sys.exit(
        tradelib.run_cli(
            STUDY, "ts1-conformance-engine.md", uncertain=("C", "C5", [3, 4, 5]), draws=50000
        )
    )
