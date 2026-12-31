# The chief engineer's direction on the sequencing engine (31 Dec 2026)

Said in chat on 31 Dec 2026 at about 08:04 (New York), during request 6's sitting, after he answered 6.1 to 6.4 and in place of answering 6.5 to 6.8. Quoted verbatim.

> so bascially we're building a mini blockhain and our game is a bit like a smart conctract. the pending moves are all mempool. the observations need to clear before the moves (their equivalent to oracles in the blockchain world).
>
> a ton of these questions are really detailed about the ledger and nonces and what is essentially the mempool and block ordering. i think we need to step back and run a spike, possibly then do an informed research loop, and a design loop for building the engine that assembles all the potentially asynchronous moves and oberservations and actuations into a canonical event sequenence. we'll need to ensure the ledger rule slot provides our sequencing rules, block sizing, etc. we don't want byoo itself to have to provide all the rules just the machinery for putting them into practice. this is why looking at general purpose tech like smart contracts and blockchains will help.
