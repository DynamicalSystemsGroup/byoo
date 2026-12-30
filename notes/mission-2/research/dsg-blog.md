# The Dynamical Systems Group blog: index, notes and synthesis

Read on 27 Dec 2026 at the chief engineer's request, as background for presenting byoo's documentation. The question it serves: how to keep the code and the guides tight and simple (four roles with narrow, directed authority and tight interface contracts) while making clear that this simplicity lets users assemble systems that are more democratic, effective and legitimate, without assuming a hierarchical governance model.

There are 13 articles (the blog and its sitemap agree). Each was read in full by its own reader, and the notes below synthesise those readers' notes. The ACE's synthesis is section 3. All sources are public, at `https://www.dynamicalsystemsgroup.com/blog/<slug>`.

## 1. Index

| # | Date | Title | Authors | Slug |
|---|---|---|---|---|
| 1 | 2023-02-02 | Disambiguating Autonomy | Zargham, Zartler, Nabben, Goldberg, Emmett | `disambiguating-autonomy` |
| 2 | 2023-04-06 | What Constitutes a Constitution? | Zargham, Alston, Nabben, Ben-Meir | `what-constitutes-a-constitution` |
| 3 | 2023-06-14 | The Animating Purpose of Dynamical Systems Group | Zargham, Ben-Meir | `the-animating-purpose-of-dynamical-systems-group` |
| 4 | 2023-07-31 | An Algorithm Is a Camera | Ben-Meir | `an-algorithm-is-a-camera` |
| 5 | 2023-08-03 | Managing Complexity with Model-Based Systems Engineering | Zargham, Ben-Meir | `managing-complexity-with-model-based-systems-engineering` |
| 6 | 2023-08-08 | Inside the Very Human Origin of the Term "Artificial Intelligence" | Case | `inside-the-very-human-origin-of-the-term-artificial-intelligence` |
| 7 | 2023-09-01 | A Language for Knowledge Networks | Zargham, Ben-Meir | `a-language-for-knowledge-networks` |
| 8 | 2023-10-10 | Method for Functional Decomposition of Organizations and Their Environments | Zargham, Ben-Meir | `method-for-functional-decomposition-of-organizations-and-their-environments` |
| 9 | 2023-10-16 | On the Role of Models in Governance, Economics, and Technology | Zargham, Ben-Meir | `on-the-role-of-models-in-governance-economics-and-technology` |
| 10 | 2023-11-13 | Objects as Reference: First Principles of Digital Organization | Reed | `objects-as-reference-toward-robust-first-principles-of-digital-organization` |
| 11 | 2024-01-09 | Knowledge Networks and the Politics of Protocols | Zargham, Ben-Meir, Nabben | `knowledge-networks-and-the-politics-of-protocols` |
| 12 | 2024-03-19 | Engineering Legitimacy | Ben-Meir, Zargham | `engineering-for-legitimacy` |
| 13 | 2025-09-22 | Meltdown | Zargham, Ben-Meir | `meltdown` |

## 2. Notes, one per article

1. **Disambiguating Autonomy.** Autonomy is relational, not a property. *Functional* autonomy ("autonomy to") splits into strategic (what to pursue: goals, metrics, budgets, policy) and tactical (how). *Political* autonomy ("autonomy from") splits into individual and collective. Governance is collective autonomy making group decisions: slow, giving clear expectations. Operations is individual autonomy getting things done: fast. Operations with no explicit governance breeds hidden, unaccountable governance (Freeman's tyranny of structurelessness). In code-governed organizations, access to change the rules is layered.

2. **What Constitutes a Constitution?** A constitution is defined by function, not form: it delineates an entity's boundaries and entrenches its composition against ordinary decisions and outside pressure, while letting it evolve. *Constitutive infrastructure* is every implementation of that function (code, protocols, documents, norms) and how they relate. *Governance surfaces* (secondary rules) are the mechanisms that change that infrastructure, such as amendment rules, or version control and CI/CD for software. They are entrenched more deeply than what they change. A community is *well-constituted* when its infrastructure embodies its members' values. Inventory what a community already has before prescribing a charter.

3. **The Animating Purpose of DSG.** An organization forms around an *animating purpose*, its mission and values, which mediates how it meets its environment. Purpose comes before structure. DSG's own mission and values are offered as a worked example.

4. **An Algorithm Is a Camera.** Algorithms, like photographs, give *testimony*: a partial perspective shaped by the choices of those who design and use them, not a view from nowhere. Presenting output as objective *naturalises bias*, hiding it rather than reducing it.

5. **Managing Complexity with MBSE.** A *stakeholder* is anyone affected, not only sponsors. Management is a function to engineer, which can be distributed. The life cycle runs from ideation through requirements and design, implementation and testing, and operations and maintenance (tactical: performance under fixed rules), to *governance and evolution* (strategic: interventions in a running system people depend on, accountable to those affected). Models serve legibility, not algorithmic authority. Milestones prevent thrashing.

6. **The Origin of "Artificial Intelligence."** "AI" was coined partly to distance the Dartmouth project from Wiener's cybernetics. The vague label feeds boom-and-bust cycles. Human-guided automation that amplifies people is the realistic aim. Implication: state narrow, checkable claims, and acknowledge the cybernetic lineage.

7. **A Language for Knowledge Networks.** Cheap inter-organizational coordination could let small, specialised organizations network and outcompete large ones. Sharing *knowledge* strengthens each member's pursuit of its own goals; sharing *rules* weakens it. Members keep their boundaries (*internality*) and expose only chosen interfaces. Reflex agents (protocol clients) learn only through the humans who administer them. Access governance is left open.

8. **Method for Functional Decomposition.** An organization is decomposed by mapping its environment's regulatory pressures in four modalities (technical, legal, social, economic) against the constitutive infrastructure it builds to resist or harness them. The method iterates until the map explains the gap between purpose and outcome. Self-executing code is legal and economic infrastructure at once. Roles and modalities map many-to-many. A pressure the organization can influence is a *peer*, not environment.

9. **On the Role of Models.** Every model is an abstraction, valued for *fitness to purpose* over time. Mechanisms set what *can* be done, markets shape what *will* be done, and institutions concern what *should* be done. These are three entangled modes of regulation (constraints, incentives, rules), so mechanism design is never purely objective. Goals and ends flow down; outcomes and means flow back up.

10. **Objects as Reference.** A digital object is a relation between a reference and a referent. *Discriminators* pick referents out and may differ between interpreters. Shared references are *coordination points* that align interpreters without a single arbiter. Referents can overlap, so boundaries are distinct but not always discrete.

11. **Knowledge Networks and the Politics of Protocols.** *Design is governance*: developers' choices set the action space users inherit. User-instanced open source software, which each community deploys and governs, is politically weighty. Standardise only what interoperability requires (*protocolization*), balancing configurational freedom against ease of use. *Self-infrastructuring* means a community designs, owns, governs and maintains its own infrastructure. Upstream components carry hidden politics downstream.

12. **Engineering Legitimacy.** Legitimacy is sensed, not measured: processes that the required stakeholders accept enough to leave in effect. Institutional complexity is bounded below by the functions needed and above by legitimacy, because illegibility and inefficiency grow with complexity. Liberty, equality and agency are essentially contested, so they are trade-off curves. In digital systems all liberty is positive, since code sets the affordances. Agency is principal-agent delegation, with process (tactical) set against outcome (strategic). Warning: when code is the final authority, *admissible* collapses into *permissible*.

13. **Meltdown.** Generative AI moved the bottleneck from generation to judgment. *Regulative* systems (feedback that monitors, validates and constrains) keep systems viable; feedforward without calibration eventually diverges. *Verification* (built right, against a specification) can be automated. *Validation* (the right thing, fit for purpose) needs human judgment. There is no neutral infrastructure. The aim is co-regulation among humans and machines.

## 3. Synthesis (ACE)

**The blog supports his thesis directly. Tight roles are what make a system governable; they do not presuppose a hierarchy.**

1. **byoo is constitutive infrastructure, and configuration management is its governance surface.** A game's roles, sockets and contracts delineate its boundaries and entrench its composition: they are what ordinary play cannot change (2). What changes the game is versioned declarations, review, merge and release. In the blog's terms that is the governance surface, entrenched more deeply than what it changes. "Configuration management is the implementation of governance decisions" is this idea, applied. The documentation can say so plainly and cite it.

2. **Directed authority is about decision rights, not ranks.** Each role is defined by which decisions it may make: strategic or tactical, what or how (1, 12). It is not defined by whom it commands. Any role can be held by one person, a team, a community or an agent (5), and the same people may hold several roles with different affordances. That is how the documentation can present narrow roles without implying a chain of command.

3. **Narrow roles enable legitimacy; they do not guarantee it.** Explicit roles make authority legible and contestable, which is where legitimacy is sensed (12). They prevent the hidden governance that structurelessness breeds (1). Complexity is capped by legitimacy, because illegible systems lose acceptance (12). This is the strongest support for his intuition that loose roles get messy, illegible and harder to govern. The documentation should claim enablement, not guarantee.

4. **"Prescribes no governance model" is accurate; "neutral" is not.** Several articles warn that design is governance and that no infrastructure is neutral (4, 9, 11, 12, 13). The core's choices of roles, admissible actions and defaults are a structural position. The documentation should say what the core decides (the roles and their interfaces) and what it leaves to users (who holds them, and how they decide), and never call the core neutral.

5. **Admissible is not permissible.** The code sets what is admissible. A community decides what it sanctions (12). byoo's guards (MUST versus SHOULD, warnings that never block) and its separation of rules from play are the mechanism. The governing-a-game guide is where the difference is explained.

6. **Machines verify; people validate.** Verification against the declared contracts is the code's job. Fitness for purpose is human judgment (13). This matches his earlier ruling and the designer's role: encoding is verifiable; interpreting data and judging the game is validation.

7. **Loops, and their time scales.** Goals flow down and outcomes flow back (9). Governance is slow and strategic, operations fast and tactical (1, 5), and governance and evolution is intervention in a running system (5). This is the quadrant loop. The operators' experience returning to governance must be an explicit path in the documentation, not implied.

8. **The game is a model, and every view is a perspective.** The designer's encoding carries value judgments (4, 9). Each role's view should say what it leaves out, and metrics are objective only given the choices of what to value (as in *Contextualizing Cred*).

9. **Standardise only what interoperability needs.** User-instanced software, deployed and governed by each community (self-infrastructuring), is the deployment picture (11). byoo's sockets and interface standards are its protocolization. The custodian concentrates power, so the guidance should say who holds it in a given deployment.

10. **Stakeholders include the affected.** The four roles cover those who govern, design, run and play. People affected by a game's outcomes are stakeholders too (5), and the governance guide should say so.

**For the glossary** (with the article in brackets):
- governance surface [2];
- constitutive infrastructure [2, 8];
- strategic and tactical (decision rights) [1, 12];
- admissible versus permissible [12];
- verification versus validation [13];
- legitimacy, as acceptance by the stakeholders a process needs [12];
- stakeholder [5];
- fitness to purpose [9];
- self-infrastructuring [11].

**On "command" or "governance."** The blog uses governance for collective, strategic decision-making (1, 5). "Command" reads as command-and-control, which the blog works against (13). "Governance" fits the role better, provided the documentation is clear on one point: the designer's encoding and the custodian's releases are how governance decisions take effect, so governance is not that role alone.

**For the documentation's shape:**
- an explanation page on why the roles are tight: constitutive function, decision rights, the governance surface, and legitimacy's cap on complexity;
- a page on what byoo does not decide;
- the governing-a-game guide, written in governance-surface terms, using open source practice as the worked pattern;
- the cybernetic lineage acknowledged in the concepts.
