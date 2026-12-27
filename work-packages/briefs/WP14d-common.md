# WP14d: common brief for every unit

Read first: `work-packages/WP14d-scope-of-work.md` (the contract; its section "Functional amendment FA-1" is the only addition to the functional level), `AGENTS.md`, `notes/architecture-practice.md`, `notes/mission-2/functional/spec.md` (the functional architecture, especially 2, 4.1 to 4.10, 5, 6.5, 7.3), `notes/mission-2/functional/README.md`, and `spec/functional/` (the executable specification: `model.py`, `byoo.py`, `base.py`, `evaluate.py`, `examples/`). The decisions that carry his directions are `work-packages/WP14d-decisions.md`, `work-packages/WP14c-decisions.md` and `work-packages/MISSION-2-decisions.md`.

Rules, for every unit:

- **No invention.** The board is `spec/functional/` plus exactly FA-1's additions list. If something seems to need a block, wire, type or tier beyond that, stop, write it as a flagged item in your report, and do not add it.
- **Records** go in `notes/mission-2/logical/`; **code** in `spec/logical/` (package `logical`, run with `PYTHONPATH=spec`, as `functional` is; look at how `tests/functional/` imports it and mirror it); **tests** in `tests/logical/`. Test basenames are unique repository-wide (`tests/test_unique_test_basenames.py`): prefix them `test_logical_`.
- **Test first.** For code, show the new test failing (paste output) before the change and passing (paste output) after.
- Units are about 600 lines or fewer, one tight blast zone. Write only inside your blast zone. Do not commit, stage, amend, reset or stash: the PM commits. Other units run at the same time in the same checkout, in other files.
- Use the vocabulary of `notes/mission-2/functional/glossary.yaml` in its senses; a new term goes in your report for D-7. Formal documents synthesize; they do not quote the chief engineer. They may cite his rulings by time (`18:14`), as the scope does.
- Never run a command inside the read-only reference repositories (scat-tools, ant-rdf, gds-core, tradespace, knowledgecomplex, sysml-toolkit, glossary-complex, ADCS-lifecycle-demo); read their files only. Never name private or governed-* sources. No AI attribution anywhere.
- Before reporting run: `cd /Users/z/Documents/GitHub/byoo && uv run --frozen ruff format --check . && uv run --frozen ruff check .` (ruff also formats python blocks inside .md files), plus your unit's tests, and `uv run --frozen pytest -q tests/records tests/guide 2>&1 | tail -3` for records units. Keep the machine load low: run only your own tests, never the whole suite.
- Report: what you wrote (paths, line counts), every check's pasted output, everything flagged and not fixed. Defects you find in existing files are reported, not edited, unless they are in your blast zone.
