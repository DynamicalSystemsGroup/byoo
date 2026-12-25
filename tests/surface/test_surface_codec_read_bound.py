"""What a codec's read refuses a file for is told in one plain line of at most 4000 characters, however long the
file's path and what it holds are (a path of 5000 characters and a relative IRI of 5000 would be 7962 unbounded)."""

from __future__ import annotations

import pytest
import surface_layer  # noqa: F401 (puts the shared folders on the path)

# isort: split

from byoo_surface import forms
from forms_kit import ANT_FORM, SCAT_FORM

LONG = "a" * 5000
FILES = {
    "a Turtle file with a relative IRI": (
        ANT_FORM,
        {LONG + ".ttl": ("<" + "r" * 5000 + '> <http://x/p> "v" .\n').encode()},
    ),
    "a Markdown file whose front matter is no mapping": (
        SCAT_FORM,
        {LONG + ".md": b"---\n- a\n---\nbody\n"},
    ),
}


@pytest.mark.parametrize("what", FILES)
def test_a_codec_read_that_refuses_a_file_gives_one_plain_line_within_the_text_bound(what):
    spec, files = FILES[what]
    with pytest.raises(ValueError) as refused:
        forms.resolve(spec).read(files)
    message = str(refused.value)
    assert type(refused.value) is ValueError
    assert len(message) <= 4000, f"{len(message)} characters"
    assert "\n" not in message and message.isprintable()
