# Trade studies of WP2 (index)

Four physical choices of the base are hard to undo, and each is made by a recorded trade study over stable, available tools, with reuse as is among the alternatives (mission R-12). The questions: **TS-1** the conformance engine; **TS-2** the canonical store; **TS-3** the serialization; **TS-4** where process state lives. TS-2 and TS-4 are one study with two stages, and that study is **mission D-6** (the storage trade-off record). Every study is a recommendation to the ACE, not a decision: until the ACE records a decision in `work-packages/WP2-decisions.md`, each has the status "pending the ACE's decision". The ACE's merge into `dev` after that decision updates the status here.

Run from the repository root. Every script uses the standard library only and exits non-zero on failure; `--check` compares the tables of the study with the script's output.

## The studies

- `ts1-conformance-engine.md` (TS-1), script `ts1_scoring.py`. Status: pending the ACE's decision. Recommended: C, pySHACL for every rule that is a shape plus one declared rule form that names tier, threshold and waivability, applied by the base's runner. Losing: A pySHACL as is (0.10 behind; the engine of C), B SCAT's rule catalogue as is, D rudof, E Apache Jena SHACL. Revisit if: the port of SCAT's 31 rules shows that all but two are shapes (A), pySHACL has no release for 12 months or the port fails the oracle (C), scat-tools publishes a tagged release under an OSI licence with its rules as data (B), pyrudof imports on a clean checkout and equals the oracle (D), or the base adds a JVM for another reason (E).
- `ts2-ts4-canonical-store-and-process-state.md` (TS-2 and TS-4, **mission D-6**), script `ts2_ts4_scoring.py`. Status: pending the ACE's decision. Recommended: TS-2 B deterministic Turtle per scope; TS-4 R records in the store. Losing: TS-2 A Markdown vault with derived graph, C quad store, D event log, E event files in git; TS-4 P separate file, Q fields in the record, S version-control history. Revisit if: the largest ANT case loads in more than 5 seconds in CI or ant-rdf has no commit for 6 months (B); the weight of traceability passes 0.21 (E); the weight of fit to SCAT passes 0.31 or scat-tools publishes a release with a licence (A); two clones moving a stage produce a fork a check cannot detect (R); the weight of D5 passes 0.31 (P); pyoxigraph releases 1.0 or the ACE accepts a committed N-Quads dump as the reviewable form (TS-2 C); a pairing declares a rule that reads past events, or the ACE rules every write must be an event (TS-2 D); the ACE amends OD-8 to allow status in the record, or a SCAT regression test fails only when status is read apart from the record (TS-4 Q); the base holds only X_P and no store, or git's signing is withdrawn from the hosting (TS-4 S).
- `ts3-serialization.md` (TS-3), script `ts3_scoring.py`. Status: pending the ACE's decision. Recommended: A frontmatter with Markdown tables, with E (authoring surface plus canonical exchange form) offered beside it; the joint study finds A costly beside the recommended store (a converter) and incompatible on the strict reading. Losing: B deterministic Turtle, C JSON-LD 1.1, D canonical N-Quads. Revisit if: ANT needs n-ary record kinds the page conventions cannot carry or scat-tools gains no licence file when the base depends on its reader (A); TS-2 selects Turtle per scope (B); the adapter is built and its round trip on SCAT's regression vault is byte-stable (E). Also: a pairing needs a web or JSON-only consumer of the records, or rdflib's JSON-LD output stays the same over five hash seeds (C); the joint study keeps an exchange form separate from the authoring surface and rejects an adapter, or PyLD 4.0.0 is released and breaks the N-Quads interface the spike used (D).
- `joint-consistency.md` (the joint view of TS-1 to TS-4), script `joint_scoring.py`. Status: pending the ACE's decision. Finding: the individually recommended set is jointly feasible but costly (TS-2 B with TS-3 A needs a converter, TS-3 A with TS-4 R needs n-ary conventions) and incompatible on the strict reading that pages stay the canonical hand-written form; the clean reading is TS-1 C, TS-2 B, TS-3 B, TS-4 R, and the ACE decides TS-2 with TS-3 together. Revisit if a study's leading alternative changes (the table "What changes if a study's leading option changes" gives the cost of each).

## Run commands

| What | Command |
|---|---|
| TS-1 tables equal the script | `uv run python docs/trade-studies/ts1_scoring.py --check` |
| TS-2 and TS-4 tables equal the script | `uv run python docs/trade-studies/ts2_ts4_scoring.py --check` |
| TS-3 tables equal the script | `uv run python docs/trade-studies/ts3_scoring.py --check` |
| Joint tables equal the script, and the verdict agrees with the matrix | `uv run python docs/trade-studies/joint_scoring.py --check` |
| Print a script's tables (no argument), or write them into its document (`--write`) | `uv run python docs/trade-studies/joint_scoring.py` |
| Check the structure, ids, sources, recommendations, index and joint view of every study | `uv run python docs/trade-studies/check_studies.py --root docs/trade-studies --require-joint` |

## Other files

- `tradelib.py`: the shared scoring library (validation, weight sweep, random draws, tables). Tested by `uv run python docs/trade-studies/fixtures/test_tradelib.py`.
- `check_studies.py`: the checker (R-1 to R-9, R-11 to R-14). Its defective fixtures: `uv run python docs/trade-studies/fixtures/run_fixtures.py`.
- `fixtures/` and `spikes/`: the checker's fixtures, and the studies' measurement spikes, each with its run command in the study that quotes it.
