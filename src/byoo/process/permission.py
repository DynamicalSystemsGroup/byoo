"""Permissions and attribution (PC-20 to PC-23): may a role take an action, and must the action name its actor.

The rule, for a role, an action and a query (a stage, a status, a status left; a dimension left `None` is
not asked):

1. A rule *applies* to the query when its role is the role (or `*`) and each dimension it fixes is asked
   and equal. A rule that fixes a dimension nobody asked about does not apply.
2. A matching deny rule enforced by the base refuses the action (`RefusalKind.NOT_PERMITTED`, the rule as
   `detail`). The first in declared order is the one reported.
3. An action with allow rules enforced by the base is closed to the roles they name: when an allow rule
   is in scope (each dimension it fixes is asked) and none applies, the action is refused.
4. A matching deny rule enforced outside the base is recorded on the answer and does not refuse (PC-22).
5. An action that carries a required actor is refused without one (`RefusalKind.ACTOR_MISSING`, PC-23).

No rule is the base's own: the rules are data of the pairing's process ontology.
"""

from __future__ import annotations

from dataclasses import dataclass

from byoo.process.ontology import Attribution, Enforcement, PermissionRule, ProcessOntology
from byoo.process.refusal import Refusal, RefusalKind, status_kind_refusal
from byoo.process.stage import ANY
from byoo.shown import LISTED, joined, shown_name, shown_repr, sorted_names


@dataclass(frozen=True)
class Permitted:
    """The action is permitted. `recorded` holds the deny rules enforced outside the base that matched."""

    recorded: tuple[PermissionRule, ...] = ()


class Permissions:
    """The permissions of the actions of one process ontology."""

    def __init__(self, ontology: ProcessOntology):
        self._onto = ontology

    def check(
        self,
        role: str,
        action: str,
        *,
        stage: str | None = None,
        status: str | None = None,
        from_status: str | None = None,
    ) -> Permitted | Refusal:
        """Permit `role` the action, or refuse it with a typed refusal."""
        refusal = status_kind_refusal(status, "the status asked")
        if refusal is not None:
            return refusal
        # a status left that is not exactly a text is read by its kind alone: it is a status left that no rule
        # names, so only a rule for any status left matches it, and no method of it runs
        left = from_status if type(from_status) is str or from_status is None else _OTHER
        query = (stage, status, left)
        rules = [r for r in self._onto.permissions if r.action == action]
        where = _where(stage, status, from_status)
        recorded = []
        for r in rules:
            if r.allow or not _matches(r, role, query):
                continue
            if r.enforcement is Enforcement.OUTSIDE:
                recorded.append(r)
                continue
            return Refusal(
                RefusalKind.NOT_PERMITTED,
                found=f"role {shown_repr(role)} may not `{shown_name(action)}` {where}",
                where=where,
                required=r.remedy or r.reason or "a role the rules permit",
                cause="deny",
                detail=r,
            )
        allows = [r for r in rules if r.allow and r.enforcement is Enforcement.BASE]
        scoped = [r for r in allows if _in_scope(r, query)]
        if scoped and not any(_matches(r, role, query) for r in scoped):
            roles = joined(sorted_names({r.role for r in scoped}), limit=LISTED)
            return Refusal(
                RefusalKind.NOT_PERMITTED,
                found=(
                    f"role {shown_repr(role)} is not named by a rule that allows "
                    f"`{shown_name(action)}` {where}"
                ),
                where=where,
                required=f"one of the roles the rules allow: {roles}",
                cause="no-allow",
            )
        return Permitted(tuple(recorded))

    def require_actor(self, action: str, actor: str | None) -> Refusal | None:
        """PC-23: refuse an action that must carry its actor when none is given, else None."""
        if self._onto.action(action).attribution is Attribution.REQUIRED and not actor:
            return Refusal(
                RefusalKind.ACTOR_MISSING,
                found=f"action `{shown_name(action)}` has no actor",
                where=f"action `{shown_name(action)}`",
                required="the actor, named",
            )
        return None


_OTHER = object()
"""What a status left of another kind than a text stands for in a query: some status, no one a rule names."""


def _where(stage: str | None, status: str | None, from_status: str | None) -> str:
    parts = []
    if stage is not None:
        parts.append(f"at stage `{shown_name(stage)}`")
    if from_status is not None:
        parts.append(f"from status `{shown_name(from_status)}`")
    if status is not None:
        parts.append(f"to status `{shown_name(status)}`")
    return " ".join(parts) if parts else "anywhere"


def _dims(r: PermissionRule, query: tuple) -> list[tuple]:
    return list(zip((r.stage, r.status, r.from_status), query, strict=True))


def _in_scope(r: PermissionRule, query: tuple) -> bool:
    return all(fixed is None or asked is not None for fixed, asked in _dims(r, query))


def _matches(r: PermissionRule, role: str, query: tuple) -> bool:
    return r.role in (role, ANY) and all(
        fixed is None or fixed == asked for fixed, asked in _dims(r, query)
    )
