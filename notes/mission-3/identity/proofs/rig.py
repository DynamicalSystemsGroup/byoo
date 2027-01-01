"""A small game through the base: ``spec/``'s logical components and evaluator, with an authority bound.

The game, a desk of cases, declares three actions and three roles, and nothing else:

- ``take`` (open to taken), granted to ``worker``;
- ``flag`` (taken, staying taken), granted to ``assistant``, the agent's role;
- ``close`` (taken to done), granted to ``warden``.

The rig binds the emulated world of ``tests/support`` (imported, not edited), which holds no record here, and the
custodian's identify slot over the authority given (:func:`file_authority.identify`).
"""

from __future__ import annotations

from collections.abc import Collection, Mapping

from file_authority import Authority, identify
from functional import base as ex
from functional.base import Act, HeldState, Pos, Receipt, Shock
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from logical.declarations import Action, GameDeclaration, Roles
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

TAU = {"take": ("open", "taken"), "flag": ("taken", "taken"), "close": ("taken", "done")}
"""Each action's stage of departure and of arrival."""
GRANTS = frozenset({("worker", "take", "open"), ("assistant", "flag", "taken")})
GRANTS |= {("warden", "close", "taken")}
"""Gamma: role, action and stage."""
MU = {"team:acme/crew": {"worker"}, "team:acme/wardens": {"warden"}, "agent": {"assistant"}}
"""mu: claims to roles, by name (C-B4.7)."""
CASES = {"c1": Pos("open"), "c2": Pos("taken"), "c3": Pos("open")}
"""The held cases' first positions."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: each action leads to one stage; close closes the case."""
    return Pos(TAU[action][1], status="closed" if action == "close" else "open")


def desk(
    mu: Mapping[str, Collection[str]] | None = MU, grants: frozenset = GRANTS
) -> GameDeclaration:
    """The game's declarations; ``mu`` None declares no roles slot (permissionless).

    Only the grants of roles ``mu`` declares are kept, since a grant names a declared role (C-K1).
    """
    actions = tuple(Action(a, frozenset(), (frm,)) for a, (frm, _) in TAU.items())
    declared = {r for rs in (mu or {}).values() for r in rs}
    roles = None if mu is None else Roles(mu, frozenset(g for g in grants if g[0] in declared))
    return GameDeclaration("desk", actions, tau, {}, (), roles=roles)


class Rig:
    """The desk bound to an authority; :meth:`call` takes one resolution and returns every port's value."""

    def __init__(self, authority: Authority, decl: GameDeclaration | None = None) -> None:
        self.authority, decl = authority, decl or desk()
        world = EmulatedWorld({})
        sensors = [Sensor("world", world, procedure="emulated read")]
        custodian = components.Custodian(identify(authority))
        self.ev = Evaluator(emulated_bind(decl, sensors, Actuator(decl, world), custodian), **BASE)
        self.x: dict[str, object] = {"world": world.snapshot(), "held": HeldState(dict(CASES))}

    @property
    def held(self) -> HeldState:
        """The held state as it stands."""
        return self.x["held"]  # type: ignore[return-value]

    def call(
        self,
        credential: str,
        action: str,
        case: str = "c1",
        identity: str | None = None,
        *,
        unreachable: bool = False,
        receipts: tuple[Receipt, ...] = (),
    ) -> dict[str, object]:
        """One call: ``unreachable`` leaves the systems of record without a receipt, so a change is queued."""
        given = {
            "request": {"credential": credential, "draft": Act(action, case, {}, identity)},
            "disturbance input": {"disturbance": Shock({}, "none" if unreachable else "receipt")},
            "receipt input": {"receipts": receipts},
        }
        self.x, v = self.ev.resolve(self.x, given)
        return v


def permissible(v: Mapping[str, object]) -> bool:
    """Whether the call's decision is permissible."""
    return isinstance(v["decide.decision"], ex.Permissible)


def kinds(v: Mapping[str, object]) -> tuple[str, ...]:
    """The refusal kinds of the call's decision, in decide's order; empty when permissible."""
    d = v["decide.decision"]
    return tuple(k for _, ks, _ in d.refusals for k in ks) if isinstance(d, ex.Refusal) else ()
