# SCAT rule catalogue (WP16, for the layout of D-088)

What a check looks at, at what severity, and what each message tells the user to do. It serves goal WP4-G3 and
requirements R-1 to R-4, R-8 and R-23 of the mission. The ontology (`ontology/scat.ttl`) says what a conformant page is;
this file says how a departure is graded and worded. The page contracts (`contracts/page-contracts.md`) say how pages
are named, written and linked, how a narrative's table is read, and which pages a link entails. This file uses their
conventions and does not restate them; where it needs one it names the contract section.

Every rule has an id, a severity (`error` blocks, `warning` does not), the status at which it fires, the scopes it
runs at, a trigger a test can produce, a message that names the file, the place and the rule id, and a fix. A fix is
**data** (machine interface, `contracts/machine-interface.md`): a kind, and the commands and edits that carry it out.

Checks concern structure only (R-1): tensions, matches and gaps are for analysis. A narrative that links both ends of
a pair and has no row for it is not a defect, and the tool says nothing about it (section 4).

## 1. Conventions every rule shares

**Page terms.** A page is a Markdown file as page contracts section 1 says; `<file>` is its vault-relative path with
`/` separators (`concern/safe-handling-of-tools.md`), `<page-name>` the file name without `.md`, `<type-key>` the value
of its `type` field. A *node page* is a page of type `stakeholder`, `concern`, `affordance` or `technology`. A *link* is as
page contracts section 3 says (aliases, headings and block references stripped; code is never a link; targets that
are not page names, containing a dot or a `/`, are not page links). A link's *target* is the name inside the brackets.
A *row end* is the `from` or `to` cell of a row of a narrative's table; a *row* is numbered `<n>` from 1 in the order
written, the separator excluded; the *layer* of an end is the node type its edge type fixes for it (page contracts
section 4: `holds` joins a `stakeholder` to a `concern`, `is addressed by` a `concern` to an `affordance`, `is provided by`
an `affordance` to a `technology`). An end *resolves* when it is one link whose target is the name of a page whose
`type` is valid. A page's *status* is `stub`, `draft` or `done`.

**Legal name and derived name.** A name is *legal* when it meets page contracts section 2 (slug characters, at most 64,
not reserved). The *stem* of a text is steps 1 to 3 of the name-from-title rule applied to it (empty when step 3
leaves nothing); its *free derived name* is what step 4 gives. A derived name is always legal. "Derived name" without
"free" means the stem, or the free derived name when the stem is reserved or taken by a file that is not a page.

**Scopes.** A check runs at *page*, *one link away* or *vault* scope (G4): the page; the page and every page it links
or that links it; every page. A rule reports on one file, and a check of that file runs every rule that reports on it,
reading other pages when the rule needs them. The one exception is SCAT-CAP, which reports on `scat.toml` though it is anchored on a page check (it runs when a node page is in the set). The same page gives the same messages at every scope. Rules that are not
about one page (SCAT-CAP, SCAT-MODE-CONFIG, SCAT-CAP-CONFIG, SCAT-OLD-SHAPE) run at vault scope, and at the other two when a node page is in the
checked set. For a narrative, the nodes at its row ends are one link away, so a check one link away reads them and
reports on each page it reaches by that page's own rules. Checks never write (R-4). Each rule below says which pages it
reads besides its own.

**Cascade guard.** A file that starts with a `---` line but fails SCAT-FM-PARSE is checked by no other rule as a
source. A page whose `type` is invalid is checked by no rule that needs its type, and a link whose target page has an
invalid `type` is not judged for its page type (the target has its own error), except at a row end, where a page that is not a valid node is judged by SCAT-END-NOTNODE. A page whose `status` is
missing or invalid is checked by no rule marked "needs status"; the status error is reported once, on the page. A
table is read only on a page of type `narrative`. A table whose header or separator row is malformed (the
SCAT-TABLE-HEADER condition) is reported once and its rows are checked by no row rule:
which cell is which is not known until the header is right, and it tells no edge until then (a table of a header row alone is such a table). A second table or heading is not read at all, and nothing reports it.

**Well-formed.** A *table* is well-formed when its header row has the four column names, in order, and a separator row
follows. A *row* is well-formed when it has four cells and ends with an unescaped `|` (page contracts 4, Cells). A row
that is not well-formed tells no edge: SCAT-TABLE-ROW judges it, first and alone; the type, layers and end
rules do not (R-23 is not engaged until the row is right), so a link in its `from` or `to` cell is graded by nothing
until then. A link in any other cell of it is an ordinary body link. In a table whose header is malformed, in a second
table, and outside the table altogether, every link is an ordinary body link, graded by SCAT-LINK-DANGLING-BODY.

**Empty.** A field is *missing* when the key is absent or its value is null, an empty or blank string, or an empty
list. A cell is *empty* when it holds nothing but whitespace.

**Add or replace.** A fix that writes a line for a field says "add the line `X`" when the key is absent and "replace
the line `<field>: <current>` with `X`" when the key is present but empty (`<current>` is the text after the colon as
written, or nothing). Messages below show the "add" wording and carry this rule.

**Status behaviour (R-3), in one table.** A rule that is *by status* is one condition with one id: it is a warning on a
`stub` or `draft` page and an error on a `done` page, and nothing else about it changes.

| Kind of rule | stub | draft | done |
|---|---|---|---|
| Required from `stub` (`status`, `title`) | error | error | error |
| Required from `done`, text (`description`) | silent | warning | error |
| Name, frontmatter shape and values, dangling body link | error | error | error |
| Cap: a layer over its cap (SCAT-CAP) | warning | warning | warning |
| By status: table and row problems, mismatches (narratives only) | warning | warning | error |
| Attribution (the mode decides): `disallowed` and `attributed_to` or a contributor page present; an `attributed_to` entry that is no link to a contributor page | error | error | error |
| Attribution, `required` mode, no `attributed_to` entry | warning | warning | error |
| No edges (SCAT-NOEDGES) | silent | silent | warning |
| Uncoded (SCAT-UNCODED) | warning | warning | warning |

An unfinished page is never an error for being unfinished: nothing in the `done` column is an error before `done`.
Setting `done` is judged as the page would stand at `done` (section 5).

**Order and format.** Messages sort by file path (byte order), then line (a message with no line sorts first), then
column (messages with no column sort first), then rule id, then the position in the file of the field key, link or
cell, then the target name (byte order), then the field name (byte order). Messages identical in rule, file, line and
text are printed once, with ` (x<n>)` appended to the first line. The format:

```
<severity> [<rule-id>] <file>[:<line>[:<column>]] <where>: <what is wrong>
  Fix: <one exact fix>
```
or, when the fix is a choice between alternatives, or steps:
```
  Fix, choose one:
    1. <fix>
    2. <fix>
```
Every fix opens with a head that says who decides the remedy, in words an assistant quotes as they stand: `Fix
(conformance, apply as written):` for an exact fix (the tool decides: it is conformance); `Fix (the coder chooses
one):` for alternatives (the coder's judgement; the assistant offers them and never chooses); `Fix (the coder writes
the part marked (author)):` for a slot; `Fix (the coder's judgement, no edit offered):` for advice or a manual fix;
two exact steps read `Fix (conformance, apply as written; two steps, in order):`; a fix whose only edit deletes a row
reads `Fix (the coder's judgement, the only edit offered):`, since dropping a row drops what the account said. The samples below shorten the head
to `Fix:` (one fix) and `Fix, choose one:` (alternatives); a message prints the full head. `<severity>` is `error`
or `warning`, and `refused` in the refusal of section 5. `<line>` is the 1-based line of the link, field key, header or row; `<column>`
(characters, 1-based) is given for a table cell (its first character), a row (its first `|`) and the header (its first
`|`). `<where>` is ``field `<name>` `` (a frontmatter field, or a key of `scat.toml`, whose file is then `scat.toml`), ``link [[<target>]]``,
`frontmatter`, `table header`, ``row <n>`` or ``row <n> cell `<type|from|to>` ``. Angle-bracket words are filled in by
the tool, except a slot marked *(author)*, which stays in the message literally because only the author can fill it.
A fix says exactly which line to write, replace or delete. A command fix names the command and its REPL twin on one
line, as in ``run `scat set-status <page-name> draft` (REPL: `scat_tools.set_status("<page-name>", "draft")`)``. The same
text is printed on both paths (R-8).

**Fix data.** Under each rule, "Edits" is the fix as data, in the machine interface's vocabulary: `set-field{field,
value}`, `replace-text{line, column, find, replace}`, `delete-line{line, find}` (removes one whole row), and
`command{argv}`. A fix that edits a table cell uses `replace-text` with the cell's `column`, and `find` is the cell's
content as written, trimmed. An *empty* cell has no content to find: its fix takes the whole row line as `find` and
writes the row line again with the cell filled. A fix that removes a row is a `delete-line` whose `find` is the row as
written. Fix kinds: **exact** (one exact edit or command); **options** (alternatives, each exact or advisory; the
choice is the author's); **slot** (exact except one *(author)* slot); **advisory** (no change is required); **manual**
(no exact fix is possible; why recorded). A rule whose kind differs by variant says so.

**Operations the fixes name.**

| Operation | CLI form | REPL form | What the messages rely on |
|---|---|---|---|
| stub | `scat stub <page-name> --type <type-key>` | `scat_tools.stub("<page-name>", type="<type-key>")` | Creates the page as page contracts section 6 says (`status: stub`, title from the name). Accepts the four node types and `narrative`, and `contributor` where the attribution mode is `required` or `optional` (it refuses it where the mode is `disallowed`); refuses an illegal name and a name that is already an existing `.md` file. Never refuses for a cap. Writes nothing else. |
| migrate-stakeholder | `scat migrate-stakeholder [--plan]` | `scat_tools.migrate_stakeholder()` | The one fix of SCAT-OLD-SHAPE. Renames `group/` to `stakeholder/`, rewrites `type: group` to `type: stakeholder`, replaces `index/group.base` by `index/stakeholder.base` and moves `stakeholder_group_cap` into the `stakeholder` entry of `[caps]`; changes no other text. Run twice it says `unchanged`; it refuses, writing nothing, when both shapes are present. `--plan` writes nothing. |
| set-status | `scat set-status <page-name> <status>` | `scat_tools.set_status("<page-name>", "<status>")` | Sets `status`, adding the key if absent. Setting `done` is judged first (section 5). |

`record-edge` and `remove-edge` are operations of the tool too (`scat record-edge TYPE FROM TO --told-by NARRATIVE
[--told-by NARRATIVE ...] [--note TEXT]`, `scat remove-edge FROM TO [--told-by NARRATIVE ...]`; `--told-by` may be repeated,
and `remove-edge` without it removes the rows of every narrative that tells the pair), with results in the machine interface. No message
names them: recording an edge is writing a row, which the author does in Obsidian or by that command, and no rule says
a row is missing (section 4).

**Near match.** For a text `a` and a list of names, the near match is the name `b` with the highest
`difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()`, if that ratio is at least 0.8; ties go to the name
first in byte order. No near match means none.

**Candidates for a row end** of layer `T`: the near match of the end's text among the pages of type `T`, then the other
pages of type `T` that the narrative links elsewhere (body or other rows), in byte order; each only once; at most 5
shown, then one final line `(+<n> more not shown)`, which is not an option.

## 2. Rule index

Every id in the catalogue, with its status in this version. *Kept*: same condition, same id. *Adapted*: same id, the
condition or message follows the new model. *New*. *Merged*: one id for a condition that had a warning id and an error id;
its severity follows the status of the narrative (a warning on a `stub` or `draft`, an error at `done`). A rule that is
gone is not listed: the decision log records it.

| Id | Status | Note |
|---|---|---|
| SCAT-FM-PARSE | kept | |
| SCAT-FM-REQUIRED | adapted | `status` and `title` only; `indexes` is gone |
| SCAT-FM-TYPE | adapted | seven page types that are Markdown pages (`contributor`, WP23; `link`) |
| SCAT-FM-STATUS | kept | |
| SCAT-FM-CLAIMTYPE | new | `claim_type` outside its value set; no status requires the field |
| SCAT-FM-KIND | new | `kind` outside its value set |
| SCAT-FM-SHAPE | adapted | the fields of the new types; `attributed_to` is a list of text |
| SCAT-NAME | adapted | no class page names |
| SCAT-FIELD | merged | `description` |
| SCAT-LINK-DANGLING-BODY | adapted | every link outside a table end |
| SCAT-LINKPAGE | new | a link page's `narrative` or `node` is no link to the right page, or the node is no end of a row of the narrative; nothing fires for a page that has no link page |
| SCAT-CAP | adapted | a layer over its cap, for each of the four layers; a warning at every status, never an error (D-245) |
| SCAT-ATTR-DISALLOWED | new | `attributed_to` on a narrative, or a contributor page, when the mode is `disallowed` (WP23-G2) |
| SCAT-ATTR-LINK | new | an `attributed_to` entry is no link, a dangling link, or a link to a page that is not a contributor page (WP23-G2, G3) |
| SCAT-ATTR | merged | `attributed_to` names nobody on a narrative, in `required` mode (WP23-G2) |
| SCAT-MODE-CONFIG | new | the `attribution` key of `scat.toml` (WP23-G1) |
| SCAT-CAP-CONFIG | adapted | `scat.toml` or an entry of its `[caps]` table is unusable |
| SCAT-OLD-SHAPE | new | a vault that still names the S layer `group`, or a narrative that still has the key `timeframe` |
| SCAT-NOEDGES | new | a `done` coded narrative with no row (MISSION G1); a warning, never an error |
| SCAT-UNCODED | new | a narrative that links no node page, so it is excluded (WP21-G2); a warning, never an error |
| SCAT-TABLE-HEADER | merged | |
| SCAT-TABLE-ROW | merged | |
| SCAT-TABLE-TYPE | merged | |
| SCAT-TABLE-LAYERS | merged | |
| SCAT-END-NOLINK | merged | a mismatch (R-23) |
| SCAT-END-NOPAGE | merged | a mismatch |
| SCAT-END-NOTNODE | merged | a mismatch |
| SCAT-LINK-NOTINTABLE | merged | a mismatch: a node the account links that no row of the table ends at (WP39-G2, D-220) |
| SCAT-RECORDS | new | a vault that holds a record store: a page `status` that matches no record, records of a page that is gone, a fork in a page's history, conflict markers in a frontmatter, an unreadable record file; a warning, never an error; nothing fires in a vault with no store |
| SCAT-DONE-REFUSED | new | the refusal to set `done` (an operation, not a check) |

## 3. Rules

| Id | Severity | Fires at | Runs at | Trigger (short) | Fix kind |
|---|---|---|---|---|---|
| SCAT-FM-PARSE | error | every status | all | file starts with `---` but its frontmatter is not a readable mapping | manual |
| SCAT-FM-REQUIRED | error | every status | all | `status` or `title` is missing | options |
| SCAT-FM-TYPE | error | every status | all | `type` is not one of the seven page types that are Markdown pages | options |
| SCAT-FM-STATUS | error | every status | all | `status` is not `stub`, `draft` or `done` | options |
| SCAT-FM-CLAIMTYPE | error | every status | all | `claim_type` on a narrative is outside its value set | options |
| SCAT-FM-KIND | error | every status | all | `kind` on a narrative is outside its value set | options |
| SCAT-FM-SHAPE | error | every status | all | a text field is not a single non-empty string, or `attributed_to` is not a list of text | manual |
| SCAT-NAME | error | every status | all | a page's file name is not a legal name, or is not unique | manual |
| SCAT-FIELD | by status | draft: warning; done: error | all | a field required from `done` is missing | slot |
| SCAT-ATTR-DISALLOWED | error | every status | all | `attributed_to` on a narrative, or a contributor page, and the mode is `disallowed` | exact |
| SCAT-ATTR-LINK | error | every status | all | an `attributed_to` entry is no link, reaches no page, or reaches a page that is not a contributor page; the mode is `required` or `optional` | options |
| SCAT-ATTR | by status | stub, draft: warning; done: error | all | `attributed_to` names nobody on a narrative, and the mode is `required` | slot |
| SCAT-LINK-DANGLING-BODY | error | every status | all | a link outside a table end reaches no page | options |
| SCAT-LINKPAGE | error | every status | all | a link page's `narrative` or `node` is missing or is no link to a narrative or a node page, or the node is no end of a row of the narrative | options |
| SCAT-BROADER | error | every status | all | a node page's `broader` is no link to one other node page of its own type, or following `broader` comes back to the page | options |
| SCAT-CAP | warning | vault | vault; all when a node page is in the set | a layer has more pages than its cap (`caps.<layer>`) | options |
| SCAT-MODE-CONFIG | error | vault | as SCAT-CAP-CONFIG | `attribution` in `scat.toml` is missing, or not `required`, `optional` or `disallowed` | options |
| SCAT-CAP-CONFIG | error | vault | vault; all when a node page is in the set | `scat.toml` is missing or not valid TOML, `caps` is not a table, or an entry of it is not a whole number of at least 1 | manual |
| SCAT-OLD-SHAPE | error | vault | as SCAT-CAP-CONFIG | the vault has the folder `group/`, pages of `type: group`, `index/group.base` or `stakeholder_group_cap` in `scat.toml` | exact |
| SCAT-NOEDGES | warning | done | all | a `done` coded narrative has a well-formed table with no rows, or no table | options |
| SCAT-UNCODED | warning | every status | all | a narrative links no node page anywhere in its body | options |
| SCAT-TABLE-HEADER | by status | stub, draft: warning; done: error | all | the table's header or separator row is malformed | advisory |
| SCAT-TABLE-ROW | by status | stub, draft: warning; done: error | all | a row does not have four cells and its closing `\|` | options |
| SCAT-TABLE-TYPE | by status | stub, draft: warning; done: error | all | a `type` cell is not the verb or slug of an edge type | options |
| SCAT-TABLE-LAYERS | by status | stub, draft: warning; done: error | all | a row end is a node of a layer the type does not allow there | options |
| SCAT-END-NOLINK | by status | stub, draft: warning; done: error | all | a row end is not exactly one link | options |
| SCAT-END-NOPAGE | by status | stub, draft: warning; done: error | all | a row end links a name that is no page | options |
| SCAT-END-NOTNODE | by status | stub, draft: warning; done: error | all | a row end links a page that is not a node | options |
| SCAT-LINK-NOTINTABLE | by status | stub, draft: warning; done: error | all | the account links a node page that is no end of a row of the table | options |
| SCAT-STATEMENT | by status | stub, draft: warning; done: error | all | a list item under a narrative's `Statements` heading is no statement, so it tells no edge | advisory |
| SCAT-NARRATIVE-PARTS | warning | every status | all | a narrative's statements make more than one part that no hop joins | options |
| SCAT-RECORDS | warning | every status | all for a finding about a page; vault, and all when a node page is in the set, for a finding about records with no page or about the store | in a vault that holds a record store, a page's `status` is not the one its records say, or its records fork, or records name a page that is gone, or a frontmatter holds conflict markers, or a record file cannot be read | options |

The Fix kind column is the least exact kind any variant of the rule has, in the order exact, slot, options, advisory,
manual. The variants, where they differ:

| Rule | Variants and their kinds |
|---|---|
| SCAT-FM-REQUIRED | `status`: options; `title`: exact |
| SCAT-FM-TYPE, SCAT-FM-CLAIMTYPE | with a near match: exact; without: options |
| SCAT-FM-SHAPE | one-item list, boolean, number: exact; otherwise manual; `attributed_to` as one line of text: exact, otherwise manual |
| SCAT-ATTR-LINK | options in every variant (a drop-the-entry option is always exact; where the link reaches no page and the name is legal, an exact `scat stub <name> --type contributor` option; otherwise a manual option says how to link a contributor page) |
| SCAT-FIELD | `description`: slot |
| SCAT-NAME | exact; a hand choice (no title to derive from): manual |
| SCAT-LINK-DANGLING-BODY, SCAT-LINKPAGE | options in every variant |
| SCAT-TABLE-HEADER | name wrong or separator missing: exact; the four names in another order: advisory |
| SCAT-TABLE-ROW | (a), (b), (c): exact; (d), (e): options |
| SCAT-TABLE-TYPE, SCAT-TABLE-LAYERS, SCAT-END-NOLINK, SCAT-END-NOPAGE, SCAT-END-NOTNODE, SCAT-LINK-NOTINTABLE | options in every variant |
| SCAT-RECORDS | `unrecorded-status`: options (an exact edit of `status`, a manual command of the store); `orphan-record`: options (both manual); `fork`, `conflict-markers`, `store-error`: manual |
| SCAT-CAP | options; SCAT-CAP-CONFIG: slot, and manual when the file is not valid TOML; SCAT-MODE-CONFIG: options (three exact edits); SCAT-OLD-SHAPE: one exact command |

SCAT-FM-STATUS is options in every variant but a near match: which status is true is a claim about the page, so any
other value is the author's to choose; the near matches of SCAT-FM-STATUS, SCAT-FM-TYPE and SCAT-FM-CLAIMTYPE are
exact, as a spelling mends a spelling.
The schema wants two or more options for kind `options`, so a fix left with one option takes that option's kind. The
built tool does this in these named cases, where the column above names the kind of the choice: the near match of SCAT-FM-STATUS (one edit: exact); SCAT-LINK-DANGLING-BODY when only
the replace-by-text option remains (exact); and, in SCAT-CAP, option 1 is kind `manual`, not `advisory`.

"all" is page, one link away and vault. The table, end and link rules (SCAT-TABLE-*, SCAT-END-*, SCAT-LINK-NOTINTABLE) are *needs status*: a narrative whose `status` is missing or
invalid gets the status error and none of them. They report only on narratives. Tests: every test starts from a clean
fixture vault with zero messages, injects exactly one defect, and expects exactly one message of the rule, equal to
the golden text, and no other message. A rule that is by status has one seed set run three times: at `stub` and `draft`
(a warning) and at `done` (an error, the same message but for the severity). Every fix is data.

### SCAT-FM-PARSE
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads only its page.
- **Trigger:** the file starts with a `---` line (so it means to be a page) and either has no closing `---` line, or the frontmatter is not valid YAML (for example `title: a: b`), or is not a mapping. An unquoted ` #` silently cuts the rest of the line as a YAML comment and is not reported, which is why the contract advises quoting. A Markdown file with no frontmatter, or with frontmatter and no `type` key, is not a page and gets no message; a link to it is a dangling link (SCAT-LINK-DANGLING-BODY variant b).
- **Message:**
```
error [SCAT-FM-PARSE] <file>[:<line>] frontmatter: <parser's reason, or "the closing --- line is missing">
  Fix: make the frontmatter a block of `key: value` lines between two lines containing only `---`, at the very top of the file; <start from the line the message names | put the closing `---` on its own line after the last `key: value` line>
```
- **Fix kind:** manual. The tools cannot repair text they could not read, and the page's type is the author's to state. Edits: none.
- **Seed:** a node page with the closing `---` deleted; one with a tab-indented key. A CRLF copy of a clean page gives none; a README with no frontmatter gives none.

### SCAT-FM-REQUIRED
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads its page (and, for none, the vault).
- **Trigger:** `status` or `title` is missing (the fields required from `stub`; `type` is present by definition of a page). One message per field.
- **Messages:**
```
error [SCAT-FM-REQUIRED] <file> field `status`: missing
  Fix, choose one:
    1. run `scat set-status <page-name> stub` (REPL: `scat_tools.set_status("<page-name>", "stub")`) (just started)
    2. run `scat set-status <page-name> draft` (REPL: `scat_tools.set_status("<page-name>", "draft")`) (being written)
    3. run `scat set-status <page-name> done` (REPL: `scat_tools.set_status("<page-name>", "done")`) (finished; the tool judges the page as done first and refuses while it would fail)
error [SCAT-FM-REQUIRED] <file> field `title`: missing
  Fix: add the line `title: "<Title>"` (the page name with each - replaced by a space and the first letter upper case)
```
- **Fix kind:** options for `status` (the author knows whether the page is finished, so each status is offered), exact for `title` (the contract's own stub title). When `title:` is present but empty the fix reads "replace the line `title:` with `title: "<Title>"`" and the same tail. Edits: `status`: `command{set-status <page-name> <stub|draft|done>}`, one option each (which status is true is the coder's, as for SCAT-FM-STATUS; `done` is judged first, so it is refused while the page would fail); `title`: `set-field{title, "<Title>"}`.
- **Seed:** `status`, then `title`, removed in turn, each at `stub` and `draft` (a `stub` status excuses neither); a narrative as well as a node page.

### SCAT-FM-TYPE
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads only its page.
- **Trigger:** `type` is present and is a string that is not one of `stakeholder`, `concern`, `affordance`, `technology`, `narrative`, `contributor` (the ontology's page types that are Markdown pages: `index` is a type of the ontology, but an index is a generated Base and not a Markdown page, so `type: index` in a Markdown file is a wrong type); or `type` is present but empty. A value that is not a string is SCAT-FM-SHAPE's.
- **Message:**
```
error [SCAT-FM-TYPE] <file> field `type`: `<value>` is not a page type
  Fix: change it to `type: <near match>`            (when a near match among the page types exists)
  Fix, choose the one that describes this page: `type: <key>` ...    (otherwise, one numbered line per type with its `scat:pageDescription`, in alphabetical order; `contributor` is offered only where the mode is `required` or `optional`)
```
For an empty `type`, `the value is empty, which is not a page type` replaces `` `<value>` is not a page type`` and the list is given. For `index`, the list is given and a note says an index is generated by `scat index`.
- **Fix kind:** options (exact when the near match exists). Edits: one `set-field{type, <key>}` per option.
- **Seed:** `type: Concern` (near match `concern`); `type: gadget` (list); `type:` with no value; `type: index`. A link to the page from a narrative's row gives SCAT-END-NOTNODE, besides this error (cascade guard). A file with no `type` is not a page.

### SCAT-FM-STATUS
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads only its page.
- **Trigger:** `status` is present, is a string, and is not `stub`, `draft` or `done`.
- **Message:**
```
error [SCAT-FM-STATUS] <file> field `status`: `<value>` is not a status
  Fix: change it to `status: <near match>`                       (when a near match among stub, draft, done exists)
  Fix, choose one: `status: stub` (just started), `status: draft` (being written), `status: done` (finished)    (otherwise)
```
- **Fix kind:** options. Which status is true is the author's. Edits: one `set-field{status, <value>}` per option.
- **Seed:** `status: Done` (near match); `status: finished` (list). The page gets no "needs status" message.

### SCAT-FM-CLAIMTYPE
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads only its page. Narratives only.
- **Trigger:** `claim_type` is present and not empty, is a string, and is not `actual`, `hypothetical` or `unclassified` (the ontology's value set). An empty `claim_type:` is no mark: the narrative counts as unclassified. A value that is not a string is SCAT-FM-SHAPE's. The field is required at no status, and no tool changes its output because of it unless the person filters by it.
- **Message:**
```
error [SCAT-FM-CLAIMTYPE] <file> field `claim_type`: `<value>` is not a claim type
  Fix: change it to `claim_type: <near match>`                                 (when a near match among the three values exists)
  Fix, choose one: the three values, each as `claim_type: <value>`      (otherwise)
```
- **Fix kind:** options. The tool never maps a value of another vocabulary (`past`, `future`, `mixed`, the values the field `timeframe` once took) to one of the three: which claim a narrative makes is the coder's judgement, so every value is offered, and the field is optional, so a line that is no claim type may also be deleted by hand. Edits: one `set-field{claim_type, <value>}` per option.
- **Seed:** `claim_type: Actual` (near match) and `claim_type: past` (list), at `stub`, `draft` and `done`.

### SCAT-FM-KIND
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads only its page. Narratives only.
- **Trigger:** `kind` is present and not empty, is a string, and is not `scenario` or `architecture`. The field is optional: absent or empty is no defect. A value that is not a string is SCAT-FM-SHAPE's.
- **Message:**
```
error [SCAT-FM-KIND] <file> field `kind`: `<value>` is not a kind
  Fix, choose one:
    1. change it to `kind: <near match>`            (only when a near match among scenario, architecture exists)
    2. the two values, each as `kind: <value>`      (when there is no near match; with it, option 1 only)
    n. delete the line `kind: <value>`: a narrative that is neither a scenario nor an architecture leaves `kind` out
```
- **Fix kind:** options. Edits: `set-field{kind, <value>}`; the last option `delete-field{kind}`.
- **Seed:** `kind: Scenario` (near match); `kind: story` (two values and the delete option); `kind:` empty gives none.

### SCAT-FM-SHAPE
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads only its page.
- **Trigger:** `type`, `status`, `title` or `description` (on any page), or `claim_type` or `kind` (on a narrative only), is present and not empty, and is not a single string (a list, a mapping, a number, or a boolean such as an unquoted `yes` or `true`). An unquoted `null` or `~` is missing, by the Empty rule. The link field `attributed_to` (a narrative only; not judged in `disallowed` mode, where SCAT-ATTR-DISALLOWED stands, nor when no mode is known) is present and not empty and is not a list of text: one line of text, a mapping, a number, or a list with an item that is not text (an unquoted `[[ada-quill]]` is a list inside a list). The message then reads `expected a list of links (text), found <one line of text | a list | a list inside a list: a link must be written in quotes, `"[[name]]"` | a mapping | a number | a boolean>`; the fix for one line of text is exact (`attributed_to: ["<text>"]`), and for an unquoted link, a list inside a list of one name each, exact too (`attributed_to: ["[[ada-quill]]"]`, the names kept, each in quotes); otherwise manual.
- **Message:**
```
error [SCAT-FM-SHAPE] <file> field `<field>`: expected one line of text, found <a list | a mapping | a number | a boolean>
  Fix: replace the field with the line `<field>: "<text>"`          (a one-item list of text: the item; a boolean or number: the value as written, quoted)
  Fix: replace the field with one line of text you write            (otherwise; no exact value exists)
```
- **Fix kind:** exact for a one-item list of text, a boolean and a number; manual otherwise (the intended text is unknowable). Edits: `set-field{<field>, "<text>"}`.
- **Seed:** `title:` as a one-item list (exact), as a mapping (manual), and `title: yes` (exact: `title: "yes"`).

### SCAT-NAME
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads the vault (to find another page of the same name; reported on the page whose `<file>` sorts later, so a check of the earlier one is silent).
- **Trigger:** one of, for a page: (a) its name is not legal (a character outside `a-z`, `0-9`, `-`; a leading, trailing or doubled hyphen; more than 64 characters; a reserved name), which includes names that differ from another only by case; (b) another page elsewhere in the vault has the same name. One message per page.
- **Message:**
```
error [SCAT-NAME] <file> frontmatter: the page name `<page-name>` <is not legal (<reason>) | is also the name of <other-file>>
  Fix: change the file name to `<new-name>.md`, then change the links that meant this page from `[[<page-name>]]` to `[[<new-name>]]`
```
`<new-name>` is the free derived name of the page's `title`. For (a) every link that names `<page-name>` is changed. For (b) two pages share the name, so only the links meant for the renamed page are changed, and the author tells them apart by context; the links meant for the other page keep `[[<page-name>]]`. When the title is missing or its derived name is empty, the fix is "choose a legal name by hand (page contracts section 2)".
- **Fix kind:** exact; manual when no legal name can be derived from the title (the hand choice, no edits). Edits: `rename-file{file, to}`, then one `replace-text` per link to rename (a table cell edited by its `column`).
- **Seed:** `Safe Tool.md`; a 65-character name; `con.md`; `a--b.md`; `safety.md` and `Safety.md` (case only); `x.md` in two folders (one message, on the later path); a page titled "Café menu" (derived name `cafe-menu`); one with a non-Latin title (hand choice).

### SCAT-FIELD
- **Severity:** by status: a warning on a `stub` or `draft` page, an error at `done`. **Fires:** status `draft` and `done`. **Needs status.** **Runs at:** all; reads only its page.
- **Trigger:** a field required from `done` is missing: `description` on every page type.
- **Message:**
```
error [SCAT-FIELD] <file> field `description`: missing on a page with status: done
  Fix, choose one:
    1. <add the line | replace the line `description: <current>` with> `description: "<one sentence you write>"` (author)
    2. run `scat set-status <page-name> draft` (REPL: `scat_tools.set_status("<page-name>", "draft")`) if the page is not finished
```
Before `done` the same problem and options are a warning, with no `set-status` option, because nothing is blocked:
```
warning [SCAT-FIELD] <file> field `description`: missing (required once the page is done)
  Fix: <add the line | replace the line `description: <current>` with> `description: "<one sentence you write>"` (author) before you set status: done
```
- **Fix kind:** slot. The sentence is the author's reading (the tools do not seed it from a title or a first sentence: that would put words in the coder's mouth). Edits: `set-field{description, "<one sentence you write>", author_slot}`; at `done` also `command{set-status <page-name> draft}`.
- **Seed:** `description` removed at `done` on a node page and on a narrative. At `draft` the same seeds give warnings only, the exit status of the check unchanged by them; at `stub` `description` gives none.

### The mode rule

One rule differs by attribution mode, and none other does. Its wording is exact (the checks hold it as
`scat_tools.checks.attribution.MODE_RULE`, and a test compares the catalogue's quotation with it):

> In required mode a narrative SHALL name its contributors; in disallowed mode it SHALL NOT; in optional mode it MAY. To name a contributor is to link a contributor page in the narrative's `attributed_to` field.

The mode is the vault's metaparameter (`scat.toml`, page contracts 10): it decides what is conformant, so a vault whose
mode changes is checked whole against the new mode, with no migration. The four rules below are the whole of it. The
modes are disjoint: a rule of one mode says nothing at another (a `disallowed` vault is never told to name anyone; a
`required` or `optional` vault is never told to remove a contributor), and a vault with no usable mode gets
SCAT-MODE-CONFIG only. Where the mode allows them, a contributor page and an `attributed_to` entry are never a
node, an edge, a link of the narrative or a member of the layered graph (page contracts 4 and 8): they do not change
whether a narrative is coded, its fingerprint, the stakeholder cap or any view.

| Mode | A narrative's `attributed_to` | A contributor page |
|---|---|---|
| `required` | must name a contributor: a warning before `done`, an error at `done` (SCAT-ATTR); every entry a link to a contributor page (SCAT-ATTR-LINK) | allowed |
| `optional` | may name contributors; every entry a link to a contributor page (SCAT-ATTR-LINK) | allowed |
| `disallowed` | no narrative names a contributor: an error at every status, even for an empty key (SCAT-ATTR-DISALLOWED) | no contributor page exists: an error at every status (SCAT-ATTR-DISALLOWED) |

### SCAT-ATTR-DISALLOWED
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads its page and the mode in `scat.toml`.
- **Trigger:** the vault's attribution mode is `disallowed` and (a) a narrative has the key `attributed_to`, whatever it holds (a list, an empty list, empty text, null: any presence of the key), or (b) a page has `type: contributor`. The one finding stands for the field or the page: SCAT-FM-SHAPE and SCAT-ATTR-LINK say nothing about a field in `disallowed` mode. A vault with no usable mode gets SCAT-MODE-CONFIG only. A contributor page is judged here whatever its status. The rule changes with the mode and nothing else: switching a vault to `disallowed` flags every narrative that still has the key and every contributor page.
- **Message:**
```
error [SCAT-ATTR-DISALLOWED] <file> field `attributed_to`: present, and the vault's attribution mode is `disallowed`
  Fix: delete the field `attributed_to` (all its lines): this vault's attribution mode is `disallowed`; the coder who wants contributors named changes `attribution` in scat.toml for the whole vault
error [SCAT-ATTR-DISALLOWED] <file> field `type`: `contributor` is a contributor page, and the vault's attribution mode is `disallowed`
  Fix: delete the file <file>: this vault's attribution mode is `disallowed`, so it holds no contributor page; the coder who wants contributor pages changes `attribution` in scat.toml for the whole vault
```
- **Fix kind:** exact. Edits: `delete-field{attributed_to}`; `delete-file{<file>}`. Changing the mode is the coder's call and is named, not offered as an edit.
- **Seed:** a narrative with a list of links, with `attributed_to: []`, and with the key empty, at `stub`, `draft` and `done` (one message each); a contributor page at each status; the same pages in `optional` and `required` mode give none from this rule.

### SCAT-ATTR-LINK
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads its page, the vault's pages and the mode.
- **Trigger:** the mode is `required` or `optional`, and an entry of a narrative's `attributed_to` (a list of text; blank entries are not entries) does not name a contributor page. An entry names one when it is a link written as text, `"[[ada-quill]]"` (alias, heading and block reference stripped as in page contracts 3), whose target is the name of exactly one page, and that page has `type: contributor`. Three variants share the id, one message for each entry: (a) the entry is not a link (`"Ada Quill"`), or is a link that is not a page link; (b) the link reaches no page, as SCAT-LINK-DANGLING-BODY's variants (no such file; a file with no `type`; a name that is not legal); (c) the link reaches a page that is not a contributor page (a node, a narrative). A link to a page whose `type` is missing or invalid is not judged (that page has its own SCAT-FM-TYPE error), and a name that more than one page carries is SCAT-NAME's. The entries are read as text: they are in no `links` of the page, no backlink and no fingerprint (page contracts 3). A narrative that names nobody is SCAT-ATTR's. In `disallowed` mode SCAT-ATTR-DISALLOWED stands instead.
- **Message:**
```
error [SCAT-ATTR-LINK] <file> field `attributed_to`: <`<entry>` is not a link to a contributor page | `[[<target>]]` does not reach a page (<reason, as SCAT-LINK-DANGLING-BODY>) | `[[<target>]]` reaches a page that is not a contributor (it is <a|an> <type> page)>
  Fix, choose one:
    1. <add the line | replace the line `attributed_to: <current>` with> `attributed_to: ["<the list with this entry replaced by [[<near match>]]>"]` (the contributor page `<near match>`)        (only if a near match exists among the contributor pages)
    2. <run `scat stub <target> --type contributor` (REPL: `scat_tools.stub("<target>", type="contributor")`) to create the contributor page the entry links        (only variant (b), a legal name and no such file)
       | link the entry to a contributor page: write `[[<name>]]` of an existing page of type `contributor`, or make one with `scat stub <name> --type contributor` (REPL: `scat_tools.stub("<name>", type="contributor")`) and link it; the coder says who the contributor is        (the other variants)>
    3. <replace the line ...> with `attributed_to: [<the other entries>]` (drop this entry)
```
- **Fix kind:** options. Edits: `set-field{attributed_to, [<entries>]}` for options 1 and 3; option 2 is an exact command (the stub operation makes a contributor page, in `required` and `optional` mode) for a link whose name is legal and has no file, else manual. The near match is of the entry's text (for a link, its target) among the names of the contributor pages.
- **Seed:** `attributed_to: ["Ada Quill"]` (a), `["[[ghost]]"]` (b), `["[[staff]]"]` (c, a stakeholder), each in `optional` and in `required` mode at each status (one message each); a near match (`["[[ada-quil]]"]` with a page `ada-quill`); `["[[ada-quill]]"]` with that contributor page gives none; the same pages in `disallowed` mode give SCAT-ATTR-DISALLOWED only.

### SCAT-ATTR
- **Severity:** by status: a warning on a `stub` or `draft` narrative, an error at `done`. **Fires:** every status. **Needs status.** **Runs at:** all; reads its page and the mode.
- **Trigger:** the mode is `required` and a narrative names nobody: `attributed_to` absent, null, empty text, an empty list, or a list of blank items. A value of another shape is SCAT-FM-SHAPE's; an entry that is no good link is SCAT-ATTR-LINK's (an entry present counts as naming, so the one fault is reported once). In `optional` mode nothing is required.
- **Message:**
```
error [SCAT-ATTR] <file> field `attributed_to`: missing on a page with status: done (the vault's attribution mode is `required`)
  Fix, choose one:
    1. <add the line | replace the line `attributed_to: <current>` with> `attributed_to: ["[[<a contributor page you link>]]"]` (author)
    2. run `scat set-status <page-name> draft` (REPL: `scat_tools.set_status("<page-name>", "draft")`) if the page is not finished
```
Before `done` the same problem and one option are a warning, with no `set-status` option, because nothing is blocked:
```
warning [SCAT-ATTR] <file> field `attributed_to`: missing (required once the page is done: the vault's attribution mode is `required`)
  Fix: <add the line | replace the line `attributed_to: <current>` with> `attributed_to: ["[[<a contributor page you link>]]"]` (author) before you set status: done
```
- **Fix kind:** slot. The contributor is the coder's: the tools never seed it. Edits: `set-field{attributed_to, ["[[<a contributor page you link>]]"], author_slot}`; at `done` also `command{set-status <page-name> draft}`.
- **Seed:** `required` mode, a `done` narrative with the key absent, empty, `[]` and `[""]` (an error); the same at `done` in `optional` and `disallowed` modes gives none from this rule; one entry present gives none. At `stub` and `draft` the seeds give warnings only, the exit status of the check unchanged by them.

### SCAT-LINK-DANGLING-BODY
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads the vault (names, near match).
- **Trigger:** a link in a page after the frontmatter whose target is not the name of any page, and that is not a row end: a link in the `from` or `to` cell of a row of a narrative's first table, when the table is well-formed (those are SCAT-END-NOPAGE, graded by status, or for a row that is not well-formed, graded by nothing: section 1). A link in a row's `note` cell is a link like any other and is covered here. Targets that are not page links (page contracts 3) are never dangling. Frontmatter links are never read, except the entries of `attributed_to`, which SCAT-ATTR-LINK grades. Three variants share the id: (a) a legal name and no such file; (b) a legal name for which a Markdown file exists that has no `type`, so it is not a page; (c) a name that is not legal, including one that differs from an existing name only by case.
- **Message:**
```
error [SCAT-LINK-DANGLING-BODY] <file>:<line> link [[<target>]]: does not reach a page (<no page is named <target> | <other-file> exists but has no `type`, so it is not a page | <target> is not a legal page name: <reason>>)
  Fix, choose one:
    1. on line <line> replace `[[<target>]]` with `[[<near match>]]`                    (only if a near match exists among all pages)
    2. run `scat stub <target> --type <key>` (REPL: `scat_tools.stub("<target>", type="<key>")`) to create a <key> page      (one numbered option per inferred type)
    n. on line <line> replace `[[<target>]]` with `<target>` to keep the words and drop the link
```
**Inferred types.** A body link does not say what its page is, and the stub operation creates one only for a given type, so the options are alternatives and not a guess: (a) if some row end in the vault names the same target, the layer type that row fixes (all of them, if several, sorted by type key); (b) otherwise the five types `stakeholder`, `concern`, `affordance`, `technology`, `narrative` (the types the stub operation makes: never `contributor`), each a separate numbered exact command. **Variant (b)** (a typeless file of that name): option 2 is replaced by "add these lines to the frontmatter of <other-file>: `type: <key>`, `status: stub`, `title: "<Title>"`", because the stub operation refuses an existing file; only the keys it lacks are listed, a key present but empty is replaced; a file with no frontmatter gets the three lines in a block between two `---` lines at the very top. For an illegal target the file is not what the link meant: variant (c) applies and the message adds "<other-file> exists but is not a page".
**Variant (c)** (not a legal name): no stub of `<target>` is offered, because the stub operation refuses an illegal name. Names are compared without regard to case. The replacement names are collected in this order and deduplicated: the near match among all pages; the derived name of the target when it is not empty. A name that is an existing page is a plain replacement; a name that no `.md` file has is "replace `[[<target>]]` with `[[<d>]]`, then run `scat stub <d> --type <key>`" (one option per inferred type); a typeless file of that name gets the variant (b) lines; a name that is a page of another type gets no option here, because replacing would link the wrong page. A derived name that is empty says "choose a legal name by hand".
- **Fix kind:** options. Edits: `replace-text{line, column, find "[[<target>]]", replace}`; `command{stub ...}` after the edit in a replace-then-stub option (`sequence` true); `set-field` lines for variant (b).
- **Seed:** a body link to a name that a row end elsewhere names (one inferred type); to a name nothing else names (five options); a near match (`safety-briefings` for `safety-briefing`); `[[Safety-Briefing]]` against `safety-briefing` (variant c); `[[Safety briefing]]` with no such page (derived name, replace then stub); a link to a file with no `type` (variant b). `[[photo.png]]`, `[[v1.2-notes]]`, `[[#Heading]]`, a link inside a code fence and a row end linking a missing page give none from this rule. `[[ghost^abc123]]` with no page `ghost` names target `ghost`. A link in a `note` cell to a missing page gives this rule.

### SCAT-LINKPAGE
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads its page and the vault's pages.
- **Trigger:** a page of `type: link` (an optional page for one narrative's account of one node; it carries no status) whose `narrative` or `node` field is not one link written as text, `"[[name]]"`, to exactly one page of the right type (`narrative`: a narrative; `node`: a stakeholder, concern, affordance or technology), or whose node is no end of a row of that narrative's table. One message for each field at fault; the row-end fault is reported on `node` only when both fields are good links. A name that more than one page carries is SCAT-NAME's. **Nothing is ever checked for a link page's absence:** no rule fires on a narrative or a node because it has none.
- **Message:**
```
error [SCAT-LINKPAGE] <file> field `<narrative|node>`: <missing | is not one link in text | `<value>` is not a link | `[[<target>]]` reaches no page | `[[<target>]]` reaches a page that is not <a narrative page | a node page> (it is <a|an> <type> page) | `[[<node>]]` is not an end of a row of `[[<narrative>]]`>
  Fix, choose one:
    1. <write `<field>: "[[<name>]]"` with the name of <a narrative page | a node page> | point `node` at a node that is an end of a row of `<narrative>`, or record the edge that ends at `<node>` in `<narrative>` (`scat record-edge`<; when the narrative is `done`: `<narrative>` is `done` and `record-edge` refuses a `done` narrative, so run `scat set-status <narrative> draft` (REPL: ...) first and `scat set-status <narrative> done` (REPL: ...) after>), then run the check again>
    2. delete the file <file>: a link page is optional, and nothing needs this one
```
- **Fix kind:** options. Option 1 is manual; option 2 is exact (`delete-file`).
- **Seed:** a link page with no `narrative`; with `narrative: "[[ghost]]"`; with `narrative` naming a node page; with `node` naming a narrative; with a node that no row of the narrative ends at; a good link page gives none; a vault with no link page, a narrative with none and a node with none give none.

### SCAT-BROADER
- **Severity:** error. **Fires:** every status. **Runs at:** all; reads its page and the vault's pages.
- **Trigger:** a node page (stakeholder, concern, affordance or technology) whose optional `broader` field is not one link written as text, `"[[name]]"`, to exactly one other page of the page's own type, or whose `broader` chain comes back to the page. A page with no `broader` field is a top-level node and gives nothing. A page whose chain leads into a loop it is not part of gives nothing.
- **Message:**
```
error [SCAT-BROADER] <file> field `broader`: <is not one link in text | `<value>` is not a link | `[[<target>]]` reaches no page | the page names itself | `[[<target>]]` reaches a page that is not a <type> page (its type is <other>) | following `broader` from `[[<target>]]` comes back to this page>
  Fix, choose one:
    1. <write `broader: "[[<name>]]"` with the name of one <type> page that this one is a narrower case of | point `broader` at a <type> page outside the loop>
    2. or delete the line `broader`, which makes this a top-level <type>
```
- **Fix kind:** options. Option 1 is manual; option 2 is exact (`delete-field`).
- **Seed:** `broader` reaching no page; reaching a page of another type; naming its own page; written without link brackets; written as a list; two pages naming each other, with a third page under one of them (the two give one each, the third none); a page under a page of its type gives none.

### SCAT-CAP
- **Severity:** warning, at every status; never an error, and no operation (`stub`, `merge`, `record-edge`) refuses because of it (D-245). **Fires:** vault level. **Runs at:** vault; at page and one link away when a node page is in the set. Reads `scat.toml` and every page.
- **Trigger:** the vault holds more pages of a layer's type (`stakeholder`, `concern`, `affordance` or `technology`), at any status, than the integer that layer has in the `[caps]` table of `scat.toml` at the vault root (the field `caps.<layer>`; page contracts 10). One message for each layer over its cap. A layer with no entry has no cap and gets none.
- **Message:**
```
warning [SCAT-CAP] scat.toml field `caps.<layer>`: the vault holds <n> <layer> pages, over the cap of <cap>: <name>, <name>, .... A cap is an upper bound and a planning figure, not a target: fewer nodes is better, and nobody adds nodes to reach a cap
  Fix, choose one:
    1. cluster <n minus cap> stakeholder(s) into the others, by shared standpoint: move their standpoints into another stakeholder's `description`, change every link to them to point at that stakeholder, and delete those pages
    2. or, only if the plan allows more stakeholders, write `stakeholder = <n>` under `[caps]` in scat.toml (the cap protects against identifying individuals, a cap is a planning figure, and the organiser revisits it with the plan)
```
For another layer, option 1 reads "synthesise <n minus cap> <layer> page(s) into the others, by what they share: move what they say into another <layer> page's `description`, change every link to them to point at that page, and delete those pages", and option 2 omits the clause about individuals.
- **Fix kind:** options. Clustering comes first because the facilitation strategy clusters standpoints before it raises a cap. Option 1 is manual (which pages merge is the facilitator's judgement); option 2 is exact: `set-field{file scat.toml, field caps.<layer>, value <n>}`.
- **Seed:** a stakeholder cap of 3 and 4 stakeholders (one warning, naming all four); 3 stakeholders (none); the fourth stakeholder as a stub still triggers; a concern cap of 2 and 3 concerns (one warning, for `caps.concern`); two layers over their caps (two warnings); a layer with no cap and any count (none). The check of a vault over a cap exits 0.

### SCAT-MODE-CONFIG
- **Severity:** error. **Fires:** vault level. **Runs at:** as SCAT-CAP-CONFIG.
- **Trigger:** `scat.toml` is valid TOML and has no top-level `attribution`, or its value is not one of the strings `required`, `optional`, `disallowed` (a string such as `"public"`, a number and a boolean all trigger it). A missing or invalid file is SCAT-CAP-CONFIG's, not this rule's. There is no default mode.
- **Message:**
```
error [SCAT-MODE-CONFIG] scat.toml field `attribution`: <the key is missing | the value `<value>` is not one of `required`, `optional`, `disallowed`>
  Fix, choose one: ...
    1. <add the line | replace the line `attribution = <value>` with> `attribution = "required"` (a `done` narrative must name who it is attributed to) in scat.toml
    2. or with `attribution = "optional"` (a narrative may name who it is attributed to)
    3. or with `attribution = "disallowed"` (no narrative names who it is attributed to)
```
- **Fix kind:** options, three exact edits: `set-field{file scat.toml, field attribution, value "required" | "optional" | "disallowed"}`. Which mode a vault takes is the coder's and the participants' agreement, so no option leads.
- **Seed:** the key removed; `attribution = "public"`; `attribution = 3`; `attribution = true`.

### SCAT-CAP-CONFIG
- **Severity:** error. **Fires:** vault level. **Runs at:** as SCAT-CAP.
- **Trigger:** `scat.toml` at the vault root is absent or not valid TOML, has a `caps` that is not a table, or an entry of its `[caps]` table for one of the four layers (`caps.stakeholder`, `caps.concern`, `caps.affordance`, `caps.technology`) is not a TOML integer of at least 1 (a string, a float such as `3.0`, and `0` all trigger it). A cap is optional: a layer with no entry, and a vault with no `[caps]` table, are no trigger. A `caps` that is not a table is reported once, against `caps.stakeholder`, with the value as written; an unusable entry is reported once for its layer, with the value as written.
- **Message:**
```
error [SCAT-CAP-CONFIG] scat.toml field `caps.<layer>`: <the file is missing | the file is not valid TOML: <parser's reason> | the value `<value>` is not a TOML integer of 1 or more>
  Fix: <add the line | replace the line `<layer> = <current>` under `[caps]` with> `<layer> = <number you choose>` (author) in `[caps]` in scat.toml; <or, when the file is missing: create scat.toml with a `[caps]` table holding the line `<layer> = <number you choose>` (author);> choose a whole number of 1 or more (the vault has <n> <layer> pages now, so choose at least <n> if <n> is 1 or more)
  Fix (the file is not valid TOML): repair scat.toml by hand where the parser stopped (line and column are in the message) so that it is valid TOML; then run the check again, which names any cap that is still unusable; a cap is `<layer> = <number you choose>` under `[caps]`, and choose a whole number of 1 or more
```
- **Fix kind:** slot. A cap is a planning decision. A file that is not valid TOML is manual: a line added to it cannot mend text the parser rejected. Edits (none for the unreadable file): `set-field{file scat.toml, field caps.<layer>, value "<number you choose>", author_slot}`.
- **Seed:** the file removed; a broken line; `caps = 3` (not a table); `stakeholder = "three"` under `[caps]`; `= 0`; `= 2.5`; `= 3.0`; `concern = 0` (reported against `caps.concern`); the `[caps]` table removed, and a table with only some of the four entries (none).

### SCAT-OLD-SHAPE
- **Severity:** error. **Fires:** vault level. **Runs at:** as SCAT-CAP-CONFIG.
- **Trigger:** the vault still has any of: the folder `group/` at the vault root; a page with `type: group`; the file `index/group.base`; the key `stakeholder_group_cap` in `scat.toml`. The message names each that is present. A second trigger, for a narrative: the page still has the key `timeframe`, which is now `claim_type`. It is reported on that page, at every status, once for each such narrative.
- **Message:**
```
error [SCAT-OLD-SHAPE] scat.toml vault shape: the vault is in the old shape, which names the stakeholder layer `group`: it has <the folder `group/`, pages of `type: group`, the index file `index/group.base`, the key `stakeholder_group_cap` in scat.toml: those present, joined by commas>
  Fix: run `scat migrate-stakeholder` once; it renames the folder, the page types, the index file and the cap, and nothing else
```
- **Narrative message:**
```
error [SCAT-OLD-SHAPE] <file> field `timeframe`: the narrative has the old key `timeframe`, which is now `claim_type`
  Fix, choose one:
    1. rename the key `timeframe` to `claim_type` with the value `actual`
    2. rename the key `timeframe` to `claim_type` with the value `hypothetical`
    3. rename the key `timeframe` to `claim_type` with the value `unclassified`
```
- **Fix kind:** one exact option, the command `scat migrate-stakeholder` (REPL `scat_tools.migrate_stakeholder()`); it is not an edit. For a narrative with `timeframe`: options, one for each claim type, each the edits `set-field{claim_type, <value>}` and `delete-field{timeframe}`: which claim the narrative makes is the coder's judgement, so the tool never maps an old value.
- **Seed:** a narrative with `timeframe: past` (three options); one with `claim_type` only (none); a vault with only the folder `group/`; with only a page of `type: group`; with only `index/group.base`; with only `stakeholder_group_cap` in `scat.toml`; with all four (one message naming all four); a vault in the current shape (none).

### SCAT-NOEDGES
- **Severity:** warning. **Fires:** `done` only (MISSION G1: a `done` narrative whose fingerprint has no edges gets a warning, not an error). **Runs at:** all; reads its page.
- **Trigger:** a narrative that links a node page (page contracts 4) at `done` has no `Edges told` table, or a well-formed one with no rows, so its fingerprint has no edges (a node its account links is then no row end, and SCAT-LINK-NOTINTABLE reports it, once, with the fix). A table with a malformed header, a narrative with any row, and an uncoded narrative (SCAT-UNCODED reports it, once) give nothing from this rule (the table's own rules judge what is there). **The rule yields to SCAT-LINK-NOTINTABLE:** when the account links a node page and no row ends at it, that rule gives each node its own message, at `done` an error, and the defect is told once, there; this rule would repeat it and offer "leave it as intended" beside errors that block `done`. It speaks only when nothing else does: a coded narrative none of whose node links is in the account (they sit in the `Edges told` section outside a row). A narrative may tell no edge on purpose, so the rule never blocks: the coder decides, by taking the node links out of the account (the second option of each SCAT-LINK-NOTINTABLE message).
- **Message:**
```
warning [SCAT-NOEDGES] <file> table: the narrative is `done` and tells no edge: its fingerprint has no edges
  Fix, choose one:
    1. record its edges: this narrative is `done` and `record-edge` refuses a `done` narrative, so run `scat set-status <page-name> draft` (REPL: ...), then `scat record-edge <type> <from> <to> --told-by <page-name>` (REPL: `scat_tools.record_edge("<type>", "<from>", "<to>", ["<page-name>"])`) for each edge the account tells (the coder chooses the edge type and the ends), then `scat set-status <page-name> done` (REPL: ...)
    2. or leave it as intended: a narrative may tell no edge, and this warning does not block; nothing to change
```
- **Fix kind:** options; both options advisory and without edits: which edges the account tells is the coder's reading, and `record-edge` refuses a `done` narrative, so the first option goes through `draft`.
- **Seed:** a `done` coded narrative whose only node link is in the `Edges told` section, with no table; with a header and separator and no rows; a `done` narrative whose account links nodes and has no row (SCAT-LINK-NOTINTABLE for each node, and none from this rule); with one row (none); at `stub` and `draft` with no rows (none); with a malformed header (none from this rule); an uncoded `done` narrative (none from this rule); the page judged as it would stand at `done` (the warning shows, and `set-status done` is not refused for it).

### SCAT-UNCODED
- **Severity:** warning. **Fires:** every status (WP21-G2). **Runs at:** all; reads its page and the pages its links name (to know which are node pages).
- **Trigger:** a narrative has no link, anywhere in its body (the account, a row end, a note), whose target is the name of exactly one node page. It is *uncoded* (page contracts 4): the knowledge graph and every view leave it out, and the views list it as excluded. A narrative with a link to a node page is *coded*, and the rule is silent on it, whether the link is a row end or sits in the account (SCAT-LINK-NOTINTABLE judges an account link no row ends at). The rule never blocks: the coder decides.
- **Message:**
```
warning [SCAT-UNCODED] <file> body: the narrative links no node page, so it is excluded from the knowledge graph and every view
  Fix, choose one:
    1. link a node page where the account names one, as `[[<node-name>]]`, and record its row<: this narrative is `done` and `record-edge` refuses a `done` narrative, so run `scat set-status <page-name> draft` (REPL: ...) first, and `scat set-status <page-name> done` (REPL: ...) after>
    2. or tell an edge: a row of the table whose ends are links to node pages; if the node has no page, `scat stub <name> --type <type>` makes one
```
- **Fix kind:** options; both options advisory and without edits: which node the account names is the coder's reading.
- **Seed:** a narrative at each status with no link (one message); with one account link to a node page (none); with a link only at a row end (none); with a link only to a page that is not a node, or to a page that does not exist (one message); a link inside a code span (one message); a `done` narrative with no link (this warning only, `set-status done` is not refused for it).

### The table (SCAT-TABLE-*)

These four conditions are conformance problems of a narrative's table (page contracts 4, "Other problems of the table").
Each has one id, and its severity follows the narrative's status (section 1, status behaviour): a warning on a `stub` or
`draft`, an error at `done`. The message is the same at every status but for the severity. In the sections below
`<severity>` stands for it. **Runs at:** all. **Needs status**, narratives only. A second `Edges told` table or heading
is not read and no rule reports it; a row that repeats an earlier row is the same edge told twice, and no rule reports
it either (the graph keeps one edge for it).

#### SCAT-TABLE-HEADER
- **Reads:** its page. **Trigger:** under the heading `Edges told` (page contracts 4 rules for where) the first table's header row does not have the cells `from`, `type`, `to`, `note`, in that order, compared without regard to case and ignoring spaces at their ends; or the line after the header row is not a separator row (`|---|` with or without alignment colons), including when the table is a header row alone. One message per table, even when the header and the separator are both wrong: the header message takes precedence. The rows of such a table are checked by no row rule.
- **Message:**
```
<severity> [SCAT-TABLE-HEADER] <file>:<line>:<column> table header: the header row is `<header as written>`, not `| from | type | to | note |`       (the names are wrong, or in another order)
<severity> [SCAT-TABLE-HEADER] <file>:<line>:<column> table header: the line after the header row is `<line as written>`, not a separator row       (the names are right and a line follows)
<severity> [SCAT-TABLE-HEADER] <file>:<line>:<column> table header: there is no separator row after the header row       (the names are right and the table is the header row alone)
  Fix: replace the line `<header as written>` with `| from | type | to | note |`
  Fix: replace the line `<line as written>` with `|---|---|---|---|`
  Fix: replace the line `<header as written>` with two lines, `<header>` then `|---|---|---|---|`           (no separator row: the second line is a row, or no line follows)
```
In the third fix `<header>` is the right header when the names are wrong, else the header as written. When the header and the separator are both wrong, the fix is one option of two edits, in line order: "replace the line `<header as written>` with `| from | type | to | note |` and the line `<line as written>` with `|---|---|---|---|`". When the header has the four names but in another order, the fix is **advisory** and has no edit: "reorder the columns to `from`, `type`, `to`, `note`: in the header and in every row, move the cells into this order; the tool never moves cells" (rewriting only the header would make every row misread). The order of the columns before WP21 (`type`, `from`, `to`, `note`) is such an order: a table in it gets this message.
- **Fix kind:** exact when a name is wrong or missing, or the separator is missing or wrong; advisory for the order. Edits: `replace-text{line, find <the line as written>, replace}`; the third form's `replace` holds a line break.
- **Seed:** header `| from | to | type | note |` (advisory); the pre-WP21 header `| type | from | to | note |` with rows in that order (advisory); header `| from | kind | to | note |` (exact); header `| from | type | to |`; separator `| a | b |`; separator missing (the second line a row); a header row alone with nothing after it.

#### SCAT-TABLE-ROW
- **Reads:** its page. **Trigger:** a row of a well-formed table does not have four cells (page contracts 4, Cells), or does not end with a `|`. A cell is the text between two unescaped `|`, `\|` and a bar inside `[[ ]]` not counting. A row that is not well-formed (section 1) tells no edge, and this is the only rule that judges it.
- **Message:**
```
<severity> [SCAT-TABLE-ROW] <file>:<line>:<column> row <n>: the row has <k> cells, not 4 (from, type, to, note)
<severity> [SCAT-TABLE-ROW] <file>:<line>:<column> row <n>: the row does not end with `|`
  Fix: <exact fix of the variant>
```
The second message is for variant (b) alone; every other variant, with or without its closing `|`, gets the first. Variants and their fix sentences, as built: (a) three cells, the closing `|` present (the note is missing): "add an empty note: replace the final `|` with `| |`"; (b) four cells and no closing `|`: "write ` |` after the last cell: replace `<last cell>` with `<last cell> |`"; (c) three cells and no closing `|` (`| [[a]] | holds | [[b]]`): "write ` | |` after the last cell, which adds the empty note and the closing bar: replace `<last cell>` with `<last cell> | |`"; (d) more than four cells, choose one: "a `|` inside the note is written `\|`: replace the `|` that opens cell 5 and the ones after it with `\|`" (one edit per bar, right to left; the extra cells are read only as the note), or "delete the row"; (e) fewer than three cells, with or without the closing `|`, choose one: "delete the row", or the advisory "write the row again with its four cells, in the order from, type, to, note, and a closing `|`; the cells' content is the coder's".
- **Fix kind:** exact for (a), (b) and (c); options for (d) and (e). Edits: `replace-text{line, column, find "|", replace "| |"}`; `replace-text{... find <last cell>, replace "<last cell> |"}`; `delete-line{line, find}`.
- **Seed:** `| [[a]] | holds | [[b]] |` (a); `| [[a]] | holds | [[b]] | n` (b); `| [[a]] | holds | [[b]]` (c); `| [[a]] | holds | [[b]] | x | y |` (d); `| [[a]] | holds |` (e).

#### SCAT-TABLE-TYPE
- **Reads:** its page, and the pages at its ends (to fix the type from their layers). **Trigger:** the `type` cell of a well-formed row is empty, or is not the verb or the slug of one of the three edge types (`holds`, `is addressed by`, `is provided by`; `holds`, `addressed-by`, `provided-by`), compared without regard to case. The row's ends are still checked by the end rules; its layers are not judged.
- **Message:**
```
<severity> [SCAT-TABLE-TYPE] <file>:<line>:<column> row <n> cell `type`: `<value>` is not an edge type (holds, is addressed by, is provided by)
  Fix, choose one:
    1. replace `<value>` with `<verb>`            (when both ends resolve to node pages, in the order of one edge type's layers: that type)
    2. replace `<value>` with `<near match>`      (when a near match among the six spellings exists)
    3. replace `<value>` with `holds`; 4. ... `is addressed by`; 5. ... `is provided by`    (when neither 1 nor 2 applies)
    n. delete the row
```
For an empty cell the message reads `row <n> cell `type`: the value is empty, which is not an edge type (holds, is addressed by, is provided by)` and each option reads "replace the empty cell with `<verb>`".
- **Fix kind:** options (a single exact option 1 is still printed with the delete option). Edits: `replace-text{line, column, find <value>, replace <verb>}` (an empty cell: the whole row line as `find`); `delete-line{line, find}`.
- **Seed:** `| [[g]] | owns | [[c]] | |` with a stakeholder and a concern (option 1); `| holdz | ... |` (near match); an empty cell; a row of two unresolved ends (options 3 to 5).

#### SCAT-TABLE-LAYERS
- **Reads:** its page, and the pages at its ends. **Trigger:** the `type` cell is an edge type, and at least one end resolves to a node page of a layer other than the one the type fixes for that end. It covers a pair written the wrong way round and a pair between layers that are not neighbours (a stakeholder and an affordance). One message per row, naming each wrong end.
- **Message:**
```
<severity> [SCAT-TABLE-LAYERS] <file>:<line>:<column> row <n>: `<verb>` joins a <from-key> to a <to-key>, but [[<from>]] is a <actual> page<, and [[<to>]] is a <actual> page>
  Fix, choose one:
    1. swap the two ends: replace `[[<from>]] | [[<to>]]` with `[[<to>]] | [[<from>]]`        (only when each resolved end is of the layer the other end should have: the pair is written the wrong way round)
    2. replace `<verb>` with `<verb of the type whose layers are these>`        (only when the two layers, in this order, are those of another edge type)
    3. none of the edge types joins a <actual> to a <actual>: tell it as two rows through a node between them (advisory)      (only when neither 1 nor 2 applies)
    n. delete the row
```
Options 1 and 2 cannot both apply. The swap's `find` is the text from the first character of the `from` cell's content to the last of the `to` cell's content, as written (the padding and the bar between them included, kept in place).
- **Fix kind:** options. Edits: `replace-text{line, column of the from cell, find, replace}`; `replace-text` on the `type` cell; `delete-line{line, find}`.
- **Seed:** `holds` with a concern and a stakeholder (swap); `holds` with a concern and an affordance (retype to `is addressed by`); `holds` with a stakeholder and an affordance (option 3); one end resolved and wrong, the other unresolved (only the wrong end named).

### The mismatches (SCAT-END-* and SCAT-LINK-NOTINTABLE)

A mismatch (R-23) is a link and an edge that should agree and do not. In the row model it happens at a row end, and
page contracts 4 names the cases: an end that is not a link, an end that is a link reaching no page or a page that
is not a node, and a node the account links that no row of the table ends at (SCAT-LINK-NOTINTABLE). These are graded by status: a warning while the narrative
is `stub` or `draft` (R-3), an error once it is `done`. A mismatch is always anchored on the narrative, at the cell. The knowledge graph has no row for an end that
is not a node, so the narrative's fingerprint does not include it. **Runs at:** all. **Needs status**, narratives only.
A table with a malformed header, and a row with the wrong number of cells, are not checked here (cascade guard).
A row in the wrong direction and a row between the wrong layers are *other problems* of the table (page contracts 4), covered under the E-N rules (section 6); they are not mismatches, and R-23's closed list is the three end rules and SCAT-LINK-NOTINTABLE.

#### SCAT-END-NOLINK
- **Reads:** its page, and the vault when it looks for pages of the layer. **Trigger:** a `from` or `to` cell is not exactly one link: (a) it is empty; (b) it holds text and no link; (c) it holds more than one link, or a link beside other text. An embed `![[name]]` is one link, and an alias link is one link.
- **Message:**
```
<severity> [SCAT-END-NOLINK] <file>:<line>:<column> row <n> cell `<from|to>`: `<cell as written>` is not a link; each end of a row is one link, `[[page-name]]`
<severity> [SCAT-END-NOLINK] <file>:<line>:<column> row <n> cell `<from|to>`: the cell is empty; each end of a row is one link, `[[page-name]]`       (a: the empty cell)
  Fix, choose one:
    1. replace `<text>` with `[[<name>]]`                       (b: when a page of the layer's type has that name, or the derived name of the text; one option per candidate, near match first)
    2. replace `<text>` with `[[<d>]]`, then run `scat stub <d> --type <layer key>` (REPL: `scat_tools.stub("<d>", type="<layer key>")`)       (b: when no page has the derived name <d> and the layer is known; two steps)
    3. replace the empty cell with `[[<node you choose>]]` (author)       (a)
    4. replace the cell with `<one link of it>`; any text beside it belongs in the `note` cell by hand      (c: one option per link)
    n. delete the row
```
Variant (c) uses the first message, "is not a link", though a link is there: the cell is not exactly one. When the layer is not known (the `type` cell is not an edge type, SCAT-TABLE-TYPE) options 2 are withheld, and 1 offers only existing pages.
- **Fix kind:** options (a: slot among the options). Edits: `replace-text{line, column, find <text>, replace "[[<name>]]"}`; `command{stub <d> --type <layer key>}` as the second step of option 2 (`sequence` true); `delete-line{line, find}`; an empty cell: the whole row line as `find`, `author_slot` the placeholder.
- **Seed:** `| borrowers | holds | [[c]] | |` where `borrowers` is an existing stakeholder's page name (option 1) and where it is not (option 2); `|  | holds | [[c]] | |` (empty); `| [[a]] and [[b]] | holds | [[c]] | |` (c); the same defect on the `to` cell.

#### SCAT-END-NOPAGE
- **Reads:** its page and the vault. **Trigger:** a row end is one link whose target is not the name of any page: the variants (a), (b) and (c) of SCAT-LINK-DANGLING-BODY. The type is known from the row, so the stub is exact. A row end whose layer is unknown (the `type` cell is not an edge type) is covered by the variants without a stub.
- **Message:**
```
<severity> [SCAT-END-NOPAGE] <file>:<line>:<column> row <n> cell `<from|to>`: [[<target>]] does not reach a page (<reason as in SCAT-LINK-DANGLING-BODY>)
  Fix, choose one:
    1. replace `[[<target>]]` with `[[<near match>]]`        (only if a near match exists among the pages of the layer's type)
    2. run `scat stub <target> --type <layer key>` (REPL: `scat_tools.stub("<target>", type="<layer key>")`) to create a <layer key> page      (variant a; the layer key is the type the row fixes, as page contracts 6 says)
    n. delete the row
```
Variant (b) replaces option 2 by the lines that make the typeless file a page of the layer's type; variant (c) takes the replacement and replace-then-stub options of SCAT-LINK-DANGLING-BODY, with the layer's type as the one inferred type.
- **Fix kind:** options. Edits as SCAT-LINK-DANGLING-BODY, with `column` on the `replace-text`; `delete-line{line, find}`.
- **Seed:** `| [[ghost]] | holds | [[c]] | |` (options 1 only if a near match, 2, delete); a near match (`[[borrower]]` for `borrowers`); `[[Safety briefing]]` (variant c); a link to a typeless file (variant b).

#### SCAT-END-NOTNODE
- **Reads:** its page, the vault and the target's page. **Trigger:** a row end is one link whose target is a page that is not a valid node: a page of type `narrative` or `contributor`, or a page whose `type` is missing from the six or invalid (that page has its own SCAT-FM-TYPE error as well; this is the mismatch, at the row). A node page of the wrong layer is SCAT-TABLE-LAYERS.
- **Message:**
```
<severity> [SCAT-END-NOTNODE] <file>:<line>:<column> row <n> cell `<from|to>`: [[<target>]] is <a narrative page | a contributor page | a page with the invalid type `<value>` | a page with an empty `type`>, not a node; a row joins two nodes
  Fix, choose one:
    1. replace `[[<target>]]` with `[[<candidate>]]`        (one option per candidate for the end's layer; withheld when the layer is unknown)
    2. replace `[[<target>]]` with `[[<node you choose>]]` (author)        (when there is no candidate)
    n. delete the row
```
- **Fix kind:** options. Edits: `replace-text{line, column, find "[[<target>]]", replace}`; `delete-line{line, find}`.
- **Seed:** `| [[a-narrative]] | holds | [[c]] | |` with and without candidate stakeholders the narrative links elsewhere; a link to a page with `type: gadget` (this message, and the page's own SCAT-FM-TYPE).

#### SCAT-LINK-NOTINTABLE
- **Reads:** its page and the vault. **Trigger:** a link in the account whose target is exactly one node page (a page with a readable front matter and a node `type`) that is not an end, `from` or `to`, of any row of the narrative's table. The *account* is the narrative's body outside its `Edges told` section (the first `Edges told` heading to the next heading of the same or a higher level, as the table is read); its links are read as every page link is (a link in a code span or fence is not a link). A link is judged by its target name, so `[[a|b]]` is a link to `a`, and an end by its name too. A row that is malformed, or whose end is not exactly one link, counts for nothing. A row end the account does not link raises nothing: the table is the coding of record, and linking the account is desired but not required. One message for each distinct node, anchored at its first link in the account. A narrative with no table has no row ends, so it gets the message for every node it links. When the table is malformed (SCAT-TABLE-HEADER, or a second table) the rule is silent: that table's own rules speak, once.
- **Message:**
```
<severity> [SCAT-LINK-NOTINTABLE] <file>:<line>:<column> link [[<target>]]: the account links it but no row of the table has it as an end; the table is the coding of record
  Fix, choose one:
    1. record the row for it: run `scat record-edge <type> <from> <to> --told-by <page-name>` (REPL: `scat_tools.record_edge("<type>", "<from>", "<to>", ["<page-name>"])`), with `<target>` as `<from>` or `<to>` (the coder chooses the edge type and the other end)
       (at `done`: "record the row for it: this narrative is `done` and `record-edge` refuses a `done` narrative, so run `scat set-status <page-name> draft` (REPL: ...), then <the command above>, then `scat set-status <page-name> done` (REPL: ...)")
    2. or take the link out of the account: write `<target>` without its brackets and keep the words
```
- **Fix kind:** options; both options advisory and without edits: whether the account tells an edge at this node is the coder's reading.
- **Seed:** `| [[a]] | holds | [[c]] | |` with an account that links `a`, `c` and `d` (one message, at `d`; warning at `stub` and `draft`, error at `done`); an account that links only `a` and `c` (none); an account that links `a` and not `c` (none: a row end need not be linked); an alias link `[[d|the cooperative]]` (one message, for `d`); a link to `d` only in a code span or a fence (none: not a link); a link to `d` twice in the account (one message, at the first); a node linked only in the table, in a note cell or in another row (none); a link to a page that is not a node, or to no page (none: other rules); a malformed table (none).

### The statements (SCAT-STATEMENT and SCAT-NARRATIVE-PARTS)

A narrative may tell its edges as statements: list items under the heading `Statements`, each a path of page links with
an edge type's verb between each pair, and an indented line under an item as its note. Each hop of a statement tells one
edge. A node that an item of the section links counts as told for SCAT-LINK-NOTINTABLE, and a narrative with such an item
gets nothing from SCAT-NOEDGES. Both rules report only on narratives, and say nothing on a narrative with no `Statements`
section.

### SCAT-STATEMENT
- **Severity:** by status: a warning on a `stub` or `draft` narrative, an error at `done`. *Needs status.* **Runs at:** all; reads its page and the pages its links name (to know which are node pages).
- **Trigger:** a top-level list item of the `Statements` section that is no statement, so it tells no edge. One message for each fault of the item. A nested item and an indented line are part of the note of the item above and are not judged.
- **Message:**
```
<warning|error> [SCAT-STATEMENT] <file>:<line>:1 statement: <a statement names at least two nodes, with an edge type's verb between them | a statement begins and ends with a page link; put a note on an indented line under it | `<name>` is not a node page | `<words>` (between `<from>` and `<to>`) is not an edge type; the edge types read `holds`, `is addressed by`, `is provided by`, `threatens`, `is raised by`, `is undermined by`, `reinforces`, `pulls against` | `<from>` <verb> `<to>` joins a <type> to a <type>; `<verb>` joins <the types the verb joins> | `<from>` <verb> `<to>` joins a <type> to a <type>: a layer jump. No hop skips a layer; name the hidden <layer> between them. <what to ask> | `<from>` <verb> `<to>`: a hop joins two different pages | the statement tells `<a>` and `<b>` both in favour and against; a statement has one reading: write the two as two statements>
  Fix: write the item as a path: page links with an edge type's verb between each pair (`holds`, `is addressed by`, `is provided by`, `threatens`, `is raised by`, `is undermined by`, `reinforces`, `pulls against`), each link a node page, each hop between the node types its verb joins; the nodes and the verbs are the coder's
```
- **Fix kind:** advisory, without edits: which nodes the path names and which verbs join them is the coder's reading.
- **Seed:** an item with one link; with words before its first link; with a verb that is no edge type; with a link to a page that is not a node; with a hop the wrong way round; with a hop that skips a layer; with a hop from a page to itself; with one pair told in favour and against; statements of one hop and of three hops with a note (none, and their edges are told); a line that is no statement (it tells no edge); a narrative with a table and no section (none).

### SCAT-NARRATIVE-PARTS
- **Severity:** warning, at every status; never an error. **Runs at:** all; reads its page.
- **Trigger:** the statements of a narrative, taken together, make more than one connected part: no hop, between layers or within one, joins a node of one part to a node of another. One message for the narrative, at the line of the first statement of the second part. A narrative need not be connected, so the rule never blocks: the coder decides.
- **Message:**
```
warning [SCAT-NARRATIVE-PARTS] <file>:<line>:1 statements: the statements make <n> parts that no hop joins: <statement <k> (`<node>`, `<node>`< and <m> more>); ...>
  Fix, choose one:
    1. write the statement that joins them, if the account relates a node of one part to a node of another (often two concerns or two affordances that reinforce or pull against each other)
    2. or leave the page as it is: a narrative need not be connected, and this warning does not block; nothing to change
```
- **Fix kind:** options; both options advisory and without edits.
- **Seed:** two statements that share no node, at each status (one warning); the same with a third statement that joins them by a hop within a layer (none); one statement (none).

### SCAT-RECORDS
- **Severity:** warning, at every status; never an error. The rule has no status behaviour: it compares what a page says with what the store records, and judges the same at every status. **Runs at:** all, for a finding about a page (reported with that page); vault, and all when a node page is in the set, for a finding about records with no page or about the store. Reads the pages and, in a vault that has opted in to records (a `.byoo/records` folder at the vault root), the store. **In a vault with no store the rule reads nothing, makes nothing and says nothing**: the output of every check is what it is without the rule.
- **Trigger:** one message for each place where the pages and the store disagree, its kind named first in the message: `unrecorded-status` (a page's `status` is not the `to` of the head status change of its name, or, with no status change, not the initial status; a page equal to its head's `to` is not reported), `orphan-record` (status changes of a name that is no page of the vault once renamings are followed; reported for the records, in `.byoo/records`), `fork` (two or more heads in the history of one page, even when the page agrees with one), `conflict-markers` (a page whose frontmatter holds `<<<<<<<`, `=======` or `>>>>>>>` lines; SCAT-FM-PARSE reports the same page in the parser's words) and `store-error` (a record file that is altered or unreadable, which stops the comparison; reported for `.byoo/records`).
- **Message:**
```
warning [SCAT-RECORDS] <file>:<line> field `status`: unrecorded-status: page status <found>, which matches no record; required: <the `to` of the head status change, <to>, or a status change to <found>>
  Fix, choose one:
    1. record the status the page holds: run `python -m scat_tools.records status-change --vault <root> --subject <name> --from <to> --to <found>` (the actor is the one the command finds)
    2. or put the page back to the recorded status: replace the line `status: <found>` with `status: <to>`
```
Another kind has its own `where` (`the record history`, `frontmatter`, `records of <name>`) and its own options; the file of a finding about records with no page, or about the store, is `.byoo/records`.
- **Fix kind:** options for `unrecorded-status` (option 2 is exact: `set-field{file <page>, field status, value <to>}`; option 1 is manual: a command of the store is no `scat` command, so it is told in the option's text) and for `orphan-record` (both manual); manual for the others.
- **Seed:** a store made by adoption and a hand edit of one page's `status` (one message, naming the page, with the page's line); the same edit followed by either fix (none); a page file renamed by hand (an `orphan-record` for the old name and an `unrecorded-status` for the new); two clones that adopted one vault, their records merged (a `fork` for each page above the initial status); conflict markers in a frontmatter (a `conflict-markers` message beside SCAT-FM-PARSE); an altered record file (a `store-error` message, and the check still runs); a clean store (none); a vault with no store (none, whatever its pages say).

## 4. Rule 4 has no rule

Architecture section 4, rule 4 (the *candidate*): a narrative whose account links both ends of a pair and has no row for it.
**There is no rule, no id and no message for it, at any status, scope or severity** (D-085 (a), D-088). A link says
"see also"; an edge is about the relationship being in the narrative and not only its two ends, so a narrative that
has not said it tells the edge has not told it, and conformance does not judge content (R-1). Only the fingerprint
view lists such a pair as a candidate. Seed (a test for the absence): a narrative whose account links a stakeholder and a concern that
are not joined by any row, each of them an end of some other row, at every status and at every scope, gives zero
messages, and a table with a row for the pair gives zero as well. Rule 4 gives a row no message; an account link that
no row ends at is SCAT-LINK-NOTINTABLE.

## 5. The done check

Setting a page to `done` is judged as the page would stand at `done`, and refused while it would fail (page contracts
1; architecture M5). `SCAT-DONE-REFUSED` is the rule that gives the refusal: an operation rule, not a check rule, so it
is not in the section 3 table and no `scat check` ever prints it.

- **Severity:** a refusal (`ok` false, nothing written). **Fires:** `set-status <page> done` only; setting `stub` or
  `draft` is never refused. **Runs at:** page, with one link away: the check is page-scope on the page as at `done`,
  and the pages one link away are read (the nodes at a narrative's row ends) but add nothing: no rule reports on one
  page by reason of another page's status, so a page's status never changes what a rule says about its neighbour.
- **What is judged:** every rule is run on the page with its status taken as `done`: the rules that follow status
  give their errors, so the page's required fields (`description`) and each row of its
  table must be conformant. A page whose `status` is missing or invalid is judged as `done` too (the refusal lists the
  status error with the rest, and the fix of that error is the `done` the author asked for or another status).
- **What is listed:** every problem of error severity the page would have at `done`, each exactly as `scat check`
  prints it for that page at `done`, in the catalogue's order, with its fix. Warnings are not listed: they do not block.
  With no errors, `done` is set and the result is an ordinary operation result.
- **Message:**
```
refused [SCAT-DONE-REFUSED] <file>: <n> error(s) would stand at status done; status unchanged
  <the n problems, each as `scat check` would print it at done, indented>
  Fix, choose one:
    1. fix the problems above, then run `scat set-status <page-name> done` again
    2. leave the page at `draft`: run `scat set-status <page-name> draft` (REPL: `scat_tools.set_status("<page-name>", "draft")`)
```
- **Fix kind:** options: option 1 advisory (the fixes that matter are each listed problem's own), option 2 exact (`command{set-status <page-name> draft}`, with its REPL twin). Data: a `Refusal` with `subject` the file, `why`, `rule` `SCAT-DONE-REFUSED`, `problems` the list, and `fix` of those two options.
- **Vault-wide problems are not listed:** SCAT-CAP-CONFIG and SCAT-MODE-CONFIG, though they run at page scope when the page is a node page, do not depend on this page's status and are not in the refusal's `problems`; SCAT-CAP is a warning and blocks nothing. A node page with no other error is set to `done` in a vault over a cap, and `scat check` reports the cap.
- **Seed:** a narrative at `draft` with a row end that is not a link and no `description` (set `done`: refused, listing SCAT-FIELD and SCAT-END-NOLINK, and the file unchanged); the same narrative with both fixed (set: done); a node page with no `description` (refused); a narrative with only warnings at `done` (a SCAT-NOEDGES, set); a page with an invalid `status` (refused, the status error listed).

`record-edge` and `remove-edge` have their own refusals (a narrative they would change is `done`; an unknown type; ends
in the wrong layers), carried as operation refusals with no rule id; they list no problems of the check.

## 6. Coverage

| Requirement | Rules |
|---|---|
| G1 a `done` narrative whose fingerprint has no edges: a warning | SCAT-NOEDGES |
| WP21-G2 an uncoded narrative is excluded, and says so | SCAT-UNCODED |
| R-2 every message names the file, the place and the rule, and gives the fix | every rule: the message format and fix of section 1, checked by the golden tests of section 3 |
| R-1 required fields and types | SCAT-FM-PARSE, SCAT-FM-REQUIRED, SCAT-FM-TYPE, SCAT-FM-STATUS, SCAT-FM-CLAIMTYPE, SCAT-FM-KIND, SCAT-FM-SHAPE, SCAT-FIELD |
| R-1 page names (page contracts 2) | SCAT-NAME |
| R-1 links to pages that do not exist | SCAT-LINK-DANGLING-BODY; at a table end SCAT-END-NOPAGE |
| R-1 the table of edges (page contracts 4) | SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-TABLE-TYPE, SCAT-TABLE-LAYERS |
| D-245 a cardinality cap for each layer, as a warning | SCAT-CAP, SCAT-CAP-CONFIG |
| WP23-G1 the attribution mode is declared, and known | SCAT-MODE-CONFIG |
| WP23-G2 the mode sets the rules: required mode names contributors, disallowed mode names none and holds no contributor page, optional mode leaves it free (the mode rule, section 3) | SCAT-ATTR, SCAT-ATTR-DISALLOWED |
| WP23-G3 contributor pages: `attributed_to` entries resolve to contributor pages; a dangling or wrong-type entry is an error; no contributor page where the mode is `disallowed` | SCAT-ATTR-LINK, SCAT-ATTR-DISALLOWED |
| R-3 unfinished is never an error | SCAT-FIELD, SCAT-ATTR and every rule that follows status, as warnings; nothing else fires for `done` fields at `stub` or `draft` |
| R-3 full contract at `done`; the `done` check | SCAT-FIELD, SCAT-ATTR and every rule that follows status, as errors; SCAT-DONE-REFUSED |
| R-4 checks never write | none: no rule writes (section 1, Scopes); the operations are `stub`, `set-status`, `record-edge`, `remove-edge`, `index` and `migrate-stakeholder` |
| R-8 fixes as data | every rule: a fix kind and its edits (the machine interface) |
| R-23 mismatches | SCAT-END-NOLINK, -NOPAGE, -NOTNODE, SCAT-LINK-NOTINTABLE (and the table above); rule 4: none, section 4 |

**R-23: the six pairs of form (architecture section 4), as they fall in the row model.** The four forms: L is a
narrative's link to a node; E is an edge's entry; N is the edge's references to its two nodes; T is the edge's
references to its narratives. In this layout E, N and T are one thing, a row of a narrative's table: the row is the
edge's telling, its two end cells are N and the narrative whose page holds the row is T. There is no stored edge to
disagree with the rows, so the graph holds one edge per (type, from, to) by construction.

| Pair | What disagrees, in the row model | Rule, or why it cannot occur |
|---|---|---|
| **L-N** | An edge's end and the narrative's link to it: a row end that is not a link, or whose link reaches no page or a page that is not a valid node (a narrative, or a page with an invalid `type`) | SCAT-END-NOLINK, SCAT-END-NOPAGE, SCAT-END-NOTNODE: warning until the narrative is `done`, then an error, anchored on the cell. A narrative that has a row cannot fail to link an end that is a link: the end cell is the link |
| **L-T** | An edge names a narrative that links neither end | Cannot occur in this layout, because T is the page the row sits on and the row's ends are links on that same page. Its nearest case, a row whose two ends are not links, is two messages of SCAT-END-NOLINK, one per cell |
| **L-E** | A narrative links both ends of an edge and has no row for it | No rule and no message (D-085, section 4). The fingerprint view lists the pair as a candidate. A link of the account that no row ends at, whether or not its pair is linked, is SCAT-LINK-NOTINTABLE |
| **E-N** | An end is missing, or in the wrong layer, or two entries join one pair | Missing end: SCAT-END-NOPAGE (no page), SCAT-END-NOLINK (no link), SCAT-END-NOTNODE (not a valid node: a narrative, or a page with an invalid `type`). Wrong layer or direction, or layers not neighbouring: SCAT-TABLE-LAYERS. Unknown type: SCAT-TABLE-TYPE. Two rows joining one pair in one narrative are the same edge told twice: no rule reports them. Two entries joining one pair across narratives cannot occur, because the graph keeps one edge per (type, from, to) and names the narratives |
| **E-T** | An edge names no narrative, or one that is absent or not a narrative | Cannot occur in this layout, because an edge exists only as a row on a narrative's page; no row, no edge, so no edge is left naming nothing, and the narrative it names is the page it is read from. A table on a page that is not a narrative is not read |
| **N-T** | The edge is `done` but a narrative it names lacks a link | Cannot occur as a separate problem, because an edge has no file to anchor it. The problem is the narrative's mismatch (the L-N rules), an error on the narrative once it is `done`; an edge is `done` only when every narrative telling it is `done`, so each such mismatch is already an error there; and the refusal to set `done` (section 5) holds it back first |

**Ontology coverage map.** One line per field of the ontology: `<kind> <type-key>.<field> -> <rule ids>`. It is checked against `ontology/scat.ttl` by a script. Every required and optional field of every page
type of the ontology must appear.

```
required stakeholder.type -> SCAT-FM-TYPE, SCAT-LINK-DANGLING-BODY
required stakeholder.status -> SCAT-FM-REQUIRED, SCAT-FM-STATUS
required stakeholder.title -> SCAT-FM-REQUIRED
required stakeholder.description -> SCAT-FIELD
required concern.type -> SCAT-FM-TYPE, SCAT-LINK-DANGLING-BODY
required concern.status -> SCAT-FM-REQUIRED, SCAT-FM-STATUS
required concern.title -> SCAT-FM-REQUIRED
required concern.description -> SCAT-FIELD
required affordance.type -> SCAT-FM-TYPE, SCAT-LINK-DANGLING-BODY
required affordance.status -> SCAT-FM-REQUIRED, SCAT-FM-STATUS
required affordance.title -> SCAT-FM-REQUIRED
required affordance.description -> SCAT-FIELD
required technology.type -> SCAT-FM-TYPE, SCAT-LINK-DANGLING-BODY
required technology.status -> SCAT-FM-REQUIRED, SCAT-FM-STATUS
required technology.title -> SCAT-FM-REQUIRED
required technology.description -> SCAT-FIELD
required narrative.type -> SCAT-FM-TYPE, SCAT-LINK-DANGLING-BODY
required narrative.status -> SCAT-FM-REQUIRED, SCAT-FM-STATUS
required narrative.title -> SCAT-FM-REQUIRED
required narrative.description -> SCAT-FIELD
optional narrative.claim_type -> SCAT-FM-CLAIMTYPE
optional narrative.kind -> SCAT-FM-KIND
optional narrative.attributed_to -> SCAT-FM-SHAPE, SCAT-ATTR-DISALLOWED, SCAT-ATTR-LINK, SCAT-ATTR
required contributor.type -> SCAT-FM-TYPE, SCAT-LINK-DANGLING-BODY, SCAT-ATTR-DISALLOWED
required contributor.status -> SCAT-FM-REQUIRED, SCAT-FM-STATUS
required contributor.title -> SCAT-FM-REQUIRED
table-heading narrative.Edges-told -> SCAT-TABLE-HEADER
table-column narrative.type -> SCAT-TABLE-TYPE, SCAT-TABLE-LAYERS
table-column narrative.from -> SCAT-END-NOLINK, SCAT-END-NOPAGE, SCAT-END-NOTNODE, SCAT-LINK-NOTINTABLE, SCAT-TABLE-LAYERS
table-column narrative.to -> SCAT-END-NOLINK, SCAT-END-NOPAGE, SCAT-END-NOTNODE, SCAT-LINK-NOTINTABLE, SCAT-TABLE-LAYERS
table-column narrative.note -> SCAT-LINK-DANGLING-BODY, SCAT-TABLE-ROW
edge-type holds -> SCAT-TABLE-TYPE, SCAT-TABLE-LAYERS
edge-type addressed-by -> SCAT-TABLE-TYPE, SCAT-TABLE-LAYERS
edge-type provided-by -> SCAT-TABLE-TYPE, SCAT-TABLE-LAYERS
```

`index` has no fields and is no Markdown page: no rule reads it.

## 7. Needs from the ontology and the page contracts

Nothing blocks. Points for the PM, none fixed here (the contract and the ontology are other units' work):
- Page contracts 4 lists "an end that is not a link" as the mismatch, and says an end holds "exactly one link and nothing else". The catalogue reads a cell that is empty, has text only, or has several links or text beside one link as that mismatch (SCAT-END-NOLINK, variants a to c).
- The ontology lists `index` among the `scat:key` types. A Markdown file with `type: index` is a wrong type here (SCAT-FM-TYPE).
- Architecture section 4, rule 2 (an edge names at least one narrative) and rule 1's "one entry per pair" are moot in this layout, because an edge is its rows; the architecture's wording of M3 and M4 will want the same change.
- Architecture M4 says severity is given by paired rule ids; this catalogue gives one id to a condition and makes its severity follow the status.

## 8. Machine interface: edge operations, table problems and the changes from version 1

Moved from `contracts/machine-interface.md`, which keeps the promises and points here. The objects are defined in
`contracts/machine-interface.schema.json`.

**Edge operations.** `record-edge` and `remove-edge` (the operations table in section 1 gives their forms) return an
operation document. An edge is no page: it is the rows of narratives, so the result says which rows the call wrote.
- `edge` is the edge as the call leaves it: `type` (the slug; for `remove-edge`, the type its ends' layers fix), `from`,
  `to`, and `narratives`, every narrative that has a row for it afterwards, in byte order. After a `remove-edge` that
  took the last row, `narratives` is empty: the edge is gone from the graph.
- `rows_added` and `rows_removed` list the rows written and deleted, each with its `narrative`, `file`, `line` and
  `note`. The line of an added row is its line in the file as written; the line of a removed row is its line before
  the write. Both are empty when the call found nothing to do: `ok` is true and the narratives are in `unchanged`.
- Stubs the call created (a missing end node or narrative) are in `created`; narratives it wrote a row into are in
  `changed`. Links are never added or removed by either call.
- A refusal (a narrative it would change is `done`; an unknown type; ends in the wrong layers) has `ok` false, nothing
  written, and `edge`, `rows_added` and `rows_removed` may be absent.

Example, `scat record-edge holds borrowers quick-checkout --told-by saturday-at-the-desk --json` (abridged):

```json
{"schema_version": 3, "kind": "operation", "operation": "record-edge", "ok": true,
 "created": [], "changed": ["narrative/saturday-at-the-desk.md"], "unchanged": [], "refused": [], "notes": [],
 "edge": {"type": "holds", "from": "borrowers", "to": "quick-checkout", "narratives": ["saturday-at-the-desk"]},
 "rows_added": [{"narrative": "saturday-at-the-desk", "file": "narrative/saturday-at-the-desk.md", "line": 14, "note": ""}],
 "rows_removed": []}
```

**Table problems and the refusal to set `done`.** A problem about a table or a row of it has `field` null, `line` the
line of the row (of the header row, for the header), `column` the first character of the cell it is about (of the
first `|`, for a whole row), and a `where` such as ``row 2 cell `to` ``. A row is removed by a `delete-line` edit; a
cell is corrected by a `replace-text` edit with a `column`. A refusal to set a page to `done` (`set-status`) has
`rule` `SCAT-DONE-REFUSED` and `problems`: the errors the page would have at status `done`, each with its own fix. Its
own `fix` is two options: an advisory one, and `set-status <page> draft` as an exact command.

**Detail of the promised fields.** `field` of a problem is a frontmatter field or a key of `scat.toml`, and null for
a link, a table or row, a name or all frontmatter. `repeat` is the number of identical messages a problem stands for.
`counts` of a status result is per status, and `other`. `problems` of an operation is what the write leaves, one link
away. `problems` of a refusal is the problems that make it, each with its fix. `to_dict()` of a result returns exactly
the data the CLI prints.

**Retired ids.** A rule that is gone leaves no row in the index (section 2); the decision log records each retirement and its reason. An id is never reused.

**Changes from schema version 1 to version 2.** The version bumps because a closed list gains a value and a field
goes; the rest is additive. The reason for all of it is D-088: an edge is a row of a narrative's table, not a page,
and there are no raw and coded pairs, relation pages or class pages.

| Change | Kind | Why |
|---|---|---|
| New edit action `delete-line` | closed list gains a value: bumps | A table row is a whole line; `replace-text` cannot remove one without leaving an empty line, which ends the table. Row insertion needs no action: `replace-text` with a line break in `replace` (and, for a new table, an anchor on the last line of the file) covers it, and no catalogue fix inserts a row |
| `counts` of a status result no longer has `none` | field removed: bumps | It counted pages of version 1 that carried no status (class pages). Every type has a status now (an index page is generated, not authored: `index` has no fields), so the count is always 0 |
| `StatusRow.type` takes the six types `stakeholder`, `concern`, `affordance`, `technology`, `narrative`, `contributor` (version 1: the twelve) | meaning of values changes: bumps | The ontology's types changed |
| Edge types: slugs `holds`, `addressed-by`, `provided-by` in `edge.type` | new closed list | The CLI and API spelling of the three edge types (`scat:slug`) |
| `record-edge` and `remove-edge` results: `edge`, `rows_added`, `rows_removed` | added | The new operations of M5; they replace `stub-pair`, which is gone |
| `Refusal.rule` and `Refusal.problems` | added | The refusal to set `done` lists what blocks it, with fixes |
| `OperationResult.problems` | added, optional | M5 reports the problems a write leaves, one link away |
| `ReplaceText.author_slot` | added | A table cell that is empty has a slot to fill (an author's choice of node); the other edit that carried a slot was `set-field` |
| `replace-text` `replace` may hold a line break | meaning widened | Adds the separator row of a table |
| `stub-pair` leaves the operation names | none: the names are a pattern | The command is removed |

A reader of version 1 documents finds the same objects and fields, except the ones above. A reader that ignores
unknown fields and edit actions it does not know reads version 2 documents to the extent that it does not apply
`delete-line` edits.
