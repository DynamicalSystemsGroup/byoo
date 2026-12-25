# An audience

A group of readers who use terms and trust sources: the people a glossary is written for. Add one for each group
whose reading of the terms may differ (makers and buyers of the same thing, say).

- Its id, `${audience}`, is lower case letters, digits and hyphens, and does not begin with "t-", which marks a
  term. The complex's tool refuses any other id; edges and faces build their ids from it.
- `name`: how the group is called, in plain words. At most one, a text (`GLO-AUDIENCE-FORM`).
- `uri`: the element's address in the complex, "audience.yaml#" and the id, as the template writes it. At most
  one, of the type anyURI (`GLO-ELEMENT-URI`).

An audience on its own is judged by nothing else. It starts to matter when it trusts a source (`trusts`) and uses
a term (`uses`).
