# Brief: a stress review of byoo's adaptive and response layers

**Commissioned by** the ACE at the chief engineer's request (`work-packages/MISSION-3-decisions.md`, the row of this
commission). **Archetype:** resilience and safety engineering for socio-technical and cyber-physical systems
(operating envelopes, runtime assurance, graceful degradation, incident response), read alongside control theory and
institutional analysis. **Output:** one report, returned as markdown in your final message; the ACE saves it verbatim
in `notes/consultations/`. Read-only; non-binding; research only. It adds no scope: what, if anything, changes is
decided later.

## The question

Can byoo's design, with the work now in flight, handle real games under stress? Judge it against the chief engineer's
layered model of adaptation and response, which frames this review:

1. **Adaptation inside the game:** adaptive channels that operate within the system, through the game's own rules.
2. **Adaptation onto the game:** changes to the game itself, specified by the game designer and enacted by the
   custodian (versions, release control).
3. **Governance on the pair:** governance operates on the designer and custodian together, not on play directly.
4. **Inside the game, by state of play:**
   - the nominal situation, with play within its envelopes;
   - response paths inside the game that bring play back within its envelopes when it deviates;
   - clear paths for graceful shutdown or degraded capability when it cannot be brought back.

**Slots, not features.** This review is part of the design loop that gets byoo's design over the line. The aim is to
avoid adding features and to design slots. For each layer, ask first whether an existing slot or contract already
carries it (world model, rules, roles, metrics, ledger, playbooks, couplings, and the hookups and custodian's bounds
around them); if not, which slot's contract would need widening, and how little; and only last whether a new slot is
needed. Recommend no feature that a slot's contract and a component filling it would not carry.

A byoo game is part of an organisation, not all of it: its computational policy and ledger machine, built on an
executable specification. Judge what byoo must afford at its boundary, and say what rightly belongs to the
organisation around it.

## What to produce

1. **Summary verdict** (a few lines).
2. **The layers, as slots**: for each of the layers above, the slot or contract that carries it today (with file and
   section), what the work in flight adds, and what is missing, marked covered, in part or missing. Where missing, name
   the slot whose contract would widen (and the clause), or argue for a new slot with its job, its place in the game
   profile (must, should or may) and its contract's shape; the bare game stays unchanged.
3. **Stress scenarios**: six to ten concrete scenarios on byoo's example games (the extended fishery first), each
   pushing a layer hard, for example a sensor that fails during a stock collapse, a quota change that must take force
   while moves are queued, a custodian outage, a designer's bad release, a governance dispute over the pair, an
   adversarial player at an envelope's edge, or cascading degradation. For each: what the design does today, where it
   breaks, and which slot's contract would have to carry it.
4. **Consolidated scope review**: read the scopes and pages in flight together (WP36-T2, WP37 with its amendments 1
   and 2 and the withdrawn amendment 3 as research input, A1 and B1), and say where they overlap, where they leave a
   layer uncovered, and where they risk adding more than the smallest set of affordances. Recommend, do not decide.
5. **Graceful shutdown and degradation**: whether byoo can express a safe state defined in advance, reduced service
   rather than a stop, and an orderly wind-down, and at which layer each belongs.
6. **Questions for the chief engineer**: problem-level only, with plain options.

Each finding is stated so it could be shown wrong, with evidence by file and section, ranked, and each
recommendation with its cost and whether it would touch a contract's meaning or the glossary.

## What to read

In byoo: `docs/vocabulary/glossary.md`; `MISSION-3.md`; `notes/mission-3/design/README.md` and
`whole-design-review.md`; the contracts in `notes/mission-2/architecture/contracts/`;
`notes/mission-3/design/sequencing.md`; `notes/mission-3/closure/README.md` and its fishery; `notes/mission-3/examples/`;
`notes/consultations/vsm-byoo-substrate.md`; `work-packages/WP36-scope-of-work.md`, `WP37-scope-of-work.md`, and
their decisions files. The pages in flight, which are not yet on `dev`, and the chief engineer's own materials are
named in the ACE's prompt to you, not here.

## Bounds

Read only; use Bash only for read-only checks; never run commands inside repositories outside byoo. The repository is
public: name no private individuals (say "the chief engineer") and no private source. His materials are read for
understanding only: do not name, quote or cite them, except a public preprint the prompt names; anything drawn from
them is put in your own general terms. Keep it to the length of a thorough consultancy memo.
