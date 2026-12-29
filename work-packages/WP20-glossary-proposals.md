# WP20: proposals for the approved glossary

This note puts five words, and eight words that need no entry, to the chief engineer. The approved glossary
(`notes/mission-2/glossary-draft.md`) is not edited here: he decides, at his review, which entries are added to it.
Each entry has the glossary's own form (the word, its everyday sense, byoo's sense and the gap), the word's aka and
overlaps, the evidence in plain words, and the choice to be made. The records' glossaries already define the words in
byoo's sense, so the choice is only whether the approved glossary says it too.

Counts are lines of the tree at the unit's head: the design records (the files the rename list marks `design`) and the
specification and its tests (`spec/`, `tests/`).

## 1. binding

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **binding** | a tie that holds things together; a language binding | How a game's slots are filled by a deployment: its hookups bound, whatever fills them, with the one call `bind`. One game with one binding is one deployment, and the game is the same whether real systems of record or an emulated world fill the slots. The binding of one slot is that slot's part of it (a **fitting**) | narrower |

aka: bind (the call that makes it), fitting (the binding of one slot).

overlaps: slot (what is filled), hookup (what the filling is), integration (the activity; a binding is its product), deployment (a game with its binding).

Evidence. The records use the word in four ways. The deployment's binding, the sense above, is the one the code names
(`Binding`, `bind`, `LoopBinding`): about 75 of the 140 lines of the design records that hit the word, and nearly all of
the 676 lines of the specification and its tests. The measure input bindings are a game's map from input names to
variables: about 37 lines, with their own term. The glossary's own binding of a term to a symbol is about 10 lines.
The rest are ordinary or outside uses (a ticket binding, a Rust binding). The approved glossary has no entry for the
word; its neighbours are *hookup* and the logical glossary's *fitting*. The functional glossary now defines the
deployment's sense and tells the other two apart, and the logical glossary's *fitting* and *simulator binding* (retired)
specialise it.

Choice. (a) Add the entry as above: the word is the code's own name for the whole of what a deployment supplies, and
the glossary has no other word for it. (b) Say it with no new word, as "a game with its hookups bound": longer, and the
code keeps `bind`. (c) Keep it in the records' glossaries only, leaving the approved glossary silent on a word the code
and the records use everywhere.

## 2. tier

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **tier** | a level in a stack | Who fixes a type or a map: abstract (the base, with what it builds over a game's declarations), concrete (a game, directly), or bound (a deployment, and every run-time value). Analysis alone has none. A variable has the tier of the set it ranges over | narrower |

aka: definition against usage (SysML v2).

overlaps: slot kind (a slot's tier follows its kind), game (concrete), deployment (bound).

Evidence. The word has two senses across the corpus, and the approved glossary has only the second. The records' sense
is the level of abstraction above: 489 lines in 17 design files, 251 lines in 38 files of the specification and its
tests, and a definition in the functional glossary. The approved glossary's section 9 says `tier` is a guard's strength
(MUST, SHOULD) and sends `waiver` to *warning*; that was the first mission's sense, and no record uses it now. Three other
uses are not byoo's and stay out of the entry: `scripts/check.sh`'s fast and full tiers, the first mission's SCAT tier,
and the component map's firm, likely and possible, which is now called `certainty`. Renaming the records' word would touch
489 lines, the board's `tier` column and the anchor of a heading (decided kept, D4).

Choice. (a) Add *tier* as above and narrow section 9's row to "tier, for a guard's strength", with `waiver` sent to
*warning* as before. (b) Give the records another word for the level (a rename of 489 design lines and the code).
(c) Leave both as they stand: the glossary then tells a reader that a word the records use throughout is retired.

## 3. measurement

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **measurement** | taking the size or amount of something | The game's own act of computing its metrics from the state of play and recording the values with the resolution index: the base's action `a_y`, and the last measurement `y`. It is never a sensor's output, which is a **reading** | narrower |

aka: measuring.

overlaps: reading (a sensor's output, which the act does not make), measure (the quantity computed), metric (a measure made comparable), observation (a reading taken into the state of play), outcome (what measurement pulls back into the game).

Evidence. Section 8 of the approved glossary avoids "measurement, for a sensor's output" and says *reading*. The records
use the word for another thing: the game's own act (240 lines in 27 design files; 203 lines in 45 files of the
specification and its tests; in the functional glossary, *measurement action*, *measurement index*, *measured metrics*
and *measured change*). The approved *outcome* entry already relies on it ("measurement pulls them back into the game").
So there is a gap: the glossary defines the sense it avoids and not the sense the records keep.

Choice. (a) Add the entry as above, so that section 8's row reads as a ban on the sensor sense only. (b) Rename the act
in the records (the functional glossary already names it *measurement action*): 240 design lines and the code. (c) Say
nothing, and leave the section 8 row to be read as a ban on the records' word.

## 4. adapter

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **adapter** | a plug that joins two things that do not fit | A part of byoo that joins the game to an outside without changing the game: the MCP and command-line adapter, through which players and the custodian make their calls, and the adapters to the systems of record, to oracles and to stores. An adapter bound to a slot is a **fitting** | narrower |

aka: surface (retired: the first mission's name for the MCP and command-line adapter).

overlaps: hookup (how a game reaches outside itself; the adapter is the part that reaches), slot (what an adapter is bound to), integration (the activity that binds one).

Evidence. Section 9 of the approved glossary renames `surface`, "for the MCP and command-line adapter", to a phrase and
gives no entry; the rename table's replacement `adapter` appears in 434 lines of 34 design files and 232 lines of 39
files of the specification and its tests. The logical glossary uses it undefined in *fitting*, *sensor* and *actuator*,
and the functional glossary has the word only inside three aka names. The logical glossary now defines it, and says how
it differs from those three.

Choice. (a) Add the entry as above. (b) Keep the phrase "the MCP and command-line adapter" and leave the shorter word
to the records. (c) Choose another word for the part (a rename of 434 design lines and the code).

## 5. resolution

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **resolution** | how sharp an image is; a decision or a settlement | One state update of the game: a move taken from the request to the actuation, through the base's blocks in order. The game resolves a move once, and the resolution index counts them | defined |

aka: resolve (the verb: the game resolves a move), step (retired: the first mission's name).

overlaps: move (what is resolved), result (how a move was resolved), stage (a named step a case moves through, which is not a resolution).

Evidence. The approved glossary uses the verb ("the game resolves a move") and section 9 renames `step` to "resolving a
move", with no entry for the noun that the rename table puts in its place. The noun is the most used word of the
design: 419 lines in 33 design files and 889 lines in 83 files of the specification and its tests, and five terms of
the functional glossary are built on it (*resolution map*, *resolution index*, *reduced resolution*, *resolution DAG*,
*cross-resolution wire*). The functional glossary now defines it, and the logical *execute declared resolution*
specialises it.

Choice. (a) Add the entry as above, with *step* retired in its favour. (b) Add the verb *resolve* only, and keep the
noun in the records' glossaries. (c) Say "one update of the state of play" in the records, which is longer and loses
the name that five terms use.

## 6. Words without an entry

Each word below is a replacement name of the rename table that no approved or records' glossary defines. For each, the
reason an entry is not needed is put to the chief engineer for his ruling. The first column lists the names (a word and
its forms in code) the row covers.

| Names | Why no entry is needed |
|---|---|
| `fault` | the approved glossary says a refusal "names a fault" in section 9's `finding` row, and a *result* is "refused"; the word is the ordinary English a refusal's message uses, and the term is *refusal* |
| `certainty`, `certainty_counted`, `certainties`, `counted_certainties` | the component map's own data word: how sure a module's replacement is (firm, likely, possible); a column and parameter of one analysis, not a term of the design |
| `mcp` | the name of the Model Context Protocol, which section 8's `protocol` row and the approved glossary's "MCP and command-line adapter" already use |
| `analysis` | ordinary English, the designer's analysis that section 8's `model` row names; the glossary's *potential game* entry says what the analysis reads |
| `mode` | kept for three outside or flag senses (a file's mode, the check tool's run mode, the flag that a binding has none); the approved glossary avoids only simulation mode and production mode, which no record uses |
| `emulated` | the adjective of the logical glossary's *emulated world*, the only place it is used as a name |
| `questions` | the plural of the approved *oracle* entry's own word ("a question in and an answer out"); a read is a query inside the game |
| `case_state` | the identifier for "the state of each case", which section 9's `tracking` row spells out; the code's name for what the *ledger* entry calls the state of each case |

## 7. Derived nouns

The derived-noun search of the closing unit looks for the nouns that name the retired optimisation or gaming senses.
One cell is known to hit it: `notes/mission-2/glossary-frame.md`, line 58, the cell
"goal / objective" of the senses-across-fields table, where *optimisation's objective* names the neighbouring
discipline's sense of the word. The file is history (the rename list's rule: `notes/mission-2/*.md` is not edited), the
cell reports what another field means and is the evidence for the glossary's *goal* entry, so it is kept.
