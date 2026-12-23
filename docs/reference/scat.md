# scat

The installed pairing scat: the operations offered for it beside the [generic operations](generic.md), and its attributes. Back to the [index](README.md).

## Operations of this pairing

### act.check

| Field | Value |
|---|---|
| Description | Declared action \`check\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: check |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.status

| Field | Value |
|---|---|
| Description | Declared action \`status\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: status |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.stub

| Field | Value |
|---|---|
| Description | Declared action \`stub\`. Effect: record. Record types it may write: affordance, concern, stakeholder, technology, narrative, contributor. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: stub |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given. It reads these members: \`name\` (required): the name of the new page: a-z, 0-9 and single hyphens (its file name without \`.md\`); \`type\` (optional): the page's type, such as \`concern\`; give it, for SCAT refuses a stub with none. |

### act.attribution

| Field | Value |
|---|---|
| Description | Declared action \`attribution\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: attribution |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.index

| Field | Value |
|---|---|
| Description | Declared action \`index\`. Effect: record. Record types it may write: index. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: index |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.set\_status

| Field | Value |
|---|---|
| Description | Declared action \`set\_status\`. Effect: status. Record types it may write: affordance, concern, contributor, narrative, stakeholder, technology. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: set\_status |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given. It reads these members: \`record\` (required): the page, by its record name (its path); \`to\` (required): the status to set the page to, such as \`draft\` or \`done\`. |
| signature | attachment | declared required; checked by the base when the act lands, not before | declared attachment \`signature\`: requirement required; lands: yes; attests: yes; a person role only: yes |

### act.stub\_links

| Field | Value |
|---|---|
| Description | Declared action \`stub\_links\`. Effect: record. Record types it may write: affordance, concern, stakeholder, technology. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: stub\_links |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.record\_statement

| Field | Value |
|---|---|
| Description | Declared action \`record\_statement\`. Effect: record. Record types it may write: affordance, concern, stakeholder, technology, narrative. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: record\_statement |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.remove\_statement

| Field | Value |
|---|---|
| Description | Declared action \`remove\_statement\`. Effect: record. Record types it may write: narrative. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: remove\_statement |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.record\_edge

| Field | Value |
|---|---|
| Description | Declared action \`record\_edge\`. Effect: record. Record types it may write: affordance, concern, stakeholder, technology, narrative. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: record\_edge |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.remove\_edge

| Field | Value |
|---|---|
| Description | Declared action \`remove\_edge\`. Effect: record. Record types it may write: narrative. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: remove\_edge |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.link\_page

| Field | Value |
|---|---|
| Description | Declared action \`link\_page\`. Effect: record. Record types it may write: link. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: link\_page |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.fingerprint

| Field | Value |
|---|---|
| Description | Declared action \`fingerprint\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: fingerprint |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.edge\_table

| Field | Value |
|---|---|
| Description | Declared action \`edge\_table\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: edge\_table |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.layered

| Field | Value |
|---|---|
| Description | Declared action \`layered\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: layered |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.trace

| Field | Value |
|---|---|
| Description | Declared action \`trace\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: trace |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.evidence

| Field | Value |
|---|---|
| Description | Declared action \`evidence\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: evidence |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.review

| Field | Value |
|---|---|
| Description | Declared action \`review\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: review |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.recurrence

| Field | Value |
|---|---|
| Description | Declared action \`recurrence\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: recurrence |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.set\_broader

| Field | Value |
|---|---|
| Description | Declared action \`set\_broader\`. Effect: record. Record types it may write: affordance, concern, stakeholder, technology. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: set\_broader |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.merge

| Field | Value |
|---|---|
| Description | Declared action \`merge\`. Effect: record. Record types it may write: affordance, concern, stakeholder, technology, narrative, link, index. Carries its actor: none. Supports a trial: yes; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: merge |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.rename

| Field | Value |
|---|---|
| Description | Declared action \`rename\`. Effect: record. Record types it may write: affordance, concern, stakeholder, technology, narrative, link. Carries its actor: none. Supports a trial: yes; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: rename |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.where\_used

| Field | Value |
|---|---|
| Description | Declared action \`where\_used\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: where\_used |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.export\_edges

| Field | Value |
|---|---|
| Description | Declared action \`export\_edges\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: export\_edges |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.overview

| Field | Value |
|---|---|
| Description | Declared action \`overview\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: overview |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.find

| Field | Value |
|---|---|
| Description | Declared action \`find\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: find |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.item

| Field | Value |
|---|---|
| Description | Declared action \`item\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: item |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.narrative

| Field | Value |
|---|---|
| Description | Declared action \`narrative\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: narrative |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.statements

| Field | Value |
|---|---|
| Description | Declared action \`statements\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: statements |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.plot

| Field | Value |
|---|---|
| Description | Declared action \`plot\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: plot |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.follow

| Field | Value |
|---|---|
| Description | Declared action \`follow\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: follow |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### act.report\_section

| Field | Value |
|---|---|
| Description | Declared action \`report\_section\`. Effect: read. Record types it may write: none. Carries its actor: none. Supports a trial: no; a trial by default: no. |
| Returns | with \`trial\`: the trial and its handle; with \`land\`: the landing; or the base's refusal |
| Changes state | yes |
| Source | action: report\_section |

| Name | Kind | Required | Description |
|---|---|---|---|
| mode | text | required | \`trial\` runs the action without applying it; \`land\` applies it |
| trial | handle | optional | the handle of a trial, when this landing is its second act |
| params | object | optional | the parameters handed to the action's operation, as given |

### read.every\_narrative\_is\_done\_and\_the\_whole-vault\_check\_has\_no\_errors

| Field | Value |
|---|---|
| Description | Declared reader \`every narrative is done and the whole-vault check has no errors\`, run over the state at one version. |
| Returns | the reader's answer |
| Changes state | no |
| Source | reader: every narrative is done and the whole-vault check has no errors |

No parameters.

## Attributes

This pairing states no attributes.
