---
type: narrative
kind: scenario
status: draft
title: "The committee asks again"
description: "At renewal the committee asked how long the lab kept consented data and how it would show consent was still good."
claim_type: actual
attributed_to: ["[[lab-member-a]]", "[[lab-member-b]]"]
---

At renewal the [[ethics-committees|committee]] asked two things. The first was how long consented data would be kept: its worry was [[data-retention|data retention]], and it wanted dates. The lab answered with a [[retention-review-calendar|retention review calendar]] kept in [[obsidian|Obsidian]].

The second question was whether [[legitimate-consent-at-forum-scale|consent]] still held at the forum's present size. The lab pointed to the [[participatory-consent-feature|participatory consent feature]] in [[telescope|Telescope]]. The committee accepted both answers, with a note to look again next year.

## Edges told

| from | type | to | note |
|---|---|---|---|
| [[ethics-committees]] | holds | [[data-retention]] | It wanted dates. |
| [[data-retention]] | is addressed by | [[retention-review-calendar]] |  |
| [[retention-review-calendar]] | is provided by | [[obsidian]] |  |
| [[ethics-committees]] | holds | [[legitimate-consent-at-forum-scale]] |  |
| [[legitimate-consent-at-forum-scale]] | is addressed by | [[participatory-consent-feature]] | Pointed to at renewal. |
| [[participatory-consent-feature]] | is provided by | [[telescope]] |  |
