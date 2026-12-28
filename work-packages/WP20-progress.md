# WP20 progress (PM10)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Mon 28 Dec 2026, 03:37: W0 in its fix round; W0a merged

- **Merged:** W0a `a3423ddf`: the carve list's end-state id check is frozen at WP19's acceptance (`WP19-final-ids.txt`, 2,051 ids reproduced byte for byte at `7c6aaec2` by the reviewer), so the new and renamed tests of WP20 and WP21 no longer fail it. A fault test for each of an unnamed id, a wrong row and a removed row's id; review PASS; `ci/` green.
- **W0** (Q2 = `5637f533`; baseline 2,191 ids; 47-row rename table; 14 calls; census of 79 terms; 121 file rules over 460 files): first review FAIL narrowly (three records errors, the id table lacking `added` rows, small items); all recomputed by the reviewer (553 census cells, baseline, file rules, mutations). The ACE accepted the size (1,326 lines of code and tests) and decided all fourteen calls as the list's defaults, with `certainty` for the component map's certainty tier and the plain spelling of the retired word in the checker. The fix round is building: the decided New column, those calls, the reviewer's defects.
- **Rework:** W0 (1 round, in progress). **Blockers:** none. **Deferrals:** none. W1 (the check) starts after W0 merges.
