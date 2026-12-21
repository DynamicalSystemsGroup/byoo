# Direction: Undertext Capture as a brought-in process ontology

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

## Status

A direction. It would fit WP6b's agentic process as an optional evidence attachment, or come later as a fourth process entry. Nothing is planned until the chief engineer says which.
