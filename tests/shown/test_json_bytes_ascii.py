"""`byoo.bounded.json_bytes` counts the UTF-8 bytes JSON writes for a text, its quotes included: for a text of plain
printable ASCII characters (the long hostile texts), that is what `json.dumps` writes, compact and with no ASCII
escapes, encoded in UTF-8."""

from __future__ import annotations

import json

import pytest
from support.hostile import HOSTILE_TEXTS

from byoo.bounded import json_bytes

PLAIN = ("long", "million", "word", "long name")


@pytest.mark.parametrize("text", [HOSTILE_TEXTS[k] for k in PLAIN], ids=PLAIN)
def test_the_bytes_of_a_plain_ascii_text_are_those_json_writes(text):
    assert text.isascii() and text.isprintable()
    assert json_bytes(text) == len(json.dumps(text, ensure_ascii=False).encode("utf-8"))
