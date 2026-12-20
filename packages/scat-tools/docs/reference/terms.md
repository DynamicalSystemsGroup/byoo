# Terms

Each word in one sense, as the glossary fixes it. See [Coding](../coding.md).

## Across the work

- **SCAT**: The method this tool supports: coding narratives into four node types.
- **node**: One stakeholder, concern, affordance or technology; its page is a node page.
- **stakeholder**: A set of people who share a stake in the work, the first layer.
- **concern**: What a stakeholder cares about, in the stakeholder's own words: a need, a worry or a goal.
- **affordance**: What a technology offers that addresses a concern.
- **technology**: A tool, device or service that provides an affordance.
- **edge**: A typed connection between two nodes, of one of eight types: `holds`, `is addressed by`, `is provided by`, `threatens`, `is raised by`, `is undermined by`, `reinforces` or `pulls against`.
- **layer**: All the nodes of one type, in the order `stakeholder`, `concern`, `affordance`, `technology`.
- **narrative**: One story drawn from the field notes, on one `narrative` page.
- **synthesis**: The common patterns found across narratives, drawn out by the coder's judgement.
- **pattern**: What recurs across narratives, in a node or an edge, under different names.
- **abstract and concrete**: A concrete name is what one account said; an abstract one is the pattern it belongs to.
- **vault**: The folder of Markdown files Obsidian opens; one git repository.
- **page**: One Markdown file with a `type` in its frontmatter.
- **field**: One key in a page's frontmatter, such as `status` or `kind`.
- **type**: A defined category of page, named in the page's `type` field.
- **status**: How far a page has got: `stub` (a name), `draft` (content, incomplete) or `done` (complete and signed off by the coder).
- **stage**: Where a project is in its lifecycle: plan, capture, code, synthesise, analyse, report or validate.
- **transition**: A move from one stage to another, made on a person's word.
- **organiser**: The one person accountable for the elicitation, from plan to report.
- **actant**: A type of party that acts on a vault: the human user, the AI assistant or the CLI tools.
- **coder**: The person who owns interpretation and signs off `done`.
- **assistant**: An LLM, where allowed, that helps the coder and decides nothing.
- **tool**: The program that owns conformance: it checks the vault and records only what the coder accepts.
- **check**: The command that tests a vault against the rules and reports problems; a clean check has no errors.
- **problem**: What a check reports: an error blocks, a warning is a to-do.
- **refused**: Said of an operation the tool will not do: it writes nothing and says why.

## Plan

- **session**: A facilitated event where participants tell what they know.
- **participant**: Anyone who takes part in the elicitation.
- **consent**: Participants' agreement to what is recorded, kept and shared.
- **attribution mode**: The vault's setting for naming people: attribution required, optional or disallowed.
- **cap**: The most nodes the plan expects in one layer of a vault, set per layer in the caps table of `scat.toml`.
- **coding path**: A way of coding the field notes: by hand, in an AI IDE, in a chat, or with a local LLM.
- **MCP server**: The program that lets a chat or IDE assistant call the tool.

## Capture

- **facilitating**: Running a session: drawing out what participants know while another person takes the notes.
- **field notes**: The supplied material, in whatever form it arrives.
- **claim type**: What a narrative claims: something checkable (`actual`), a conjecture (`hypothetical`) or neither yet (`unclassified`, default).
- **scenario**: A narrative with `kind` `scenario`: people doing things over time.
- **architecture**: A narrative with `kind` `architecture`: parts put together into tools.

## Code

- **coding**: Identifying and linking the nodes a narrative tells, and recording the edges it tells.
- **reviewing**: The coder's check that a narrative matches the field notes.
- **rule**: What the check tests; a breach is reported as a problem.
- **account**: The prose of a narrative: its text outside the `Edges told` table.
- **link**: An Obsidian `[[...]]` reference from one page to another; never an edge by itself.
- **link page**: An optional `link` page for one narrative's account of one node.
- **Edges told**: The table headed `Edges told` on a `narrative` page, one row for each edge the account tells.
- **candidate**: A pair of nodes that the account links, in adjacent layers, and that no row of the `Edges told` table joins.
- **mismatch**: A link and an edge that disagree about the same relationship, reported with a fix.
- **attribution**: The people a narrative is attributed to, held as its `attributed_to` links to `contributor` pages.
- **contributor**: A participant whose name a narrative is attributed to.
- **contributor page**: A `contributor` page, outside the four layers.
- **REPL**: Python's interactive prompt, where each command of the tool has a twin function.

## Synthesise

- **evidence**: The view of one node page: the narratives that link it, with the paragraph around each link.
- **recurrence**: How many narratives, and how many stakeholders, reach each node and edge; a count of zero or one is a singleton.

## Analyse

- **view**: A picture or table drawn from a vault whose check passes.
- **fingerprint**: The nodes a narrative links and the edges that name it.
- **edge table**: All edges of one type, between two neighbouring layers, as a table.
- **layered view**: The fingerprints of chosen narratives together, drawn as the four layers.
- **trace**: Following edges from one node up or down the layers.

## Report

- **index page**: The page the tool generates for each type (`index`), listing that type's pages.
