# Glossary text from the 29 Dec rulings (draft for the chief engineer)

The fixed base of WP23's glossary-text unit: the ACE's draft with his 30 Dec corrections (assessment, resolution, binding, the section 9 rows for `step`, `Measurement` and `fitting`; recorded in `WP23-decisions.md`). A departure from it is listed in the unit's report.

## New entries

| Word | Everyday sense | byoo's sense | Gap | Section |
|---|---|---|---|---|
| **resolution** | a decision; how sharp an image is | The game's handling of one move or assessment, from the request through the machinery's checks in order to its result and any actuation. Each is resolved once; the resolution index counts them | defined | 3 |
| **realisation** | making something real; in probability, one sample path of a random process | One run of play as the sequence of moves and assessments and their resolutions, in order. The ledger is its record | narrower | 3 |
| **assessment** | judging the value or quality of something | The game's own act of computing its metrics from the state of play, including what observations have brought in from the world, and recording them with the resolution index. It is computation inside the game: it takes no reading and makes no actuation | narrower | 5 |
| **binding** | a tie that holds things together | What fills a game's slots and hookups for one rig, supplied together when the rig is assembled. The game is the same whatever binding fills it | narrower | 6 |
| **rig** | equipment assembled for a purpose | A game version with its binding, deployed or not. A test plays a rig against a stand-in for the world; a deployment is a rig on the custodian's facilities, connected to its fieldsite | narrower | 6 |
| **adapter** | a part that joins two things that do not fit | Code that joins the game to something outside it without changing the game: the adapter through which players and the custodian make their calls (named in section 9), and the adapters that make an outside system serve as hookups | narrower | 4 |
| **plugin** | an add-on that extends a host | An adapter bound into a slot: it plugs into the slot's declared contract without changing the game | narrower | 4 |

## Rows that change

| Where | Now | Becomes |
|---|---|---|
| *outcome* | "measurement pulls them back into the game" | "assessment pulls them back into the game" |
| *ledger* | "The record of the trajectory of play" | "The record of the realisation" |
| *memoryless* | "none is reduced to a record of its trajectory" | "none is reduced to a record of its realisation" |
| *deployment* | "A game version running on the custodian's facilities, connected to its fieldsite" | "A rig running on the custodian's facilities, connected to its fieldsite" |
| Section 9, `instance` | "deployment" | "rig; a deployment where it runs on the facilities at its fieldsite" |
| Section 9, `tier, waiver` | first cell "tier, waiver"; right cell "none: a guard's strength (MUST, SHOULD) and a warning" | first cell "tier (for a guard's strength), waiver"; right cell unchanged. *tier* stays the specification's own label |
| Section 9, `step` | "resolving a move" | "a resolution; resolving a move" (right cell only) |
| Section 9, `Measurement` (the code name) | (no row) | "`Assessment`": the game's act of computing its metrics (the rename follows the chief engineer's approval) |
| Section 9, `fitting` (the code name) | (no row) | "plugin where it fills a slot, adapter where it serves a hookup" (the rename follows the approval) |
| Section 8, measurement | (unchanged) | "measurement, for a sensor's output" stays avoided; the game's act is *assessment* |

## Still open (not ruled)

- The eight words that need no entry (`fault`, `certainty`, `mcp`, `analysis`, `mode`, `emulated`, `questions`, `case_state`).
- CI/CD and CA/CP: no entry, and the mission never spells out CA/CP (WP22's discovery).
