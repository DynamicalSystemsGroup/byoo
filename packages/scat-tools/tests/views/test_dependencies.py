"""R4: the drawing library is an optional extra; the core runtime dependencies are exactly four (the three and the base, byoo),
each bounded below and above, and each bound admits the version installed (the locked one)."""

import re
import subprocess
import tomllib
import zipfile
from importlib.metadata import version
from pathlib import Path

from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet

ROOT = Path(__file__).resolve().parents[2]
CORE = {"byoo", "pydantic", "PyYAML", "rdflib"}
BOUNDS = {
    "byoo": ">=0.1.0,<0.2",
    "pydantic": ">=2.11,<3",
    "PyYAML": ">=6.0.1,<7",
    "rdflib": ">=7.6,<8",
}
DRAW = {"matplotlib": ">=3.8,<4"}


def _bounded(requirements):
    """Each requirement's name and specifier; fails on one without both a floor and an upper bound, or one
    whose bounds exclude the version installed."""
    got = {}
    for r in map(Requirement, requirements):
        ops = {s.operator for s in r.specifier}
        assert ops & {">=", ">"} and ops & {"<", "<="}, f"{r} is not bounded below and above"
        assert r.specifier.contains(version(r.name), prereleases=True), (
            f"{r} excludes the installed {version(r.name)}"
        )
        got[r.name] = r.specifier
    return got


def test_core_dependencies_are_exactly_byoo_pydantic_pyyaml_rdflib():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert len(project["dependencies"]) == 4
    got = _bounded(project["dependencies"])
    assert set(got) == CORE
    assert got == {n: SpecifierSet(s) for n, s in BOUNDS.items()}
    draw = project["optional-dependencies"]["draw"]
    assert [re.split(r"[<>=!~ ]", d)[0] for d in draw] == ["matplotlib"]
    assert _bounded(draw) == {n: SpecifierSet(s) for n, s in DRAW.items()}


def test_the_built_wheel_requires_only_the_four_and_offers_the_draw_extra(tmp_path):
    subprocess.run(
        ["uv", "build", "--wheel", "--out-dir", str(tmp_path)],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    (wheel,) = tmp_path.glob("*.whl")
    with zipfile.ZipFile(wheel) as z:
        meta = z.read(next(n for n in z.namelist() if n.endswith(".dist-info/METADATA"))).decode()
    header = meta.split("\n\n", 1)[0]
    requires = [
        ln.split(": ", 1)[1] for ln in header.splitlines() if ln.startswith("Requires-Dist")
    ]
    plain = [r for r in requires if "extra ==" not in r]
    assert len(plain) == 4
    got = _bounded(plain)
    assert {n.lower(): s for n, s in got.items()} == {
        n.lower(): SpecifierSet(s) for n, s in BOUNDS.items()
    }
    assert "Provides-Extra: draw" in header.splitlines()
    (drawn,) = [r for r in requires if re.search(r"extra == ['\"]draw['\"]", r)]
    drawn = Requirement(drawn)
    assert drawn.name == "matplotlib" and drawn.specifier == SpecifierSet(DRAW["matplotlib"])
    _bounded(str(Requirement(r)).split(";")[0] for r in requires)  # every extra's too
