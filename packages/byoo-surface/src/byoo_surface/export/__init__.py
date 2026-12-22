"""Export (F-11, R-16): the product of an instance at one state version, kept current, and whole.

The product is three files, built from one read through the layer (`reading.take`): `product.ttl`, the
records and the provenance in Turtle, written by rdflib (`turtle`); `product.md`, the same facts for a person (`markdown`); and
`manifest.json`, the state version, the digest, the pairing and its versions, the builder, and the form and
sha256 of each output (`manifest`). Nothing in them is a time of the build: every time comes from the
trajectory, and every collection is written in a sorted or trajectory order, so the same state gives the
same bytes.

`build.Exporter` writes each product into a fresh folder and then moves the instance's `current` pointer to
it with one rename, so a build that fails leaves the previous product as it was. `build.Watched` wraps a
store so that every write that moves the version is followed, before the operation returns, by the
callables subscribed to it: an exporter subscribes its `after_landing`.

Which records are in the product is the `Deliverable`'s answer (`reading.Deliverable`): by default the whole
of X_D; an installed pairing's marks plug in there, to keep flags and working material out of the product
without taking them out of the data. A further form plugs in as a `build.Further`: a function from the
reading to bytes, written in the same folder and listed in the same manifest.
"""
