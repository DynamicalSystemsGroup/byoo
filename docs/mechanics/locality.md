# Locality: the declaration, the checked region, and the test that makes the declaration true

Built by WP5f-U4 (R-11 to R-14 of the WP5f scope; DC-15 of the domain contract). This is the record of the method, what the
equivalence test found, and the measured times. The per-rule reading is in `docs/domain-rules.md` (section Locality).

## Terms

- **Locality of a rule** is how far it looks from the record it judges: `record` (the record alone), `neighbourhood <n>`
  (the record and the records within n hops along references and edges, both directions; a type marker is no reference),
  or `global: <reason>` (the whole state). A rule that declares none is read as global.
- **Declared on the rule**, as one string in the `locality` key of the rule's section of `rules.ini`
  (`packages/scat-tools/src/scat_tools/checks/rules.ini`), and in the `locality` key of a mapping read by
  `byoo.domain.load_registry`. `Rule` carries `locality`, `reach`, `locality_reason`, `locality_declared`. A malformed
  statement (a reach on `record`, a `neighbourhood` with no number or under 1, a `global` with no reason, a word outside the
  three, a non-text value) is refused at load with the reason, the place (`rule R, key locality`) and what was required;
  every one is reported at once.
- **Checked region of a change** (`byoo.domain.region.checked_region(registry, before, after)`): the touched set (the
  subjects of the triples that differ between the two states) widened per rule by its reach, over the union of both states, so
  that a record that lost an edge still reaches what it reached.
- **Carried findings**: the findings of the state before on records outside the region of their rule.
- **Equivalence (R-13)**: the findings of the rules over the checked region, plus the carried findings, plus the findings of
  the global rules over the whole state after, equal the findings of the whole state after, as multisets.

## The method (`byoo.domain.region`, `byoo.domain.neighbourhood`, `byoo.domain.conform`)

`judge_region(registry, shapes, after, region, before_findings, *, tiers=None)` groups the shaped rules by reach and runs the
engine once per group on the state after, `restrict_shapes(shapes, rule_ids)` limiting the shapes to the group, then adds the
carried findings and the whole-state run of the global group, and sorts. `conform(data, shapes, ..., focus=F, reach=k)` is the
focused run.

**Engine finding: pySHACL's `focus_nodes` is unsound for this use, so it is not used.** The engine's filter is applied
inside nested shapes too (`sh:not`, `sh:or`, `sh:node`, `sh:qualifiedValueShape`), on value nodes. A literal is never a
named node, so it is skipped and the nested shape reads as satisfied; `sh:not` over it then fires. Observed on SCAT's shapes:
21 findings of SCAT-FM-SHAPE that the whole run does not make. An empty focus list means no limit, and the `use_shapes`
route applies the focus to shapes that have no target, so neither helps. The scope text said the focus is passed to the
engine's `focus_nodes`; `conform` instead builds the sub-graph of every triple whose subject or object lies in the widened
set (`widen(F, k)`), runs the plain engine on it, and keeps the findings whose record is in F. The sub-graph and the
restricted shapes copy the namespace bindings: without them the engine's messages name `rec:Structured` in one run and a
full IRI in the other, and two equal findings differ. `tests/domain/test_locality_focus.py` tests this on a small shelf.

The sub-graph route runs the same engine on the triples that touch the widened focus set, so it is sound exactly when the
set holds everything the rule reads. That is what a rule's declared reach claims and what the neighbour seeds below
prove: a region of the declared reach equals the whole run on a break made through a neighbour, and a region one hop
short does not (the engine is then shown too little, and finds what is not there or misses what is).

**The limit of the sub-graph, for other pairings.** The sub-graph holds the triples whose subject or object is in the
widened set, and nothing further. A data graph that keeps part of what a rule reads away from its records would be cut at
that border: TBox or class-hierarchy triples (a subclass statement that the engine uses to type a record), RDF lists
(`rdf:first` and `rdf:rest` chains), and chains of blank nodes (a value held in a nested blank node) are all read through
nodes that are no records, and are a hop or more past the border, so a rule over them would see part of its input. Soundness
here rests on SCAT's data graph having none of them: it holds URIRef records and literals only, and the class markers of the
records, with no subclass, domain, range or list triple and no blank node. That was checked on 32 states of the corpus
(the smallest to the largest), and is a precondition of using this route for another pairing: a pairing whose data graph
has them declares the rules that read them global, or adds the nodes to the region, and the equivalence test (which
compares with the whole run) says whether it did.

**The vault is a hub.** In the records graph the vault record is next to every page, so any two pages are within two hops
of each other, and a reach of 2 or more reaches every page (not every record a page owns). The consequence is in the table
below: any rule that counts or compares over pages is global, and a neighbourhood of 2 hops covers most of a vault. A pairing
that wants a region to stay small should avoid a container with an edge to every member (WP6b's complex, for one).

## The declarations (32 rules: record 9, neighbourhood 18, global 5)

| locality | rules |
|---|---|
| record (9) | FM-PARSE, FM-REQUIRED, FM-TYPE, FM-STATUS, FM-CLAIMTYPE, FM-KIND, FIELD, MODE-CONFIG, OLD-SHAPE |
| neighbourhood 1 (14) | FM-SHAPE, ATTR-DISALLOWED, ATTR-LINK, ATTR, LINK-DANGLING-BODY, LINKPAGE, CAP-CONFIG, TABLE-HEADER, TABLE-ROW, TABLE-TYPE, TABLE-LAYERS, END-NOLINK, END-NOPAGE, END-NOTNODE |
| neighbourhood 2 (4) | NOEDGES, UNCODED, LINK-NOTINTABLE, STATEMENT |
| global (5) | NAME, BROADER, CAP, NARRATIVE-PARTS, RECORDS |

(All ids are `SCAT-<name>`.) The five globals, each with its reason:

- **NAME**: uniqueness over every page; two pages of one name meet only at the name record, and every page is within two hops
  of every other through the vault.
- **BROADER**: a cycle of narrower-than links can be of any length.
- **CAP**: a count of the layer's top-level pages over the whole vault; every page is next to the vault.
- **NARRATIVE-PARTS**: connectedness needs a path of any length over hops.
- **RECORDS**: judges pages against the record store, outside the records graph. It has no shape (it is a registered
  function, not a shaped rule), so it is judged whole by its function and declared global; the region helpers do not run it.

## First run

No rule failed the equivalence after the adapter was right, so no declaration was changed. The failures met on the way were
the adapter's: the engine's `focus_nodes` (above) and the namespace bindings (above). The hypothesised localities, written
from reading the shapes, held on the first full run.

- Seeded breaks (`tests/domain/test_locality_seeds.py`, recorded in `tests/domain/data/locality_seeds.json.gz`): a base vault
  with no finding and 34 one-file edits, one for each of the 31 shaped rule ids, with extra variants for FM-SHAPE, NAME and
  BROADER (a cycle of eight). Each seed is first shown to produce a finding of its rule in the whole run, then judged in both
  directions (written and removed) by the region route. 34 of 34 equal.
- The recorded corpus (`tests/domain/data/scat_corpus.json.gz`, 2677 calls, 1690 distinct states): in each state one page is
  taken as the page just written (the state before is the vault without it), and judged in both directions. 1690 of 1690 states
  equal, 3380 comparisons, none differing (417 s on all cores at a load of about 60, shared with other work).
- The fast tier takes 6 states of at most 40 files and all 34 seeds: about 13 s.

The test has teeth: `test_a_rule_declared_local_whose_break_is_missed_fails_naming_the_rule` declares BROADER at reach 1
and the cycle of eight goes unseen, and the test fails naming the rule; a duplicate name is missed by a record rule and found
by the declared one. A rule that cannot pass is declared global with its reason, never exempted, and the test is never loosened.

## Neighbour seeds: the reach of each neighbourhood rule is tested

A seed that edits only the record a rule judges never tests the rule's reach. `tests/domain/test_locality_neighbour_seeds.py`
records one seed for each of the 18 neighbourhood rules (`tests/domain/data/locality_neighbour_seeds.json.gz`; re-record
with `uv run --frozen --all-packages python tests/domain/test_locality_neighbour_seeds.py`), and
`tests/domain/test_locality_neighbours.py` judges them: a break of the rule on a record A, caused by an edit to a
neighbour B; the whole state finds it; the region of the declared reach finds it (equal to the whole state, in both
directions of the change); the same seed with the reach lowered by one hop (a scratch registry: a record rule for 1, a
neighbourhood of n - 1 for n) differs from the whole state, the difference being that rule's alone. Fast tier: 36 tests
in about 10 s.

Two kinds. In a `neighbour` seed the edit writes B and not A, the rule's finding on A is new, and A stands exactly the
declared number of hops from what the edit touched (the test computes this). In a `read-through` seed, for a rule whose
judged record also carries what a neighbour's change alters, the edit touches A and leaves its neighbours alone, and the
shorter region does not show the engine those neighbours.

| rule | declared | seed (B edited, what A is) | kind | found at declared | when lowered by one hop |
|---|---|---|---|---|---|
| FM-SHAPE | 1 | the vault stops disallowing attribution; a narrative's number `attributed_to` | neighbour | yes | differs |
| ATTR-DISALLOWED | 1 | the vault disallows attribution; a narrative and a contributor page hold it | neighbour | yes | differs |
| ATTR-LINK | 1 | the page `attributed_to` names is made a concern | neighbour | yes | differs |
| ATTR | 1 | the vault requires attribution; a narrative lacks it | neighbour | yes | differs |
| LINK-DANGLING-BODY | 1 | words added before the links of a line | read-through | yes | differs |
| LINKPAGE | 1 | the link page's node page is made a contributor | neighbour | yes | differs |
| CAP-CONFIG | 1 | another cap edited while one is below one | read-through | yes | differs |
| TABLE-HEADER | 1 | a right-headed narrative moved done to draft | read-through | yes | differs |
| TABLE-ROW | 1 | the page of a three-cell row moved done to draft | neighbour | yes | differs |
| TABLE-TYPE | 1 | the page of a row with an unknown type moved done to draft | neighbour | yes | differs |
| TABLE-LAYERS | 1 | the page a row starts from is made a concern | neighbour | yes | differs |
| END-NOLINK | 1 | the page of a plain row end moved done to draft | neighbour | yes | differs |
| END-NOPAGE | 1 | the page of a row end reaching no page moved done to draft | neighbour | yes | differs |
| END-NOTNODE | 1 | the page a row starts from is made a contributor | neighbour | yes | differs |
| NOEDGES | 2 | the only page an edges section links is made a concern | neighbour | yes | differs |
| UNCODED | 2 | the only page a narrative links is made a contributor | neighbour | yes | differs |
| LINK-NOTINTABLE | 2 | the first of two links to one node is retargeted | neighbour | yes | differs |
| STATEMENT | 2 | the page a statement's link reaches is made a concern | neighbour | yes | differs |

All 18 are found at the declared reach and missed (or wrongly found) one hop short, so **no reach was lowered**: none is
over-declared by these seeds. 15 are `neighbour` seeds (the new finding on A is untouched and stands exactly the declared
number of hops away). Three are `read-through`, and for each no `neighbour` seed exists, for a reason found by trial:

- **LINK-DANGLING-BODY**: a link's `reaches` triple is the link's own, and changes with the page it reaches (touching the
  link), so any edit to that page touches A. What the rule reads at one hop is the class of what the link reaches.
- **CAP-CONFIG**: the vault carries each cap's raw value as its own property, so an edit to a cap entry touches the vault
  that is judged.
- **TABLE-HEADER**: a header that is wrong makes the page itself new (the table is marked malformed), so an edit to the
  header cells touches the page that is judged.

The earlier sensitivity trial (demote each neighbourhood rule one hop, run the 34 seeds and 6 corpus states) noticed 11 of
18; the other seven (NOEDGES, UNCODED, TABLE-ROW, TABLE-TYPE, END-NOLINK, LINK-NOTINTABLE, STATEMENT) had no seed that
exercised the extra hop. The neighbour seeds close that gap: all 18 are now noticed.

## R-14: whole against region, measured

Method: per state of the corpus, the time of the whole check of the state after (`seconds_whole`), against the time of
`judge_region` for the one-page change (`seconds_region`, written direction, the state before's findings given).

| | whole | region |
|---|---|---|
| all 1690 states, total | 658 s | 984 s |
| median state | 0.25 s | 0.41 s |
| the largest state (506 files, 5440 records) | 15.5 s (8.2 s when timed alone) | 18.5 s |

These ran 8 at a time on a machine at load average 50 to 70, so the figures are for comparison within the run, not
absolute. **The region run is not faster on this corpus; it costs about 1.5 times the whole run.** The reasons are plain:

1. A page owns many records (cells, rows, links), so one page touched is 2 to 25 touched records; at a reach of 1 the region is
   already most of the page set (the vault is next to every page), and at 2 it is everything (the largest state: touched 16,
   region 561 at reach 1 and 5939 at reach 2 of 5440 records).
2. The global rules run whole (0.04 to 0.65 s a state).
3. The groups are separate engine runs on a sub-graph built from the widened set; their set-up is paid once for each group.

Where the time goes, split into the 27 local rules and the global rules that run whole (a scratch script, not in the repository, on 74
states of the corpus, 4 workers, a machine at load 6 to 20, one page just written; the fifth global, SCAT-RECORDS, is a
function against the record store and is in neither run):

| | local rules, whole run | local rules, region run | 4 shaped global rules (whole in both) |
|---|---|---|---|
| 74 sampled states | 28.2 s | 34.2 s | 4.8 s |
| the largest 6 | 13.3 s | 15.3 s | 1.3 s |
| the other 68 | 14.9 s | 18.9 s | 3.4 s |

So the local rules cost about 1.2 times their whole run when run over their regions (the regions are most of a vault at a
reach of 1 or 2, and each group is a separate engine run on a built sub-graph), and the global rules are 15% of a whole run
and cost the same in both. The regional run is then about 18% slower than the whole run in this sample (the 1.5 of the
full-corpus total above was measured at a load of 50 to 70, with the two runs timed at different moments; this sample is
the better figure). By group for the
largest state, timed alone: reach 0 (9 rules) 0.04 s; reach 1 (14 rules) 5.6 s; reach 2 (4 rules) 2.5 s; global (4 shaped)
0.65 s; against the whole run 8.2 s. The saving is real only for the record rules (9 of 31 rules, nearly free). R-14 sets
no ratio, and none is claimed; the region run was slower here.

## Reproduce

```
# fast tier (in scripts/check.sh)
uv run --frozen --all-packages pytest tests/domain/test_locality*.py -q
# the whole recorded corpus, with the report of each state
BYOO_FULL=1 BYOO_LOCALITY_REPORT=/path/report.json \
  uv run --frozen --all-packages pytest tests/domain/test_locality.py -k every_state -q
# re-record the seeded breaks and the neighbour seeds
uv run --frozen --all-packages python tests/domain/test_locality_seeds.py
uv run --frozen --all-packages python tests/domain/test_locality_neighbour_seeds.py
```

The corpus test skips unless `BYOO_FULL=1` (`scripts/check.sh --full`), with that reason named in the skip.
