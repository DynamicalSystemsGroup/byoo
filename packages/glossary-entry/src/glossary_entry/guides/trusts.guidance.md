# An audience trusts a source

An edge: this audience takes this source as an authority for the terms it defines. A definition reaches an
audience only through a source it trusts.

- `boundedBy`: the two vertices it joins, the `audience` `${audience}` and the `source` `${source}`, each once.
  Exactly two vertices, not the same one twice (`GLO-EDGE`); each a record of the complex (`GLO-CLOSURE`); an
  audience and a source and nothing else (`GLO-EDGE-ENDS`). Its id is built from them, so an audience trusts a
  source at most once (`GLO-EDGE-ONCE`).
- `uri`: "trusts.yaml#" and the id. At most one, of the type anyURI (`GLO-ELEMENT-URI`).

Add the audience and the source first. Trusting a source closes a `canonical-definition` wherever the audience
uses a term the source defines: add that face too.
