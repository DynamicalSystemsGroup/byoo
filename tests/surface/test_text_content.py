"""Attachment content kept whole on the git store once the base types it (SN-19): the follow-up's pin.

Today the base's records port keeps an attachment's content in a text field that takes only non-empty text,
so the git store marks any other value as canonical JSON behind the mark `=json:` when it writes
(`stores.git.put`) and reads the mark back (`stores.git.got`). Once the base keeps typed attachment content
(`byoo.records.takes_text`), the store's marking on write is no longer needed for new stores, but its reading
must stay for stores already written with the mark; and a new plain text that happens to begin with the mark
must still read back as that text, not be decoded. These tests pin that, and run only when the base offers
typed content.
"""

from __future__ import annotations

import pytest

import byoo.records

if not hasattr(byoo.records, "takes_text"):
    pytest.skip(
        "typed attachment content is not in the base yet (byoo.records.takes_text, WP6b-A7)",
        allow_module_level=True,
    )

from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.stores.git import GitStore
from forms_kit import SCAT_BUNDLE
from surface_kit import ANA, SEED, bindings_for, surface

MARKED = '=json:{"looks":"encoded"}'


def _landed(tmp_path, content):
    store = GitStore(tmp_path / "repos")
    s = surface(installed_of(SCAT_BUNDLE), bindings=bindings_for("scat", "s-1"), store=store)
    got = ops.start(s.session(ANA, "s-1"), "scat", "the first state", SEED["scat"])
    assert type(got).__name__ == "Admitted", got
    done = ops.act(
        s.session(ANA, "s-1"),
        "set_status",
        "land",
        attachments={"signature": content},
        params={"record": "concerns/c1.md", "to": "draft"},
    )
    assert isinstance(done, ops.Landed), done
    again = GitStore(tmp_path / "repos")  # read back by a fresh store over the same repository
    held = [p for p in again.open("s-1").process_records() if p.name == "signature"]
    return held[-1].content


def test_SN19_a_text_beginning_with_the_mark_reads_back_as_that_text(tmp_path):
    assert _landed(tmp_path, MARKED) == MARKED


@pytest.mark.parametrize("content", [frozenset({"a", "b"}), b"\x00\x01 raw", "plain words"])
def test_SN19_typed_content_reads_back_equal(tmp_path, content):
    assert _landed(tmp_path, content) == content
