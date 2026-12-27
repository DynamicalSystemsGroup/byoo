# Trade study: the oracle interface and the declaration it serves

WP13 unit U3, deliverable D-3; form per `notes/architecture-practice.md`. Logical level only. "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "F-" ids are `functional.md`'s; "RS3" is `notes/mission-2/research/RS3-oracle-interfaces.md`. The vector's own declared form is decided in `blocks-and-metrics.md` (B1, a versioned data declaration); this study decides what an oracle is and what is refused, and when.

## Question

What does an oracle look like to the base, so that:

- an oracle that breaks the interface is refused at assembly, and an output that is not a finite, non-negative vector of the declared length is refused at run time (F-B6, F-B29; mission R-7);
- an oracle written outside byoo's pipeline drops in unchanged (F-B29; mission R-7, G1);
- "cannot be determined" is typed apart from malformed output and from a code failure (F-B8, F-B20, F-I7; mission R-5);
- the declaration it serves (names, version, tolerance) is checked against it (F-B30, F-C3; mission G4)?

It is hard to undo: WP14's oracle contract, every class author's oracles and the contract suite are written against it. Mission R-7 fixes what is refused and when; the open choice is the form of the interface that makes those refusals possible without taxing outside oracles.

## Sources

- `notes/mission-2/research/RS3-oracle-interfaces.md`: findings 1 to 8 (batch shape, names, loss sign, estimator discipline, protocol limits, scikit-learn and tradespace practice), 9 (conditioning), 11 (failed evaluation), 12 (what to refuse, and when), "What byoo takes, what it leaves" and "Feeds".
- `RS6-mission-twin.md`, finding 4 (the engine seam: a heavy engine is an oracle) and "Which of byoo's contracts would have to hold", metric vector line: a slow, remote, fallible oracle is tolerated and its failure typed apart from a finding.
- Weighed against directions 55 to 57: RS3 was written before them. It assumes no first-mission behaviour; its "agent's default" of no pipeline library agrees with direction 57. RS3 does not examine gds-core beyond one class (finding 10); the `gds-core` study covers the rest.
- Gap: RS3 read scikit-learn pages in part (its "thin" list); the typing page's section on protocol checks was unread. No oracle was run.

## Alternatives

| Id | Option | Concretely |
|---|---|---|
| O1 | Structural interface plus explicit checks (build, thin) | An oracle is a callable taking a batch of states and returning an array of shape `(n_states, k)`. Names, version and tolerance live in the vector's declaration, and the oracle may report them, in which case they must match. Assembly inspects the signature, compares names and calls once on a probe batch; each call is checked for shape, finiteness and sign. A typed "cannot be determined" is a value distinct from output and from an exception. |
| O2 | An abstract base class every oracle subclasses | The same checks, enforced by inheritance. |
| O3 | scikit-learn's estimator and scorer convention, reused as is | Samples by features in, a score out, larger is better, named scorers in a dictionary, `error_score` for failures (RS3 findings 1 to 3, 11). |
| O4 | tradespace's `Oracle` protocol, reused as is | A row call and a data-frame call, names as class attributes, an evidence kind kept outside the protocol (RS3 finding 7). |
| O5 | A bare callable | Whatever the author supplies; only run-time output checks. |

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | An outside oracle drops in unchanged | F-B29; mission R-7, G1 | 0.20 |
| 2 | Interface breaks refused at assembly; bad output refused at run time | F-B6, F-B29; mission R-7 | 0.25 |
| 3 | Malformed, cannot be determined and code failure typed apart | F-B8, F-B20; mission R-5 | 0.15 |
| 4 | The declaration's names, version and tolerance are checkable against it | F-B30, F-C3; mission G4, R-7 | 0.15 |
| 5 | Core size and dependencies | F-B40; mission R-12, G8, direction 57 | 0.15 |
| 6 | A heavy or remote engine binds as an oracle, through the drop-in interface | F-I2; mission G1; RS6 finding 4 | 0.10 |

## Scores

| | O1 | O2 | O3 | O4 | O5 |
|---|---|---|---|---|---|
| 1 | 5: the oracle carries no byoo metadata; the declaration holds it | 1: an outside oracle must be wrapped to inherit | 3: scikit-learn objects work, with the sign negated (RS3 3) | 2: must expose the protocol's names and two calls | 5: any callable |
| 2 | 4: signature, names and a probe call refuse at assembly; meaning is not checkable | 5: the class check is exact, but only for what it names | 2: shape errors raise, nothing is checked against the declaration | 3: presence only (RS3 5); refuses an unknown variable by name | 1: nothing to check at assembly |
| 3 | 5: three outcomes, three types | 4: as O1, once the class is adopted | 2: `nan` or an exception; untyped (RS3 11) | 2: raises `ValueError`; no "cannot be determined" in the code read | 3: output checks only |
| 4 | 5: the declaration is the source | 4: as O1 | 2: input names are checked, not losses | 3: names, but no tolerance or version | 3: the declaration alone |
| 5 | 4: a protocol and a checker | 4: the same | 1: a pipeline library in the core (RS3 "Leaves") | 2: a package and a data-frame library; size not measured (gap) | 5: nothing |
| 6 | 4: latency is physical; the failure types are not | 3: heavy engines must subclass | 3: no remote form | 3: its evidence kinds cover simulation, but via data frames | 4: any callable |
| **Total** | **4.50** | **3.55** | **2.15** | **2.50** | **3.30** |

## Robustness

Throwaway script, not kept. Method: Python `random`; weights, 20,000 draws of independent exponential(1) values normalised to sum 1 (Dirichlet(1)), seed 1; cells, 20,000 draws in which every cell of every option shifts independently by -1, 0 or +1 with equal probability, clipped to 1 to 5, at the base weights, seed 2 (reseeded before each); totals rounded to 9 decimals and a tie goes to the first-listed option; single-weight sweeps in steps of 0.001 with the other weights rescaled in proportion. Shares are rounded.

- O1 leads O2 by 0.95. Two single weights flip it: the refusal criterion (2) above 0.62 (base 0.25) hands the lead to O2, and the core-size criterion (5) above 0.61 (base 0.15) hands it to O5. Neither is near its base. Random weights (20,000 draws): O1 95%, O2 3%, O5 3% (rounded). Cells varied by one point: O1 98%, O2 2%.
- O3 and O4 lead in none of the tests above; both score 2 or less on criterion 1, 2 or 5 against O1.
- O1's cell most open to doubt is criterion 2: whether a signature inspection and one probe call refuse enough wrong oracles. RS3 says a protocol alone cannot (finding 5); a phase-3 prototype settles the probe's sufficiency. At 3 there, O1 stays first (4.25).

## Recommendation

For the ACE's call (logged in `WP13-decisions.md`, held to M5).

- **O1.** The oracle interface: a batch of states in, `(n_states, k)` losses out, losses non-negative and smaller is better. The vector's declaration carries names, version and tolerance; an oracle may report them, and a mismatch is refused. Assembly refuses a missing call, a signature that does not take a batch, names that differ from the declaration, a missing tolerance and a probe call of the wrong shape. At run time the base refuses output that is not finite, non-negative and of the declared length, and types "cannot be determined" and a code failure apart (RS3 finding 12). Logical interface: the **oracle interface** bound by the **metric vector's declaration**; the domain–metric coupling says which state each oracle reads (F-C9).
- Why a name is a declared one: an oracle written outside byoo carries no byoo metadata, so the declaration supplies the names; RS3 finding 2 proposed names as an oracle attribute, and this study relaxes it to "may report".
- Adds to the core: a protocol and a checker; no dependency. Nothing here asks the mission to change.

## Losing options and what would reopen them

- **O2 (base class).** Reopen if outside oracles are found to be written to byoo anyway, so that dropping in unchanged stops mattering; or if the probe call proves too weak and class membership is the only reliable check.
- **O5 (bare callable).** Reopen only if the assembly checks are dropped from mission R-7.
- **O3 (scikit-learn as is).** Reopen if the core needs a pipeline library for another reason (mission R-12); the sign and typing gaps remain.
- **O4 (tradespace's protocol).** Reopen if tradespace's oracles are the main oracles classes use, so that matching them saves wrapping; then the adapter sits outside the core, and a typed "cannot be determined" would still need adding.
