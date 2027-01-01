# A design test: a guild game for an open-source library

**Status.** Backlogged by the chief engineer on 01 Jan 2027, 11:59, to start after the design documentation revision and to run in parallel with the fishery case. His words:

> my next major design test is for you to design a game (and document the organization) for using this framework (https://paragraph.com/@guildguild/guilds-reference-architecture); since its also a reference architecture you need to pick a concrete case such as maintaining an open source library up to published standards best practices. lots of data about metrics as well as human dynamics come from apache and the linux foundation. you can backlog this test until after we've finished the design documentation revision. this test should run in parallel to the case test for a fishery

## What the test is

Design a byoo game, and document the organisation around it, for a guild built on the guilds reference architecture (Zargham and Gist, "Guilds: a Reference Architecture", Guild Guild blog, June 2025). Because that is itself a reference architecture, the test picks one concrete case: a guild that maintains an open-source library to published standards and best practices. Metrics and human dynamics are drawn from public material from the Apache Software Foundation and the Linux Foundation.

## First reading of the reference architecture (to check when the test starts)

- **A guild** ties shared work to transparent accounting of who contributed and how much, so funders can see the work and members spend less on coordinating. Its stated principles are structural minimalism, governance minimization and adequate transparency.
- **Three layers:** members' own work (mostly outside any system); curation and measurement (membership, attribution and weighting rules, and a versioned registry of members and weights); and value capture and distribution (a reserve, an allocation rule, and proportional payout).
- **Three components:** governance, the registry and the allocator, with the reserve as the guild's public identity.
- **A first mapping to byoo, to test, not assume:** members are players; the membership, weighting and allocation rules are rules; attribution scores are metrics; the registry is the ledger; the reserve's signers are a custodial role; governance sets membership and weighting. The architecture names no designer, so the test shows where that role falls.

## What the test should show

That a game of this kind is easy to design and to govern with byoo as built, its organisation legible, with no new feature: slots filled, guides followed. Where it needs something byoo lacks, that is a gap, researched and traded as the standing rule says.
