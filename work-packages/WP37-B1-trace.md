# WP37-B1: trace

Path B's prior art, D-1 (`work-packages/briefs/wp37-b1-brief.txt`, under `wp37-common.txt`, with the ACE's amendments 1 and 2 as PM15 relayed them). Documents only: no code and no node. Worktree `../byoo-wt/WP37-B1`, branch `WP37-B1`, cut from `dev` at `06129c77e`. Started Fri 01 Jan 2027, 09:04.

## Read

`AGENTS.md`; `briefs/wp37-common.txt` and `wp37-b1-brief.txt`; `WP37-scope-of-work.md` whole, with its six defaults; `WP37-decisions.md` (09:00, 09:01 and 09:01); `MISSION-3-decisions.md`, rows 02:22, 08:49 and 08:56. The glossary whole, section 8 by eye. Contracts: C-K7 whole; C-K1.1 to C-K1.8; C-K2.1 to C-K2.4; C-K4.8; C-P2 whole; C-P3 whole; C-P5.4; C-P6 whole; C-P1.6, C-P1.11; C-B5.4, C-B5.9, C-B5.24. T2's page at `WP36-T2` (`git --git-dir=<byoo>/.git show`). The VSM report, sections 4 and 5 (G1, G2) and section 6's question 1. The closure's `fishery/declaration.py` (rules, grants, actions, conditions). `design/sequencing.md` section 8; the head of `trade-studies/playbooks.md`; the crosswalk's *envelope*, *governance surface*, *reach* and *rules of change* rows.

Public sources, each cited on the page: Sha (2001), Seto et al. (1998), ASTM F3269 (store pages, 2017 and 2021), NASA NTRS 20200001756, DLR elib 144352; Ames et al. (2019, arXiv:1903.11199); Ramadge and Wonham (1987), Wonham and Cai (2019), Brandin and Wonham (1994); Ashby (1952, 1960); Beer (1981); SKYbrary's *Flight Control Laws*, ISO 26262-1:2018, SAE J3016_202104, Sarter and Woods (1995), Degani and Heymann (2002); Ostrom (1990), Cox, Arnold and Villamayor Tomás (2010); investor.gov, FINRA and the SEC's 2012 release on limit up and limit down and the market-wide circuit breakers. Found by web search; bibliographic details checked against the search results. No private source opened.

## Calls, each with its reason

1. **One page, `notes/mission-3/response-paths/b-prior-art.md`**, in four sections: what byoo already has for path B, by clause; the sources, each with what it does, what bears on path B, and any drop-in form; best practice by level (amendment 2); the candidates grouped (i), (ii), (iii) (amendment 1). No weights, no picks.
2. **Two facts lead the page**, since every mapping turns on them: the rules only refuse (only players move, and nothing changes a case between calls: the base acts only through LB13's five operations), and permission never reads the state of play (C-P5.4) while admissibility never reads who moves (C-P2.6).
3. **Graduated sanctions are a gap, not a mapping.** Neither admissibility nor permission can key a withdrawal on one player's record; B-i names the roles extension and says it may belong to path A.
4. **The improvement rules are read as the Lyapunov side, not the barrier side** of 2.2: neither form scales with the distance to an edge. A barrier form (B-g) meets C-K4.8 and open point 9, so it is his.
5. **Chain governance is left to A1**, and incident practice cited from T2 (default 4).
6. **Amendment 1's word for the responses is not used**, since it is in the glossary's section 8; the page says "response" and "candidate".
7. **Amendment 2's L3 is named "the gating of what is released onto the game's state"**, with the amendment's *release control* quoted as its phrase, to keep *control* on its own out of prose.

## Checks

Run at Fri 01 Jan 2027, 09:08 and after, in the worktree; output pasted in the report.

## Fix round (fresh review, PM15)

The ten fixes as PM15 listed them, and the optional line in 2.6. Fix 5's range, 0 < γ ≤ 1, was checked against Agrawal and Sreenath (2017), Proposition 4 (RSS proceedings PDF).
