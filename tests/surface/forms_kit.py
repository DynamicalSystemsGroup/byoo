"""The worked entries' bundles with their own form parts; not a test module. It holds no codec.

Each worked entry names its form by key and supplies, as the codec's settings, the functions of its own
that the codec needs (design 7.2; the surface's codecs are `byoo_surface.forms`):

- SCAT: `scat_tools.pairing.FORM`, the codec `markdown-front-matter`, read back by SCAT's own vault reader.
- ANT: `ant_entry.cases.FORM`, the codec `rdf-turtle`, with ANT's own graph, file placement and case reader.

`SCAT_BUNDLE` and `ANT_BUNDLE` are the test bundles (`entries_kit`) with those form parts, as an operator
reference names them (`forms_kit:SCAT_BUNDLE`). Like `entries_kit`, this imports nothing from the surface.
"""

from __future__ import annotations

import dataclasses

from ant_entry.cases import FORM as ANT_FORM
from entries_kit import ant_bundle, scat_bundle
from scat_tools.pairing import FORM as SCAT_FORM

SCAT_BUNDLE = dataclasses.replace(scat_bundle(), form=SCAT_FORM)
"""SCAT's test bundle with its own form part."""

ANT_BUNDLE = dataclasses.replace(ant_bundle(), form=ANT_FORM)
"""ANT's test bundle with its own form part."""

__all__ = ["ANT_BUNDLE", "ANT_FORM", "SCAT_BUNDLE", "SCAT_FORM"]
