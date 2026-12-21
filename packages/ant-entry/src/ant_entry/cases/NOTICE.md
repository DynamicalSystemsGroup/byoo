# Notice: the ant-rdf snapshot

The files in this directory, apart from this notice and `MANIFEST.tsv`, are unmodified copies of files
from ant-rdf, <https://github.com/mzargham/ant-rdf>, at commit `d71b34ea76413a44764623ee583852debfe4e067`
(`d71b34e`). Each is listed in `MANIFEST.tsv` with its path in ant-rdf (the same as its path here), the
commit, its SHA-256 digest and its licence. `tests/ant/test_provenance.py` checks the manifest against the
files, and against a clone of ant-rdf wherever one is present.

## Licences

ant-rdf is licensed by class of artifact (`LICENSE.md`, copied here). The two classes used here:

| Class | Files here | Licence | Text |
|---|---|---|---|
| Ontology and SHACL shapes | `ontology/**` | CC0-1.0 (Creative Commons Zero v1.0 Universal) | `LICENSE-ONTOLOGY` |
| Case records and the shared practices | `instances/**` | CC-BY-4.0 (Creative Commons Attribution 4.0 International) | `LICENSE-DOCS` |

ant-rdf's code (Apache-2.0, `LICENSE-CODE`) is not copied.

## Attribution (CC-BY-4.0 material)

The case records under `instances/` come from ant-rdf (github.com/mzargham/ant-rdf, commit
`d71b34ea76413a44764623ee583852debfe4e067`), whose authors hold the credit for them. They are reused here
under CC-BY-4.0 and are not changed. The vocabulary's founding texts are cited in ant-rdf's own README and in
the `dcterms:source` of each term; the frame of the cases is Rennie et al. (2026), DOI 10.1111/epic.70009, as
ant-rdf cites it.

## Not copied (and where it is, for a later copy)

Paths are relative to the root of ant-rdf at the same commit. Nothing below is in this directory.

- **koi case, waiting for the chief engineer's answer on the people it names.** Everything under
  `instances/cases/koi/` (15 files: two perspectives with six record files each, `architectural` and
  `ethnographic`; the stub `_default` perspective with only `_perspective.ttl`; and two `uploads/*.ttl`
  records). A later copy is `cp -R` of that directory to the same path here, one manifest row per file, and
  the koi guard in `tests/ant/test_provenance.py` changed in the same commit by the ACE's word.
- **scallops case** (`instances/cases/scallops/`, 6 files) and **pi-learning case**
  (`instances/cases/pi-learning/`, 6 files): not named by WP6's scope, so not copied.
- Everything else of ant-rdf: code (`src/`, `tools/`, `tests/`), `wiki/`, `briefs/`, `adr/`, `docs/`, the
  skills, and the Markdown at its root.
