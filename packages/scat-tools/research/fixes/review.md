# Structured fixes, reviewed item by item

The review of every fix the tool gives, against the three tests of the chief engineer's own words: every check has a
guard and a remediation; the instruction to the assistant is clear enough to follow as written; and the fix says what
is conformance (the tool's, exact) and what is the coder's judgement (offered, never decided by the tool or the
assistant). An item is a rule id, a fix kind or an edit type. The messages were read as the assistant sees them, from
`scat check --json`, on the seeded defects of `tests/independent/test_seeded_defects.py`, and every option of every fix
was applied to its seeded defect (`tests/independent/test_all_fixes_apply.py`).

How to read the tables. **Decides** is `tool` when the remedy is exact (conformance: apply it as written) and `coder`
when it is a choice, a slot, advice or a manual repair (the coder's judgement: the assistant offers the options and
never picks one). **Instruction** is what the assistant quotes: after the review it opens with a head that names who
decides (`Fix (conformance, apply as written):`, `Fix (the coder chooses one):`, and so on). **Verdict** is `ok`
(kept) or `changed` (fixed); **Evidence** names the seeded defect that shows an `ok` row (`seed:`), a test file where
the item is not a check rule (`test:`), or the file and text a `changed` row changed (`changed:`).

Two things the review found in every fix and corrected once, in `src/scat_tools/fix.py`: the first line of a fix did
not say who decides, so a quoted message left the assistant to guess whether an `options` fix was a choice or an
instruction; and a fix applied to a seeded defect could add an error nothing named. Both are now pinned
(`tests/independent/test_who_decides.py`; `tests/independent/test_all_fixes_apply.py`, where the exposures a fix may
cause are named with their reasons: a fix exposes the next rule in the chain, and never an error of its own).

## Rules

| Item | Kind | Guard | Remedy | Decides | Instruction | Verdict | Evidence |
|---|---|---|---|---|---|---|---|
| `SCAT-FM-PARSE` | manual | the frontmatter cannot be read | rewrite it by hand | coder | where the parser gave no line, the fix said "start from the first line the parser rejected"; it now says where the closing `---` goes | changed | changed: `src/scat_tools/checks/frontmatter.py` (`fm_parse`); seed: FM-PARSE-no-close |
| `SCAT-FM-REQUIRED` | options | `status` or `title` missing | `status`: a `set-status` command for each of the three; `title`: `set-field` of the title the name gives | status coder, title tool | `status` was one exact `draft` command with "use `stub` or `done` instead if that is the truth", a judgement inside an exact fix; it is now three options, and `done` goes through the done check; the `title` fix no longer says "reword it if you like" under a head that says apply as written | changed | changed: `src/scat_tools/checks/frontmatter.py` (`fm_required`); seed: FM-REQUIRED-status |
| `SCAT-FM-TYPE` | options | `type` is not a page type | a near match: `set-field`; none: one `set-field` per type | tool for a near match, coder otherwise | clear; the offered types leave out the contributor where the mode forbids it | ok | seed: FM-TYPE-near |
| `SCAT-FM-STATUS` | options | `status` is not a status | a near match: `set-field`; none: the three statuses | tool for a near match, coder otherwise | clear; `done` exposes `SCAT-FIELD` when the page has no description, which the next check says once | ok | seed: FM-STATUS-near |
| `SCAT-FM-CLAIMTYPE` | options | `claim_type` is outside its set | a near match: `set-field`; none: the three values | tool for a near match, coder otherwise | clear; the tool never maps a word of another vocabulary | ok | seed: FM-CLAIMTYPE-near |
| `SCAT-FM-KIND` | options | `kind` is outside its set | a near match or the two values, or delete the line | coder | clear | ok | seed: FM-KIND-near |
| `SCAT-FM-SHAPE` | manual | a text field is not one line of text | a one-item list, boolean or number: `set-field` of its text; otherwise manual | tool when the value has one reading, coder otherwise | clear; the manual variant says "text you write" | ok | seed: FM-SHAPE-list |
| `SCAT-NAME` | manual | the file name is not legal or not unique | `rename-file` and the link edits; a hand choice when no title gives a name | tool, coder when no name can be derived | clear: it names the new file name and the links to change | ok | seed: NAME-space-and-case |
| `SCAT-FIELD` | slot | `description` missing from `done` | the line with an `(author)` slot, or `set-status draft` | coder | clear; the sentence is never seeded | ok | seed: DONE-FIELD-description-node |
| `SCAT-ATTR-DISALLOWED` | exact | `attributed_to` or a contributor page where the mode is `disallowed` | `delete-field` or `delete-file` | tool | clear; it names the coder's way out (change the mode for the whole vault) | ok | seed: ATTR-DISALLOWED-field |
| `SCAT-ATTR-LINK` | options | an `attributed_to` entry is no link to a contributor page | link it, stub the page, or drop the entry | coder | the manual option told the assistant to write a page's frontmatter by hand; it now names `scat stub <name> --type contributor` and says the coder names the contributor | changed | changed: `src/scat_tools/checks/attribution.py` (`_manual`); seed: ATTR-LINK-text-optional |
| `SCAT-ATTR` | slot | `attributed_to` names nobody, mode `required` | the line with an `(author)` slot, or `set-status draft` | coder | clear; the contributor is never seeded | ok | seed: ATTR-required-absent |
| `SCAT-LINK-DANGLING-BODY` | options | a body link reaches no page | stub a page of any type, mend a near match, or unlink | coder | clear; every option is exact, the choice is the coder's | ok | seed: DANGLING-near-match |
| `SCAT-LINKPAGE` | options | a link page's `narrative` or `node` is wrong | point the field, record the edge, or delete the page | coder | the record-an-edge option ignored that `record-edge` refuses a `done` narrative; it now says to run `scat set-status` to `draft` first and back to `done` after | changed | changed: `src/scat_tools/checks/linkpage.py`; seed: LINKPAGE-node-no-row-ends-at |
| `SCAT-BROADER` | options | a node page's `broader` is not a link to one other page of its type, or loops | point the field at a page of the same type, or delete the line | coder | new rule for the `broader` field; the delete option is exact | ok | `src/scat_tools/checks/broader.py`; seed: BROADER-reaches-no-page |
| `SCAT-CAP` | options | a layer is over its cap | synthesise (manual), or raise the cap (exact) | coder | clear; it says a cap is a planning figure | ok | seed: CAP-four-over-three |
| `SCAT-MODE-CONFIG` | options | `attribution` is missing or unknown | `set-field` of each of the three modes | coder | clear; no option leads | ok | seed: MODE-CONFIG-unknown |
| `SCAT-CAP-CONFIG` | manual | `scat.toml` missing, unreadable, or a cap is no whole number | a slot line; for an unreadable file, repair it by hand | coder | for a file that is not valid TOML the fix said to add a line, which cannot mend it; it is now a manual repair that points at the parser's position, and for a missing file it says to create the file | changed | changed: `src/scat_tools/checks/vaultwide.py` (`_cap_config_problem`); seed: CAP-CONFIG-broken-line |
| `SCAT-OLD-SHAPE` | exact | the vault names the layer `group` | `scat migrate-stakeholder` | tool | clear; it names the whole of what the command changes | ok | seed: OLD-SHAPE-index-file |
| `SCAT-NOEDGES` | options | a `done` coded narrative tells no edge | record edges through `draft`, or leave it | coder | it fired beside `SCAT-LINK-NOTINTABLE` for the same defect and offered "leave it as intended" while the errors stood; it now speaks only when nothing else does | changed | changed: `src/scat_tools/checks/noedges.py` (`no_edges`); seed: NOEDGES-yields-to-LINK-NOTINTABLE |
| `SCAT-UNCODED` | options | a narrative links no node page | link a node page and record its row, or tell an edge | coder | the first option did not say a `done` narrative goes through `draft` to record a row; it does now | changed | changed: `src/scat_tools/checks/noedges.py` (`uncoded`); seed: UNCODED-no-link |
| `SCAT-TABLE-HEADER` | advisory | the table's header or separator is malformed | a wrong name or separator: `replace-text`; another order: advice | tool, coder for the order | clear; "the tool never moves cells" | ok | seed: TABLE-HEADER-wrong-name |
| `SCAT-TABLE-ROW` | options | a row lacks four cells or its closing bar | exact edits; for a row of two cells, delete or rewrite | tool, coder for the rewrite | the rewrite option gave `\| from \| type \| to \| note \|`, words an assistant could write literally; it now names the four cells and says their content is the coder's | changed | changed: `src/scat_tools/checks/table.py`; seed: TABLE-ROW-e-two-cells |
| `SCAT-TABLE-TYPE` | options | a `type` cell is no edge type | `replace-text` with each verb, or delete the row | coder | clear | ok | seed: TABLE-TYPE-near-match |
| `SCAT-TABLE-LAYERS` | options | a row end is a layer the type does not allow | swap, retype, tell it as two rows, or delete the row | coder | clear; the exact edits are alternatives | ok | seed: TABLE-LAYERS-swap |
| `SCAT-END-NOLINK` | options | a row end is not exactly one link | link it, take a candidate, fill a slot, or delete the row | coder | clear | ok | seed: END-NOLINK-b-existing-name |
| `SCAT-END-NOPAGE` | options | a row end links no page | mend a near match, stub, or delete the row | coder | clear | ok | seed: END-NOPAGE-near-match |
| `SCAT-END-NOTNODE` | options | a row end links a page that is no node | a candidate, a slot, or delete the row | coder | clear | ok | seed: END-NOTNODE-no-candidate |
| `SCAT-LINK-NOTINTABLE` | options | the account links a node no row ends at | record the row, or unlink | coder | at `done` the first option sent the assistant to `scat record-edge`, which refuses a `done` narrative, and left `<type> <from> <to>` for the assistant to fill; it now goes through `draft` and says the coder chooses the edge type and the other end | changed | changed: `src/scat_tools/checks/ends.py` (`_notintable`); seed: LINK-NOTINTABLE-a-node-linked-in-the-account-and-in-no-row |
| `SCAT-STATEMENT` | advisory | a list item under `Statements` is no statement, so it tells no edge | write the item as a path of node links with an edge type's verb between each pair | coder | new rule for the statements; it lists the verbs, and no edit is offered | ok | `src/scat_tools/checks/statement.py`; seed: STATEMENT-a-verb-that-is-no-edge-type |
| `SCAT-NARRATIVE-PARTS` | options | a narrative's statements make parts that no hop joins | write the statement that joins them, or leave the page | coder | new rule for the statements; a warning at every status, and it says it does not block | ok | `src/scat_tools/checks/statement.py`; seed: NARRATIVE-PARTS-two-parts-no-hop-joins |
| `SCAT-RECORDS` | options | in a vault that holds a record store, a page's `status` is not the one its records say (or its records fork, name a page that is gone, or a record file cannot be read) | for a status the records do not hold: record it with the store's `status-change` command, or put the page back to the recorded status with one exact `set-field`; the other findings are manual commands of the store | status coder, the other findings coder | clear; a warning at every status, and silent in a vault with no store | ok | seed: RECORDS-a-status-edited-by-hand |
| `SCAT-DONE-REFUSED` | options | `set-status done` would leave an error | fix the listed problems, or stay at `draft` | coder | clear; each listed problem carries its own fix | ok | test: tests/independent/test_done_refused.py |

## Fix kinds

| Item | Kind | Guard | Remedy | Decides | Instruction | Verdict | Evidence |
|---|---|---|---|---|---|---|---|
| `exact` | exact | the data carries the edits or command as written | apply as written | tool | its first line said only `Fix:`; it is now `Fix (conformance, apply as written):`; a fix whose only edit deletes a row (a row end with no layer left, say) reads `Fix (the coder's judgement, the only edit offered):`, because dropping a row drops what the account said | changed | changed: `src/scat_tools/fix.py` (`DECIDER`); seed: FM-TYPE-near |
| `options` | options | two or more alternatives | the coder picks one | coder | its first line said `Fix, choose one:`, which does not say who chooses; it is now `Fix (the coder chooses one):` | changed | changed: `src/scat_tools/fix.py` (`CHOOSE`); seed: FM-STATUS-list |
| `slot` | slot | the edit has an `author_slot` | the coder fills the marked part | coder | `Fix:` with `(author)` in the text; the head now says the coder writes the marked part | changed | changed: `src/scat_tools/fix.py` (`DECIDER`); seed: DONE-FIELD-description-node |
| `advisory` | advisory | no edit is possible or wanted | the coder reads and decides | coder | the head now says it is the coder's judgement and no edit is offered | changed | changed: `src/scat_tools/fix.py` (`DECIDER`); seed: TABLE-HEADER-order-advisory |
| `manual` | manual | no exact fix is possible | the coder repairs by hand | coder | as `advisory` | changed | changed: `src/scat_tools/fix.py` (`DECIDER`); seed: FM-PARSE-tab |

## Edit types

Each edit is computed from the file as checked. `replace-text` and `delete-line` carry the text they replace as a guard
(`find`); the other four name a field or a file the check has just read. Each was applied by an applier written from the
contract (`tests/independent/indep_kit.py`), which also had two faults, now mended: it wrote a list value as one quoted
string, and a TOML string unquoted, so a fix looked broken that was not.

| Item | Kind | Guard | Remedy | Decides | Instruction | Verdict | Evidence |
|---|---|---|---|---|---|---|---|
| `set-field` | edit | the field is named in the check | the line `key: value`, added or replaced | tool | clear | ok | seed: FM-TYPE-near |
| `delete-field` | edit | the field is named in the check | the field's lines are removed | tool | clear | ok | seed: ATTR-DISALLOWED-field |
| `replace-text` | edit | `find` is the text at `line` and `column` | `replace` takes its place | tool | clear | ok | seed: TABLE-TYPE-near-match |
| `delete-line` | edit | `find` is the whole line | the line is removed | tool | clear | ok | seed: END-NOPAGE-no-near |
| `rename-file` | edit | the file is the page checked | the file takes the name `to` | tool | clear | ok | seed: NAME-space-and-case |
| `delete-file` | edit | the file is the page checked | the file is removed | tool | clear; the fix names the alternative (change the mode) | ok | seed: ATTR-DISALLOWED-contributor-page |

## The named gaps

Three gaps need a new kind, edit or rule, or sit outside the rules, and are recorded as candidates (`work-packages/candidates.md`,
C23 to C25) and not built: `SCAT-FM-STATUS` sets `done` with a plain edit that skips the done check; the position the
TOML parser names for an unreadable `scat.toml` is only in text; and the refusal of an operation, which is not a rule,
still opens `Fix:` without saying who decides.

## `SCAT-NOEDGES` beside `SCAT-LINK-NOTINTABLE`

A `done` narrative whose account links a node and whose table has no row gave both: one `SCAT-LINK-NOTINTABLE` error
for each node, and `SCAT-NOEDGES` as well. The two named one defect, and the warning's second option ("leave it as
intended ... nothing to change") contradicted the errors beside it, which block `done`. The purpose of a check is one
guard and one remediation for a defect, so the per-node error, which carries the place and the fix, stays, and
`SCAT-NOEDGES` reports only when nothing else does: a coded narrative whose node links sit outside the account and
outside any row. A narrative that tells no edge on purpose unlinks its nodes (the second option of each error).
