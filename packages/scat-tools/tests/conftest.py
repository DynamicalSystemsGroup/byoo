import pytest


@pytest.fixture
def make_vault(tmp_path):
    """Write {relative path: text or bytes} under a fresh directory and return it."""

    def make(files: dict[str, str | bytes]):
        for rel, content in files.items():
            path = tmp_path / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        return tmp_path

    return make


@pytest.fixture(autouse=True)
def stage_gate_off(request, monkeypatch):
    """Most tests drive the command line to test an operation, on vaults that carry no `lifecycle.toml`; the gate
    would refuse them for their stage. They run with the gate off. The tests of the gate itself
    (`tests/test_wp45_cli_stage.py`, or any test marked `stage_gate`) run with it on."""
    if request.node.get_closest_marker("stage_gate") or request.module.__name__.endswith(
        "test_wp45_cli_stage"
    ):
        return
    try:
        from scat_tools import cli
    except ModuleNotFoundError:  # the image test runs without the package installed
        return

    monkeypatch.setattr(cli, "stage_refusal", lambda args: None)


@pytest.fixture(autouse=True)
def short_fix_heads(request, monkeypatch):
    """The tests compare messages to the catalogue's samples, whose fix heads are the short forms (`Fix:`,
    `Fix, choose one:`). They run with the heads shortened; the full heads, who decides, are the business of
    `tests/independent/test_who_decides.py`, the docs and the machine tests marked `full_heads`."""
    if (
        request.node.get_closest_marker("full_heads")
        or request.module.__name__.endswith(("test_who_decides", "test_review_table"))
        or "docs" in request.node.path.parts
        or "mcp_server"
        in request.node.path.parts  # a server and a real process print the heads as they are
        or "deploy" in request.node.path.parts  # the image test runs without the package installed
        or request.module.__name__.endswith("test_paths")
    ):
        return
    from scat_tools import fix
    from scat_tools.checks import frontmatter, text

    def short(kind, *, many=False, sequence=False, which="one", deletes_row=False):
        if sequence:
            return "Fix, two steps:"
        return f"Fix, choose {which}:" if many else "Fix:"

    monkeypatch.setattr(fix, "head_for", short)
    monkeypatch.setattr(text, "head_for", short)
    monkeypatch.setattr(frontmatter, "head_for", short)


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "full_heads: run with the fix heads as printed (they are shortened in other tests)",
    )
    config.addinivalue_line(
        "markers",
        "stage_gate: run with the command line's stage gate on (it is off in other tests)",
    )
