"""The README's first section gives the exact steps to preview the docs site on localhost."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = (ROOT / "README.md").read_text(encoding="utf-8")

STEPS = [
    "git clone https://github.com/DynamicalSystemsGroup/scat-tools.git",
    "cd scat-tools",
    "git switch dev",
    "uv sync --group docs",
    "uv run mkdocs serve",
]


def _first_section() -> str:
    parts = re.split(r"^## ", README, flags=re.MULTILINE)
    return parts[1]


def test_first_section_carries_the_commands_in_order():
    block = re.search(r"```bash\n(.*?)```", _first_section(), re.DOTALL)
    assert block, "the first section has a bash block"
    assert block.group(1).strip().splitlines() == STEPS


def test_first_section_names_the_address_the_site_serves_on():
    site_url = re.search(r"^site_url: https?://[^/]+(/.*)$", _mkdocs(), re.MULTILINE)
    assert site_url
    assert f"http://127.0.0.1:8000{site_url.group(1)}" in _first_section()


def _mkdocs() -> str:
    return (ROOT / "mkdocs.yml").read_text(encoding="utf-8")


def test_first_section_comes_first_under_the_title():
    lines = README.splitlines()
    assert lines[0].startswith("# ")
    assert next(ln for ln in lines[1:] if ln.strip()).startswith("## ")
