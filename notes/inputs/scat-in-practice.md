# SCAT in practice: what real use looked like

An abstract study, made at the chief engineer's direction of 21 Dec 2026 (`work-packages/MISSION-decisions.md`, "SCAT in practice"). It reads private vaults and their git histories, read only, and they stay private. This note carries **patterns only**: no names, quotes, page titles or content. The study's raw findings are kept outside the repository. Each finding carries its evidence strength.

**The corpus.**
- A small vault built in one day (177 commits).
- A large deliverable vault: about 1,800 pages and 1,100 statements, its history squashed to one commit.
- Scratch and unused twins of the deliverable vault.
- A working-notes area.
- A fork of scat-tools: 26 commits and about 9,800 added lines, later carried upstream as public PRs #32, #36, #37 and #38.

## 1. The workflow

- **Who acted (strong).** One git identity signed every commit, so the history cannot tell person from agent; the artefacts can. Agents did the bulk: drafting, extraction, coding, prose, report readings, tool code and overnight runs. One phase ran eight reader agents in parallel. The maintainer decided, reviewed, merged tool changes and made the final commit.
- **Small vault (strong).** Each narrative took two commits, the page with its account and then its edges. Synthesis was a long run of merges (24), renames (5) and consolidations (32). Each was followed by rewriting the cluster's prose and redrawing views, at about one commit per operation.
- **Large vault (medium).** Most of the work happened off the tool, in this order:
  1. transcription, then a notes package;
  2. narratives drafted by script;
  3. parallel agent extraction into staged files, with review sheets the maintainer marked up;
  4. trial vaults to calibrate the scheme, then an overnight second full coding;
  5. a report build, review sweeps and a scripted promotion.
- **Stages (strong).** In the large vault the stage never moved during the work; it was set once, at the end. In the small vault it moved four times, once backward to recode.
- **Statuses (strong).** Every page in both vaults ended at the first status, and none reached the top one. The chief engineer reads this as a **success**: under practical pressure, and with the human reluctance to call something done, the tool let people leave work in draft, which is what they wanted. It did not force progression.
- **Review and signing (strong).** There was no per-page sign-off. Review was a sweep producing flag lists (about 270 flags in eight categories, each with before and after). A check of report readings after a rebuild found 21 of 68 stale or wrong. The sign-off was one commit by the maintainer.

## 2. Data products

- **What was kept (strong).**
  - Per-layer index tables, an RDF graph, and a report outline with hand-written readings.
  - A built folder: a notebook, a figure with CSV and JSON beside every plot, a static site, and a manifest fingerprinting inputs and outputs.
  - A README written as a validation guide, and CI running the tool's check.
- **How it was refreshed (strong).** A fixed sequence (index, RDF, report build, report check, the tool's check) at a pinned tool version, wrapped in re-pin and promotion scripts.
- **What was hand-maintained (strong).** Readings, item definitions, the outline's prose and the README. In the small vault, report tables were pasted from views.

## 3. Friction

- **The scheme changed under the data (strong).** This happened three times: a broader hierarchy; new relation kinds, added after an agent-run test of a hypothesis; and edge tables replaced by multi-link statements. Each change meant recoding, with snapshots taken before risky steps.
- **Stage gating was bypassed (strong).** Scripts and the editor path never read the stage.
- **Interpretive prose drifted (strong).** A numbers-only check passed readings with wrong directions or false "only one" claims. Readings orphaned by outline changes were parked by hand.
- **Bugs surfaced only in use (strong).** Double-counting, a build that would not repeat (an unstable sort), a rebuild blocked by a running preview, and hard-to-read figures.
- **Scratch was kept apart from the deliverable (strong).** Promotion was a script: wipe the deliverable, copy the person-made files, rebuild at a pinned version, compare, refuse working files, and stop before committing. It was dry-run on throwaway copies first.
- **Synthesis over-merged, then restored (medium).**
- **Process residue had to be stripped from pages (medium):** confidence tags and notes.
- **What the fork changed, by purpose (strong):**
  - the domain ontology;
  - data products (a repeatable build with a manifest, CSV and JSON exports, RDF, index export, rebuild after preview);
  - a read-only reader server and a validate stage;
  - chat steering;
  - correctness and figures.

## 4. Process the tool did not model

- **Strong:**
  - capture (transcription, and a notes specification with anonymisation);
  - bulk extraction into candidate vocabularies, with review sheets;
  - calibration trial vaults, and agreement between codings;
  - scheme hypothesis tests and migrations;
  - snapshot and revert;
  - flag-list review;
  - promotion from scratch to deliverable;
  - an overnight agent run whose report split "decided by rule" from "held for the person";
  - privacy denylists.
- **Medium:** checking quotes against the source; housekeeping (unused items, unclassified fields).

## 5. What it implies for the operating surface (inferred, medium)

1. **Bulk import with trial and land** from staged files: check before writing, and never overwrite reviewed work.
2. **Versioned pairings and a migrate operation.** The store records its pairing version; migrating snapshots first and reports what changed. This connects to AC-10, ontology change as a governed action.
3. **First-class snapshot, restore and promote.** Promote rebuilds at a pinned version, rechecks, compares, and does not commit.
4. **One deletable built output** with a fingerprint manifest, byte-repeatable builds, and an atomic swap.
5. **Default exports:** RDF, CSV and JSON beside each figure, index tables, a notebook and a static site.
6. **Staleness tracking.** Tie hand-written interpretations to the fingerprints of what they read, list drifted and orphaned ones, and check claims as typed triples, not only numbers.
7. **Review as data.** Flag lists with category and before and after, kept out of the product. Sign-off by batch. Statuses stay affordances: available, never forced, unless a process ontology explicitly declares a gate.
8. **Process gating on every path** (command line, script, library, MCP), or advisory only. Backward moves are cheap, and a read-only reader works at any stage.
9. **A privacy gate on generated text:** an attribution mode and a denylist before commit.
10. **A run report for agent sessions:** decided by rule against held for the person, with coverage and housekeeping counts.
11. **One vocabulary** across chat, command line, notebook and outline.
