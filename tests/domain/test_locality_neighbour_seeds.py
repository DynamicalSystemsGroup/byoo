"""WP5f R-13: the neighbour seeds of the locality equivalence, one for each neighbourhood rule, recorded.

A seed that edits only the record a rule judges never tests the rule's reach. Each seed here breaks a rule on one
record, A, by an edit that touches a different record, B, at the distance the rule declares. A seed is a vault
before (the base of `test_locality_seeds`, with `prep` written to it) and a vault after (the one file `edit` is
written to it); the break is the difference.

Two kinds, said in `kind`:

- `neighbour`: the edit writes B and not A; the rule's finding on A is new; A is exactly `reach` hops from what the
  edit touched. The whole state finds the break; a region of the declared reach finds it; a region one hop short
  does not show the engine B, and misses it (or finds what is not there).
- `read-through`: for a rule whose records cannot be changed from outside (the record that the rule judges also
  carries what B changes, so that any edit to B touches A): the edit touches A and leaves its neighbours alone, and
  the region one hop short does not show the engine those neighbours, so the result differs from the whole state.
  Each such seed says why in `why`.

`data/locality_neighbour_seeds.json.gz` records the base and each seed (`prep` and `edit` as path -> text, or null
for a file removed); `test_locality_neighbours.py` reads that file and nothing else.

    uv run --frozen --all-packages python tests/domain/test_locality_neighbour_seeds.py     record the file again
"""

import gzip
import json
import re
import sys
from pathlib import Path

from test_locality_seeds import (
    build_base,
    narrative,
    spoken,
    sub,
)

DATA = Path(__file__).resolve().parent / "data" / "locality_neighbour_seeds.json.gz"
RULES_RECORD = Path(__file__).resolve().parents[2] / "docs" / "domain-rules.md"

KIOSK = "narrative/kiosk-pitch.md"
DESK = "narrative/desk-day.md"
FILL = "| [[staff]] | holds | [[safe-handling]] | |"


def put(path: str, text: str | None):
    return path, lambda files: text


def seed(rule, variant, kind, what, prep, edit, why=""):
    return {
        "rule": rule,
        "variant": variant,
        "kind": kind,
        "what": what,
        "why": why,
        "prep": prep,
        "edit": edit,
    }


def retype(path: str, old: str, new: str):
    return sub(path, f"type: {old}", f"type: {new}")


def status(path: str, new: str):
    return sub(path, "status: done", f"status: {new}")


# (rule, variant, kind, what, [(path, edit)...] written before, [(path, edit)...] the one edit)
SEEDS = [
    seed("SCAT-FM-SHAPE", "mode-opens-attribution", "neighbour",
         "the vault stops disallowing attribution, and a narrative's attributed_to that is a number is now judged",
         [sub("scat.toml", "attribution = 'optional'", "attribution = 'disallowed'"),
          sub(KIOSK, "claim_type: actual", "claim_type: actual\nattributed_to: 5")],
         [sub("scat.toml", "attribution = 'disallowed'", "attribution = 'optional'")]),
    seed("SCAT-ATTR-DISALLOWED", "mode-disallowed", "neighbour",
         "the vault disallows attribution that a narrative and a contributor page hold", [],
         [sub("scat.toml", "attribution = 'optional'", "attribution = 'disallowed'")]),
    seed("SCAT-ATTR-LINK", "contributor-retyped", "neighbour",
         "the page a narrative's attributed_to names is made a concern", [],
         [retype("contributor/ada-quill.md", "contributor", "concern")]),
    seed("SCAT-ATTR", "mode-required", "neighbour",
         "the vault requires attribution that a narrative lacks", [],
         [sub("scat.toml", "attribution = 'optional'", "attribution = 'required'")]),
    seed("SCAT-LINK-DANGLING-BODY", "words-before-the-links", "read-through",
         "a word is added before the links of a line, so that their records are new", [],
         [sub(KIOSK, "A kiosk gives", "A small kiosk gives")],
         "a link's reaches triple changes with the page it reaches, so no edit to that page leaves the link alone"),
    seed("SCAT-LINKPAGE", "node-retyped", "neighbour",
         "the page a link page names as its node is made a contributor", [],
         [retype("stakeholder/staff.md", "stakeholder", "contributor")]),
    seed("SCAT-CAP-CONFIG", "another-cap-edited", "read-through",
         "a cap that is fine is changed while another is below one",
         [sub("scat.toml", "concern = 3", "concern = 0")],
         [sub("scat.toml", "stakeholder = 3", "stakeholder = 4")],
         "the vault carries each cap's value as its own property, so any edit to a cap touches the vault that is judged"),
    seed("SCAT-TABLE-HEADER", "page-status-flipped", "read-through",
         "a narrative with a right header is moved from done to draft", [],
         [status(KIOSK, "draft")],
         "a header that is wrong makes the page itself new (the table is marked malformed), so no edit to the header cells leaves the page alone"),
    seed("SCAT-TABLE-ROW", "page-status-flipped", "neighbour",
         "a row of three cells, on a page moved from done to draft",
         [sub(KIOSK, "| [[self-checkout]] | provided-by | [[booking-app]] | |", "| [[self-checkout]] | provided-by | [[booking-app]] |")],
         [status(KIOSK, "draft")]),
    seed("SCAT-TABLE-TYPE", "page-status-flipped", "neighbour",
         "a row type that is no edge type, on a page moved from done to draft",
         [sub(KIOSK, "| provided-by |", "| supplies |")],
         [status(KIOSK, "draft")]),
    seed("SCAT-TABLE-LAYERS", "stakeholder-retyped", "neighbour",
         "the page a row starts from is made a concern, so a concern holds a concern", [],
         [retype("stakeholder/borrowers.md", "stakeholder", "concern")]),
    seed("SCAT-END-NOLINK", "page-status-flipped", "neighbour",
         "a row end that is not a link, on a page moved from done to draft",
         [sub(DESK, FILL, "| staff | holds | [[safe-handling]] | |")],
         [status(DESK, "draft")]),
    seed("SCAT-END-NOPAGE", "page-status-flipped", "neighbour",
         "a row end that reaches no page, on a page moved from done to draft",
         [sub(DESK, FILL, "| [[staff]] | holds | [[no-such-concern]] | |")],
         [status(DESK, "draft")]),
    seed("SCAT-END-NOTNODE", "end-retyped", "neighbour",
         "the page a row starts from is made a contributor", [],
         [retype("stakeholder/borrowers.md", "stakeholder", "contributor")]),
    seed("SCAT-NOEDGES", "contributor-retyped", "neighbour",
         "the only page an edges section links is made a concern, so the narrative tells no edge",
         [put("narrative/told.md", narrative("Told", "", "The desk spoke.\n\n## Edges told\n\n[[ada-quill]] holds it.\n"))],
         [retype("contributor/ada-quill.md", "contributor", "concern")]),
    seed("SCAT-UNCODED", "node-retyped", "neighbour",
         "the only page a narrative links is made a contributor, so it links no node",
         [put("narrative/told.md", narrative("Told", "", "See [[briefing]].\n"))],
         [retype("affordance/briefing.md", "affordance", "contributor")]),
    seed("SCAT-LINK-NOTINTABLE", "earlier-link-retargeted", "neighbour",
         "the first of two links to one node is made a link to another, so the second is no longer the later one",
         [put("narrative/told.md", narrative("Told", "", "See [[safe-handling]] and [[safe-handling]] again.\n"))],
         [sub("narrative/told.md", "See [[safe-handling]] and", "See [[self-checkout]] and")]),
    seed("SCAT-STATEMENT", "node-retyped", "neighbour",
         "the page a statement's link reaches is made a concern",
         [put("narrative/spoken.md", spoken("[[staff]] holds [[safe-handling]]"))],
         [retype("stakeholder/staff.md", "stakeholder", "concern")]),
]  # fmt: skip


def apply(files: dict, steps) -> dict:
    out = dict(files)
    for path, edit in steps:
        out[path] = edit(out)
    return out


def seeds() -> list[dict]:
    base = build_base()
    out = []
    for s in SEEDS:
        before = apply(base, s["prep"])
        after = apply(before, s["edit"])
        assert len(s["edit"]) == 1, (s["rule"], "one file is edited")
        path = s["edit"][0][0]
        assert before.get(path) != after[path], (
            s["rule"],
            s["variant"],
            "the edit changes nothing",
        )
        prep = {p: t for p, t in before.items() if base.get(p) != t}
        out.append(
            {k: s[k] for k in ("rule", "variant", "kind", "what", "why")}
            | {"prep": prep, "path": path, "text": after[path]}
        )
    return out


def recorded() -> dict:
    with gzip.open(DATA, "rt", encoding="utf-8") as f:
        return json.load(f)


def record() -> None:
    doc = {"base": build_base(), "seeds": seeds()}
    DATA.parent.mkdir(exist_ok=True)
    with gzip.GzipFile(DATA, "wb", mtime=0) as raw:
        raw.write(json.dumps(doc, indent=1, sort_keys=True).encode("utf-8"))


# ---- the tests


def test_the_recording_is_what_this_module_generates():
    doc = recorded()
    assert doc["base"] == build_base()
    assert doc["seeds"] == seeds()


def test_each_seed_edits_one_file_and_the_kind_and_the_reason_are_stated():
    for s in recorded()["seeds"]:
        assert s["kind"] in ("neighbour", "read-through"), s["variant"]
        assert (s["kind"] == "read-through") == bool(s["why"]), s["variant"]
        assert s["path"] not in s["prep"] or s["prep"][s["path"]] != s["text"], s["variant"]


def test_there_is_one_seed_for_each_of_the_neighbourhood_rules():
    from scat_tools.checks.problem import REGISTRY

    from byoo.domain.region import reach_of

    declared = {r.id for r in REGISTRY.rules.values() if (reach_of(r) or 0) >= 1}
    seeded = {s["rule"] for s in recorded()["seeds"]}
    assert seeded == declared, sorted(seeded ^ declared)
    rows = re.findall(
        r"^\| `SCAT-[A-Z0-9-]+` .*\| neighbourhood \d+ \|$",
        RULES_RECORD.read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    assert len(declared) == len(rows)


if __name__ == "__main__":
    record()
    print(f"recorded {len(seeds())} neighbour seeds in {DATA}", file=sys.stderr)
