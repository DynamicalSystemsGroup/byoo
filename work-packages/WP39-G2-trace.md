# WP39-G2 trace: the identity wording, option A

Source: `work-packages/MISSION-3-decisions.md`, row of Fri 01 Jan 2027, 18:14 (option A), aligning four glossary entries with C-P5.2 and R-10. Written Fri 01 Jan 2027, 18:19 EST.

## What changed

| Entry | File | Change |
|---|---|---|
| *role* | `docs/vocabulary/glossary.md` | The two identity sentences become the row's text, word for word |
| *identity* | `docs/vocabulary/glossary.md` | The opening sentence becomes the row's text; the rest stays |
| *slot* | `docs/vocabulary/glossary.md` | "the roles (with players' identity)" becomes "the roles (mapping what an identity authority vouches for onto roles)"; the list's article "the" is kept |
| *integration* | `docs/vocabulary/glossary.md` | The clause after "the tools participants already use" becomes the row's ending; the opening and the two closing sentences (verification; who does it) stay |

## What quoted the old wording

| File | Change |
|---|---|
| `docs/vocabulary/crosswalk/crosswalk.ttl`, `byoo:identity` | Its definition opened "What a game holds of who a player is"; now opens with the new *identity* sentence, and keeps the ontology clause |
| `docs/vocabulary/crosswalk/crosswalk.ttl`, `byoo:integration` | "where the roles slot leaves it empty, identity" becomes "the identity authority participants already trust" |
| `docs/vocabulary/crosswalk/crosswalk.ttl`, *level of assurance* note (and the generated `crosswalk.md`) | "A scale on which the identity a byoo game holds can sit anywhere." becomes "byoo keeps no identity: the assurance is the identity authority's, about what it vouches for." (PM15's fix, Fri 01 Jan 2027, 18:20 EST) |
| `notes/mission-3/documentation-scope.md`, lines 75, 168, 233, 240 | The planned how-to "How to add roles and players' identity" becomes "How to add roles and connect an identity authority" (the ACE's ruling, relayed by PM15, Fri 01 Jan 2027, 18:21 EST) |

Left as they are, as records of their time: `notes/mission-3/research/slots.md:81` (describes the glossary and R-10 as they stood; research is untouched under R-7), `notes/mission-3/design/mission-amendment.md:41` (quotes R-10's old text as "Today"), `notes/mission-2/game-variants.md:13` (Mission 2 record). No test quoted the old wording.

## Checks

- `uv run --frozen pytest -q -p no:cacheprovider tests/scripts/test_glossary_rulings.py tests/scripts/test_vocabulary_renames.py tests/logical/test_logical_requirements_glossary.py`: 164 passed.
- `uv run --frozen python docs/vocabulary/crosswalk/build.py --check`: clean (the generated table carries no byoo definitions).
- `uv run --frozen ruff format --check docs/vocabulary/glossary.md work-packages/WP39-G2-trace.md`: already formatted. Ruff does not read Turtle, so the `.ttl` file is checked by the crosswalk build instead.
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word (13 terms, 43 allowed hits).
- `uv run --frozen pytest -q -p no:cacheprovider tests/scripts/test_no_local_paths.py`, after `git add`: 2 passed.
