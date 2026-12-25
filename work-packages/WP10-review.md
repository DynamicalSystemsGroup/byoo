# WP10: Review report (research spikes RS1 to RS7)

| | |
|---|---|
| **Scope of work** | `work-packages/WP10-scope-of-work.md` |
| **Scope approval verified** | `work-packages/WP10-decisions.md`: the ACE's approval, Fri 25 Dec 2026, 13:53, of the scope as at db38d3ae; `git diff db38d3ae HEAD -- work-packages/WP10-scope-of-work.md` is empty, so the scope reviewed is the scope approved |
| **Work reviewed** | `dev`, 5492bb8e..392fe954; the merges 20d9edc7 (RS4), ca0a507b (RS2), f830c5ea (RS3), 36f125a4 (RS5), 7d202d32 (RS7), 22e2ef81 (RS1), 3276416e (RS6) |
| **Supervisor (accepts)** | The ACE, under the chief engineer's mandate (`mzargham` accountable) |
| **Acceptance record** | The ACE's acceptance, quoted with its time in `work-packages/WP10-decisions.md` |
| **Reviewed** | Fri 25 Dec 2026, 14:10 (New York), by a fresh acceptance reviewer; review only, nothing repaired |

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| RS1 | met | `notes/mission-2/research/RS1-flexo-sysml.md`, 123 lines. Covers reading, writing and versioning from Python (Layer 1 and the OMG API) and what an outside change looks like (findings 14 to 17) |
| RS2 | met | `RS2-sqlite-mongodb.md`, 77 lines. Covers access, change detection, the dependency cost of each (findings 1, 2) and what a store interface must cover (finding 12) |
| RS3 | met | `RS3-oracle-interfaces.md`, 67 lines. Covers pipeline conventions, type checks and tradespace's conditioning map (findings 1 to 9) |
| RS4 | met | `RS4-event-logs.md`, 122 lines. Covers structured events, JSON Lines, columnar and table formats, partitioning, compaction and retention |
| RS5 | met | `RS5-mcp-images.md`, 150 lines. Covers SDK patterns, one class per process (finding 10) and the image with a local build (findings 11 to 13) |
| RS6 | met | `RS6-mission-twin.md`, 75 lines. Covers byoo as the SOP part of a twin: four seams, the contracts that would have to hold, and what is thin |
| RS7 | met | `RS7-rbac-authority.md`, 123 lines. Covers all six sub-questions: NIST core (1, 2), MCP authorization (3, 4), OIDC/SCIM (5, 6), libraries (7), the first mission's bindings (8), and stdio and command-line credentials (9) |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-A | met | Each record was read against its row (above). Every record has `## Findings`, `## Where sources disagree or are thin`, `## What byoo takes, what it leaves`, `## Feeds` and `## Sources`, and carries the question verbatim from the scope's table. RS6 also has a section on contracts. The sources come last, as default 2 and the common brief specify |
| R-B | met, with gaps G-4 to G-7 | Citations followed, at least three load-bearing ones per record (below). Every claim checked holds except the four minor items listed. The inferences that rest on no source are labelled as inferences in the records (RS1 8, RS4 5, 9 and 12, RS5 10) |
| R-C | met | `grep '^## What byoo takes, what it leaves'` and `grep '^## Feeds'` give 1 in each file. The Feeds name G items (RS1 G1, G3, G7; RS2 G3; RS3 G4; RS4 G5, G6; RS5 G1, G6, G9; RS6 G1 to G6, G9; RS7 G9) and D-2 and D-4 in every file. The scope's stated feeds are all present (RS1 and RS2 G3/R-6; RS3 G4/R-7; RS4 G5/R-9; RS5 G1, G6, R-2; RS6 G1, G3, G5; RS7 G9/R-16) |
| R-D | met | `git log --name-only 5492bb8e..HEAD -- src packages tests pyproject.toml uv.lock` shows two commits only: 4cdb07b4 (`tests/close/test_d8_close_lists.py`) and 12d3ee79 (`tests/README.md`). Both are the ACE's and not WP10's. Each WP10 merge's diff against its first parent touches only its own record (`git diff --stat <merge>^1 <merge>`: one file each). No WP10 commit touched those paths, and no dependency list changed |
| R-E | met on the reviewer's read; the name search is not checkable here (G-1) | RS6 names no repository, system or person. `grep -i 'github\|repo\|dsg-\|/Users'` finds none. Its source 1 reads "DSG's mission-twin work (private; read for understanding, abstracted)", which matches the required form. Nothing in it reads as borrowed wording. See the judgement below |
| R-F | not checkable from the repository (G-2) | The unit reports are in the PM's sessions, not in the repository. Indirect evidence: no record cites `dsg-ant-private`. RS1 and RS3 cite their reference clones by path and say they read them by file reads (RS3: "read through local clones, by file reads"). The board records RS6's private addendum as kept in the PM's scratchpad only (board, 25 Dec) |
| R-G | met | `wc -l`: 123, 77, 67, 122, 150, 75 and 123 lines, all within default 2's range of 60 to 150. RS5 is at the bound |

### R-B: citations followed

| Record | Checked (source; result) |
|---|---|
| RS1 | [10] flexo-mms-sysmlv2 README (`develop`): validation off/warn/reject; serialised per branch in one instance; bypassing writers and other instances not covered. Holds. `gh api`: pushed 2026-11-11, default branch `develop`. Holds. [4] `Conditions.kt` (public): 412 if `If-Match` was given, else 404; ETag-precondition failure gives 412. Holds. [11] PyPI flexo-sysml 0.2.0 (2026-05-05, the only release, Apache-2.0) holds, though the record omits `typing-extensions` from its dependencies. sysml2kit 0.5.0 (2026-12-18, Alpha, seven releases with six on 21 Aug) holds. [8] SysML-v2-Release: adopted 30 June 2025, editorial update March 2026. Holds. [12] SST client LGPL/GPL, OpenAPI-generated, last commit 2021-10-14 (`gh api`). Holds. [7] rdflib in `packages/*/pyproject.toml` holds; **pyshacl is not there** (G-4) |
| RS2 | [2] `PRAGMA data_version`: changes on others' commits, not on its own; compare within one connection only. Holds. [3] PyMongo 4.20.3, Apache-2.0, `>=3.11`, sole required dependency `dnspython>=2.7`. Holds. [7] WAL: same host, not over a network filesystem, one writer at a time. Holds. [13] single-document atomicity, expected-value filter, distributed transactions. Holds. [11] change streams on replica sets and sharded clusters; resume needs oplog history; majority-committed changes only. Holds. [12] `src/byoo/records/store.py`: `_write` uses `os.replace`, and `check_since` reports `removed`/`changed`. Holds |
| RS3 | [8] tradespace `preconditioning.py` at 7609ee46 (public): every listed behaviour holds. Nit: the record writes `scale_j` where the source has `log_scale_j`. [6] `oracle.py`: runtime-checkable Protocol with three name tuples, `__call__`, `evaluate`, `evaluate_rows`, `EVIDENCE_KINDS`; the Protocol carries no kind. Holds. [3] typing: presence only, signatures ignored; the deprecation is in 3.15 with removal in 3.20. Holds. [10] `cross_validate` `error_score` (nan default, `'raise'`, numeric with `FitFailedWarning`, 1.10.0). Holds |
| RS4 | [2] CloudEvents required and optional attributes, `source`+`id` uniqueness, extensions with no defined meaning. Holds. [5] Parquet footer "written after the data to allow for single pass writing"; the page says nothing about appends, as the record says. Holds. [7] Delta: VACUUM after a retention period (default 7 days), `appendOnly` active only with `delta.appendOnly=true`, partition values in the log, directories a convention, checkpoints. Holds. [10] RFC 6962: consistency proof bounded by ceil(log2(n))+1, detection rather than prevention, signed tree heads. Holds |
| RS5 | [4] tools: "MUST NOT vary per-connection or as a side effect", MAY vary by authorization, deterministic order SHOULD, "a handle is a name, not a capability", the two error channels, the `structuredContent` text mirror. Holds. [6] stdio SHOULD NOT follow authorization and takes credentials from the environment. Holds. [7] mcp latest 2.4.1, not a pre-release, `>=3.11`, MIT; 1.30.0 on 2026-09-07. Holds. [21] v1.x `SUPPORTED_PROTOCOL_VERSIONS` holds (the last entry comes through `LATEST_PROTOCOL_VERSION`, not read). [11] `sdk.py` 781 lines, `mcp/` 3,099 lines in ten modules, `oidc.py` 469, `validate_input=False`, "touches one file". Holds. [15] `deploy/Containerfile`: base, uv 0.9.18, uid 10001, `EXPOSE 8000`, `HEALTHCHECK`, exec-form `ENTRYPOINT`, digest-pin comment. Holds. `mcp>=1.30,<2` in `packages/byoo-surface/pyproject.toml`. Holds |
| RS6 | [3] the prior-art entry: admissible actions, actors within a scope of authority a human grants, state derived from evidence, sources keeping authority, "possibly its SOP part"; leaves the engine, the runtime and the authorisation regime. Logs are kept outside in the concept table. Holds. [4] coupling hypothesis: separation of duty is future scope (line 34) and the envelope is case, time, actor, content hash and schema version (line 30). Holds. [2] `MISSION-2.md` G2 (MUST refused, SHOULD warns), G5 and G9. Holds, but "already ... with every failed check reported" is not in G2 (G-6). Findings 1 to 3 rest partly on [1], which no outside reader can check (G-7) |
| RS7 | [3] MCP authorization (draft): optional; stdio SHOULD NOT; RFC 9728 MUST; audience MUST; 401 MUST; 403 in the error table; `insufficient_scope` SHOULD; example protocol version 2026-07-28; no roles or groups. Holds. [5] RFC 9068: seven required claims, `typ`, rejects `alg: none`, `groups`/`roles`/`entitlements` SHOULD, no vocabulary. Holds. [4] OIDC `sub`: locally unique, never reassigned, case-sensitive, at most 255 ASCII; unknown claims ignored. Holds. [16] the NIST draft (read here; Ferraiolo, Sandhu, Gavrila, Kuhn, Chandramouli, 18 Dec 2000): Definition 1 gives USERS, ROLES, OPS, OBS, UA, PA and SESSIONS. Holds; provenance noted in G-5. [7] casbin 1.43.0, `simpleeval`, `requires_python>=3.3`. Holds. [13] `oidc.py` line 29, "Roles never come from the token: the binding gives them". Holds. [14][15] `BYOO_SURFACE_ACTOR`, `BYOO_ACTOR`, `getpass.getuser()`, "nothing stops a local user typing another's name". Holds |

### R-E: RS6 against the prior-art entry

The record keeps to the domain and works mostly in Mission 2's own terms. Its claims about the twin (findings 1 to 3 and the "other side" column of the seam table) restate the prior-art entry: admissible actions, authority a human grants, state derived from records, sources keeping authority, and the engine, runtime and authorisation regime left out. They add two domain-level details: "a unit's command and operators across sectors", and an Evidence seam that is drawn from the concept table's "logs kept outside". The rest (findings 4 to 10, the contracts, the takes and leaves) is reasoning from `MISSION-2.md` and the coupling hypothesis. It names no system, repository, person or interface of the private work. Judgement: it stays at the domain level of the entry, slightly more detailed than it, with nothing that identifies the private source.

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-A to R-G met for all seven records | met, except R-E's name search and R-F, which are not checkable by this reviewer (G-1, G-2) | Tables above |
| Each reviewed fresh, its findings fixed forward | met on the record of the commits | The merge messages state "reviewed PASS with fixes, delta-checked" (RS1 to RS5, RS7) and "rewritten after a confidentiality FAIL; re-reviewed PASS; delta-checked" (RS6). The fix commits are in the range (c42ea779, ab9f3386, 2782b93a, ddc3dd45, 626015f5, 0490ce7e, 716edb0c, 75084fc1). The reviewers' reports themselves are not in the repository |
| The ACE has what it needs for the D-1 index | met | Seven records of one shape, each with takes, leaves and Feeds lines that map to G, R and D items |

## Outside the scope

- **Out-of-scope changes:** none by WP10. The other changes in 5492bb8e..HEAD belong to other work: WP8's review and records, the ACE's test fix and test guide (4cdb07b4, 12d3ee79), `glossary.yaml` (12d3ee79), WP11's `spdg-check.md`, WP12's `catalogue/_form.md`, INDEX, board and driver-log. The WP10 briefs (31e3f7e9, 4cfe04c3, 7bb9dfc9) are the PM's board, which the blast radius places outside the deliverables.
- **Non-goals touched:** none. No D-1 index file exists under `notes/mission-2/research/`. No code, prototype or dependency is committed, and no record decides a tool. The leanings are noted in G-8.

## Observations (not counted as failures)

- **G-3.** The board (State at 25 Dec 14:01) records that RS6's first version failed its confidentiality review and that its remote branch was deleted. Brief commit 7bb9dfc9 ("pushed only after its confidentiality review passes") shows that it had been pushed before review. The repository is public (`gh repo view`: PUBLIC). Deleting a branch on GitHub does not purge its commits, which stay reachable by SHA until GitHub collects them. This reviewer did not look for or open that version. Whether to ask GitHub to purge it is the ACE's call, and the push itself is an outward act. This sits outside the delivered state but bears on R-E's intent.
- **G-4.** RS1 finding 5 and source 7 say that the first mission checks RDF with "rdflib and pyshacl in `packages/`", citing two package `pyproject.toml` files. rdflib is in them; pyshacl is in the root `pyproject.toml` and `src/byoo/domain/conform.py`. This is a citation error, and the claim stands.
- **G-5.** RS7 finding 1 calls the NIST December 2000 draft [16] "the primary text read", while source 16 says it was "as reported by the reviewer, not opened by this unit". This reviewer read it, and finding 2's Definition 1 matches. One wording difference: the draft's components are Core, Hierarchical, Static SoD and Dynamic SoD, and "Constrained" is the later standard's name.
- **G-6.** RS6 finding 7 says that byoo "already refuses violations of MUST and MUST NOT with every failed check reported", citing G2. G2 is a goal, not present behaviour, and "every failed check reported" is not in `MISSION-2.md`. The clause stands on no cited source.
- **G-7.** RS6 findings 1 to 3 cite the private source [1], which no outside reader can check. The record says so ("Where sources disagree or are thin"), and the prior-art entry corroborates them except for "across sectors". This follows from the scope's design for RS6.
- **G-8.** Some phrasing leans toward choices reserved for trade studies. RS7 leaves "any library for core RBAC, since the check is a set lookup"; R-12's choice between direct implementation and a maintained library is D-2's or D-4's. RS1's takes describe the adapter as "can be a thin REST client". Both are framed as candidates, and RS7's Feeds hand the question to R-12, so the non-goal is not breached.
- **G-9.** Nits: RS3 finding 8 writes `scale_j` where the source has `log_scale_j`. RS1 source 11 omits flexo-sysml's `typing-extensions` dependency.

## Open decisions (for the ACE)

- **G-1.** R-E's name search could not be run here: the brief's names are kept outside the repository, which this reviewer may not open. Options: accept as is (the re-review PASS ran the search) / fix before acceptance (the ACE runs the search) / follow-up work package.
- **G-2.** R-F is not checkable from the repository: the unit reports are in the PM's sessions. Options: accept as is / fix before acceptance (the ACE confirms from the PM's reports) / follow-up work package.
- **G-3 to G-9** (observations that touch neither good enough nor a non-goal, put as one item): accept these as is, or pick any to act on.

## Gap dispositions

| Gap | Disposition (accept as is / fix before acceptance / follow-up work package) | Reason or follow-up |
|---|---|---|
| G-1 R-E name search not checkable here | checked by the ACE | the ACE searched RS6 for the brief's three names: 0 hits; the PM's phrase search: 0 hits |
| G-2 R-F not checkable from the repository | accept as is | the units' reports to the PM state what each opened; `dsg-ant-private`: none opened |
| G-3 RS6's failed first version pushed to the public remote | accept as is; raised with the chief engineer | recorded in `MISSION-2-decisions.md`; no record from private sources is pushed before its confidentiality review passes (7bb9dfc9); a purge request to GitHub is the chief engineer's act |
| G-4 RS1 pyshacl citation path | fixed before acceptance | source 7 cites the root `pyproject.toml` and `src/byoo/domain/conform.py` |
| G-5 RS7 source 16 provenance wording | fixed before acceptance | the draft's headings corrected (Constrained is the later standard's name); provenance states the reviews read it |
| G-6 RS6 finding 7 unsourced clause | fixed before acceptance | reworded to what Mission 2 specifies (G2, R-5) |
| G-7 RS6 claims on an uncheckable private source | accept as is | the record says so; R-E requires the source to stay unnamed |
| G-8 leanings toward tool choices | accept as is | worded as candidates for D-2 and D-4 |
| G-9 nits | fixed before acceptance | RS3 `log_scale_j`; RS1 lists `typing-extensions` |

## Recommendation

Recommend acceptance with the listed gaps noted, subject to the ACE's dispositions of G-1 and G-2. The deciding reasons:

- All seven records exist and answer their questions in the fixed shape.
- Every citation followed holds, apart from three minor items (G-4 to G-6).
- The base is untouched by WP10.
- RS6 is abstracted to the domain level.

None of the gaps undermines a claim a trade study would lean on. G-3 is the one item outside the delivered state that the ACE should weigh on its own.

Acceptance is the ACE's act, recorded as named above. This report does not accept the work.
