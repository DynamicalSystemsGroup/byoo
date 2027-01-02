"""The command-line adapter, on Click (WP36-E5; C-B5.1, C-B5.20; S12's D).

Phase 3 proof, not the base (R-18 as 02:21 reads it).

One subcommand per operation of ``operations.py``, and nothing else reaches the node (C-B5.1). The
credential is an environment value, ``BYOO_CREDENTIAL``, attached unchanged to every call (S12); the
node is named by ``--rpc`` or ``BYOO_NODE_RPC``. Each reply prints as the one body the MCP adapter
carries as ``structuredContent``, JSON on standard output (C-B5.20); a refusal also names its kinds on
standard error and exits 1: ``python command.py --rpc <n> act harvest --case bay --param haul=4``.
"""

import json
import os
import sys
from pathlib import Path

import click

sys.path.insert(0, str(Path(__file__).resolve().parent))

import operations
import wire


def _value(p):
    name, eq, value = p.partition("=")
    if not eq:
        raise click.BadParameter(f"{p!r} is not name=value")
    try:
        return name, json.loads(value)
    except (ValueError, RecursionError):
        return name, value  # not JSON: intake judges the text, as over MCP


def _emit(body):
    click.echo(json.dumps(body, sort_keys=True))
    if body["refused"]:
        kinds = ", ".join(k for r in body["refused"] for k in r["kinds"])
        click.echo(f"refused: {kinds}", err=True)
        sys.exit(1)


@click.group()
@click.option("--rpc", envvar="BYOO_NODE_RPC", type=int, required=True, help="The node's RPC.")
@click.pass_context
def byoo(ctx, rpc):
    """The five operations over the node on 127.0.0.1."""
    try:
        key = operations.entry_key()
    except ValueError:  # the custodian's setting: byoo's own fault, named
        bad = [{"kinds": ["code failure"], "names": ["BYOO_ENTRY_KEY"]}]
        _emit({"operation": ctx.invoked_subcommand, "refused": bad})
    ctx.obj = (operations.Operations(rpc, key=key), os.environ.get("BYOO_CREDENTIAL", ""))


def _signed(obj, name, arguments):
    """The operations and the credential, dropped where ``BYOO_DIGEST`` signs another call (C-B5.21)."""
    ops, credential = obj
    return ops, wire.checked(credential, os.environ.get("BYOO_DIGEST"), name, arguments)


@byoo.command()
@click.pass_obj
def declarations(obj):
    """Read the declarations."""
    ops, credential = _signed(obj, "declarations", {})
    _emit(ops.declarations(credential))


@byoo.command()
@click.pass_obj
def listing(obj):
    """List what the actor's roles hold in every running case."""
    ops, credential = _signed(obj, "listing", {})
    _emit(ops.listing(credential))


@byoo.command()
@click.argument("action")
@click.option("--case", default=None)
@click.option("--param", multiple=True, help="name=value, the value read as JSON.")
@click.option("--identity", default=None)
@click.pass_obj
def act(obj, action, case, param, identity):
    """Act: propose a move."""
    params = dict(map(_value, param))
    called = params | ({"identity": identity} if identity else {})
    ops, credential = _signed(obj, action if case is None else f"{action}.{case}", called)
    _emit(ops.act(credential, action, case, params, identity))


@byoo.command()
@click.argument("case")
@click.pass_obj
def case(obj, case):
    """Read a case."""
    ops, credential = _signed(obj, "case", {"case": case})
    _emit(ops.case(credential, case))


@byoo.command()
@click.pass_obj
def state(obj):
    """Read the rig's state."""
    ops, credential = _signed(obj, "state", {})
    _emit(ops.state(credential))


if __name__ == "__main__":
    byoo()
