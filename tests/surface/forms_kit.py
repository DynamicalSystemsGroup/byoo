"""X_D codecs in the worked pairings' own forms, for the surface's tests; not a test module.

An installed pairing's `form` part turns X_D into the files a store keeps and back (design 7.2). These two
stand in for the worked instances' own codecs until those are installed beside their entries; they import
nothing from the surface, as an entry's code would not.

- `PageForm`, SCAT's form: one Markdown page per record at the record's own name (a path such as
  `narratives/n1.md`), its fields in a front-matter block, one `field: value` line each, the value as JSON.
- `TurtleForm`, ANT's form: one Turtle file per record, holding the record's triples as ANT's own entry
  writes them (`cases.graph_of`) and its scope as one more triple.

Each is deterministic, and `read(write(r)) == r` for the records the tests write.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from typing import Any

FENCE = "---"


class PageForm:
    """SCAT's pages: a Markdown file per record, its fields in front matter."""

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]:
        out = {}
        for name, rec in records.items():
            lines = [FENCE, *(f"{k}: {json.dumps(rec[k], sort_keys=True)}" for k in sorted(rec))]
            title = rec.get("name", name)
            out[name] = "\n".join([*lines, FENCE, "", f"# {title}", ""]).encode()
        return out

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        out = {}
        for name, blob in files.items():
            lines = blob.decode().split("\n")
            end = lines.index(FENCE, 1)
            rec = {}
            for line in lines[1:end]:
                key, _, value = line.partition(": ")
                rec[key] = json.loads(value)
            out[name] = rec
        return out


class TurtleForm:
    """ANT's Turtle: a file per record, its triples as ANT's entry writes them, and its scope."""

    SCOPE = "urn:x-byoo-test:scope"

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]:
        from ant_entry import cases
        from rdflib import Literal, URIRef

        out = {}
        for name, rec in records.items():
            g = cases.graph_of({name: rec})
            g.add(
                (
                    URIRef(name),
                    URIRef(self.SCOPE),
                    Literal(json.dumps(rec.get("scope", {}), sort_keys=True)),
                )
            )
            path = hashlib.sha256(name.encode()).hexdigest()[:24] + ".ttl"
            out[path] = g.serialize(format="turtle").encode()
        return out

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        from ant_entry import cases, domain
        from rdflib import RDF, Graph, URIRef

        field_of = {p: k for k, p in domain.FIELD_PREDICATES.items()}
        out = {}
        for blob in files.values():
            g = Graph().parse(data=blob.decode(), format="turtle")
            for subject, cls in g.subject_objects(RDF.type):
                fields: dict[str, list[Any]] = {}
                for p, o in g.predicate_objects(subject):
                    if p in field_of:
                        fields.setdefault(field_of[p], []).append(cases._value(o))
                scope = json.loads(str(g.value(subject, URIRef(self.SCOPE))))
                out[str(subject)] = {
                    "type": cases.TYPE_NAME[domain.TYPE_OF[cls]],
                    "fields": {
                        k: sorted(v, key=lambda x: json.dumps(x, sort_keys=True))
                        for k, v in sorted(fields.items())
                    },
                    "scope": scope,
                }
        return out
