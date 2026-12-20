"""SCAT's status set, as data of its process-ontology instance (PC-3 to PC-5).

The ordered set runs from the least element upward: a stub names a thing, a draft has been worked, and
`done` is the top status. The tool reads the set through the status seam of `tbox.py`, never by its words.
The page types listed are those a `status:` field is kept on; the generated index and the optional link page
carry none. Where the field is stored is not decided here.
"""

from byoo.process import StatusScheme

STATUS_SCHEME = StatusScheme(
    record_types=("affordance", "concern", "contributor", "narrative", "stakeholder", "technology"),
    values=("stub", "draft", "done"),
    initial="stub",
)

PAGE_TYPES_WITHOUT_STATUS = frozenset({"index", "link"})  # the page types that carry no status
NO_STATUS_TYPES = PAGE_TYPES_WITHOUT_STATUS
