# ant

The installed pairing ant: the operations offered for it beside the [generic operations](generic.md), and its attributes. Back to the [index](README.md).

## Operations of this pairing

### act.verify

| Field | Value |
|---|---|
| Description | Declared action \`verify\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: verify |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.compile

| Field | Value |
|---|---|
| Description | Declared action \`compile\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: compile |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.query

| Field | Value |
|---|---|
| Description | Declared action \`query\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: query |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.ingest

| Field | Value |
|---|---|
| Description | Declared action \`ingest\`. Effect: record. Record types it may write: Network, Actant, Translation, Problematization, Interessement, Enrolment, Mobilization, Perspective, Characterization, Inscription, ImmutableMobile, FluidObject, ProgramOfAction. Carries its actor: required. Supports a trial: yes; a trial by default: yes. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: ingest |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given. It reads these members: \`candidates\` (required): an object of record name to candidate record (as for \`record\` of \`create\_record\`); a name the state holds is merged into that record. |
| confirmation | attachment | declared required; checked by the base when the act lands, not before | declared attachment \`confirmation\`: requirement required; lands: yes; attests: yes; a person role only: yes |

### act.upload

| Field | Value |
|---|---|
| Description | Declared action \`upload\`. Effect: record. Record types it may write: Inscription, ImmutableMobile, FluidObject. Carries its actor: required. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: upload |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given. It reads these members: \`name\` (required): the name of the record; \`record\` (required): the record, as an object with \`type\` (an ant-rdf class), \`fields\` (field key to a list of values) and \`scope\` (dimension to member). |

### act.create\_record

| Field | Value |
|---|---|
| Description | Declared action \`create\_record\`. Effect: record. Record types it may write: Network, Actant, Translation, Problematization, Interessement, Enrolment, Mobilization, Perspective, Characterization, Inscription, ImmutableMobile, FluidObject, ProgramOfAction, Practice. Carries its actor: required. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: create\_record |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given. It reads these members: \`name\` (required): the name of the record; \`record\` (required): the record, as an object with \`type\` (an ant-rdf class), \`fields\` (field key to a list of values) and \`scope\` (dimension to member). |

### act.edit\_record

| Field | Value |
|---|---|
| Description | Declared action \`edit\_record\`. Effect: record. Record types it may write: Network, Actant, Translation, Problematization, Interessement, Enrolment, Mobilization, Characterization, Inscription, ImmutableMobile, FluidObject, ProgramOfAction, Practice. Carries its actor: required. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: edit\_record |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given. It reads these members: \`name\` (required): the name of the record; \`fields\` (required): an object of field key to the list of values it takes; an empty list removes the field. |

### act.remove\_record

| Field | Value |
|---|---|
| Description | Declared action \`remove\_record\`. Effect: record. Record types it may write: Network, Actant, Translation, Problematization, Interessement, Enrolment, Mobilization, Perspective, Characterization, Inscription, ImmutableMobile, FluidObject, ProgramOfAction, Practice. Carries its actor: required. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: remove\_record |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given. It reads these members: \`name\` (required): the name of the record. |

### act.waive

| Field | Value |
|---|---|
| Description | Declared action \`waive\`. Effect: process-record. Record types it may write: none. Carries its actor: required. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: waive |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given. It reads these members: \`rule\` (required): the rule of the finding excused; \`record\` (required): the record of the finding excused. |
| justification | attachment | declared required; checked by the base when the act lands, not before | declared attachment \`justification\`: requirement required; lands: yes; attests: no; a person role only: yes |
| expiry | attachment | declared optional | declared attachment \`expiry\`: requirement optional; lands: yes; attests: no; a person role only: yes |

## Attributes

The pairing's when-and-why attributes, as it states them, key by key.

### who acts, agents or people

- answer: Both. The scribe, a machine, reads, runs the dry run of an ingest, uploads inscriptions and creates and edits records. The ethnographer, a person, confirms an ingest batch, removes records and waives findings.
- cites:
  - "role", "ethnographer"
  - "role", "scribe"
  - "permission", "\*", "create\_record"
  - "permission", "\*", "edit\_record"
  - "permission", "scribe", "remove\_record"
  - "permission", "scribe", "waive"

### what a decision must carry to be admitted

- answer: Every action that changes the record carries its actor. An ingest lands only on the ethnographer's second act after a dry run, carrying the confirmation. A waiver carries the ethnographer's justification and may carry an expiry. No stage or status gates an action.
- cites:
  - "action", "ingest"
  - "attachment", "ingest", "confirmation"
  - "attachment", "waive", "justification"
  - "attachment", "waive", "expiry"
  - "admissibility", "ingest"
  - "admissibility", "waive"

### how deep review goes

- answer: Light. A person reviews an ingest batch as a whole, from its dry run, before it lands; records created or edited one at a time are not reviewed before they land. Findings are judged in three tiers: tier-1 blocks and cannot be waived, tier-2 may be waived by the ethnographer, tier-3 only advises.
- cites:
  - "action", "ingest"
  - "action", "create\_record"
  - "tier", "tier-1"
  - "tier", "tier-2"
  - "tier", "tier-3"
  - "waiver rule", "tier-2"

### what is signed and by whom

- answer: One thing: the ethnographer's confirmation of an ingest batch, a signature that lands in the process record. A waiver's justification lands too, and is a person's, but is not a signature.
- cites:
  - "attachment", "ingest", "confirmation"
  - "role", "ethnographer"
  - "attachment", "waive", "justification"
