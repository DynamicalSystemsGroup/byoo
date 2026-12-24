# A canonical definition

A face: an audience uses a term, trusts a source, and the source defines the term, so for that audience the term
means what that source says. The complex's tool adds one wherever such a triangle closes; byoo adds nothing by
itself, so the face is added when its three edges are there.

- `boundedBy`: its three edges, each once: the `trusts` edge of `${audience}` and `${source}`, the `uses` edge
  of `${audience}` and `${term}`, and the `definition` edge of `${term}` and `${source}`. Exactly three edges
  whose vertices close a triangle (`GLO-FACE`); each a record of the complex (`GLO-CLOSURE`); one of each kind
  (`GLO-FACE-SIDES`); at most one face on the same three edges (`GLO-FACE-ONCE`). A face closes the gap of its
  `uses` edge (`GLO-GAP`).
- `provenance`: `inferred` when the face stands because its triangle closed, `explicit` when a person has
  signed it off. Exactly one, one of those two; at most one `signedOffBy` and one `signedOffAt`, each a text
  (`GLO-PROVENANCE`).
- `signedOffBy` and `signedOffAt`: who signed the face off and when. An `explicit` face carries both; a face that
  is not explicit carries neither (`GLO-SIGNOFF`). Signing off is a person's act: the process the glossary is
  paired with says who may do it.
- `uri`: "canonical_definition.yaml#" and the id. At most one, of the type anyURI (`GLO-ELEMENT-URI`).

The template adds the face as `inferred`. To sign it off, set `provenance` to `explicit` and add `signedOffBy`
and `signedOffAt`.

## Reading a canonical definition that is signed off

An `explicit` canonical definition is an interpretation: a person's statement that, for this audience, this
term means what this source says. It rests on the records it reads, its three edges in `boundedBy`: that the
audience trusts the source, that it uses the term, and the definition the source gives, with its
`definition_text` and `locator`. Read it as current only while those three stand as they were when it was
signed. If one of them is removed, the sign-off rests on nothing there (it is orphaned). If one of them changes
after the sign-off, a changed `definition_text` above all, the sign-off has drifted: read the definition again
before presenting the face as settled.
