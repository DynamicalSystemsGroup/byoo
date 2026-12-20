# TS-5: the records store, its layout, its serialisation and the command's interface

Question: TS-5
Script: ts5_scoring.py
Decision: pending

Status: a study for the ACE. It recommends and records no decision. Prepared 2026-12-20 (WP5d unit U3). Weights and scores are the analyst's proposals. The ACE's decision is recorded in `work-packages/WP5d-decisions.md` (the three TS-5 rows of Sun 20 Dec 2026, 17:55) and summarised under "Decision" at the end of the Recommendation; the header keeps `Decision: pending`, as the checker requires of a study, which records no decision.

## Question and scope

WP5d keeps process records (X_P: status changes, sign-offs, waivers, renames) in a store beside the pages, one scope per vault, as D-6 option (iv-a) says (TS-2 B with TS-4 R). This study scores the three choices of the store that are hard to undo once a vault holds records and two clones have merged them (WP5d R-2, goals G1 and G2, mission R-12):

- **(a) The Turtle layout of the store.** Where the records sit in files: one canonical file rewritten on append; one append-only file merged by git with a union rule; one file per record; ant-rdf's layout as it is, one file per date and target; one sorted file with a sorting merge driver (left unmeasured by U1 and measured here); one file sorted by id alone.
- **(b) The serialisation.** What writes the bytes: rdflib's Turtle serializer as it is; ant-rdf's writer; a writer of our own; a line-based form.
- **(c) The command's interface.** How callers append and check: subcommands of the base's own `python -m byoo.records`; a subcommand of SCAT's `scat`; an MCP tool; a Python API with a thin command.

**Logical requirements scored against** (functional and logical level, from `work-packages/WP5d-scope-of-work.md`; WP5d R-n means that package's requirement n, as against `mission R-n`): R-3 append-only and attributed; R-4 deterministic bytes and ids; R-5 two clones merge without manual editing; R-6 each kind validated, a one-element list stays a list; R-7 reconciliation; R-8 adoption leaves pages alone; R-9 the status write path and its failure states; R-13 determinism of the structure export, read here as the same bar for the store (no blank node, the same bytes from any process) and the same writer family where that is cheap; and, for (c) only, R-10 and R-17 (the API for part (c)'s ledger, the command) with R-14 (base independence), which the command question touches directly. R-11, R-12 and R-15 appear where a choice affects the join, the location or what SCAT's users notice.

**How the three studies relate.** (a) is scored first. (b) is scored second, under the leading layout of (a), as TS-4 was under TS-2: a per-record layout makes the lines changed per append matter little, a single-file layout makes it decisive, and the study shows the result under both (block `ts5b-conditional`). (c) does not depend on (a) or (b). Each ends in a recommendation; the three recommendations are consistent with one another and with the defaults of the scope (`<vault>/.byoo/`, `python -m byoo.records`), which stand until the ACE decides.

**Findings of U1's review folded in** (`spikes/wp5d/README.md`, "Flags for TS-5 and for the build"):

| # | Finding | Where this study handles it |
|---|---|---|
| 1 | Contributor pages (6 of 210) have no node in the export, so records about them do not join to X_D | outside the three choices: the store holds a subject as an opaque string whatever its type, and all layouts store and merge such records the same way; the join gap belongs to U5 and U7 (or to the export) |
| 2 | `via`, the actor's source, must be inside the record id or dropped, else one id can carry two byte sequences | a rule of the serialisation: the id is computed over exactly the fields the file holds (recommendation (b)); every layout and writer here was measured with ids that cover all fields |
| 3 | A sorting merge driver is unmeasured and is the one candidate that keeps a single sorted file with default merge semantics | measured here (spike M1, alternative L5) |
| 4 | rdflib turns `Z` timestamps into `+00:00`, so an id recomputed from reparsed values breaks | measured here (writers spike); the criterion "exact round trip" (C2 of (b)) scores it, and the recommendation writes `at` and `expires` as plain string literals |
| 5 | The same page set to different statuses in two clones conflicts on the page's `status:` line whatever the layout | git on pages, outside TS-5's layout choice: no layout of the store can change it, and it is not scored |
| 6 | Clock skew between clones, concurrent renames, rebase workflows and more than two clones are unmeasured | a rebase of one commit (R1) and three clones (S4) are measured here; clock skew, concurrent renames, longer rebases and more than three clones remain unmeasured, listed under Robustness |

Terms are those of `glossary.yaml` (page, vault, store, process record, X_D, X_P, pairing, mechanism, policy). This study builds on TS-1 to TS-4: TS-2 and TS-4 put process records in a deterministic Turtle store (the store this study lays out), TS-3 compared serialisations of the whole model (this one compares writers for the store), and TS-1's engine reads the graph the store joins (X-38: status values are domain, status itself is process state; AC-10: a change to the form is itself a governed change, so reversibility counts).

## Desk research

Evidence read or measured for this study, accessed 2026-12-20.

**What U1 measured** (`spikes/wp5d/results.md`, section 6, run on 71 pages and 66 records): two real clones each append and commit, then `git merge`; 10 trials per cell. S1 different subjects, S2 the same subject from the same head (a fork), S3 a byte-identical record in both. Single files sorted and rewritten conflicted in 10 of 10 trials of S1 and S2 (`blocks-single-sorted`, `lines-single-sorted`; rdflib's serializer 8 of 10 in S1); appended single files with `merge=union`, one file per record, and ant-rdf's layout with union had 0 conflicts in S1 to S3; ant-rdf's layout as it is conflicted in 10 of 10 trials of S2. Every clean merge kept every record with no duplicate id. Loading 1000 records took 0.12 to 0.16 s from one file, 0.25 s from ant-rdf's layout and 0.57 s from one file per record (section 7). The merged bytes of union layouts depend on the merge direction.

**What this study measured** (two scratch spikes under `spikes/wp5d/ts5/`, quoted in full in `spikes/wp5d/ts5/results.md`):

*Spike M1, the sorting merge driver and the rest of the layouts.* `merge_trials.py` (with `sortdriver.py`) makes a scratch origin with 66 records, one line each, two or three fresh clones, each appending and committing, then merges with git 2.50.1, with `GIT_CONFIG_GLOBAL` and the system config disabled. It adds to U1's scenarios S4 (three clones, one record each, merged one after the other) and R1 (as S1, but the second clone rebases onto the first) and adds three variants: records sorted by id alone (`sorted-by-id`), a sorting merge driver (`sorted-driver`, 30 lines in `sortdriver.py`: it unions the records of both sides by id, refuses on one id with two byte sequences, and sorts by time and id) and the same files in a clone that has not configured the driver (`sorted-nodriver`, the case of every fresh clone, since git keeps a driver's definition in `.git/config` and not in the tracked `.gitattributes`). Command: `uv run python spikes/wp5d/ts5/merge_trials.py` (about 6 minutes). Output (conflicts in 10 trials; every clean merge held every appended record and had no duplicate id):

| variant | git setting | S1 | S2 | S3 | S4 | R1 | same bytes after merging in either direction |
|---|---|---|---|---|---|---|---|
| sorted-default | none | 10 | 10 | 0 | 10 | 10 | not applicable (all conflicted) |
| sorted-by-id | none | 1 | 0 | 0 | 2 | 1 | 10 of 10 clean merges |
| sorted-driver | `merge=byoosort` committed, driver in `.git/config` of each clone | 0 | 0 | 0 | 0 | 0 | 10 of 10 |
| sorted-nodriver | `merge=byoosort` committed, no driver in the clone | 10 | 10 | 0 | 10 | 10 | not applicable (all conflicted) |
| append-union | `merge=union` committed | 0 | 0 | 0 | 0 | 0 | 0 of 10 |
| per-record | none | 0 | 0 | 0 | 0 | 0 | 10 of 10 |
| ant-date-target | none | 0 | 10 | 0 | 0 | 0 | 10 of 10 clean merges |
| ant-union | `merge=union` committed | 0 | 0 | 0 | 0 | 0 | 10 of 10 |

Reading. (1) The sorting driver closes the gap U1 left: with the driver configured a single sorted file merges with 0 conflicts in every scenario, including a rebase and three clones, and gives the same bytes either way. (2) The driver exists only where it is configured: a fresh clone conflicts as often as no driver at all (10 of 10), because git keeps the definition in `.git/config` or `~/.gitconfig` and not in the repository (git-scm, gitattributes). `init` can set it in the clone where it runs; it cannot reach the next clone. Hosted merges do not run custom drivers (GitLab issue 18830). (3) Sorted by id with one line per record, the single file conflicted in 4 trials of 50 (S1 1, S4 2, R1 1 of 10 each), never in S2: git conflicts only when two inserts meet at one place, so the rate falls as the file grows and is not zero. (4) One file per record, appended union and union with ant-rdf's layout had 0 conflicts in all five scenarios. (5) Union merges give the same records but, for the single appended file, different bytes by merge direction (0 of 10 equal), as in U1.

*Spike M2, the serialisers.* `writers.py` writes the same 66 StatusChange records and one Waiver whose note holds quotes, a backslash, tab, newline, CRLF, accents, CJK and an emoji, with four writers (rdflib's `turtle`, also `longturtle` and sorted `nt` as variants; ant-rdf's `write_turtle` reproduced in three lines, not imported; our block writer; our line writer). Command: `uv run python spikes/wp5d/ts5/writers.py`. Output (rdflib 7.6.0):

| writer | `at` as | bytes at 67 records | distinct outputs over 5 hash seeds and shuffled input | reparsed records equal the written ones | ids recomputed from reparsed values equal | write, parse, write gives the same bytes | lines changed by appending one record |
|---|---|---|---|---|---|---|---|
| rdflib serializer as it is | xsd:dateTime | 12647 | 1 | no | no | yes | 6 |
| rdflib serializer as it is | plain string | 11304 | 1 | yes | yes | yes | 6 |
| rdflib longturtle | xsd:dateTime | 13039 | 1 | no | no | yes | 8 |
| rdflib longturtle | plain string | 11699 | 1 | yes | yes | yes | 8 |
| sorted N-Triples (rdflib nt, lines sorted) | plain string | 28907 | 1 | yes | yes | yes | 5 |
| ant-rdf write_turtle | xsd:dateTime | 12647 | 1 | no | no | yes | 6 |
| ant-rdf write_turtle | plain string | 11304 | 1 | yes | yes | yes | 6 |
| own block writer | plain string | 11305 | 1 | yes | yes | yes | 6 |
| own line writer | plain string | 9878 | 1 | yes | yes | yes | 1 |

A typed instant written `2026-12-20T13:00:00Z` is read back by rdflib as `2026-12-20T13:00:00+00:00`. Reading. (1) Every writer is deterministic over five hash seeds and shuffled input once records are named (no blank node). (2) The `Z` problem (U1's finding) is the typed literal, not the writer: with `at` and `expires` as plain strings every writer round trips exactly, including the hostile string, and an id recomputed from reparsed values equals the written id; with xsd:dateTime neither rdflib's serializer nor ant-rdf's does. (3) ant-rdf's normalisation changes nothing on rdflib's output. (4) Appending one record changes 6 lines in the block forms and 1 in the line form. (5) `longturtle`, rdflib's form for version control (added in 6.1.1), changes more lines, and its author says its sorting is not fully deterministic yet (rdflib-dev thread). Sorted N-Triples is 2.6 times larger and splits a record over seven lines.

*Spike M3, one file per record at scale.* `load_scale.py` writes N one-record files in the decided form (rdflib's serializer, typed `xsd:dateTime` instants) into a scratch git repository, commits them, and times parsing every file into one rdflib Graph (three runs) and `git status` and `git add -A` on the clean tree. Command: `uv run python spikes/wp5d/ts5/load_scale.py`. Output of one run (times are machine-dependent: this run was taken at a load average of about 60 on a shared machine; read them as an order of magnitude):

| records (files) | parse every file into one Graph, 3 runs | git status, clean tree | git add -A, nothing changed |
|---|---|---|---|
| 1000 | 0.41 s, 0.53 s, 0.54 s | 44 ms | 32 ms |
| 5000 | 7.23 s, 6.95 s, 7.12 s | 51 ms | 64 ms |
| 10000 | 5.92 s, 7.41 s, 11.89 s | 85 ms | 79 ms |

Reading. Git is not the cost: `git status` and `git add -A` stay under 0.1 s at 10 000 files. Loading is: the first run here (also loaded) gave 4.0 to 5.7 s at 5000 files, the fresh reviewer of the first commit measured 1.4 to 1.9 s for 5000 files on another run, and U1's 0.57 s per 1000 extrapolates to about 2.9 s. The first draft of L3's revisit trigger, "load time of the store exceeds 1 second at 5000 records", is therefore **met** on every run, on both machines; the ACE rescaled it (see Decision), and this measurement informed the rescaling. The scores are not changed: L3's C5 (read and reconcile cost) was already 3 on the 0.57 s per 1000 figure and 10 000 records was marked unmeasured; it is now measured, loaded and noisy.

**What ant-rdf does** (reference checkout `ant-rdf@d71b34e`). Waivers are written by `ant waive` (`create_waiver`) to `instances/waivers/<date>-<slug>.ttl`, one file per date and target slug, and its IRI is `waivers/<date>/<slug>`. The file is written by `write_turtle` with `Path.write_text`, so a second waiver of one target on one day replaces the first. ant-rdf's CLAUDE.md forbids hand edits of Turtle and makes the CLI the only writer. Its dates are `xsd:date` (day granularity); the store's `at` is to the second. Layout and writer are therefore ANT's practice but not append-only as written.

**What git does.** `merge=union` is a built-in low-level driver that takes lines from both sides; its page warns that it tends to leave added lines in random order. A custom driver is defined in `.git/config` or `$HOME/.gitconfig`, never in `.gitattributes`, and is run as `driver %O %A %B`, exiting 0 for a clean merge. Praqma's driver and GitLab issue 18830 show the usual workaround (a setup script copies the definition into `.git/config`) and the limit (merge requests do not use custom drivers). GitHub's web merge: a community request to honour `merge=union` (opened 2021-12-24, still open, last comment 2026-10-02) quotes a 2017 GitHub Support reply that user-defined attributes are not considered; whether that is still so in 2026 is not measured here, since it needs a hosted repository. This repository merges `dev` into `main` by pull request (AGENTS.md).

**What SCAT offers for the command.** `scat` is an argparse CLI (`scat_tools.cli:main`, with `--json` and exit 0 or 1 from `result.ok`); every `scat` command is checked against the stage's admissibility table first (`stage_refusal`). Measured on this checkout: `admissibility().check("records", stage=...)` is refused at each of three stage names tried (`coding`, `review`, `unknown`) as `action records ... required: a declared action` (cause `undeclared`), so a new `scat` command is refused until the process instance declares it, a table that WP5a owns and WP5d does not edit. SCAT's MCP server (`scat-mcp`, FastMCP) already has `set_status`, with no actor argument; `mcp` is an optional extra of scat-tools pinned `>=1.2,<2`, not a dependency of byoo (whose only dependency is pyshacl), and the current `mcp` is 2.4.0 (2026-12-18), the latest 1.x release being 1.30.0 of 2026-09-07.

**Considered and not scored.** Sorted N-Triples as a line-based form (measured above, a variant of W4 with seven lines per record); JSON lines (not Turtle, so against WP5d R-12); `git notes`, TerminusDB and Dolt (TS-2 considered the last two as stores; none is a layout of Turtle files); a binary store (TS-2 C, not mergeable by git); other git merge-driver tools (only the Praqma driver and the gnulib pattern were looked at; no survey was made). Not searched: other RDF serializers in Python beyond rdflib.

Stability records (access date 2026-12-20, from the pages listed under Sources). A candidate that misses a threshold is marked, not excluded; thresholds are those of TS-3 (a release within 12 months, a commit within 6 months, an OSI-approved licence, an adopter beyond the authors) and are the ACE's to change.

| Alternative | Released | Maintained | Licensed | User base | Accessed | Install |
|---|---|---|---|---|---|---|
| L2 git union merge | stable tag v2.56.1 (2026-10-23, as recorded in TS-2) and a v2.98.0-rc2 pre-release tag; 2.50.1 used for the spikes | pushed 2026-12-20 | GPL-2.0 (as recorded in TS-2); use in a public repository is unaffected | the standard tool of every repository here; 64,859 stars on the mirror | 2026-12-20 | n/a |
| L4 ant-rdf's layout and waiver writer | no release: 0.1.0, tags are checkpoints (MARKED) | last push 2026-09-16 | Apache-2.0 for code (LICENSE-CODE) | 3 stars; no user beyond us (MARKED) | 2026-12-20 | n/a |
| W1 rdflib's Turtle serializer | 7.6.0 on 2026-02-13; 47 releases, 7.5.0 on 2025-11-28 | pushed 2026-12-20 | BSD-3-Clause | 2,582 stars; 20,283,029 downloads in the last month; a pySHACL dependency and already a dependency of this workspace | 2026-12-20 | `uv run --with rdflib==7.6.0 python -c "import rdflib"` |
| W2 ant-rdf's writer | no release: 0.1.0 (MARKED); `write_turtle` is 10 lines over rdflib | last push 2026-09-16 | Apache-2.0 for code | 3 stars; no user beyond us (MARKED) | 2026-12-20 | n/a |
| I2 SCAT's `scat` | no release: 0.2.0.dev0 at ae1ba7d, releases list empty (MARKED) | last push 2026-12-07 | no licence file and none reported by GitHub (MARKED) | 0 stars; no user beyond us (MARKED) | 2026-12-20 | n/a |
| I3 an MCP tool | mcp 2.4.0 on 2026-12-18; 74 releases; 2.3.0 on 2026-10-02 | pushed 2026-12-20 | MIT | 25,208 stars; 389,423,298 downloads in the last month | 2026-12-20 | `uv run --with mcp==2.4.0 python -c "import mcp"` |

## Alternatives

### (a) The layout of the store

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| L1 | One canonical file `.byoo/records.ttl`, records sorted by time and id, rewritten on append, git's default merge | own code; git 2.50.1 | build |
| L2 | One append-only file, new records at the end, git's built-in `merge=union` committed in `.gitattributes` | git 2.50.1 | reuse as is |
| L3 | One file per record, `.byoo/records/<id>.ttl`, never rewritten | own code; git 2.50.1 | build |
| L4 | ant-rdf's layout as it is: one file per date and target, `<date>-<slug>.ttl`, written by its writer | ant-rdf 0.1.0 at d71b34e | reuse as is |
| L5 | One canonical sorted file with a sorting merge driver named in `.gitattributes` and configured in each clone | own driver (spike); git 2.50.1 | build |
| L6 | One file, one line per record, sorted by id alone (hash order), git's default merge | own code; git 2.50.1 | build |

L4 with `merge=union` (U1 `ant-date-target-union`, measured above as `ant-union`) merges with no conflict but keeps ant-rdf's overwriting writer, so it is not a separate alternative: the merge setting is L2's, the layout is L4's, and the overwrite is the point of L4's scores. The seeds of WP5d R-2 are all kept: one canonical file rewritten on append (L1), one append-only file with a union rule (L2), one file per record (L3), ant-rdf's layout as it is (L4) and the sorting driver U1 left unmeasured (L5); L6 is added because the spike showed that a single file sorted by hash order almost never conflicts, which makes it the cheapest layout that is neither union nor a driver.

### (b) The serialisation (scored second, under the leading layout)

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| W1 | rdflib's Turtle serializer as it is (`Graph.serialize(format="turtle")`) | rdflib 7.6.0 | reuse as is |
| W2 | ant-rdf's writer (`write_turtle`: rdflib's serializer, then right-stripped lines and one trailing newline) | ant-rdf 0.1.0 at d71b34e, with rdflib 7.6.0 | reuse as is |
| W3 | A writer of our own, one block per record, predicates in sorted order, own escaping | own code | build |
| W4 | A line-based form: one statement per record, still valid Turtle | own code | build |

The four seeds of WP5d R-2 are kept. Sorted N-Triples and `longturtle` are measured above and are variants of W4 and W1.

### (c) The command's interface

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| I1 | Subcommands of the base's own `python -m byoo.records`, the command being the interface | own code | build |
| I2 | A subcommand of SCAT's `scat` (`scat records ...`) | scat-tools 0.2.0.dev0 at ae1ba7d | reuse as is |
| I3 | An MCP tool in SCAT's `scat-mcp` server | scat-tools 0.2.0.dev0 at ae1ba7d, with mcp 2.4.0 current | reuse as is |
| I4 | A Python API in `byoo.records`, with `python -m byoo.records` as a thin command over it | own code | build |

I1 and I4 both end in the command the scope names as its default; they differ in what callers depend on. I1 makes the command the contract (an in-process caller goes through `main(argv)` or a subprocess). I4 makes functions the contract and the command a shim, which is what WP5d R-10 needs for part (c)'s ledger adapter and for SCAT's `set_status` hook.

## Criteria and weights

Gates: (1) every alternative must store records that rdflib parses as Turtle (WP5d R-12); (2) every alternative must carry UTF-8 text, quotation marks, backslashes and control characters in a record's free text without loss (a note or a justification); (3) for (c), every alternative must offer one path that appends and none that edits or removes (WP5d R-3). The spikes show that (1) and (2) hold for every layout and writer; (3) holds for each interface by construction. None is eliminated.

The weights are the analyst's proposals, each with its reason, and are the ACE's to change. Each sub-study's weights sum to 1.

### (a) Layout criteria

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| C1 | Merges in a clone with committed settings only (WP5d R-5) | 0.20 | other | mission R-11, TS-4 | R-5 is the requirement that failed in U1 for 3 of 8 layouts, so the largest weight |
| C2 | Merges where the setting is not honoured: a fresh clone, a hosted merge (WP5d R-5) | 0.10 | other | mission R-7, TS-2 | a layout that merges only where a setting is present or a server honours it is a latent failure; weighted below C1 because hosted behaviour is partly unmeasured |
| C3 | Same bytes after either merge direction (WP5d R-4, R-13) | 0.10 | other | mission R-7, TS-3 | R-4 asks for byte identity and the export is held to the same bar |
| C4 | Append-only, and a change shows in git (WP5d R-3) | 0.07 | other | mission R-11, TS-4 | R-3 is held by the id hash and `check --since` whatever the layout, so git's help is a second line of defence |
| C5 | Read and reconcile cost (WP5d R-7) | 0.06 | other | mission G3, mission R-11 | sizes are small (a few hundred to a few thousand records) and U1 measured every load under 0.6 s per 1000 |
| C6 | Write path, adoption and failure (WP5d R-8, R-9) | 0.07 | other | mission G3, mission R-11 | `init` and every status change write; failure states must stay flaggable |
| C7 | Fit to SCAT: location, readable diff, nothing else noticed (WP5d R-12, R-15) | 0.10 | oracle | mission G3, mission R-4 | SCAT's users should notice only the new records and one check |
| C8 | Fit to ANT: waivers as ant-rdf keeps them (WP5d R-10) | 0.06 | ant | mission G4, mission R-5 | ANT is the second pairing and uses the store with no change to the base, but the layout is not what ANT needs most |
| C9 | Reuse, stability and maintenance | 0.12 | reuse | mission R-12 | reuse is the first answer; code of ours and per-clone steps are costs |
| C10 | Reversibility | 0.12 | reversibility | mission R-12, AC-10 | a layout is hard to undo once clones hold it; this is the point of a trade study |

### (b) Serialisation criteria (weights under a per-record layout)

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| C1 | Deterministic bytes, no blank node (WP5d R-4, R-13) | 0.18 | other | mission R-7, TS-3 | the store and the export are held to byte determinism |
| C2 | Exact round trip of every written value, so an id recomputes (WP5d R-4, R-6) | 0.22 | other | mission R-11, TS-3 | an id that cannot be recomputed from the file breaks the since check and the altered-record check (U1 Q3k) |
| C3 | A small line change per append, so merges and reviews stay small (WP5d R-5) | 0.06 | other | mission R-7 | low under a per-record layout, where each record is its own file; 0.16 under a single file (block `ts5b-conditional`) |
| C4 | A person reads one record in a diff (WP5d R-12) | 0.12 | other | mission R-7, TS-3 | the definition of good says a person reads the diff |
| C5 | Fit to ANT: the same Turtle ANT's tools write (WP5d R-10) | 0.08 | ant | mission G4, mission R-5 | ANT's own tools write through one serializer |
| C6 | Fit to SCAT: one family with the export, one graph for the join (WP5d R-11, R-13) | 0.08 | oracle | mission G3, mission R-4 | SCAT's export is written by rdflib's serializer |
| C7 | Reuse, stability and maintenance | 0.16 | reuse | mission R-12 | reuse first; a writer of our own is code to test and keep |
| C8 | Reversibility | 0.10 | reversibility | mission R-12, AC-10 | leaving a writer should not rewrite the store for another tool's reasons |

### (c) Command criteria

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| C1 | Usable by a person, a script and a hook: exit codes, usage text (WP5d R-17) | 0.16 | other | mission R-9, mission R-11 | R-17 is the requirement of the command |
| C2 | One append path with no edit or remove, callable in process by SCAT's write path and WP5c's adapter (WP5d R-3, R-10) | 0.18 | other | mission R-11, TS-4 | R-3 and R-10 need one path and a function to call |
| C3 | Base independence, and an ANT pairing with no change to the base (WP5d R-14) | 0.16 | ant | mission R-1, mission R-5 | the base holds no pairing code and ANT runs on it unchanged |
| C4 | Typed refusals in the found, where, required form, testable without a process (WP5d R-6, R-9) | 0.10 | other | mission R-3, mission R-9 | refusals are checked by test-first requirements |
| C5 | Fit to SCAT: its users notice only the file and one check (WP5d R-15) | 0.10 | oracle | mission G3, mission R-4 | G7 of the scope |
| C6 | Reuse, stability and maintenance | 0.10 | reuse | mission R-12 | reuse first; dependencies of the base count double |
| C7 | Reversibility | 0.10 | reversibility | mission R-12, AC-10 | a public command or tool name is hard to withdraw |
| C8 | The actor and the time come from the person's own environment (WP5d R-17) | 0.10 | other | mission R-11 | flag, `BYOO_ACTOR`, git config, the OS user, in the caller's shell |

## Scores and reasons

Scores are integers 1 to 5, higher better. A reason that says "unmeasured" is a score from reasoning or from a source, not from a run.

### (a) The layout

<!-- scores:begin -->
| Criterion | Weight | L1 One canonical file, sorted and rewritten on append, default merge | L2 One append-only file, git union merge | L3 One file per record | L4 ant-rdf's layout as it is, one file per date and target | L5 One sorted file with a sorting merge driver | L6 One file sorted by id alone, default merge |
|---|---|---|---|---|---|---|---|
| C1 Merges in a clone with committed settings only (WP5d R-5) | 0.200 | 1: as one line per record it conflicted in 10 of 10 trials of S1, S2, S4 and R1 (spike M1); U1 had 10 of 10 as blocks and 8 of 10 as rdflib's serializer in S1: both clones insert at the end of the sort | 5: 0 conflicts in S1 to S4 and R1, every record kept, no duplicate id, S3's identical record once (U1 section 6; spike M1); the setting is one committed `.gitattributes` line | 5: 0 conflicts in all five scenarios (U1 S1 to S3; spike S4 with three clones, R1 with a rebase), every record kept, no setting | 2: different subjects merge (0 conflicts in S1, S4, R1), but the same subject on one day conflicted in 10 of 10 trials (spike S2; U1 Q6c), and S2 is the case R-5 says must merge | 4: 0 conflicts in S1 to S4 and R1 with the driver configured, every record kept (spike M1); R-5 wants a committed setting and git cannot commit a driver definition, so one step per clone remains | 3: 1 conflict in 10 trials in S1, 2 in S4, 1 in R1, 0 in S2 (spike M1): one when two inserts meet at one place, so the rate falls as the store grows but is never 0; R-5 says without manual editing |
| C2 Merges where the setting is not honoured: a fresh clone, a hosted merge (WP5d R-5) | 0.100 | 1: no setting to miss and none that helps: it conflicts wherever git merges text | 3: a fresh clone honours it with no configuration (the spike's clones were fresh), but GitHub's web merge ignores user attributes (2017 staff reply quoted in community discussion 9288, open, last comment 2026-10-02), while GitLab issue 18830 implies, without stating it, that GitLab reads the built-in union and not custom drivers; today's GitHub behaviour is unmeasured, it needs a hosted repository | 5: no attribute or driver is needed, so a fresh clone, a hosted merge and CI behave as a local merge; the same bytes at the same path merge once (U1 S3) | 3: needs no setting, and fails only in the same-day fork case, wherever git merges | 1: a fresh clone has the attribute but no driver and conflicted in 10 of 10 S1 trials (spike, `sorted-nodriver`); hosted merges do not run custom drivers (GitLab issue 18830; the GitHub reply in discussion 9288) | 3: the same rate with no setting anywhere, and no worse in a hosted merge |
| C3 Same bytes after either merge direction (WP5d R-4, R-13) | 0.100 | 5: a rewrite from the sorted record set gives one output over 5 hash seeds (writers spike) and the same bytes when two clones hold the same records (U1 S3, 10 of 10) | 3: the same records but not the same bytes: 0 of 10 equal after merging in the two directions (spike M1; U1 Q6g), so the file is not canonical until rewritten and R-4 asks for byte identity | 5: the same bytes in both directions in 10 of 10 trials (U1 section 6; spike M1) | 4: the same bytes in both directions in 10 of 10 where it merges (spike M1), if one writer owns a file | 5: the same bytes in both directions in 10 of 10 (spike M1): canonical because the driver sorts | 5: the same bytes in both directions in 10 of 10 clean merges (spike M1) |
| C4 Append-only, and a change shows in git (WP5d R-3) | 0.070 | 3: every append rewrites the whole file, so a faulty rewrite or a hand-resolved conflict can drop a record unseen by git; the id hash and `check --since` find it (U1 Q3j, Q3k) | 4: only ever adds lines, so a diff is a pure addition; git warns that union leaves added lines in random order, harmless for a set read in (at, id) order; a removed record is found by `check --since` | 5: a record's file is never rewritten: git shows only added files, and `git diff --diff-filter=M` over the directory is a one-line tamper check, beside the id hash | 2: ant-rdf's writer rewrites the file (`write_text`), so a second waiver of one target on one day replaces the first (verify.py lines 220 to 239, serialize.py lines 341 to 352): as it is, it is not append-only | 3: the driver rewrites the file inside the merge, so a driver bug drops records without a conflict; the id hash and the since check find it afterwards | 3: as L1: a whole-file rewrite |
| C5 Read and reconcile cost (WP5d R-7) | 0.060 | 5: one parse of one file: 0.12 to 0.16 s for 1000 records (U1 section 7) | 5: one file: 0.13 to 0.16 s for 1000 records (U1 section 7) | 3: one parse per file: 0.57 s for 1000 records against 0.13 s for one file (U1 section 7); 10 000 records unmeasured | 4: 68 files at 66 records, 0.25 s per 1000 records (U1 section 7) | 5: one file, as L1 | 5: one file, as L1 |
| C6 Write path, adoption and failure (WP5d R-8, R-9) | 0.070 | 3: an append reads and rewrites the file: 8 ms at 66 records, 150 to 250 ms at 1000 (U1 section 7), and a crash mid-write needs an atomic rename | 5: an append writes one line, under 1 ms at any size (U1 section 7); a crash leaves at most a partial last line | 5: an append creates one file, under 1 ms (U1 section 7), and creating a file is atomic | 4: an append writes one file, but the path needs the date and the target's slug | 3: an append reads and rewrites the file, as L1, and `init` must also configure git in every clone | 3: as L1 |
| C7 Fit to SCAT: location, readable diff, nothing else noticed (WP5d R-12, R-15) | 0.100 | 4: one file `.byoo/records.ttl`, the scope's default, in time order so a new record is at the end of the diff | 5: the scope's default file, read as a log, new records at the end of the diff | 3: `.byoo/` becomes a directory of about 68 files per vault after `init` (U1: 68 files, 19.8 KB at 66 records), not the one file of the scope's default; each file is plain Turtle; the file count in git status at 1000 or more is unmeasured | 2: files by date and by subject: 68 files at adoption, with history read across directories; ANT-shaped, not SCAT-shaped | 4: one file in time order, as L1, and a script that every person's git runs on each merge | 3: hash order: a new record lands anywhere in the file, so a diff is scattered and the file does not read as a log |
| C8 Fit to ANT: waivers as ant-rdf keeps them (WP5d R-10) | 0.060 | 3: one graph in one file reads like ant-rdf's graph but not its file-per-subject practice; the waiver shape is unchanged | 3: waivers sit in one file, not per date and target; ANT reads Turtle either way | 3: one record per file is nearer ant-rdf's file per subject than a single log is, but not its date and target names | 5: ant-rdf's own layout for waivers, `instances/waivers/<date>-<slug>.ttl` (verify.py line 238), so an ANT pairing's waivers are already in it | 3: as L1 | 3: as L1 |
| C9 Reuse, stability and maintenance | 0.120 | 4: no tool beyond git and our writer; but our code rewrites every record on every append | 4: git's built-in driver, no code of ours; git is maintained and ubiquitous; its page says not to use union without understanding the implications | 4: no tool and no setting; the path is the id; our code only creates files | 2: ant-rdf has no release (0.1.0, 3 stars) and its waiver writer needs a change to append; used as it is it overwrites | 2: we own a merge driver (30 lines here) that every clone needs on its PATH with a Python; git documents the definition as unshared (it lives in `.git/config`) and Praqma's driver ships a setup script for that | 4: no tool beyond our writer; it merges only because each record is one line, since a block of several lines meets another more often (unmeasured) |
| C10 Reversibility | 0.120 | 4: plain Turtle; any layout is a read and a write of self-contained records that keep their ids | 4: leaving is one `.gitattributes` line and one sort of the file; plain Turtle | 4: leaving is a concatenation of the sorted records into one file, a read and a write | 3: date and target are in every path; leaving is a read and a write of the same records | 3: leaving is a `.gitattributes` change and a rewrite, but a clone whose config names a missing script fails its merges | 4: as L1 |
<!-- scores:end -->

### (b) The serialisation, under the leading layout

<!-- ts5b-scores:begin -->
| Criterion | Weight | W1 rdflib's Turtle serializer as it is | W2 ant-rdf's writer | W3 A writer of our own, one block per record | W4 A line-based form, one statement per record |
|---|---|---|---|---|---|
| C1 Deterministic bytes, no blank node (WP5d R-4, R-13) | 0.180 | 4: 1 distinct output over 5 hash seeds with shuffled input, no blank node (writers spike); the order is rdflib's and unmeasured across rdflib versions, so an upgrade may change bytes | 4: the same output as W1 on our records after its whitespace and newline normalisation (writers spike: 1 distinct output, same size); it inherits W1's version dependence | 5: 1 distinct output over 5 hash seeds with shuffled input; we fix the bytes, so no library version moves them (writers spike) | 5: 1 distinct output over 5 hash seeds with shuffled input (writers spike); we fix the bytes |
| C2 Exact round trip of every written value, so an id recomputes (WP5d R-4, R-6) | 0.220 | 4: exact for quotes, backslash, newline, CRLF, tab, accents, CJK and an emoji when `at` is a plain string; a typed xsd:dateTime comes back as `+00:00`, so an id recomputed from reparsed values differs (U1 Q3k; spike), a trap that the plain string avoids | 3: exact on plain strings, as W1; but ant-rdf's own models write instants as xsd:dateTime and days as xsd:date (serialize.py, `_lit`), the path that loses the `Z` | 5: exact for every value tried, including the hostile string, with `at` and `expires` plain strings; ids recompute (writers spike) | 5: exact for every value tried with plain strings, as W3 (writers spike) |
| C3 A small line change per append, so merges and reviews stay small (WP5d R-5) | 0.060 | 3: appending one record changes 6 lines (writers spike); `longturtle` changes 8 | 3: 6 lines per record, as W1 | 3: 6 lines per record; with one record per file this does not matter, and under one file sorted by time it conflicts (U1 `blocks-single-sorted`, 10 of 10) | 5: 1 line per appended record (writers spike); one line per record sorted by id conflicted in 1 of 10 trials of S1 (spike M1), while blocks were measured only sorted by time, 10 of 10 (U1) |
| C4 A person reads one record in a diff (WP5d R-12) | 0.120 | 4: prefixes once at the top, one block per subject, predicates in rdflib's order | 4: as W1 | 5: one block per record with predicates in sorted order and fixed indentation: the block is the record | 3: valid Turtle, but a record is one line of 140 to 260 characters, hard to read in a diff |
| C5 Fit to ANT: the same Turtle ANT's tools write (WP5d R-10) | 0.080 | 4: the serializer ANT's tools use; the same 11304 bytes as ant-rdf's writer on our records (writers spike) | 5: it is ANT's own writer (`write_turtle`, serialize.py lines 341 to 352) | 3: valid Turtle that ant-rdf and rdflib parse, but not the bytes ANT's tools write | 3: valid Turtle that rdflib and ant-rdf parse; not the bytes ANT's tools write |
| C6 Fit to SCAT: one family with the export, one graph for the join (WP5d R-11, R-13) | 0.080 | 5: SCAT's export is written by the same serializer (`rdf.py` line 122), so store and export are one family and load into one graph | 4: the same family as the export, with ant-rdf's Pydantic models on the import path | 4: valid Turtle parsed by the same rdflib into the same graph; not the export's writer | 4: as W3 |
| C7 Reuse, stability and maintenance | 0.160 | 5: rdflib 7.6.0 (2026-02-13), BSD-3-Clause, 2,582 stars, pushed 2026-12-20, 20.3 million downloads in the last month, already a workspace dependency; no code of ours | 3: ant-rdf 0.1.0 has no release, 3 stars, last push 2026-09-16, Apache-2.0 for code; its writer is 10 lines, so the choice is a dependency on an unreleased package or a copy | 3: about 40 lines of our own, with escaping to test (quotes, backslash, control characters, non-ASCII measured once); nothing else to depend on | 3: about 25 lines of our own, with the escaping of W3 |
| C8 Reversibility | 0.100 | 3: valid Turtle any parser reads, but its bytes follow rdflib's version, so an upgrade or a move rewrites the store | 3: as W1, and a dependency on ant-rdf to undo | 5: we own the bytes, so the store never rewrites for another tool's reasons; leaving is a parse and a write | 5: we own the bytes; leaving is a parse and a write |
<!-- ts5b-scores:end -->

### (c) The command's interface

<!-- ts5c-scores:begin -->
| Criterion | Weight | I1 Subcommands of the base's `python -m byoo.records`, the command as the interface | I2 A subcommand of SCAT's `scat` | I3 An MCP tool | I4 A Python API, with `python -m byoo.records` as a thin command over it |
|---|---|---|---|---|---|
| C1 Usable by a person, a script and a hook: exit codes, usage text (WP5d R-17) | 0.160 | 5: a command is what R-17 describes: exit codes, usage text, runnable by hand, from CI and from a git hook | 3: argparse, `--json`, exit 0 or 1 as `scat set-status` has; but measured: any new `scat` name is refused at every stage as an undeclared action until the admissibility table declares it | 2: a client must speak MCP: no exit codes for a hook or CI, and no usage text beyond tool descriptions | 5: the thin command has the exit codes and usage text of I1 |
| C2 One append path with no edit or remove, callable in process by SCAT's write path and WP5c's adapter (WP5d R-3, R-10) | 0.180 | 2: callers inside Python would call `main(argv)` or a subprocess, and results come back as text; WP5c's ledger adapter wants a function | 3: SCAT's modules are functions (`scat_tools.set_status`), so SCAT code can call in process; the base has no path of its own for a pairing without SCAT | 3: a tool is a typed function in a server, but an in-process caller would not go through a server | 5: the API is the one path to append, has no edit or remove, and returns typed results; SCAT's `set_status` hook and WP5c's `ledger.py` call it in process (R-10 asks for it) |
| C3 Base independence, and an ANT pairing with no change to the base (WP5d R-14) | 0.160 | 5: in the base's own package, no SCAT import; any pairing runs the same command | 2: the command lives in `scat_tools`, so the base offers no command and an ANT pairing writes its own; the base is not wrong, but it cannot be run alone | 2: `mcp` is not a dependency of byoo (only pyshacl is); SCAT pins `mcp>=1.2,<2` as an optional extra while mcp 2.4.0 is current, so the base would take a second major version | 5: in the base, no SCAT import; the API and the command run for any pairing |
| C4 Typed refusals in the found, where, required form, testable without a process (WP5d R-6, R-9) | 0.100 | 3: refusals become exit codes and messages; a test can call `main(argv)` but parses text to assert a kind | 4: SCAT's results are documents (`ok`, `to_dict`) with refusals in the found, where, required form | 4: SCAT's server returns documents with refusals; testable through the tool function | 5: refusals are values or exceptions carrying found, where, required; the command maps them to exit codes; tests need no process |
| C5 Fit to SCAT: its users notice only the file and one check (WP5d R-15) | 0.100 | 4: SCAT calls the module, as the scope's default has it; SCAT's `--help` and stage table are untouched | 3: the natural place for SCAT users, but G7 says they notice only the file and one check; it needs edits to `cli.py` and to the stage table, neither in WP5d's blast table, and may change help output that SCAT's tests read (unmeasured) | 3: the server already has `set_status`, stage-gated; a records tool adds waivers and sign-offs for agents, and needs the stage table to declare it | 4: as I1: SCAT calls the API; nothing in SCAT's CLI changes |
| C6 Reuse, stability and maintenance | 0.100 | 5: argparse in the standard library, one surface to keep | 3: scat-tools has no release, no licence file and no user beyond us (TS-3's stability record; GitHub API 2026-12-20: 0 stars, no licence) | 3: mcp 2.4.0 (2026-12-18), MIT, 25,208 stars, pushed 2026-12-20, 389 million downloads in the last month, active, with a major version split from SCAT's pin | 4: standard library; two surfaces (API and command) to keep in step, one test of their parity |
| C7 Reversibility | 0.100 | 3: the flags become what scripts rely on, and the function behind them is shaped by argv | 2: a public `scat records` name is cheap to add and costly to move into the base later | 4: a tool is easy to add and to drop; nothing else depends on it | 4: the API is the contract, so the command or an MCP tool can be added or dropped without touching callers |
| C8 The actor and the time come from the person's own environment (WP5d R-17) | 0.100 | 5: runs in the person's shell, so flag, `BYOO_ACTOR`, git config and the OS user all resolve there | 4: the same environment sources as I1; the stage module keeps its own `set_by` convention to reconcile | 2: the server process, not the caller's shell, resolves the OS user and the git config, so the recorded actor is the server's unless the client passes it; unmeasured, reasoned from the design | 5: as I1: the command runs in the person's shell, and the API takes actor and time as arguments |
<!-- ts5c-scores:end -->

## Result

### (a) The layout

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| L1 One canonical file, sorted and rewritten on append, default merge | 3.06 | 5 |
| L2 One append-only file, git union merge | 4.17 | 2 |
| **L3 One file per record** | **4.32** | 1 |
| L4 ant-rdf's layout as it is, one file per date and target | 2.86 | 6 |
| L5 One sorted file with a sorting merge driver | 3.30 | 4 |
| L6 One file sorted by id alone, default merge | 3.56 | 3 |
<!-- result:end -->

### (b) The serialisation, under the leading layout

<!-- ts5b-result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| W1 rdflib's Turtle serializer as it is | 4.08 | 3 |
| W2 ant-rdf's writer | 3.54 | 4 |
| **W3 A writer of our own, one block per record** | **4.32** | 1 |
| W4 A line-based form, one statement per record | 4.20 | 2 |
<!-- ts5b-result:end -->

The serialisation scored again with the weights of a single-file layout:

<!-- ts5b-conditional:begin -->
If the layout is one of the single files (L1, L2, L5, L6) the line change per append decides merges and reviews, so C3 weighs more. With the weights C1 0.16, C2 0.20, C3 0.16, C4 0.10, C5 0.06, C6 0.06, C7 0.16, C8 0.10 the totals are: W1 3.96, W2 3.44, W3 4.18, W4 4.30. Winner: W4 A line-based form, one statement per record.
<!-- ts5b-conditional:end -->

### (c) The command's interface

<!-- ts5c-result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| I1 Subcommands of the base's `python -m byoo.records`, the command as the interface | 3.96 | 2 |
| I2 A subcommand of SCAT's `scat` | 2.94 | 3 |
| I3 An MCP tool | 2.78 | 4 |
| **I4 A Python API, with `python -m byoo.records` as a thin command over it** | **4.70** | 1 |
<!-- ts5c-result:end -->

## Robustness

### (a) The layout

<!-- robustness:begin -->
Winner at the base weights: L3 One file per record.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Merges in a clone with committed settings only (WP5d R-5): 0.00 L3
- C2 Merges where the setting is not honoured: a fresh clone, a hosted merge (WP5d R-5): 0.00 L2; 0.03 L3
- C3 Same bytes after either merge direction (WP5d R-4, R-13): 0.00 L2; 0.03 L3
- C4 Append-only, and a change shows in git (WP5d R-3): 0.00 L3
- C5 Read and reconcile cost (WP5d R-7): 0.00 L3; 0.13 L2
- C6 Write path, adoption and failure (WP5d R-8, R-9): 0.00 L3
- C7 Fit to SCAT: location, readable diff, nothing else noticed (WP5d R-12, R-15): 0.00 L3; 0.16 L2
- C8 Fit to ANT: waivers as ant-rdf keeps them (WP5d R-10): 0.00 L3; 0.46 L4
- C9 Reuse, stability and maintenance: 0.00 L3
- C10 Reversibility: 0.00 L3

Random weights (Dirichlet(1), 50000 draws, seed 0): L1 0.2%; L2 37.8%; L3 60.2%; L4 0.8%; L5 0.1%; L6 0.9%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): L1 0.0%; L2 35.9%; L3 62.9%; L4 0.0%; L5 0.1%; L6 1.2%.
Both perturbed (50000 draws, seed 2): L1 3.3%; L2 37.9%; L3 49.3%; L4 1.4%; L5 1.8%; L6 6.2%.

Most uncertain cell (L2 One append-only file, git union merge on C2 Merges where the setting is not honoured: a fresh clone, a hosted merge (WP5d R-5)), varied over 2 to 5:

| Score | L1 One canonical file, sorted and rewritten on append, default merge | L2 One append-only file, git union merge | L3 One file per record | L4 ant-rdf's layout as it is, one file per date and target | L5 One sorted file with a sorting merge driver | L6 One file sorted by id alone, default merge | Winner |
|---|---|---|---|---|---|---|---|
| 2 | 3.06 | 4.07 | 4.32 | 2.86 | 3.30 | 3.56 | L3 |
| 3 | 3.06 | 4.17 | 4.32 | 2.86 | 3.30 | 3.56 | L3 |
| 4 | 3.06 | 4.27 | 4.32 | 2.86 | 3.30 | 3.56 | L3 |
| 5 | 3.06 | 4.37 | 4.32 | 2.86 | 3.30 | 3.56 | L2 |

Also varied: L3 One file per record on C7 Fit to SCAT: location, readable diff, nothing else noticed (WP5d R-12, R-15), over 2 to 4:

| Score | L1 One canonical file, sorted and rewritten on append, default merge | L2 One append-only file, git union merge | L3 One file per record | L4 ant-rdf's layout as it is, one file per date and target | L5 One sorted file with a sorting merge driver | L6 One file sorted by id alone, default merge | Winner |
|---|---|---|---|---|---|---|---|
| 2 | 3.06 | 4.17 | 4.22 | 2.86 | 3.30 | 3.56 | L3 |
| 3 | 3.06 | 4.17 | 4.32 | 2.86 | 3.30 | 3.56 | L3 |
| 4 | 3.06 | 4.17 | 4.42 | 2.86 | 3.30 | 3.56 | L3 |

Also varied: L3 One file per record on C5 Read and reconcile cost (WP5d R-7), over 2 to 4:

| Score | L1 One canonical file, sorted and rewritten on append, default merge | L2 One append-only file, git union merge | L3 One file per record | L4 ant-rdf's layout as it is, one file per date and target | L5 One sorted file with a sorting merge driver | L6 One file sorted by id alone, default merge | Winner |
|---|---|---|---|---|---|---|---|
| 2 | 3.06 | 4.17 | 4.26 | 2.86 | 3.30 | 3.56 | L3 |
| 3 | 3.06 | 4.17 | 4.32 | 2.86 | 3.30 | 3.56 | L3 |
| 4 | 3.06 | 4.17 | 4.38 | 2.86 | 3.30 | 3.56 | L3 |

Also varied: L2 One append-only file, git union merge on C3 Same bytes after either merge direction (WP5d R-4, R-13), over 2 to 4:

| Score | L1 One canonical file, sorted and rewritten on append, default merge | L2 One append-only file, git union merge | L3 One file per record | L4 ant-rdf's layout as it is, one file per date and target | L5 One sorted file with a sorting merge driver | L6 One file sorted by id alone, default merge | Winner |
|---|---|---|---|---|---|---|---|
| 2 | 3.06 | 4.07 | 4.32 | 2.86 | 3.30 | 3.56 | L3 |
| 3 | 3.06 | 4.17 | 4.32 | 2.86 | 3.30 | 3.56 | L3 |
| 4 | 3.06 | 4.27 | 4.32 | 2.86 | 3.30 | 3.56 | L3 |

Also varied: L5 One sorted file with a sorting merge driver on C2 Merges where the setting is not honoured: a fresh clone, a hosted merge (WP5d R-5), over 1 to 3:

| Score | L1 One canonical file, sorted and rewritten on append, default merge | L2 One append-only file, git union merge | L3 One file per record | L4 ant-rdf's layout as it is, one file per date and target | L5 One sorted file with a sorting merge driver | L6 One file sorted by id alone, default merge | Winner |
|---|---|---|---|---|---|---|---|
| 1 | 3.06 | 4.17 | 4.32 | 2.86 | 3.30 | 3.56 | L3 |
| 2 | 3.06 | 4.17 | 4.32 | 2.86 | 3.40 | 3.56 | L3 |
| 3 | 3.06 | 4.17 | 4.32 | 2.86 | 3.50 | 3.56 | L3 |
<!-- robustness:end -->

Verdict (a): not robust. L3 leads L2 by 0.15 and wins 60.2% of random weightings (L2 37.8%). L2 leads if its score on C2 rises to 5 (4.37 against 4.32), which is what follows if GitHub's web merge is shown to honour `merge=union` (unmeasured), if the weight of C5 passes 0.13 or the weight of C7 passes 0.16; L4 leads only if the weight of C8 passes 0.46. L3's own cells that matter are C7 (the file count, 3 on reasoning, about 68 files a vault) and C5 (0.57 s per 1000 records): at 2 on either L3 still leads. The sorting driver (L5) does not lead on any single change tried (its C2 at 3 gives 3.50).

### (b) The serialisation

<!-- ts5b-robustness:begin -->
Winner at the base weights: W3 A writer of our own, one block per record.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Deterministic bytes, no blank node (WP5d R-4, R-13): 0.00 W3
- C2 Exact round trip of every written value, so an id recomputes (WP5d R-4, R-6): 0.00 W3
- C3 A small line change per append, so merges and reviews stay small (WP5d R-5): 0.00 W3; 0.11 W4
- C4 A person reads one record in a diff (WP5d R-12): 0.00 W4; 0.06 W3
- C5 Fit to ANT: the same Turtle ANT's tools write (WP5d R-10): 0.00 W3; 0.26 W1; 0.40 W2
- C6 Fit to SCAT: one family with the export, one graph for the join (WP5d R-11, R-13): 0.00 W3; 0.26 W1
- C7 Reuse, stability and maintenance: 0.00 W3; 0.25 W1
- C8 Reversibility: 0.00 W3

Random weights (Dirichlet(1), 50000 draws, seed 0): W1 25.9%; W2 3.7%; W3 33.4%; W4 37.1%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): W1 29.0%; W2 1.7%; W3 44.2%; W4 25.1%.
Both perturbed (50000 draws, seed 2): W1 29.2%; W2 8.4%; W3 30.0%; W4 32.4%.

Most uncertain cell (W1 rdflib's Turtle serializer as it is on C1 Deterministic bytes, no blank node (WP5d R-4, R-13)), varied over 3 to 5:

| Score | W1 rdflib's Turtle serializer as it is | W2 ant-rdf's writer | W3 A writer of our own, one block per record | W4 A line-based form, one statement per record | Winner |
|---|---|---|---|---|---|
| 3 | 3.90 | 3.54 | 4.32 | 4.20 | W3 |
| 4 | 4.08 | 3.54 | 4.32 | 4.20 | W3 |
| 5 | 4.26 | 3.54 | 4.32 | 4.20 | W3 |

Also varied: W3 A writer of our own, one block per record on C7 Reuse, stability and maintenance, over 2 to 4:

| Score | W1 rdflib's Turtle serializer as it is | W2 ant-rdf's writer | W3 A writer of our own, one block per record | W4 A line-based form, one statement per record | Winner |
|---|---|---|---|---|---|
| 2 | 4.08 | 3.54 | 4.16 | 4.20 | W4 |
| 3 | 4.08 | 3.54 | 4.32 | 4.20 | W3 |
| 4 | 4.08 | 3.54 | 4.48 | 4.20 | W3 |

Also varied: W4 A line-based form, one statement per record on C4 A person reads one record in a diff (WP5d R-12), over 2 to 4:

| Score | W1 rdflib's Turtle serializer as it is | W2 ant-rdf's writer | W3 A writer of our own, one block per record | W4 A line-based form, one statement per record | Winner |
|---|---|---|---|---|---|
| 2 | 4.08 | 3.54 | 4.32 | 4.08 | W3 |
| 3 | 4.08 | 3.54 | 4.32 | 4.20 | W3 |
| 4 | 4.08 | 3.54 | 4.32 | 4.32 | W3 |

Also varied: W1 rdflib's Turtle serializer as it is on C2 Exact round trip of every written value, so an id recomputes (WP5d R-4, R-6), over 3 to 5:

| Score | W1 rdflib's Turtle serializer as it is | W2 ant-rdf's writer | W3 A writer of our own, one block per record | W4 A line-based form, one statement per record | Winner |
|---|---|---|---|---|---|
| 3 | 3.86 | 3.54 | 4.32 | 4.20 | W3 |
| 4 | 4.08 | 3.54 | 4.32 | 4.20 | W3 |
| 5 | 4.30 | 3.54 | 4.32 | 4.20 | W3 |
<!-- ts5b-robustness:end -->

Verdict (b): not robust. W3 leads W4 by 0.12 and W1 by 0.24, and wins 33.4% of random weightings (W4 37.1%, W1 25.9%). W4 leads if W3's score on C7 falls to 2 (4.20 against 4.16), if the weight of C3 passes 0.11, or if the layout is a single file (4.30 against 4.18); W1 leads if the weight of C7 passes 0.25. W1's two cells that rest on reasoning, determinism across rdflib versions (C1) and the version dependence of its bytes (C8), are unmeasured: a test over five rdflib releases would settle them.

### (c) The command's interface

<!-- ts5c-robustness:begin -->
Winner at the base weights: I4 A Python API, with `python -m byoo.records` as a thin command over it.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Usable by a person, a script and a hook: exit codes, usage text (WP5d R-17): 0.00 I4
- C2 One append path with no edit or remove, callable in process by SCAT's write path and WP5c's adapter (WP5d R-3, R-10): 0.00 I4
- C3 Base independence, and an ANT pairing with no change to the base (WP5d R-14): 0.00 I4
- C4 Typed refusals in the found, where, required form, testable without a process (WP5d R-6, R-9): 0.00 I4
- C5 Fit to SCAT: its users notice only the file and one check (WP5d R-15): 0.00 I4
- C6 Reuse, stability and maintenance: 0.00 I4; 0.48 I1
- C7 Reversibility: 0.00 I4
- C8 The actor and the time come from the person's own environment (WP5d R-17): 0.00 I4

Random weights (Dirichlet(1), 50000 draws, seed 0): I1 4.2%; I2 0.0%; I3 0.0%; I4 95.8%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): I1 1.8%; I2 0.0%; I3 0.0%; I4 98.2%.
Both perturbed (50000 draws, seed 2): I1 13.8%; I2 0.2%; I3 0.4%; I4 85.6%.

Most uncertain cell (I4 A Python API, with `python -m byoo.records` as a thin command over it on C6 Reuse, stability and maintenance), varied over 3 to 5:

| Score | I1 Subcommands of the base's `python -m byoo.records`, the command as the interface | I2 A subcommand of SCAT's `scat` | I3 An MCP tool | I4 A Python API, with `python -m byoo.records` as a thin command over it | Winner |
|---|---|---|---|---|---|
| 3 | 3.96 | 2.94 | 2.78 | 4.60 | I4 |
| 4 | 3.96 | 2.94 | 2.78 | 4.70 | I4 |
| 5 | 3.96 | 2.94 | 2.78 | 4.80 | I4 |

Also varied: I1 Subcommands of the base's `python -m byoo.records`, the command as the interface on C2 One append path with no edit or remove, callable in process by SCAT's write path and WP5c's adapter (WP5d R-3, R-10), over 2 to 4:

| Score | I1 Subcommands of the base's `python -m byoo.records`, the command as the interface | I2 A subcommand of SCAT's `scat` | I3 An MCP tool | I4 A Python API, with `python -m byoo.records` as a thin command over it | Winner |
|---|---|---|---|---|---|
| 2 | 3.96 | 2.94 | 2.78 | 4.70 | I4 |
| 3 | 4.14 | 2.94 | 2.78 | 4.70 | I4 |
| 4 | 4.32 | 2.94 | 2.78 | 4.70 | I4 |

Also varied: I1 Subcommands of the base's `python -m byoo.records`, the command as the interface on C3 Base independence, and an ANT pairing with no change to the base (WP5d R-14), over 3 to 5:

| Score | I1 Subcommands of the base's `python -m byoo.records`, the command as the interface | I2 A subcommand of SCAT's `scat` | I3 An MCP tool | I4 A Python API, with `python -m byoo.records` as a thin command over it | Winner |
|---|---|---|---|---|---|
| 3 | 3.64 | 2.94 | 2.78 | 4.70 | I4 |
| 4 | 3.80 | 2.94 | 2.78 | 4.70 | I4 |
| 5 | 3.96 | 2.94 | 2.78 | 4.70 | I4 |

Also varied: I3 An MCP tool on C8 The actor and the time come from the person's own environment (WP5d R-17), over 2 to 4:

| Score | I1 Subcommands of the base's `python -m byoo.records`, the command as the interface | I2 A subcommand of SCAT's `scat` | I3 An MCP tool | I4 A Python API, with `python -m byoo.records` as a thin command over it | Winner |
|---|---|---|---|---|---|
| 2 | 3.96 | 2.94 | 2.78 | 4.70 | I4 |
| 3 | 3.96 | 2.94 | 2.88 | 4.70 | I4 |
| 4 | 3.96 | 2.94 | 2.98 | 4.70 | I4 |
<!-- ts5c-robustness:end -->

Verdict (c): robust. I4 leads I1 by 0.74 and wins 95.8% of random weightings and 85.6% when scores are perturbed as well; I1 leads only if the weight of C6 passes 0.48. No single cell change flips it.

**Unmeasured, and what each could change.** Clock skew between clones (renames are applied in time and id order, so skew can change how two concurrent renames resolve, and the sorted layouts' file order, not their content); concurrent renames; rebases of several commits and more than three clones (only a one-commit rebase and three clones were run); the GitHub web merge today (it decides L2's C2); the number of files in git at 1000 or more records (it bears on L3's C7 and C5: `git status`, clone and checkout time are unmeasured at that size); the stability of rdflib's output across versions (W1's C1 and C8); line-ending conversion on Windows (`core.autocrlf` can rewrite records and so their bytes; no layout was tried with it); non-ASCII subject names in file names (L3 and L4 name files by id and by slug, the first safe by construction); an MCP client's actor (I3's C8, reasoned from the design of the server). Findings 1 and 5 of U1's review are outside the layout and serialisation and are not scored.

Robustness verdict: not robust for the layout and the serialisation, robust for the command: L3 leads L2 by 0.15 and L2 takes the lead if the GitHub web merge honours union, if C5 weighs above 0.13 or C7 above 0.16; W3 leads W4 by 0.12 and W4 takes the lead if W3's reuse score falls to 2 or the layout is a single file; I4 leads I1 by 0.74 and only a weight of C6 above 0.48 flips it.

## Assumptions about the other studies

- **TS-2 and TS-4.** The store is deterministic Turtle per scope holding process records alone (TS-2 B, TS-4 R). If the ACE decides otherwise (a quad store, an event log), (a) and (b) fall away, and (c) stands. D-6's decision text fixes "a Turtle file per scope" and "appended by a command with actor and time"; a directory of files per scope is a reading of "a Turtle file" that the scope's defaults allow ("a layout of several files under `.byoo/`") and that the ACE confirmed; the places in the scope's text that follow from it are listed under the recommendation.
- **TS-3.** Deterministic Turtle is the serialisation TS-3 scored for the model as a whole; this study scores writers for the store inside that form. The measured finding that `at` must be a plain string to round trip applies to TS-3's B whatever the writer.
- **TS-1.** The engine reads a graph; a store of Turtle files joins with the export by parse, whatever the layout (WP5d R-11 reads the files in any order).
- **WP5a, WP5c, WP5e.** (c) assumes WP5c's `WaiverLedger` adapter is a thin layer over functions (WP5d R-10) and that WP5a's admissibility table is not edited by WP5d (I2 would need it edited). (a) and (b) are independent of them.
- **Git and the hosting.** (a) assumes each author works in a clone and merges with git or a rebase; GitHub's web merge for pull requests is the one hosted path the study could not measure.

## Recommendation to the ACE

This is a recommendation, not a decision: the ACE decides. The decision of TS-1 to TS-4 goes in `WP2-decisions.md`; this study's goes in `work-packages/WP5d-decisions.md`, and the decision section is to be decided by the ACE there.

**(a) Layout: L3, one file per record** (4.32; L2 4.17). It is the only layout with 0 conflicts in all five scenarios (two clones, the fork case, an identical record, three clones, a rebase) that needs no setting anywhere (L2 and L5 need one), so it merges the same in a fresh clone, in CI and in a hosted merge; it never rewrites a record, so `git diff --diff-filter=M` over the directory is a free tamper check beside the id hash; and the bytes are the same whichever clone merges. It costs about 68 files a vault after `init` at 66 records, 0.57 s to load 1000 records and a store that is a directory, not the one file of the scope's default. L2 is the runner-up and the right choice if the GitHub web merge is shown to honour union or the ACE wants one file. It rests on U1 section 6 and 7 and spike M1. **Sorting merge driver (L5): not recommended**, now measured: it works (0 conflicts in every scenario, same bytes either way) only where each clone has configured it; a fresh clone conflicts in 10 of 10 trials, and git cannot ship the definition in the repository.

**(b) Serialisation: W3, our own block writer, with `at` and `expires` as plain string literals** (4.32; W4 4.20, W1 4.08). One block per record, predicates in sorted order, own escaping, no blank node, the id computed over exactly the fields the file holds (finding 2). Plain-string instants round trip exactly under every writer measured (the `Z` finding) and compare as strings in the fixed width of UTC to the second. It costs about 40 lines of our code and its tests; the margin over reusing rdflib (W1) is small and rests on the unmeasured stability of rdflib's output across versions. If the ACE prefers no code of ours, W1 with plain-string instants is sound today. It rests on spike M2 and U1 Q3k.

**(c) Command: I4, a Python API in `byoo.records` with `python -m byoo.records` as a thin command** (4.70; I1 3.96). The API is the one append path (no edit, no remove), is what SCAT's `set_status` hook and WP5c's ledger adapter call in process, and keeps refusals typed; the command gives exit codes, usage text and the actor and time from the person's shell. No `scat` subcommand and no MCP tool: a new `scat` name is refused at every stage until WP5a's table declares it, scat-tools has no release or licence, and the `mcp` extra is pinned a major version behind. Either can be added later over the API as a separate amendment. It rests on the stage-gating measurement and the stability records above.

**What U4 to U7 take from this**, if the ACE agrees: files at `.byoo/records/<id>.ttl`, plus a marker file so that an empty store is tracked (U1 flag); no `.gitattributes` and no git setting; plain-string `at` and `expires`; `via` inside the id or dropped; R-12's test parses each file; reading sorts by time and id; `check --since` and the altered-record check stay as in U1. The scope's text that the layout changes is: R-12's "the file is plain UTF-8 Turtle that rdflib parses" and its test (`rdflib.Graph().parse` on a store), already amended by the PM; the default path `<vault>/.byoo/records.ttl` and "the file is tracked in git" (the scope's defaults); D-6's wording "a Turtle file per scope" (and the Purpose's "the Turtle store"); and R-8's "`init` creates the store", which needs a marker file so that an empty store is tracked (U1's flag). The scope's defaults already allow "a layout of several files under `.byoo/`", so the layout is inside them. The ACE records them with the decision. Where the ACE's decision differs from this paragraph (instants as typed `xsd:dateTime` in the `+00:00` form and rdflib's serializer, not plain strings and our own writer), the decision governs; see "Decision" below.

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| L1 One canonical file, sorted, rewritten | not recommended | scores 3.06, fifth: it conflicts in every scenario with two inserts (10 of 10 in S1, S2, S4 and R1), so it fails R-5, and a rewrite can drop a record unseen | the ACE rules that two clones never append concurrently, or a merge driver can be shipped inside the repository |
| L2 One append-only file, git union merge | not recommended | scores 4.17, second, 0.15 behind L3: it merges with one committed line and keeps one file, but its bytes depend on the merge direction and a hosted merge may ignore it | the GitHub web merge is shown to honour `merge=union` (it then leads, 4.37 against 4.32), or the ACE weights C7 above 0.16 or C5 above 0.13, or L3's own trigger (its row, below) is met |
| L3 One file per record | recommended | scores 4.32: 0 conflicts in all five scenarios with no setting, never rewritten, same bytes either way; costs files and 0.57 s per 1000 records (spike M3 puts loading at 1.4 to 7.2 s per 5000 files across runs on two machines, so the first draft's trigger of 1 s at 5000 records was already met and the ACE rescaled it) | revisit if loading a vault's records takes over 1 s at ten times the largest real vault's record count; WP5d-U5 measures that count on SCAT's sample vaults and states the figure, and loads all records once per check run, with no index |
| L4 ant-rdf's layout as it is | not recommended | scores 2.86, last: ANT's own layout, but the same subject on one day conflicts (10 of 10) and ant-rdf's writer overwrites, so it is not append-only | ant-rdf publishes a release whose waiver writer appends, or ANT's existing waivers must be read in place and the weight of C8 passes 0.46 |
| L5 One sorted file with a sorting merge driver | not recommended | scores 3.30, fourth: 0 conflicts and canonical bytes where configured, but a fresh clone conflicts (10 of 10) and hosted merges do not run it | git can ship a driver definition inside the repository, or hosted merges run drivers named in `.gitattributes`, and the ACE wants one canonical sorted file |
| L6 One file sorted by id alone | not recommended | scores 3.56, third: one conflict in 1 to 2 trials of 10 when two inserts meet, falling with size but never zero, against R-5's "without manual editing" | the ACE relaxes R-5 to allow a rare textual conflict, or a measurement at 5000 records shows a rate under 1 in 1000 |

### (b) Serialisation

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| W1 rdflib's Turtle serializer as it is | not recommended | scores 4.08, third: no code of ours and the export's own writer, but its bytes follow rdflib's version (unmeasured) and a typed instant loses its `Z` | a test over five rdflib releases gives identical bytes and the ACE prefers no writer of ours (it leads if the weight of C7 passes 0.25) |
| W2 ant-rdf's writer | not recommended | scores 3.54, last: the same bytes as W1 on our records, plus a dependency on an unreleased package | ant-rdf publishes a release and an ANT pairing must write bytes identical to ant-rdf's |
| W3 A writer of our own, one block per record | recommended | scores 4.32: exact round trip, fixed bytes, one readable block per record; about 40 lines to own. Its reuse score (C7) is 3, against W1's 5, and it leads W4 by only 0.12 and W1 by 0.24, so the lead is narrow (see the robustness verdict) | a defect in the escaping is found by a vault with unusual text, or the ACE picks a single-file layout (then W4 leads, 4.30 against 4.18) |
| W4 A line-based form, one statement per record | not recommended | scores 4.20, second: one line changed per append, but a 140 to 260 character line is hard to read in a diff | the layout becomes a single file, or reviewers do not need to read a record |

### (c) Command

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| I1 The command as the interface | not recommended | scores 3.96, second: R-17 exactly, but in-process callers go through argv or a subprocess | the API is not wanted, because WP5c's adapter and SCAT's hook call the command |
| I2 A subcommand of SCAT's `scat` | not recommended | scores 2.94: natural for SCAT's users, but refused at every stage until declared, outside WP5d's blast table, and tied to a package with no release or licence | scat-tools publishes a release with a licence and the ACE amends G7 to allow a new `scat` command (a thin one over the API) |
| I3 An MCP tool | not recommended | scores 2.78: for agents only, no exit codes, a server's environment for the actor, and `mcp` 2.x against SCAT's pin of 1.x | agents need to append waivers and sign-offs and the `mcp` pin is reconciled (then a layer over the API) |
| I4 A Python API with a thin command | recommended | scores 4.70: one append path, in-process callers, typed refusals, the command's exit codes and environment | the API grows past a few functions that the command does not use, or two surfaces drift (a parity test fails) |

### Decision

Recorded by the ACE in `work-packages/WP5d-decisions.md`, Sun 20 Dec 2026, 17:55. This study's scores and recommendation above are not changed by it; where they differ, the record governs. The losing options and their triggers are in the tables above, as before.

| Question | Recorded outcome | Against the study's recommendation | Trigger to revisit, as recorded or in the tables above |
|---|---|---|---|
| (a) Layout | L3, one file per record, under `<vault>/.byoo/records/`; the scope's text that changes with it: R-12's "the file is plain UTF-8 Turtle" and its parse test (a store is now a directory), the default path `records.ttl` and "the file is tracked", D-6's "a Turtle file per scope", and R-8's `init` (a marker file for an empty store) | the same | revisit if loading a vault's records takes over 1 s at ten times the largest real vault's record count; WP5d-U5 measures that count on SCAT's sample vaults and states the figure, and loads all records once per check run, with no index; and the triggers of L1, L2, L4, L5 and L6 in the table above |
| (b) Serialisation | W1, rdflib's Turtle serializer as it is (pinned by `uv.lock`), with instants as typed `xsd:dateTime` in the `+00:00` form rdflib reads back, so a value read back equals the value written and an id recomputes | departs: the study recommended W3 (4.32 against W1's 4.08). The record's basis: the result is not robust (random weights W4 37%, W3 33%, W1 26%); W1's one shortfall, exact round trip (C2), is the change of `Z` to `+00:00` of a typed instant, which the canonical form removes without dropping the type; with C2 at 5 W1 scores 4.30 against W3's 4.32; under L3 each record is written once and never rewritten, so rdflib's version dependence (C1, C8) touches only new files | W3, our own writer: a test that writes, reads and re-writes a record byte-identical under the locked rdflib fails, or an rdflib upgrade changes the bytes of a newly written record in a way that matters; and the triggers of W2 and W4 in the table above |
| (c) Command | I4, a Python API in `byoo.records` with `python -m byoo.records` as a thin command; no `scat records` command now (SCAT's write path calls the API; declaring a SCAT action for it is U7's to propose) | the same | the triggers of I1, I2 and I3 in the table above |

Two facts from this study bear on the departure in (b), neither changing a score: rdflib's constructor already writes a typed instant in the `+00:00` form (the file carries `+00:00` whether the caller wrote `Z` or not; spike M2), so the ids of U4 hash that form; and ant-rdf writes an aware datetime with Python's `isoformat`, which for UTC is the same form (`serialize.py`, `_lit`), so ANT's instants and the store's read alike. The ACE's test (write, read and re-write a record byte-identical under the locked rdflib) is the check of the one claim this study left unmeasured for W1, its stability across rdflib versions.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| The tables equal the script output | `uv run python docs/trade-studies/ts5_scoring.py --check` | pass |
| Sections, alternatives, stability, criteria, evidence ids, sources, recommendation, index | `uv run python docs/trade-studies/check_studies.py --root docs/trade-studies` | pass |
| The merge spike's output equals the quoted table | `uv run python spikes/wp5d/ts5/merge_trials.py` (about 6 minutes; trials are seeded) | pass at the time of writing, 2026-12-20; full output in `spikes/wp5d/ts5/results.md` |
| The writers spike's output equals the quoted table | `uv run python spikes/wp5d/ts5/writers.py` | pass at the time of writing, 2026-12-20 (times vary) |
| Stage gating of a new `scat` command | `uv run --package scat-tools python` over `scat_tools.mcp_server.stage.process_instance.admissibility().check("records", stage=...)` | refused as undeclared at each stage tried |
| Lint | `uv run ruff check .` and `uv run ruff format --check .` | pass |

## Sources

All accessed 2026-12-20. Tags are the alternative ids of the layout table (a); `general` is background to the whole study, and the note says which alternative of (b) or (c) a source bears on.

- [L1, L6] byoo@d08fe1f2:spikes/wp5d/results.md accessed 2026-12-20 - U1's measurements: sections 6 and 7, conflicts of the sorted single files and sizes and times
- [L1, L2, L3, L5, L6] https://git-scm.com/docs/gitattributes accessed 2026-12-20 - the union driver, custom drivers defined in .git/config, the %O %A %B call
- [L2, L5] https://github.com/orgs/community/discussions/9288 accessed 2026-12-20 - GitHub web merge and merge=union, open since 2021-12-24
- [L2, L3] byoo@d08fe1f2:spikes/wp5d/README.md accessed 2026-12-20 - U1's flags for TS-5 and its layout table
- [L3] https://git-scm.com/docs/git-diff accessed 2026-12-20 - the --diff-filter option used as the tamper check
- [L4] ant-rdf@d71b34e:src/ant_rdf/verify.py accessed 2026-12-20 - create_waiver writes instances/waivers/date-slug.ttl
- [L4] ant-rdf@d71b34e:src/ant_rdf/serialize.py accessed 2026-12-20 - write_turtle overwrites the file; instants as xsd:dateTime, days as xsd:date
- [L4] ant-rdf@d71b34e:src/ant_rdf/graph.py accessed 2026-12-20 - WAIVERS_DIR under instances
- [L4] ant-rdf@d71b34e:CLAUDE.md accessed 2026-12-20 - Turtle never hand-edited, the CLI is the only writer
- [L5] https://github.com/Praqma/git-merge-driver accessed 2026-12-20 - a merge driver needs a setup script because .git/config is not committed
- [L5] https://gitlab.com/gitlab-org/gitlab/-/issues/18830 accessed 2026-12-20 - custom merge drivers are not used during merge requests
- [general] https://pypi.org/pypi/rdflib/json accessed 2026-12-20 - W1 and W2: rdflib 7.6.0 of 2026-02-13, BSD-3-Clause, releases
- [general] https://api.github.com/repos/RDFLib/rdflib accessed 2026-12-20 - W1: pushed 2026-12-20, 2,582 stars
- [general] https://pypistats.org/api/packages/rdflib/recent accessed 2026-12-20 - W1: 20,283,029 downloads in the last month
- [general] https://groups.google.com/g/rdflib-dev/c/EUW2fawv4mw accessed 2026-12-20 - W1: longturtle added in 6.1.1 for version control, sorting not fully deterministic
- [general] https://api.github.com/repos/mzargham/ant-rdf accessed 2026-12-20 - W2 and L4: pushed 2026-09-16, 3 stars
- [general] scat-tools@ae1ba7d:src/scat_tools/cli.py accessed 2026-12-20 - I2: the argparse CLI, the stage gate before every command
- [general] scat-tools@ae1ba7d:src/scat_tools/mcp_server/stage.py accessed 2026-12-20 - I2 and I3: refusal_for, the admissibility check of a tool name
- [general] scat-tools@ae1ba7d:src/scat_tools/mcp_server/server.py accessed 2026-12-20 - I3: the FastMCP server and its set_status tool
- [general] scat-tools@ae1ba7d:src/scat_tools/rdf.py accessed 2026-12-20 - W1: the export is written by rdflib's serializer
- [general] scat-tools@ae1ba7d:pyproject.toml accessed 2026-12-20 - I2 and I3: version 0.2.0.dev0, the mcp extra pinned below 2, no licence field
- [general] https://api.github.com/repos/DynamicalSystemsGroup/scat-tools accessed 2026-12-20 - I2: pushed 2026-12-07, 0 stars, no licence reported
- [general] https://pypi.org/pypi/mcp/json accessed 2026-12-20 - I3: mcp 2.4.0 of 2026-12-18, MIT, 74 releases
- [general] https://api.github.com/repos/modelcontextprotocol/python-sdk accessed 2026-12-20 - I3: pushed 2026-12-20, 25,208 stars
- [general] https://pypistats.org/api/packages/mcp/recent accessed 2026-12-20 - I3: 389,423,298 downloads in the last month
- [general] https://api.github.com/repos/git/git accessed 2026-12-20 - L2: pushed 2026-12-20, 64,859 stars
