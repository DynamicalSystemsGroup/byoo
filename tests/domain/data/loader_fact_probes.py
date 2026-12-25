"""WP5e-U6b (D-5): the probe vaults of the loader facts L1 to L13 (`docs/rule-form/loader-facts.md`).

One small vault for each fact (more than one where the alternatives of a fact cannot be in one vault: a missing
key and a bad value of the attribution mode, say). `tests/domain/test_loader_facts.py` runs both loaders (the
stand-in `scat_stand_in.py` and the real adapter `scat_vault_adapter.py`) over each and asserts the fact is stated,
equal between them and equal to what the document says.

Runs in SCAT's environment (the old words of L13 are read from SCAT's migration, `scat_tools.ops.migrate`, where
SCAT's own guard exempts them; no old word is written in this file):

    uv run --frozen --all-packages python tests/domain/data/loader_fact_probes.py          # write the recorded file
    uv run --frozen --all-packages python tests/domain/data/loader_fact_probes.py --check  # is the file current?

The recorded file (`loader_fact_probes.json.gz`) is `{probe id: {"fact": "L<n>", "files": {path: text}}}`; the
test reads it and writes each vault under a temporary folder.
"""

import gzip
import json
import sys
from pathlib import Path

from scat_tools.ops.migrate import INDEX, OLD, OLD_CAP_KEY

OUT = Path(__file__).with_name("loader_fact_probes.json.gz")


def page(type_: str, title: str, *, status: str = "done", extra: str = "", body: str = "") -> str:
    lines = ["---", f"type: {type_}", f"status: {status}", f'title: "{title}"', 'description: "D"']
    if extra:
        lines.append(extra.rstrip("\n"))
    return "\n".join([*lines, "---"]) + "\n" + body


def narrative(account: str, section: str, *, extra: str = "") -> str:
    """A narrative: the account, then the section (`## Edges told` and its table, or `## Statements`)."""
    lines = ["---", "type: narrative", "kind: scenario", "status: done", 'title: "Desk day"']
    lines += ['description: "D"', "claim_type: actual"]
    if extra:
        lines.append(extra.rstrip("\n"))
    return "\n".join([*lines, "---"]) + "\n\n" + account + "\n\n" + section


HEADER = "| from | type | to | note |"
SEP = "|---|---|---|---|"
TOML = 'attribution = "optional"\n'
NODES = {
    "concern/c1.md": page("concern", "C1"),
    "concern/c2.md": page("concern", "C2"),
    "concern/c3.md": page("concern", "C3"),
}
ACCOUNT = "The [[c1]] and the [[c2]] meet.\n"


def edges(*rows: str, header: str = HEADER, sep: str | None = SEP) -> str:
    lines = ["## Edges told", "", header]
    if sep is not None:
        lines.append(sep)
    return "\n".join([*lines, *rows]) + "\n"


def statements(*items: str) -> str:
    return "## Statements\n\n" + "\n".join(f"- {i}" for i in items) + "\n"


def vault(files: dict[str, str], toml: str | None = TOML) -> dict[str, str]:
    return ({"scat.toml": toml} if toml is not None else {}) | files


def probes() -> dict[str, dict]:
    out: dict[str, dict] = {}

    def add(pid: str, files: dict[str, str]) -> None:
        out[pid] = {"fact": pid.split("-")[0], "files": files}

    # L1: the configuration is a record (a mode, the caps that are an integer of 1 or more, a verdict)
    add(
        "L1",
        vault(
            {"stakeholder/s1.md": page("stakeholder", "S1"), **NODES},
            'attribution = "required"\n[caps]\nstakeholder = 2\nconcern = 5\naffordance = 0\n',
        ),
    )
    add("L1-key-missing", vault({**NODES}, "[caps]\nconcern = 5\n"))
    add("L1-bad-value", vault({**NODES}, 'attribution = "sometimes"\n'))

    # L2: raw values are kept: text, a null, a blank, a list, a number, a mapping, an `attributed_to` that is no list
    add(
        "L2",
        vault(
            {
                "concern/c1.md": page(
                    "concern",
                    "C1",
                    extra=(
                        "nothing:\n"
                        'blank: "  "\n'
                        "tags: [a, b]\n"
                        "count: 3\n"
                        "mapping: {k: v}\n"
                        "empty_list: []\n"
                    ),
                ),
                "narrative/n1.md": narrative(
                    ACCOUNT, edges(), extra="attributed_to: text-not-a-list\n"
                ),
                "concern/c2.md": page("concern", "C2"),
            }
        ),
    )

    # L3: rows and statements are edge records told by their narrative (a row of three cells is not well formed)
    add(
        "L3",
        vault(
            {
                **NODES,
                "narrative/n1.md": narrative(
                    ACCOUNT,
                    edges(
                        "| [[c1]] | reinforces | [[c2]] | a |", "| [[c2]] | reinforces | [[c3]] |"
                    )
                    + "\n"
                    + statements("[[c3]] reinforces [[c1]]"),
                ),
            }
        ),
    )

    # L4: a narrative whose table is malformed (the header names are not in order) is marked
    add(
        "L4",
        vault(
            {
                **NODES,
                "narrative/n1.md": narrative(
                    ACCOUNT,
                    edges(
                        "| [[c1]] | reinforces | [[c2]] | |", header="| from | to | type | note |"
                    ),
                ),
                "narrative/n2.md": narrative(ACCOUNT, edges("| [[c1]] | reinforces | [[c2]] | |")),
            }
        ),
    )

    # L5: pages by path; a link whose target does not exist is kept; an ambiguous name; body links and row ends differ
    add(
        "L5",
        vault(
            {
                "concern/c1.md": page("concern", "C1", body="\nSee [[c2]] and [[nowhere]].\n"),
                "concern/c2.md": page("concern", "C2"),
                "technology/twin.md": page("technology", "Twin"),
                "affordance/twin.md": page("affordance", "Twin"),
                "narrative/n1.md": narrative(
                    "The [[c1]] meets the [[twin]] and [[missing]].\n",
                    edges("| [[c1]] | reinforces | [[c2]] | |"),
                ),
            }
        ),
    )

    # L6: the hierarchy edge: `broader` that reaches one page of its own type, not itself (and two that do not)
    add(
        "L6",
        vault(
            {
                "concern/c1.md": page("concern", "C1", extra="broader: '[[c2]]'"),
                "concern/c2.md": page("concern", "C2"),
                "concern/c3.md": page("concern", "C3", extra="broader: '[[s1]]'"),
                "concern/c4.md": page("concern", "C4", extra="broader: '[[c4]]'"),
                "stakeholder/s1.md": page("stakeholder", "S1"),
            }
        ),
    )

    # L7: the line a front matter error names (and one that names none: the closing line is missing)
    add(
        "L7",
        vault(
            {
                **NODES,
                "concern/bad-yaml.md": "---\ntype: concern\ntitle: [unclosed\nstatus: done\n---\nbody\n",
                "concern/no-close.md": "---\ntype: concern\ntitle: x\n",
            }
        ),
    )

    # L8: the entries of the vault folder, two levels down, hidden names left out
    add(
        "L8",
        vault(
            {
                "concern/c1.md": page("concern", "C1"),
                "concern/deep/c2.md": page("concern", "C2"),
                "narrative/notes.txt": "x\n",
                "index/stakeholder.base": "filters:\n",
                ".hidden/c3.md": page("concern", "C3"),
                "readme.txt": "x\n",
            }
        ),
    )
    add("L8-no-config", vault({"concern/c1.md": page("concern", "C1")}, None))

    # L9: `scat.toml` as a TOML parser reads it (keys, the kind of `caps`, each entry with its TOML type)
    add(
        "L9",
        vault(
            {**NODES},
            'attribution = "required"\nedges = "statements"\n'
            '[caps]\nstakeholder = true\nconcern = 2.5\ntechnology = 3\nextra = "x"\n',
        ),
    )
    add("L9-invalid", vault({**NODES}, "attribution = [\n"))
    add("L9-caps-not-table", vault({**NODES}, 'attribution = "optional"\ncaps = 3\n'))
    # `caps` of each other TOML kind (the kind is the fact: a string, a float, a boolean, a list), and a cap entry that is a list
    for kind, written in (
        ("string", '"x"'),
        ("float", "2.5"),
        ("bool", "true"),
        ("list", "[1, 2]"),
    ):
        add(f"L9-caps-{kind}", vault({**NODES}, f'attribution = "optional"\ncaps = {written}\n'))
    add("L9-entry-list", vault({**NODES}, 'attribution = "optional"\n[caps]\nconcern = [1, 2]\n'))

    # L10: the layout of a table: header and separator cells in order, the count of cells and the closing bar of a row
    add(
        "L10",
        vault(
            {
                **NODES,
                "narrative/n1.md": narrative(
                    ACCOUNT,
                    edges(
                        "| [[c1]] | reinforces | [[c2]] | n |",
                        "| [[c2]] | reinforces | [[c3]] |",
                        "| [[c3]] | reinforces | [[c1]] | n | extra |",
                        "| [[c1]] | reinforces | [[c3]] | n",
                        header="| From | Type | To | Note |",
                        sep="|:--|---|--:|:-:|",
                    ),
                ),
            }
        ),
    )
    add(
        "L10-extra-header-cell",
        vault(
            {
                **NODES,
                "narrative/n1.md": narrative(
                    ACCOUNT,
                    edges(
                        "| [[c1]] | reinforces | [[c2]] | | |",
                        header="| from | type | to | note | more |",
                        sep="|---|---|---|---|---|",
                    ),
                ),
            }
        ),
    )

    # L11: the items of the `Statements` section as tokens (lead and trail text, links, the words between two links)
    add(
        "L11",
        vault(
            {
                **NODES,
                "narrative/n1.md": narrative(
                    ACCOUNT,
                    statements(
                        "[[c1]] reinforces [[c2]]",
                        "so [[c2]] supports and then reinforces [[c3]] indeed",
                        "[[c1|one]] reinforces  [[c3]]",
                        "no link at all",
                        "[[c1]]",
                    ),
                ),
            }
        ),
    )

    # L12: the statements the grammar accepts, each hop between two occurrences scoped to the narrative that tells it
    add(
        "L12",
        vault(
            {
                **NODES,
                "narrative/n1.md": narrative(
                    ACCOUNT,
                    statements(
                        "[[c1]] reinforces [[c2]]",
                        "[[c2]] cares for [[c3]]",
                        "[[c2]] reinforces [[c3]] reinforces [[c1]]",
                    ),
                ),
                "narrative/n2.md": narrative(ACCOUNT, statements("[[c2]] reinforces [[c3]]")),
            }
        ),
    )

    # L13: the old-shape remnants (the old words are SCAT's: `OLD`, `OLD_CAP_KEY`, `INDEX` of its migration)
    old_page = page(OLD, "Old")
    old_cap = f"{OLD_CAP_KEY} = 3\n"
    add("L13-clean", vault({**NODES}))
    add(
        "L13",
        vault({f"{OLD}/o1.md": old_page, f"{INDEX}/{OLD}.base": "filters:\n"}, TOML + old_cap),
    )
    add("L13-folder", vault({f"{OLD}/readme.txt": "x\n"}))
    add("L13-page-type", vault({"concern/o1.md": old_page}))
    add("L13-index-file", vault({f"{INDEX}/{OLD}.base": "filters:\n"}))
    add("L13-cap-key", vault({**NODES}, TOML + old_cap))
    return out


def encoded() -> bytes:
    text = json.dumps(probes(), sort_keys=True, indent=0, ensure_ascii=False)
    return gzip.compress(text.encode("utf-8"), mtime=0)


if __name__ == "__main__":
    if "--check" in sys.argv:
        current = gzip.decompress(OUT.read_bytes()) == gzip.decompress(encoded())
        print("current" if current else "STALE: run this script without --check")
        sys.exit(0 if current else 1)
    OUT.write_bytes(encoded())
    print(f"wrote {OUT} ({len(probes())} probes)")
