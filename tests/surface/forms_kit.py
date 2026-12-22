"""X_D codecs in the worked pairings' own forms, and their bundles with the form part; not a test module.

An installed pairing's `form` part turns X_D into the files a store keeps and back (design 7.2). The two
codecs here are composed from the worked entries' own readers and writers, so the repository holds what each
entry's own tools read; they import nothing from the surface, as an entry's code would not (the entries
export no form part yet: the slot is SN-3's, and the bundle that carries it is the registry's):

- `PageForm`, SCAT's form: one page per record at the record's own name (a path such as
  `narratives/n1.md`), read back with SCAT's own vault reader (`scat_tools.vault.read_vault`). The record's
  fields are the page's YAML front matter (SCAT's page contract); its `links`, when it has them, are page
  links in the body under a `## Links` heading, one `- [[target]]` line each, which SCAT's reader returns
  as the page's links.
- `TurtleForm`, ANT's form: Turtle files laid out as ANT's worked cases are, each file's place giving its
  scope (`cases/<case>/perspectives/<perspective>/`, `cases/<case>/`, `shared/`), the triples written
  with the entry's own `cases.graph_of` and read back with the entry's own case reader (`cases.read`, the
  scope from `cases.scope_of`), one file per record type in each place.

Each is deterministic, and `read(write(r)) == r` for the records the worked pairings write; a record the
form cannot hold (a SCAT name that is not a page path, an ANT scope member that is not a folder name) is
refused with `ValueError` before anything is written.

`SCAT_BUNDLE` and `ANT_BUNDLE` are the worked entries' test bundles (`entries_kit`) with these forms as
their `form` part, as an operator reference names them (`forms_kit:SCAT_BUNDLE`).
"""

from __future__ import annotations

import dataclasses
import re
import tempfile
from collections.abc import Mapping
from pathlib import Path, PurePosixPath
from typing import Any

from entries_kit import ant_bundle, scat_bundle

LINKS = "links"
HEADING = "## Links"
_BAD_TARGET = re.compile(r"[\[\]|#^\n\r]")


class PageForm:
    """SCAT's pages: a Markdown page per record, its fields in YAML front matter, its links in the body."""

    @staticmethod
    def _checked(name: str, rec: Mapping[str, Any]) -> None:
        path = PurePosixPath(name)
        if (
            not name.endswith(".md")
            or path.is_absolute()
            or any(p.startswith(".") or not p for p in name.split("/"))
            or path.parts[0] == "templates"
        ):
            raise ValueError(f"{name!r} is not a page path SCAT's reader reads")
        if not isinstance(rec.get("type"), str):
            raise ValueError(f"the record {name!r} has no type, so it is not a page")  # noqa: TRY004
        for target in rec.get(LINKS, ()):
            if not isinstance(target, str) or not target.strip() or _BAD_TARGET.search(target):
                raise ValueError(f"{target!r} cannot be a page link of {name!r}")

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]:
        import yaml

        out = {}
        for name, rec in records.items():
            self._checked(name, rec)
            fields = {k: v for k, v in rec.items() if k != LINKS}
            front = yaml.safe_dump(fields, sort_keys=True, allow_unicode=True)
            text = f"---\n{front}---\n"
            if LINKS in rec:
                text += "\n" + HEADING + "\n\n" + "".join(f"- [[{t}]]\n" for t in rec[LINKS])
            out[name] = text.encode()
        return out

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        from scat_tools.vault import read_vault

        if not files:
            return {}
        with tempfile.TemporaryDirectory() as root:
            for name, blob in files.items():
                target = Path(root, name)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(blob)
            vault = read_vault(root)
        if vault.non_pages:
            raise ValueError(f"files that are not pages: {sorted(vault.non_pages)}")
        out = {}
        for page in vault.pages:
            if page.frontmatter_error is not None:
                raise ValueError(f"{page.path}: {page.frontmatter_error.reason}")
            rec = dict(page.fields)
            if HEADING in page.body.split("\n"):
                rec[LINKS] = [link.target for link in page.links]
            out[page.path] = rec
        return out


class TurtleForm:
    """ANT's Turtle: files placed as the worked cases are, read back by the entry's own case reader."""

    SHARED = "shared"

    @staticmethod
    def _members(value: Any) -> list[str]:
        out = value if isinstance(value, list) else [value]
        for m in out:
            if not isinstance(m, str) or not m or "/" in m or m.startswith("."):
                raise ValueError(f"{m!r} cannot name a folder of a case")
        return out

    def _places(self, rec: Mapping[str, Any]) -> list[str]:
        scope = rec.get("scope", {})
        cases_ = self._members(scope["case"]) if "case" in scope else []
        perspectives = self._members(scope["perspective"]) if "perspective" in scope else []
        if perspectives and len(cases_) != 1:
            raise ValueError(f"a perspective needs exactly one case: {scope!r}")
        if not cases_:
            return [self.SHARED]
        if perspectives:
            return [f"cases/{cases_[0]}/perspectives/{p}" for p in perspectives]
        return [f"cases/{c}" for c in cases_]

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]:
        from ant_entry import cases, domain

        grouped: dict[str, dict[str, Mapping[str, Any]]] = {}
        for name, rec in sorted(records.items()):
            for place in self._places(rec):
                path = f"{place}/{str(rec['type']).lower()}.ttl"
                grouped.setdefault(path, {})[name] = rec
        out = {}
        for path, held in sorted(grouped.items()):
            g = cases.graph_of(held)
            g.bind("ant", domain.ANT)
            out[path] = g.serialize(format="turtle").encode()
        return out

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        from ant_entry import cases
        from rdflib import Graph

        scoped = []
        for path, blob in sorted(files.items()):
            at = (
                cases.INSTANCES / path
            )  # the place gives the scope, as in the snapshot; nothing is read there
            g = Graph().parse(data=blob.decode(), format="turtle")
            scoped.append(cases.Scoped(at, cases.scope_of(at), g))
        return cases.read(scoped)


SCAT_BUNDLE = dataclasses.replace(scat_bundle(), form=PageForm())
"""SCAT's test bundle with its pages as the form part."""

ANT_BUNDLE = dataclasses.replace(ant_bundle(), form=TurtleForm())
"""ANT's test bundle with its Turtle as the form part."""
