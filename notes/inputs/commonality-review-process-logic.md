# What the methods have in common: logic, not implementation

**Status:** Draft for chief engineer review
**Date:** 2026-12-19
**Scope:** The logical structure that SCAT, ant-rdf, AICC (the self-assessment architecture and the eBike lineage), the document-assurance framework, and OB-CAIE share or do not share. This covers state machines, transition rules, authority and conformance, not code.

**Evidence base.**

- **SCAT:** `scat-tools/contracts/lifecycle.md`, `page-contracts.md`, the assistant contract.
- **ant-rdf:** `ONTOLOGICAL_COMMITMENTS.md`, ADR-0000, and the skills (`ant-ingest`, `ant-mgmt`, `ant-gvrn`, `ant-refresh`).
- **AICC:** the self-assessment architecture principles P1–P12, from our past chat.
- **Document assurance:** the INCOSE IS 2026 abstract and the Phase A review practice, from past chats.
- **OB-CAIE:** the arXiv abstract and a §5 excerpt, plus Humane Intelligence's blog post. The full text could not be fetched.
- **eBike:** known only through AICC; nothing direct.

---

## 1. Seven invariants

These hold, in substance, wherever the evidence lets me check.

### I1. Two nested state machines, plus a per-record status machine that runs independently

| | Macro: where the *project* is | Micro: the loop for *one item* | Status of *one record* |
|---|---|---|---|
| SCAT | 6 stages (plan, capture, code, synthesise, analyse, report) | coding loop: interpret → author → code → review | stub → draft → done |
| ant-rdf | *none* | parse → propose candidates → review doc → commit (never auto-commits) | dry-run → committed |
| AICC | workflow over stage types (CONTEXT, QUESTION, ANSWER, EXPORT) | Ask → Ingest → Conform → Confirm | unconfirmed → confirmed |
| Doc assurance | phases (e.g. Phase A review → bulk generation) | verify → validate → human approval | PENDING → verified / validated → assured (triangle closed) |
| OB-CAIE | 7 steps (co-design ontology → … → test & analyse) | QA of scenarios and prompts | (not stated) |

SCAT states the separation explicitly: *stage never sets a status, and status never sets a stage*; a stage's predicate may only *count* statuses. AICC states the nesting explicitly: *the loop is the primitive; everything above it is composition*.

### I2. The micro loop always has the same shape

In every instance the loop is: **propose → conform (machine) → confirm (human) → commit, or go back.**

| AICC | SCAT | ant-rdf | Doc assurance |
|---|---|---|---|
| Ask / Ingest | field notes → narrative draft | parse notes or uploads | draft document |
| Conform | `check`, `record_edge` | SHACL `verify` | verification edge |
| Confirm | coder reads, sets `done` | ethnographer reviews the doc | validation edge + human sign-off |
| fail → Ask | revise | revise candidates | revise |

### I3. Transitions are guarded and authorised separately

SCAT's form is the most general one: a transition is *(from, to, trigger, predicate, decider, direction)*, and a predicate is either **detect** (the machine evaluates it) or **person** (only a human can say it holds).

- **Detect predicates advise; they never move the state.** SCAT says so outright. AICC's "unconfirmed data must not advance" is the same rule from the other side: the machine can *block*, but it can't *grant*.
- **Backward transitions are listed, not exceptional.** SCAT has 9 backward moves out of 15. AICC's failed Confirm returns to Ask. ant-rdf proposals can be rejected.

### I4. Only humans attest

Every transition into an **attested** state belongs to a human role:

- SCAT: `done` is the coder's; the server refuses to set it.
- Doc assurance: validation requires human sign-off, and LLM assistance is tracked but cannot substitute for it.
- OB-CAIE: domain experts sign off the domain-specific ontology.
- AICC: Confirm is the user's.

The assistant may **propose**, and the machine may **refuse**. Neither may **attest**. This is your assurance triangle stated as a rule about transitions.

### I5. Machine verification, human validation, graded severity

- **Verification** is structural, deterministic and machine-run: SHACL, or SCAT's rule catalogue. **Validation** is fitness for purpose and human-judged. All five instances draw this line, and SCAT adds that a passed check is never a claim of correctness.
- **Severity is graded.** ant-rdf has fixed tiers: violation, warning, lint. In SCAT severity **depends on status**: a table mismatch is a warning on a draft and an error at `done`. Both are cases of one rule: **severity = f(rule tier, record status)**.
- **Exceptions are human-justified and recorded.** ant-rdf's `ConstraintWaiver` is append-only, requires a justification, and is refused for tier 1.

### I6. One authoritative store, derived views, every change attributable

- One representation is canonical and the rest are derived deterministically, never hand-edited: ant-rdf briefs and wiki; SCAT's graph and index pages; AICC views as the integrity mechanism for Confirm.
- **Which representation is canonical varies.** In SCAT, Markdown is canonical and the graph is derived. In ant-rdf, the RDF is canonical and the Markdown is derived. The invariant is *one source, many derived views*, not which one is the source.
- Every write is an attributable event: git history in all of them, SCAT's `set_by` on stage moves, AICC's event log (which *validates* the state machine's traces), and ant-rdf's file-hash provenance on uploads.

### I7. Destructive or bulk changes are planned, then applied by a human

- SCAT `merge` / `split_plan`: the tool shows the plan and the coder runs it.
- ant-rdf `ant-gvrn`: state the change in one sentence, show `git diff`, validate, then edit.
- Document assurance: a Phase A review before bulk generation.

---

## 2. One level up: changing the domain model is itself governed

Each instance treats a change to its **domain ontology** as higher-stakes than a change to records:

- ant-rdf has a separate governance skill, and every term must cite a founding text.
- SCAT keeps a decisions log and treats the TBox as the single source.
- OB-CAIE has domain-expert sign-off on the domain-specific ontology.
- AICC principle P8 separates the session and domain ontologies.

So the pattern has a **governance loop with the same shape as I2, one level up**. Its records are TBox changes rather than instances. This is where "the domain ontology varies" sits logically: the domain ontology is a parameter of the process, and changing it is a governed transition.

---

## 3. Where the instances differ

| Variation point | Range seen |
|---|---|
| Is there a macro stage machine? | SCAT, AICC, OB-CAIE: yes · ant-rdf: no |
| Number and names of stages | 4 stage types (AICC) to 7 steps (OB-CAIE) |
| Status vocabulary | stub/draft/done · PENDING/assured · dry-run/committed |
| Unit that gets attested | page (SCAT) · document (doc assurance) · ingest batch (ant-rdf) · stage output (AICC) |
| Conformance engine | SHACL (ant-rdf, AICC) · Python rule catalogue (SCAT) |
| Waivers | ant-rdf yes · SCAT no · others unstated |
| Which store is canonical | Markdown (SCAT) · RDF (ant-rdf) |
| Completeness rule | per record (most) · topological: the closed triangle, with verification, validation and a coupling edge (doc assurance) |
| Roles | coder / organiser · ethnographer · user · domain expert · author / reviewer |

---

## 4. Gaps worth closing in any shared core

1. **SCAT has no waivers.** A coder who disagrees with a check has only a fix or a refusal. If the core says *severity = f(tier, status)* (I5), SCAT also needs the waiver half.
2. **ant-rdf has no macro stage machine.** That is fine for an open-ended vocabulary repo. For a corpus project with a beginning and an end, the corpus fork inherits SCAT's stages, which is the right default.
3. **Only document assurance requires topological completeness.** The others never require a validation to be *coupled* to the guidance it was judged against. For the corpus, the analogue would be: every `done` artifact links to the coding guide version it was coded under. That's cheap, and it makes trends auditable when the vocabulary changes.
4. **Machine evaluation versus machine authority.** SCAT and AICC separate them; ant-rdf and OB-CAIE leave it implicit. A shared core should state it.

---

## 5. A sketch of the logical core (for review, not yet a spec)

- **K1.** A *lifecycle* (macro) contains *loops* (micro); each record carries a *status* that runs independently of the stage; predicates may read statuses.
- **K2.** A transition = *(from, to, trigger, predicate ∈ {detect, person}, decider role, direction)*. Only listed transitions are possible. Detect predicates advise and never move the state.
- **K3.** Only human roles attest. The machine may refuse; the assistant may propose; neither may attest.
- **K4.** Verification is machine-run and deterministic; validation is human. Severity = f(tier, status). A waiver is a human-justified, append-only exception, never allowed for the top tier.
- **K5.** One canonical store; deterministic derived views; every write is an attributable event.
- **K6.** Destructive or bulk change is planned, and a human applies it.
- **K7.** The domain ontology is a parameter. Changing it runs through the same loop (K1–K6) with stricter deciders.

**Test of the claim.** If this core is right, each instance above can be restated as *K1–K7 plus a domain module and a choice at each variation point in §3*, with nothing left over. The trade study's option C (fork with seams, and keep a commonality/variability log) is how to run that test on the corpus project without committing to the abstraction first.

---

## Decisions for you

1. Do K1–K7 match your understanding of the pattern? What's missing or wrong?
2. Should the corpus fork add **waivers** (gap 1) and **coupling to the coding-guide version** (gap 3), or stay SCAT-as-is for the first pass?
3. Should the C/V log use §3's variation points as its columns?
