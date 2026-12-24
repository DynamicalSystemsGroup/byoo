# An audience uses a term

An edge: this audience uses this term in its reading or writing, so it needs to know what the term means.

- `boundedBy`: the `audience` `${audience}` and the `term` `${term}`, each once. Exactly two vertices, not the
  same one twice (`GLO-EDGE`); each a record of the complex (`GLO-CLOSURE`); an audience and a term and nothing
  else (`GLO-EDGE-ENDS`); at most one such edge for the pair (`GLO-EDGE-ONCE`).
- `uri`: "uses.yaml#" and the id. At most one, of the type anyURI (`GLO-ELEMENT-URI`).

A use that no `canonical-definition` closes is a gap (`GLO-GAP`, a warning): the audience uses the term and no
source it trusts defines it. A gap refuses nothing. It says what is outstanding: add a definition from a source
the audience trusts, and its face; or trust a source that defines the term; or waive the gap with a reason.
