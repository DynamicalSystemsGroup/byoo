# Governing a game encoded as code: lessons from SourceCred

A research note for the documentation design (27 Dec 2026). It was read at the chief engineer's request as background for the four stakeholder roles and for the guides' section on collective governance. Two public sources:
- Ellie Rennie, *The CredSperiment: An ethnography of a contributions system*, draft 2, 13 September 2023 (SSRN 4570035);
- M. Zargham, *Contextualizing Cred: SourceCred Research Status Report*, 13 May 2019 (HackMD). The 2019 *Network Formation Games* essay was drawn from it.

The report was read in part: its later sections came back summarised, not verbatim.

## What the sources say

- **SourceCred as a game.** Contributions arrive as nodes and edges of an attribution graph, and scores come from the graph's structure, not from counting actions. The 2019 report frames this as a network formation game and names, as its next step, its study as a dynamic game with strategic contributors.
- **Every metric is objective, conditioned on subjective choices of what to value.** Weights, seeds and rates are those choices. The report lists who made each one, and treats the designer's choices as an obligation, since they shape play.
- **Sensitivity.** Small parameter changes flipped which contributor dominated on simple reference graphs (line, star, tree, a sybil cluster). The results were relatively insensitive to the heuristics, and hypersensitive to the rates and seeds.
- **Governance stalled on legibility.** In the ethnography, the weights changed only a few times in the experiment's life. Contributors had no process for changing them, and no easy means to do so even had there been one. The design was described as having no guardrails, and the system as hard to understand and to simulate. Without a way to test a proposed change, people adapted their behaviour to the algorithm instead of adapting the algorithm to the community.
- **The missing apparatus.** Early advice was to ship a way to sensitivity-test changes that needs no data science expertise, so anyone could propose a change and see its consequences before it took effect.
- **Terraforming.** The ethnography calls the governance it envisioned terraforming: a group alters the terrain on which it interacts, and the terrain sets the actions available. It governs the rules, not the players, and here the players are the ones reshaping their own milieu.
- **One set of weights forces a collapse.** A participant observed that a single source of truth for the weights is hard to sustain. Several sets, compared side by side, might have kept the system responsive.
- **Voice matters, even when scores barely move.** Having a say in the parameters made participants happier with the results.
- **Time scales.** The report advises changing rates and heuristics slowly, and separating time scales to resist gaming. *Disambiguating Autonomy* (Dynamical Systems Group, 2023) makes the same split: governance is slow, operations fast.
- **Constrain the reachable actions** rather than assume rational players.

## What it means for byoo

The quadrant model reads directly onto these failures. Command's goals and the designer's parameters must be explicit, versioned and attributable. The designer needs data and a way to evaluate a change before it is released. The operators need views that show the inputs behind a number, not only a rank. A community in all four roles needs a process to decide.

**In the code** (most of it is already in the design):
- the sockets declared as data, versioned, with each parameter named, so a change is a new declaration and not an edit to buried constants. This is the mandate and the metric version, plus interface-standards finding 1;
- the same game runnable against emulated hookups, so a proposed change can be tested before release, and two deployments can run side by side (example E9);
- reachable actions bounded by roles and grants (Proposition 1);
- each operator's listing carrying its relevant information, not a bare score.

**In the documentation:**
- **A section on governing a game as an open source project is governed:** how command and the designer decide goals and parameters collectively, how a change is proposed, tested in simulation and released, and how operators' experience returns to command. This is the higher order of governance that calibrates and redirects a game.
- **Terraforming as the explanation of byoo's stance:** the game governs the rules and the affordances, never the players.
- **Calibration and sensitivity testing as a how-to for the designer,** with reference cases.
- **Time scales:** release changes slowly. Operations run fast inside a game that changes on governance's slower clock.
- **Several candidate parameter sets** evaluated side by side before one is released.
