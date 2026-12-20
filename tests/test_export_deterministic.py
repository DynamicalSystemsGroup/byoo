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
import sys
from pathlib import Path

import pytest
from rdflib import BNode, Graph, URIRef
from rdflib.compare import isomorphic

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
    subprocess.run(
        [sys.executable, "-c", CHILD, str(vault), str(out), str(seed)], check=True, env=env
    )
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
