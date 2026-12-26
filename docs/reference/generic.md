# Generic operations

The operations offered for every installed pairing, the same for each. Back to the [index](README.md).

## Generic operations

### surface.snapshot

| Field | Value |
|---|---|
| Description | Keep a snapshot of the current state under a name: the state is unchanged, and the snapshot, with its version, digest, pairing version and findings, is recorded in the trajectory. |
| Returns | the admission, or the refusal |
| Changes state | yes |
| Source | generic: snapshot |

| Name | Kind | Required | Description |
|---|---|---|---|
| name | text | required | the name of a snapshot |
| justification | text | required | the words recorded with the act |

### surface.snapshots

| Field | Value |
|---|---|
| Description | The snapshots of this instance, in the order taken. |
| Returns | each snapshot's name, version, digest, state, pairing version and findings |
| Changes state | no |
| Source | generic: snapshots |

No parameters.

### surface.snapshot-read

| Field | Value |
|---|---|
| Description | One snapshot: the version it holds, its digest, state, pairing version and findings. |
| Returns | the snapshot |
| Changes state | no |
| Source | generic: snapshot-read |

| Name | Kind | Required | Description |
|---|---|---|---|
| name | text | required | the name of a snapshot |

### surface.return

| Field | Value |
|---|---|
| Description | Return to a snapshot's state and pairing version, keeping every record and trajectory entry: admitted when the state has no hard finding beyond those the snapshot recorded, and recorded in the trajectory. |
| Returns | the admission, or the refusal |
| Changes state | yes |
| Source | generic: return |

| Name | Kind | Required | Description |
|---|---|---|---|
| name | text | required | the name of a snapshot |
| justification | text | required | the words recorded with the act |
| looked\_at | text | optional | the version the caller looked at; the act lands only there |

### surface.migrate-look

| Field | Value |
|---|---|
| Description | Look at a migration to an installed revision: the records it would change, hold or keep, the findings under the revision and what would refuse it. Nothing is written. |
| Returns | the summary, and the refusal it would meet if any |
| Changes state | no |
| Source | generic: migrate-look |

| Name | Kind | Required | Description |
|---|---|---|---|
| revision | text | required | the name of the installed pairing to migrate to |

### surface.migrate

| Field | Value |
|---|---|
| Description | Migrate this instance to an installed revision: a snapshot is taken first, then the whole revised state is admitted only if it is in X under the revision, or the migration is refused whole with its findings; recorded in the trajectory with its summary. |
| Returns | the snapshot, the admission and the summary, or the refusal |
| Changes state | yes |
| Source | generic: migrate |

| Name | Kind | Required | Description |
|---|---|---|---|
| revision | text | required | the name of the installed pairing to migrate to |
| justification | text | required | the words recorded with the migration |
| looked\_at | text | optional | the version the look was at; the migration lands only there |

### surface.bulk-trial

| Field | Value |
|---|---|
| Description | Trial a set of candidates, each a declared action with its parameters and attachments, in order on the state at one version: which would land and which are refused, with the base's refusal. Nothing is written. |
| Returns | each candidate's outcome, the findings after the set, whether it would land, and its handles |
| Changes state | no |
| Source | generic: bulk-trial |

| Name | Kind | Required | Description |
|---|---|---|---|
| candidates | list | required | the candidates: each \`action\`, \`params\`, \`attachments\` |

### surface.bulk-land

| Field | Value |
|---|---|
| Description | Land a trialled set whole, in one write, or refuse it whole. |
| Returns | the set landed, or the candidate refused with the base's refusal |
| Changes state | yes |
| Source | generic: bulk-land |

| Name | Kind | Required | Description |
|---|---|---|---|
| handles | list | required | the handles the set's trial returned, in order |
| attachments | list | optional | one object of attachments per handle, in order |

### surface.flags

| Field | Value |
|---|---|
| Description | The flags of the state at one version, as the installed pairing marks them: category, the record each is about, its before and its after. |
| Returns | the flags |
| Changes state | no |
| Source | generic: flags |

No parameters.

### surface.signoff

| Field | Value |
|---|---|
| Description | Land a declared action once over a batch of records (\`params.records\`, or \`params.record\` for a status change over one record), through the base's step: one landing, its attestation naming the batch. Given a trial's handle, it lands that trial with the parameters it was made with. |
| Returns | the batch and the landing, or the base's refusal |
| Changes state | yes |
| Source | generic: signoff |

| Name | Kind | Required | Description |
|---|---|---|---|
| action | text | required | the declared action that signs over the batch |
| attachments | object | optional | the declared action's attachments, as given |
| batch | list | optional | the records of the batch; every flag when not given |
| params | object | optional | the declared action's other parameters, as given (\`to\`) |
| trial | handle | optional | the handle of a trial of the action, to land it |

### surface.promote-trial

| Field | Value |
|---|---|
| Description | Trial the promotion of records by a declared action: what would enter the deliverable, the findings, and the working material left out with its reason. Nothing is changed. |
| Returns | the promotion trial and its handle, or the base's refusal |
| Changes state | no |
| Source | generic: promote-trial |

| Name | Kind | Required | Description |
|---|---|---|---|
| action | text | required | the declared action that promotes |
| records | list | required | the records to promote |
| attachments | object | optional | the declared action's attachments, as given |

### surface.promote

| Field | Value |
|---|---|
| Description | Land a promotion trial as its second act, through the base's step. |
| Returns | the landing, or the refusal |
| Changes state | yes |
| Source | generic: promote |

| Name | Kind | Required | Description |
|---|---|---|---|
| handle | handle | required | the handle of the promotion trial |
| attachments | object | optional | the declared action's attachments, as given |

### surface.deliverable

| Field | Value |
|---|---|
| Description | The deliverable at one version, as the product presents it, each record marked current or not with the reason. |
| Returns | the records of the deliverable |
| Changes state | no |
| Source | generic: deliverable |

No parameters.

### surface.export

| Field | Value |
|---|---|
| Description | Build the product of this instance now, from its state at this moment, into the product folder: the records and provenance as Turtle (product.ttl), the same for a reader (product.md) and the manifest (manifest.json). Every landing already does this before it returns; this one is for after a change made outside the surface, or to make sure. The state is unchanged. |
| Returns | the product: its folder, its files and its manifest |
| Changes state | no |
| Source | generic: export |

No parameters.

### surface.product

| Field | Value |
|---|---|
| Description | The current product of this instance: the folder it is kept in, each file with its path, form, sha256 and size, the version it states and its manifest. States where the product is, and that none is built yet when that is so. |
| Returns | the product: its folder, its files and its manifest |
| Changes state | no |
| Source | generic: product |

No parameters.

### surface.stale

| Field | Value |
|---|---|
| Description | The interpretations at one version whose grounds are gone (orphaned) or changed after them (drifted), and those whose stated claim no longer holds. |
| Returns | the stale interpretations, and what can be said of claims |
| Changes state | no |
| Source | generic: stale |

No parameters.

### surface.entries

| Field | Value |
|---|---|
| Description | The installed pairings, each accepted by assembly or refused with every reason, unchanged. |
| Returns | each pairing's name, versions, whether it is accepted, and the reasons |
| Changes state | no |
| Source | generic: entries |

No parameters.

### surface.attributes

| Field | Value |
|---|---|
| Description | An installed pairing's when-and-why attributes, as the pairing states them. |
| Returns | the attributes, unchanged |
| Changes state | no |
| Source | generic: attributes |

| Name | Kind | Required | Description |
|---|---|---|---|
| entry | text | required | the name of an installed pairing |

### surface.describe

| Field | Value |
|---|---|
| Description | Every operation offered for an installed pairing, with its parameters and returns. |
| Returns | the operations, and the pairing's attributes |
| Changes state | no |
| Source | generic: describe |

| Name | Kind | Required | Description |
|---|---|---|---|
| entry | text | required | the name of an installed pairing |

### surface.start

| Field | Value |
|---|---|
| Description | Start this instance from an installed pairing: its first state is admitted only if it is in X (MX-8), and the start is recorded in the trajectory. |
| Returns | the admission, or the refusal |
| Changes state | yes |
| Source | generic: start |

| Name | Kind | Required | Description |
|---|---|---|---|
| entry | text | required | the name of an installed pairing |
| justification | text | required | the words recorded with the start |
| seed | text | optional | the name of a seed the installed pairing supplies |

### surface.state

| Field | Value |
|---|---|
| Description | The state: the stage, the records, the version and the digest. |
| Returns | the state at one version |
| Changes state | no |
| Source | generic: state |

No parameters.

### surface.findings

| Field | Value |
|---|---|
| Description | The findings of the state, by tier, each marked waived or not. |
| Returns | the findings at one version |
| Changes state | no |
| Source | generic: findings |

No parameters.

### surface.outstanding

| Field | Value |
|---|---|
| Description | What is outstanding: the findings not waived, and the trials not landed. |
| Returns | the findings and the trials, each trial marked stale when the state moved since |
| Changes state | no |
| Source | generic: outstanding |

No parameters.

### surface.trajectory

| Field | Value |
|---|---|
| Description | The trajectory in order, landings and admissions alike, with the process records they carried. |
| Returns | the entries, with actor, role and time; and process\_records, in landing order, each with entry, the position (counted from 0) in the entries of the landing or admission that carried it |
| Changes state | no |
| Source | generic: trajectory |

No parameters.

### surface.pairing-version

| Field | Value |
|---|---|
| Description | The pairing and pairing version the instance was made under, and the ones it has. |
| Returns | the entry and the two versions |
| Changes state | no |
| Source | generic: pairing-version |

No parameters.

### surface.whoami

| Field | Value |
|---|---|
| Description | The identity this call is bound to: actor, role, and whether it is a test identity. |
| Returns | the bound identity |
| Changes state | no |
| Source | generic: whoami |

No parameters.
