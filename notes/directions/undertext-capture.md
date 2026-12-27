# Direction: Undertext and Capture, and their relation to byoo

> **Superseded in its terms.** This direction predates Mission 2, whose terms are in `MISSION-2.md` and `notes/mission-2/functional/README.md`: read X_P and "the history" as the events a class's logging policy sends to an outside store; a seal or trace is a payload of that policy.

The chief engineer's hypothesis (21 Dec 2026, `MISSION-decisions.md`): Undertext Capture (https://capture.undertext.sh/) is a process ontology, and the question is what adapters someone would need to use it as theirs. Recorded here as a direction; it is not part of the mission. The first reading is from the product's docs (`/`, `/llms.txt`, `/docs`, `/docs/trace-packages`, `/docs/cli`), not from its repository (`exalto-ai/capture-oss`, licence unconfirmed), and it is to be checked against the repository before anything is built on it.

## What it is, in byoo's terms

A recorder of an agent's model calls. Each call through its proxy or SDK becomes an encrypted `.llmcapture`. A person may **seal** chosen captures into a `.llmtrace` (a canonical ZIP: manifest, request and response as disclosed, an OpenTelemetry GenAI trace, and evidence) that anyone can **verify**. Evidence is of two kinds that must never be confused: **notarized** (a TLSNotary proof) and **witnessed** (a notary's signed receipt, "the operator's word, not a proof").

Seen through the contracts, it is less a whole process ontology than a **provider of evidence for one**:

- It has a small lifecycle: captured, then sealed, then shared, with the evidence kind fixed at capture.
- It has one human gate: its own guidance to agents is to ask before sealing or sharing.
- It has no stages, no review, and no record of why a decision was taken. It records what was exchanged, and says a trace cannot show an output was correct.
- Its process is **hard-coded, not declared**: the providers, routes and states are fixed in the product. Only its package formats are declared (`ucp/trace-package/v1` and its evidence formats).

So the hypothesis is half right. It can be written as a thin process ontology. Its real value to byoo is as the **evidence behind the agentic process's "logged" decisions**: a decision's log entry could carry the sealed trace of the model calls that produced it.

## The adapters it would need

| Adapter | What it does | Where it meets byoo |
|---|---|---|
| **1. Declaration** | Writes Capture's fixed lifecycle as data: the actions (capture, seal, verify, share), their effects, and seal and share as needing a person's act. Capture declares none of this, so the adapter is hand-written, small, and versioned against Capture's release | PC-13 and PC-32 (action declarations, attachments); mission R-13 (when and why: *when the provenance of model output must be verifiable by a third party*) |
| **2. Evidence as an attachment** | A `.llmtrace` as an attachment kind on a process's actions, for example the agentic process's log entry. The base checks only that it is present and who supplied it. Its validity (`undertext-capture verify`) is a guard the pairing declares, outside the base | PC-32; PC-17 (guards); the base never reads content |
| **3. Records** | Maps a sealed trace to a process record in `.byoo/records/`: its identifier, content hash, evidence kind and time, with the trace file kept outside and referenced, not copied | D-6 (iv-a); the records store; the trajectory (MX-9) |
| **4. Identity and roles** | Maps Capture's organisations, roles and key scopes (`capture:request`, `notarization:request`) to the base's person and machine roles | PC-10, PC-21, PC-22 |
| **5. Observation** | Capture's events have already happened when byoo sees them, so they come in as an import action that lands records, not as actions the base gates beforehand | The step (WP5f): an ingest action, which could be plan-mode-by-default |

## Points that would test the base

- **A machine attests.** Notarized evidence is a machine's signed statement, but PC-21 lets only a person supply an attestation. Under WP5f a trace is therefore an attachment of a non-attestation kind supplied by a machine, while the person's act is the seal. If a pairing needs a machine's attestation to count as one, that is a contract question.
- **Notarized and witnessed must stay apart.** This is either an attribute of the attachment or two attachment kinds, and either way a guard must never treat witnessed evidence as notarized.
- **A brought-in process that does not declare itself.** Adapter 1 is the general case "bring your own process": when the tool fixes its process in code, someone has to write the declaration and keep it in step with the tool's releases.

## The wider picture: Undertext (read 21 Dec 2026)

Sources: Christian Catalini's essay of 14 Dec 2026 (catalini.com, "Undertext: earning attention when words are free"); undertext.net (the writing scratchpad and its seals); undertext.sh (the developer platform); capture.undertext.sh. All are Exalto's products, and all are read from their own pages, not verified.

**The argument.** AI makes plausible text cheap, so how polished a text looks no longer signals the effort behind it, and detectors judge form rather than substance. What a reader needs is the author's willingness to **underwrite** the work: the effort put in, the assumptions and evidence checked. Undertext records that effort as the work is done and **seals** the record with the document, so the proof travels with it. The aim is a record as expensive to fake as the work itself.

**The parts.**
- **The scratchpad** records every edit, suggestion, reversal and model reply accepted or rejected, and who made it. Each word is classed as typed, shaped (AI text the person edited), AI, or external. Optional hardware-key check-ins add "presence". A seal is a fixed snapshot of the document and its history under a short link, stamped with its method version (v0.2).
- **Capture** does the same for an agent's model calls, with notarized or witnessed evidence (above).
- **The platform** embeds the editor, agents and seals in other products.

**How it lines up with byoo.**

| Undertext | byoo |
|---|---|
| The recorded history of edits, with who did what | The trajectory (MX-9) and the attribution of actions (PC-23); WP5f's step appends one record per landed action |
| Typed / shaped / AI / external | The person and machine roles (PC-10, PC-21), but finer: Undertext grades how a person and a machine shared one change, where byoo records only who decided |
| Underwriting; the seal | The signature (PC-26): an attestation by an identity in a role. Undertext makes it **verifiable outside the system**, which byoo's records store does not: an append-only file is evidence only to those who trust its keeper |
| The method version on a seal | PC-27: the guidance version a signature was made under |
| Presence check-ins | No counterpart. An identity's presence at the time of acting is outside the base (MX-2: identity is bound outside it) |
| No record of reasons ("proof of work", not of correctness) | The agentic process's justification attachment: byoo records why, Undertext proves how |

**What this says about the relation.** Undertext is not a process ontology. It declares no admissible actions, stages or permissions, and it governs nothing beforehand. It is a **provenance layer under the process-state factor**: it makes the trajectory and its attributions, which byoo keeps as X_P, portable and checkable by a third party. The two are complementary. byoo says what may change, by whom, and keeps the history; Undertext would let a reader outside the tool believe that history. Seen this way, the three process ontologies differ in how much of the work a person underwrites (heavy human: every move signed; light: a confirmation per batch; agentic: decisions justified and logged, mostly by agents). That is an attribute a process could declare under mission R-13, and one Undertext could measure.

**Adapters, revised.** Besides the five above:

6. **A seal of byoo's own record.** Export a segment of a model instance's trajectory, or a rendered artefact (a coded narrative, a glossary entry with its sources), and seal it through the platform, so that the work byoo governed can be underwritten to a reader outside it. This sits outside the base, as an export of the pairing.

**For the work in hand.** The natural place to test it is WP6b's agentic process. Declare its justification and log-entry attachments so that a Capture trace or an Undertext seal can fill them, with no change to the base (mission R-5: bring your own). For qualitative work (SCAT coding, ANT readings, the glossary knowledge complex) it bears on research integrity: showing which coding or which definition a person did, and what a model did.

**Cautions.** All of it is in beta (method v0.2). The seal shows a headline percentage although the essay says the work is not reduced to one score. The essay says the notary never sees the exchange, but that holds only for notarized evidence, not witnessed. A trace cannot show that an output was correct, or who was at the keyboard.

## Standards for evidence: the chief engineer's prior art (21 Dec 2026)

The chief engineer's position: what makes controls like these legible and trustworthy is **standard protocols for capturing and communicating evidence**, the line he pursues through INCOSE, OMG (SysML v2) and OpenMBEE, and the evidence and assurance standards of aerospace and defence. His worked example is `DynamicalSystemsGroup/ADCS-lifecycle-demo` (site: dynamicalsystemsgroup.github.io/ADCS-lifecycle-demo), read here from its local checkout.

**What it does.** One satellite and one requirement (REQ-001), with the traceability held as RDF named graphs in W3C standard vocabularies, checked by SHACL closure rules, and stored in OpenMBEE's Flexo MMS. Its rule is "a tool says pass, a person says satisfied":

- **Verification** is automated, fully specified and safe to give to machines: SHACL conformance, digest matching, comparing a metric with its criterion. Each outcome is an EARL assertion with `earl:mode` automatic.
- **Validation** is a person's judgement of model adequacy and evidence sufficiency, recorded as an attestation: an EARL assertion with mode manual and a PROV qualified association naming who judged. Adequacy becomes a GSN assumption and sufficiency a GSN justification. A scripted stand-in is marked semiAuto, never manual, so the record never claims a judgement no person made.
- **The construction process is itself recorded** as P-Plan activities. An LLM agent is held by the interface (typed command-line tools) rather than by policy text, and it never crosses into validation.
- **Every piece of evidence is pinned by content hash**, and a transaction log records the wire-level history of service calls.
- **DEER**: Declaration, Execution, Evidence, Realization, each layer stored in its own way.

**How it bears on Undertext.** Undertext and Capture solve the same problem with formats of their own (UCP, `.llmtrace`, a seal method at v0.2), carrying an OpenTelemetry trace inside. The ADCS demo solves it with existing standards that institutions already accept: PROV, EARL, GSN, P-Plan, SHACL, SysML v2. Most of Undertext's distinctions already have a standard form:

| Undertext | Standard form (as in the ADCS demo) |
|---|---|
| Typed, shaped, AI, external | EARL mode (manual, semiAuto, automatic) and PROV attribution or association |
| The seal: a fixed snapshot and its history | Content hashes and PROV derivations, in an append-only store |
| Capture's trace of model calls | Evidence with a content hash pointing into a transaction log (the demo's wire log); TLSNotary adds third-party proof, which the demo does not have |
| Underwriting | An attestation: EARL manual plus a PROV qualified association, with GSN for why the evidence suffices |

**How it bears on byoo.** The base's distinctions line up with the demo's:

- PC-21 (a machine role never supplies an attestation or decides a person predicate) is the verification and validation split.
- Tiered findings are verification outcomes.
- Signatures are attestations.
- The agentic process's "decisions justified and logged" is GSN justification plus a P-Plan and PROV record of the construction.

But byoo's process records (WP5d: `SignOff`, `Participation` and the rest, serialized as plain rdflib output under TS-5) use the base's own terms, not these vocabularies, although the prior-art survey named CAIE's EPO (P-Plan, EARL, PROV-O) as a process ontology built on them. So X_P is checkable inside byoo but not legible to an assurance reader outside it in a standard form. Under mission R-12 that is a choice for a trade study, not a default. It goes to WP6b as an input: **X_P in standard vocabularies**, with options (a) a mapping and export of the base's records to PROV-O, EARL and GSN, leaving the base unchanged; (b) those vocabularies as the record kinds themselves; (c) the base's own terms only. The agentic process, written in WP6b, is the first consumer.

## Since then: DEER as the reference shape (21 Dec 2026, evening)

The chief engineer has since named DEER as how operated byoo instances will "look and feel", and has added an operating surface with data products, hosted for collective work (mission amendment 3, which maps the DEER layers onto byoo). That turns this note's standards question into a concrete one for WP6f:
- **The Evidence layer is X_P.** If X_P can be exported in the standard vocabularies above (PROV, EARL, GSN, P-Plan), an assurance reader outside byoo can read an operated instance's evidence.
- **A Capture trace or an Undertext seal** would then be one more evidence item inside that export, rather than a format of its own.
- **WP6b's trade study** (byoo's own terms, mapped and exported, or native standard terms) also decides an export form for WP6f.

## Status

A direction. It would fit WP6b's agentic process as an optional evidence attachment (a Capture trace, or an Undertext seal, filling the justification and log attachments), or come later as a fourth process entry or an export adapter. Nothing is planned until the chief engineer says which.
