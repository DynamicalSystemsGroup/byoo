# The chief engineer's direction on the sequencing engine (31 Dec 2026)

Said in chat on 31 Dec 2026 at about 08:04 (New York), during request 6's sitting, after he answered 6.1 to 6.4 and in place of answering 6.5 to 6.8. Quoted verbatim.

> so bascially we're building a mini blockhain and our game is a bit like a smart conctract. the pending moves are all mempool. the observations need to clear before the moves (their equivalent to oracles in the blockchain world).
>
> a ton of these questions are really detailed about the ledger and nonces and what is essentially the mempool and block ordering. i think we need to step back and run a spike, possibly then do an informed research loop, and a design loop for building the engine that assembles all the potentially asynchronous moves and oberservations and actuations into a canonical event sequenence. we'll need to ensure the ledger rule slot provides our sequencing rules, block sizing, etc. we don't want byoo itself to have to provide all the rules just the machinery for putting them into practice. this is why looking at general purpose tech like smart contracts and blockchains will help.

At about 08:09, asked where the work sits relative to phase 3's design acceptance:

> split it. do some inside phase three, in order to get the level of detail to parity with the rest of the design at phase 3. then we'll review the whole design at the same level of specification. don't overspecify it. keep in mind we don't need to use a literal blockchain software we're just specifying the design by learning from how those (production) systems work to maintain the state of complex structured multiplayer games. the main difference is that we don't have a trustless model because we can permission our players.
>
> whether we actual use some existing open source tech from the blockchain world to manage ledgers is an implementation detail question

Asked which borderline questions also go to the engine work, he chose all three offered: 6.8 (sensors per variable), 6.13 (the word *envelope*) and 6.2 (refusal combining, which he had ruled (c)).

At about 08:17, on 6.12 (what one tool of the adapter is):

> fold this in to the smart contract research sprint. also look at blockscience work on maids, gds and cadcad again in detail. https://blog.block.science/complex-systems-modeling-maids-gds-cadcad/ there is also plenty of other work on economic games as estimators and the like. going back into our work on mechanism and market design via gds and maids will help build byoo to match our skills in producing games that elicit information or induce desired properties in the system governed

At about 08:26, on 6.14 (the word *answer*), after the list of reserved words and candidates:

> i want a proposed mapping. i do want a term that is for the category of messages that the core system gets from its various other subsystems. it seems like message passing albeit with a lot of preordained pattering. signal may also be on the table. you can do a little glossary spike. keep in mind we want to stay consistent with the glossary work we've already done. remain intuitive for a user and be technically correct. i am well aware these may conflict so you can tradespace it out.

At about 08:32, shown the ten changes made under the mandate, on item 2 (three glossary lines reworded so that no game is said to have a potential):

> a game can have a potential. we just made it so the game designer has to configure one (or more than one); then we will be encoding rules regarding player moves only being admissible if the expected delta potential change is nonpositive (or even even strictly negative with a coeficient). this is precisely the machinery for making a complex game into a potential game with real convergence results. this is something our tooling needs to support. we are just not forcing every game to use it
- **Fifth sitting, Thu 31 Dec 2026, 12:58:** 8.1: "this is an extremely technically detailed question. i want an expert agent provisioned and if you going to force me to make a call i need a list of options with pros and cons so its legible enough for me to make an informed judgement". 8.2: "held apart. we need them to be distinguishable so we can fuse them with an explicit policy." 8.3: "custodian sets bounds to ensure the system works. the game can set shorter bounds that the custodian sets but not longer ones".
- **Fifth sitting, Thu 31 Dec 2026, 14:46:** 8.4: "depends on whether the system is write or an execute. a write should be resolved atomically and execute is as yet unresolved". 8.5: "(c) Rename wrapper". 8.6: "(a) but for this kind of rule specifically it should compose. a sequence of energy conserving/dissapating moves also conserves or dissapates as a sequence".
- **8.4 clarified, Thu 31 Dec 2026, 15:00:** asked which sense of *execute* he meant, he chose "Glossary, replies later".
- **Sixth sitting, Thu 31 Dec 2026, 15:47:** 8.1: "(b) Engine, per case". 8.5: "does bundle work?", then "bundle". Q1: "we need another option that is Action x case filtered. should be a database lookup not an oracle call to get the tool list. am i understanding this correctly? i am just trying to make sure we're making use of databases and not always relying on file paths for everything". Q2: "(b) Byoo, by identity". Q3: "make deciding this part of adding the potential rule. default to both but allow them to be turned off this is basically 2 bits and all 4 options supported".
- **Seventh sitting, Thu 31 Dec 2026, 17:16:** WP30 text: "Approve as written". Refusal link: "b + revisit identity gates." Coupled guard in a row: "in session call it the first time and cache it, so you don't need to call every time". Execute bound: "(a) Bounded". Switches under the null: "(a) Batch only". Names: "settle first / judge in order".

- **Reuse spike, Thu 31 Dec 2026, 17:21:** "one thing i noticed is that we may be re-eventing a dyanamic state machine. there is a very real chance that there is tooling out there what is battle tested that would be better than rolling our own (even if it forced us to revise some of these low level calls). i think you are going to need an exploratory spike. look around the blockchain literature as well as discrete event simulation tooling, and production state machines for safety critical systems. this is a load bearing component. i also got some interesting advice regarding evidentiary burdens if we use byoo for highly autonomous corporate forms." With it he shared advice he had received (an assistant's reply, not committed): the ledger's logging policy as an evidentiary audit trail for a conventional legal entity, and cryptographic commitments (hashing logs to a ledger) without full blockchain execution.
- **Eighth sitting, Thu 31 Dec 2026, 18:23:** WP30-U13: "Approve as written".
- **Thu 31 Dec 2026, 19:30, on WP32's CometBFT conditions:** "to be honest none of these seem bad"; then "keep doing the study. i just want to point out that these are not concerns for me".
- **Thu 31 Dec 2026, 19:33, on adopting the engine:** "basically as we were building i saw familiar patterns that lead me to believe we can adopt rather than invent which is our preferred approach generally. i gave you directions to go hunting and also clarified that many of the low level design decisions you ask me for were sort of finger in the air not canon. what i am seeing so far from your read out is a validation of my intuition that we can adopt rather than build an engine. i want you to finish the analysis but i don't want you to over wait the in the weeds opinions i gave you because they were lower level than i wanted to have to rule on at all".
- **Thu 31 Dec 2026, 19:35, on WP32's trade:** "the trade we should be evaluating is something like 3 engines vs built it ourselves."
- **Thu 31 Dec 2026, 19:51, on WP32's G-1 (writes atomic, 8.4):** "i am willing to yield on the writes are atomic".
- **Fri 01 Jan 2027, 00:21, on the CometBFT round trip (packet A2):** "Yes, allow it".
- **Fri 01 Jan 2027, 01:53, on sensors and actuators:** "you can also vet the koi tools dsg built for sensors and actuators to our common platforms like slack, github and google drive."
- **Fri 01 Jan 2027, 01:53, on the KOI vetting:** "don't bias in favor of koi just be aware of it"; then "would need to win on it own merits".
- **Fri 01 Jan 2027, 01:54, on the KOI vetting:** "the sensors in koi may have write powers which would also make them actuaors according to our model".
- **Fri 01 Jan 2027, 01:56, on the KOI vetting:** "basically koi is a cadidate technology for hookups."
- **Fri 01 Jan 2027, 02:08, before the night:** "i need to go to bed so i will pre approve you start to researchand design mitigations for the named gaps."
- **Fri 01 Jan 2027, 02:09, on the round trip's tests:** "you can rerun tests such as the fisheries test at will and extent to exercise the full capabilities".
- **Fri 01 Jan 2027, 02:21, on the design phase's scope:** "i've extended the scope for you design phase based on what we learned. essentially i am having you determine the closure of our choices to make sure we have "some of everything" working and tests with an extended fisheries example. this doesn;t mean we need locked in components for every piece. but we need something that works so we can sshow our architecture works even if the components are iterated on later"
