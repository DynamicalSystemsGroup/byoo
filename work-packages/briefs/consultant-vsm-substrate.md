# Brief: a Viable System Model review of an organisation run on byoo

**Commissioned by** the ACE, at the chief engineer's request (`work-packages/MISSION-3-decisions.md`, the row of
this commission). **Archetype:** the Viable System Model (Stafford Beer), practised at a senior level. **Output:** one
report, returned as markdown in your final message; the ACE saves it verbatim in `notes/consultations/`. Read-only;
non-binding; this pass only reports. What, if anything, to do with it is decided later.

## The question

byoo is meant to be a minimum viable, reusable substrate for design and operations: an organisation runs its work as
*games* on it. Map **byoo's affordances** (what its design lets an organisation built on it do) onto the Viable
System Model, and judge how well a byoo-run organisation could be viable in Beer's sense.

The subject is byoo's design as a substrate, not the team currently building byoo. Where the building team's own
practice illuminates an affordance (for example, how it uses roles, gates or decision records), you may cite it as
an example, but do not review the team.

## What to produce

1. **Summary verdict** (a few lines): can an organisation run on byoo, as designed, be viable? What is strongest,
   what is missing?
2. **The mapping**, in a table per recursion level you find meaningful (at least the system in focus, one game or a
   set of games, and one level down): for S1 to S5, the 3–4 homeostat, S3* (audit), the algedonic channel, and the
   environment, name the byoo affordance that plays the part (glossary term, contract clause, slot or part), with its
   evidence by file and section, or write "absent".
3. **Variety and channels**: where byoo's affordances amplify or attenuate variety between a game and its environment
   and between a game and its governance; which channels exist, which are missing, and whether each has a transducer.
4. **Recursion**: does byoo's design let a game contain games, or a set of games be governed as one system, with the
   same structure at each level? Evidence either way.
5. **Fitness findings**, ranked into structural, significant and minor gaps. Each is stated so it could be shown
   wrong, with its evidence, and each recommendation carries its cost and whether it would touch a contract's meaning.
6. **Questions for the chief engineer**: problem-level only, with plain options.

## What to read

Start with these, in order, and follow their references as far as you judge useful:

- `docs/vocabulary/glossary.md`: byoo's words, including *participant*, *governance*, *custodian*, *principal*,
  *game*, *player*, *role*, *rule*, *metric*, *potential*, *play* and *playbook*, *signal*, *verdict*, *hookup*,
  *adapter*, *plugin*, CI/CD and CA/CP.
- `README.md` and `MISSION-3.md`: what byoo is for and the current mission.
- `notes/mission-3/design/README.md`: the design record's index.
- `notes/mission-2/architecture/contracts/` (`README.md`, `parts.md`, `couplings.md`, `bindings.md`, `adapter.md`):
  the contracts C-P, C-K and C-B.
- `notes/mission-3/design/sequencing.md`: the engine that orders moves, readings and actuations.
- `notes/mission-3/design/whole-design-review.md`: the chief engineer's review packet, including the open items.
- `spec/functional/`, `spec/logical/` and `spec/physical/`: the executable specification, at the three levels.
- `notes/mission-3/examples/`: the example games (dock gate, fishery, review desk, route choice, tender).
- `notes/mission-3/closure/README.md`: which parts are working, stand-in or missing today.
- `notes/mission-3/research/mitigations/`: the gaps found on the engine and how each is mitigated.

byoo draws on Ostrom's institutional analysis and on control theory (operators as controllers, analysis as
feedback). Where those frames meet Beer's, say so.

## Bounds

Read only; use Bash only for read-only checks; never run commands inside repositories outside byoo. Name no private
individuals or private sources. Keep the report proportional: aim for the length of a thorough consultancy memo,
not a book.
