# T1: the form of the executable specification (D-5)

WP14c, deliverable D-9. It settles R-3: the form of D-5's one source of truth, authored in byoo. Written Sat 26 Dec 2026, 11:05. R-n, G-n, D-n and Δ-n are the ids in `work-packages/WP14c-scope-of-work.md`.

Tools, all in a scratch uv project (Python 3.14.2): `gds-framework` 0.3.0 and `gds-viz` 0.1.2 from PyPI; `sysmlv2` 0.14.0 built from the fresh `sysml-toolkit` clone at 15baacf (uv git source, `crates/sysmlv2-py`); `opensysml` 0.14.1 from PyPI, with its `sysml-grpc` service built from the fresh OpenSysML clone at 94e7718e7d; `tradespace` 0.3.0. The spike code is throwaway and not committed.

## Question

Which form should be D-5's one source of truth, so that blocks, ports, wires, types and tiers are written once, in byoo's own terms, and checked by GDS (Δ-6)?

## Alternatives

| Id | Source of truth | Derived from it |
|---|---|---|
| A | Typed Python: frozen dataclasses for blocks, fillings, bindings and wires; wire types are Python classes | A GDSSpec and SystemIR, for the GDS check |
| B | SysML v2 text | A GDSSpec, built by parsing the text with `sysml-toolkit`; validation by `sysml-toolkit` and OpenSysML |
| C | A `gds-core` GDSSpec, written directly | Nothing; tiers ride on tags |
| D | Typed Python, as in A | A GDSSpec, as in A, and SysML v2 text, for validation and diagrams |
| E | YAML data, as `requirements.yaml` is | A GDSSpec |

E is screened out without a spike. R-10 needs stated policies and dynamics that run, so the synthetic instance would live in Python beside the YAML: two sources, against R-3.

C has a tension with Δ-6. "Byoo's own, checked by GDS" separates the encoding from its checker. With C, the checker's data model is the encoding.

## Criteria

Scores run from 1 (fails the requirement) to 5 (meets it with margin). Weights sum to 1. The four requirements D-5 is built to pass (R-3, R-4, R-5, R-7) carry half the weight.

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| C1 | One source of truth, authored in byoo, in byoo's own terms | R-3; Δ-6 | 0.15 |
| C2 | Typed ports; a wire whose types differ is caught | R-4 | 0.12 |
| C3 | Abstract, concrete and bound tiers, with the fill and bind checks | R-5; G2 | 0.12 |
| C4 | All of it translates to a GDSSpec and gds-core's verification runs | R-7; Δ-6 | 0.12 |
| C5 | Diagrams generated, the same bytes each run | R-9; G6 | 0.08 |
| C6 | Hooks for tracing requirements to blocks and wires | R-8 | 0.08 |
| C7 | Installs in a controlled uv environment and builds in Linux CI | 10:35 direction; R-15; the `spec` group default | 0.10 |
| C8 | Nothing in the source pulls a tool into the shipped package | Non-goal 2; Δ-6 | 0.05 |
| C9 | Simple, and readable by the chief engineer | Definition of good | 0.10 |
| C10 | Carries over to the logical level | R-13; Purpose | 0.08 |

`tradespace` was considered and not used. It fits a posynomial frontier to many design points; four discrete alternatives do not form such a table. The scoring uses numpy, as `notes/inputs/trade_study_scoring.py` does.

## The spike

One fragment in each alternative: an abstract block "state check" (in `StateView`, out `CheckResult`, a bound slot `threshold`); a class's filling of it ("letter"); an instance binding `threshold = 3`; one wire from its `CheckResult` output to the `Proposal` input of "decide", a deliberate mismatch. A control variant with matching types was run beside it for B.

### Results

| | Mismatch caught | Tiers | gds-core verification | Diagram |
|---|---|---|---|---|
| A | Yes, at authoring (`WireTypeError`), and by GDS check G-005 | Yes: three classes; missing fills refused | Runs; G-005 fails the wire | gds-viz Mermaid; same bytes on rerun |
| B | Only if the wire is a `bind`, and then as a warning; a `flow` passes both tools silently; G-005 after parsing | Native: `abstract action def`, `:>`, usage with `:>>`; "fills nothing abstract" is not flagged | Runs after a 67-line parser | OpenSysML Mermaid (ActionFlowView); toolkit PlantUML tree view shows the tiers; same bytes on rerun |
| C | Yes: `>>` raises `GDSTypeError`; explicit wiring fails G-005. A `SpecWiring` wire is not type-checked | No: tags are inert and stripped at compile | Native | gds-viz Mermaid |
| D | Three times: Python, then the generated SysML (`bind` warning), then G-005 | As A, emitted as SysML definition, specialisation and usage | As A | Both of the above |

### Commands and outputs (abridged)

```console
$ uv run python spike/a_python.py
caught at authoring: state check.verdict: CheckResult -> decide.proposal: Proposal
tier check: fill every concrete slot, nothing else
gds: {'validate_spec': [], 'spec checks failed': [], 'generic checks failed':
  ["G-005: Stack state check ; decide: out='CheckResult', in='Proposal', wiring='CheckResult' — type mismatch"]}
$ uv run python spike/b_variants.py
flow, open world   toolkit=[] opensysml=[]
$ uv run python spike/b_bind.py
fragment_ok.sysml: toolkit=[]  opensysml=[] ok=True
fragment.sysml: toolkit=[('warning', 'semantic', 'validateBindingConnectorTypeConformance')]
   opensysml=[('warning', 'bound-feature-types')] ok=True
$ uv run python spike/c_gds.py
auto-wired >>: GDSTypeError Stack composition 'state check >> decide': first.forward_out tokens ...
explicit wiring: ["G-005: ... — type mismatch"]
tags survive compile: False
$ uv run python spike/d_hybrid.py
toolkit: [('warning', 'validateBindingConnectorTypeConformance')]
opensysml: [('warning', 'bound-feature-types')]
$ uv run python spike/determinism.py
gds-viz identical
opensysml identical
```

### Snippets

A, the wire check and the tiers (`spike/a_python.py`):

```python
@dataclass(frozen=True)
class Wire:
    src: Block
    src_port: str
    tgt: Block
    tgt_port: str

    def __post_init__(self):
        a, b = self.src.outputs[self.src_port], self.tgt.inputs[self.tgt_port]
        if not issubclass(a, b):
            raise WireTypeError(...)


STATE_CHECK = Block(
    "state check",
    {"observed": StateView},
    {"verdict": CheckResult},
    concrete_slots=frozenset({"rule"}),
    bound_slots=frozenset({"threshold"}),
)
LETTER_CHECK = Filling(STATE_CHECK, cls="letter", fills={"rule": "letters-complete"})
INSTANCE_CHECK = Binding(LETTER_CHECK, instance="demo", binds={"threshold": 3})
```

B, the same fragment (`spike/fragment.sysml`, abridged):

```text
abstract action def StateCheck {
    in observed : StateView;
    out verdict : CheckResult;
    attribute threshold : Integer;
}
action def LetterStateCheck :> StateCheck;
action def Step {
    action check : LetterStateCheck { attribute :>> threshold = 3; }
    action 'decide' : Decide;
    bind check.verdict = 'decide'.proposal;
}
```

What the spike found on B, beyond the table:

- `decide` and `view` are SysML v2 keywords. `action decide` fails to parse, and `in view : StateView` parses as a view usage. byoo's own names must be quoted or renamed.
- A usage named like its definition (`action 'decide' : 'decide'`) shadows it and fails to resolve.
- SysML v2 text cannot declare two attribute definitions disjoint; only KerML can. Its types are open-world, so `flow` ends are never compared. A `bind` asks for type conformance, which is why it is caught.
- Both tools report the `bind` mismatch as a warning, and OpenSysML's `model.ok` stays true. CI would have to treat warnings as failures.

gds-core's own limits, which bear on every alternative that translates to it:

- A port's type is the tokens of its name (`_ports_to_sig` joins port names). The translator must therefore name each GDS port by its type, and a port cannot carry a name apart from its type.
- Wire types are compared only on a composed block tree compiled to a SystemIR (G-001, G-005). `GDSSpec.validate_spec()` and SC-004 check only that names are registered.
- G-006 checks that covariant wiring is acyclic, which R-6 can use in every alternative.

### Runtime and CI

| Tool | What it needs at runtime | Linux CI under uv |
|---|---|---|
| `gds-framework`, `gds-viz` | Pure Python; `pydantic>=2.10`; Python 3.12 or later | PyPI wheels in the `spec` group. Nothing else |
| `sysmlv2` (sysml-toolkit) | A compiled extension (abi3) | No PyPI wheel (the PyPI name is a placeholder). uv builds it from the git source at 15baacf with maturin and Rust 1.98.1, pinned by the clone's `rust-toolchain.toml`. Here: 50 s wall, 289 s CPU, uncached. uv caches the wheel; `uv lock` needs `cargo` to read its metadata |
| `opensysml` | A Go gRPC service, `sysml-grpc`, started privately per interpreter. Found via `$OPENSYSML_BINARY`, then `~/.opensysml/bin`, then a download of the matching release (SHA-256 pinned in the package), then `$PATH` | Either let the client download the v0.14.1 release at test time, or set up Go 1.27.5 and build `./cmd/sysml-grpc` at 94e7718e7d (45 s here) and set `OPENSYSML_BINARY`. Only the build honours "fresh clones at recorded commits" for the service |
| The standard library | `sysmlv2.check(lib=...)` needs a `sysml.library` directory; the toolkit's corpus is a submodule not fetched by a clone | The spike used OpenSysML's vendored copy (`internal/workspace/libs/stdlib`, EPL-2.0) |

## Scores

| | A | B | C | D |
|---|---|---|---|---|
| C1 source | 5: one Python source; GDS derived | 3: one text, but R-10's runnable policies would sit in Python beside it | 2: the checker's model is the encoding (Δ-6) | 5: as A; SysML and GDS generated, never edited |
| C2 wires | 5: refused at authoring; G-005 too | 3: `flow` unchecked; `bind` only, as a warning | 3: caught, but a type is a port name | 5: three independent checks |
| C3 tiers | 5: explicit, with fill and bind checks | 4: native; "fills nothing abstract" needs byoo's own check | 1: none | 5: as A, emitted natively |
| C4 GDS | 5: a 51-line bridge from objects in memory | 3: a 67-line parser over the toolkit's tree JSON, growing with each construct | 5: native | 5: as A |
| C5 diagrams | 3: gds-viz step diagram; tiers and influence diagrams are byoo's own generators | 5: native Mermaid and a tier tree | 3: gds-viz only | 5: both |
| C6 trace | 4: ids as fields, read by tests | 4: native requirements and `satisfy`; not spiked | 2: inert tags | 4: fields, emitted natively; not spiked |
| C7 uv and CI | 5: pure-Python wheels | 2: Rust and Go toolchains in CI | 5: pure-Python wheels | 3: A's core plus Rust and Go, confinable to one job |
| C8 no dep | 5: stdlib only | 5: text | 3: any reuse drags gds-core in | 5: stdlib only |
| C9 simple | 4: dataclasses, in the language of his own tools | 3: keyword clashes, shadowing, `bind` against `flow` | 3: his own library, but every block a `Policy` and every type a port name | 3: two forms and a 55-line emitter |
| C10 logical | 4: tiers map to abstract base class, subclass and instance | 5: SysML v2 is a logical-architecture notation | 2: GDS roles, not byoo's blocks | 5: both |
| Weighted | 4.58 | 3.52 | 2.89 | 4.52 |

## Robustness

`spike/scoring.py`, numpy, seed 0, 50,000 draws each.

- Random weights (Dirichlet(1)): A 50.1%, D 49.9%, B and C 0%.
- Each cell moved by -1, 0 or +1 at the base weights: A 62.4%, D 37.6%.
- Both at once: A 51.8%, D 45.6%, B 2.5%, C 0.1%.
- Single-weight sweeps: D overtakes A when diagrams exceed 0.107 or the logical level 0.133; A leads whenever CI exceeds 0.073 or simplicity 0.043.

The form of the source is robust: typed Python (A or D) wins in at least 97% of draws. Whether to also generate SysML v2 text is a near tie, decided by how much weight diagrams and the logical level carry against CI cost and simplicity.

## Recommendation

For the ACE's call, recorded in `WP14c-decisions.md`.

- R-3 is settled: D-5's source of truth is typed Python under `spec/functional/`, stdlib dataclasses only. Blocks, fillings and bindings carry the three tiers; wire types are Python classes, checked when a wire is built.
- The GDSSpec is always generated from it, and the battery runs gds-core's structural validation, its spec checks and its generic checks (G-001 to G-006) on the compiled SystemIR (R-6, R-7).
- Build A first. SysML v2 text is not generated at the start. The tools stay available, as the ruling allows; they are not forced in.
- D's emitter is the named path to SysML v2, layered on with no change to the source. Take it up if the chief engineer wants SysML v2 views, or if the logical level adopts SysML v2 notation. It would run in a CI job of its own, with warnings treated as failures and every wire emitted as a `bind`.
- The `spec` group starts with `gds-framework==0.3.0` and `gds-viz==0.1.2` only.

## Risks

| Risk | Mitigation |
|---|---|
| gds-core types ports by name tokens, so the translation could hide a mismatch byoo's Python check missed, or invent one | Name each GDS port by its Python type's qualified name; a test asserts that the Python and GDS wire verdicts agree on every wire, mismatches included |
| byoo's own tier and wire checks are code that could be wrong | Test first, with mutants: each check must fail on a planted fault (an unfilled slot, a mistyped wire) |
| `src/byoo` starts importing `spec/functional` or gds-core | A battery test asserts that nothing under `src/byoo` imports `spec`, `gds`, `gds_viz`, `sysmlv2` or `opensysml` |
| The tier and influence diagrams need generators of byoo's own | Mermaid text from the same objects, regenerated and compared byte for byte (R-9) |
| gds-core 0.3.0 and gds-viz 0.1.2 are Alpha | Pinned in `uv.lock`; the bridge is about 50 lines and could be replaced |
| The 10:33 hypothesis, that SysML v2 is easier for this, is not borne out for wire checks | Stated here as evidence; D keeps SysML v2 one step away |

## What would reopen the others

- B: the toolkit or OpenSysML checks `flow` end types, reports conformance as an error, and ships a wheel on PyPI, and the logical level is written in SysML v2.
- C: the scope drops R-5's tiers or Δ-6's separation of encoding and checker.
- E: R-10's instance no longer needs code that runs.
