# A source defines a term

An edge: the definition this source gives for this term, copied word for word, with where it is found.

- `boundedBy`: the `term` `${term}` and the `source` `${source}`, each once. Exactly two vertices, not the same
  one twice (`GLO-EDGE`); each a record of the complex (`GLO-CLOSURE`); a term and a source and nothing else
  (`GLO-EDGE-ENDS`); a source defines a term at most once (`GLO-EDGE-ONCE`).
- `definition_text`: the definition as the source states it, copied, not paraphrased. `locator`: the page,
  section or link where it stands. At most one of each, a text (`GLO-DEFINITION-FORM`), and both are needed
  (`GLO-DEFINITION-CITED`), as the complex's tool needs them.
- `uri`: "definition.yaml#" and the id. At most one, of the type anyURI (`GLO-ELEMENT-URI`).

A definition closes a `canonical-definition` for every audience that uses the term and trusts the source: add
those faces too.
