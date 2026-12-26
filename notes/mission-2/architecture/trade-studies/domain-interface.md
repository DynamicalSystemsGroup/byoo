# Trade study: the domain interface across four representations

WP13 unit U3, deliverable D-3; form per `notes/architecture-practice.md`. Logical level only. "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "F-" ids are `functional.md`'s; "L2" to "L4" are the catalogue Lessons in `catalogue/summary.md`; "RS" records are under `notes/mission-2/research/`.

## Question

What interface lets one domain ontology (one set of kinds of fact, each with one authority) bind to systems held in RDF, SysML v2, SQLite or MongoDB (OD-2's four representations, the mission's own), so that:

- outside change is noticed at the next observation and never overwritten, and the grain of notice is fixed (F-B23; mission G3, R-6; L3);
- a write declares what a refused confirm leaves: deferred, staged or compensated (F-B25; mission R-6; L4);
- a remote store passes the same contract as a local one (F-B27; mission R-6);
- adding a representation touches neither the core nor another adapter (F-B3, F-B4, F-C1; mission R-2, R-17; L2)?

It is hard to undo: WP14's domain contract, four representation packages and every example are written against it. RS2 also asks what each option adds to the core (mission R-12): answered in Alternatives.

## Sources

- `RS1-flexo-sysml.md`, findings 4, 5, 8, 14 to 17 and "Feeds" (head or etag as the change signal, `If-Match` as the refused write, immutable commits, a thin HTTP client of about ten routes).
- `RS2-sqlite-mongodb.md`, findings 1, 2, 4 to 10 and 12 (stdlib SQLite, `data_version`, version column, trigger-filled log; MongoDB single-document filter and change streams; what a store interface must cover) and "Feeds".
- `catalogue/summary.md`, "Lessons for WP13" (L2, L3, L4) and the domain-ontology misfit on per-field notice (`shared-pipelines`).
- Weighed against directions 55 to 57: RS2 finding 11 (the first mission's file store) and RS1 finding 5 (the first mission's base carries `rdflib` and `pyshacl`) are facts about what exists; neither is a constraint (direction 56). No D-1 record covers outside change in an RDF store in git, the first mission's case: a gap.

## Alternatives

| Id | Option | Concretely | What it adds to the core |
|---|---|---|---|
| D1 | One narrow interface, one adapter per system | Read returns the value with an opaque version token; a conditional write refuses on mismatch and names the current token; observe returns changes since a cursor, or "cannot say, re-read"; each write declares its consistency scope and refused-confirm outcome; no path, handle or clock; any call may fail as unreachable (RS2 finding 12; RS1 "Feeds"). | A protocol and its typed refusals; 0 dependencies. Outside the core: SQLite adapter 0 (stdlib); MongoDB adapter 2 (PyMongo, dnspython); SysML v2 adapter an HTTP client; RDF adapter `rdflib`. |
| D2 | One interface per representation, the core branching on it | Each representation exposes its native calls; the core holds a case for each. | Code in the core per representation, and each one's library or client. |
| D3 | RDF as the common model, reused as is | Every system is mapped into an RDF graph held in the core, as the first mission's base does for RDF only. | `rdflib` and `pyshacl` in the core (RS1 finding 5; `pyproject.toml` pins both). |
| D4 | The first mission's record store, as is | Whole-file local records, unconditional writes, outside change found afterwards by comparing bytes (RS2 finding 11). | Stdlib only; a local store. |

The grain of notice is a second, smaller choice inside D1: **G-store** (one signal per store), **G-key** (a token per record, the unit of write) or **G-field** (a comparison per field).

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | One ontology, many adapters; a new representation is an adapter only | F-B3, F-C1; mission R-17, G1; L2 | 0.20 |
| 2 | Outside change noticed; a write over an unobserved change refused | F-B23; mission G3, R-6; L3 | 0.20 |
| 3 | A refused confirm leaves a declared outcome, per consistency scope | F-B25; mission R-6; L4 | 0.15 |
| 4 | A remote store passes the same suite | F-B27; mission R-6 | 0.15 |
| 5 | Core size and dependencies | F-B4, F-B40; mission R-2, R-12, direction 57 | 0.20 |
| 6 | Observations carry source and time | F-B22; mission R-6 | 0.10 |

## Scores

| | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| 1 | 5: one protocol; each adapter alone | 1: each new representation edits the core | 3: one model, but each mapping lives in the core | 1: files only |
| 2 | 4: tokens and a cursor; SQLite says only that something changed and MongoDB streams need a replica set, so "re-read" is a defined answer (RS2 4, 9) | 3: each adapter can, none is uniform | 3: graph comparison, no native token outside Flexo | 2: after-the-fact byte comparison, unconditional write (RS2 11) |
| 3 | 5: declared per write and scope | 3: per adapter | 3: not native to a graph | 2: no refusal outcome |
| 4 | 5: tokens and cursors are opaque; unreachable is typed | 3: depends on the adapter | 3: a remote graph store would need its own client | 1: local files by construction |
| 5 | 4: no dependency; a small protocol | 2: code and libraries per representation | 1: two libraries the core must not import (F-B4, mission R-2) | 3: nothing new, but local only |
| 6 | 4: required on every observation; the field is the interface's own (RS2 10) | 3: per adapter | 3: per mapping | 2: no source or time kept |
| **Total** | **4.50** | **2.40** | **2.60** | **1.85** |

**Grain of notice** (weights: notice 0.4, guarding a write 0.3, available on all four stores 0.3):

| | G-store | G-key | G-field |
|---|---|---|---|
| Notice | 2: that something changed, not what (RS2 4) | 4: which record | 5: which field |
| Guards a write | 2: refuses on any change to the store | 5: version filter, `If-Match`, row version (RS2 6, 8; RS1 15) | 3: a write refused on a field it did not touch is wrong |
| All four stores | 5: `data_version`, branch head, change stream | 4: element ids at a head (RS1 14); RDF not studied | 2: a diff of two reads only |
| **Total** | **2.90** | **4.30** | **3.50** |

## Robustness

Throwaway script, not kept. Method: Python `random`; weights, 20,000 draws of independent exponential(1) values normalised to sum 1 (Dirichlet(1)), seed 1; cells, 20,000 draws in which every cell of every option shifts independently by -1, 0 or +1 with equal probability, clipped to 1 to 5, at the base weights, seed 2 (reseeded before each); totals rounded to 9 decimals and a tie goes to the first-listed option; single-weight sweeps in steps of 0.001 with the other weights rescaled in proportion. Shares are rounded. The grain table was scored by hand and its flip points worked out by algebra.

- No single weight moves D1 from first: D3 and D2 are second and third within 0.2 of each other, D4 last. Random weights (20,000 draws): D1 100%; cells varied by one point: D1 100%. The lead is 1.9; one cell would need to move by about 9 points.
- The cell most open to doubt is D1's criterion 2: MongoDB and RDF notice rest on documentation and the first mission's practice, unrun (RS2 "thin"; no RDF record). Even at 2 there, D1 stays first.
- Grain: G-key leads G-field by 0.8; G-field leads only if the notice weight passes two thirds. G-store leads only if availability on all four stores passes 0.71.

## Recommendation

For the ACE's call (logged in `WP13-decisions.md`, held to M5).

- **D1.** The logical interface is the **domain adapter**: version token, conditional write, resumable observation with "cannot say, re-read", declared consistency scope and refused-confirm outcome, no locality (RS2 finding 12), sitting between the domain ontology and each system. One authority per kind is declared in the ontology and checked at assembly (F-B5).
- **Grain of notice:** the token is per record (G-key). A kind of fact may declare field grain, met by comparing two reads in the domain's own terms; a store-level signal is a cheap precheck only. Where a store offers no token, the adapter may compute one from a content digest of the read value. byoo adds nothing to systems it does not own (F-I3), so a store-side version column or trigger is the system owner's choice, not byoo's act.
- **Adds to the core:** a protocol and its refusal types; no dependency. The R-12 dependency count is unchanged by the interface; MongoDB's two packages and any HTTP or RDF library sit in representation packages.
- No change to the mission is asked.

## Losing options and what would reopen them

- **D2.** Reopen only if a representation's contract differs so far that one interface cannot hold it; none of the four shows that.
- **D3.** Reopen if the mission lets the core import a representation library (reverses mission R-2), or if three of four systems prove to be RDF in practice.
- **D4.** Not reopened: it is local, unconditional and after the fact; direction 56 makes it no constraint. It is a candidate adapter for a git-held file, outside the core.
- **G-field.** Reopen if the WP14 fit check shows several outlines needing it by default, as `shared-pipelines` does.
- **Untested here:** Flexo's mapping of an OMG commit to a Layer 1 commit (RS1 "thin") and MongoDB behaviour are unrun; a phase-3 prototype settles them.
