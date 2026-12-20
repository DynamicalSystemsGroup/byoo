"""The rules about the vault as a whole: SCAT-MODE-CONFIG, SCAT-CAP, SCAT-CAP-CONFIG, SCAT-OLD-SHAPE
(contract section 10)."""

import re
import tomllib

from scat_tools.checks import fixes
from scat_tools.checks.broader import top_level
from scat_tools.checks.ctx import Ctx, vault_rule
from scat_tools.fix import FixOption
from scat_tools.vault import ATTRIBUTION_KEY, CAP_KEY, CAP_LAYERS, MODES, cap_field

FILE = "scat.toml"
FIRST = CAP_LAYERS[0]  # the layer a file problem of the config is worded for


def _written(ctx: Ctx, key: str = CAP_KEY) -> str:
    """The value of a line as written in scat.toml (the reader keeps only a repr of it)."""
    text = (ctx.vault.root / FILE).read_bytes().decode("utf-8", errors="replace")
    m = re.search(rf"^\s*{key}\s*=\s*(.*?)\s*(?:#.*)?$", text, re.MULTILINE)
    return m.group(1) if m else (ctx.vault.config.detail or "")


MODE_CHOICES = {
    "required": "a `done` narrative must name who it is attributed to",
    "optional": "a narrative may name who it is attributed to",
    "disallowed": "no narrative names who it is attributed to",
}


@vault_rule
def mode_config(ctx: Ctx):
    """The attribution mode is declared and known; read before the rest of the config (contract section 10)."""
    cfg = ctx.vault.config
    if cfg.attribution_problem is None:
        return []
    if cfg.attribution_problem == "key-missing":
        what, verb = "the key is missing", "add the line"
    else:
        written = _written(ctx, ATTRIBUTION_KEY)
        what = f"the value `{written}` is not one of `required`, `optional`, `disallowed`"
        verb = f"replace the line `{ATTRIBUTION_KEY} = {written}` with"
    options = []
    for i, mode in enumerate(MODES):
        lead = f"{verb} " if i == 0 else "or with "
        options.append(
            fixes.option(
                "exact",
                f'{lead}`{ATTRIBUTION_KEY} = "{mode}"` ({MODE_CHOICES[mode]})'
                + (" in scat.toml" if i == 0 else ""),
                fixes.set_field(FILE, ATTRIBUTION_KEY, mode),
            )
        )
    where = f"field `{ATTRIBUTION_KEY}`"
    return [
        ctx.problem(
            "SCAT-MODE-CONFIG", FILE, where, what, fixes.alternatives(options), on=ATTRIBUTION_KEY
        )
    ]


def _cap_config_problem(
    ctx: Ctx, layer: str, what: str, replacing: str | None, *, problem: str | None = None
):
    """One message of SCAT-CAP-CONFIG: `replacing` is the value as written when a line is to be replaced;
    `problem` is `missing` (no file) or `invalid-toml` (a file no TOML parser reads) for those two variants."""
    n = len(ctx.by_type[layer])
    least = f", so choose at least {n}" if n >= 1 else ""
    slot = "<number you choose>"
    choose = f"choose a whole number of 1 or more (the vault has {n} {layer} pages now{least})"
    if problem == "invalid-toml":
        # no edit is exact: the text the parser stopped at is the coder's file, and an added line would not mend it
        fix = fixes.single(
            fixes.option(
                "manual",
                "repair scat.toml by hand where the parser stopped (line and column are in the message) so "
                "that it is valid TOML; then run the check again, which names any cap that is still "
                f"unusable; a cap is `{layer} = <number you choose>` under `[caps]`, and {choose}",
            )
        )
    else:
        verb = (
            f"replace the line `{layer} = {replacing}` under `[caps]` with"
            if replacing
            else "create scat.toml with a `[caps]` table holding the line"
            if problem == "missing"
            else "add the line"
        )
        where = "" if problem == "missing" else " in `[caps]` in scat.toml"
        fix = fixes.single(
            fixes.option(
                "slot",
                f"{verb} `{layer} = {slot}` (author){where}; {choose}",
                fixes.set_field(FILE, cap_field(layer), slot, author_slot=slot),
            )
        )
    return ctx.problem(
        "SCAT-CAP-CONFIG", FILE, f"field `{cap_field(layer)}`", what, fix, on=cap_field(layer)
    )


@vault_rule
def cap_config(ctx: Ctx):
    """The file is there and valid TOML, `caps` is a table, and each cap it sets is a whole number of 1 or more.
    A cap is optional: a layer with no entry has none."""
    cfg = ctx.vault.config
    if cfg.problem is not None:
        value = cfg.detail if cfg.problem == "bad-value" else None
        what = {
            "missing": "the file is missing",
            "invalid-toml": f"the file is not valid TOML: {cfg.detail}",
            "bad-value": f"the value `{value}` is not a TOML integer of 1 or more",
        }[cfg.problem]
        return [_cap_config_problem(ctx, FIRST, what, value, problem=cfg.problem)]
    return [
        _cap_config_problem(
            ctx,
            layer,
            f"the value `{_written(ctx, layer)}` is not a TOML integer of 1 or more",
            _written(ctx, layer),
        )
        for layer in CAP_LAYERS
        if layer in cfg.caps_bad
    ]


def _old_cap_key(path) -> bool:
    try:
        return "stakeholder_group_cap" in tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError):
        return False


@vault_rule
def old_shape(ctx: Ctx):
    """A vault that still names the S layer `group` is refused, and the fix is the migration (nothing reads it)."""
    root = ctx.vault.root
    found = []
    if (root / "group").is_dir():
        found.append("the folder `group/`")
    if any(p.type == "group" for p in ctx.vault.pages):
        found.append("pages of `type: group`")
    if (root / "index" / "group.base").is_file():
        found.append("the index file `index/group.base`")
    if (root / FILE).is_file() and _old_cap_key(root / FILE):
        found.append("the key `stakeholder_group_cap` in scat.toml")
    if not found:
        return []
    what = (
        "the vault is in the old shape, which names the stakeholder layer `group`: it has "
        + ", ".join(found)
    )
    fix = fixes.single(
        fixes.run_option(
            fixes.migrate_stakeholder(),
            "run ",
            " once; it renames the folder, the page types, the index file and the cap, and nothing else",
        )
    )
    return [ctx.problem("SCAT-OLD-SHAPE", FILE, "vault shape", what, fix)]


@vault_rule
def cap(ctx: Ctx):
    """A layer with more pages than its cap: one warning for each such layer, never an error."""
    out = []
    for layer in CAP_LAYERS:
        # a cap counts top-level nodes: a node with a `broader` node is already clustered under it
        every = ctx.by_type[layer]
        cap_value, pages = ctx.vault.config.caps.get(layer), top_level(ctx, every)
        n = len(pages)
        top = "top-level " if n < len(every) else ""
        if cap_value is None or n <= cap_value:
            continue
        names = ", ".join(sorted(p.name for p in pages))
        if layer == CAP_KEY:
            merge = (
                f"cluster {n - cap_value} stakeholder(s) into the others, by shared standpoint: move their "
                "standpoints into another stakeholder's `description`, change every link to them to point "
                "at that stakeholder, and delete those pages"
            )
            why = "the cap protects against identifying individuals, "
            noun = "stakeholders"
        else:
            merge = (
                f"synthesise {n - cap_value} {layer} page(s) into the others, by what they share: move "
                f"what they say into another {layer} page's `description`, change every link to them to "
                "point at that page, and delete those pages"
            )
            why = ""
            noun = f"{layer} pages"
        fix = fixes.alternatives(
            [
                FixOption("manual", merge),
                fixes.option(
                    "exact",
                    f"or, only if the plan allows more {noun}, write `{layer} = {n}` under "
                    f"`[caps]` in scat.toml ({why}a cap is a planning figure, and the organiser revisits "
                    "it with the plan)",
                    fixes.set_field(FILE, cap_field(layer), n),
                ),
            ]
        )
        what = (
            f"the vault holds {n} {top}{layer} pages, over the cap of {cap_value}: {names}. A cap is an "
            "upper bound and a planning figure, not a target: fewer nodes is better, and nobody adds "
            "nodes to reach a cap"
        )
        out.append(
            ctx.problem(
                "SCAT-CAP", FILE, f"field `{cap_field(layer)}`", what, fix, on=cap_field(layer)
            )
        )
    return out
