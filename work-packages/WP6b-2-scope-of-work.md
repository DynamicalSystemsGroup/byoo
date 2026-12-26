# WP6b-2 — Scope of work (lean): the agentic and glossary entries, the registry, the pairing and the finish line "set a process, maintain a data product"

| | |
|---|---|
| **Status** | APPROVED (the ACE, Wed 23 Dec 2026, 20:58, under the chief engineer's mandate; `WP6b-2-decisions.md`). Every unit is on `dev`; reviewed in `WP6b-2-review.md`. |
| **Replaces** | **The WP6b-2 half of `work-packages/WP6b-scope-of-work.md`** (goals G1 to G6 and G8, deliverables D-5 to D-8 and D-11, requirements R-16 to R-21, units B0 to B5), cut to the shortest path to use under the ACE's sizing rule of 23 Dec. That file is left as it is: it stays the record of the WP6b-1 half, and what it holds that this document does not carry is listed under Non-goals with a pointer. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP6b-2-scope-of-work.md`, drafted on the branch `scope-WP6b-2` from `dev` at `e0aee078` |
| **Approval record** | **Approved by the ACE** under the chief engineer's mandate, Wed 23 Dec 2026, 20:58, with defaults 1 to 9 as written and one amendment (B5 also writes `docs/guide/agentic.md`); quoted verbatim in `work-packages/WP6b-2-decisions.md`. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `WP6b-2-decisions.md`, on the ACE's own verification (a fresh-context review, `WP6b-2-review.md`) and on the chief engineer's own run of the finish line. He accepts by merging the milestone PR that carries WP6b-2. |
| **Precondition** | WP6b-1 accepted (review at `a59cd89d`; dispositions at `WP6b-1-decisions.md` 23 Dec 20:14; M3 PR #15). The accepted head is **the base reference**: `src/byoo/` has no diff from it across this package (mission R-5). |

**Numbering.** G, D, R and B ids are local to this document. "WP6b R-n" is the parent scope's requirement; "mission R-n" is `MISSION.md`'s. `UC-n` are WP6c's criteria (`docs/user-testing/criteria.md`), "protocol section 9" is WP6d's. `OD-A0-n` and `OD1` to `OD7` are the rulings in `WP6b-1-decisions.md` (22 Dec 02:29, 02:57, 02:58). Rulings that already bind this package are cited, not reopened: TS-B1 = C (an RDF catalogue, DCAT, read by rdflib), OD-A0-1 (a name map on the pairing), OD-A0-3 (pairings as a third list), OD-A0-4 (the published `shapes.ttl` is the oracle), OD3 (a), OD4 (b), OD5 (a).

## Purpose

The chief engineer (19:16, 21 Dec): "at the end of the day i need to actually use byoo to set processes, then operationalize them to produce and maintain useful data products". Today he can do that on SCAT (heavy) and ANT (light). The agentic process and the glossary domain, the worked use of UC-1, are not on `dev`, so the surface has no agentic instance (`docs/surface/worked.md`, `WP6f-review.md` GE-7) and the guide's agentic path is "coming".

**The problem this package solves:** give him the one pairing his worked use needs, the agentic process on the glossary knowledge complex, installable by name, and the registry that lists it with the other entries and says when and why to pick each. **The finish line** is one run he can make himself: in an empty folder, through the `byoo-surface` command line, he reads the entries' attributes and picks agentic and glossary with a stated reason, starts an instance, reads, trials and lands actions with justifications, is refused once, waives a finding, has a person attest a sign-off, exports the product, comes back in a fresh session and revises an entry, and reads why each change was made. That is UC-1a to UC-1d on this pairing (G4, R-11). Everything else of WP6b-2 that this run does not need goes to future work.

## Goals

- **G1. The agentic process entry (set).** byoo's own practice as data: each landed decision carries a justification and a log; a person attests where the practice has one (PC-21); when and why to use it stated in the attribute schema, each citing declarations (mission R-13). m1 gets its outcome here.
- **G2. The glossary domain entry (maintain).** The complex's published schema (version 1) as a domain entry, with templates, guidance, worked data and each rule's locality; the levers and coupling locality get their outcomes here.
- **G3. The registry and the pairing.** A catalogue listing the three process and three domain entries and the pairings, found by name and version, attributes readable without operating; the agentic-on-glossary pairing with its name map and its sign-off coupling, installed by name; the nine pairings tried and each outcome recorded (mission G6).
- **G4. The finish line (use).** UC-1a to UC-1d pass in one run on that pairing, with a record the chief engineer can follow, and the same walk as a tested getting-started page (`docs/guide/agentic.md`).
- **G5. The base still across the entries.** SCAT's suite passes in full; `src/byoo/` has no diff (mission R-5, R-1).

## Non-goals (with where each goes)

Rows of `future-work.md` new with this package are FW-18 to FW-23, numbered in the order WP6b-2, WP6e, WP7 (the ACE's ruling of 23 Dec 20:58) and entered there.

- **The glossary's second version** (the binding model, entries per definition), versions side by side for UC-29 on the glossary, and the registry's version resolution (WP6b R-21, OD-A0-2 (c)): **FW-18**. *UC-29 is exercised where WP6e finds a revisable entry; see default 3.*
- **The evidence mapping** (PROV-O with the EARL layer, TS-B2 = X2; WP6b R-20, D-11) and WP6f's X1 export in it: **FW-19**. The study stands as decided.
- **Name maps and couplings for the other eight pairings** so that they assemble (heavy or light with the glossary, agentic with SCAT or ANT, and so on): **FW-20**. Their outcomes are recorded here, refused or not.
- **Glossary worked data from outside sources** (the licensed slice of OD7 (a)): **FW-21**. Synthetic data only.
- **Locality levers and coupling locality**, built only if the finish line's time bound is red (default 9): otherwise **FW-22**, with the measurement as its evidence.
- **Retiring the agentic fixture in `tests/mechanics/shapes/test_shapes.py`** and the wider tidying of the old fixtures: **FW-23**.
- **A Capture or Undertext adapter, sealed traces** (`notes/directions/undertext-capture.md`); **PC-30 option (b)** (OD3 (a): stays noted for his M3 review); **per-scope judging** (OD4 (b)); **N-3, N-5, N-7, N-8**: WP7 (D-13).
- **The hosted form of this pairing** (the images and `deploy/` listing the two new entries; WP6f's files, default 7): WP6e U1 owns making the disposable form list them for the hosted run (ACE ruling, 23 Dec 20:58), and WP8's hosted path.
- **The rest of onboarding and the author's guide** (WP8's W-E revision; `docs/guide/author.md`, WP7 U3): the agentic getting-started path is not among them; B5 writes `docs/guide/agentic.md` (the ACE's amendment of 23 Dec 20:58).
- **Any change to `src/byoo/`, WP6f's files, SCAT's tests, `docs/contracts/`, `docs/user-testing/`**; any read of `dsg-ant-private` or the private vaults; any command inside the glossary-complex or ant-rdf clones (read only).

## Units (five; each one concern, about 600 changed source lines or fewer, its own tests first)

| Unit | Concern | Files (its own set) | Test list (`tests/...`) | Waits on |
|---|---|---|---|---|
| **B1** the agentic entry | G1 | `packages/agentic-entry/**`, `docs/agentic/`, the agentic section of `scripts/check_vocabulary.py` and its test; `scripts/agentic_terms.txt` retired | `agentic/`: check 1 accepts the process; attributes complete and each citation names a declared item, a copy missing a key is refused; one action requires a justification and one a person's attestation; an action lands from the initial status with no stage or status moved (UC-8); the vocabulary scan reads the words from the entry and the old list is frozen as its oracle; the m1 note states whether any lock differs per action | approval |
| **B2** the glossary schema | G2 (schema) | `packages/glossary-entry/**` (the complex's `ontology.ttl` and `shapes.ttl` copied with a note of source and commit, the declaration, shapes, rules), the glossary section of `check_vocabulary.py` and its test, `docs/glossary/alignment.md` | `glossary/`: check 2 accepts; every element of the published schema is listed carried, mapped or not carried with a reason (an unlisted one fails); findings equal the published shapes run as published on valid and broken synthetic graphs, apart from stated differences; each code-held rule carried (sign-off if explicit; edge end types) cites the complex's code line and has a refusing case; every rule states a locality; each glossary collision is ruled | approval; parallel with B1 |
| **B3** the glossary in use | G2 (use, locality) | the entry's templates, guidance and worked data (synthetic), `docs/glossary/locality.md` | `glossary/`: a template and guidance for each record a reviewer adds; an interpretation tied to the records it reads (DC-12); worked data loads with only its planted findings; region equals whole on it and on neighbour seeds at each declared reach; both routes timed on the worked data and on a synthetic graph of the default size, the coupling's whole judgement timed, the record equal to the test's output | B2 |
| **B4** registry, pairing and matrix | G3 | `packages/byoo-registry/**` (descriptors, a small reader, the pairing bundle with its name map and sign-off coupling, entry point `agentic-glossary`), `docs/registry/{registry,matrix}.md` | `registry/`: the six entries and the pairings are listed and found by name and version; attributes read without operating an entry; a synthetic fourth entry added as data changes no registry or base code; `byoo-surface` resolves `agentic-glossary` by name with no WP6f file edited; the pairing assembles; an `explicit` face with no person's attestation is refused and with one is accepted (the coupling, on the pairing, through the base's generic mechanism); one test tries all nine pairings and `matrix.md` equals its output | B1, B2; B3 for the coupling's data |
| **B5** the finish line, the agentic path and the records | G4, G5 | `tests/use_path/`, `docs/agentic/use-path.md` (generated), **`docs/guide/agentic.md`** (the agentic getting-started path), **its test**, `docs/guide/README.md` (one link), the glossary block of `glossary.yaml` (append-only), `WP6b-2-review.md` | `use_path/`: R-11's clauses, driven through the real command line; **the guide's test: `docs/guide/agentic.md` is played line by line as `docs/guide/heavy.md` and `light.md` are by `tests/guide/test_guide_getting_started.py` (each `byoo-surface` command runs in order in an empty folder with the exit status and the result lines the page states; the entry's attribute keys are named in the page; the product the page names exists and says who did what and with what words). It is the same walk as `docs/agentic/use-path.md`, so the page is cut from that record and the test checks the two agree** | B1 to B4 |

Order: B1 and B2 in parallel; then B3; then B4; then B5. Gates are the PM's, as ever (the fast check for documents, `--full` for code). The convergence rules of 23 Dec apply: a unit past its review is fixed forward only for a gate red or a block against a requirement below; an observation goes to future work, not into the package.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | The agentic entry, its attributes and guidance, the m1 note (B1) | G1 |
| D-2 | The glossary entry: schema, alignment record, templates, guidance, worked data (B2, B3) | G2 |
| D-3 | The locality record, with the levers' and the coupling's outcomes (B3) | G2 |
| D-4 | The registry, the pairing `agentic-glossary`, the matrix record (B4) | G3 |
| D-5 | The finish-line test and its generated record `docs/agentic/use-path.md`; the agentic getting-started path `docs/guide/agentic.md` with its test (B5) | G4 |
| D-6 | `WP6b-2-review.md`: the R-table, the base-diff record, the blast table, `--full` pasted; the glossary block (B5) | G5 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Regression (mission R-4, R-9).** `scripts/check.sh --full` exits 0 with SCAT's counts at `baselines/scat-tools.md`; no SCAT test changes | the PM's gate at each merge; `git diff <ref>..HEAD --stat -- packages/scat-tools/tests baselines`, empty |
| R-2 | **The base stays still (mission R-5).** | `git diff <ref>..HEAD --stat -- src/byoo`, empty |
| R-3 | **The base stays abstract (mission R-1).** No agentic or glossary word in `src/byoo/`, the words read from the entries, each collision ruled; a planted word in a scratch copy is caught | `uv run python scripts/check_vocabulary.py` and `--imports`, rc 0 |
| R-4 | **The agentic entry (WP6b R-17, UC-1a, UC-1d, UC-8).** As B1's test list | `tests/agentic/` |
| R-5 | **m1.** The note states whether the entry locks differently per action. If so, the entry states the set-back status in its own data; SCAT's `reopened()` is not edited. The outcome is recorded either way | `docs/agentic/` read in review; `git diff` of `packages/scat-tools/src/scat_tools/coupling.py`, empty |
| R-6 | **The glossary entry (WP6b R-18, OD-A0-4).** As B2's and B3's test lists | `tests/glossary/` |
| R-7 | **Locality (OD5 (a)).** Every rule states its locality; region equals whole as in B3; times are recorded whatever they show; levers and coupling locality are not built unless the finish line's time bound (default 9) is red | `tests/glossary/`; `docs/glossary/locality.md` equals the test's output |
| R-8 | **The registry (WP6b R-16, trimmed).** As B4's test list; the entry's version is the one its declaration states | `tests/registry/` |
| R-9 | **The pairing and its coupling (mission G6).** The pairing assembles; the sign-off coupling lives on the pairing, so at least one coupling is codified on a pairing other than SCAT's own | `tests/registry/` |
| R-10 | **The matrix (WP6b R-19, trimmed).** All nine pairings tried; each outcome (assembled, assembled with named couplings, or refused with every reason) is recorded; each pairing protocol section 9 lists has one | `tests/registry/test_matrix.py`; `docs/registry/matrix.md` equals its output |
| R-11 | **The finish line.** One test, run through the real `byoo-surface` command line on `agentic-glossary` in an empty folder, passes every clause of UC-1a (i to iii), UC-1b (i to vii, including a waiver and one refusal), UC-1c (i, iii) and UC-1d (i to iv) that a script can decide; and the chief engineer's own run of `docs/agentic/use-path.md` decides the rest. **`docs/guide/agentic.md` is the same walk as a getting-started page, and its line-by-line test passes** (`tests/guide/`, as for the heavy and light pages) (UC-1c (ii): a reader who has only the product names the landing and its justification for three entries; UC-1d (i): a fresh session) | `uv run pytest tests/use_path -q` (the ACE's check); the chief engineer's run (his acceptance) |
| R-12 | **Confidentiality and the blast radius (WP6b R-22, R-23).** Nothing from `dsg-ant-private`, the private vaults or the literature review is in the tree; the two clones are unchanged and no command was run inside them; only the paths under Units are touched | the reviewer's read; digests of the clones taken by absolute path from outside; `git diff --name-only <merge>^1 <merge>` per unit |

## Definition of good

- The chief engineer picks the agentic process on the glossary by reading the attributes, sets it, works a small data product for a morning with the agent doing the proposing and a person attesting the sign-offs, and never meets a step that is there for the sake of the build. The registry reads as the place to look.

## Definition of good enough

- R-1 to R-12 are met, each check run and its output kept in `WP6b-2-review.md`.
- The finish line (R-11) passes as a test, `docs/guide/agentic.md` is on `dev` with its test passing, and the chief engineer has run it by hand and says it works for him.
- m1, the locality levers and coupling locality each have a recorded outcome (R-5, R-7).
- Every non-goal above has its pointer, and FW-18 to FW-23 are in `future-work.md`.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The ACE's approval of this list is one item. **Defaults 3 to 6 move an earlier ruling for the sake of the sizing rule and are flagged for the ACE's attention.**

1. **Ids** are local; the parent's ids are given where an item continues one.
2. **Names and form:** `packages/agentic-entry/`, `packages/glossary-entry/`, `packages/byoo-registry/` (TS-B1 = C: one Turtle descriptor per entry or pairing version, read by rdflib; pairings as the third list, OD-A0-3); each entry and the pairing declare an entry point in the group `byoo_surface.entries` (`agentic-glossary` for the pairing), which the surface already resolves by name; entries depend on the base only and export a bundle of the base's own types.
3. **The glossary entry is version 1 only** (kcg's published schema at `5216ac9b`), moving OD-A0-2 (c) (both versions) to FW-18. Consequence: a UC-29 run on the glossary has no revised entry to migrate to until FW-18 lands; the migrate mechanism is WP6f's and is exercised on the entries WP6e finds.
4. **Synthetic worked data only**, moving OD7 (a) to (c): the licensed slice of definitions needs licence research the use path does not need (FW-21).
5. **The evidence mapping is not built**, moving OD6 (a) to FW-19. The finish line's product is exported in WP6f's own form (W1 and X0), which carries each landing's actor, role, time and justification (UC-1c).
6. **Only the agentic-on-glossary pairing is hand-built** (name map, coupling). The other eight are tried by the matrix test with the default construction and their outcomes recorded, refusals included; a refusal with a named reason is a valid outcome (mission G6), and protocol section 9's fallbacks apply (FW-20).
7. **The finish line is local** (the command line, a folder store). No file of `deploy/` or `tests/surface/` is edited; making the images list the entries is the owners', named in Non-goals.
8. **The finish-line test** runs `byoo-surface` as a subprocess in a temporary folder with the local mode's identities, and the generated record `docs/agentic/use-path.md` equals the run byte for byte, as `docs/surface/worked.md` does; the chief engineer follows that record by hand. The actions the run uses are those UC-1b needs (create or edit a record, trial, land with a justification, one refused, a waiver of a waivable finding, a person's attestation of a face).
9. **Time bound and size:** each command of the finish line completes in under 10 seconds on the worked data; the locality measurement uses a synthetic graph of 1,000 records. A red time bound is a block against R-11, and only then may a lever or coupling locality be built, by an amendment to this scope; the default outcomes are the ones OD5 (a) gave (couplings judged whole), recorded as FW-22.
10. **m1** is assessed in B1 and recorded in `docs/agentic/` (WP6b default 9).
11. **The agentic entry is written from byoo's practice** as the records show it (supervisor-gated packages, verbatim decisions, the ACE and PM roles, reviews in a fresh context), the chief engineer's merge being the person's attestation and the ACE's calls decisions with justification and log; no person's name and no private content (WP6b defaults 7 and 8, as approved). The glossary entry reads the complex's Turtle with rdflib; `knowledgecomplex` and `kcg` are not dependencies (WP6b default 12).
12. **Sizes** (rough, for the PM): B1 M, B2 M, B3 M, B4 M to L, B5 S to M (the guide page and its test reuse the finish-line run and the existing guide test's reading code, so B5 stays one unit within about 600 changed lines; if the PM finds it over, it splits as B5a the finish line and its record, B5b the guide page and its test, with B5b waiting on B5a); about 5 agent-days against 8 before.
13. **Shared files** (`check_vocabulary.py` and its test, `glossary.yaml`, `uv.lock`) are written by section, each unit its own, B1 first.
14. **Review:** one fresh-context review at B5, bounded to R-1 to R-12 and the finish line; its gaps go to the ACE one by one as ever.

## Open decisions (for the ACE)

None. Every item is a default above, for approval as one item.

## What it hands on

- **To WP6e:** the pairing `agentic-glossary` to run (UC-1 worked use, P3), the matrix outcomes for the scenarios' fallbacks, `docs/agentic/use-path.md`.
- **To WP8:** where each entry's attributes are read (`byoo-surface attributes --entry ...`, the registry); the agentic getting-started path is done (`docs/guide/agentic.md`), so W-E revises it with the others.
- **To WP7:** the registry and matrix records, m1, the levers' and coupling locality's outcomes, and FW-18 to FW-23.
