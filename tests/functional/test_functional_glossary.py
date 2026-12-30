"""The binding glossary (WP14c, D-3) and requirement R-2 over the spec.

`glossary.yaml` binds each term to one symbol and one interpretation; `glossary.md` is generated from it; every
symbol in `spec.md`'s mathematics is a glossary symbol or built from glossary symbols.
"""

from __future__ import annotations

import re
import subprocess
import sys

import pytest
from functional import byoo, glossary

FUNCTIONAL = glossary.ROOT / "notes" / "mission-2" / "functional"
SPEC = FUNCTIONAL / "spec.md"


@pytest.fixture(scope="module")
def data() -> dict:
    return glossary.load()


def test_each_entry_has_exactly_the_schema_fields(data):
    for t in data["terms"]:
        assert tuple(t) == glossary.FIELDS, t.get("id")
        for field in ("id", "term", "type", "meaning", "section"):
            assert isinstance(t[field], str) and t[field].strip(), (t["id"], field)
        assert isinstance(t["symbol"], str), t["id"]
        assert isinstance(t["aka"], list) and isinstance(t["sources"], list), t["id"]
        assert t["sources"], f"{t['id']} rests on no source"


def test_tiers_and_sections_are_from_the_declared_sets(data):
    for t in data["terms"]:
        assert t["tier"] in glossary.TIERS, t["id"]
        assert t["section"] in data["sections"], t["id"]


@pytest.mark.parametrize("field", ["id", "term"])
def test_ids_and_terms_are_unique(data, field):
    values = [t[field] for t in data["terms"]]
    assert len(values) == len(set(values)), sorted({v for v in values if values.count(v) > 1})


def test_no_symbol_is_bound_to_two_terms(data):
    spelled = [glossary.canonical(t["symbol"]) for t in data["terms"] if t["symbol"]]
    assert len(spelled) == len(set(spelled)), sorted({s for s in spelled if spelled.count(s) > 1})


def test_a_symbol_is_one_symbol_not_a_compound_notation(data):
    for t in data["terms"]:
        assert not any(c in t["symbol"] for c in "=()"), t["id"]
        assert " \\times " not in t["symbol"] and ", " not in t["symbol"], t["id"]


def test_every_aka_names_a_declared_source(data):
    for t in data["terms"]:
        for aka in t["aka"]:
            assert set(aka) == {"name", "in"}, t["id"]
            assert aka["name"].strip(), t["id"]
            assert aka["in"] in data["aka_sources"], (t["id"], aka["in"])


def test_glossary_md_is_the_rendering_of_the_yaml(data):
    rendered = glossary.render(data)
    assert glossary.TARGET.read_text(encoding="utf-8") == rendered, (
        "glossary.md is stale: run `uv run --frozen python spec/functional/glossary.py`"
    )


def test_check_passes_on_the_real_files():
    assert glossary.main(["--check"]) == 0


@pytest.mark.parametrize("drift", ["trailing space", "trailing newline", "changed character"])
def test_check_finds_a_drifted_copy_and_leaves_it_as_it_was(data, tmp_path, drift):
    text = glossary.render(data)
    drifted = {
        "trailing space": text.rstrip("\n") + " \n",
        "trailing newline": text + "\n",
        "changed character": text.replace("glossary", "glossarv", 1),
    }[drift]
    assert drifted != text
    target = tmp_path / "glossary.md"
    target.write_text(drifted, encoding="utf-8")
    before = target.read_bytes()
    assert glossary.main(["--check"], target=target) == 1
    assert target.read_bytes() == before


def test_check_finds_a_missing_copy_and_does_not_create_it(tmp_path):
    target = tmp_path / "glossary.md"
    assert glossary.main(["--check"], target=target) == 1
    assert not target.exists()


def test_without_check_the_copy_is_written_and_then_passes(data, tmp_path):
    target = tmp_path / "glossary.md"
    assert glossary.main([], target=target) == 0
    assert target.read_text(encoding="utf-8") == glossary.render(data)
    assert glossary.main(["--check"], target=target) == 0


def test_the_module_runs_as_a_script_path_with_check():
    script = glossary.ROOT / "spec" / "functional" / "glossary.py"
    run = subprocess.run(
        [sys.executable, str(script), "--check"],
        check=False,
        capture_output=True,
        text=True,
        env={},
    )
    assert run.returncode == 0, run.stderr


def test_the_script_exits_1_on_a_drifted_copy_and_leaves_it_as_it_was(data, tmp_path):
    script = tmp_path / "spec" / "functional" / "glossary.py"
    source = tmp_path / "notes" / "mission-2" / "functional" / "glossary.yaml"
    script.parent.mkdir(parents=True)
    source.parent.mkdir(parents=True)
    script.write_bytes(glossary.ROOT.joinpath("spec", "functional", "glossary.py").read_bytes())
    source.write_bytes(glossary.SOURCE.read_bytes())
    target = source.with_suffix(".md")
    target.write_text(glossary.render(data) + " ", encoding="utf-8")
    before = target.read_bytes()
    run = subprocess.run(
        [sys.executable, str(script), "--check"],
        check=False,
        capture_output=True,
        text=True,
        env={},
    )
    assert run.returncode == 1, run.stderr
    assert "stale" in run.stderr
    assert target.read_bytes() == before


def test_every_source_is_a_con_id_a_record_id_or_a_ruling_time(data):
    pattern = re.compile(
        r"CON-\d+"  # the conceptual architecture
        r"|\d\d:\d\d"  # a ruling of 26 Dec, by its time
        r"|C-[PBK]\d+(\.\d+)?|F-[BCI]\d+|CA-\d+|CA \d+(\.\d+)?|LB\d+|mission R-\d+"  # the records
        r"|[a-z-]+\.md \d+(\.\d+)*"  # a record cited by file and section
    )
    for t in data["terms"]:
        for source in t["sources"]:
            assert isinstance(source, str) and pattern.fullmatch(source), (t["id"], source)


def test_no_word_lost_its_apostrophe(data):
    """A possessive written as two adjacent quoted strings loses its apostrophe ("bosss", "an actions name")."""
    dropped = re.compile(
        r"\b\w+sss\b|\ban actions name\b|\bthe deployments (?:authority|measures|stores)\b"
    )
    for t in data["terms"]:
        for field in ("term", "type", "meaning"):
            assert not dropped.search(t[field]), (t["id"], field, t[field])


def test_every_symbol_in_the_spec_is_bound_by_the_glossary(data):
    """R-2: every symbol in spec.md's mathematics is a glossary symbol or built from them."""
    assert glossary.unbound_in_text(SPEC.read_text(encoding="utf-8"), data) == []


def test_every_symbol_in_the_glossary_types_is_bound_by_the_glossary(data):
    types = "\n".join(t["type"] for t in data["terms"])
    assert glossary.unbound_in_text(types, data) == []


def _names(data) -> set[str]:
    names = {t["term"].lower() for t in data["terms"]}
    for t in data["terms"]:
        for aka in t["aka"]:
            names |= {re.sub(r" \(.*\)$", "", n).lower() for n in aka["name"].split("; ")}
    return names


def test_every_block_and_type_name_of_the_executable_specification_is_bound_by_the_glossary(data):
    """R-2 over D-5: each block of byoo's resolution, and each data type on its ports, is a glossary term,
    symbol or aka name."""
    names = _names(data) | {t["symbol"].lower() for t in data["terms"]}
    blocks = [b.name for b in byoo.RESOLUTION.blocks]
    types = sorted(
        {p.type.__name__ for b in byoo.RESOLUTION.blocks for p in (*b.inputs, *b.outputs)}
    )
    assert [n for n in [*blocks, *types] if n.lower().strip() not in names] == []


def test_the_terms_in_the_spec_headings_are_glossary_terms(data):
    """Each heading of spec.md, split at commas and "and", names glossary terms (or their aka names)."""
    names = _names(data)
    unknown = []
    for heading in re.findall(
        r"^#{2,3} (?:[\d.]+ )?(.+)$", SPEC.read_text(encoding="utf-8"), flags=re.MULTILINE
    ):
        for phrase in re.split(r", | and ", heading):
            phrase = re.sub(r"^(the|a) ", "", phrase.strip().lower())
            if phrase not in names and phrase.removesuffix("s") not in names:
                unknown.append(phrase)
    assert unknown == []


# --- The tokeniser itself -------------------------------------------------------------------------------------

SYMBOLS = {
    glossary.canonical(s)
    for s in [
        "X",
        "X_D",
        "L",
        "i",
        "x",
        r"\hat x",
        r"\hat\xi",
        r"\Sigma_\varnothing",
        "C",
        "E",
        "A",
        r"\ast",
    ]
}
SCRIPTS = {glossary.canonical(s) for s in ["i", "C"]}


@pytest.mark.parametrize(
    ("tex", "unbound"),
    [
        ("X_D", []),  # a glossary symbol with its subscript
        ("X_{D}", []),  # the same, braced
        ("L_i(x)", []),  # built from L and a script symbol
        ("x^{+}", []),  # a decoration on a glossary symbol
        (r"\Sigma_\varnothing^{\,C}", []),  # the subscript matched, the superscript a script symbol
        (r"\hat x", []),  # an accented glossary symbol
        (r"\hat L", [r"\hat{L}"]),  # an accent makes a different symbol
        ("E_A", ["A"]),  # A is a symbol but not a script symbol: an undefined compound
        ("X_k", ["k"]),  # X is bound, but k is not a script symbol
        (r"\{\ast\}", []),  # a command the glossary binds
        ("ans", ["ans"]),  # a letter run, not a product of symbols
        (r"\mathbb R_{\ge 0}^{i}", []),  # standard sets pass; their scripts are checked
        (r"x \in X \text{ with any words } \operatorname{dom}", []),  # prose and standard operators
        (r"\operatorname{foo}", [r"\operatorname{foo}"]),
        (r"\frobnicate x", [r"\frobnicate"]),  # an unknown command
        ("q", ["q"]),
    ],
)
def test_the_tokeniser_binds_as_documented(tex, unbound):
    assert glossary.unbound_symbols(tex, SYMBOLS, SCRIPTS) == unbound


def test_math_spans_skip_code_and_find_inline_and_display_maths():
    text = "a `$not$` b $x$ and\n$$\nL_i\n$$\n```\n$no$\n```\nc $X_D$."
    assert [s.strip() for s in glossary.math_spans(text)] == ["L_i", "x", "X_D"]
