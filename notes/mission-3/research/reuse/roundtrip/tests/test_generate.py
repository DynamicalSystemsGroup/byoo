"""The generation step: the gogoproto options stripped, and the committed bindings equal to a fresh run (D-3)."""

import re

import pytest
from bindings import generate
from node import definitions

SAMPLE = """syntax = "proto3";
import "gogoproto/gogo.proto";  // https://github.com/cosmos/gogoproto
option (gogoproto.equal_all) = true;
message M {
  option (gogoproto.equal) = true;
  // repeated X old = 9 [(gogoproto.nullable)=false];
  repeated X xs = 1 [(gogoproto.nullable) = false, (gogoproto.jsontag) = "xs,omitempty"];
  repeated X ys = 2 [
    (gogoproto.nullable) = false,
    deprecated = true
  ];
  string url = 3;  // "a // b"
}
enum E { A = 0 [(gogoproto.enumvalue_customname) = "Aa"]; }
"""


def _fields(text):
    return re.findall(r"(\w+)\s*=\s*(\d+)", text)


def test_the_strip_removes_every_gogoproto_option_and_the_import():
    out = generate.strip_gogoproto(SAMPLE)
    assert "gogoproto" not in out
    assert "repeated X xs = 1;" in out
    assert re.search(r"repeated X ys = 2 \[\s*deprecated = true\s*\];", out)
    assert "enum E { A = 0; }" in out
    assert 'syntax = "proto3";' in out


def test_the_strip_keeps_every_field_and_value():
    assert _fields(generate.strip_gogoproto(SAMPLE)) == [
        ("xs", "1"),
        ("ys", "2"),
        ("url", "3"),
        ("A", "0"),
    ]


def test_an_option_the_strip_cannot_read_stops_it():
    with pytest.raises(ValueError):
        generate.strip_gogoproto("message M { X x = 1 [(gogoproto.nullable)]; }")


def _fetched():
    root = definitions.cache_folder()
    return all((root / p.removeprefix("proto/")).is_file() for p in definitions.FILES)


def test_the_tag_s_definitions_lose_only_their_gogoproto_options():
    if not _fetched():
        pytest.skip("the definitions are not fetched: run node/definitions.py (run.sh does) first")
    root = definitions.cache_folder()
    for path in definitions.FILES:
        text = (root / path.removeprefix("proto/")).read_text()
        out = generate.strip_gogoproto(text)
        assert "gogoproto" not in out
        assert _fields(out) == _fields(generate.strip_comments(text)), path


def test_the_committed_bindings_are_a_fresh_generation(tmp_path):
    pytest.importorskip("grpc_tools", reason="run with the pinned grpcio-tools (run.sh does)")
    if not _fetched():
        pytest.skip("the definitions are not fetched: run node/definitions.py (run.sh does) first")
    fresh = generate.generate(definitions.cache_folder(), tmp_path)
    committed = sorted(p.relative_to(generate.HERE) for p in generate.HERE.rglob("*_pb2*.py"))
    assert sorted(p.relative_to(tmp_path) for p in fresh) == committed
    for rel in committed:
        assert (tmp_path / rel).read_bytes() == (generate.HERE / rel).read_bytes(), rel
