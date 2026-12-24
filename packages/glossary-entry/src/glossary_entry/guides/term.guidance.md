# A term

A word or phrase to be defined. Add it once, whoever uses it: who uses it is a `uses` edge, and what it means to
them is a `canonical-definition`.

- Its id, `${term}`, is "t-" and its name in lower case, with hyphens for anything that is not a letter or a
  digit ("t-oil-lamp" for "oil lamp"), as the complex's tool builds it. The same name always gives the same id,
  so a term cannot be added twice by accident.
- `name`: the term as written. At most one, a text (`GLO-TERM-FORM`).
- `uri`: "term.yaml#" and the id. At most one, of the type anyURI (`GLO-ELEMENT-URI`).
