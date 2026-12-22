# Mission amendment 3: an operating surface and data products

Drafted by the ACE from the chief engineer's direction and decision of Mon 21 Dec 2026, 19:17 (both quoted in `MISSION-decisions.md`): "lift it now, add the operating surface", after his stated end use, "at the end of the day i need to actually use byoo to set processes, then operationalize them to produce and maintain useful data products". **In force from that decision.** The detail below is the ACE's, under the mandate. WP6f's scope settles it, and a choice that changes the problem goes back to him.

## The change

byoo stops being only a library that a tool's maker assembles in code. It gains a **minimal operating surface**, generic over pairings, through which a person or an agent can:

1. **Set a process**: choose a process and a domain from the registries (or bring one's own), assemble the pairing, and start an instance with its store.
2. **Operate it**: read the state and its findings, trial an action, land it with its attachments (signatures, justifications), waive a finding, and read the trajectory. Every call goes through the base's step, so the process ontology governs it.
3. **Produce and maintain data products**: export the instance's records in a stated form (for example Turtle and Markdown), kept current as actions land, with the provenance that the trajectory records.

The surface is **one operations layer over the base** with two thin adapters on top:
- an **MCP server** generated from any assembled pairing, so that agents operate it (SCAT's `mcp_server/` is the pattern, made generic);
- a **command line** for people.

Neither adapter holds process content: its tools and commands are derived from the pairing's declarations.

## What it changes in `MISSION.md`

| Where | Now | Amended |
|---|---|---|
| Non-goals | "New interfaces, performance work and releases" | "Performance work and publishing packages. A graphical interface is out. The operating surface of G8 is in, local and hosted (amendment 3)" |
| new G8 | none | **Usable in operation.** A person or an agent sets a process, operates it, and produces and maintains a data product through a generic operating surface (MCP and command line) that holds no process content |
| new D-11 | none | **The operating surface**: the operations layer, the MCP adapter, the command line, and data-product export, with a worked instance run end to end on a registry pairing |
| new R-15 | none | Every operation of the surface goes through the base's step, and none holds pairing vocabulary or policy (R-1, R-2 extended to the surface). One instance per process kind (heavy, light, agentic) is set up, operated and exported through the surface. Checked by tests and the vocabulary scan over the surface's code |
| Good enough | R-1 to R-14; D-1 to D-10 | R-1 to R-15; D-1 to D-11 |

## Plan

A new package, **WP6f (the operating surface)**, after WP6, since it needs SCAT and ANT as two real pairings to stay generic. It runs alongside WP6b and lands before WP6e, so user testing exercises real use through the surface. The chief engineer's literature review on the glossary complex is its motivating case. M3 becomes WP5f (accepted), WP6, WP6b, WP6c, WP6d, WP6f, WP6e and WP7. Scope rises from 18 to 19.

## Revision: hosted and collective (Mon 21 Dec 2026, 19:19)

The chief engineer: "we don't need force byoo to be local like scat, its safe to assume we'll move to cloud hosted mcp servers as a lower friction option, especially for data products like glossaries or ant models that will be built and maintained collectively". So:

- **Hosting is in scope by design.** Hosted is a first-class target: the MCP adapter serves over a remote transport (streamable HTTP) and runs as a hosted service. **Local is always an option but not a requirement** (the chief engineer). Several people and agents work on one instance, so the surface carries:
  - **identity binding**: each call's acting identity and role, bound at the surface (MX-2 leaves recognition outside the base, and the surface is where it is done);
  - **concurrent writers**: the base's stale-trial refusal, `STATE_CHANGED`, is what keeps two writers apart;
  - **a shared store**, not a local folder.
- **The physical choices are trade studies** under R-12: the hosting platform, the shared store, and the identity provider. Stable tools come first.
- **Making a live service and its accounts is the chief engineer's act.** WP6f delivers a deployable service, tested locally and in a disposable test environment. Putting it on a provider, creating accounts there, or exposing it publicly waits for his word.
- **Collective data products** (glossaries, ANT models) are the motivating case alongside his literature review.

## Reference shape: DEER and CA/CP (Mon 21 Dec 2026, 19:21)

The chief engineer: "in practice i think these systems will look and feel more like whats described in the DEER framework here https://dynamicalsystemsgroup.github.io/ADCS-lifecycle-demo/#framework. MBSE using opensysml and flexo is a collaborative data product use case, albeit a more sophisticated one that byoo targets." The ADCS demo's framework maps onto an operated byoo instance as follows. This is a reading, to be tested by WP6c to WP6f, not a design:

| DEER layer | In the ADCS demo | In an operated byoo instance |
|---|---|---|
| **Declaration** | architecture and requirements, SysML v2, stored in Flexo MMS | the pairing: the process and domain ontologies from the registries, plus the data product's declared shape |
| **Execution** | scenarios and analysis pipelines, software in Git | the actions and operations that the step runs, and the agents and people who propose them |
| **Evidence** | datasets in append-only stores, each tagged with a Git SHA | X_P: the trajectory, findings, signatures, justifications and waivers, append-only, each landing tied to the state's version |
| **Realization** | images and a hosted Flexo service | the operating surface as a hosted (or local) service, and its store |

**CA/CP.** Continuous analysis and continuous publication match the step's loop. Each landing re-judges the state (the trial and its findings) and republishes the data products. The person closes the loop: "a tool says pass, a person says satisfied" is PC-30's second act and PC-26's signature. "Contradictory evidence is expected; the engineer's judgment, with rationale, becomes part of the model" is the waiver, with its justification, recorded in X_P.

**Consequences for the packages:**
- **WP6c's criteria** include a full CA/CP cycle on a collective data product.
- **WP6d's scenarios** include one written in DEER terms.
- **WP6f's shared-store trade study** lists Flexo MMS (OpenMBEE's versioned RDF model store) as a candidate beside simpler stores, since byoo's canonical model is RDF already.
- **MBSE with OpenSysML and Flexo** is the more sophisticated use of the same shape, and a direction beyond this mission (`notes/directions/undertext-capture.md` already records the ADCS standards: PROV, EARL, GSN, P-Plan).

## Agent's defaults (the ACE's, under the mandate)

1. A dependency the surface leans on, such as the MCP library already locked for SCAT, is chosen by R-12's recorded trade study, with stable tools first.
2. Export forms: Turtle (the canonical model) and Markdown (readable). A candidate form is the Evidence layer (X_P) in standard evidence vocabularies (PROV, EARL, GSN, P-Plan), following WP6b's trade study and `notes/directions/undertext-capture.md`.
3. The surface runs as a hosted remote MCP server or locally, whichever suits the instance. Local is an option, not a requirement. It is not published as a package.
