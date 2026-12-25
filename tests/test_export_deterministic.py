"""WP5d R-13: the structure export is deterministic, with stable names for tellings (G6).

Checked on the two sample vaults that have tellings (contracts/examples and research/range/koi/vault):
one byte sequence in 5 fresh processes (hash seeds 0, 1, 2, 3, 4242; shuffled read order), no blank
node, a telling's name stable under edits elsewhere, and the old graph recovered by turning the new
names back to blank nodes (isomorphic).
"""

import importlib.util
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from child import run_child
from rdflib import BNode, Graph, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import RDF, RDFS

SCAT = Path(__file__).resolve().parents[1] / "packages" / "scat-tools"
VAULTS = {"examples": SCAT / "contracts" / "examples", "koi": SCAT / "research/range/koi/vault"}
SEEDS = [0, 1, 2, 3, 4242]
BASE = "urn:test:"
OLD_COMMIT = "770df442"  # the export before R-13 (nondeterministic blank nodes)

CHILD = """
import os, random, sys
rng = random.Random(int(sys.argv[3]))
real = os.walk
def walk(top, *a, **k):
    for d, dirs, files in real(top, *a, **k):
        files = list(files)
        if int(sys.argv[3]) > 0:
            rng.shuffle(files)
        yield d, dirs, files
os.walk = walk
from scat_tools.rdf import export_rdf
export_rdf(sys.argv[2], root=sys.argv[1], base="urn:test:")
"""

NAMED = re.compile(r"[:/](telling/[0-9a-f]+|statement/.+/(nodes|types)/\d+)$")


def _run(vault: Path, out: Path, seed: int) -> bytes:
    env = {"PYTHONHASHSEED": str(seed), "PATH": "/usr/bin:/bin"}
    done = run_child(CHILD, args=[str(vault), str(out), str(seed)], env=env)
    assert done.returncode == 0, done.stderr
    return out.read_bytes()


def _tellings(g: Graph) -> set[URIRef]:
    return {s for s in g.subjects() if isinstance(s, URIRef) and "telling/" in str(s)}


@pytest.mark.parametrize("name", VAULTS)
def test__export__is_one_byte_sequence_across_hash_seeds_and_read_orders(name, tmp_path):
    outs = {_run(VAULTS[name], tmp_path / f"{i}.ttl", seed) for i, seed in enumerate(SEEDS)}
    assert len(outs) == 1


@pytest.mark.parametrize("name", VAULTS)
def test__export__writes_no_blank_node(name):
    from scat_tools.rdf import build

    g = build(VAULTS[name], BASE)
    assert len(g) > 0
    assert not [t for t in g if any(isinstance(x, BNode) for x in t)]


@pytest.mark.parametrize("name", VAULTS)
def test__export__names_every_telling_by_content(name):
    from scat_tools.rdf import build

    assert len(_tellings(build(VAULTS[name], BASE))) > 0


def _edited_copy(tmp_path: Path) -> Path:
    root = tmp_path / "examples"
    shutil.copytree(VAULTS["examples"], root)
    page = root / "narrative" / "funders-meeting.md"
    text = page.read_text(encoding="utf-8")
    text = text.replace("At the annual meeting", "A new line above.\n\nAt the annual meeting", 1)
    text = (
        text.rstrip("\n")
        + "\n| [[volunteer-staff]] | holds | [[careful-record-keeping]] | Another. |\n"
    )
    page.write_text(text, encoding="utf-8")
    return root


def test__export__telling_names_survive_a_line_inserted_and_a_telling_added(tmp_path):
    from scat_tools.rdf import build

    before = _tellings(build(VAULTS["examples"], BASE))
    after = _tellings(build(_edited_copy(tmp_path), BASE))
    assert before <= after
    assert len(after) == len(before) + 1


def _old_build(tmp_path: Path):
    src = subprocess.run(
        ["git", "show", f"{OLD_COMMIT}:packages/scat-tools/src/scat_tools/rdf.py"],
        cwd=SCAT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    path = tmp_path / "old_rdf.py"
    path.write_text(src, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("old_rdf", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build


@pytest.mark.parametrize("name", VAULTS)
def test__export__is_the_old_graph_with_blank_nodes_named(name, tmp_path):
    from scat_tools.rdf import build

    try:
        old = _old_build(tmp_path)(VAULTS[name], BASE)
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("old export not available from git history")
    new = build(VAULTS[name], BASE)
    renamed = {
        t: BNode()
        for t in {x for tr in new for x in tr if isinstance(x, URIRef) and NAMED.search(str(x))}
    }
    back = Graph()
    for tr in new:
        back.add(tuple(renamed.get(x, x) for x in tr))
    assert len(back) == len(old)
    assert isomorphic(back, old)


# The ordinal of a telling's name (R-13): two statements through one edge in one narrative are two tellings with
# the same narrative, ends and type, so only their order among the identical ones tells them apart.


def _helpers():
    """The seeded-vault helpers of scat-tools' tests (`base`, `narrative`, `DESK`), loaded by path."""
    path = SCAT / "tests" / "checks" / "helpers.py"
    spec = importlib.util.spec_from_file_location("scat_test_helpers", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


STATEMENTS_ACCOUNT = (
    "[[staff|Staff]] and [[borrowers]] disagree; [[safe-handling]] costs [[quick-checkout]]. "
    "The [[booking-app|booking app]] gives [[self-checkout]].\n"
)
FIRST = "[[staff]] holds [[safe-handling]] is raised by [[self-checkout]]\n  Note A."
SECOND = "[[staff]] holds [[safe-handling]] pulls against [[quick-checkout]]\n  Note B."
OTHER_EDGE = "[[borrowers]] threatens [[safe-handling]]"


def _statements_vault(root: Path, *items: str) -> Path:
    """A vault whose one narrative has no table and tells `items` as its statements, in this order."""
    h = _helpers()
    files = h.base()
    files["scat.toml"] = "attribution = 'disallowed'\n"
    section = "\n## Statements\n\n" + "\n".join(f"- {i}" for i in items) + "\n"
    files[h.DESK] = h.narrative(account=STATEMENTS_ACCOUNT + section, section="")
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def _edge_tellings(g: Graph) -> dict[str, str]:
    """{name: note} of the tellings of the edge `staff holds safe-handling`."""
    found = {}
    for t in _tellings(g):
        s, o = g.value(t, RDF.subject), g.value(t, RDF.object)
        if str(s).endswith("/staff") and str(o).endswith("/safe-handling"):
            found[str(t)] = str(g.value(t, RDFS.comment))
    return found


def test__export__two_statements_through_one_edge_get_two_stable_names(tmp_path):
    from scat_tools.rdf import build

    root = _statements_vault(tmp_path / "v", FIRST, SECOND)
    here = _edge_tellings(build(root, BASE))
    assert len(here) == 2  # one telling per statement, two distinct names
    assert sorted(here.values()) == ["Note A.", "Note B."]
    for i, seed in enumerate(SEEDS):
        out = Graph().parse(data=_run(root, tmp_path / f"{i}.ttl", seed), format="turtle")
        assert _edge_tellings(out) == here  # the same names, with the same notes, in every process


def test__export__a_statement_on_another_edge_above_does_not_rename_the_tellings(tmp_path):
    from scat_tools.rdf import build

    before = _edge_tellings(build(_statements_vault(tmp_path / "a", FIRST, SECOND), BASE))
    above = _statements_vault(tmp_path / "b", OTHER_EDGE, FIRST, SECOND)
    after = _edge_tellings(build(above, BASE))
    assert len(before) == 2
    assert after == before


def test__export__reordering_the_two_statements_keeps_the_names_and_swaps_the_notes(tmp_path):
    from scat_tools.rdf import build

    before = _edge_tellings(build(_statements_vault(tmp_path / "a", FIRST, SECOND), BASE))
    after = _edge_tellings(build(_statements_vault(tmp_path / "b", SECOND, FIRST), BASE))
    assert len(before) == 2
    assert set(after) == set(before)
    # Documented (R-13): the note is not in the key, so among identical tellings the name follows the order and
    # not the note. A reorder swaps which note carries which name; it does not rename or add a telling.
    one, two = sorted(before)
    assert after == {one: before[two], two: before[one]}
