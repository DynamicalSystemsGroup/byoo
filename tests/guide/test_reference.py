"""R-6 (WP8, unit W-B1; needs H-10, H-11): the generated reference in `docs/reference/`.

The reference is rendered from the surface's `describe` (the list the MCP adapter's `tools/list` and
`byoo-surface describe --json` give) over each installed pairing alone, with no instance and no binding. These
tests derive every expectation from `describe` itself, never from a copied list:

- (a) coverage both ways: per installed pairing, every operation name and, per operation, every parameter name
  (with its required flag) that `describe` returns is rendered, and the reference renders nothing else; every
  top-level attribute key the pairing states is rendered;
- (b) two generations give the same bytes, in one process and in fresh processes with other hash seeds, with LF
  newlines, a trailing newline and no absolute path;
- (c) the committed `docs/reference/` equals a fresh generation, file for file and byte for byte;
- (d) the generator needs no instance and no binding: it runs with a store and a binding that raise on any
  access, and never opens a session;
- (e) a hostile description, parameter name or attribute (markdown, HTML, pipes, backticks, newlines, Unicode
  control characters) renders escaped, keeps every table row to its cells, and reads back as the same text;
- (f) an operation added to the catalogue appears in the next generation;
- (g) every relative link resolves, and the index links each installed pairing's page;
- (h) a parameter is marked required exactly where the adapters mark it (the MCP input schema's `required`, the
  command line's "(required)"): the parameters the layer itself needs; a declared attachment is marked with
  its declared requirement as the base's to check, never as required by the layer;
- (i) `--check` fails on a stray or a missing page; `--installed` renders the pairings it names, and a
  reference that does not import, names nothing, or names no bundle is one clean error line (status 2);
- (j) attribute values are inert in lists (no leading list, heading, quote or rule marker takes effect), the
  items of a citation stay distinct, and leading and trailing spaces are kept.

The attribute source: by default the generator takes ANT's attributes from `ant_entry.attributes` and states
none for SCAT (`generate.DEFAULTS`, the one place). When the entries' declarations carry their attributes,
that place changes and these tests follow `describe`, which they already read.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import catalogue, session
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import encode
from byoo_surface.mcp import tools as mcp_tools

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "docs" / "reference"
SCRIPT = REF / "generate.py"
COMMAND = "uv run --frozen --all-packages python docs/reference/generate.py"
INDEX = "README.md"
PARAMS_HEADER = "| Name | Kind | Required | Description |"
ENCODED = {"Cc", "Cf", "Cs", "Zl", "Zp"}
"""The Unicode categories the reference never writes raw (control, format, surrogate, line and paragraph
separators)."""


def load():
    spec = importlib.util.spec_from_file_location("byoo_reference_generate", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def gen():
    return load()


@pytest.fixture(scope="module")
def surface(gen):
    return gen.surface_of(gen.default_installed())


# ---- reading the rendered markdown back, independently of the generator


def unescape(cell: str) -> str:
    """Markdown text as written by the reference, back to the text it shows, then to the original: a
    backslash before ASCII punctuation is dropped (CommonMark's escape); then `\\\\` is one backslash and
    `\\u{hex}` the character it names."""
    return decode(shown_text(cell))


def shown_text(cell: str) -> str:
    """The text markdown shows: a backslash before ASCII punctuation dropped (CommonMark's escape)."""
    shown, i = [], 0
    while i < len(cell):
        c = cell[i]
        if c == "\\" and i + 1 < len(cell) and cell[i + 1] in _PUNCT:
            shown.append(cell[i + 1])
            i += 2
            continue
        shown.append(c)
        i += 1
    return "".join(shown)


def decode(text: str) -> str:
    """Shown text back to the original: `\\\\` is one backslash and `\\u{hex}` the character it names."""
    out, i = [], 0
    while i < len(text):
        if text.startswith("\\\\", i):
            out.append("\\")
            i += 2
            continue
        m = re.match(r"\\u\{([0-9a-f]+)\}", text[i:])
        if m:
            out.append(chr(int(m.group(1), 16)))
            i += m.end()
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


_PUNCT = set("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")


def cells(row: str) -> list[str]:
    """A table row's cells, split on pipes not escaped by a backslash."""
    assert row.startswith("|") and row.endswith("|"), row
    out, cur, i = [], [], 1
    body = row[:-1]
    while i < len(body):
        c = body[i]
        if c == "\\" and i + 1 < len(body):
            cur.append(body[i : i + 2])
            i += 2
            continue
        if c == "|":
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(c)
        i += 1
    out.append("".join(cur).strip())
    return out


def operations_of(text: str) -> dict[str, dict]:
    """Every operation a page renders (a `### ` heading in its operations sections), with its fields and
    parameters, read back to plain text."""
    found: dict[str, dict] = {}
    current = None
    section = None
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            section = line[3:]
            current = None
        elif line.startswith("### ") and section is not None and "perations" in section:
            current = unescape(line[4:])
            assert current not in found, f"operation {current!r} rendered twice"
            found[current] = {"fields": {}, "parameters": {}}
        elif current is not None and line == PARAMS_HEADER:
            i += 2  # the header and its separator
            while i < len(lines) and lines[i].startswith("|"):
                row = cells(lines[i])
                assert len(row) == 4, lines[i]
                name = unescape(row[0])
                assert name not in found[current]["parameters"], (current, name)
                found[current]["parameters"][name] = {
                    "kind": unescape(row[1]),
                    "required": row[2],
                    "description": unescape(row[3]),
                }
                i += 1
            continue
        elif current is not None and line.startswith("| ") and not line.startswith("| Field"):
            row = cells(line)
            assert len(row) == 2, line
            found[current]["fields"][row[0]] = unescape(row[1])
        i += 1
    return found


def attribute_keys(text: str) -> list[str]:
    keys, inside = [], False
    for line in text.split("\n"):
        if line.startswith("## "):
            inside = line == "## Attributes"
        elif inside and line.startswith("### "):
            keys.append(unescape(line[4:]))
    return keys


def links(text: str) -> list[tuple[str, str]]:
    return [(unescape(t), u) for t, u in re.findall(r"\[((?:[^\]\\]|\\.)*)\]\(([^)\s]+)\)", text)]


def pages(files: dict[str, str]) -> dict[str, str]:
    """Each installed pairing's page, by the pairing's name, read from the index's links."""
    out = {}
    for text, target in links(files[INDEX]):
        if target.endswith(".md") and target != "generic.md":
            out[text] = target
    return out


def described(surface) -> dict[str, dict]:
    """`describe` for every installed pairing, as plain data (what `describe --json` prints)."""
    out = {}
    for entry in surface.registry.entries():
        got = encode(ops.describe(surface, entry.name))
        assert got["outcome"] == "result", got
        out[entry.name] = got["value"]
    return out


def expected(value: dict) -> dict[str, dict[str, bool]]:
    return {
        op["name"]: {p["name"]: p["required"] for p in op["parameters"]}
        for op in value["operations"]
    }


ATTACHMENT_REQUIRED = "declared required; checked by the base when the act lands, not before"
ATTACHMENT_OPTIONAL = "declared optional"


def marking(required: bool, kind: str) -> str:
    """The Required cell for a parameter `describe` returns: an attachment's requirement is the pairing's
    declaration, which the base checks; any other parameter is required by the layer or optional."""
    if kind == catalogue.ATTACHMENT:
        return ATTACHMENT_REQUIRED if required else ATTACHMENT_OPTIONAL
    return "required" if required else "optional"


def rendered(files: dict[str, str], name: str) -> dict[str, dict]:
    page = files[pages(files)[name]]
    both = {**operations_of(files["generic.md"])}
    own = operations_of(page)
    assert not set(both) & set(own), set(both) & set(own)
    both.update(own)
    return both


# ---- (a) coverage, both ways


def test_R6_the_installed_pairings_are_the_real_entries(gen, surface):
    names = {e.name for e in surface.registry.entries()}
    assert names == {"ant", "scat"}
    assert all(e.accepted for e in surface.registry.entries())


def test_R6_every_operation_and_parameter_describe_returns_is_rendered_and_nothing_else(
    gen, surface
):
    files = gen.render(surface)
    for name, value in described(surface).items():
        want = expected(value)
        got = rendered(files, name)
        assert set(got) == set(want), (name, set(want) ^ set(got))
        for op, params in want.items():
            have = got[op]["parameters"]
            assert set(have) == set(params), (name, op, set(params) ^ set(have))
            kinds = {
                p["name"]: p["kind"]
                for o in value["operations"]
                if o["name"] == op
                for p in o["parameters"]
            }
            for p, required in params.items():
                assert have[p]["required"] == marking(required, kinds[p]), (op, p)


def test_R6_the_pairings_own_operations_are_on_its_page_and_the_generic_ones_once(gen, surface):
    files = gen.render(surface)
    generic = operations_of(files["generic.md"])
    for name, value in described(surface).items():
        own = operations_of(files[pages(files)[name]])
        assert set(own) == {
            op["name"] for op in value["operations"] if op["source"][0] != "generic"
        }
        assert set(generic) == {
            op["name"] for op in value["operations"] if op["source"][0] == "generic"
        }


def test_R6_every_field_describe_returns_for_an_operation_is_rendered(gen, surface):
    files = gen.render(surface)
    for name, value in described(surface).items():
        got = rendered(files, name)
        for op in value["operations"]:
            fields = got[op["name"]]["fields"]
            assert fields["Description"] == op["description"], op["name"]
            assert fields["Returns"] == op["returns"], op["name"]
            assert fields["Changes state"] == ("yes" if op["changes_state"] else "no")
            for p in op["parameters"]:
                row = got[op["name"]]["parameters"][p["name"]]
                assert row["kind"] == p["kind"] and row["description"] == p["description"]


def test_R6_every_attribute_key_the_pairing_states_is_rendered(gen, surface):
    files = gen.render(surface)
    for name, value in described(surface).items():
        keys = attribute_keys(files[pages(files)[name]])
        stated = value["attributes"]
        assert keys == (list(stated) if isinstance(stated, dict) else []), name


# ---- (b) reproducible bytes


def _check_bytes(files: dict[str, str], *forbidden: str) -> None:
    for path, text in files.items():
        assert text.endswith("\n") and not text.endswith("\n\n"), path
        assert "\r" not in text, path
        for f in forbidden:
            assert f not in text, (path, f)


def test_R6_two_generations_in_one_process_give_the_same_bytes(gen, surface):
    first = gen.render(surface)
    again = gen.render(gen.surface_of(gen.default_installed()))
    assert first == again
    _check_bytes(first, str(ROOT), str(Path.home()))


def test_R6_generations_in_fresh_processes_give_the_same_bytes(gen, surface, tmp_path):
    want = gen.render(surface)
    for seed in ("1", "2"):
        out = tmp_path / f"seed-{seed}"
        env = {**os.environ, "PYTHONHASHSEED": seed}
        run = subprocess.run(
            [sys.executable, str(SCRIPT), "--out", str(out)],
            check=False,
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
        )
        assert run.returncode == 0, run.stderr
        got = {
            p.relative_to(out).as_posix(): p.read_bytes().decode()
            for p in out.rglob("*")
            if p.is_file()
        }
        assert got == want
        _check_bytes(got, str(ROOT), str(out), str(tmp_path), str(Path.home()))


# ---- (c) committed equals fresh


def test_R6_the_committed_reference_equals_a_fresh_generation(gen, surface):
    want = gen.render(surface)
    committed = {
        p.relative_to(REF).as_posix() for p in REF.rglob("*") if p.is_file() and p != SCRIPT
    }
    committed = {p for p in committed if "__pycache__" not in p}
    hint = f"the committed reference is stale: regenerate it with `{COMMAND}` and commit docs/reference/"
    assert committed == set(want), f"{hint} (files differ: {sorted(committed ^ set(want))})"
    for path, text in want.items():
        assert (REF / path).read_bytes() == text.encode(), f"{hint} ({path} differs)"


def test_R6_the_check_mode_passes_on_the_committed_reference(gen):
    assert gen.main(["--check"]) == 0


def test_R6_the_check_mode_fails_on_a_changed_copy_naming_the_command(
    gen, surface, tmp_path, capsys
):
    files = gen.render(surface)
    gen.write(files, tmp_path)
    page = tmp_path / pages(files)["ant"]
    page.write_bytes(page.read_bytes() + b" ")
    assert gen.main(["--check", "--out", str(tmp_path)]) == 1
    assert COMMAND in capsys.readouterr().out


# ---- (d) no instance, no binding


class Exploding:
    """A store or binding that fails the test on any access. The surface asks a store, once when it is
    made, whether it keeps pairing forms (`use_forms`): answered with none."""

    def __getattribute__(self, name):
        if name != "use_forms":
            raise AssertionError(f"the generator touched the store or the binding: `{name}`")


def test_R6_the_generator_needs_no_store_no_binding_and_no_session(gen, surface, monkeypatch):
    want = gen.render(surface)

    def no_session(*args, **kwargs):
        raise AssertionError("the generator opened a session")

    monkeypatch.setattr(session.Surface, "session", no_session)
    alone = gen.surface_of(gen.default_installed(), store=Exploding(), bindings=Exploding())
    assert gen.render(alone) == want


def test_R6_the_default_surface_has_no_store_to_open(gen, surface):
    with pytest.raises(Exception):  # noqa: B017 (any refusal to open will do)
        surface.store.settings("any")


# ---- (e) hostile text


HOSTILE = (
    "a | b `c` *d* _e_ <script>x</script> & &amp; [l](http://x) ![i](y) ~s~ $m$ \\ \\u{41}\n"
    "# head\r\n- item \x07 \x1b[31m \u202e\u2066 \u2028 \u2029 \x85 \ufeff é 名"
)


def test_R6_hostile_text_renders_escaped_and_reads_back_as_the_same_text(gen, monkeypatch):
    extra = catalogue.Spec(
        catalogue.GENERIC + "hostile",
        HOSTILE,
        (catalogue.Parameter("p|q\n`r`", "te|xt", True, HOSTILE),),
        HOSTILE,
        False,
        ("generic", "hostile"),
    )
    monkeypatch.setattr(catalogue, "GENERIC_SPECS", (*catalogue.GENERIC_SPECS, extra))
    from ant_entry.pairing import PAIRING

    installed = gen.describe_only(
        "ant", PAIRING, {HOSTILE: {"answer": HOSTILE, "cites": [[HOSTILE]]}}
    )
    files = gen.render(gen.surface_of([installed]))
    for path, text in files.items():
        assert not any(unicodedata.category(c) in ENCODED for c in text.replace("\n", "")), path
        assert "<script>" not in text, path
        if path != INDEX:  # the index's own prose names `<pairing>` in code spans
            assert "<" not in text.replace("\\<", ""), path
    got = operations_of(files["generic.md"])["surface.hostile"]
    assert got["fields"]["Description"] == HOSTILE
    assert got["fields"]["Returns"] == HOSTILE
    assert list(got["parameters"]) == ["p|q\n`r`"]
    row = got["parameters"]["p|q\n`r`"]
    assert row == {"kind": "te|xt", "required": "required", "description": HOSTILE}
    page = files[pages(files)["ant"]]
    assert attribute_keys(page) == [HOSTILE]
    assert gen.escape(HOSTILE) in page


@pytest.mark.parametrize("text", ["plain", "", "\\", "\\u{7}", "|", "\n", "\x00", "a\\|b"])
def test_R6_escape_reads_back(gen, text):
    assert unescape(gen.escape(text)) == text


# ---- (f) an operation added later


def test_R6_an_operation_added_to_the_catalogue_appears_in_the_next_generation(gen, monkeypatch):
    extra = catalogue.Spec(
        catalogue.GENERIC + "quux-extra",
        "An operation the catalogue gained.",
        (catalogue.Parameter("zork", "text", False, "a parameter of it"),),
        "something",
        False,
        ("generic", "quux-extra"),
    )
    monkeypatch.setattr(catalogue, "GENERIC_SPECS", (*catalogue.GENERIC_SPECS, extra))
    files = gen.render(gen.surface_of(gen.default_installed()))
    got = operations_of(files["generic.md"])
    assert "surface.quux-extra" in got
    assert got["surface.quux-extra"]["parameters"] == {
        "zork": {"kind": "text", "required": "optional", "description": "a parameter of it"}
    }


# ---- (g) links


def _assert_links_resolve(base: Path, files: dict[str, str]) -> None:
    for path, text in files.items():
        for _, target in links(text):
            if re.match(r"[a-z]+:", target) or target.startswith("#"):
                continue
            resolved = (base / path).parent / target.split("#")[0]
            assert resolved.is_file(), (path, target)


def test_R6_every_relative_link_resolves_and_the_index_links_each_pairing(gen, surface, tmp_path):
    files = gen.render(surface)
    gen.write(files, tmp_path)
    _assert_links_resolve(tmp_path, files)
    linked = pages(files)
    assert set(linked) == {e.name for e in surface.registry.entries()}
    for name, target in linked.items():
        assert files[target].split("\n")[0] == "# " + gen.escape(name)
    assert ("generic operations", "generic.md") in [(t.lower(), u) for t, u in links(files[INDEX])]


def test_R6_every_relative_link_in_the_committed_reference_resolves():
    files = {p.relative_to(REF).as_posix(): p.read_text() for p in REF.rglob("*.md") if p.is_file()}
    assert INDEX in files
    _assert_links_resolve(REF, files)


# ---- (h) required as the adapters mark it


def _cli_required(parser) -> dict[tuple[str, ...], set[str]]:
    """Per command, the options whose help the command line marks "(required)"."""
    out = {}

    def walk(p, path):
        subs = [a for a in p._actions if isinstance(a, argparse._SubParsersAction)]
        if not subs:
            out[path] = {
                a.option_strings[0][2:]
                for a in p._actions
                if a.option_strings and (a.help or "").endswith("(required)")
            }
            return
        for name, child in subs[0].choices.items():
            walk(child, (*path, name))

    walk(parser, ())
    return out


def test_R6_required_is_marked_exactly_where_the_adapters_mark_it(gen, surface):
    files = gen.render(surface)
    for entry in surface.registry.entries():
        specs = ops.describe(surface, entry.name).operations
        mcp = {t["name"]: set(t["inputSchema"].get("required", ())) for t in mcp_tools.tools(specs)}
        cli = _cli_required(cli_main.build_parser(cli_main.offer(surface, None, None, entry.name)))
        got = rendered(files, entry.name)
        for spec in specs:
            words = cli_main._words(spec.name)
            marked = {
                n
                for n, row in got[spec.name]["parameters"].items()
                if row["required"] == "required"
            }
            assert marked == mcp[spec.name] == cli[words], (entry.name, spec.name)
            for p in spec.parameters:
                row = got[spec.name]["parameters"][p.name]["required"]
                if p.kind == catalogue.ATTACHMENT:
                    assert row == (ATTACHMENT_REQUIRED if p.required else ATTACHMENT_OPTIONAL)


def test_R6_the_real_entries_declare_required_attachments_which_are_not_marked_required(
    gen, surface
):
    files = gen.render(surface)
    found = [
        (name, op, p)
        for name in ("ant", "scat")
        for op, rows in rendered(files, name).items()
        for p, row in rows["parameters"].items()
        if row["required"] == ATTACHMENT_REQUIRED
    ]
    assert found  # e.g. ANT's `ingest` confirmation


def test_R6_the_index_says_what_required_means(gen, surface):
    index = gen.render(surface)[INDEX]
    assert "nothing is refused before the base" not in index
    assert "surface:bad-arguments" in index
    assert ATTACHMENT_REQUIRED in index


# ---- (i) --check and --installed


def test_R6_the_check_mode_fails_on_a_stray_page(gen, surface, tmp_path, capsys):
    gen.write(gen.render(surface), tmp_path)
    (tmp_path / "stray.md").write_text("# stray\n")
    assert gen.main(["--check", "--out", str(tmp_path)]) == 1
    assert "stray.md" in capsys.readouterr().out


def test_R6_the_check_mode_fails_on_a_missing_page(gen, surface, tmp_path, capsys):
    files = gen.render(surface)
    gen.write(files, tmp_path)
    (tmp_path / pages(files)["scat"]).unlink()
    assert gen.main(["--check", "--out", str(tmp_path)]) == 1
    assert pages(files)["scat"] in capsys.readouterr().out


MODULE = """
from ant_entry.pairing import PAIRING


class Bundle:
    name = "tmpant"
    pairing = PAIRING
    operations = {}
    versions = {}
    readers = {}
    attributes = {"only key": {"answer": "from the temporary module"}}

    @staticmethod
    def judge(copy):
        return ()


X = Bundle()
NOT_A_BUNDLE = 42
"""


@pytest.fixture
def tmpmod(tmp_path, monkeypatch):
    home = tmp_path / "mods"
    home.mkdir()
    (home / "wb1_tmpmod.py").write_text(MODULE)
    monkeypatch.syspath_prepend(str(home))
    yield "wb1_tmpmod"
    sys.modules.pop("wb1_tmpmod", None)


def test_R6_installed_renders_the_pairings_it_names(gen, tmpmod, tmp_path):
    out = tmp_path / "out"
    assert gen.main(["--installed", f"{tmpmod}:X", "--out", str(out)]) == 0
    files = {p.name: p.read_text() for p in out.glob("*.md")}
    assert set(pages(files)) == {"tmpant"}
    page = files[pages(files)["tmpant"]]
    assert attribute_keys(page) == ["only key"]
    want = encode(ops.describe(gen.surface_of([sys.modules[tmpmod].X]), "tmpant"))["value"]
    assert set(rendered(files, "tmpant")) == {op["name"] for op in want["operations"]}


@pytest.mark.parametrize(
    "reference",
    ["wb1_no_such_module_anywhere:X", "{mod}:MISSING", "{mod}:NOT_A_BUNDLE", "{mod}"],
)
def test_R6_a_bad_installed_reference_is_one_clean_error(gen, tmpmod, tmp_path, capsys, reference):
    ref = reference.format(mod=tmpmod)
    assert gen.main(["--installed", ref, "--out", str(tmp_path / "out")]) == 2
    err = capsys.readouterr().err
    assert len(err.strip().splitlines()) == 1, err
    assert "Traceback" not in err and ref.split(":")[0] in err
    assert not (tmp_path / "out").exists()


def test_R6_describes_order_of_operations_is_kept(gen, surface):
    files = gen.render(surface)
    for name, value in described(surface).items():
        own = [op["name"] for op in value["operations"] if op["source"][0] != "generic"]
        common = [op["name"] for op in value["operations"] if op["source"][0] == "generic"]
        assert list(operations_of(files[pages(files)[name]])) == own
        assert list(operations_of(files["generic.md"])) == common


# ---- (j) attribute values in lists


MARKERS = ["- x", "1. y", "2) w", "+ z", "* s", "---", "# h", "> q", "= e", " sp ", "\tlead"]


def _attribute_lines(page: str, key: str) -> list[str]:
    lines, inside = [], False
    for line in page.split("\n"):
        if line.startswith("### "):
            inside = unescape(line[4:]) == key
        elif line.startswith("## "):
            inside = False
        elif inside and line.strip():
            lines.append(line)
    return lines


def test_R6_attribute_values_are_inert_distinct_and_keep_their_spaces(gen):
    from ant_entry.pairing import PAIRING

    stated = {
        "k": {
            "answer": "- x",
            "cites": [["a, b", "c"], ["a", "b", "c"], ['say "hi", then', " pad "]],
            "list": MARKERS,
        }
    }
    files = gen.render(gen.surface_of([gen.describe_only("ant", PAIRING, stated)]))
    lines = _attribute_lines(files[pages(files)["ant"]], "k")
    answer = next(line for line in lines if line.startswith("- answer: "))
    assert unescape(answer[len("- answer: ") :]) == "- x"
    items = [line[len("  - ") :] for line in lines if line.startswith("  - ")]
    cites = [decode_quoted(item) for item in items if item.startswith('"')]
    assert cites == [["a, b", "c"], ["a", "b", "c"], ['say "hi", then', " pad "]]
    plain = [item for item in items if not item.startswith('"')]
    assert [unescape(item) for item in plain] == MARKERS
    for item in plain:
        assert not re.match(r"[-+*>#=]|\d+[.)]|\s", item), item


def decode_quoted(item: str) -> list[str]:
    """A citation rendered as quoted items, back to its items."""
    return [decode(m) for m in re.findall(r'"([^"]*)"', shown_text(item))]
