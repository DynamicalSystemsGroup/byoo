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

**How tight are the declarations?** A sensitivity trial (scratch, not a test) demoted each neighbourhood rule by one hop
and ran the 34 seeds and the 6 fast states. 11 of 18 were noticed by at least one change (FM-SHAPE, ATTR-DISALLOWED, ATTR-LINK,
ATTR, LINK-DANGLING-BODY, LINKPAGE, CAP-CONFIG, TABLE-HEADER, TABLE-LAYERS, END-NOPAGE, END-NOTNODE). Seven were not
(NOEDGES, UNCODED, TABLE-ROW, TABLE-TYPE, END-NOLINK, LINK-NOTINTABLE, STATEMENT): the seeds and the fast states do not exercise the
extra hop, or the full corpus is needed to. So the declarations are sound upper bounds, shown so by the corpus, and are not
claimed to be the smallest.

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

By group for the largest state, timed alone: reach 0 (9 rules) 0.04 s; reach 1 (14 rules) 5.6 s; reach 2 (4 rules) 2.5 s;
global (4 shaped) 0.65 s; against the whole run 8.2 s. The saving is real only for the record rules (9 of 31 rules, and
nearly free), which is where a change to a record that is not a hub pays less. The gain that locality gives is where
the region is small: a change to records that are not next to a hub. R-14 sets no ratio, and none is claimed.

## Reproduce

```
# fast tier (in scripts/check.sh)
uv run --frozen --all-packages pytest tests/domain/test_locality*.py -q
# the whole recorded corpus, with the report of each state
BYOO_FULL=1 BYOO_LOCALITY_REPORT=/path/report.json \
  uv run --frozen --all-packages pytest tests/domain/test_locality.py -k every_state -q
# re-record the seeded breaks
uv run --frozen --all-packages python tests/domain/test_locality_seeds.py
```

The corpus test skips unless `BYOO_FULL=1` (`scripts/check.sh --full`), with that reason named in the skip.
