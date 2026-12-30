"""EX-7 (test design 5.2): the job desk, a long-running execute.

The one new example case, built here from :func:`logical.oracles.execute` and :class:`logical.oracles.Jobs`: a
requester opens a case, starts a job (an execute with latency ``later``) and is given a ticket; a second execute
collects the result by the ticket. The hosted oracle holds each job: byoo's held state, world and entries hold
neither a job nor its result, before or after. A ticket of another case, an unknown one and a malformed one answer
``unknown job`` or are refused, never a crash, and a refused collect carries no result.

The declarations are between the two marker comments, counted by script against the size bound.
"""

from __future__ import annotations

from collections.abc import Mapping

import phys_kit as kit
import pytest
from functional.base import Pos, Who
from logical import oracles
from logical.declarations import Action, GameDeclaration, Roles, declares
from support import listings
from support.world import EmulatedWorld

# declarations
GRANTS = frozenset(
    {
        ("requester", "open", None),
        ("requester", "start_job", "queued"),
        ("requester", "collect", "queued"),
        ("approver", "accept", "queued"),
    }
)


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: ``open`` enters ``queued``; ``accept`` closes the case in ``done``."""
    return Pos("done", status="closed") if action == "accept" else Pos("queued")


def jobdesk() -> GameDeclaration:
    """The game: four actions over two stages and two roles; no metric and no ledger."""
    actions = (
        Action("open", frozenset({"title"}), (None,), declares("title")),
        oracles.execute("start_job", at=("queued",), params=frozenset({"size"}), latency="later"),
        oracles.execute("collect", at=("queued",), params=frozenset({"job"})),
        Action("accept", at=("queued",)),
    )
    roles = Roles(
        {"requests": frozenset({"requester"}), "approves": frozenset({"approver"})}, GRANTS
    )
    return GameDeclaration("job desk", actions, tau, {"queued": {"title"}}, roles=roles)


# end declarations

TOKENS = {"tok-rae": Who("rae", ("requests",)), "tok-abe": Who("abe", ("approves",))}
CASES = {"j1": Pos("queued"), "j2": Pos("queued"), "j3": None}


def work(params: Mapping[str, object]) -> tuple[str, int]:
    """The oracle's long-running work, on the parameters a job was started with."""
    return ("analysis", 7 * params["size"])


def desk():
    jobs = oracles.Jobs(work)
    world = EmulatedWorld({("j1", "title"): "one", ("j2", "title"): "two"})
    hooks = {"processes": {"start_job": jobs.start, "collect": jobs.ask}}
    run = kit.Run(jobdesk(), world, None, TOKENS, CASES, **hooks)
    return jobs, run


def answer(v):
    (found,) = processed(v).answers
    return found.value


def held_nothing(run, result):
    """Neither the state nor the world holds a job or its result: the state is the loop's two parts alone.

    The events a resolution raises may carry a processed result (W-55), and the entries persist them; that is the record of
    what was done, not held state, and is not read here.
    """
    assert set(run.x) == {"world", "held"}
    assert run.held.y is None and run.held.sigma == CASES
    assert "analysis" not in repr(run.x) and "job-" not in repr(run.x)
    assert result not in run.x["world"].values()


def processed(v):
    """The processed result a reply carries: none on a refusal, whose reply has no such field."""
    return getattr(v["reply.result"], "processed", None)


@kit.covers(
    "part_domain", "part_process", "part_role", "c_k1", "c_k2", "kind_write", "emulated_bound"
)
def test_the_game_is_four_actions_over_two_stages_and_two_roles_each_role_with_its_own_listing():
    run = desk()[1]
    shape = kit.declared_shape(run.decl)
    assert (shape["actions"], shape["roles"]) == (
        4,
        2,
    )  # the two stages are the ones the run below reaches
    view = listings.game_listings(run.decl)
    assert view.of("requester", None).live == ("open",)
    assert view.of("requester", "queued").live == ("collect", "start_job")
    assert view.of("approver", "queued").live == ("accept",)
    refused = run.resolve(
        "abe", "start_job", "j1", {"size": 3}
    )  # the approver is not granted the execute
    assert kit.refusals(refused)[0][:2] == ("role check", ("not permissible to the role",))
    opened = run.resolve(
        "rae", "open", "j3", {"title": "three"}
    )  # C-K2: open writes the title, scoped to a stage
    assert kit.actuated(opened) == "applied" and run.world.values()[("j3", "title")] == "three"
    assert run.position("j3") == Pos("queued")


@kit.covers(
    "part_domain",
    "part_process",
    "part_role",
    "c_k1",
    "kind_write",
    "kind_execute",
    "kind_job",
    "emulated_bound",
)
def test_a_later_execute_returns_a_ticket_and_a_second_execute_collects_the_result():
    jobs, run = desk()
    assert run.decl.action("start_job").hooks.latency == "later"
    world_state = run.world.snapshot()
    started = run.resolve("rae", "start_job", "j1", {"size": 3})
    ticket = answer(started)
    assert isinstance(ticket, str) and ticket != work({"size": 3})  # the ticket, not the result
    assert len(jobs.held) == 1  # the hosted oracle holds the job
    assert kit.actuated(started) == "applied" and started["actuate.move_result"].written == ()
    assert run.world.snapshot() == world_state
    held_nothing(run, work({"size": 3}))  # byoo's state holds neither job nor result
    collected = run.resolve("rae", "collect", "j1", {"job": ticket})
    assert answer(collected) == work({"size": 3})  # the result is on the reply to the asker
    assert kit.actuated(collected) == "applied" and collected["actuate.move_result"].written == ()
    assert run.world.snapshot() == world_state
    held_nothing(run, work({"size": 3}))  # and it is not held after it was handed over
    accepted = run.resolve("abe", "accept", "j1")
    assert kit.permissible(accepted) and run.position("j1") == Pos("done", status="closed")


@kit.covers(
    "part_domain", "part_process", "part_role", "c_k1", "kind_execute", "kind_job", "emulated_bound"
)
def test_another_cases_ticket_and_an_unknown_one_answer_unknown_job_and_a_malformed_one_is_refused():
    jobs, run = desk()
    ticket = answer(run.resolve("rae", "start_job", "j1", {"size": 2}))
    other = run.resolve("rae", "collect", "j2", {"job": ticket})  # j1's ticket, asked for j2
    unknown = run.resolve("rae", "collect", "j1", {"job": "job-none"})
    scalar = run.resolve("rae", "collect", "j1", {"job": 3})
    assert (
        answer(other) == answer(unknown) == answer(scalar) == "unknown job"
    )  # no oracle on which exist
    result = work({"size": 2})
    assert all(result != answer(v) for v in (other, unknown, scalar))
    for bad in (
        [ticket],
        {"job": ticket},
        (ticket,),
    ):  # not a scalar: a malformed draft, never a crash
        v = run.resolve("rae", "collect", "j1", {"job": bad})
        assert kit.refusals(v)[0][:2] == ("intake", ("malformed draft",))
        assert processed(v) is None and v["metric evaluation.processed"] is None  # no result
    missing = run.resolve("rae", "collect", "j1", {})
    assert kit.refusals(missing) and processed(missing) is None
    strange = run.resolve("abe", "collect", "j1", {"job": ticket})  # a role not granted the execute
    assert kit.refusals(strange) and processed(strange) is None
    assert len(jobs.held) == 1  # no refused or unknown ask started anything
    held_nothing(run, result)


@kit.covers(
    "part_domain", "part_process", "part_role", "c_k1", "kind_execute", "kind_job", "emulated_bound"
)
@pytest.mark.parametrize("bad", [["job-0"], {"job": "job-0"}, ("job-0",)])
def test_ask_itself_answers_unknown_job_to_an_unhashable_ticket_instead_of_crashing(bad):
    """``Jobs.ask`` guards its own input: intake refuses a malformed ticket first, so only a direct call reaches it."""
    jobs = oracles.Jobs(work)
    jobs.held["job-0"] = (None, work({"size": 1}))
    item = oracles.Item(None, None, {"job": bad})
    assert jobs.ask(oracles.Scoped("collect", (item,), {})) == ("unknown job",)
