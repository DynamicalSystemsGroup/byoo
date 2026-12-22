# ANT's words in the vocabulary check

Mission R-1: the base, `src/byoo/`, names no SCAT word, no ANT word and no word of the agentic process.
`scripts/check_vocabulary.py` scans for them. WP6 R-13 changes where ANT's words come from: they are read from
ANT's entry (`packages/ant-entry`), and the hand-seeded `scripts/ant_terms.txt` is retired.

## Where the terms come from

The script imports `ant_entry.domain` and `ant_entry.process` and reads, by name: the entry's record types, its
fields, its edge types, the members of its value sets (a role a characterization assigns, a status, a
durability), its process roles, its actions, the attachments of its actions and its tiers. Each name becomes
words (`hasMoment`, `has-moment` and `has_moment` are `has moment`), is scanned as a whole word in every text file
of the base, and is reported with its source (`ANT record type`, `ANT role`...). The plurals of the record types
and the roles (`actants`, `ethnographers`) are terms too. The two names of ant-rdf itself (`ant-rdf`, `ant_rdf`)
are listed in the script, as SCAT's pairing names are, because no entry declares them. An optional
`--ant-terms FILE` adds words for a one-off scan; by default there is none.

The script is a script, not the base: it reads the entry and the base never imports it. `check_vocabulary.py
--imports` flags an import of `ant_entry`, as it flags one of `scat_tools`. If the entry is not importable the
script stops with a message (`uv run --all-packages`).

Ordinary English words among the entry's names (`practice`, `perspective`, `translation`, `ingest`, with their
plurals) are scanned in code only (string values and declared names), as the script's `ORDINARY` list says. The
words the retired file listed that no entry declares (a `facilitator`, an `invariance`, the British spelling
`characterisation`, the states of an ingest batch such as `proposed` and `lapsed`) are no longer scanned: the
entry is the authority, and a word it does not declare is not ANT's in the base's sense.

## The collisions

Words the entry declares, or ant-rdf has, that the base also uses, with the ruling. The list is
`ANT_COLLISIONS` in `scripts/check_vocabulary.py`; `tests/test_check_vocabulary.py` pins it equal to this table
and checks that each `declared` word is a name of the entry and a word the real base uses (so the list stays as
short as it can be). A `declared` word is not scanned. A `not carried` word is no term of the entry, so nothing
is excluded for it; it is listed so that its ruling is on record.

| Word | Kind | Ruling |
|---|---|---|
| `label` | declared | A field of ANT's record types, and the domain loader's own generic field (DC-2, `FieldDecl`, `RecordTypeDecl.label`). The base's word; free. |
| `description` | declared | As `label`: ANT's field and the loader's own (`RecordTypeDecl.description`). Free. |
| `source` | declared | A field of ANT's record types, and the base's word for where a status read came from (`StatusRead.source`). Free. |
| `opposes` | declared | An edge type of ANT's, and the base's own attribute of an edge type declaration (`EdgeTypeDecl.opposes`, DC-6). Free. |
| `query` | declared | An action of ANT's (a reading), and the base's ordinary verb for reading the ledger and the graph. Free. |
| `verify` | declared | As `query`: ANT's reading action and the store's own check (`store.verify`). Free. |
| `compile` | declared | As `query`: ANT's reading action; Python's `re.compile` is in the base. Free. |
| `justification` | declared | An attachment of ANT's `waive` action, and the waiver contract's own field (PC-29, the ledger's waiver kind). The base's word; free. |
| `expiry` | declared | As `justification`: the waiver's optional expiry (PC-29, `expires`). Free. |
| `waive` | declared | ANT's action, and the waiver mechanism's own action name in the base (`byoo.tiers.waiver.ACTION`, PC-29). Free. |
| `remove record` | declared | ANT's action `remove_record`, and the step state's own single write that removes a record (`State.remove_record`). Free. |
| `scope` | not carried | ant-rdf's `ant:Scope` is not carried (default 7 of WP6; a stub act artefact), so no ANT term is "scope". The base's word (DC-7, the records store's "scope root") stays free. If a later entry carries `ant:Scope`, it is renamed on entry, not forbidden in the base. |

## Changed tests

One existing test changes, as a change of data source forced by R-13 (the file it read is deleted). The PM
approved it; no other assertion of an existing test changes.

| Test | Old line | New line | Reason |
|---|---|---|---|
| `tests/test_check_vocabulary.py`, `test_the_ant_terms_come_from_the_listed_file`, renamed `test_the_ant_terms_come_from_the_entry` | `terms = mod.ant_terms(ROOT / "scripts" / "ant_terms.txt")` | `terms = mod.ant_terms()` | `ant_terms()` reads the entry, so there is no file to name. The assertions are unchanged: `ethnographer` and `actant` are terms and no term starts with `#`. `test_a_missing_term_file_is_an_error_not_a_pass` is unchanged: `--ant-terms` remains, as an optional extra file. |

## Checks

`uv run python scripts/check_vocabulary.py`; `uv run pytest tests/test_check_vocabulary.py`.
