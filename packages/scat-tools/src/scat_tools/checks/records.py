"""SCAT-RECORDS: where a vault's pages and its record store disagree.

A vault that has opted in to process records (`python -m scat_tools.records init`) holds, beside its pages,
a store of records: who changed a page's status, from what, to what, and when. A hand edit of a `status` line,
a page file renamed by hand and two clones that changed one page each leave the pages and the store saying
different things. This rule names each such place, with the page or the records, what was found, what is
required and the ways to clear it. It is one rule with several kinds of finding, each named first in the
message:

- `unrecorded-status`: a page whose `status` is not the `to` of the head status change of its name (or, for a
  page with no status change, not the initial status);
- `orphan-record`: status changes of a name that is no page of the vault after renamings are followed;
- `fork`: two or more heads in the history of one page;
- `conflict-markers`: a page whose frontmatter holds git conflict markers (SCAT-FM-PARSE also reports it, in
  the parser's words);
- `store-error`: a record file that is altered or unreadable, which stops the comparison.

A vault with no store gets nothing from this rule, and nothing is read or made for it. The rule judges the same
at every status of a page (it has no status behaviour): it compares what is written with what is recorded, and
what is written is read as written. A finding about a page is that page's (reported with it at every scope); a
finding about records with no page, or about the store, is the vault's, reported where a node page's check also
runs the vault-wide rules. Reads only; nothing is written.
"""

from byoo.records import Finding, StoreError
from byoo.records import heads_of as _heads_of
from byoo.records.reconcile import (
    APPEND_RENAMING,
    APPEND_STATUS_CHANGE_AFTER_HEADS,
    FORK,
    ORPHAN_RECORD,
    RECORD_STATUS,
    RESTORE_PAGE,
    RESTORE_PAGE_STATUS,
    UNRECORDED_STATUS,
)

from scat_tools.checks import fixes
from scat_tools.checks.ctx import Ctx, page_rule, vault_rule
from scat_tools.fix import Fix, FixOption
from scat_tools.vault import Page

STORE_ERROR = "store-error"
"""The kind of finding for a store that cannot be read: a record file altered or unreadable."""
CONFLICT_MARKERS = "conflict-markers"
RESOLVE_CONFLICT = "resolve-conflict"
"""The kind, and the fix action, of the adapter's finding for a page with conflict markers in its frontmatter."""

_STORE = ".byoo/records"  # the store of a vault, relative to its root: the file of a finding about records
_CACHE = "_records_reconciled"
_MODULE = "python -m scat_tools.records"

# where each kind of finding about a page puts it, in the catalogue's `where` words
_WHERE = {
    UNRECORDED_STATUS: "field `status`",
    FORK: "the record history",
    CONFLICT_MARKERS: "frontmatter",
}


def _reconciled(ctx: Ctx) -> tuple[tuple[Finding, ...], StoreError | OSError | None]:
    """The findings of `scat_tools.records.reconcile` for the vault, made once for a run of the checks.

    An altered or unreadable store is no finding of the base's reconciliation: it is returned as the error, so
    that the one rule says so and the rest of the run goes on. A vault with no store gives no finding."""
    held = ctx.__dict__.get(_CACHE)
    if held is None:
        # imported here: `python -m scat_tools.records` must find the module not yet imported
        from scat_tools import records

        try:
            held = (records.reconcile(ctx.vault.root), None)
        except (StoreError, OSError) as err:
            held = ((), err)
        ctx.__dict__[_CACHE] = held
    return held


def _page_of(ctx: Ctx, finding: Finding) -> Page | None:
    """The page a finding is about: the one page of that name; none for a record of a page that is gone, or a
    name more than one page bears."""
    if finding.kind == ORPHAN_RECORD:
        return None
    pages = ctx.vault.by_name.get(finding.subject, ())
    return pages[0] if len(pages) == 1 else None


def _quote(word: str) -> str:
    """`word` as one word of a POSIX shell command: in single quotes, a quote in it closed, escaped and reopened."""
    return "'" + word.replace("'", "'\\''") + "'"


def _command(ctx: Ctx, subcommand: str, **flags: str) -> str:
    """The words of a command of `python -m scat_tools.records`, as a sentence fragment in backticks."""
    given = " ".join(f"--{k.replace('_', '-')} {_quote(v)}" for k, v in flags.items())
    return f"`{_MODULE} {subcommand} --vault {_vault(ctx)} {given}`"


def _vault(ctx: Ctx) -> str:
    """The vault's directory as an absolute, shell-quoted path, so that a command runs from any directory."""
    return _quote(str(ctx.vault.root.resolve()))


def _plain(words: list[str]) -> str:
    """`a`, `a and b`, `a, b and c`."""
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def _heads_to(ctx: Ctx, name: str) -> list[str]:
    """The `to` of each head status change of `name` (what `--from` of a status change may name)."""
    from scat_tools import records

    store = records.RecordStore(records.store_path(ctx.vault.root), records.declaration())
    return sorted({str(r["to"]) for r in _heads_of(store.records(), name)})


def _fix(ctx: Ctx, finding: Finding, page: Page | None) -> Fix:
    """The base's fix options, as SCAT's: an edit of the page is data (`set-field`); a command of the store is
    not a `scat` command, so it is told in the option's text and the option is the coder's to run."""
    name, options = finding.subject, []
    by_action = {f.action: f for f in finding.fix}
    # records of a page that is gone, where this page has no record of its own: it may be that page, renamed
    gone = (
        sorted(o.subject for o in _reconciled(ctx)[0] if o.kind == ORPHAN_RECORD)
        if finding.kind == UNRECORDED_STATUS and not finding.records
        else []
    )
    for old in gone:
        options.append(
            FixOption(
                "manual",
                f"if this page is the page {old}, renamed, say so: run "
                f"{_command(ctx, 'renaming', **{'from': old, 'to': name, 'how': 'carries'})}",
            )
        )
    for f in finding.fix:
        if f.action == RESTORE_PAGE_STATUS and page is not None and not gone:
            options.append(
                fixes.option(
                    "exact",
                    f"or put the page back to the recorded status: replace the line "
                    f"`status: {page.status}` with `status: {f.to}`",
                    fixes.set_field(page.path, "status", f.to),
                )
            )
        elif f.action == RECORD_STATUS:
            heads = RESTORE_PAGE_STATUS in by_action and finding.records
            came = {"from_": by_action[RESTORE_PAGE_STATUS].to} if heads else {}
            flags = {"subject": name, **({"from": came["from_"]} if came else {}), "to": f.to}
            options.append(
                FixOption(
                    "manual",
                    f"{'or ' if gone else ''}record the status the page holds: run "
                    f"{_command(ctx, 'status-change', **flags)} (the actor is the one the command finds)",
                )
            )
        elif f.action == APPEND_RENAMING:
            options.append(
                FixOption(
                    "manual",
                    f"if the page was renamed, say so: run "
                    f"{_command(ctx, 'renaming', **{'from': name, 'to': '<new-page-name>', 'how': 'carries'})}"
                    " with the page's name now in place of `<new-page-name>`",
                )
            )
        elif f.action == RESTORE_PAGE:
            options.append(
                FixOption(
                    "manual",
                    f"or restore a page named `{name}` in the vault (for instance, name the file as it was)",
                )
            )
        elif f.action == APPEND_STATUS_CHANGE_AFTER_HEADS:
            came = _heads_to(ctx, name)
            held = page.status if page is not None and isinstance(page.status, str) else None
            flags = {
                "subject": name,
                "from": came[0] if came else "<the `to` of either head>",
                "to": held or "<the status the page should hold>",
            }
            options.append(
                FixOption(
                    "manual",
                    f"record one status change that follows every head: run "
                    f"{_command(ctx, 'status-change', **flags)}",
                )
            )
        elif f.action == RESOLVE_CONFLICT and page is not None:
            options.append(
                FixOption(
                    "manual",
                    f"resolve the conflict in the frontmatter of {page.path} by hand: keep the side "
                    "you mean and delete the `<<<<<<<`, `=======` and `>>>>>>>` lines",
                )
            )
    return fixes.alternatives(options)


def _problem(ctx: Ctx, finding: Finding, page: Page | None):
    found = finding.found
    if finding.kind == FORK:  # the base words the statuses as a list; say them as words
        found = f"{len(finding.records)} heads, to {_plain(_heads_to(ctx, finding.subject))}"
    what = f"{finding.kind}: {found}; required: {finding.required}"
    if page is None:
        return ctx.problem("SCAT-RECORDS", _STORE, finding.where, what, _fix(ctx, finding, None))
    on = "status" if finding.kind == UNRECORDED_STATUS else None
    return ctx.problem(
        "SCAT-RECORDS",
        page.path,
        _WHERE[finding.kind],
        what,
        _fix(ctx, finding, page),
        line=page.field_lines.get("status") if on else None,
        on=on,
    )


@page_rule
def page_records(ctx: Ctx, page: Page):
    """The findings about this page: a status that matches no record, a fork in its history, conflict markers."""
    found, _ = _reconciled(ctx)
    return [_problem(ctx, f, page) for f in found if _page_of(ctx, f) is page]


@vault_rule
def store_records(ctx: Ctx):
    """The findings about records with no page, and a store that cannot be read."""
    found, err = _reconciled(ctx)
    out = [_problem(ctx, f, None) for f in found if _page_of(ctx, f) is None]
    if err is not None:
        out.append(
            ctx.problem(
                "SCAT-RECORDS",
                _STORE,
                f"records of {ctx.vault.root.name}",
                f"{STORE_ERROR}: {err}; required: every record file as it was written, readable",
                fixes.single(
                    FixOption(
                        "manual",
                        "restore the altered or unreadable file of the store from version control "
                        f"(`git -C {_vault(ctx)} checkout -- {_STORE}`), or remove the file if it is not a record of this "
                        "vault; the store is append-only, so no record is edited",
                    )
                ),
            )
        )
    return out
