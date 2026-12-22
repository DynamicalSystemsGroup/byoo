"""Scoring script of the TS-B1 study (the registry's physical form, WP6b-1 unit A1):
tsb1-registry-physical-form.md.

Run from the repository root: uv run python docs/registry/studies/tsb1_scoring.py [--check | --write]
It imports WP2's tradelib (docs/trade-studies/tradelib.py) unedited, by path (WP6b default 1).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "trade-studies"))

import tradelib

STUDY = tradelib.make_study(
    criteria=[
        ("C1", "An entry found by name and version", 0.12),
        ("C2", "Versions side by side, the predecessor findable", 0.12),
        ("C3", "Adding an entry changes no registry or base code", 0.14),
        ("C4", "Attributes readable without running the entry's code", 0.12),
        ("C5", "No pairing word or registry policy in the base", 0.08),
        ("C6", "Fits WP6f's lookup seam with no edit to WP6f's files", 0.10),
        ("C7", "Works hosted and local", 0.07),
        ("C8", "Bring your own", 0.06),
        ("C9", "Stability and licence", 0.06),
        ("C10", "Cost to build and maintain; reuse before build", 0.06),
        ("C11", "Testability in the disposable environment", 0.04),
        ("C12", "Affordances, not force", 0.03),
    ],
    alternatives=[
        ("A", "Operator list of module:attribute references, as is"),
        ("B", "Package entry points"),
        ("C", "RDF catalogue (DCAT 3) read by rdflib"),
        ("D", "Registry module beside the base, listing bundles"),
        ("E", "Registry in the base"),
        ("F", "Entry points with a DCAT descriptor per bundle"),
    ],
    scores={
        "A": [
            (
                2,
                "Registry.lookup takes a name only; the version is a field of Installed, not a key, so a version is matched by reading every entry",
            ),
            (
                1,
                "two Installed values under one name are refused (spike: two installed pairings named 'ant'); side by side only by writing the version into the name",
            ),
            (
                4,
                "a new entry is one more reference in the operator's configuration, which is data; the entry must export an Installed value (none of SCAT or ANT does today)",
            ),
            (
                1,
                "Registry.load imports the module to reach the Installed value (spike: the entry's module ran before anything was read)",
            ),
            (5, "lives in byoo-surface; nothing in the base"),
            (5, "it is the seam"),
            (
                4,
                "the same configuration hosted and local; an entry's code runs at service start, which OD2 accepts for installed pairings",
            ),
            (
                3,
                "locally a maker adds a reference to an importable module; nothing about the entry is readable before its code runs",
            ),
            (
                4,
                "importlib in the standard library plus byoo-surface's own tested, unreleased code",
            ),
            (5, "exists and is tested; nothing to build"),
            (4, "already tested in tests/surface with in-process Installed values"),
            (4, "forces nothing on an entry; offers no browsable list before code runs"),
        ],
        "B": [
            (
                3,
                "name is the entry-point name; version is the distribution's version, which may differ from the version the declaration states (R-21), so a check must tie them",
            ),
            (
                2,
                "entry_points() keeps one distribution per name, the first on the path (spike Q4); two versions side by side need two distribution names; no predecessor link",
            ),
            (
                5,
                "a new installed distribution is found by the same call (spike Q5); no registry or base code changes",
            ),
            (
                2,
                "an entry point carries only name = module:attribute (spike Q3); attributes need load(), which imports the entry, or a separate file (that is F)",
            ),
            (5, "the group names live in the registry package; nothing in the base"),
            (
                5,
                "an entry point's value is already a module:attribute reference, the exact form Registry.load takes",
            ),
            (
                4,
                "editable workspace members expose entry points locally (spike Q1); hosted, the operator installs bundles into the image, as OD2 expects",
            ),
            (
                3,
                "a maker writes a [project.entry-points] table and installs the bundle: standard, but one packaging step beyond the declarations",
            ),
            (
                5,
                "the PyPA entry-points specification and importlib.metadata in the standard library, not provisional since 3.10",
            ),
            (
                4,
                "a few lines to list a group; each workspace entry adds a pyproject table and a lock change on the ACE's word",
            ),
            (
                3,
                "a synthetic fourth entry needs a distribution on the path: a dist-info directory in a temporary folder works (spike), a real member needs pyproject and uv.lock edits",
            ),
            (4, "forces nothing; an entry chooses its own group and name"),
        ],
        "C": [
            (
                5,
                "one query on dct:identifier and dcat:version finds the entry (spike Q2); an unknown version finds nothing",
            ),
            (
                5,
                "two versions are two dcat:Resource nodes, the revision names dcat:previousVersion (DCAT 3 section 11; spike Q2); both codes must stay importable, as for every option",
            ),
            (
                4,
                "a new entry is one Turtle file in a catalogue directory plus its bundle (spike Q4): data, not code; the file sits in the registry's tree unless the operator names another directory",
            ),
            (
                4,
                "attributes and their citations are triples read with no entry code imported (spike Q3); the copy can drift from the declaration assembly checks, so a test must tie them",
            ),
            (5, "the reader lives beside the base; nothing in src/byoo"),
            (
                4,
                "the descriptor's code reference is a module:attribute literal handed to Registry.load; a small reader is new",
            ),
            (
                5,
                "plain files read anywhere; a hosted operator can list and show entries without running their code (WP6f OD2; the data-only pairing direction)",
            ),
            (
                4,
                "a maker writes one Turtle descriptor from a template beside the bundle; DCAT is unfamiliar to most makers",
            ),
            (
                4,
                "DCAT 3 is a W3C Recommendation (2024) and rdflib 7.6.0 is locked (BSD-3-Clause); the attribute and code terms are byoo's own, and rdflib's DCAT namespace lacks DCAT 3's version terms (spike Q1)",
            ),
            (
                3,
                "a built reader of about 150 lines, a small vocabulary of its own, a shape for descriptors and a test tying each descriptor to its declaration",
            ),
            (
                5,
                "pure data parsed in process; no install, no path tricks (spike: 600 entries in 24 ms)",
            ),
            (4, "forces nothing; optional parts of an entry stay optional in its descriptor"),
        ],
        "D": [
            (5, "keyed by name and version as designed"),
            (5, "a mapping of versions per name, by design"),
            (
                1,
                "adding an entry edits the module's list: the registry's code changes, which R-16's fourth-entry diff forbids",
            ),
            (
                2,
                "a list of Installed values or references: attributes need the entry imported",
            ),
            (5, "beside the base"),
            (5, "hands Registry its Installed values directly"),
            (4, "the same module hosted and local"),
            (2, "a maker's own entry needs an edit of the registry module or a side door"),
            (3, "byoo's own code, unreleased"),
            (3, "small at first, and grows with every entry"),
            (4, "in-process tests"),
            (3, "a central list decides which entries exist"),
        ],
        "E": [
            (5, "the base keys entries by name and version"),
            (5, "by design"),
            (
                3,
                "entries register themselves on import, so no registry code changes per entry; the base itself changes once, in WP6b-1",
            ),
            (2, "self-registration means importing the entry before reading anything"),
            (
                3,
                "no entry name, but a registry element in the base needs the logical.md amendment OD2 left conditional, and MX-10 does not list it",
            ),
            (4, "the surface would adapt through a module of the registry; no WP6f file edited"),
            (4, "the same base hosted and local"),
            (4, "a maker's own code registers locally"),
            (3, "byoo's own code, unreleased"),
            (
                2,
                "a base element, its contract text, its tests and one more WP6b-1 unit the split does not plan",
            ),
            (4, "in-process tests"),
            (
                3,
                "a base-held registry is policy-adjacent: it decides what an entry must be to be found",
            ),
        ],
        "F": [
            (5, "the descriptor states name and version, as in C"),
            (
                4,
                "descriptors name their predecessor, but two installed versions still need two distribution names (spike Q4)",
            ),
            (
                5,
                "installing a bundle with its descriptor adds the entry; nothing in the registry's tree changes",
            ),
            (
                4,
                "the descriptor is found by locating the package without importing it (spike Q6); the same drift risk as C",
            ),
            (5, "beside the base"),
            (4, "the entry point's value feeds Registry.load; the descriptor reader is new"),
            (4, "as B: bundles installed into the image hosted, editable members locally"),
            (3, "a maker writes a descriptor, an entry-points table and installs the bundle"),
            (
                4,
                "the PyPA specification, the standard library, DCAT 3 and rdflib, with byoo's own terms",
            ),
            (2, "two mechanisms to build and keep in step, and pyproject and lock edits per entry"),
            (3, "as B: a fourth entry needs a distribution on the path"),
            (4, "forces nothing"),
        ],
    },
)

if __name__ == "__main__":
    sys.exit(
        tradelib.run_cli(
            STUDY, "tsb1-registry-physical-form.md", uncertain=("C", "C4", [2, 3, 4, 5])
        )
    )
