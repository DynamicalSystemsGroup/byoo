# The agentic process entry

`packages/agentic-entry` (`byoo-agentic`, imported as `agentic_entry`) is byoo's own practice as a process
ontology: agents do the work and decide under a person's mandate, each landed change and each decision carrying a
justification and a log entry, and a person attests where the practice has a signature. It is a process entry
only. It is operated paired with a domain ontology; the pairing gives the record types it writes
(`ontology(written=...)`) and its name map.

## When and why to use it

Its four when-and-why attributes (PC-33) are `agentic_entry.process.ATTRIBUTES`, each citing the declarations that
make it true; assembly checks the citations (RR-80, RR-81). In short: use it when agents propose and land most
changes and a person signs only the acceptance; when every change must say why it was made and what was done;
and when an accepted record is to be fixed forward rather than edited. Use the heavy process when a person
reviews each change before it lands, and the light one when only a batch is confirmed.

## What it declares

| | |
|---|---|
| Roles | `chief-engineer` (person), `ace` and `pm` (machines) |
| Changing a record | `add_entry`, `revise_entry`, `retire_entry`: any role, each carrying `justification` and `log-entry`, which land in the process record; each may be trialled first |
| Deciding | `approve` (a decision under the mandate) and `waive` (a `gap` finding, with an optional `expiry`): each carries `justification` and `log-entry` and appends to the process record only; the `pm` may take neither |
| Signing | `accept`, the one status change (`draft` to `accepted`), decided by the `chief-engineer` and carrying `acceptance`, the one attestation |
| Statuses | `draft` (initial) and `accepted`; nothing waits on a status (UC-8), and the one gate is declared: `revise_entry` and `retire_entry` are refused at `accepted` |
| Tiers | `block` (refuses, not waivable), `gap` (waivable by `waive`), `observation` (advises) |
| Stages | none |

The vocabulary check reads its words from the entry (`vocabulary.md`); whether its locks differ per action is
`m1.md`. The tests are `tests/agentic/`.
