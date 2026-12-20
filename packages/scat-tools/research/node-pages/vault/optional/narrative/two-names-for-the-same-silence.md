---
type: narrative
kind: scenario
status: done
title: "Two names for the same silence"
description: "The ethnographers kept two phrases for one problem, members who do not answer, and the same reminder served both."
claim_type: actual
attributed_to: ["[[lab-member-b]]", "[[lab-member-c]]"]
---

The [[ethnographers]] had two phrases in their notes for what looked like one problem. Some entries spoke of [[members-not-replying|members not replying]], and others of [[unanswered-direct-messages|unanswered direct messages]]. Reading the entries side by side, the working group found the same people, the same rounds and the same remedy under both phrases.

Both were met with the [[direct-message-reminder|reminder message]] that the [[forum-bot|forum bot]] sends. Both sit inside the larger worry of [[closing-the-loop|closing the loop]], which the [[telescope|Telescope]] notes tracked round by round.

The notes do not say whether the group meant to keep the two phrases apart. They record only that the same reminder was applied to both.

## Edges told

| from | type | to | note |
|---|---|---|---|
| [[ethnographers]] | holds | [[members-not-replying]] | One phrase in the notes. |
| [[ethnographers]] | holds | [[unanswered-direct-messages]] | The other phrase, for the same rounds. |
| [[members-not-replying]] | is addressed by | [[direct-message-reminder]] | The same reminder. |
| [[unanswered-direct-messages]] | is addressed by | [[direct-message-reminder]] | The same reminder. |
| [[direct-message-reminder]] | is provided by | [[forum-bot]] |  |
| [[ethnographers]] | holds | [[closing-the-loop]] | The larger worry both sit inside. |
| [[closing-the-loop]] | is addressed by | [[durable-shared-records]] | Tracked round by round. |
| [[durable-shared-records]] | is provided by | [[telescope]] |  |
