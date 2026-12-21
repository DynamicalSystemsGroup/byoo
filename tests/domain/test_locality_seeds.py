"""WP5f R-13: the seeded breaks of the locality equivalence, one for each of SCAT's rule ids, recorded.

`BASE` is a small vault that holds every kind of record the rules read: the four layers, a contributor, a link
page, a chain of eight narrower stakeholders (so that a cycle through them is longer than any small reach), and
three narratives, one told by a table, one by statements and one by both prose and table. Each seed edits ONE
file of it (writes one page, or `scat.toml`) so that the rule it is named for finds something it did not find
in the base. `data/locality_seeds.json.gz` records the base and each edit; `test_locality.py` reads that file and
nothing else, so the break each test judges is a recorded input and not code run at test time.

    uv run --frozen --all-packages python tests/domain/test_locality_seeds.py     record the file again

The tests here show that the recording is the one this module generates, that each seed changes one file, and
that every rule id of SCAT's catalogue is covered: the 31 rules that a shape states by a seed that the full
validation finds (`test_locality.py`), and SCAT-RECORDS, which has no shape (it judges the pages against the
record store, which is no part of the records graph), by its being declared global, so that it is never judged
over a region.
"""

import gzip
import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "locality_seeds.json.gz"
SHAPES = (
    Path(__file__).resolve().parents[2] / "packages" / "scat-tools" / "ontology" / "rules.shacl"
)

TOML = """attribution = 'optional'

[caps]
stakeholder = 3
concern = 3
affordance = 3
technology = 3
"""


def page(kind: str, name: str, extra: str = "", title: str | None = None, body: str = "") -> str:
    title = title or name.replace("-", " ").capitalize()
    return (
        f'---\ntype: {kind}\nstatus: done\ntitle: "{title}"\ndescription: "D"\n{extra}---\n\n{body}'
    ).rstrip("\n") + "\n"


def narrative(name: str, extra: str, body: str) -> str:
    return (
        f'---\ntype: narrative\nkind: scenario\nstatus: done\ntitle: "{name}"\ndescription: "D"\n'
        f"claim_type: actual\n{extra}---\n\n{body}"
    )


TABLE = """## Edges told

| from | type | to | note |
|---|---|---|---|
{rows}
"""

DESK_DAY_BODY = (
    "The [[staff]] on the desk said [[safe-handling|safe handling]] matters. The [[borrowers]] wanted "
    "[[quick-checkout|a quick checkout]] and the [[self-checkout|self checkout]] stand.\n\n"
    + TABLE.format(
        rows="| [[staff]] | holds | [[safe-handling]] | |\n"
        "| [[borrowers]] | holds | [[quick-checkout]] | Twice. |\n"
        "| [[quick-checkout]] | is addressed by | [[self-checkout]] | |"
    )
)
KIOSK_BODY = (
    "A kiosk gives [[quick-checkout|a quick checkout]]: the [[booking-app|booking app]] records the loan, "
    "which is the [[self-checkout|self checkout]].\n\n"
    + TABLE.format(
        rows="| [[quick-checkout]] | addressed-by | [[self-checkout]] | Cuts the queue. |\n"
        "| [[self-checkout]] | provided-by | [[booking-app]] | |"
    )
)
STATEMENTS_BODY = (
    "The [[staff]] spoke of [[safe-handling|safe handling]] and the [[borrowers]] of "
    "[[quick-checkout|a quick checkout]].\n\n## Statements\n\n"
    "- [[staff]] holds [[safe-handling]] reinforces [[quick-checkout]] is addressed by [[self-checkout]]\n"
    "  Said at the desk.\n"
    "- [[borrowers]] holds [[quick-checkout]]\n"
)


def build_base() -> dict[str, str]:
    files = {
        "scat.toml": TOML,
        "stakeholder/borrowers.md": page("stakeholder", "borrowers"),
        "stakeholder/staff.md": page("stakeholder", "staff", 'broader: "[[borrowers]]"\n'),
        "concern/quick-checkout.md": page("concern", "quick-checkout"),
        "concern/safe-handling.md": page("concern", "safe-handling"),
        "concern/careful-keeping.md": page(
            "concern", "careful-keeping", body="Pulls against [[quick-checkout]]: it takes time.\n"
        ),
        "affordance/self-checkout.md": page("affordance", "self-checkout"),
        "affordance/briefing.md": page("affordance", "briefing"),
        "technology/booking-app.md": page("technology", "booking-app"),
        "contributor/ada-quill.md": (
            '---\ntype: contributor\nstatus: done\ntitle: "Ada Quill"\n---\n'
        ),
        "narrative/desk-day.md": narrative(
            "Desk day", 'attributed_to: ["[[ada-quill]]"]\n', DESK_DAY_BODY
        ),
        "narrative/kiosk-pitch.md": narrative("Kiosk pitch", "", KIOSK_BODY),
        "narrative/spoken.md": narrative("Spoken", "", STATEMENTS_BODY),
        "link/desk-day-staff.md": (
            '---\ntype: link\nnarrative: "[[desk-day]]"\nnode: "[[staff]]"\n---\n\nNotes here.\n'
        ),
    }
    for i in range(1, 9):  # a chain: each guild is narrower than the one before it
        extra = f'broader: "[[guild-{i - 1}]]"\n' if i > 1 else ""
        files[f"stakeholder/guild-{i}.md"] = page("stakeholder", f"guild-{i}", extra)
    return files


def sub(path: str, old: str, new: str):
    def edit(files: dict[str, str]) -> str:
        text = files[path]
        assert text.count(old) == 1, (path, old)
        return text.replace(old, new)

    return path, edit


def put(path: str, text: str):
    return path, lambda files: text


# (rule id, variant, what the edit does, (path, edit)). One file is written; the rest is the base.
SEEDS = [
    ("SCAT-FM-PARSE", "bad-yaml", "a title that does not parse", sub("concern/safe-handling.md", 'title: "Safe handling"', "title: [unclosed")),
    ("SCAT-FM-REQUIRED", "no-title", "a page loses its title", sub("technology/booking-app.md", 'title: "Booking app"\n', "")),
    ("SCAT-FM-TYPE", "bad-type", "a page of a type that does not exist", sub("affordance/briefing.md", "type: affordance", "type: banana")),
    ("SCAT-FM-STATUS", "bad-status", "a status outside the three", sub("stakeholder/staff.md", "status: done", "status: finished")),
    ("SCAT-FM-CLAIMTYPE", "bad-claim-type", "a claim type outside the three", sub("narrative/kiosk-pitch.md", "claim_type: actual", "claim_type: bogus")),
    ("SCAT-FM-KIND", "bad-kind", "a kind outside the two", sub("narrative/kiosk-pitch.md", "kind: scenario", "kind: bogus")),
    ("SCAT-FM-SHAPE", "title-list", "a title that is a list", sub("concern/quick-checkout.md", 'title: "Quick checkout"', 'title: ["a", "b"]')),
    ("SCAT-FM-SHAPE", "attributed-to-number", "an attributed_to that is a number", sub("narrative/kiosk-pitch.md", "claim_type: actual", "claim_type: actual\nattributed_to: 5")),
    ("SCAT-NAME", "illegal-name", "a new page whose name is not legal", put("concern/Bad_Name.md", page("concern", "Bad_Name", title="Bad name"))),
    ("SCAT-NAME", "duplicate", "a new page with the name of another", put("concern/staff.md", page("concern", "staff"))),
    ("SCAT-FIELD", "no-description", "a page loses its description", sub("affordance/self-checkout.md", 'description: "D"\n', "")),
    ("SCAT-ATTR-DISALLOWED", "mode-disallowed", "the vault disallows attribution that two pages hold", sub("scat.toml", "attribution = 'optional'", "attribution = 'disallowed'")),
    ("SCAT-ATTR", "mode-required", "the vault requires attribution that a narrative lacks", sub("scat.toml", "attribution = 'optional'", "attribution = 'required'")),
    ("SCAT-ATTR-LINK", "not-a-contributor", "an attribution to a page that is no contributor", sub("narrative/desk-day.md", '"[[ada-quill]]"', '"[[quick-checkout]]"')),
    ("SCAT-LINK-DANGLING-BODY", "no-such-page", "a link to a page that is not there", sub("affordance/briefing.md", 'description: "D"\n---\n', 'description: "D"\n---\n\nSee [[nowhere-at-all]].\n')),
    ("SCAT-LINKPAGE", "not-told", "a link page for a node its narrative does not tell", sub("link/desk-day-staff.md", 'narrative: "[[desk-day]]"', 'narrative: "[[kiosk-pitch]]"')),
    ("SCAT-BROADER", "cycle-of-eight", "the first of a chain of eight is made narrower than the last", sub("stakeholder/guild-1.md", 'description: "D"\n', 'description: "D"\nbroader: "[[guild-8]]"\n')),
    ("SCAT-BROADER", "other-layer", "a stakeholder narrower than a concern", sub("stakeholder/staff.md", 'broader: "[[borrowers]]"', 'broader: "[[quick-checkout]]"')),
    ("SCAT-CAP", "cap-of-one", "a cap lower than the top-level stakeholders", sub("scat.toml", "stakeholder = 3", "stakeholder = 1")),
    ("SCAT-MODE-CONFIG", "bad-mode", "a mode that is none of the three", sub("scat.toml", "attribution = 'optional'", "attribution = 'sometimes'")),
    ("SCAT-CAP-CONFIG", "cap-zero", "a cap below one", sub("scat.toml", "concern = 3", "concern = 0")),
    ("SCAT-OLD-SHAPE", "timeframe", "a narrative with an old key", sub("narrative/kiosk-pitch.md", "claim_type: actual", "claim_type: actual\ntimeframe: now")),
    ("SCAT-NOEDGES", "link-only-in-table-section", "a narrative whose only node link is in the edges section and tells no edge", put("narrative/desk-day.md", narrative("Desk day", 'attributed_to: ["[[ada-quill]]"]\n', "The staff on the desk said safe handling matters.\n\n## Edges told\n\n[[staff]] holds it.\n"))),
    ("SCAT-UNCODED", "no-node-links", "a narrative that links no node", put("narrative/kiosk-pitch.md", narrative("Kiosk pitch", "", "A kiosk gives a quick checkout and nothing is linked.\n"))),
    ("SCAT-TABLE-HEADER", "wrong-header", "a header with a column named otherwise", sub("narrative/kiosk-pitch.md", "| from | type | to | note |", "| from | kind | to | note |")),
    ("SCAT-TABLE-ROW", "three-cells", "a row with three cells", sub("narrative/kiosk-pitch.md", "| [[self-checkout]] | provided-by | [[booking-app]] | |", "| [[self-checkout]] | provided-by | [[booking-app]] |")),
    ("SCAT-TABLE-TYPE", "unknown-verb", "a row whose type is no edge type", sub("narrative/kiosk-pitch.md", "| provided-by |", "| supplies |")),
    ("SCAT-TABLE-LAYERS", "wrong-layers", "a stakeholder that holds an affordance", sub("narrative/desk-day.md", "| [[staff]] | holds | [[safe-handling]] | |", "| [[staff]] | holds | [[briefing]] | |")),
    ("SCAT-END-NOLINK", "plain-end", "a row end that is not a link", sub("narrative/desk-day.md", "| [[staff]] | holds | [[safe-handling]] | |", "| staff | holds | [[safe-handling]] | |")),
    ("SCAT-END-NOPAGE", "no-such-end", "a row end that reaches no page", sub("narrative/desk-day.md", "| [[staff]] | holds | [[safe-handling]] | |", "| [[staff]] | holds | [[no-such-concern]] | |")),
    ("SCAT-END-NOTNODE", "contributor-end", "a row end that reaches a contributor", sub("narrative/desk-day.md", "| [[staff]] | holds | [[safe-handling]] | |", "| [[staff]] | holds | [[ada-quill]] | |")),
    ("SCAT-LINK-NOTINTABLE", "linked-not-told", "a node the account links and no row tells", sub("narrative/desk-day.md", "stand.\n", "stand. The [[briefing]] helped.\n")),
    ("SCAT-STATEMENT", "one-link", "a statement item with a single link", sub("narrative/spoken.md", "- [[borrowers]] holds [[quick-checkout]]\n", "- [[borrowers]] holds [[quick-checkout]]\n- [[staff]]\n")),
    ("SCAT-NARRATIVE-PARTS", "second-part", "a statement that joins nothing before it", sub("narrative/spoken.md", "- [[borrowers]] holds [[quick-checkout]]\n", "- [[borrowers]] holds [[quick-checkout]]\n- [[briefing]] is provided by [[booking-app]]\n")),
]  # fmt: skip

RECORDS = "SCAT-RECORDS"  # has no shape: global, run by SCAT's function, never over a region


def seeds() -> list[dict]:
    base = build_base()
    out = []
    for rule, variant, what, (path, edit) in SEEDS:
        text = edit(base)
        assert base.get(path) != text, (rule, variant, "the edit changes nothing")
        out.append({"rule": rule, "variant": variant, "edit": what, "path": path, "text": text})
    return out


def recorded() -> dict:
    with gzip.open(DATA, "rt", encoding="utf-8") as f:
        return json.load(f)


def record() -> None:
    doc = {"base": build_base(), "seeds": seeds()}
    DATA.parent.mkdir(exist_ok=True)
    with gzip.GzipFile(DATA, "wb", mtime=0) as raw:  # no timestamp: the same bytes each time
        raw.write(json.dumps(doc, indent=1, sort_keys=True).encode("utf-8"))


# ---- the tests


def test_the_recording_is_what_this_module_generates():
    doc = recorded()
    assert doc["base"] == build_base()
    assert doc["seeds"] == seeds()


def test_each_seed_is_an_edit_to_one_file_of_the_base():
    doc = recorded()
    for s in doc["seeds"]:
        changed = {s["path"]} if doc["base"].get(s["path"]) != s["text"] else set()
        assert len(changed) == 1, s["rule"]


def test_every_rule_id_of_the_shapes_has_a_seed_and_the_one_without_a_shape_is_named():
    stated = set(re.findall(r'conform:rule "([^"]+)"', SHAPES.read_text()))
    seeded = {s["rule"] for s in recorded()["seeds"]}
    assert stated == seeded, sorted(stated ^ seeded)
    assert len(stated) == 31 and RECORDS not in stated


if __name__ == "__main__":
    record()
    print(f"recorded {len(seeds())} seeds in {DATA}", file=sys.stderr)
