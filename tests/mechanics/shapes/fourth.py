"""The fourth shape: an attachment name the base has never seen (WP5f R-5, mission R-5).

`build(name)` makes a one-action process whose single required attachment has the name it is given. The
conformance test calls it with a name generated at random inside the test, so no word of this shape can
have been written into the base: the base enforces an attachment it has never heard of, which is what
adding a process ontology by data alone means.
"""

from byoo.process import AdmissibilityEntry, Effect, ProcessOntology, Role, RoleKind

from . import (
    ATTACHMENT_MISSING,
    ATTACHMENT_UNDECLARED,
    DECLARATION_UNMET,
    LAND,
    LANDED,
    REFUSED,
    Beat,
    Expect,
    Shape,
    _api,
    req,
)


def build(name: str) -> Shape:
    """The shape whose one action requires an attachment called `name`, and lands it in X_P."""
    other = f"other-{name}"
    ontology = ProcessOntology(
        roles=(Role("member", RoleKind.PERSON),),
        actions=(
            _api.action(
                "act",
                Effect.RECORD,
                writes=("thing",),
                attachments=(_api.attachment(name, lands=True),),
            ),
            _api.action("stray", Effect.RECORD, writes=("thing",)),
        ),
        # stageless: the step passes no stage, and the entries are unconditional
        admissibility=(AdmissibilityEntry("act"), AdmissibilityEntry("stray")),
    )

    def act(state, params):
        state["records"][params["record"]] = {"type": "thing"}

    def stray(state, params):
        """Writes a record of a type its declaration does not list."""
        state["records"][params["record"]] = {"type": "other"}

    def attempt(attachments=None):
        return req("act", "m-1", "member", attachments, record="t1")

    script = (
        Beat(
            "without the attachment",
            LAND,
            attempt(),
            Expect(REFUSED, ATTACHMENT_MISSING, mentions=(name,)),
        ),
        Beat(
            "with the attachment and one more",
            LAND,
            attempt({name: "content", other: "extra"}),
            Expect(REFUSED, ATTACHMENT_UNDECLARED, mentions=(other,)),
        ),
        Beat(
            "with the attachment",
            LAND,
            attempt({name: "content"}),
            Expect(LANDED, lands=(name,), after={"records": {"t1": {"type": "thing"}}}),
        ),
        Beat(
            "writing a record type the declaration does not list",
            LAND,
            req("stray", "m-1", "member", record="t2"),
            Expect(REFUSED, DECLARATION_UNMET),
        ),
    )
    return Shape(
        name=f"fourth({name})",
        ontology=ontology,
        operations={"act": act, "stray": stray},
        seed={"stage": "", "records": {}},
        script=script,
        intent={
            "act": {
                "attachments": (name,),
                "lands": (name,),
                "person_only": (),
                "plan_default": False,
                "writes": ("thing",),
            },
            "stray": {"attachments": (), "writes": ("thing",)},
        },
    )
