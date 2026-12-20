# D-1: the commonality/variability record

| | |
|---|---|
| **Package** | WP1 (`work-packages/WP1-scope-of-work.md`), deliverable D-1 |
| **Status** | Draft for acceptance review. Written from the parts in `docs/d1-parts/`; it adds no analysis beyond them and flags gaps instead. |
| **Supervisor (accountable)** | mzargham |
| **Reads** | scat-tools at `ae1ba7d`; ant-rdf at `d71b34e` (`upgrade/5-parity` head) |

**Citation form.** Ids are the row ids of the parts: `C-` core modules, `K-` checks, `O-` ops and mcp_server, `T-` TBox and lifecycle contracts, `X-` coupling, `P-` policy, `G-` ANT gaps, `AC-` amendment candidates, `TS-` trade-study candidates. `scat:<path>:<lines>` is scat-tools at `ae1ba7d`; `ant:<path>:<lines>` is ant-rdf at `d71b34e`; `byoo:<path>` is this repository. "Mission R-n" is `MISSION.md`; unprefixed R-n are WP1's. Terms follow `glossary.yaml`.

**The classification and inventory tables.** `docs/d1-classification.csv`, `docs/d1-coupling-policy.csv` and `docs/d1-gaps.csv` are assembled from the parts by `docs/d1-checks/assemble.py` (written by WP1-U7). This record cites the parts' ids, and the assembled files carry the same ids (check results in 12.14). To re-run every check: `docs/d1-checks/run_all.sh` from the repository root.

## 1. Summary

SCAT at `ae1ba7d` was classified in 518 rows (66 Python modules, `ontology/scat.ttl`, `contracts/`, the examples). The counts below are computed from the parts by this command, run in `docs/d1-parts/` (recomputed after the part fixes merged from `dev`; its output is the table):

```
python3 - <<'E'
import csv, collections
areas = {'core':'rows-core.csv','checks':'rows-checks.csv','ops-mcp':'rows-ops-mcp.csv',
         'tbox-lifecycle':'rows-tbox-lifecycle.csv','coupling (overlay)':'rows-coupling.csv',
         'policy (overlay)':'rows-policy.csv'}
C = ['mechanism','domain','process','mixed']; tot = collections.Counter()
print('| area | rows | ' + ' | '.join(C) + ' |')
for a, f in areas.items():
    r = list(csv.DictReader(open(f))); c = collections.Counter(x['class'] for x in r)
    print(f'| {a} | {len(r)} | ' + ' | '.join(str(c[k]) for k in C) + ' |')
    if '(' not in a: tot.update(c); tot['n'] += len(r)
print(f"| classification total | {tot['n']} | " + ' | '.join(str(tot[k]) for k in C) + ' |')
E
```

| area | rows | mechanism | domain | process | mixed |
|---|---|---|---|---|---|
| core (`C-`) | 95 | 25 | 39 | 8 | 23 |
| checks (`K-`) | 113 | 33 | 43 | 9 | 28 |
| ops and mcp_server (`O-`) | 104 | 35 | 27 | 14 | 28 |
| TBox and lifecycle (`T-`) | 206 | 42 | 67 | 45 | 52 |
| **classification total** | **518** | **135** | **176** | **76** | **131** |
| coupling inventory (`X-`, overlay) | 42 | 0 | 10 | 15 | 17 |
| policy inventory (`P-`, overlay) | 54 | 3 | 3 | 28 | 20 |

The `X-` and `P-` rows overlay the classification rows (same code, a second question), so they are not added to the total. The 66 modules named by the three code areas equal the 66 `.py` files of `git ls-tree -r --name-only ae1ba7d src/scat_tools` (`git ls-tree -r --name-only ae1ba7d src/scat_tools | grep -c '\.py$'` gives 66; U7's script is the check of record).

What the findings say, in order of weight for the breakdown:

1. **The base is mostly there already.** About a quarter of the rows are mechanism, and the stage engine (`O-036`), the table reader (`C-008`), the TBox loader (`C-019`, `C-074`), the check registry (`K-006`) and the result and fix structures (`K-001`, `C-007`, `O-081`) are generic or nearly so. The big modules are `mixed`, so the work is splitting, not rewriting.
2. **Process is thinly coded and widely scattered.** Only 76 rows are wholly process; another 131 are mixed, and in most of those the process line is a literal (`"done"`, `"stub"`, `"draft"`) or a role word inside domain code (X-11, P-8 to P-32).
3. **Coupling is real but narrow.** `requiredFrom` is one declared coupling, and only `description` carries a live threshold (`done`); the rest of the nine occurrences are thresholds at `stub` or declarations (X-1 to X-9). Beyond it the code has further kinds of cross term (section 4.2, rows 2 to 9), including the derived edge status (`X-42`, added to the coupling part during execution).
4. **Policy sits in code in the places the survey names, plus more** (section 5): the refusal of `done`, the `done` locks, `READING`, role words in prompts and fix texts, the attribution modes.
5. **ANT needs eleven things SCAT lacks or holds differently** (G-1 to G-5, G-8 to G-12, G-14 needed; G-6 and G-13 not needed; G-7 unknown). The narrative question has a finding: the record type that tells edges is domain vocabulary, with a seam candidate (AC-5).
6. **Ten amendment candidates** (AC-1 to AC-10) and **four trade-study candidates** (TS-1 to TS-4) are proposed; none is a decision. `MISSION.md` is unchanged.

## 2. Method and sources

**References** (`work-packages/references.md`, WP0): read-only clones, outside this repository.

| Name | Path | Hash |
|---|---|---|
| scat-tools | `/Users/z/Documents/GitHub/byoo-refs/scat-tools` | `ae1ba7defb2afe9e5aba1fcb3bcc5cda911e86a4` |
| ant-rdf | `/Users/z/Documents/GitHub/byoo-refs/ant-rdf` | `d71b34ea76413a44764623ee583852debfe4e067` |

Prior art repositories are outside the pinned references and are cited as `<repo>@<hash>`: `ebike@69ceceb`, `caie-spec@cc4dc4b` (read in part by the ANT unit, `ant-findings.md` section 5). `gds-core` was not read.

**How the rows were made** (parts, one unit each; every row has `id, kind, path, lines, class, reason, ref_hash`, and `ref_hash` is `ae1ba7d` on every row):

| Part | Unit | Content |
|---|---|---|
| `rows-core.csv`, `notes-core.md` | core | root modules of `src/scat_tools`; hard-coded vocabulary by `ast` scan, checked by hand |
| `rows-checks.csv`, `notes-checks.md` | checks | `src/scat_tools/checks/`; every status literal and status-dependent branch |
| `rows-ops-mcp.csv`, `notes-ops-mcp.md` | ops and mcp | `src/scat_tools/ops/` and `mcp_server/` |
| `rows-tbox-lifecycle.csv`, `notes-tbox-lifecycle.md` | TBox and lifecycle | `ontology/scat.ttl`, `contracts/` (lifecycle stages and transitions L1 to L20, page contracts, rule catalogue, machine interface), examples |
| `rows-coupling.csv`, `rows-policy.csv`, `coupling-policy.md` | U5 | R-5 and R-6 inventories; `reason` holds `direction`, `declared_at`, `enforced_at`, `expressible` |
| `gaps.csv`, `ant-findings.md` | U6 | R-7 to R-11: gap verdicts, narrative finding, OD-9 practice, K1 to K7, six questions, `AC-`, `TS-` |

**Classes.** `mechanism`: what the base would provide whatever the content. `domain`: content of a domain ontology (state-space vocabulary: types, fields, edges, constraints, templates, guidance, rules). `process`: content of a process ontology (stages, transitions, statuses, roles, permissions: policy). `mixed`: a row that holds more than one, with the split named in `reason` by line range. The unit is the module, the TBox class or property, the lifecycle stage and transition; inside a `mixed` module, the function or line range.

**Re-running the checks.** `docs/d1-checks/run_all.sh` assembles the three CSVs from the parts and runs the checks of R-1 to R-8 and R-12 (see `docs/d1-checks/README.md`). Its result is in 12.14.

## 3. SCAT classification findings by area

Per-row detail is in the parts. This section says what each area shows and names the hardest splits.

### 3.1 Core modules (`C-`, 95 rows)

- **Mechanism.** The markdown table reader parameterised by the TBox (`C-041`, inside `C-008`), the TBox model and ttl loader (`C-071`, `C-074`, inside `C-019`), the vault reader (inside `C-022`), report outline and notebook machinery (`C-052`, `C-057`), matplotlib layout (`C-036`).
- **Domain.** The SCAT knowledge graph over four layers (`C-043`, `C-045`), the plots and scopes catalogue and guides for reading them (`C-015`, `C-053`), the algebraic reading (`C-011`), the statement grammar (`C-018`), the views (`C-023`), the CLI command set (inside `C-002`), the TBox review page (`C-077`).
- **Process.** Only eight rows: among them `derived_status` and `_rank`, which turn the narratives' statuses into an edge's status (`C-044`), and the decider table of `fix.py` (inside `C-007`).
- **Hardest splits.** `C-008` (`graph.py`: table reader, graph model, and status derivation in one module); `C-019` (`tbox.py`: a generic loader with the SCAT table names and one `done` default at line 217 in it, `C-071`); `C-022` (`vault.py`: generic reader beside the `scat.toml` attribution modes); `C-015` (`report.py`: 2105 lines, mechanism and domain interleaved, split by line range); `C-018` (`statements.py`: grammar plus two `done` refusals).
- **Narrative.** The literal `"narrative"` is hard-coded in about 55 lines (`ant-findings.md` section 2; list in `notes-core.md`); see section 6.2.

### 3.2 Checks (`K-`, 113 rows)

- The checks never read the project stage; they read only per-page status, through `Ctx.status_of`, which validates against `TBOX.statuses` (`K-015`, `notes-checks.md`). So the stage dimension is absent from this directory.
- **Mechanism.** The rule registry and result structures (`K-001`, `K-006`, `K-021` in part), fix and edit builders (`K-027` in part), the scope runners (`K-002` in part).
- **Domain.** Almost all of the 43 domain rows are SCAT rules over narratives, tables, ends, frontmatter, attribution and statements (`K-049`, `K-054`, `K-064`, `K-090`, `K-104`, `K-106`, `K-109`).
- **Process.** The status-dependent branches: `status_of(page) == "done"` selecting severity (`K-015`, `P-8`), the BY_STATUS marker and the eleven rules that carry it (`K-021`, `X-13`), the as-done check (`K-002`, `K-005`).
- **Hardest splits.** Rules where a domain rule and a status threshold share a function: `K-054` (required fields), `K-046` (attribution), `K-090` (no edges), `K-064` (ends), `K-072` (frontmatter, the status vocabulary at lines 57-71 and 143-176), `K-106` (table). Each names the process lines; the process content is a few lines per function, so each is `mixed` with a narrow split.

### 3.3 Ops and mcp_server (`O-`, 104 rows)

- **Mechanism.** The generic stage engine: `stage.py` reads stages, tools, prompts and transitions from the parsed lifecycle instance, so stage names are not literals in it (`O-036`, `O-039` to `O-048`). Result and refusal structures (`O-081`). Atomic multi-file write and trial in a temporary copy (inside `O-058`, `O-068`, `O-077`). The frontmatter one-line edit (`O-054` in part, `O-090` in part).
- **Domain.** The reader tools and scopes (`O-016`, `O-017`), the operations over layers, narratives and statements (`O-054`, `O-086`, `O-097`, `O-104` in large part).
- **Process.** The done refusals (`O-090`, inside `O-025`), the `done` lock on a narrative (`O-058`, `O-086`), `narratives_done` (`O-004`), the consent protocol and the signature requirement (inside `O-049`), the role rules and coding loop in prompts (`O-007`, `O-009`).
- **Hardest splits.** `O-036` (`stage.py`: a generic engine with `FILE`, `UNKNOWN`, `STAGE_TOOLS` and `READING` as coded constants, `O-037`, `O-038`, and a consent protocol that is process); `O-025` (`server.py`); `O-090` (`status.py`: vocabulary check, guard, edit, and the type check in one module); `O-007` (`prompts.py`: roles and loop prose beside draft-a-node-page guidance).
- **Duplication.** `merge` and `rename` repeat the temporary-copy trial and the write (`O-068`, `O-077`); the single frontmatter line edit appears in `O-054` and `O-090`.
- **Reader.** `reader.TOOLS` and `stage.READING` hold the same eight names twice (`O-017`, `O-038`).

### 3.4 TBox and lifecycle (`T-`, 206 rows)

Split by source (computed from `rows-tbox-lifecycle.csv`):

| Source | rows | mechanism | domain | process | mixed |
|---|---|---|---|---|---|
| `ontology/scat.ttl` | 51 | 11 | 25 | 5 | 10 |
| `contracts/lifecycle.md` | 47 | 5 | 0 | 33 | 9 |
| `contracts/examples/` | 20 | 0 | 2 | 0 | 18 |
| other `contracts/` documents | 83 | 25 | 36 | 7 | 15 |
| `pyproject.toml`, `research/` | 5 | 1 | 4 | 0 | 0 |

- **`scat.ttl`.** Node types (Stakeholder, Concern, Affordance, Technology), edge types and the page types are domain; the generic vocabulary (`scat:Field`, `scat:EdgeType`, `scat:key`, `scat:valueSet`, `scat:endpointOrder`, `scat:verb`) is mechanism (notes-tbox-lifecycle "Candidate mechanism terms"). The status set (`scat:StatusValues`, stub, draft, done) is process content that sits in the domain TBox (`T-033` to `T-036`, section 4.3).
- **The hardest TBox splits** are the field individuals: each `scat:Field` is domain except for one line, its `scat:requiredFrom` (`T-023` to `T-026`, `T-031`, `T-032`), and the property definitions `T-040`, `T-050`, `T-051`, which are generic with a status-specific line.
- **`lifecycle.md`.** Stages and transitions L1 to L20 are process (`T-059` to `T-065`, `T-067` to `T-086`); each stage row is `mixed` because the stage's tool list is process while its guidance prose names SCAT acts. The consistency-test form is itself generic (`T-053`).
- **No `lifecycle.toml` exists in the repository at this hash.** It is described at `scat:contracts/lifecycle.md:242` (keys `stage`, `set_by`) and created in a vault at runtime (`notes-tbox-lifecycle.md`). The stage store is therefore evidenced by `scat:src/scat_tools/mcp_server/stage.py:32` and `91-111` (`O-037`, `O-041`), not by an instance.
- **Examples.** Thirteen sample pages and five generated Bases are `mixed` (the `status` line or column is process, the rest domain), for example `T-198`, `T-199`.

### 3.5 Where the three classes are thickest

| | Mechanism | Domain | Process |
|---|---|---|---|
| Strong rows | stage engine (`O-036`), table reader (`C-008`), TBox model (`C-019`), check registry (`K-006`) | `scat.ttl` types and fields, the rule catalogue, report and views | lifecycle stages and transitions (`T-059` to `T-086`), status machine rules (`O-090`), done locks (`O-058`, `O-086`) |
| Weak rows | fix and edit builders (`K-027`) | process lines inside domain rules (`K-054`) | everything else is a literal or a role word |

## 4. Coupling inventory (OD-8)

**Frame.** State is X = X_D × X_P. X_D is the domain record (pages, fields, tables); X_P is process state: the stage in `lifecycle.toml` and each page's status (stub, draft, done). A cross term is any place where status or stage changes what is valid in a domain record, or the reverse. Following OD-8, the factors are separate by default, and the mission includes the coupling SCAT needs (mission R-11). `requiredFrom` is the one declared coupling the mission names.

**Direction convention.** In this record "X_P -> X_D" means X_P is the cause (a status or stage changes what a domain record must satisfy). The parts do not all use this convention (item 12.5).

### 4.1 `scat:requiredFrom` (R-5: nine occurrences)

`grep -c requiredFrom ontology/scat.ttl` gives 9 lines (15, 217, 222, 227, 232, 258, 263, 302, 333), equal to the scope's nine. Six are uses on fields (`X-1` to `X-6`: type, status, title, description, narrative, node), three are prose or declaration (`X-7`, `X-8`, `X-9`; rows `T-001`, `T-040`, `T-050`). Only `description` has threshold `done` (`X-4`, `T-026`); the other five have threshold `stub` and are required at every status, so no coupling is in effect in them. A field with no `requiredFrom` defaults to `done` (`scat:src/scat_tools/tbox.py:217`, `X-10`, `P-30`); no field relies on that default. It is enforced in `checks/completeness.py` (done threshold, `X-11`, `K-054`) and `checks/frontmatter.py:45-95` (stub threshold, `X-12`, `K-072`). Code compares the status by equality with the literals `done` and `stub`; the order in `scat.ttl:271-277` is never used to compare (`X-11`, `X-12`), so a `draft` threshold would need a code change.

### 4.2 The other cross terms

| # | Cross term | Direction | Rows | Expressible as a declared coupling constraint? |
|---|---|---|---|---|
| 1 | Required fields by status threshold | X_P -> X_D | `X-1` to `X-12` | Yes, if the base has an ordered status set and a "required from status s" constraint kind |
| 2 | Severity follows status (11 rules BY_STATUS; error at `done`, warning before) | X_P -> X_D | `X-13`, `X-14`, `X-17` to `X-21`, `K-021`, `P-8`, `P-19` | Yes: the rule list is pairing data, the ladder is generic |
| 3 | A rule applies only from a status (SCAT-NOEDGES at `done`) | X_P -> X_D | `X-22`, `X-41`, `K-090` | Yes, same constraint family |
| 4 | Judge a page as if its status were `done` (the done check) | X_P -> X_D, counterfactual | `X-15`, `X-16`, `K-015`, `K-002` | With base support: the checker must run under a hypothetical status |
| 5 | Done guard: `set_status` refuses `done` while errors at `done` stand (SCAT-DONE-REFUSED) | X_D -> X_P | `X-30`, `X-31`, `P-2`, `P-3` | Yes, as a transition guard whose predicate calls the domain checker; the base needs a guard hook. The only place where the domain record gates a status transition |
| 6 | Done lock: `record_edge`, `remove_edge`, `record_statement`, `remove_statement` refuse a `done` narrative; merge and rename rewrite a `done` narrative and keep its status | X_P -> X_D admissibility | `X-23` to `X-28`, `P-21` to `P-27` | Yes, as an action × status admissibility table in the process ontology plus a declared exemption; the guard hook is base |
| 7 | Stage gates which actions may run, including those that write records | X_P (stage) -> action set | `X-33`, `X-34`, `O-044`, `P-35` | Yes: the table is already data (`T-059` to `T-065`); only `READING` is a code constant. No domain term appears, so this is process-internal |
| 8 | Status to stage advice (`narratives_done` detect) | X_P -> X_P | `X-35`, `X-36`, `O-004`, `T-066` | Partly: a declared detect needs a reader function from the pairing. `lifecycle.md:9` states stage never sets status and status never sets stage |
| 9 | Where X_P lives: status value set in the domain TBox; status is a domain field; new pages are born `stub`; `NO_STATUS_TYPES` | placement, not a constraint | `X-37`, `X-38`, `X-39`, `T-033` to `T-036`, `P-31`, `P-32` | Yes, by declaring status vocabulary, initial status and status-bearing types in the process ontology; this is the undoing OD-8 asks for |
| 9a | Derived edge status from the narratives' statuses | X_P -> X_D | `X-42`, `C-044` | Yes in principle: a declared aggregate over the records that assert an item (AC-5); needs the pairing to name the aggregation |
| 10 | Checked and found not to be cross terms | none | `X-29`, `X-32`, `X-40` | The assistant's refusal of `done` is role × transition inside X_P (`X-32`); the `where_used` note and the node label in `draw.py` are reports |

**Derived edge status.** An edge's status is derived from its narratives' statuses (`done` when every telling is done, else the least advanced): `scat:src/scat_tools/graph.py:543-551`, row `X-42` (direction X_P -> X_D; `C-044` classes the same lines as process), described in `scat:contracts/page-contracts.md:266` and in `ant-findings.md` section 2 and Q4. It is a cross term from X_P (narrative status) into a domain item (edge status). It was missing from the first pass of the coupling part and was added as `X-42` during execution (section 12.0).

**Where the status set lives in the TBox.** `scat:status` (`scat:ontology/scat.ttl:269`, `T-033`) and `scat:StatusValues`, an ordered collection stub, draft, done (`scat.ttl:271-295`, `T-034` to `T-036`), are declared in the domain TBox; `scat:field-status` (`scat.ttl:219-222`, `T-024`) is a domain field with `scat:valueSet` pointing at it. The code validates a page's status against `TBOX.statuses` (`K-015`, `O-090`). The stage, by contrast, is outside the TBox, in the lifecycle contract and `lifecycle.toml`. So SCAT mixes the factors in exactly the way OD-8 describes: stage separate, status in the domain TBox (`X-38`).

**Not found.** No check or operation reads the project stage to change the validity of a record; stage reaches the domain only through the action table (`notes-checks.md`; cross term 7).

**ANT adds one (AC-4).** A waiver is a process record that changes which results a check reports, so it is an X_P -> X_D coupling that ANT needs beside SCAT's (`G-4`, `ant-findings.md` Q4). ANT's `hasStatus` is deliberately not one: it is domain (`G-9`, `AC-9`).

## 5. Policy in code (R-6)

The survey location list (`notes/inputs/prior-art-survey.md`, "Policy in code") is fully covered. Rows `P-1` to `P-54` classify 28 process, 20 mixed, 3 mechanism and 3 domain.

| Survey location | Rows | Class |
|---|---|---|
| Refusal of `done`, `mcp_server/server.py:63-91` | `P-1` (`X-32`, `O-025`) | process: role × transition |
| Refusal of `done`, `ops/status.py` | `P-2`, `P-3`, `P-4` (split), `P-5`, `P-6` | `P-2`, `P-3` process; `P-4` mixed; `P-5` domain; `P-6` mechanism |
| Literal `"done"` across `checks/` and `ops/` | `P-8` to `P-32` | process literals; mixed where a module holds a domain rule and a threshold (22 quoted `done` lines in 11 files under `checks/` and `ops/`, all inside a row range) |
| `STAGE_TOOLS`, `stage.py:34` | `P-33` | mechanism in the policy part; process in `O-037` (item 12.2) |
| `READING`, `stage.py:35-45` | `P-34`, `O-038` | process: eight tool names always admissible; the same eight as `reader.TOOLS` (`O-017`) |
| Attribution `MODES`, `vault.py:43` | `P-38` | domain: states what a narrative must carry; its dependence on `done` is a coupling (`X-21`) |
| Role names in prose, `prompts.py` | `P-42` to `P-47` | mixed: role voice is process, narrative and node guidance is domain |
| Role names in prose, `checks/vaultwide.py` | `P-39` to `P-41` | `P-39` domain (the mode choices); `P-40`, `P-41` process wording |

**Further locations the review added** (not in the survey): the done locks in `statements.py` and `ops/edges.py`, `ops/statement.py`, `ops/merge.py`, `ops/where_used.py` (`P-20` to `P-27`); the literal initial status `stub` (`P-31`, `P-32`, `P-30`); `draw.py:102-104` (`P-28`); the `narratives_done` detect (`P-29`); the signature rule of `set_stage` (`P-37`); the actant text of `stage.py` (`P-36`); coder and organiser wording in fix texts (`P-48` to `P-52`); the lifecycle instance data (`P-53`); the draft round trip in SCAT-UNCODED (`P-54`, `P-12`, `P-18`).

**What the base needs from this** (as constraints on the process contract, not decisions): a place to declare who may perform which transition and which action is admissible in which status; a guard hook; and a way for a pairing to supply the tool list that is always admissible. The done refusal appears twice with two meanings: a role permission in `server.py` (`P-1`) and a guard on the domain checker in `ops/status.py` (`P-2`).

## 6. ANT gaps with verdicts and the narrative finding

### 6.1 Gap verdicts (R-7)

Evidence for each is in `gaps.csv` (cells `ant_evidence`, `scat_evidence`) and `ant-findings.md` section 1; not repeated here.

| id | Gap | Verdict | Basis |
|---|---|---|---|
| G-1 | Relations with more than two parties | needed by ANT | Characterization is a reified n-ary record with four references; SCAT's edges are binary and its Link page is not an edge |
| G-2 | Non-layered edges | needed by ANT | ANT has one pre-categorical class; SCAT derives one chain of layers in the TBox and the loader. Caveat: at `d71b34e` the committed cases use only part of the declared edge properties |
| G-3 | Case and perspective scoping | needed by ANT | Every ANT record is scoped; SCAT has one graph per vault, and `perspective` does not occur in the code |
| G-4 | Waivers | needed by ANT | ConstraintWaiver is append-only and not allowed for Tier 1; SCAT has no waiver anywhere. Caveat: no waiver instance is committed |
| G-5 | Completeness beyond one record's shape | needed by ANT | Reference resolution, connectivity and coverage; SCAT has them as code rules, not declared data |
| G-6 | Nesting of process machines | not needed | ANT has no lifecycle; the nesting requirement comes from prior art (Q2), not from ANT |
| G-7 | Topological completeness (closure across process records) | unknown | Evidence is from prior art only (section 12.1) |
| G-8 | Frame-neutral identity shared across scopes | needed by ANT | ADR-0003 and a Tier-1 guard; follows from G-3 |
| G-9 | A status that is domain content, not process state | needed by ANT | `hasStatus` is a claim about a field; a field named status is not evidence of X_P (AC-9) |
| G-10 | Tiered severity, tier-bound waivability, advisory tier on the ontology itself | needed by ANT | Three tiers and a lint run on the ontology graph |
| G-11 | Permissions and write authority held outside the tool | needed by ANT | Harness allow and deny lists; SCAT's decider is recorded, not checked |
| G-12 | Propose without applying | needed by ANT | Dry run default and a review artefact; SCAT has plan mode for merge and rename only |
| G-13 | Atomic apply | not needed | ANT commits candidate by candidate; the base's own rule is stronger than ANT's practice (AC-8) |
| G-14 | External material with content-hash provenance | needed by ANT | Domain content plus a front-end; no base amendment |

G-1 to G-6 are the six candidates of the scope; G-7 to G-14 are further gaps found by reading ant-rdf. The verdict tables in `gaps.csv` and `ant-findings.md` agree (compared by script, item 12.12).

### 6.2 The narrative finding (R-8)

**Finding** (`ant-findings.md` section 2): the record type that tells edges is **domain vocabulary**, not base vocabulary. Supported by two pairings only.

- SCAT: Narrative is a page type beside the node types with domain fields (`claim_type`, `kind`, `attributed_to`; `scat:ontology/scat.ttl:179-185`, `234-247`); its table format sits in the page contracts and `tbox.py:22-29` (`C-019`). The code reaches it generically as "the one page type that tells edges" (`scat:src/scat_tools/tbox.py:176-179`), though `"narrative"` remains hard-coded in about 55 lines.
- An edge has no existence apart from its tellings: the loader keeps a map from edge key to tellings (`scat:src/scat_tools/graph.py:641-708`, `C-045`), and the edge's status is derived from them (`C-044`).
- ANT has no such record. ANT splits what SCAT's Narrative combines into four: Inscription (source), Perspective and Practice (the reader), Characterization (the claim), Network (the summary) (`ant:ontology/material-semiotics-core.ttl:47-51`, `92-96`, `181-185`, `477-483`).
- What both share, and what a base could hold, is the relation "an item is asserted by records, each tied to who made them, with a derived aggregate status". That is the seam candidate AC-5, not a finding: only two pairings are tested.

## 7. OD-9: the lighter ANT process practice

From ant-rdf's practice, with sources in `ant-findings.md` section 3 (no ontology is designed here; D-5 does that).

- **Ingest loop:** parse notes with a YAML `ant:` block into candidates; always write a review document; a dry run stops there; on the commit flag write each candidate through the creators the other front-ends use (`ant:src/ant_rdf/ingest.py:89-164`). The skill adds an explicit "yes, commit these" before commit (`ant:.claude/skills/ant-ingest/SKILL.md:15`, `36-40`).
- **The ethnographer confirms:** only in prose and harness. The confirmation leaves no artefact (`ant:src/ant_rdf/cli.py:872`, `ant:CLAUDE.md:64`, `ant:.claude/settings.json:13`).
- **Tiered severity:** Tier-1 breaks the exit code; Tier-2 warns, and breaks under `--strict`; Tier-3 is lint, on the ontology (`ant:src/ant_rdf/verify.py:1-12`, `407-457`; G-10).
- **Append-only waivers:** by `waive add`, with a justification the ethnographer gives verbatim; refused for Tier-1; an expiry lapses it (`ant:src/ant_rdf/verify.py:208-214`, `395-398`; G-4). Append-only is by convention: one file per date and target.
- **Harness-level permissions:** allow and deny lists and a four-tier care text (`ant:.claude/settings.json:4-69`, `ant:CLAUDE.md:59-67`; G-11).
- **Ontology change:** one sentence stated for confirmation, a diff, validation, one atomic change, an ADR (`ant:.claude/skills/ant-gvrn/SKILL.md:24-38`; AC-10).

**States implied** (none stored by ant-rdf as process state except the waiver and the written Turtle): of an ingest batch, proposed, reviewed, confirmed, committed, returned for revision; of a finding, surfaced, waived, lapsed; of a waiver, recorded, expired; of an ontology change, stated, confirmed, applied, recorded. **Roles implied:** ethnographer, facilitator or assistant (scribe), the mechanism (CLI and CI), maintainer, harness operator.

**Open points the sources leave for D-5**: whether a confirmation is a recorded signature; whether batch state is stored; who may append a waiver; what enforces the care rules beyond the harness.

## 8. Input coverage

Files cited: `notes/inputs/commonality-review-process-logic.md`, `notes/inputs/trade-study-abstract-vs-fork.md`, `notes/inputs/prior-art-survey.md`.

### 8.1 K1 to K7 against SCAT's code (R-9)

Source: `commonality-review-process-logic.md` section 5. Detail and cites in `ant-findings.md` section 4.

| K | Supported by SCAT's code as read? | Where it falls short |
|---|---|---|
| K1 lifecycle with loops; status independent of stage | **Partial** | stage and status are independent and the stage is data (`T-059` to `T-065`, `O-036`); the loops are prose, the coding loop inside `code` |
| K2 transition tuple; only listed transitions; detect advises | **Supported, decider unenforced** | any non-empty `by` is accepted (`O-049`, `P-37`) |
| K3 only humans attest | **Partial** | the server refuses `done` (`P-1`); no record of who set a status |
| K4 verification machine, validation human; severity = f(tier, status); waivers | **Partial** | severity by status is in code (`K-021`); no waiver (G-4) |
| K5 one canonical store; derived views; attributable writes | **Partial** | the Markdown vault is canonical; status, edge and page writes carry no author; only a stage move records `set_by` |
| K6 destructive or bulk change planned, human applies | **Supported for merge and rename** | no split operation exists although the prompt names one (`O-007`) |
| K7 domain ontology a parameter; change is a governed transition | **Partial for the first half, no for the second** | TBox loaded once at import (`C-074`); nothing governs a TBox change |

Of the variation points of section 3 of the review, five (stage machine, status vocabulary, conformance engine, canonical store, waivers) are confirmed by the two pairings (`ant-findings.md` section 4); the others (unit that gets attested, completeness rule, roles) were not tested row by row, and completeness is touched by G-5 and G-7. Its four gaps map to G-4, G-6 (with OD-9), G-7 and G-11 (with K3). The trade study (`trade-study-abstract-vs-fork.md`) is cited as the source of option C and is not tested here; its count of 15 transitions is older than the lifecycle block (item 12.8).

### 8.2 The six prior-art questions (R-9)

The prior art is tested, not paired. Read directly: eBike's `esf` types, config and deontic header (`ebike@69ceceb`) and CAIE's open concern 43 (`caie-spec@cc4dc4b docs/guarantees.md:80`); the rest is by the survey; `gds-core` was not read (`ant-findings.md` section 5).

| Q | Answer (summary) |
|---|---|
| Q1 loop shape and gate outcomes as base mechanism, stages, roles and statuses as parameters | Supported by one framework in code and two by survey; the pairings differ only in the stage set, roles and which outcomes they use |
| Q2 nesting of process machines | Evidenced in prior art; not required by SCAT or ANT (G-6); later, not first release |
| Q3 admissibility as data, typed refusals, only person predicates attest | Admissibility as data holds in eBike, SCAT and ANT over different axes; recorded refusals only in dsg (survey); "only person predicates attest" is stated, enforced in neither beyond refusal (K3, G-11) |
| Q4 coupling constraints, starting from `requiredFrom` | Real in both pairings; SCAT has several (section 4), ANT needs one of its own (AC-4) |
| Q5 completeness as its own check | Needed for cross-record rules by both pairings (G-5); the closure form is evidenced only in CAIE (G-7, unknown) |
| Q6 neither store nor engine hard-wired | The two pairings differ on both axes; the prior art that fixes them does so by choosing RDF; see TS-1, TS-2 |

## 9. Proposed amendment candidates and trade-study candidates

### 9.1 Amendment candidates (R-10)

Candidates only. `MISSION.md` is unchanged by WP1 (`git diff` of `MISSION.md` across WP1 is empty; check in section 12 report). Each names the mission item it would touch.

| id | Need | Evidence | Mission item touched |
|---|---|---|---|
| AC-1 | The domain-ontology contract allows a record carrying several typed references, resolved and checked by the base | G-1 | G2, D-2, R-3 |
| AC-2 | The edge model has no built-in chain of layers; a pairing may declare heterogeneous edge types | G-2 | G2, D-2, D-5; the non-goal "generality beyond the two pairings" |
| AC-3 | A scope (case, perspective) is a dimension of the domain state, with per-scope checks and a cross-scope identity rule | G-3, G-8 | Purpose (X_D), G2, R-6 |
| AC-4 | A waiver is a process record that changes which conformance results are reported: a coupling X_P -> X_D that ANT needs | G-4, Q4 | Purpose (X_P), mission R-11, G4 |
| AC-5 | A base-level seam for "an item asserted by records, with who asserted it and a derived aggregate status" | section 6.2, `C-044` | Agent's defaults ("narrative"), G1, mission R-11 |
| AC-6 | Severity tiers with a tier-to-waivability rule, and an advisory tier on the ontology itself | G-10 | R-3, D-2 |
| AC-7 | The permission construct is declarable as data that a harness enforces; the decider checked or its absence stated; a recorded signature optional | G-11, K2, K3 | Purpose ("identity-and-permission construct"), R-2 |
| AC-8 | Plan mode (propose without applying) and atomic apply as general action semantics | G-12, G-13, K6 | Purpose (check, apply, check the result), D-3 |
| AC-9 | A pairing declares which fields are X_P; a field's name is not evidence | G-9 | Purpose (OD-8 wording), mission R-11 |
| AC-10 | A change to the domain ontology is itself a governed action | K7 | G2 (assembly checks), Non-goals |

### 9.2 Trade-study candidates (R-11)

Candidates; none is a choice. Alternatives and evidence are in `ant-findings.md` section 7.

| id | Question | Alternatives worth studying | Evidence bearing |
|---|---|---|---|
| TS-1 | Conformance engine | SHACL via an existing validator; rule catalogue in code; a mixture with one declared rule form | ANT's tiers are SHACL with custom reference code beside it (G-5, G-10); SCAT's rules are registered functions with fixes and severity by status (`K-021`); a coupling such as `requiredFrom` must be expressible (X-1 to X-12); reuse as is (mission R-12) |
| TS-2 | Canonical store | Markdown vault with derived graph; deterministic Turtle per scope; quad store graph per scope; event log with projections | SCAT edits by hand and rereads on each call; ANT forbids hand edits of Turtle; who may write (G-11), scopes (G-3), attribution of writes (K5) |
| TS-3 | Serialization | frontmatter plus Markdown tables; deterministic Turtle; another declared exchange form | diff-ability, round trip and determinism; ANT's byte determinism is CI-enforced |
| TS-4 | Where process state lives | a separate file; fields in the record; records in the store; version-control history | OD-8 independence of X_P (section 4.2, item 9), attributable writes (K5), two clones moving a stage |

This record makes no choice among the four (storage is D-6; the engine is mission R-12).

## 10. Proposed glossary additions (R-13)

`glossary.yaml` is unchanged. Terms this record needed that it lacks:

| Term | Proposed sense |
|---|---|
| telling | A record in which an item is asserted, with who asserted it (SCAT's narrative; ANT's characterization) |
| scope | A case or perspective in which records are read |
| waiver | A human-justified, append-only exception to a conformance finding |
| review artefact | What a dry run emits for a human to read before commit |
| cross term | Any place where X_P changes what is valid in X_D, or the reverse; a coupling constraint is a declared cross term (this record's own working term, section 4) |
| process-state factor / X_P | Already in `glossary.yaml` under "state space"; a separate entry may help |

Glossary terms used in their senses here: mechanism, policy, domain ontology, process ontology, coupling constraint, state space, admissible action, trajectory, pairing.

## 11. Input list for the work breakdown

These are inputs (constraints, risks, candidate seams, spikes needed). None is a work package; sizing and order are the breakdown's.

| # | Input | Kind | From |
|---|---|---|---|
| 1 | The base needs an ordered status set and a "required from status s" constraint kind; today the code compares status by equality (`done`, `stub`) and ignores the ordering in the TBox | constraint | X-1 to X-12, T-034, T-050, K-054, K-072 |
| 2 | The severity ladder is generic, the list of rules that follow status is pairing data (eleven rules, plus the rule that applies only from `done`) | candidate seam | X-13, X-14, X-17 to X-22, K-021, P-8, P-19 |
| 3 | A transition guard hook is needed whose predicate runs the domain checker (the done guard) | constraint | X-30, X-31, P-2, P-3 |
| 4 | An action × status admissibility table, with a declared exemption (merge and rename keep a `done` narrative's status), replaces four hard-coded refusals | candidate seam | X-23 to X-28, P-21 to P-27, O-058, O-086 |
| 5 | The checker must run under a hypothetical status (the as-done evaluation) | constraint | X-15, X-16, K-002, K-015 |
| 6 | The status vocabulary, the initial status and the status-bearing page types move from the domain TBox and from code literals into the process ontology; SCAT's behaviour is the oracle | constraint | X-37 to X-39, T-024, T-033 to T-036, P-30 to P-32, O-097, AC-9 |
| 7 | The derived edge status is a cross term (now `X-42`); the SCAT pairing must reproduce it, and it is the first test of the AC-5 seam | constraint | X-42, C-044, C-045, AC-5 |
| 8 | The stage engine is already generic; `READING`, `STAGE_TOOLS`, `UNKNOWN`, `FILE` and the consent protocol are the coded parts to carve out as pairing data or declare mechanism; their class disagrees across parts | candidate seam | O-036 to O-038, O-044, P-33, P-34, P-35, T-058 |
| 9 | The decider of a transition is recorded, not checked; a pairing that needs enforcement needs a contract for it | risk | O-049, P-37, K2, K3, AC-7, G-11 |
| 10 | Detect predicates need a reader function the pairing supplies; the contract must say so | constraint | O-003 to O-005, X-35, P-29, T-066 |
| 11 | `merge` and `rename` duplicate the trial-in-a-copy and the write; one transactional apply is a candidate seam, tied to plan mode and atomic apply | candidate seam | O-068, O-077, O-058, G-12, G-13, AC-8 |
| 12 | The domain contract as SCAT's code has it assumes binary layered edges, one graph and one chain of layers; ANT needs n-ary records, non-layered edges and scopes; the graph loader and the TBox's layer derivation are the places that carry the assumption | risk | G-1, G-2, G-3, G-8, AC-1 to AC-3, C-008, C-043, C-045 |
| 13 | Waivers and tiered severity are new to the base: a waiver is a process record that changes what a check reports | constraint | G-4, G-10, AC-4, AC-6, K-021 |
| 14 | Narrative stays domain vocabulary; the "asserted by records with provenance" relation is a seam to test against both pairings | candidate seam | AC-5, C-043, C-044, G-1 |
| 15 | Prompts and fix texts hold role voice and domain guidance in the same constants; templates must separate them | risk | O-007, O-009, P-42 to P-52, K-049, K-109 |
| 16 | The CLI and MCP front-ends are mixed: gating by command name sits in the CLI and in `stage.py` | candidate seam | C-002, O-025, X-33, O-044 |
| 17 | The checks hold completeness, dangling-link and whole-vault rules as code; ANT needs these as data a second pairing can state | constraint | G-5, K-056, K-064, K-090 |
| 18 | Permissions as data a harness enforces (ANT) against permissions enforced by the server (SCAT) | constraint | G-11, AC-7, P-1, O-025 |
| 19 | Process-state placement and its storage need a recorded trade study before any storage work | spike | TS-1 to TS-4, AC-10, X-38 |
| 20 | G-7 (topological completeness) is unknown; a spike settles whether the ANT process ontology records a confirmation | spike | G-7, G-6, section 12.1 |
| 21 | The ANT process ontology (D-5) is written from the practice in section 7; its open points feed D-5 | constraint | G-4, G-10, G-12, G-13, G-14 |
| 22 | The regression oracle: the eleven BY_STATUS rules, the done locks and the done guard are each behaviours the SCAT pairing must reproduce | constraint | X-13, X-23 to X-31, K-021 |
| 23 | Plots, reports, views and matrices are domain; they stay in the SCAT pairing and need no base work beyond the parameters | constraint | C-011, C-015, C-023, C-036 |
| 24 | The mixed row line splits are approximate where split by sentence; before a module is sized for splitting, recheck its line ranges | risk | C-008, C-015, C-019, K-006, O-036 |

## 12. Open items and unknowns

### 12.0 Resolved during execution

Found when this record was first written, fixed in the parts afterwards (merged from `dev`), kept here as a trail:

| Item | Resolution |
|---|---|
| Derived edge status absent from the coupling inventory (was 12.4) | Row `X-42` added (`graph.py:543-551`, X_P -> X_D); coupling rows now 42 |
| `contracts/examples/README.md` had no row (was 12.6) | Row `T-206` added; examples now 20 rows; classification total 518 |
| Direction convention not stated | Stated in `coupling-policy.md` (item 12.5 stays open for the stray labels) |
| Direction labels on `T-001`, `T-023`, `T-040`, `T-050`, `T-167` (was 12.5) | Now X_P -> X_D; the prose of `notes-checks.md` and of row `K-055` still says X_D to X_P (not a direction field) |
| Count of `"done"` literals | Stated as 23 nodes on 22 distinct lines (an AST count; the earlier "22 lines" is the same set) |

### 12.1 Unknown verdict

**G-7** (topological completeness: every attested item names the guidance version it was judged against). ANT has no process record to close over; the evidence for the need is from prior art only (CAIE concern 43; `commonality-review-process-logic.md` gap 3). **What would settle it:** a statement of whether the ANT process ontology records any attestation (the ethnographer's confirmation of a batch) as a record, and if so whether it names the shapes version it was confirmed against. Routed to the breakdown as a spike (input 20) and to D-5.

### 12.2 STAGE_TOOLS: mechanism, process or policy

Three parts and the survey disagree. The survey lists `STAGE_TOOLS` (`stage.py:34`) as policy to remove because it duplicates `lifecycle.md:50` (`stage_tools`). `P-33` keeps it as **mechanism** (the two tools are the stage machinery; the defect is the duplication). `O-037` classes `stage.py:32-34`, which contains it, as **process**. `T-058` classes the data side (`lifecycle.md:50`) as mechanism. **What would settle it:** a reading of what the base must provide: if the base owns the two stage tools, `P-33` and `T-058` stand and `O-037` is split (`FILE` and `UNKNOWN` against `STAGE_TOOLS`); if a pairing supplies them, `STAGE_TOOLS` is process data. Not settled here.

### 12.3 Overlay rows against classification rows

Rows in the policy and coupling parts classify the same lines at a finer grain than the classification rows. Where a classification row is wholly one class and the overlay row is `mixed` (or the reverse), the two disagree on the class of the same range. The disagreements found by comparing line ranges (`P-`/`X-` row against overlapping `C-`/`K-`/`O-`/`T-` rows):

| Overlay | Classification | Same lines |
|---|---|---|
| `P-9`, `X-15` mixed | `K-015`, `K-016` process | `checks/ctx.py:139-152` |
| `P-17` mixed | `K-078` process | `checks/frontmatter.py:143-176` |
| `P-29` mixed | `O-004` process, `O-005` mechanism | `mcp_server/detects.py:11-37` |
| `P-30`, `X-10` mixed | `C-071` mechanism | `tbox.py:213-218` (line 217 is the process literal) |
| `P-33` mechanism | `O-037` process | `stage.py:34` (item 12.2) |
| `P-42` mixed | `O-009` process | `prompts.py:5-34` |
| `P-45`, `P-46`, `P-47` mixed | `O-013`, `O-014`, `O-015` domain | `prompts.py:76-122` (the last two lines of each are process) |
| `P-48` process | `K-049` domain | `checks/attribution.py:50-77` (role name in a message) |
| `P-50` process | `K-109` domain | `checks/table.py:148-153` |
| `X-16` mixed | `K-005` process | `checks/run.py:88-97` |
| `X-38` mixed | `T-033` to `T-036` process | `scat.ttl:271-295` (the field itself is domain) |

These are differences of grain, not obviously errors; the effect is that a count taken from the classification rows alone understates the process content inside domain-classed rows. **What would settle it:** the assembly script's report of overlaps; the breakdown should size from the finer (overlay) class where they differ.

### 12.4 Derived edge status

Resolved during execution; see 12.0.

### 12.5 Direction labels

Resolved during execution; see 12.0. Remaining wording only: `notes-checks.md` (a notes file, not a row) and the prose of row `K-055` still say "X_D to X_P"; no direction field is affected.

### 12.6 `README.md` of the examples

Resolved during execution; see 12.0.

### 12.7 `lifecycle.toml` is not in the repository

The stage store is evidenced by code and the contract, not by an instance (section 3.4). The mission and OD-8 treat the stage as its own file. **What would settle it:** a sample stage file in the examples, or a note that the shape is `stage.py:91-111` and `lifecycle.md:242`.

### 12.8 Transition count

`trade-study-abstract-vs-fork.md` says 15 transitions; the lifecycle block has 20 (L1 to L20, `T-067` to `T-086`). The input is the older text; this record uses 20.

### 12.9 Narrative literal count

`ant-findings.md` gives 55 lines of the literal `"narrative"` by a grep; `notes-core.md` lists them by module. These are not the same measure (the grep counts all of `src/scat_tools`; the notes list the core modules). The R-3 term check (U7) is the check of record. Not reconciled here.

### 12.10 Approximate line ranges

For `mixed` rows split by sentence inside a function, the line range is checked to lie in the file, not to be exact (`coupling-policy.md` caveats). `prompts.py` is covered by section, not by occurrence.

### 12.11 Prior art partly by survey

Q1 to Q6 rest in part on the survey alone (CAIE, dsg-governed-system) and `gds-core` was not read. Nothing here treats the prior art as a pairing. **What would settle it:** reading those repositories, if the breakdown needs more than Q1 to Q6 give.

### 12.12 The two gap tables

`gaps.csv` and the verdict table in `ant-findings.md` give the same fourteen verdicts (compared by script when this record was written; the output is in the unit report).

### 12.13 G-13 not needed, yet AC-8

G-13 is "not needed by ANT", but AC-8 (atomic apply) is proposed from the base's own rule that an admissible action keeps the model in the state space or is refused (mission R-3 and Purpose). The verdict is about ANT; the candidate is about the base. Not a conflict, but the breakdown should not read G-13 as dropping atomicity.

### 12.14 The assembled files and the check scripts

`docs/d1-classification.csv`, `docs/d1-coupling-policy.csv` and `docs/d1-gaps.csv` are assembled from the parts by `docs/d1-checks/assemble.py`. Ids are carried over unchanged. Section 1 counts were recomputed from the parts after the last change and did not move (518 classification rows; 42 coupling; 54 policy).

`docs/d1-checks/run_all.sh`, run at the time of this edit, printed:

```
PASS  assemble
PASS  schema
PASS  coverage
PASS  terms
PASS  resolve
PASS  coupling
PASS  policy
PASS  gaps
PASS  gap-refs
PASS  breakdown
```

These cover R-1 to R-8 and R-12 (module coverage, term literals, path and line resolution, coupling and policy inventories, gap evidence, ids). The record's own id check (every C-, K-, O-, T-, X-, P-, G-, AC-, TS- id exists in the parts) is a separate script, reported with the unit.

### 12.15 What the scripts do not cover

R-9 (inputs), R-10 (`MISSION.md` unchanged), R-11 and R-13 are inspection items, not scripted here.
