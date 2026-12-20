"""WP5b R-11: templates and guidance are held per record type as opaque content, delivered by one call.

The base interprets neither: what goes in comes out byte for byte, whatever it holds.
"""

import pytest

from byoo.domain.guidance import Guidance

ODD = "  leading and trailing space \n\n\ttabs, {braces}, %s, \r\n and\u00e9\u2603\n\n"


def test_content_comes_back_byte_for_byte():
    g = Guidance()
    g.put("alpha", "guidance", ODD)
    g.put("alpha", "template", "---\nkey: ''\n---\n")
    assert g.deliver("alpha", "guidance") == ODD
    assert g.deliver("alpha", "template") == "---\nkey: ''\n---\n"


def test_content_is_not_interpreted():
    g = Guidance()
    for text in ("", "{x}", "{{x}}", "## Heading\n\n```yaml\na: 1\n```", "<b>"):
        g.put(text or "empty", "guidance", text)
        assert g.deliver(text or "empty", "guidance") == text


def test_topics_name_several_pieces_of_one_type():
    g = Guidance()
    g.put("alpha", "guidance", "one", topic="first")
    g.put("alpha", "guidance", "two", topic="second")
    g.put("alpha", "guidance", "bare")
    assert g.deliver("alpha", "guidance", topic="first") == "one"
    assert g.deliver("alpha", "guidance", topic="second") == "two"
    assert g.deliver("alpha", "guidance") == "bare"
    assert g.topics("alpha", "guidance") == ("", "first", "second")


def test_record_types_are_those_with_content():
    g = Guidance()
    g.put("b", "guidance", "x")
    g.put("a", "template", "y")
    assert g.record_types() == ("a", "b")


def test_missing_content_is_refused_with_the_place():
    g = Guidance()
    g.put("alpha", "guidance", "x")
    with pytest.raises(KeyError, match="template.*alpha"):
        g.deliver("alpha", "template")
    with pytest.raises(KeyError, match="beta"):
        g.deliver("beta", "guidance")
    with pytest.raises(KeyError, match="nope"):
        g.deliver("alpha", "guidance", topic="nope")


def test_only_the_two_kinds_and_text_are_accepted():
    g = Guidance()
    with pytest.raises(ValueError, match="kind"):
        g.put("alpha", "voice", "x")
    with pytest.raises(TypeError):
        g.put("alpha", "guidance", b"bytes")
    with pytest.raises(ValueError, match="already"):
        g.put("alpha", "guidance", "x")
        g.put("alpha", "guidance", "y")
