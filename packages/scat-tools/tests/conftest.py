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


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "stage_gate: run with the command line's stage gate on (it is off in other tests)",
    )
