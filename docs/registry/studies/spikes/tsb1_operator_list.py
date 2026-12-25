"""Spike for TS-B1 (option A, reuse as is): what does WP6f's lookup (`byoo_surface.layer.registry.Registry`)
give as a registry today?

Questions:
  Q1. Does `Registry.load` import an entry's module to find it (that is, run its code before anything can
      be read)?
  Q2. Can two versions of one entry be held side by side (same name, different `versions`)?
  Q3. Where do ANT's and SCAT's names and versions live today, and can they be read from data files
      without importing the entries?

Run from the repository root (writes nothing; nothing installed):
    uv run --frozen --all-packages python docs/registry/studies/spikes/tsb1_operator_list.py
Exit 1 if an expectation recorded in tsb1_operator_list.out.txt fails.
"""

import dataclasses
import sys
import types
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tests" / "surface"))

failures = []


def expect(label, ok):
    print(("ok   " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


from byoo_surface.layer.registry import Registry

# Q1: a module whose import is observable
imported = []
mod = types.ModuleType("tsb1_observed_entry")
sys.modules.pop("tsb1_observed_entry", None)


class _Finder:
    def find_spec(self, name, path=None, target=None):
        if name != "tsb1_observed_entry":
            return None
        import importlib.util

        class _Loader:
            def create_module(self, spec):
                return None

            def exec_module(self, module):
                imported.append(module.__name__)
                raise RuntimeError("entry code ran")

        return importlib.util.spec_from_loader(name, _Loader())


sys.meta_path.insert(0, _Finder())
try:
    Registry.load(["tsb1_observed_entry:INSTALLED"])
except RuntimeError as e:
    print("Q1 Registry.load raised from inside the entry's module:", e)
expect(
    "Q1 finding an entry by reference runs the entry's module", imported == ["tsb1_observed_entry"]
)

# Q2: two versions of ANT's installed pairing (the WP6f tests' own form)
from surface_kit import ant_installed

a = ant_installed()
b = dataclasses.replace(a, versions={**a.versions, "domain": a.versions["domain"] + " (revised)"})
try:
    Registry([a, b])
    expect("Q2 two versions under one name are refused", False)
except ValueError as e:
    print("Q2 Registry([ant, ant revised]):", e)
    expect("Q2 two versions under one name are refused", True)
c = dataclasses.replace(b, name="ant@revised")
reg = Registry([a, c])
print("Q2 under two names:", [e.name for e in reg.entries()], "; lookup takes a name only")
expect("Q2 side by side only by encoding the version into the name", len(reg.entries()) == 2)

# Q3: names and versions in data files, read without importing the entries
ant_ttl = ROOT / "packages/ant-entry/src/ant_entry/domain/ant.ttl"
scat_ttl = ROOT / "packages/scat-tools/ontology/scat.ttl"
for label, path in (("ANT domain", ant_ttl), ("SCAT domain", scat_ttl)):
    g = Graph().parse(path, format="turtle")
    onts = list(g.subjects(RDF.type, OWL.Ontology))
    vals = [(str(g.value(o, RDFS.label)), str(g.value(o, OWL.versionInfo))) for o in onts]
    print(f"Q3 {label} owl:Ontology label and versionInfo:", vals)
expect("Q3 SCAT's entry code not imported", "scat_tools.pairing" not in sys.modules)
print(
    "Q3 ANT's process name and version: in code only (surface_kit writes",
    repr(a.versions["process"]),
    ")",
)

print("RESULT:", "pass" if not failures else f"{len(failures)} failed")
sys.exit(1 if failures else 0)
