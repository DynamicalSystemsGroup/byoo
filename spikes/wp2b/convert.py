"""WP2b-U1: throwaway converter between SCAT pages and a deterministic Turtle store.

Spike code, written to measure honestly. It is not product code and may be thrown away.

Direction one, pages to store: `scat_tools.vault.read_vault` reads the pages (read-only); a graph is built in a
fixed order (pages sorted by path, fields by their order on the page) and written with rdflib's Turtle
serializer, as ant-rdf's writer does (`ant_rdf.serialize.write_turtle`).

Direction two, store to pages: the frontmatter of each page is written from the store alone, in one canonical
form (key order kept, strings double-quoted, lists one entry per line); the body is taken from the original page
(the structure-only main case of WP2b, decision OD2), checked against the digest the store holds.

What the store holds (structure only):
  - per page: path, name, the frontmatter as typed values in page order (scalars, lists, maps, nulls), the
    body links in order, and the SHA-256 of the body (the body itself is NOT held);
  - per vault: `scat.toml` as text;
  - X_P: the `status` of a page is a process fact (`px:StatusFact`, one per page), and the page's `status`
    field is a reference to it; further process records (a signature, a waiver, any n-ary record) are
    `ProcessRecord`s written as `px:` records with one named node each.
  - pages whose frontmatter cannot be read are listed (`pg:UnreadablePage`, with a digest) and copied
    byte for byte on write-back; nothing is silently dropped, and `Report` lists what is not mapped.

Run (no change to pyproject or the lock; scat-tools and rdflib come with the run):
    uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/convert.py --help
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote

import yaml
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD
from scat_tools.vault import Page, Vault, read_vault

PG = Namespace("https://w3id.org/byoo/spike/pages#")
PX = Namespace("https://w3id.org/byoo/spike/process#")
STATUS_KEY = "status"


# --------------------------------------------------------------------------- records and report


@dataclass(frozen=True)
class Ref:
    """A reference inside a process record: to a page (by vault-relative path) or to an IRI."""

    page: str | None = None
    iri: str | None = None


@dataclass(frozen=True)
class ProcessRecord:
    """An n-ary process record (X_P): a kind, a name, and named fields.

    A field value is a scalar (str, int, float, bool, date, datetime), a `Ref`, or a list of those
    (several values of one field, held as an unordered set).
    """

    kind: str  # e.g. "Signature", "Waiver"
    name: str  # the record's name, unique in the store
    fields: dict[str, Any]


@dataclass
class Report:
    """What the conversion did and did not map; nothing is skipped without a line here."""

    pages_in: int = 0
    pages_mapped: int = 0
    unreadable: list[tuple[str, str]] = field(
        default_factory=list
    )  # (path, reason): copied as bytes
    non_page_md: list[str] = field(default_factory=list)  # .md files that are not pages
    unmapped_files: list[str] = field(default_factory=list)  # other files in the vault, not held
    status_facts: int = 0
    records: int = 0
    warnings: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------- IRIs


def default_base(root: str | Path) -> str:
    return f"urn:scat:{Path(root).resolve().name}:"


def _seg(text: str) -> str:
    return quote(text, safe="")


def page_iri(base: str, path: str) -> URIRef:
    stem = path.removesuffix(".md")
    return URIRef(f"{base}page/{quote(stem, safe='/')}")


def _status_iri(base: str, path: str) -> URIRef:
    return URIRef(f"{base}rec/status/{quote(path.removesuffix('.md'), safe='/')}")


def _record_iri(base: str, rec: ProcessRecord) -> URIRef:
    return URIRef(f"{base}rec/{_seg(rec.kind)}/{_seg(rec.name)}")


# --------------------------------------------------------------------------- values: pages to graph


def _sha(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def _scalar_literal(v: Any) -> Literal | None:
    if isinstance(v, bool):
        return Literal(v, datatype=XSD.boolean)
    if isinstance(v, int):
        return Literal(v, datatype=XSD.integer)
    if isinstance(v, float):
        return Literal(v, datatype=XSD.double)
    if isinstance(v, datetime):
        return Literal(v.isoformat(), datatype=XSD.dateTime)
    if isinstance(v, date):
        return Literal(v.isoformat(), datatype=XSD.date)
    if isinstance(v, str):
        return Literal(v)
    return None


def _add_value(g: Graph, node: URIRef, v: Any) -> None:
    """Hold one YAML value on `node`: a typed literal, a null marker, a list or a map."""
    if v is None:
        g.add((node, PG.kind, Literal("null")))
    elif isinstance(v, list):
        g.add((node, PG.kind, Literal("list")))
        for i, item in enumerate(v):
            child = URIRef(f"{node}/{i}")
            g.add((node, PG.item, child))
            g.add((child, PG["index"], Literal(i)))
            _add_value(g, child, item)
    elif isinstance(v, dict):
        g.add((node, PG.kind, Literal("map")))
        for i, (k, item) in enumerate(v.items()):
            child = URIRef(f"{node}/{_seg(str(k))}")
            g.add((node, PG.entry, child))
            g.add((child, PG.order, Literal(i)))
            lit = _scalar_literal(k)
            g.add((child, PG.key, lit if lit is not None else Literal(repr(k))))
            _add_value(g, child, item)
    else:
        lit = _scalar_literal(v)
        if lit is None:  # a YAML type the spike does not map: kept as its repr, flagged by kind
            g.add((node, PG.kind, Literal("other")))
            g.add((node, PG.value, Literal(repr(v))))
        else:
            g.add((node, PG.value, lit))


def _bind(g: Graph) -> None:
    g.bind("pg", PG)
    g.bind("px", PX)
    g.bind("xsd", XSD)


def _record_triples(
    g: Graph, base: str, rec: ProcessRecord, page_by_path: dict[str, URIRef]
) -> None:
    s = _record_iri(base, rec)
    g.add((s, RDF.type, PX[rec.kind]))
    for key in sorted(rec.fields):
        vals = rec.fields[key]
        for v in vals if isinstance(vals, list) else [vals]:
            if isinstance(v, Ref):
                if v.page is not None:
                    if v.page not in page_by_path:
                        raise KeyError(f"record {rec.name}: no page {v.page!r} in the vault")
                    obj: Any = page_by_path[v.page]
                else:
                    obj = URIRef(v.iri or "")
            else:
                obj = _scalar_literal(v)
                if obj is None:
                    raise TypeError(f"record {rec.name}: field {key}: unsupported value {v!r}")
            g.add((s, PX[key], obj))


def pages_to_graph(
    vault: Vault | str | Path,
    base: str | None = None,
    records: Iterable[ProcessRecord] = (),
) -> tuple[Graph, Report]:
    """The store of a vault: its pages' structure, its status facts (X_P) and any further records."""
    if not isinstance(vault, Vault):
        vault = read_vault(vault)
    base = base or default_base(vault.root)
    g = Graph()
    _bind(g)
    rep = Report(pages_in=len(vault.pages))

    vnode = URIRef(f"{base}vault")
    g.add((vnode, RDF.type, PG.Vault))
    cfg = vault.root / "scat.toml"
    if cfg.is_file():
        g.add((vnode, PG.configText, Literal(cfg.read_bytes().decode("utf-8", errors="replace"))))
    for rel in vault.non_pages:
        g.add((vnode, PG.nonPage, Literal(rel)))
        rep.non_page_md.append(rel)

    page_by_path: dict[str, URIRef] = {}
    for p in sorted(vault.pages, key=lambda p: p.path):
        s = page_iri(base, p.path)
        page_by_path[p.path] = s
        g.add((s, PG.inVault, vnode))
        g.add((s, PG.path, Literal(p.path)))
        g.add((s, PG.name, Literal(p.name)))
        if p.frontmatter_error is not None:
            g.add((s, RDF.type, PG.UnreadablePage))
            g.add((s, PG.reason, Literal(p.frontmatter_error.reason)))
            g.add((s, PG.rawSha256, Literal(_sha((vault.root / p.path).read_bytes()))))
            rep.unreadable.append((p.path, p.frontmatter_error.reason))
            continue
        g.add((s, RDF.type, PG.Page))
        g.add((s, PG.bodySha256, Literal(_sha(p.body))))
        for i, (k, v) in enumerate(p.fields.items()):
            f = URIRef(f"{s}#f/{_seg(str(k))}")
            g.add((s, PG.field, f))
            g.add((f, PG.order, Literal(i)))
            lit = _scalar_literal(k)
            g.add((f, PG.key, lit if lit is not None else Literal(repr(k))))
            if k == STATUS_KEY and isinstance(v, str):
                rec = _status_iri(base, p.path)
                g.add((f, PG.kind, Literal("record")))
                g.add((f, PG.record, rec))
                g.add((rec, RDF.type, PX.StatusFact))
                g.add((rec, PX.subject, s))
                g.add((rec, PX.status, Literal(v)))
                g.add((rec, PX.seq, Literal(1)))
                rep.status_facts += 1
            else:
                _add_value(g, f, v)
        for i, link in enumerate(p.body_links):
            ln = URIRef(f"{s}#l/{i}")
            g.add((s, PG.link, ln))
            g.add((ln, PG["index"], Literal(i)))
            g.add((ln, PG.target, Literal(link.target)))
            g.add((ln, PG.line, Literal(link.line)))
            g.add((ln, PG.column, Literal(link.column)))
        rep.pages_mapped += 1

    for rec in sorted(records, key=lambda r: (r.kind, r.name)):
        _record_triples(g, base, rec, page_by_path)
        rep.records += 1

    seen = {p.path for p in vault.pages} | set(vault.non_pages)
    for dirpath, dirnames, filenames in os.walk(vault.root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for fn in sorted(filenames):
            rel = Path(dirpath, fn).relative_to(vault.root).as_posix()
            if rel not in seen and rel != "scat.toml":
                rep.unmapped_files.append(rel)
    rep.unmapped_files.sort()
    return g, rep


# --------------------------------------------------------------------------- Turtle


def graph_to_turtle(g: Graph) -> bytes:
    """Deterministic Turtle: rdflib's serializer, UTF-8 (as ant-rdf's `write_turtle`)."""
    return g.serialize(format="turtle", encoding="utf-8")


def turtle_to_graph(data: bytes | str) -> Graph:
    g = Graph()
    _bind(g)
    g.parse(data=data, format="turtle")
    return g


# --------------------------------------------------------------------------- values: graph to pages


def _one(g: Graph, s: Any, p: URIRef) -> Any:
    objs = list(g.objects(s, p))
    if len(objs) != 1:
        raise ValueError(f"{s}: expected one {p}, found {len(objs)}")
    return objs[0]


def _read_value(g: Graph, node: Any) -> Any:
    kinds = list(g.objects(node, PG.kind))
    kind = str(kinds[0]) if kinds else None
    if kind == "null":
        return None
    if kind == "list":
        items = sorted(g.objects(node, PG.item), key=lambda c: int(_one(g, c, PG["index"])))
        return [_read_value(g, c) for c in items]
    if kind == "map":
        out = {}
        for c in sorted(g.objects(node, PG.entry), key=lambda c: int(_one(g, c, PG.order))):
            out[_read_value(g, _one(g, c, PG.key))] = _read_value(g, c)
        return out
    if kind == "record":
        raise ValueError("a record reference is read by the page reader, not as a value")
    val = _one(g, node, PG.value) if (node, PG.value, None) in g else node
    if isinstance(val, Literal):
        if val.datatype == XSD.dateTime:
            return datetime.fromisoformat(str(val))
        if val.datatype == XSD.date:
            return date.fromisoformat(str(val))
        return val.toPython()
    return val


def read_fields(g: Graph, page: Any) -> dict[Any, Any]:
    """The frontmatter of a page as the store holds it, in page order (status read from its X_P fact)."""
    out: dict[Any, Any] = {}
    fnodes = sorted(g.objects(page, PG.field), key=lambda f: int(_one(g, f, PG.order)))
    for f in fnodes:
        key = _read_value(g, _one(g, f, PG.key))
        if (f, PG.kind, Literal("record")) in g:
            out[key] = str(_one(g, _one(g, f, PG.record), PX.status))
        else:
            out[key] = _read_value(g, f)
    return out


# --------------------------------------------------------------------------- canonical YAML writer

_PLAIN_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")
_PLAIN_VALUE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_ ./()-]*$")
_YAML_WORDS = {"true", "false", "yes", "no", "on", "off", "null", "y", "n", "~"}


def _yaml_scalar(v: Any) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if math.isnan(v):
            return ".nan"
        if math.isinf(v):
            return ".inf" if v > 0 else "-.inf"
        return repr(v)
    if isinstance(v, datetime | date):
        return v.isoformat()
    return _yaml_string(str(v))


def _yaml_string(s: str) -> str:
    """Plain when YAML reads the plain form back as the same string, else double-quoted."""
    if _PLAIN_VALUE.match(s) and not s.endswith(" "):
        try:
            if yaml.safe_load(f"k: {s}") == {"k": s}:
                return s
        except yaml.YAMLError:
            pass
    return json.dumps(s, ensure_ascii=False)


def _yaml_key(k: Any) -> str:
    if isinstance(k, str):
        if _PLAIN_KEY.match(k) and k.lower() not in _YAML_WORDS:
            return k
        return json.dumps(k, ensure_ascii=False)
    return _yaml_scalar(k)


def _is_container(v: Any) -> bool:
    return isinstance(v, list | dict) and len(v) > 0


def _emit_map(d: dict, ind: int) -> list[str]:
    pad, out = " " * ind, []
    for k, v in d.items():
        ks = _yaml_key(k)
        if isinstance(v, list) and not v:
            out.append(f"{pad}{ks}: []")
        elif isinstance(v, dict) and not v:
            out.append(f"{pad}{ks}: {{}}")
        elif isinstance(v, list):
            out.append(f"{pad}{ks}:")
            out.extend(_emit_list(v, ind + 2))
        elif isinstance(v, dict):
            out.append(f"{pad}{ks}:")
            out.extend(_emit_map(v, ind + 2))
        else:
            out.append(f"{pad}{ks}: {_yaml_scalar(v)}")
    return out


def _emit_list(items: list, ind: int) -> list[str]:
    pad, out = " " * ind, []
    for v in items:
        if isinstance(v, list) and not v:
            out.append(f"{pad}- []")
        elif isinstance(v, dict) and not v:
            out.append(f"{pad}- {{}}")
        elif _is_container(v):
            inner = _emit_list(v, ind + 2) if isinstance(v, list) else _emit_map(v, ind + 2)
            out.append(f"{pad}- {inner[0][ind + 2 :]}")
            out.extend(inner[1:])
        else:
            out.append(f"{pad}- {_yaml_scalar(v)}")
    return out


def frontmatter_text(fields: dict[Any, Any]) -> str:
    """The canonical frontmatter lines (without the `---` fences), each ending in a line feed."""
    return "".join(line + "\n" for line in _emit_map(fields, 0))


def page_text(fields: dict[Any, Any], body: str) -> str:
    return "---\n" + frontmatter_text(fields) + "---\n" + body


# --------------------------------------------------------------------------- store to pages


def graph_to_records(g: Graph) -> list[ProcessRecord]:
    """The non-status process records of the store, read back (page refs come back as IRIs)."""
    out = []
    for s in sorted(g.subjects(RDF.type, None), key=str):
        for t in g.objects(s, RDF.type):
            if not str(t).startswith(str(PX)) or t == PX.StatusFact:
                continue
            fields: dict[str, Any] = {}
            for p, o in sorted(g.predicate_objects(s), key=lambda po: (str(po[0]), str(po[1]))):
                if p == RDF.type:
                    continue
                v = Ref(iri=str(o)) if isinstance(o, URIRef) else _read_value(g, o)
                key = str(p).removeprefix(str(PX))
                if key in fields:
                    fields[key] = [
                        *(fields[key] if isinstance(fields[key], list) else [fields[key]]),
                        v,
                    ]
                else:
                    fields[key] = v
            out.append(
                ProcessRecord(
                    str(t).removeprefix(str(PX)), unquote(str(s).rsplit("/", 1)[-1]), fields
                )
            )
    return out


def graph_to_page_texts(
    g: Graph, source: Vault | str | Path, report: Report | None = None
) -> dict[str, bytes]:
    """Every page of the store as file bytes: structure from the store, the body from the source page.

    A page whose source body no longer matches the digest in the store is still written, with a warning.
    """
    if not isinstance(source, Vault):
        source = read_vault(source)
    rep = report or Report()
    by_path: dict[str, Page] = {p.path: p for p in source.pages}
    out: dict[str, bytes] = {}
    pages = sorted(g.subjects(PG.path, None), key=lambda s: str(_one(g, s, PG.path)))
    for s in pages:
        path = str(_one(g, s, PG.path))
        if (s, RDF.type, PG.UnreadablePage) in g:
            raw = (source.root / path).read_bytes()
            if _sha(raw) != str(_one(g, s, PG.rawSha256)):
                rep.warnings.append(f"{path}: unreadable page changed since conversion")
            out[path] = raw
            continue
        src = by_path.get(path)
        if src is None or src.frontmatter_error is not None:
            rep.warnings.append(
                f"{path}: no readable source page to take the body from; body empty"
            )
            body = ""
        else:
            body = src.body
            if _sha(body) != str(_one(g, s, PG.bodySha256)):
                rep.warnings.append(f"{path}: body differs from the digest in the store")
        fields = read_fields(g, s)
        text = page_text(fields, body)
        try:
            back = yaml.safe_load(frontmatter_text(fields))
        except yaml.YAMLError as e:
            back = f"unparseable: {e}"
        if back != fields:
            rep.warnings.append(
                f"{path}: written frontmatter does not read back as the stored fields"
            )
        out[path] = text.encode("utf-8")
    return out


def write_pages(
    texts: dict[str, bytes], outdir: str | Path, config_from: Graph | None = None
) -> None:
    outdir = Path(outdir)
    for path, data in texts.items():
        dest = outdir / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    if config_from is not None:
        for _, _, cfg in sorted(config_from.triples((None, PG.configText, None))):
            (outdir / "scat.toml").write_bytes(str(cfg).encode("utf-8"))


def turtle_to_pages(
    data: bytes | str, source: Vault | str | Path, outdir: str | Path
) -> tuple[Graph, Report]:
    """Write a store's pages (and `scat.toml`) to `outdir`; bodies come from `source`."""
    g = turtle_to_graph(data)
    rep = report_from_graph(g)
    texts = graph_to_page_texts(g, source, rep)
    write_pages(texts, outdir, g)
    rep.pages_mapped = len(texts)
    return g, rep


def report_from_graph(g: Graph) -> Report:
    """The counters a store itself states (pages, unreadable pages, status facts, further records)."""
    rep = Report()
    rep.pages_in = len(set(g.subjects(PG.path, None)))
    rep.unreadable = sorted(
        (str(_one(g, s, PG.path)), str(_one(g, s, PG.reason)))
        for s in g.subjects(RDF.type, PG.UnreadablePage)
    )
    rep.status_facts = len(set(g.subjects(RDF.type, PX.StatusFact)))
    rep.records = len(graph_to_records(g))
    rep.non_page_md = sorted(str(o) for o in g.objects(None, PG.nonPage))
    return rep


def _frontmatter_lines(raw: bytes) -> list[bytes]:
    lines = raw.split(b"\n")
    if not lines or lines[0] != b"---":
        return []
    for i in range(1, len(lines)):
        if lines[i] == b"---":
            return lines[1:i]
    return []


def frontmatter_diff(source: Path, written: Path, paths: Iterable[str]) -> tuple[int, int, int]:
    """(pages compared, pages whose frontmatter bytes differ, frontmatter lines that differ)."""
    import difflib

    pages = changed = lines = 0
    for path in paths:
        a, b = (source / path).read_bytes(), (written / path).read_bytes()
        fa, fb = _frontmatter_lines(a), _frontmatter_lines(b)
        pages += 1
        if fa != fb:
            changed += 1
            lines += sum(
                1
                for d in difflib.ndiff(
                    [x.decode("utf-8", "replace") for x in fa],
                    [x.decode("utf-8", "replace") for x in fb],
                )
                if d[0] == "-"
            )
    return pages, changed, lines


LOSS_NOTICE = (
    "NOTICE canonical-form conversion (structure-only store): the author's quoting style of "
    "title and description is not preserved (written plain where YAML allows); "
    "the narratives' tables are not parsed (only body links are held); "
    "bodies are not held (taken from the source pages, checked by digest); "
    "comments, CRLF and BOM are normalised."
)


def _print_diff_summary(source: Path, written: Path, paths: Iterable[str]) -> None:
    n, changed, lines = frontmatter_diff(source, written, paths)
    print(
        f"changed vs source: {changed} of {n} pages have frontmatter bytes that differ "
        f"({lines} source lines changed)"
    )


# --------------------------------------------------------------------------- records file


def load_records(path: str | Path) -> list[ProcessRecord]:
    """Records from JSON: {"records": [{"kind", "name", "fields": {k: v | {"page": p} | {"iri": i}}}]}.

    A value `{"date": "2026-12-31"}` is a date and `{"datetime": "..."}` a datetime.
    """

    def conv(v: Any) -> Any:
        if isinstance(v, dict):
            if "page" in v:
                return Ref(page=v["page"])
            if "iri" in v:
                return Ref(iri=v["iri"])
            if "date" in v:
                return date.fromisoformat(v["date"])
            if "datetime" in v:
                return datetime.fromisoformat(v["datetime"])
            raise ValueError(f"unknown value form {v!r}")
        if isinstance(v, list):
            return [conv(x) for x in v]
        return v

    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        ProcessRecord(r["kind"], r["name"], {k: conv(v) for k, v in r["fields"].items()})
        for r in data["records"]
    ]


# --------------------------------------------------------------------------- command line


def _print_report(rep: Report) -> None:
    print(LOSS_NOTICE)
    print(f"pages read: {rep.pages_in}; mapped: {rep.pages_mapped}")
    print(f"status facts (X_P): {rep.status_facts}; further process records: {rep.records}")
    print(f"unreadable pages (copied as bytes): {len(rep.unreadable)}")
    for path, why in rep.unreadable:
        print(f"  {path}: {why}")
    print(f"md files that are not pages (listed, not held): {len(rep.non_page_md)}")
    print(f"other files not held: {len(rep.unmapped_files)}")
    for f in rep.unmapped_files:
        print(f"  {f}")
    for w in rep.warnings:
        print(f"WARNING {w}")


def cmd_to_ttl(a: argparse.Namespace) -> int:
    recs = load_records(a.records) if a.records else []
    g, rep = pages_to_graph(a.vault, a.base, recs)
    data = graph_to_turtle(g)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_bytes(data)
    print(f"wrote {a.out}: {len(g)} triples, {len(data)} bytes, sha256 {_sha(data)[:16]}")
    _print_report(rep)
    return 0


def cmd_from_ttl(a: argparse.Namespace) -> int:
    g, rep = turtle_to_pages(Path(a.ttl).read_bytes(), a.source, a.outdir)
    print(f"wrote {rep.pages_mapped} pages to {a.outdir}")
    _print_report(rep)
    src = read_vault(a.source)
    _print_diff_summary(
        src.root,
        Path(a.outdir),
        [q.path for q in src.pages if q.path in set(map(str, g.objects(None, PG.path)))],
    )
    return 1 if rep.warnings else 0


def cmd_roundtrip(a: argparse.Namespace) -> int:
    """Pages to store to pages, then read the written pages back through read_vault (not a measurement)."""
    out = Path(a.outdir)
    recs = load_records(a.records) if a.records else []
    g, rep1 = pages_to_graph(a.vault, a.base, recs)
    data = graph_to_turtle(g)
    ttl = out / "store.ttl"
    out.mkdir(parents=True, exist_ok=True)
    ttl.write_bytes(data)
    g2, rep2 = turtle_to_pages(data, a.vault, out / "pages")
    back = read_vault(out / "pages")
    print(f"store: {ttl} ({len(g)} triples, {len(data)} bytes, parses to {len(g2)} triples)")
    print(f"pages out: {rep2.pages_mapped}; read back through read_vault: {len(back.pages)}")
    bad = [p.path for p in back.pages if p.frontmatter_error is not None]
    print(f"written pages with unreadable frontmatter: {len(bad)}")
    _print_report(rep1)
    _print_diff_summary(Path(a.vault), out / "pages", [p.path for p in back.pages])
    for w in rep2.warnings:
        print(f"WARNING {w}")
    ok = not bad and len(back.pages) == rep1.pages_in and not rep2.warnings
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("to-ttl", help="pages of a vault to a Turtle store")
    p.add_argument("vault")
    p.add_argument("out")
    p.add_argument("--base", help="IRI prefix (default urn:scat:<vault dir>:)")
    p.add_argument("--records", help="JSON file of further process records")
    p.set_defaults(fn=cmd_to_ttl)
    p = sub.add_parser("from-ttl", help="a Turtle store to pages (bodies from the source vault)")
    p.add_argument("ttl")
    p.add_argument("source")
    p.add_argument("outdir")
    p.set_defaults(fn=cmd_from_ttl)
    p = sub.add_parser("roundtrip", help="pages to store to pages, into OUTDIR")
    p.add_argument("vault")
    p.add_argument("outdir")
    p.add_argument("--base")
    p.add_argument("--records")
    p.set_defaults(fn=cmd_roundtrip)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
