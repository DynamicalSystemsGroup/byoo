"""WP5b R-3: SCAT's tbox module answers exactly as it did before the loader moved into the base.

The snapshot was taken from the module before the refactor, on the TTL of ae1ba7d; it holds every
public name, every public attribute of TBOX and of the types under it, and probes of its methods.
"""

import json

from tbox_snapshot import SNAPSHOT, load_module, snapshot

# Names the module imports, not its own: before from libraries, now also from the base's loader. The
# library ones the facade no longer needs need not be re-exported.
IMPORTED = {
    "Collection",
    "Graph",
    "Namespace",
    "Path",
    "RDF",
    "RDFS",
    "SKOS",
    "dataclass",
    "resources",
    "EdgeTypeDecl",
    "FieldDecl",
    "load_domain",
}


def test_every_public_name_and_value_is_unchanged():
    before = json.loads(SNAPSHOT.read_text())
    after = json.loads(json.dumps(snapshot(load_module()), sort_keys=True))
    for lib in IMPORTED:
        before["names"].pop(lib, None)
        after["names"].pop(lib, None)
    assert after["names"] == before["names"]
    assert after["probes"] == before["probes"]


def test_the_snapshot_is_the_whole_tbox():
    before = json.loads(SNAPSHOT.read_text())
    tbox = before["names"]["TBOX"]["value"]
    assert tbox["__class__"] == "TBox"
    assert len(before["probes"]) > 30
