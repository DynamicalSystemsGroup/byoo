"""The Markdown product: the same facts as the Turtle, for a person to read.

A generic writer: every name it shows (record ids, field names, tiers, actions, roles, attachment names)
is read from the reading, so from the records, the trajectory and the declarations behind them, and none
is written here. Every name and value is shown as JSON, with Markdown's structural characters escaped, so a
backtick, an angle bracket or a line break in a name cannot change the document's structure. Values are shown exactly as the records hold them: a status is a field like any
other and is shown as it is, never as more final than it is, and a record holding no status is shown with
none. The sections:

- the head: the instance, the state version, the digest, the pairing and its versions, the stage, and how
  many of the state's records are in the product;
- the records, by id, each with its fields by name, and a record the deliverable presents as not current
  marked so, with its reason;
- the findings, by tier in the declared order, a waived one marked with its waiver;
- the landings in trajectory order (admissions among them, under their own action names), each with its
  action, actor, role, time, decider, the names of what landed with it, and each process record that
  landed with it: its name, whether it attests and over what, and its content.
"""

from __future__ import annotations

import json
import re
from typing import Any

from byoo.step import ProcessRecord
from byoo_surface.export.reading import Reading, loose, tied
from byoo_surface.layer.refusals import data

FORM = "text/markdown"
NAME = "product.md"
_STRUCTURAL = frozenset("`<>[]()!\x85\u2028\u2029")
"""Characters escaped inside JSON strings beyond JSON's own: a backtick, angle brackets, the brackets and
the mark that make a hyperlink or an image, and the line breaks JSON leaves raw."""
_PLAIN = re.compile(r"[A-Za-z0-9_.:/@ -]+")


def _escaped(text: str) -> str:
    """`text`, a JSON document, with each `_STRUCTURAL` character inside a string written as a JSON escape;
    JSON's own brackets, outside strings, are left as they are."""
    out = []
    inside = escaping = False
    for ch in text:
        if inside and not escaping and ch in _STRUCTURAL:
            out.append(f"\\u{ord(ch):04x}")
            continue
        out.append(ch)
        if escaping:
            escaping = False
        elif inside and ch == "\\":
            escaping = True
        elif ch == '"':
            inside = not inside
    return "".join(out)


def shown(value: Any) -> str:
    """`value` as one line of JSON, keys sorted, non-ASCII kept, and the characters Markdown or HTML would
    read as structure written as JSON escapes (`_escaped`), so the line still decodes to the value and no
    name can open a code span, a tag, a link, an image or a new line."""
    return _escaped(json.dumps(data(value), sort_keys=True, ensure_ascii=False))


def _name(name: str) -> str:
    return name if _PLAIN.fullmatch(name) else shown(name)


def _attached(r: ProcessRecord) -> list[str]:
    head = f"- {shown(r.name)}"
    if r.attests:
        head += f", attesting over {shown(r.over)}"
    lines = [f"{head}: {shown(r.content)}"]
    if r.guidance_version is not None:
        lines.append(f"  - guidance version: {shown(r.guidance_version)}")
    return lines


def render(reading: Reading) -> bytes:
    """The Markdown product of `reading`, as UTF-8 bytes."""
    out = [
        f"# Product of instance {shown(reading.instance)}",
        "",
        f"- state version: `{reading.version}`",
        f"- digest: `{reading.digest}`",
        f"- pairing: {shown(reading.entry)}",
        f"- made under: {shown(dict(reading.made_under))}",
        f"- current pairing version: {shown(dict(reading.current))}",
        f"- stage: {shown(reading.stage)}",
        f"- records in the product: {len(reading.records)} of {reading.held} in the state",
        "",
        "## Records",
    ]
    for rid in sorted(reading.records):
        out += ["", f"#### {shown(rid)}", ""]
        if rid in reading.not_current:
            out += [f"> not current: {shown(reading.not_current[rid])}", ""]
        fields = reading.records[rid]
        out += [f"- {_name(f)}: {shown(fields[f])}" for f in sorted(fields)]
    out += ["", "## Findings"]
    tier = None
    for got in reading.findings:
        f = got.finding
        if f.tier != tier:
            tier = f.tier
            out += ["", f"### Tier {shown(tier)}", ""]
        line = f"- {shown(f.id)} on {shown(f.record)} ({shown(f.sense)}): {shown(f.message)}"
        if got.waived:
            line += f"; waived by {shown(got.waiver)}"
        out.append(line)
    out += ["", "## Landings"]
    for n, (entry, records) in enumerate(tied(reading), start=1):
        out += [
            "",
            f"### {n}. {shown(entry.action)}",
            "",
            f"- actor: {shown(entry.actor)}",
            f"- role: {shown(entry.role)}",
            f"- time: {shown(entry.at)}",
        ]
        if entry.decider is not None:
            out.append(f"- decider: {shown(entry.decider)}")
        out.append(f"- landed with it: {shown(list(entry.attachments))}")
        out.append(f"- findings of the state it made: {len(entry.findings)}")
        for r in records:
            out += _attached(r)
    rest = loose(reading)
    if rest:
        out += ["", "## Process records tied to no landing", ""]
        for r in rest:
            out += _attached(r)
            out.append(f"  - by {shown(r.actor)} as {shown(r.role)} at {shown(r.at)}")
    return ("\n".join(out) + "\n").encode("utf-8")
