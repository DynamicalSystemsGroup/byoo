# CLI reference

!!! tip "Your next step"
    Open a terminal in your vault folder and type `uv run scat --help`.

## Before you start

- A vault folder with a `scat.toml` file in it, for example a copy of the template. [Getting started](../getting-started.md) makes one.
- You type every command in that folder, starting with `uv run`, as in `uv run scat check`. The `--help` blocks below show `scat` alone, which is what the program calls itself.
- Every command has a twin you call from Python: `import scat_tools` in `uv run python`. The twins are in the [Python API reference](api.md), and they give the same messages.

The blocks below hold the exact output of `--help`. If your window is narrower or wider than 80 columns, your own `--help` wraps the lines differently.

The MCP server offers the same operations to a chat: see the [MCP server reference](mcp.md).

## Machine-readable output

Every command takes `--json`. It prints exactly one JSON document on stdout and nothing else, and the exit code is the same as without it. A program such as a plugin reads that document instead of the message. The Python twins return the same data from `to_dict()` (see the [Python API reference](api.md#machine-readable-output)). The fields, and the rule for when `schema_version` changes, are in the [machine interface contract](https://github.com/DynamicalSystemsGroup/scat-tools/blob/dev/contracts/machine-interface.md).

The examples below show `--json` once for each command, with the output a fresh copy of the template gives at that point in the page. These JSON blocks are for reading: they are not run by the docs test.

## scat

```text
usage: scat [-h] <command> ...

Check and work on a SCAT knowledge-graph vault. Every command has a REPL twin
(`import scat_tools`) that gives the same messages.

positional arguments:
  <command>
    check               Check the vault against the rules. PAGE is a page name
                        or its path from the vault folder; without it, the
                        whole vault. Writes nothing.
    status              Show each page's status and the counts. PAGE is a page
                        name or its path from the vault folder; without it,
                        the whole vault.
    set-status          Set a page's status to stub, draft or done.
    index               Write the index page `index/<type>.base` of each type
                        that has none. Never rewrites one.
    stub                Create a stub page: a node (stakeholder, concern,
                        affordance or technology), a narrative, or, where the
                        vault's attribution mode is required or optional, a
                        contributor page.
    stub-links          Create the node pages that the ends of rows link and
                        the vault lacks. PAGE limits it to one page.
    record-edge         Record an edge: add its row to each narrative named by
                        --told-by that has none, stubbing a missing node or
                        narrative. Leaves the links as they are. Refuses a
                        narrative that is done.
    remove-edge         Remove an edge: delete its rows, from the narratives
                        named by --told-by or, without it, from every
                        narrative that tells it. Leaves the links. Refuses a
                        narrative that is done.
    merge               Fold node page A into node page B, two pages of one
                        type: every link to A in the narratives and node pages
                        becomes a link to B, A's body is added to B under a
                        heading that names A, A's description is dropped, and
                        A's page is removed. A is folded into B, never the
                        other way round. Refuses, and writes nothing, for a
                        pair of different types, a page that is not a node
                        page, a contributor page that links A, or a merge that
                        would give a narrative two rows for one edge. With
                        --plan it writes nothing and shows what the merge
                        would do.
    migrate-stakeholder
                        Move a vault that still names the S layer `group` to
                        the stakeholder, once: rename the folder `group/` to
                        `stakeholder/`, rewrite `type: group` to `type:
                        stakeholder` in each page, replace `index/group.base`,
                        and move `stakeholder_group_cap` into the
                        `stakeholder` entry of the `[caps]` table in
                        `scat.toml`. It changes no other text. Run twice, it
                        reports `unchanged`. Refuses, and writes nothing, when
                        `group/` and `stakeholder/` both exist. With --plan it
                        writes nothing and shows what it would do.
    split-plan          Show what you must re-link to split node page A in
                        two: each narrative that links A, with every link and
                        every Edges told row that names A. You assign each
                        narrative to A or to a new page. Writes nothing.
    fingerprint         Show a narrative's fingerprint: its nodes by layer and
                        the edges its rows tell; with --candidates, also the
                        candidates (pairs the account links that no row
                        joins). NARRATIVE is a name; without it, every
                        narrative. Writes nothing.
    edges               Show every edge of one type, with the narratives that
                        tell it and its status. Writes nothing.
    layered             Show the layered view: the union of the fingerprints
                        of the narratives named by --narrative, or, without
                        it, of every narrative; with --candidates, also the
                        candidates (pairs the account links that no row
                        joins). Writes nothing.
    trace               Follow edges from a node: up toward the stakeholders,
                        down toward the technologies, or both. The node itself
                        is left out. Writes nothing.
    evidence            Show everything the vault says of one node page: the
                        narratives that link it, each with the paragraph
                        around every link and the linking sentence between >>
                        and <<; its edges with the narratives that tell them;
                        and its adjacent nodes by layer. Writes nothing.
    copy-share          Show, for each node page, the share of its five-word
                        runs that appear word for word in a narrative, and the
                        narratives they come from; the most repeated pages
                        first. A high share is a prompt to look (`scat
                        evidence`), not a fault. NODE is a name; without it,
                        every node page. Writes nothing.
    review              Show where to look next: pairs of node pages of one
                        type that may be one node (with the shared adjacent
                        nodes, hubs marked, and the link texts coders used),
                        and pages whose accounts tell them to different other
                        ends, with the narratives grouped. A prompt to read,
                        not a finding. Writes nothing.
    attribution         Show the narratives by contributor: each contributor
                        page with the narratives that name it, and the
                        narratives that name none. Refuses where the vault's
                        attribution mode is disallowed. Writes nothing.
    export-edges        Write each edge table to DIR as `<type>.csv` and
                        `<type>.md`. Overwrites a file only when its content
                        differs; makes DIR if it is not there. Refuses where
                        `scat edges` would, and then writes nothing.
    guide               Show the guide of a lifecycle stage (plan, capture,
                        code, analyse or report), or, without STAGE, the index
                        of the stages and their moves. Needs no vault. Writes
                        nothing.
    draw                Draw a view as an image (needs the extra `draw`):
                        `.png` or `.svg`.

options:
  -h, --help            show this help message and exit

Run `scat <command> --help` for a command.
```

`scat` has twenty-two commands. Each prints a message and exits with a code:

| Exit code | Meaning |
|---|---|
| 0 | No error and no refusal. Warnings alone give 0. |
| 1 | An error was found, or the command refused: it says why and gives a `Fix:` line. |
| 2 | The command line cannot be read (a missing argument, an unknown command). Nothing is run. |

Every command takes `--root ROOT`, the vault folder (default: the current folder). A command that refuses writes nothing.

=== "Python"

    ```python
    import scat_tools

    print(scat_tools.__doc__)
    ```

    ```text
    scat_tools: check and work on a SCAT knowledge-graph vault from the Python REPL.

        import scat_tools

        scat_tools.check()                     # the whole vault in the current directory
        scat_tools.check("concern/x.md")       # one page (a name or a path)
        scat_tools.check("x", neighborhood=True)
        scat_tools.status()                    # the same three scopes, for status
        scat_tools.set_status("x", "draft")
        scat_tools.index()
        scat_tools.stub("x", type="concern")
        scat_tools.stub_links()                # or stub_links("x")
        scat_tools.record_edge("holds", "a", "b", ["narrative-name"], note="")
        scat_tools.merge("a", "b", plan=True)  # fold node page a into b (plan=False applies it); split_plan("a")
        scat_tools.migrate_stakeholder()       # once, for a vault that still names the S layer `group` (plan=True shows it)
        scat_tools.remove_edge("a", "b")       # or remove_edge("a", "b", ["narrative-name"])
        scat_tools.load()                      # the knowledge graph, derived from the pages
        scat_tools.fingerprint("narrative-name")   # views: also edge_table("holds"), layered(), trace("node")
        scat_tools.evidence("node")            # one node: its narratives, paragraphs, edges and adjacent nodes
        scat_tools.copy_share()                # how much of each node page repeats a narrative, word for word
        scat_tools.review()                    # pages that may be one node, and pages to re-read
        scat_tools.attribution()               # narratives by contributor (where the vault's mode allows attribution)
        scat_tools.export_edges("tables")      # the three edge tables, as CSV and Markdown, into this folder
        scat_tools.guide("code")               # a lifecycle stage's guide (no stage: the index); no vault needed

    Each call takes `root=` (the vault folder; default: the current directory) and returns an object whose
    `str()` is the message the `scat` command prints, and which prints as that message. `.ok` is False when
    there is an error or a refusal (warnings alone leave it True): it is what the command's exit code is.
    ```

=== "CLI"

    ```bash
    uv run scat --help
    ```

    The output is the block above.

## scat check

```text
usage: scat check [-h] [--root ROOT] [--json] [--neighborhood] [PAGE]

Check the vault against the rules. PAGE is a page name or its path from the vault folder; without it, the whole vault. Writes nothing.

positional arguments:
  PAGE            check this page only

options:
  -h, --help      show this help message and exit
  --root ROOT     the vault folder, the one with scat.toml (default: here)
  --json          print the result as one JSON document (machine-interface
                  contract), nothing else
  --neighborhood  check PAGE and every page one link away, in either direction

REPL: `scat_tools.check()`, `scat_tools.check("<page>")`, `scat_tools.check("<page>", neighborhood=True)`
```

Checks the whole vault, one page, or one page and every page one link away. It writes nothing. It prints each problem with its rule id and a `Fix:` line, then a count line, or `no problems`.

Exit codes: 0 when there are no errors (warnings are fine), 1 when there is an error or a refusal (a page that is not there, a vault folder that is not there, `--neighborhood` without `PAGE`).

=== "Python"

    ```python
    scat_tools.check()
    scat_tools.check("anonymity", neighborhood=True)
    ```

    ```text
    no problems
    no problems
    ```

=== "CLI"

    ```bash
    uv run scat check
    uv run scat check anonymity --neighborhood
    ```

    ```text
    no problems
    no problems
    ```

With `--json`, on the unchanged template:

```text
$ uv run scat check --json
```

```json
{
  "schema_version": 3,
  "kind": "check",
  "operation": "check",
  "ok": true,
  "mode": "disallowed",
  "problems": []
}
```

To see a problem with a fix a program can apply, change `[[cap-setting]]` to `[[cap-settin]]` in the second row of the table of `narrative/groups-under-a-cap-pitch.md` (line 22), a one-letter typo in a link. The fix has three options: a `replace-text` edit that writes the right name, a `command` that creates the missing page, and a `delete-line` edit. `scat check` exits with 1.

```text
$ uv run scat check --json
```

```json
{
  "schema_version": 3,
  "kind": "check",
  "operation": "check",
  "ok": false,
  "mode": "disallowed",
  "problems": [
    {
      "rule": "SCAT-DONE-END-NOPAGE",
      "severity": "error",
      "file": "narrative/groups-under-a-cap-pitch.md",
      "line": 22,
      "column": 55,
      "field": null,
      "where": "row 2 cell `to`",
      "what": "[[cap-settin]] does not reach a page (no page is named cap-settin)",
      "repeat": 1,
      "fix": {
        "kind": "options",
        "options": [
          {
            "kind": "exact",
            "text": "replace `[[cap-settin]]` with `[[cap-setting]]`",
            "edits": [
              {
                "action": "replace-text",
                "file": "narrative/groups-under-a-cap-pitch.md",
                "line": 22,
                "column": 55,
                "find": "[[cap-settin]]",
                "replace": "[[cap-setting]]"
              }
            ]
          },
          {
            "kind": "exact",
            "text": "run `scat stub cap-settin --type technology` (REPL: `scat_tools.stub(\"cap-settin\", type=\"technology\")`) to create a technology page",
            "command": {
              "argv": [
                "stub",
                "cap-settin",
                "--type",
                "technology"
              ],
              "repl": "scat_tools.stub(\"cap-settin\", type=\"technology\")"
            }
          },
          {
            "kind": "exact",
            "text": "delete the row",
            "edits": [
              {
                "action": "delete-line",
                "file": "narrative/groups-under-a-cap-pitch.md",
                "line": 22,
                "find": "| [[groups-clustered-under-a-cap]] | is provided by | [[cap-settin]] | The cap setting is what fixes the number of stakeholders. The cap is a per-instance parameter; the example vault sets it to 6. |"
              }
            ]
          }
        ],
        "notes": []
      },
      "text": "error [SCAT-DONE-END-NOPAGE] narrative/groups-under-a-cap-pitch.md:22:55 row 2 cell `to`: [[cap-settin]] does not reach a page (no page is named cap-settin)\n  Fix, choose one:\n    1. replace `[[cap-settin]]` with `[[cap-setting]]`\n    2. run `scat stub cap-settin --type technology` (REPL: `scat_tools.stub(\"cap-settin\", type=\"technology\")`) to create a technology page\n    3. delete the row"
    }
  ]
}
```

Change the typo back (`[[cap-settin]]` to `[[cap-setting]]`) before you type the next commands, which assume the narrative as the template has it.

## scat status

```text
usage: scat status [-h] [--root ROOT] [--json] [--neighborhood] [PAGE]

Show each page's status and the counts. PAGE is a page name or its path from the vault folder; without it, the whole vault.

positional arguments:
  PAGE            show this page only

options:
  -h, --help      show this help message and exit
  --root ROOT     the vault folder, the one with scat.toml (default: here)
  --json          print the result as one JSON document (machine-interface
                  contract), nothing else
  --neighborhood  show PAGE and every page one link away, in either direction

REPL: `scat_tools.status()`, `scat_tools.status("<page>")`, `scat_tools.status("<page>", neighborhood=True)`
```

Shows the status of each page, then the counts. It writes nothing. The status is `stub`, `draft` or `done`.

Exit codes: 0, or 1 for a refusal (a page that is not there, a vault folder that is not there, `--neighborhood` without `PAGE`).

=== "Python"

    ```python
    scat_tools.status("anonymity")
    scat_tools.status("anonymity", neighborhood=True)
    ```

    ```text
    done         concern/anonymity.md
    1 done
    done         concern/anonymity.md
    done         concern/attribution.md
    done         narrative/groups-under-a-cap-pitch.md
    done         narrative/notes-at-a-chatham-house-session.md
    4 done
    ```

=== "CLI"

    ```bash
    uv run scat status anonymity
    uv run scat status anonymity --neighborhood
    ```

    ```text
    done         concern/anonymity.md
    1 done
    done         concern/anonymity.md
    done         concern/attribution.md
    done         narrative/groups-under-a-cap-pitch.md
    done         narrative/notes-at-a-chatham-house-session.md
    4 done
    ```

With `--json`:

```text
$ uv run scat status anonymity --json
```

```json
{
  "schema_version": 3,
  "kind": "status",
  "operation": "status",
  "ok": true,
  "mode": "disallowed",
  "scope": "page",
  "rows": [
    {
      "path": "concern/anonymity.md",
      "name": "anonymity",
      "type": "concern",
      "status": "done"
    }
  ],
  "counts": {
    "stub": 0,
    "draft": 0,
    "done": 1,
    "other": 0
  },
  "notes": []
}
```

## scat set-status

```text
usage: scat set-status [-h] [--root ROOT] [--json] PAGE STATUS

Set a page's status to stub, draft or done.

positional arguments:
  PAGE         the page's name or path
  STATUS       stub, draft or done

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.set_status("<page-name>", "<status>")`
```

Changes the `status:` line of one page and nothing else in the file. `PAGE` is a name or a path. Setting a narrative or a node to `done` is judged as the page would stand at `done`, and refused while it would fail: the refusal lists each error with its fix and writes nothing (see [Coding](../coding.md#6-set-it-to-done)).

Exit codes: 0 when the status was changed or already was that value, 1 for a refusal (not a status, no such page, a page that would fail at `done`).

=== "Python"

    ```python
    scat_tools.set_status("anonymity", "draft")
    ```

    ```text
    changed concern/anonymity.md
    note: `status` set to draft (was done)
    ```

=== "CLI"

    ```bash
    uv run scat set-status attribution draft
    ```

    ```text
    changed concern/attribution.md
    note: `status` set to draft (was done)
    ```

The CLI example uses a different page from the Python one, so both can run in one vault. Running either again prints `unchanged` and a note that the status is already `draft`, and still exits with 0.

With `--json`:

```text
$ uv run scat set-status attribution draft --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "set-status",
  "ok": true,
  "mode": "disallowed",
  "created": [],
  "changed": [],
  "unchanged": [
    "concern/attribution.md"
  ],
  "refused": [],
  "notes": [
    "status is already draft"
  ]
}
```

A refusal has the same shape, with `ok` false and the reason in `refused`; the exit code is 1:

```text
$ uv run scat set-status attribution finished --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "set-status",
  "ok": false,
  "mode": "disallowed",
  "created": [],
  "changed": [],
  "unchanged": [],
  "refused": [
    {
      "subject": "status `finished`",
      "why": "this is not a status",
      "fix": {
        "kind": "manual",
        "options": [
          {
            "kind": "manual",
            "text": "use one of: stub, draft, done (stub: a name, perhaps some metadata; draft: content, not yet complete; done: complete, conformant and signed off by the coder)"
          }
        ],
        "notes": []
      }
    }
  ],
  "notes": []
}
```

## scat index

```text
usage: scat index [-h] [--root ROOT] [--json]

Write the index page `index/<type>.base` of each type that has none. Never rewrites one.

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.index()`
```

Writes `index/<type>.base`, the index page of each type, for each one that is missing, and never rewrites one. It prints one line per file: `created`, `changed` or `unchanged`. The template ships all five, so on it every line says `unchanged`.

Exit codes: 0, or 1 for a refusal (another file holds an index page's name).

=== "Python"

    ```python
    scat_tools.index()
    ```

    ```text
    unchanged index/stakeholder.base
    unchanged index/concern.base
    unchanged index/affordance.base
    unchanged index/technology.base
    unchanged index/narrative.base
    ```

=== "CLI"

    ```bash
    uv run scat index
    ```

    ```text
    unchanged index/stakeholder.base
    unchanged index/concern.base
    unchanged index/affordance.base
    unchanged index/technology.base
    unchanged index/narrative.base
    ```

With `--json`:

```text
$ uv run scat index --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "index",
  "ok": true,
  "mode": "disallowed",
  "created": [],
  "changed": [],
  "unchanged": [
    "index/stakeholder.base",
    "index/concern.base",
    "index/affordance.base",
    "index/technology.base",
    "index/narrative.base"
  ],
  "refused": [],
  "notes": []
}
```

## scat stub

```text
usage: scat stub [-h] [--root ROOT] [--json] --type TYPE NAME

Create a stub page: a node (stakeholder, concern, affordance or technology), a narrative, or, where the vault's attribution mode is required or optional, a contributor page.

positional arguments:
  NAME         the new page's name: a-z, 0-9 and hyphens

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else
  --type TYPE  the page's type, one of: stakeholder, concern, affordance,
               technology, narrative, contributor

REPL: `scat_tools.stub("<page-name>", type="<type>")`
```

Creates one page with `status: stub`. The `--type` option is required. A node (`stakeholder`, `concern`, `affordance`, `technology`), a `narrative`, or a `contributor` page. A narrative stub also carries an empty `timeframe:` line for you to fill. A contributor page is made only where the vault's attribution mode (in `scat.toml`) is `required` or `optional`; in `disallowed` mode the command refuses and says that the vault holds no contributor page.

Exit codes: 0 when the page was created, 1 for a refusal (not a legal name, a file already has the name, not a stubbable type, the stakeholder cap, or a contributor page where the attribution mode is `disallowed`). A missing `--type` is a command line that cannot be read: exit code 2.

The CLI example uses different names from the Python one, so both can run in one vault.

=== "Python"

    ```python
    scat_tools.stub("reading-group", type="concern")
    scat_tools.stub("desk-notes-one", type="narrative")
    ```

    ```text
    created concern/reading-group.md
    created narrative/desk-notes-one.md
    ```

=== "CLI"

    ```bash
    uv run scat stub study-circle --type concern
    uv run scat stub desk-notes-two --type narrative
    ```

    ```text
    created concern/study-circle.md
    created narrative/desk-notes-two.md
    ```

With `--json`:

```text
$ uv run scat stub study-circle-two --type concern --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "stub",
  "ok": true,
  "mode": "disallowed",
  "created": [
    "concern/study-circle-two.md"
  ],
  "changed": [],
  "unchanged": [],
  "refused": [],
  "notes": []
}
```

## scat stub-links

```text
usage: scat stub-links [-h] [--root ROOT] [--json] [PAGE]

Create the node pages that the ends of rows link and the vault lacks. PAGE limits it to one page.

positional arguments:
  PAGE         look at this page's links only

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.stub_links()`, `scat_tools.stub_links("<page>")`
```

Creates the node pages that the ends of rows link and the vault lacks, each of the type its layer fixes, from one page or the whole vault. A link elsewhere in a narrative names no layer, so it is reported as a note and made with `scat stub`. When there is nothing to create it prints `stub-links: nothing to do`.

Exit codes: 0 when it created pages or had nothing to do, 1 for a refusal (the stakeholder cap, a page that is not there).

=== "Python"

    ```python
    scat_tools.stub_links()
    ```

    ```text
    stub-links: nothing to do
    ```

=== "CLI"

    ```bash
    uv run scat stub-links
    ```

    ```text
    stub-links: nothing to do
    ```

With `--json`:

```text
$ uv run scat stub-links --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "stub-links",
  "ok": true,
  "mode": "disallowed",
  "created": [],
  "changed": [],
  "unchanged": [],
  "refused": [],
  "notes": []
}
```

## scat record-edge

```text
usage: scat record-edge [-h] [--root ROOT] [--json] --told-by NARRATIVE
                        [--note TEXT]
                        TYPE FROM TO

Record an edge: add its row to each narrative named by --told-by that has none, stubbing a missing node or narrative. Leaves the links as they are. Refuses a narrative that is done.

positional arguments:
  TYPE                 one of: holds (stakeholder then concern), addressed-by
                       (concern then affordance), provided-by (affordance then
                       technology)
  FROM                 the name of the node at the first end
  TO                   the name of the node at the second end

options:
  -h, --help           show this help message and exit
  --root ROOT          the vault folder, the one with scat.toml (default:
                       here)
  --json               print the result as one JSON document (machine-
                       interface contract), nothing else
  --told-by NARRATIVE  the narrative that tells the edge; repeat it for each
                       narrative
  --note TEXT          the row's note (default: none)

REPL: `scat_tools.record_edge("<type>", "<from>", "<to>", ["<narrative>"], note="<text>")`
```

Records an edge: adds its row to each narrative named by `--told-by` that has none, makes a missing node or narrative as a stub, and leaves every link alone. `TYPE` is `holds`, `addressed-by` or `provided-by` (the verb, such as `"is addressed by"`, is accepted too). If a narrative already has the row it prints `unchanged` and writes nothing. `--note` is the row's note.

Exit codes: 0 when it changed or found the row there, 1 for a refusal (a narrative that is `done`, an unknown type, ends in the wrong layers, the same name at both ends).

=== "Python"

    ```python
    scat_tools.record_edge("holds", "project-leads", "reading-group", ["desk-notes-one"], note="Said twice.")
    ```

    ```text
    changed narrative/desk-notes-one.md
    note: added `| [[project-leads]] | holds | [[reading-group]] | Said twice. |` to narrative/desk-notes-one.md at line 12
    ```

=== "CLI"

    ```bash
    uv run scat record-edge holds project-leads study-circle --told-by desk-notes-two --note "Said twice."
    ```

    ```text
    changed narrative/desk-notes-two.md
    note: added `| [[project-leads]] | holds | [[study-circle]] | Said twice. |` to narrative/desk-notes-two.md at line 12
    ```

With `--json`, which adds the edge and the rows added:

```text
$ uv run scat record-edge addressed-by study-circle reading-shelf --told-by desk-notes-two --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "record-edge",
  "ok": true,
  "mode": "disallowed",
  "created": [
    "affordance/reading-shelf.md"
  ],
  "changed": [
    "narrative/desk-notes-two.md"
  ],
  "unchanged": [],
  "refused": [],
  "notes": [
    "added `| [[study-circle]] | is addressed by | [[reading-shelf]] | |` to narrative/desk-notes-two.md at line 13"
  ],
  "edge": {
    "type": "addressed-by",
    "from": "study-circle",
    "to": "reading-shelf",
    "narratives": [
      "desk-notes-two"
    ]
  },
  "rows_added": [
    {
      "narrative": "desk-notes-two",
      "file": "narrative/desk-notes-two.md",
      "line": 13,
      "note": ""
    }
  ],
  "rows_removed": []
}
```

## scat remove-edge

```text
usage: scat remove-edge [-h] [--root ROOT] [--json] [--told-by NARRATIVE]
                        FROM TO

Remove an edge: delete its rows, from the narratives named by --told-by or, without it, from every narrative that tells it. Leaves the links. Refuses a narrative that is done.

positional arguments:
  FROM                 the name of the node at the first end
  TO                   the name of the node at the second end

options:
  -h, --help           show this help message and exit
  --root ROOT          the vault folder, the one with scat.toml (default:
                       here)
  --json               print the result as one JSON document (machine-
                       interface contract), nothing else
  --told-by NARRATIVE  remove the rows of this narrative only; repeat it for
                       each narrative

REPL: `scat_tools.remove_edge("<from>", "<to>")`, `scat_tools.remove_edge("<from>", "<to>", ["<narrative>"])`
```

Removes an edge: deletes its rows, from the narratives named by `--told-by` or, without it, from every narrative that tells it. The links stay. It refuses a narrative that is `done`: set it to `draft` first. When no narrative tells the edge it prints `remove-edge: nothing to do`.

Exit codes: 0, or 1 for a refusal (a narrative that is `done`).

=== "Python"

    ```python
    scat_tools.remove_edge("project-leads", "reading-group")
    ```

    ```text
    changed narrative/desk-notes-one.md
    note: removed the row at line 12 of narrative/desk-notes-one.md
    note: the links stay in the narratives; remove one by hand if the account no longer names it
    ```

=== "CLI"

    ```bash
    uv run scat remove-edge project-leads study-circle
    ```

    ```text
    changed narrative/desk-notes-two.md
    note: removed the row at line 12 of narrative/desk-notes-two.md
    note: the links stay in the narratives; remove one by hand if the account no longer names it
    ```

With `--json`:

```text
$ uv run scat remove-edge study-circle reading-shelf --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "remove-edge",
  "ok": true,
  "mode": "disallowed",
  "created": [],
  "changed": [
    "narrative/desk-notes-two.md"
  ],
  "unchanged": [],
  "refused": [],
  "notes": [
    "removed the row at line 12 of narrative/desk-notes-two.md",
    "the links stay in the narratives; remove one by hand if the account no longer names it"
  ],
  "edge": {
    "type": "addressed-by",
    "from": "study-circle",
    "to": "reading-shelf",
    "narratives": []
  },
  "rows_added": [],
  "rows_removed": [
    {
      "narrative": "desk-notes-two",
      "file": "narrative/desk-notes-two.md",
      "line": 12,
      "note": ""
    }
  ]
}
```

## scat merge

```text
usage: scat merge [-h] [--root ROOT] [--json] [--plan] A B

Fold node page A into node page B, two pages of one type: every link to A in the narratives and node pages becomes a link to B, A's body is added to B under a heading that names A, A's description is dropped, and A's page is removed. A is folded into B, never the other way round. Refuses, and writes nothing, for a pair of different types, a page that is not a node page, a contributor page that links A, or a merge that would give a narrative two rows for one edge. With --plan it writes nothing and shows what the merge would do.

positional arguments:
  A            the node page that is folded in, and removed
  B            the node page that stays

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else
  --plan       show what the merge would do and write nothing

REPL: `scat_tools.merge("<a>", "<b>")`, `scat_tools.merge("<a>", "<b>", plan=True)`
```

Folds node page A into node page B, two pages of one type, when you have found that they name one node. A is folded into B: B stays and A goes.

- Every link to A in the narratives and node pages becomes a link to B, in the body only. A bare link in prose keeps what you read: `[[A]]` becomes `[[B|A]]`. A link that is a whole `from` or `to` cell of an `Edges told` row stays bare, `[[B]]`. An alias, a heading, a block reference and an embed keep their form. A link in a fenced block or a code span is not a link and is left as it is. A page's frontmatter is never changed.
- A's body is added to the end of B under the heading `## From A`, and nothing is added when A has no body. A's description is dropped: B keeps its own, and its status and other fields do not change.
- A's page is removed, and an index page that is missing is written.
- A narrative that is `done` stays `done`. The result lists each one whose text changed, so that you can read it again.

The merge is tried out before anything is written. The whole result is built in a temporary copy of the vault, which must pass the check with no new error, hold no link to A, and give the same graph as before with A renamed B: the same edges, the narratives that tell each, and each narrative's fingerprint. If any of that fails, nothing is written. With `--plan` the command does all of that and then stops: it prints what the merge would do and writes nothing.

It refuses, and writes nothing, for a name that is no page, one page named twice, a pair of different types, a page that is not a node page (a narrative or a contributor page), a contributor page whose body links A (it is listed: a merge never writes a contributor page), a page it reads or writes that has an error in the check, and a narrative that would end with two rows for one edge (both rows are listed: delete one, putting its note in the other, and run the command again). The assistant over MCP can show the plan but cannot apply a merge.

Exit codes: 0, or 1 for a refusal.

=== "Python"

    ```python
    scat_tools.merge("project-leads", "workshop-participants", plan=True)
    ```

    ```text
    merge plan: `project-leads` is folded into `workshop-participants`; nothing is written
      3 links to `project-leads` would be rewritten
    would change narrative/false-start-and-clean-restart.md (2 links)
    would change narrative/two-branches-and-tags-pitch.md (1 link)
    would remove stakeholder/project-leads.md
    would change 2 `done` narratives (they stay `done`): false-start-and-clean-restart, two-branches-and-tags-pitch
    note: `project-leads` has no body, so nothing is appended to `workshop-participants`
    note: the description of `project-leads` is dropped; `workshop-participants` keeps its own, and its status (`done`) and other fields are unchanged
    note: a `done` narrative whose text changes stays `done`: read it again before you rely on it
    ```

=== "CLI"

    ```bash
    uv run scat merge --plan project-leads workshop-participants
    ```

    The same text.

A pair of different types is refused, and nothing is written:

```text
$ uv run scat merge --plan project-leads gated-approval
refused project-leads and gated-approval: `project-leads` is a stakeholder and `gated-approval` is an affordance: a merge needs two pages of one type
  Fix: name two node pages of one type (stakeholder, concern, affordance, technology): `scat merge A B` folds A into B
```

With `--json`:

```text
$ uv run scat merge --plan project-leads workshop-participants --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "merge",
  "ok": true,
  "mode": "disallowed",
  "created": [],
  "changed": [
    "narrative/false-start-and-clean-restart.md",
    "narrative/two-branches-and-tags-pitch.md"
  ],
  "unchanged": [],
  "refused": [],
  "notes": [
    "`project-leads` has no body, so nothing is appended to `workshop-participants`",
    "the description of `project-leads` is dropped; `workshop-participants` keeps its own, and its status (`done`) and other fields are unchanged",
    "a `done` narrative whose text changes stays `done`: read it again before you rely on it"
  ],
  "plan": true,
  "removed": [
    "stakeholder/project-leads.md"
  ],
  "done_narratives": [
    "false-start-and-clean-restart",
    "two-branches-and-tags-pitch"
  ],
  "links_rewritten": [
    {
      "file": "narrative/false-start-and-clean-restart.md",
      "links": 2
    },
    {
      "file": "narrative/two-branches-and-tags-pitch.md",
      "links": 1
    }
  ]
}
```

In the document, `plan` is true when nothing was written (`changed` and `removed` are then what a merge would do), `removed` names the page folded in, `done_narratives` the `done` narratives whose text changes, and `links_rewritten` the number of links in each file.

## scat migrate-stakeholder

```text
usage: scat migrate-stakeholder [-h] [--root ROOT] [--json] [--plan]

Move a vault that still names the S layer `group` to the stakeholder, once: rename the folder `group/` to `stakeholder/`, rewrite `type: group` to `type: stakeholder` in each page, replace `index/group.base`, and move `stakeholder_group_cap` into the `stakeholder` entry of the `[caps]` table in `scat.toml`. It changes no other text. Run twice, it reports `unchanged`. Refuses, and writes nothing, when `group/` and `stakeholder/` both exist. With --plan it writes nothing and shows what it would do.

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else
  --plan       show what the migration would do and write nothing

REPL: `scat_tools.migrate_stakeholder()`, `scat_tools.migrate_stakeholder(plan=True)`
```

If your vault still has a `group/` folder, run `uv run scat migrate-stakeholder` once. It moves the vault to the stakeholder layer:

- The folder `group/` is renamed `stakeholder/`.
- `type: group` becomes `type: stakeholder` in each page of the folder.
- `index/group.base` is replaced by `index/stakeholder.base`.
- The line `stakeholder_group_cap = N` in `scat.toml` becomes `stakeholder = N` under a `[caps]` heading.

It changes no other text. Run a second time, it prints `unchanged` for each of the three. With `--plan` it writes nothing and prints what it would do. It refuses, and writes nothing, when `group/` and `stakeholder/` both exist: move the pages by hand into one folder and run it again.

The output below is from a vault that still has a `group/` folder. On a vault that is already in the new shape, every line says `unchanged`.

=== "Python"

    ```python
    scat_tools.migrate_stakeholder(plan=True)
    ```

    ```text
    note: plan: nothing is written; the migration would rename the folder `group/` to `stakeholder/`; rewrite `type: group` to `type: stakeholder` in 3 page(s); replace `index/group.base` with `index/stakeholder.base`; move `stakeholder_group_cap` into the `stakeholder` entry of `[caps]` in `scat.toml`
    ```

=== "CLI"

    ```bash
    uv run scat migrate-stakeholder --plan
    ```

    The same text.

Without `--plan` it writes, and prints one line for each file it changed:

```text
$ uv run scat migrate-stakeholder
changed index/stakeholder.base
changed scat.toml
changed stakeholder/facilitator-analysts.md
changed stakeholder/project-leads.md
changed stakeholder/workshop-participants.md
```

Run again, it finds nothing to do:

```text
$ uv run scat migrate-stakeholder
unchanged stakeholder
unchanged index/stakeholder.base
unchanged scat.toml
```

With `--json`, on a vault already in the new shape:

```text
$ uv run scat migrate-stakeholder --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "migrate-stakeholder",
  "ok": true,
  "mode": "disallowed",
  "created": [],
  "changed": [],
  "unchanged": [
    "stakeholder",
    "index/stakeholder.base",
    "scat.toml"
  ],
  "refused": [],
  "notes": []
}
```

## scat split-plan

```text
usage: scat split-plan [-h] [--root ROOT] [--json] A

Show what you must re-link to split node page A in two: each narrative that links A, with every link and every Edges told row that names A. You assign each narrative to A or to a new page. Writes nothing.

positional arguments:
  A            the node page to split

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.split_plan("<a>")`
```

Shows what you must re-link to split node page A in two, when you have found that it holds two nodes. It splits nothing and writes nothing. For each narrative (or node page) that links A it gives every link, by line and column, and every `Edges told` row that names A, as written. You assign each narrative to A or to a new page (made with `scat stub`), then edit each link and row by hand. A narrative that is `done` is yours to reopen first. For a stakeholder the plan notes the cap on stakeholders in `scat.toml` and whether a new stakeholder page would go over it; it does not refuse for that. A contributor page is never listed.

It refuses a name that is no page, a page that is not a node page, and a page it reads that has an error in the check.

Exit codes: 0, or 1 for a refusal.

=== "Python"

    ```python
    scat_tools.split_plan("project-leads")
    ```

    ```text
    split plan for `project-leads` (stakeholder): 2 pages, 3 links, 1 row to re-link; nothing is written
      narrative/false-start-and-clean-restart.md (narrative, done): links at line 13, 28
        row 1, line 28: | [[project-leads]] | holds | [[intent-without-drift]] | The project leads hold these as the concerns of the false-start story. |
      narrative/two-branches-and-tags-pitch.md (narrative, done): links at line 13
    note: you assign each narrative to `project-leads` or to a new page: make the new page with `scat stub <name> --type stakeholder`, then edit each link and row by hand
    note: narratives that are `done` are yours to reopen before you edit them: false-start-and-clean-restart, two-branches-and-tags-pitch
    note: the vault allows 6 stakeholders and has 3; a new stakeholder page makes 4
    ```

=== "CLI"

    ```bash
    uv run scat split-plan project-leads
    ```

    The same text.

With `--json` the document adds `node`, `node_type` and `pages`. Each page has `file`, `name`, `type`, `status`, `links` (`line`, `column`) and `rows` (`row`, `line`, `text`).

## scat fingerprint

```text
usage: scat fingerprint [-h] [--root ROOT] [--json] [--candidates] [NARRATIVE]

Show a narrative's fingerprint: its nodes by layer and the edges its rows tell; with --candidates, also the candidates (pairs the account links that no row joins). NARRATIVE is a name; without it, every narrative. Writes nothing.

positional arguments:
  NARRATIVE     show this narrative only

options:
  -h, --help    show this help message and exit
  --root ROOT   the vault folder, the one with scat.toml (default: here)
  --json        print the result as one JSON document (machine-interface
                contract), nothing else
  --candidates  also show the candidates: pairs of nodes the account links
                that no row joins

REPL: `scat_tools.fingerprint()`, `scat_tools.fingerprint("<narrative>", candidates=True)`
```

Shows what one narrative tells: its nodes by layer, the edges its rows tell (each with its status and every narrative that tells it), and, with `--candidates`, the candidates, which are pairs of nodes that the account links, that an edge type fits, and that no row joins. Without the option the fingerprint shows no candidates. Without `NARRATIVE` it shows every narrative, in path order. It writes nothing and never shows a relationship annotation.

It refuses, writing nothing, when the name is not a narrative, when two pages share the name, and when a page it draws has an error: the refusal carries those problems with their fixes.

Exit codes: 0, or 1 for a refusal.

=== "Python"

    ```python
    scat_tools.fingerprint("groups-under-a-cap-pitch")
    ```

    ```text
    fingerprint groups-under-a-cap-pitch (architecture, done)
      concern
        anonymity [draft]
      affordance
        groups-clustered-under-a-cap [done]
      technology
        cap-setting [done]
      edges
        addressed-by: anonymity -> groups-clustered-under-a-cap [done; told by groups-under-a-cap-pitch, notes-at-a-chatham-house-session]
        provided-by: groups-clustered-under-a-cap -> cap-setting [done; told by groups-under-a-cap-pitch]
    ```

=== "CLI"

    ```bash
    uv run scat fingerprint groups-under-a-cap-pitch
    ```

    ```text
    fingerprint groups-under-a-cap-pitch (architecture, done)
      concern
        anonymity [draft]
      affordance
        groups-clustered-under-a-cap [done]
      technology
        cap-setting [done]
      edges
        addressed-by: anonymity -> groups-clustered-under-a-cap [done; told by groups-under-a-cap-pitch, notes-at-a-chatham-house-session]
        provided-by: groups-clustered-under-a-cap -> cap-setting [done; told by groups-under-a-cap-pitch]
    ```

With `--json`:

```text
$ uv run scat fingerprint groups-under-a-cap-pitch --json
```

```json
{
  "schema_version": 3,
  "kind": "view",
  "operation": "fingerprint",
  "ok": true,
  "mode": "disallowed",
  "narratives": [
    {
      "name": "groups-under-a-cap-pitch",
      "kind": "architecture",
      "status": "done",
      "nodes": [
        {
          "name": "anonymity",
          "type": "concern",
          "status": "draft"
        },
        {
          "name": "groups-clustered-under-a-cap",
          "type": "affordance",
          "status": "done"
        },
        {
          "name": "cap-setting",
          "type": "technology",
          "status": "done"
        }
      ],
      "edges": [
        {
          "type": "addressed-by",
          "from": "anonymity",
          "to": "groups-clustered-under-a-cap",
          "narratives": [
            "groups-under-a-cap-pitch",
            "notes-at-a-chatham-house-session"
          ],
          "status": "done"
        },
        {
          "type": "provided-by",
          "from": "groups-clustered-under-a-cap",
          "to": "cap-setting",
          "narratives": [
            "groups-under-a-cap-pitch"
          ],
          "status": "done"
        }
      ]
    }
  ],
  "excluded": []
}
```

With `--candidates` each narrative also has a `candidates` list (here `"candidates": []`); without the option the key is absent.

## scat edges

```text
usage: scat edges [-h] [--root ROOT] [--json] TYPE

Show every edge of one type, with the narratives that tell it and its status. Writes nothing.

positional arguments:
  TYPE         one of: holds (stakeholder then concern), addressed-by (concern
               then affordance), provided-by (affordance then technology)

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.edge_table("<type>")`
```

Shows every edge of one type, in the order of the graph: the two ends, the narratives that tell it and its status. It writes nothing.

Exit codes: 0, or 1 for a refusal (a type that is not one of the three, a page it draws that has an error).

=== "Python"

    ```python
    scat_tools.edge_table("holds")
    ```

    ```text
    edges holds (stakeholder -> concern): 2
        holds: facilitator-analysts -> anonymity [done; told by notes-at-a-chatham-house-session]
        holds: project-leads -> intent-without-drift [done; told by false-start-and-clean-restart]
    ```

=== "CLI"

    ```bash
    uv run scat edges holds
    ```

    ```text
    edges holds (stakeholder -> concern): 2
        holds: facilitator-analysts -> anonymity [done; told by notes-at-a-chatham-house-session]
        holds: project-leads -> intent-without-drift [done; told by false-start-and-clean-restart]
    ```

With `--json`:

```text
$ uv run scat edges holds --json
```

```json
{
  "schema_version": 3,
  "kind": "view",
  "operation": "edges",
  "ok": true,
  "mode": "disallowed",
  "edge_type": "holds",
  "from_layer": "stakeholder",
  "to_layer": "concern",
  "rows": [
    {
      "type": "holds",
      "from": "facilitator-analysts",
      "to": "anonymity",
      "narratives": [
        "notes-at-a-chatham-house-session"
      ],
      "status": "done"
    },
    {
      "type": "holds",
      "from": "project-leads",
      "to": "intent-without-drift",
      "narratives": [
        "false-start-and-clean-restart"
      ],
      "status": "done"
    }
  ],
  "excluded": []
}
```

## scat layered

```text
usage: scat layered [-h] [--root ROOT] [--json] [--narrative NARRATIVE]
                    [--candidates]

Show the layered view: the union of the fingerprints of the narratives named by --narrative, or, without it, of every narrative; with --candidates, also the candidates (pairs the account links that no row joins). Writes nothing.

options:
  -h, --help            show this help message and exit
  --root ROOT           the vault folder, the one with scat.toml (default:
                        here)
  --json                print the result as one JSON document (machine-
                        interface contract), nothing else
  --narrative NARRATIVE
                        include this narrative; repeat it for each narrative
  --candidates          also show the candidates: pairs of nodes the account
                        links that no row joins

REPL: `scat_tools.layered()`, `scat_tools.layered(["<narrative>"], candidates=True)`
```

Shows the layered view: the union of the fingerprints of the narratives you name, or of every narrative when you name none. The nodes are grouped by layer, in layer order, and the edges are the rows those narratives tell. With `--candidates` it also lists the candidates, the pairs of nodes that the account links and that no row joins, each with its narrative. The node pages that no row tells (orphans) are listed with their type and status. It writes nothing.

Exit codes: 0, or 1 for a refusal (a name that is not a narrative, a page it draws that has an error).

=== "Python"

    ```python
    scat_tools.layered(["groups-under-a-cap-pitch"])
    ```

    ```text
    layered view of groups-under-a-cap-pitch
      concern
        anonymity [draft]
      affordance
        groups-clustered-under-a-cap [done]
      technology
        cap-setting [done]
      edges
        addressed-by: anonymity -> groups-clustered-under-a-cap [done; told by groups-under-a-cap-pitch, notes-at-a-chatham-house-session]
        provided-by: groups-clustered-under-a-cap -> cap-setting [done; told by groups-under-a-cap-pitch]
    ```

=== "CLI"

    ```bash
    uv run scat layered --narrative groups-under-a-cap-pitch
    ```

    ```text
    layered view of groups-under-a-cap-pitch
      concern
        anonymity [draft]
      affordance
        groups-clustered-under-a-cap [done]
      technology
        cap-setting [done]
      edges
        addressed-by: anonymity -> groups-clustered-under-a-cap [done; told by groups-under-a-cap-pitch, notes-at-a-chatham-house-session]
        provided-by: groups-clustered-under-a-cap -> cap-setting [done; told by groups-under-a-cap-pitch]
    ```

With `--json`:

```text
$ uv run scat layered --narrative groups-under-a-cap-pitch --json
```

```json
{
  "schema_version": 3,
  "kind": "view",
  "operation": "layered",
  "ok": true,
  "mode": "disallowed",
  "narratives": [
    "groups-under-a-cap-pitch"
  ],
  "nodes": {
    "stakeholder": [],
    "concern": [
      {
        "name": "anonymity",
        "type": "concern",
        "status": "draft"
      }
    ],
    "affordance": [
      {
        "name": "groups-clustered-under-a-cap",
        "type": "affordance",
        "status": "done"
      }
    ],
    "technology": [
      {
        "name": "cap-setting",
        "type": "technology",
        "status": "done"
      }
    ]
  },
  "edges": [
    {
      "type": "addressed-by",
      "from": "anonymity",
      "to": "groups-clustered-under-a-cap",
      "narratives": [
        "groups-under-a-cap-pitch",
        "notes-at-a-chatham-house-session"
      ],
      "status": "done"
    },
    {
      "type": "provided-by",
      "from": "groups-clustered-under-a-cap",
      "to": "cap-setting",
      "narratives": [
        "groups-under-a-cap-pitch"
      ],
      "status": "done"
    }
  ],
  "excluded": []
}
```

## scat trace

```text
usage: scat trace [-h] [--root ROOT] [--json] [--direction DIRECTION] NODE

Follow edges from a node: up toward the stakeholders, down toward the technologies, or both. The node itself is left out. Writes nothing.

positional arguments:
  NODE                  the name of a stakeholder, concern, affordance or
                        technology

options:
  -h, --help            show this help message and exit
  --root ROOT           the vault folder, the one with scat.toml (default:
                        here)
  --json                print the result as one JSON document (machine-
                        interface contract), nothing else
  --direction DIRECTION
                        up, down or both (default: both)

REPL: `scat_tools.trace("<node>")`, `scat_tools.trace("<node>", "<direction>")`
```

Follows edges from a node, and shows the nodes it reaches in layer order and the edges it walked. `up` goes toward the stakeholders, `down` toward the technologies, `both` (the default) does both. It writes nothing.

Exit codes: 0, or 1 for a refusal (a name that is not a node, a direction that is not one of the three, a page it draws that has an error).

=== "Python"

    ```python
    scat_tools.trace("anonymity", "up")
    ```

    ```text
    trace anonymity (up)
     up
      stakeholder
        facilitator-analysts [done]
      edges
        holds: facilitator-analysts -> anonymity [done; told by notes-at-a-chatham-house-session]
    ```

=== "CLI"

    ```bash
    uv run scat trace anonymity --direction up
    ```

    ```text
    trace anonymity (up)
     up
      stakeholder
        facilitator-analysts [done]
      edges
        holds: facilitator-analysts -> anonymity [done; told by notes-at-a-chatham-house-session]
    ```

With `--json`:

```text
$ uv run scat trace anonymity --direction up --json
```

```json
{
  "schema_version": 3,
  "kind": "view",
  "operation": "trace",
  "ok": true,
  "mode": "disallowed",
  "node": "anonymity",
  "direction": "up",
  "up": [
    {
      "name": "facilitator-analysts",
      "type": "stakeholder",
      "status": "done"
    }
  ],
  "down": [],
  "edges": [
    {
      "type": "holds",
      "from": "facilitator-analysts",
      "to": "anonymity",
      "narratives": [
        "notes-at-a-chatham-house-session"
      ],
      "status": "done"
    }
  ],
  "excluded": []
}
```

## scat evidence

```text
usage: scat evidence [-h] [--root ROOT] [--json] NODE

Show everything the vault says of one node page: the narratives that link it, each with the paragraph around every link and the linking sentence between >> and <<; its edges with the narratives that tell them; and its adjacent nodes by layer. Writes nothing.

positional arguments:
  NODE         the name of a stakeholder, concern, affordance or technology

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.evidence("<node>")`
```

Shows, for one node page, what the vault says of it, so that you can write the page from the narratives and not from one of them. It prints the vault's attribution mode first, then:

- **narratives**: every narrative that links the node, with its status, kind and timeframe. For each link in the account, the whole paragraph around it (the lines between blank lines, as written), with the sentence that holds the link between `>>` and `<<`. The sentence that matters may be the next one: the paragraph is there to show it. Several links in one paragraph make one entry. A narrative that links the node and tells no edge for it says so. A link inside the `Edges told` table is not a paragraph: it shows through the edges.
- **edges**: the node's edges, each with the narratives that tell it and each row's note.
- **adjacent nodes**: the nodes one edge away, by layer.

A paragraph is the lines between blank lines; a row of any table (a line that starts with `|`) is a paragraph of its own and is never cut into sentences. A sentence ends at a `.`, `!` or `?` followed by a space, so an abbreviation such as `e.g.` ends one early; the paragraph is always whole. A narrative that links no node page is excluded and listed at the end, as in the other views. The command reads no `attributed_to` field and lists no contributor page. It writes nothing.

Exit codes: 0, or 1 for a refusal (a name that is not a node page, such as a narrative or a contributor page, a name that two pages carry, a page it draws that has an error).

=== "Python"

    ```python
    scat_tools.evidence("anonymity")
    ```

    ```text
    attribution mode: disallowed
    evidence anonymity (concern, draft): 2 narratives, 2 edges
      narratives (the sentence with the link is between >> and <<)
        groups-under-a-cap-pitch [done, architecture, future]
          line 12
            - [[groups-clustered-under-a-cap|The vault holds stakeholders]], and [[cap-setting|an instance setting]] caps their number.
            - The cap is set for each vault, in the vault's own configuration. The example vault sets it to 6.
            - A group is named by its role. No group stands for one identifiable person.
            - >>Reason given: the people in the data are stakeholders under the Chatham House rule, so [[anonymity|no individual is identifiable]].<<
        notes-at-a-chatham-house-session [done, scenario, mixed]
          line 12
            - [[workshop-participants|Workshop participants]] tell stories in conversations. The work is sized for manual note-taking in Obsidian.
            - [[facilitator-analysts|Facilitators]] take the field notes. >>The setting is Chatham House rule: the people in the data are stakeholders, so [[anonymity|no individual is identifiable]].<<
            - The vault holds stakeholders, and [[groups-clustered-under-a-cap|an instance setting caps their number]].
            - This vault runs in the disallowed attribution mode: the notes name stakeholders, never individuals, and no note links to a person. A project that needs names chooses another mode when it sets up.
            - >>[[attribution|Attribution]] and [[anonymity]] conflict as concerns, and the vault records that as a remark on one of them.<<
      edges
        holds: facilitator-analysts -> anonymity [done; told by notes-at-a-chatham-house-session]
            notes-at-a-chatham-house-session: They take the field notes under the Chatham House rule, so no individual is identifiable.
        addressed-by: anonymity -> groups-clustered-under-a-cap [done; told by groups-under-a-cap-pitch, notes-at-a-chatham-house-session]
            groups-under-a-cap-pitch: Participants appear only as stakeholders, so no stakeholder stands for one identifiable person.
            notes-at-a-chatham-house-session: The mission says the people in the data are stakeholders under the Chatham House rule, so no individual is identifiable.
      adjacent nodes
        stakeholder
          facilitator-analysts [done]
        affordance
          groups-clustered-under-a-cap [done]
    excluded (no node page linked; link one node page to include it)
        desk-notes-one (narrative/desk-notes-one.md)
        desk-notes-two (narrative/desk-notes-two.md)
    ```

=== "CLI"

    ```bash
    uv run scat evidence anonymity
    ```

    The same text.

A name that is not a node page is refused, and nothing is written:

```text
$ uv run scat evidence nobody
refused nobody: no node has this name
  Fix: give the name of a page (the file name without `.md`) that is a stakeholder, concern, affordance or technology
```

With `--json`:

```text
$ uv run scat evidence anonymity --json
```

```json
{
  "schema_version": 3,
  "kind": "view",
  "operation": "evidence",
  "ok": true,
  "mode": "disallowed",
  "node": "anonymity",
  "node_type": "concern",
  "node_status": "draft",
  "narratives": [
    {
      "name": "groups-under-a-cap-pitch",
      "status": "done",
      "kind": "architecture",
      "timeframe": "future",
      "tells_edge": true,
      "paragraphs": [
        {
          "line": 12,
          "paragraph": "- [[groups-clustered-under-a-cap|The vault holds stakeholders]], and [[cap-setting|an instance setting]] caps their number.\n- The cap is set for each vault, in the vault's own configuration. The example vault sets it to 6.\n- A group is named by its role. No group stands for one identifiable person.\n- Reason given: the people in the data are stakeholders under the Chatham House rule, so [[anonymity|no individual is identifiable]].",
          "sentences": [
            {
              "text": "Reason given: the people in the data are stakeholders under the Chatham House rule, so [[anonymity|no individual is identifiable]].",
              "start": 296,
              "end": 435
            }
          ]
        }
      ]
    },
    {
      "name": "notes-at-a-chatham-house-session",
      "status": "done",
      "kind": "scenario",
      "timeframe": "mixed",
      "tells_edge": true,
      "paragraphs": [
        {
          "line": 12,
          "paragraph": "- [[workshop-participants|Workshop participants]] tell stories in conversations. The work is sized for manual note-taking in Obsidian.\n- [[facilitator-analysts|Facilitators]] take the field notes. The setting is Chatham House rule: the people in the data are stakeholders, so [[anonymity|no individual is identifiable]].\n- The vault holds stakeholders, and [[groups-clustered-under-a-cap|an instance setting caps their number]].\n- This vault runs in the disallowed attribution mode: the notes name stakeholders, never individuals, and no note links to a person. A project that needs names chooses another mode when it sets up.\n- [[attribution|Attribution]] and [[anonymity]] conflict as concerns, and the vault records that as a remark on one of them.",
          "sentences": [
            {
              "text": "The setting is Chatham House rule: the people in the data are stakeholders, so [[anonymity|no individual is identifiable]].",
              "start": 197,
              "end": 314
            },
            {
              "text": "[[attribution|Attribution]] and [[anonymity]] conflict as concerns, and the vault records that as a remark on one of them.",
              "start": 611,
              "end": 733
            }
          ]
        }
      ]
    }
  ],
  "edges": [
    {
      "type": "holds",
      "from": "facilitator-analysts",
      "to": "anonymity",
      "narratives": [
        "notes-at-a-chatham-house-session"
      ],
      "status": "done",
      "tellings": [
        {
          "narrative": "notes-at-a-chatham-house-session",
          "note": "They take the field notes under the Chatham House rule, so no individual is identifiable."
        }
      ]
    },
    {
      "type": "addressed-by",
      "from": "anonymity",
      "to": "groups-clustered-under-a-cap",
      "narratives": [
        "groups-under-a-cap-pitch",
        "notes-at-a-chatham-house-session"
      ],
      "status": "done",
      "tellings": [
        {
          "narrative": "groups-under-a-cap-pitch",
          "note": "Participants appear only as stakeholders, so no stakeholder stands for one identifiable person."
        },
        {
          "narrative": "notes-at-a-chatham-house-session",
          "note": "The mission says the people in the data are stakeholders under the Chatham House rule, so no individual is identifiable."
        }
      ]
    }
  ],
  "adjacent": {
    "stakeholder": [
      {
        "name": "facilitator-analysts",
        "type": "stakeholder",
        "status": "done"
      }
    ],
    "concern": [],
    "affordance": [
      {
        "name": "groups-clustered-under-a-cap",
        "type": "affordance",
        "status": "done"
      }
    ],
    "technology": []
  },
  "excluded": [
    {
      "name": "desk-notes-one",
      "file": "narrative/desk-notes-one.md",
      "fix": "link one node page in the narrative (a row end or its account), then run this again"
    },
    {
      "name": "desk-notes-two",
      "file": "narrative/desk-notes-two.md",
      "fix": "link one node page in the narrative (a row end or its account), then run this again"
    }
  ]
}
```

In the document, `paragraphs[].line` is the file line of the paragraph's first line, and each sentence has `start` and `end`, 0-based character offsets in `paragraph` (`end` not included), so that `paragraph[start:end]` is the sentence.

## scat copy-share

```text
usage: scat copy-share [-h] [--root ROOT] [--json] [NODE]

Show, for each node page, the share of its five-word runs that appear word for word in a narrative, and the narratives they come from; the most repeated pages first. A high share is a prompt to look (`scat evidence`), not a fault. NODE is a name; without it, every node page. Writes nothing.

positional arguments:
  NODE         the name of a stakeholder, concern, affordance or technology;
               without it, every node page

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.copy_share()`, `scat_tools.copy_share("<node>")`
```

Shows, for each node page, how much of its text repeats a narrative, so that you can see which pages were written from one account. It prints the vault's attribution mode first, then one line for each node page, the most repeated first:

- **share**: the part of the page's five-word runs that appear word for word in a narrative, from 0 to 1. A page of fewer than five words, such as a stub, has no share.
- **from**: the narratives those runs come from, the one with most runs first. The narratives named are those whose text the page repeats, whether or not they link the node.

The page's text is its `description` and its body, without an `Edges told` section. A narrative's text is its body. Case, punctuation, line breaks and table bars count for nothing, a link counts as the text it shows (its name when it shows none), and a run may cross a sentence. A narrative that links no node page is excluded: its text is not compared, and it is listed at the end, as in the other views.

A high share is a prompt to look at the page, with `scat evidence <node>`, not a fault. The command reads no `attributed_to` field and lists no contributor page. It writes nothing.

Exit codes: 0, or 1 for a refusal (a name that is not a node page, such as a narrative or a contributor page, a name that two pages carry, a page it draws that has an error).

=== "Python"

    ```python
    scat_tools.copy_share()
    ```

    ```text
    attribution mode: disallowed
    copy-share: 14 node pages
        gated-approval (affordance, done): 15 words, share 0.18; from two-branches-and-tags-pitch
        main-and-dev-branches (technology, done): 15 words, share 0.18; from two-branches-and-tags-pitch
        anonymity (concern, draft): 21 words, share 0.00
        archive-tags (technology, done): 17 words, share 0.00
        attribution (concern, draft): 11 words, share 0.00
        cap-setting (technology, done): 16 words, share 0.00
        facilitator-analysts (stakeholder, done): 13 words, share 0.00
        groups-clustered-under-a-cap (affordance, done): 14 words, share 0.00
        intent-without-drift (concern, done): 15 words, share 0.00
        project-leads (stakeholder, done): 13 words, share 0.00
        revert-with-history-kept (affordance, done): 18 words, share 0.00
        workshop-participants (stakeholder, done): 10 words, share 0.00
        reading-group (concern, stub): 0 words, no share (fewer than 5 words)
        study-circle (concern, stub): 0 words, no share (fewer than 5 words)
    excluded (no node page linked; link one node page to include it)
        desk-notes-one (narrative/desk-notes-one.md)
        desk-notes-two (narrative/desk-notes-two.md)
    ```

=== "CLI"

    ```bash
    uv run scat copy-share
    ```

    The same text.

A name that is not a node page is refused, and nothing is written:

```text
$ uv run scat copy-share nobody
refused nobody: no node has this name
  Fix: give the name of a page (the file name without `.md`) that is a stakeholder, concern, affordance or technology
```

With `--json`:

```text
$ uv run scat copy-share gated-approval --json
```

```json
{
  "schema_version": 3,
  "kind": "view",
  "operation": "copy-share",
  "ok": true,
  "mode": "disallowed",
  "pages": [
    {
      "name": "gated-approval",
      "type": "affordance",
      "status": "done",
      "words": 15,
      "share": 0.182,
      "narratives": [
        "two-branches-and-tags-pitch"
      ]
    }
  ],
  "excluded": [
    {
      "name": "desk-notes-one",
      "file": "narrative/desk-notes-one.md",
      "fix": "link one node page in the narrative (a row end or its account), then run this again"
    },
    {
      "name": "desk-notes-two",
      "file": "narrative/desk-notes-two.md",
      "fix": "link one node page in the narrative (a row end or its account), then run this again"
    }
  ]
}
```

## scat review

```text
usage: scat review [-h] [--root ROOT] [--json]

Show where to look next: pairs of node pages of one type that may be one node (with the shared adjacent nodes, hubs marked, and the link texts coders used), and pages whose accounts tell them to different other ends, with the narratives grouped. A prompt to read, not a finding. Writes nothing.

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.review()`
```

Shows where to look next, in two lists. It prints the vault's attribution mode first.

**Pairs that may be one node.** Two node pages of one type are listed when any of these holds:

- they have two or more adjacent nodes each (the nodes one edge away), and at least half of all their adjacent nodes are shared;
- their descriptions share at least half of their words (a word of three letters or more, without common words such as "the" or "and", counted with its repeats);
- one narrative tells the same edge type to the same other end for both pages (a twin row), and at least half of the narratives that link either page link both.

Each pair shows the three overlaps (`narratives`, `adjacent nodes`, `descriptions`, each from 0 to 1), each twin row with its file and the line of the row for each page, the adjacent nodes the two pages share, and the link texts coders gave each page (`[[node|text]]` in a narrative). A shared adjacent node is marked `(hub)` when it is adjacent to at least four node pages and to more than a tenth of all node pages: sharing a hub says little, so look at the shared nodes that are not marked. Link texts are shown beside the pair and take no part in choosing it, and names are never compared: a pair is listed for what the vault says around its pages, not for how its names are spelled.

**Pages to re-read.** A page whose edges are told by four or more narratives, where at most three tenths of the pairs of those narratives tell the page to a common other end. The narratives are shown in groups: two are in one group when they tell the page to a common other end, directly or through others. These accounts tell the page to different other ends; read them together.

Both lists are prompts to read, not findings: you decide whether two pages are one node, and whether a page needs a closer reading, and `scat evidence <node>` shows what the narratives say. A narrative that links no node page is excluded, and listed at the end, as in the other views. The command reads no `attributed_to` field and lists no contributor page. It writes nothing.

Exit codes: 0, or 1 for a refusal (a page it draws that has an error, a row that tells no edge, a missing vault folder).

=== "Python"

    ```python
    scat_tools.review()
    ```

    ```text
    attribution mode: disallowed
    review: 1 page pair that may be one node
        gated-approval ~ revert-with-history-kept (affordance; done, done): may be one node: a narrative tells the same row for both (2x)
            narratives 1.00, adjacent nodes 0.33, descriptions 0.00
            twin row: false-start-and-clean-restart (narrative/false-start-and-clean-restart.md lines 29 and 30) tells addressed-by with intent-without-drift
            twin row: two-branches-and-tags-pitch (narrative/two-branches-and-tags-pitch.md lines 26 and 27) tells addressed-by with intent-without-drift
            shared adjacent nodes: intent-without-drift
            link texts for gated-approval: "Approval is a merge into main", "a gated mission"
            link texts for revert-with-history-kept: "dev is reverted to the approved state. History is kept", "reverting without losing history"
    pages to re-read: 0
        none
    ```

=== "CLI"

    ```bash
    uv run scat review
    ```

    The same text.

With `--json`:

```text
$ uv run scat review --json
```

```json
{
  "schema_version": 3,
  "kind": "view",
  "operation": "review",
  "ok": true,
  "mode": "disallowed",
  "proposals": [
    {
      "type": "affordance",
      "pages": [
        {
          "name": "gated-approval",
          "type": "affordance",
          "status": "done",
          "link_texts": [
            "Approval is a merge into main",
            "a gated mission"
          ]
        },
        {
          "name": "revert-with-history-kept",
          "type": "affordance",
          "status": "done",
          "link_texts": [
            "dev is reverted to the approved state. History is kept",
            "reverting without losing history"
          ]
        }
      ],
      "narrative_jaccard": 1.0,
      "adjacent_jaccard": 0.333,
      "description_cosine": 0.0,
      "twin_rows": [
        {
          "narrative": "false-start-and-clean-restart",
          "file": "narrative/false-start-and-clean-restart.md",
          "edge_type": "addressed-by",
          "other_end": "intent-without-drift",
          "lines": [
            29,
            30
          ]
        },
        {
          "narrative": "two-branches-and-tags-pitch",
          "file": "narrative/two-branches-and-tags-pitch.md",
          "edge_type": "addressed-by",
          "other_end": "intent-without-drift",
          "lines": [
            26,
            27
          ]
        }
      ],
      "shared_adjacent": [
        {
          "name": "intent-without-drift",
          "type": "concern",
          "status": "done",
          "hub": false
        }
      ],
      "reason": "may be one node: a narrative tells the same row for both (2x)"
    }
  ],
  "reread": [],
  "excluded": []
}
```

## scat attribution

```text
usage: scat attribution [-h] [--root ROOT] [--json]

Show the narratives by contributor: each contributor page with the narratives that name it, and the narratives that name none. Refuses where the vault's attribution mode is disallowed. Writes nothing.

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.attribution()`
```

Lists each contributor page with the narratives whose `attributed_to` field names it, and then the narratives that name nobody. It is a view of the knowledge graph, not of the layered graph: a contributor page has no edge and appears in no other view. It writes nothing.

Where the vault's attribution mode is `disallowed`, no narrative names anyone and no contributor page may exist, so the command refuses and says so; it does not print an empty list. It refuses too when `scat.toml` declares no usable mode, and, like the other views, when a page it draws has an error.

Exit codes: 0, or 1 for a refusal.

The examples below are for a vault whose mode is `optional`, with two contributor pages.

=== "Python"

    ```python
    scat_tools.attribution()
    ```

    ```text
    attribution: narratives by contributor
      ada-quill [done]
        funders-meeting
        saturday-at-the-lending-desk
      bo-marsh [stub]
        saturday-at-the-lending-desk
      narratives that name no contributor
        self-service-kiosk-pitch
    ```

=== "CLI"

    ```text
    $ uv run scat attribution
    ```

    ```text
    attribution: narratives by contributor
      ada-quill [done]
        funders-meeting
        saturday-at-the-lending-desk
      bo-marsh [stub]
        saturday-at-the-lending-desk
      narratives that name no contributor
        self-service-kiosk-pitch
    ```

In a vault whose mode is `disallowed`:

```text
$ uv run scat attribution
refused scat.toml field `attribution`: this vault's attribution mode is `disallowed`, so it allows no attribution: no narrative names a contributor and there is no contributor page to list
  Fix: the coder who wants contributors named changes `attribution` in scat.toml for the whole vault
```

With `--json`:

```text
$ uv run scat attribution --json
```

```json
{
  "schema_version": 3,
  "kind": "view",
  "operation": "attribution",
  "ok": true,
  "mode": "optional",
  "contributors": [
    {
      "name": "ada-quill",
      "title": "Ada Quill",
      "status": "done",
      "narratives": [
        "funders-meeting",
        "saturday-at-the-lending-desk"
      ]
    },
    {
      "name": "bo-marsh",
      "title": "Bo Marsh",
      "status": "stub",
      "narratives": [
        "saturday-at-the-lending-desk"
      ]
    }
  ],
  "unattributed": [
    "self-service-kiosk-pitch"
  ],
  "excluded": []
}
```

## scat export-edges

```text
usage: scat export-edges [-h] [--root ROOT] [--json] --out DIR

Write each edge table to DIR as `<type>.csv` and `<type>.md`. Overwrites a file only when its content differs; makes DIR if it is not there. Refuses where `scat edges` would, and then writes nothing.

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else
  --out DIR    the folder the tables go in (no default)

REPL: `scat_tools.export_edges("<dir>")`
```

Writes the three edge tables, one CSV and one Markdown file each, into `DIR`. The CSV file has the columns `from`, `to`, `narratives` (joined by `;`) and `status`. The Markdown file is a generated heading, one sentence and a table. Names are plain text, so the files add no page, link or row to a vault, even when `DIR` is inside it. Of the six commands here, it and `scat draw` are the only ones that write.

A file that is there is rewritten only when its content differs, so running it again changes nothing. It refuses, writing nothing, where `scat edges` would, and when `DIR` is a file. Paths inside the vault folder are shown from it; a folder outside it is shown as you gave it.

Exit codes: 0, or 1 for a refusal.

=== "Python"

    ```python
    scat_tools.export_edges("tables")
    ```

    ```text
    created tables/holds.csv
    created tables/holds.md
    created tables/addressed-by.csv
    created tables/addressed-by.md
    created tables/provided-by.csv
    created tables/provided-by.md
    ```

=== "CLI"

    ```bash
    uv run scat export-edges --out edge-tables
    ```

    ```text
    created edge-tables/holds.csv
    created edge-tables/holds.md
    created edge-tables/addressed-by.csv
    created edge-tables/addressed-by.md
    created edge-tables/provided-by.csv
    created edge-tables/provided-by.md
    ```

With `--json`, a second time:

```text
$ uv run scat export-edges --out edge-tables --json
```

```json
{
  "schema_version": 3,
  "kind": "operation",
  "operation": "export-edges",
  "ok": true,
  "mode": "disallowed",
  "created": [],
  "changed": [],
  "unchanged": [
    "edge-tables/holds.csv",
    "edge-tables/holds.md",
    "edge-tables/addressed-by.csv",
    "edge-tables/addressed-by.md",
    "edge-tables/provided-by.csv",
    "edge-tables/provided-by.md"
  ],
  "refused": [],
  "notes": []
}
```

## scat guide

```text
usage: scat guide [-h] [--root ROOT] [--json] [STAGE]

Show the guide of a lifecycle stage (plan, capture, code, analyse or report), or, without STAGE, the index of the stages and their moves. Needs no vault. Writes nothing.

positional arguments:
  STAGE        the stage; without it, the index

options:
  -h, --help   show this help message and exit
  --root ROOT  the vault folder, the one with scat.toml (default: here)
  --json       print the result as one JSON document (machine-interface
               contract), nothing else

REPL: `scat_tools.guide()`, `scat_tools.guide("<stage>")`
```

Shows the guide of one stage of the project's lifecycle, or, with no `STAGE`, the index: the five stages, one line each, and the moves between them. A stage is where the project is (plan, capture, code, analyse or report); it is not a page's status. The guide says what the stage is for, how to recognise it, what it needs and makes, which tools and prompts it offers, what the coder does, and where it can go next. It needs no vault, so it works in any folder. An unknown stage is a refusal that names the five.

The MCP server sends the same text as its resources `scat://guide/index` and `scat://guide/<stage>` (see the [MCP server reference](mcp.md#stages)), and the assistant on the IDE path reads it with this command.

Exit codes: 0, or 1 for a refusal.

=== "Python"

    ```python
    scat_tools.guide("analyse")
    ```

=== "CLI"

    ```bash
    uv run scat guide analyse
    ```

Both print the guide as text: a heading with the stage's name, then what it is for, how to recognise it, what it needs and makes, its tools and prompts, the coder's acts, its exits, and what `mode` means. With no `STAGE` they print the index of the five stages and their moves.

## scat draw

```text
usage: scat draw [-h] <drawing> ...

Draw a view as an image in columns by layer. Needs the extra `draw`: `pip install "scat-tools[draw]"`. The only write is the image file you name with --out.

positional arguments:
  <drawing>
    fingerprint  Draw a narrative's fingerprint: its nodes and edges in
                 columns that follow the narrative's kind; with --candidates,
                 the candidates dashed. Refuses where `scat fingerprint`
                 would, and then writes nothing.
    layered      Draw the layered view of the narratives named by --narrative
                 or, without it, of every narrative; with --candidates, the
                 candidates dashed. Refuses where `scat layered` would, and
                 then writes nothing.
    trace        Draw what a node reaches: up toward the stakeholders, down
                 toward the technologies, or both, with the node itself in its
                 column. Refuses where `scat trace` would, and then writes
                 nothing.

options:
  -h, --help     show this help message and exit

REPL: `from scat_tools import draw`, then `draw.fingerprint(...)`, `draw.layered(...)` or `draw.trace(...)`
```

Draws a view as an image in columns, one for each layer, in layer order, labelled stakeholder, concern, affordance and technology at the top. A fingerprint drawing follows its narrative's kind: an architecture has no stakeholder column, a scenario no technology column, and a narrative with no kind has all four; a note under the drawing says which column is not drawn, why, and how many linked nodes it leaves out. The layered and trace drawings keep all four columns. SVG and PNG are the same drawing in two formats. Each node is a box labelled with its name, and with its status in brackets when that is not `done`; each edge is a line between neighbouring columns. Within a column the nodes are in order of name. `scat draw fingerprint` draws one narrative's fingerprint and shows no candidates unless you add `--candidates`, which draws the candidates as dashed lines. `scat draw layered` draws the layered view of the narratives you name with `--narrative`, or of every narrative, and with `--candidates` draws the candidates as dashed lines too. `scat draw trace` draws what `scat trace` follows from a node, up, down or both (`--direction`, both unless you say), with the node itself in its own layer's column and the title naming it.

Drawing needs the extra `draw`: `pip install "scat-tools[draw]"`. Without it, the command refuses and says so. The same command gives the same image, byte for byte.

`--out FILE` is required. A file ending in `.png` or `.svg` is written, and any other ending is refused. A file that is there is rewritten only when its content differs. It is the only thing `scat draw` writes. It refuses, writing nothing, where `scat fingerprint`, `scat layered` or `scat trace` would. Paths inside the vault folder are shown from it; a file outside it is shown as you gave it.

Exit codes: 0, or 1 for a refusal.

### scat draw fingerprint

```text
usage: scat draw fingerprint [-h] [--root ROOT] [--json] [--candidates] --out
                             FILE
                             NARRATIVE

Draw a narrative's fingerprint: its nodes and edges in columns that follow the narrative's kind; with --candidates, the candidates dashed. Refuses where `scat fingerprint` would, and then writes nothing.

positional arguments:
  NARRATIVE     the narrative's name

options:
  -h, --help    show this help message and exit
  --root ROOT   the vault folder, the one with scat.toml (default: here)
  --json        print the result as one JSON document (machine-interface
                contract), nothing else
  --candidates  also draw the candidates: pairs the account links that no row
                joins, dashed
  --out FILE    the image file to write, ending in `.png` or `.svg` (no
                default)

REPL: `draw.fingerprint("<narrative>", candidates=True).save("<file>")`
```

### scat draw layered

```text
usage: scat draw layered [-h] [--root ROOT] [--json] [--narrative NARRATIVE]
                         [--candidates] --out FILE

Draw the layered view of the narratives named by --narrative or, without it, of every narrative; with --candidates, the candidates dashed. Refuses where `scat layered` would, and then writes nothing.

options:
  -h, --help            show this help message and exit
  --root ROOT           the vault folder, the one with scat.toml (default:
                        here)
  --json                print the result as one JSON document (machine-
                        interface contract), nothing else
  --narrative NARRATIVE
                        include this narrative; repeat it for each narrative
  --candidates          also draw the candidates: pairs the account links that
                        no row joins, dashed
  --out FILE            the image file to write, ending in `.png` or `.svg`
                        (no default)

REPL: `draw.layered().save("<file>")`, `draw.layered(["<narrative>"], candidates=True).save("<file>")`
```

=== "Python"

    ```python
    from scat_tools import draw

    draw.layered().save("layered.png")
    ```

    ```text
    created layered.png
    ```

=== "CLI"

    ```bash
    uv run scat draw layered --out layered.png
    ```

    ```text
    created layered.png
    ```

### scat draw trace

```text
usage: scat draw trace [-h] [--root ROOT] [--json] [--direction DIRECTION]
                       --out FILE
                       NODE

Draw what a node reaches: up toward the stakeholders, down toward the technologies, or both, with the node itself in its column. Refuses where `scat trace` would, and then writes nothing.

positional arguments:
  NODE                  the name of a stakeholder, concern, affordance or
                        technology

options:
  -h, --help            show this help message and exit
  --root ROOT           the vault folder, the one with scat.toml (default:
                        here)
  --json                print the result as one JSON document (machine-
                        interface contract), nothing else
  --direction DIRECTION
                        up, down or both (default: both)
  --out FILE            the image file to write, ending in `.png` or `.svg`
                        (no default)

REPL: `draw.trace("<node>").save("<file>")`, `draw.trace("<node>", "<direction>").save("<file>")`
```

## Where next

Keep the reference close:

- [Python API reference](api.md): every operation, with its parameters and what it returns.
- [Coding guide](../coding.md): how to use these commands while you code your notes.
- [Home](../index.md)
