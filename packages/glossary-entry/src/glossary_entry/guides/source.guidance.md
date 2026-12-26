# A source

A document, standard or authority that states definitions. A source carries its licence facts, so that a reader
knows what may be quoted from it.

- Its id, `${source}`, is lower case letters, digits and hyphens, not beginning with "t-".
- `name`: the source's title. `url`: where it is found. `retrieved`: the day it was read. `license_page`: the page
  that states its licence, if there is one. At most one of each, a text (`GLO-SOURCE-FORM`). Leave out the lines
  of `retrieved` and `license_page` when there is nothing to put in them.
- `license`: what the source states about its licence, in its own words, or "none stated" when it states nothing.
  It is needed: a source without it is refused (`GLO-SOURCE-LICENSE`), as the complex's tool refuses it.
- `uri`: "source.yaml#" and the id. At most one, of the type anyURI (`GLO-ELEMENT-URI`).

Add the source before anything that joins it: an audience's trust in it (`trusts`), or a definition it gives
(`definition`).
