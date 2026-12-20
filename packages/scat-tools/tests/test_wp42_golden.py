"""WP42-R5: nothing changes for a vault. The outputs of `check`, `status`, every view and the operations that
read or generate, on the example vault and the research vaults, equal what they were before WP42 (tag
`divergence/WP42`). The golden file holds a hash of each output; regenerate it only at a revert point:
`python tests/test_wp42_golden.py`.

WP43 renamed the rule ids: each pair of a warning id and an error id became one id whose severity follows status.
The digest writes such an id back as the id the pair had (a warning as `SCAT-DRAFT-X`, an error as `SCAT-DONE-X`),
so the same hashes show that no message changed but in its id (WP43-R7).

WP44 cut `copy-share` (its entry is gone) and rewrote `review` (its entry is new); every other hash is as before.

WP49 put who decides in the head of every fix (`Fix (conformance, apply as written):`); the digest writes a head back
as the short form it had (`Fix:`, `Fix, choose one:`), so the same hashes show that nothing else moved but the texts
WP49 corrected (the hashes of the `check` outputs that carry them were regenerated).

WP46 made the narrative marks filters: a fingerprint and an evidence document no longer carry `kind` or `timeframe`,
the vaults write `claim_type` for `timeframe`, and the examples' check has no `timeframe` warning, so those hashes
(`fingerprint`, `evidence`, `files-after` and the examples' `check`) were regenerated; every other hash is as before.

The edge types grew from three to eight: each vault has an `edge_table` entry for each of the five new types (new
keys); every hash that was there is as before.
"""

import hashlib
import json
import re
import shutil
from pathlib import Path

import pytest

import scat_tools
from scat_tools.tbox import TBOX
from scat_tools.vault import read_vault

REPO = Path(__file__).parents[1]
GOLDEN = Path(__file__).parent / "golden" / "wp42_outputs.json"
VAULTS = {
    "examples": "contracts/examples",
    "koi": "research/range/koi/vault",
    "disallowed": "research/node-pages/vault/disallowed",
    "required": "research/node-pages/vault/required",
    "optional": "research/node-pages/vault/optional",
}


def _calls(root: Path):
    """Every read the vault supports, as (key, thunk)."""
    vault = read_vault(root)
    pages = sorted(vault.pages, key=lambda p: p.path)
    yield "check", lambda: scat_tools.check(root=root)
    yield "status", lambda: scat_tools.status(root=root)
    for p in pages:
        yield f"check:{p.path}", lambda p=p: scat_tools.check(p.path, root=root)
        yield (
            f"check-n:{p.path}",
            lambda p=p: scat_tools.check(p.path, neighborhood=True, root=root),
        )
        yield f"status:{p.path}", lambda p=p: scat_tools.status(p.path, root=root)
    for slug in TBOX.edge_types:
        yield f"edge_table:{slug}", lambda slug=slug: scat_tools.edge_table(slug, root=root)
    yield "layered", lambda: scat_tools.layered(root=root)
    for p in pages:
        name = Path(p.path).stem
        if p.type == "narrative":
            yield f"fingerprint:{name}", lambda name=name: scat_tools.fingerprint(name, root=root)
        if p.type in TBOX.layers:
            yield f"trace:{name}", lambda name=name: scat_tools.trace(name, root=root)
            yield f"evidence:{name}", lambda name=name: scat_tools.evidence(name, root=root)
    yield "review", lambda: scat_tools.review(root=root)
    yield "attribution", lambda: scat_tools.attribution(root=root)


_MERGED = (
    "FIELD|ATTR|TABLE-HEADER|TABLE-ROW|TABLE-TYPE|TABLE-LAYERS|END-NOLINK|END-NOPAGE|END-NOTNODE|"
    "LINK-NOTINTABLE"
)


def _as_before_wp43(text: str) -> str:
    """The message heads with the ids of the pairs, as they were before WP43 merged them."""
    return re.sub(
        rf"^(\s*)(warning|error) \[SCAT-({_MERGED})\]",
        lambda m: f"{m[1]}{m[2]} [SCAT-{'DRAFT' if m[2] == 'warning' else 'DONE'}-{m[3]}]",
        text,
        flags=re.MULTILINE,
    )


def _as_before_wp49(text: str) -> str:
    """The fix heads as they were before WP49 named who decides."""

    def head(m):
        who = m[2]
        if who.startswith("the coder chooses "):
            return f"{m[1]}Fix, choose {who.removeprefix('the coder chooses ')}:"
        if "two steps" in who:
            return f"{m[1]}Fix, two steps:"
        return f"{m[1]}Fix:"

    return re.sub(r"^(\s*)Fix \((.*?)\):", head, text, flags=re.MULTILINE)


def _text(thunk) -> str:
    try:
        return _as_before_wp49(_as_before_wp43(str(thunk())))
    except Exception as e:  # noqa: BLE001 - a refusal raised is still an output
        return f"raised {type(e).__name__}: {e}"


def digest(vault: str, tmp: Path) -> dict[str, str]:
    root = tmp / vault
    shutil.copytree(REPO / VAULTS[vault], root)
    out = {}
    for key, thunk in _calls(root):
        out[key] = hashlib.sha256(_text(thunk).replace(str(root), "<root>").encode()).hexdigest()
    # the operations that write, on the copy: their message and what they leave behind
    for key, thunk in {
        "index": lambda: scat_tools.index(root=root),
        "stub_links": lambda: scat_tools.stub_links(root=root),
    }.items():
        out[key] = hashlib.sha256(_text(thunk).replace(str(root), "<root>").encode()).hexdigest()
    files = hashlib.sha256()
    for f in sorted(p for p in root.rglob("*") if p.is_file()):
        files.update(f.relative_to(root).as_posix().encode() + f.read_bytes())
    out["files-after"] = files.hexdigest()
    return out


@pytest.mark.parametrize("vault", VAULTS)
def test__wp42__outputs_equal_those_before_the_strip(vault, tmp_path):
    have = digest(vault, tmp_path)
    want = json.loads(GOLDEN.read_text(encoding="utf-8"))[vault]
    assert len(have) > 5
    assert [k for k in want if have.get(k) != want[k]] == []
    assert set(have) == set(want)


if __name__ == "__main__":  # regenerate at a revert point
    import tempfile

    golden = {}
    for v in VAULTS:
        with tempfile.TemporaryDirectory() as d:
            golden[v] = digest(v, Path(d))
    GOLDEN.write_text(json.dumps(golden, indent=1, sort_keys=True) + "\n", encoding="utf-8")
