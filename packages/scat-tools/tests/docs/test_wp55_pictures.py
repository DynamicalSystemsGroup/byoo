"""The three case-study pictures (fingerprint, layered, trace) exist, are small valid PNGs, are shown in the
analysis guide with alt text, and regenerate from the example vault at the same size."""

import re
import shutil
import struct
from pathlib import Path

import pytest

from scat_tools import draw

ROOT = Path(__file__).parents[2]
ASSETS = ROOT / "docs" / "assets"
PAGE = ROOT / "docs" / "analysis.md"
EXAMPLES = ROOT / "contracts" / "examples"
SIGNATURE = b"\x89PNG\r\n\x1a\n"
LIMIT = 300 * 1024
NAMES = {
    "fingerprint": "fingerprint-case-study.png",
    "layered": "layered-case-study.png",
    "trace": "trace-case-study.png",
}


def size_of(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    assert data[:8] == SIGNATURE
    return struct.unpack(">II", data[16:24])


@pytest.fixture(scope="module")
def vault(tmp_path_factory) -> Path:
    dest = tmp_path_factory.mktemp("vault")
    shutil.copytree(EXAMPLES, dest, dirs_exist_ok=True)
    (dest / "lifecycle.toml").write_text(
        'stage = "analyse"\nset_by = "the build"\n', encoding="utf-8"
    )
    return dest


@pytest.mark.parametrize("name", NAMES.values())
def test_the_picture_is_a_small_valid_png(name):
    path = ASSETS / name
    assert path.is_file()
    assert path.read_bytes()[:8] == SIGNATURE
    assert path.stat().st_size < LIMIT
    assert all(n > 0 for n in size_of(path))


@pytest.mark.parametrize("name", NAMES.values())
def test_the_page_shows_the_picture_with_alt_text(name):
    text = PAGE.read_text(encoding="utf-8")
    match = re.search(r"!\[([^\]]*)\]\(assets/" + re.escape(name) + r"\)", text)
    assert match, f"{name} is not shown in analysis.md"
    assert match.group(1).strip()


@pytest.mark.parametrize("kind", NAMES)
def test_the_picture_regenerates_at_the_same_size(kind, vault, tmp_path):
    if kind == "fingerprint":
        image = draw.fingerprint("saturday-at-the-lending-desk", root=vault)
    elif kind == "layered":
        image = draw.layered(root=vault)
    else:
        image = draw.trace("self-checkout", root=vault)
    assert isinstance(image, draw.Drawing)
    out = tmp_path / NAMES[kind]
    image.save(out)
    assert size_of(out) == size_of(ASSETS / NAMES[kind])
