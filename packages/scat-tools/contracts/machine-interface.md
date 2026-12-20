# Machine interface (schema version 3)

Every `scat` command takes `--json` and prints one document shaped by
[`machine-interface.schema.json`](machine-interface.schema.json) (JSON Schema 2020-12). The schema's `description`
fields detail each object; the rule catalogue (section 8) gives the edge operations, table problems and
changes from version 1.

- **Versioning.** `schema_version` is an integer, 3. Adding a field keeps the version. Removing, renaming or
  changing a field's meaning bumps it, as does a new value in a closed list (severities, fix kinds, option kinds, edit
  actions, edge types). Ignore unknown fields.
- **Rule ids** are never renamed, only retired. New ids need no bump: match `^SCAT-[A-Z0-9]+(-[A-Z0-9]+)*$`, not a list.
- **Streams.** Stdout holds exactly one JSON document; text for humans goes to stderr. Exit 0 when `ok`, 1 otherwise,
  2 for a command line that cannot be read.
- **Python.** A result's `to_dict()` returns the CLI's data.
- **Paths** are vault-relative (`/`, no leading `/`, no `..`), except in `export-edges` and `draw` results: outside the vault, as given. `line` and `column` count from 1, or are null.

## Fields you may rely on

Nothing else is promised.

| Object | Fields |
|---|---|
| every document | `schema_version`, `kind`, `operation`, `ok`, `mode` |
| check | `problems` |
| problem | `rule`, `severity` (`error` or `warning`), `file`, `line`, `column`, `field`, `where`, `what`, `repeat`, `fix`, `text` (the message as `scat check` prints it) |
| status | `scope` (`page`; `neighborhood`, a page and its linked pages; `vault`), `rows`, `counts`, `notes` |
| status row | `path`, `name`, `type`, `status` |
| operation | `created`, `changed`, `unchanged` (already right, nothing written), `refused`, `notes` (sentences for a person), `problems` |
| record-edge, remove-edge result | an operation, and when `ok`: `edge`, `rows_added`, `rows_removed` |
| merge, rename, where-used result | an operation, and when `ok`: `plan`, `removed`, `done_narratives`, `links_rewritten` (merge); `plan`, `moved` (`from`, `to`), `done_narratives`, `links_rewritten` (rename); `node`, `node_type`, `pages` (where-used) |
| link-page result | an operation: `created` holds the page made, `unchanged` the page that already held the pair |
| edge | `type` (`holds`, `addressed-by` or `provided-by`), `from`, `to`, `narratives` |
| row | `narrative`, `file`, `line`, `note` |
| refusal | `subject`, `why`, `fix`, `rule`, `problems` |
| fix | `kind`, `head`, `sequence`, `options`, `notes` |
| option | `kind`, `text`, `command`, `edits` |
| command | `argv`, `repl`, `author_slot` |
| edit | `action`, `file`, `field`, `value`, `author_slot`, `line`, `column`, `find`, `replace`, `to` |

## View fields

| Object | Fields |
|---|---|
| view | `narratives` (`candidates` on request), `edge_type`, `from_layer`, `to_layer`, `rows`, `nodes`, `edges`, `node`, `direction`, `up`, `down`, `node_type`, `node_status`, `adjacent`, `pairs`, `contributors`, `unattributed`, `excluded`, `filter`, `left_out` |
| node | `name`, `type`, `status` |
| view edge | the edge fields and `status` |
| view narrative (`evidence`) | `name`, `status`, `tells_edge`, `paragraphs` (`line`, `paragraph`, `sentences`: `text`, `start`, `end`, offsets in `paragraph`) |
| view edge (`evidence`) | the view edge fields and `tellings` (`narrative`, `note`) |
| view pair (`review`) | `type`, `pages` (node fields, `link_texts`), `shared` (the count of shared adjacent nodes), `shared_adjacent` (node fields), `twin_rows` |
| view node and edge (`recurrence`) | the node or edge fields and `narrative_count`, `stakeholder_count`, `narrative_singleton`, `stakeholder_singleton` (a count of zero or one is a singleton) |
| view contributor (`attribution`) | `name`, `title`, `status`, `narratives` (the names of the narratives that name it) |

**Version 2 to 3.** New `view` operations: `evidence`, `review`.

Filtered views (page contracts 4) add `filter` and `left_out`.

A narrowed `review` adds `node_type`, `node`.

`attribution` is a view of the knowledge graph, not the layered graph. Where the mode is `disallowed` it is a refusal, not an empty list.

## The word `kind`

Four things carry the key `kind`, each stated once here.

| Meaning | Lives in | Values |
|---|---|---|
| A narrative's kind | the `kind` field of a narrative page; a filter and nothing else | `scenario`, `architecture` |
| A result's kind | every document (a refusal, even by `check` or `status`, is `operation` with `ok` false) | `check`, `status`, `operation`, `view` (its name is the `operation`: `fingerprint`, `edges`, `layered`, `trace`, `evidence`, `review`, `recurrence`, `attribution`), `guide`, `stage` |
| A fix's kind | a fix and each of its options (Fixes) | `exact`, `options`, `slot`, `advisory`, `manual` |
| A predicate's kind | a move of `contracts/lifecycle.md` | `person`, `detect` |

## Fixes

A fix's `kind` is the catalogue rule's kind (exact, options, slot, advisory, manual); each option has its own kind
and a `text`. `options` are alternatives unless `sequence` is true: steps in order. An option applies `edits`, then `command`.

- `exact` carries a `command`, `edits` or both; `advisory` and `manual` carry neither.
- `slot` has an `author_slot` on an edit or on its `command`: the placeholder to replace, never written. Or it
  chooses among exact values (no `author_slot`). An option
  may only add (a suggestion you confirm) without clearing the problem on its own; read its `text`.

Edits are computed from the file as checked. A `set-field` carries the whole new value, so two fixes for one field do
not compose: apply one, then re-check. An edit has one `action`: `set-field`, `delete-field`, `replace-text`,
`delete-line`, `rename-file` or `delete-file`. For `replace-text`, `find` is the literal text as written in the file at
that line. Without `column`, `find` is replaced everywhere on `line`; with it, only the occurrence at that column.
