"""What a rule sees: the vault, plus the lookups the rules share. Reading only; nothing here writes."""

import re
from collections import defaultdict
from collections.abc import Callable

from byoo.coupling import overlay

from scat_tools import coupling
from scat_tools.checks.problem import BY_STATUS, SEVERITY, Problem
from scat_tools.fix import Fix
from scat_tools.graph import TableReading, read_table
from scat_tools.tbox import INDEX_TYPE, TBOX
from scat_tools.vault import Page, Vault

PAGE_RULES: list[Callable[["Ctx", Page], list[Problem]]] = []
VAULT_RULES: list[Callable[["Ctx"], list[Problem]]] = []

# Rules in the catalogue that are not implemented here, and why: none. A rule is added by writing a function
# in a module of this package, decorating it with @page_rule or @vault_rule, and importing the module in
# `checks/run.py`.
DEFERRED: dict[str, str] = {}

# The page types a Markdown file can have: every TBox type but `index` (a generated Base). The link page has no status.
_PAGE_KINDS = {k for k in TBOX.page_types if k != INDEX_TYPE}
# the layers in order, then the others (the catalogue's order: stakeholder, concern, affordance, technology, narrative)
PAGE_TYPES: tuple[str, ...] = (
    *(k for k in TBOX.layers if k in _PAGE_KINDS),
    *sorted(_PAGE_KINDS - set(TBOX.layers)),
)
NODE_TYPES: tuple[str, ...] = TBOX.layers  # the four layers, in order
NARRATIVE: str = TBOX.table_type.slug


def page_rule(fn):
    """Register a rule that reports on one page (it may read others)."""
    PAGE_RULES.append(fn)
    return fn


def vault_rule(fn):
    """Register a rule that reports on the vault (SCAT-CAP, SCAT-CAP-CONFIG)."""
    VAULT_RULES.append(fn)
    return fn


class Ctx:
    def __init__(self, vault: Vault, as_done: Page | None = None):
        self.vault = vault
        # The page judged as it would stand at the top status (catalogue section 5) is the base's hypothetical
        # status (PC-19): (the page, the top of the status set). The argument keeps its name for the callers.
        self.hypothetical: tuple[str, str] | None = (
            None if as_done is None else (as_done.path, coupling.TOP)
        )
        if self.hypothetical is not None:
            # the base admits the status
            coupling.EVALUATOR.evaluate((), None, as_if=self.hypothetical)
        self.whole = False  # True when the whole vault is being checked
        self.focus: Page | None = None  # the page a page or neighborhood check is of
        self._lines: dict[str, list[str]] = {}
        self._tables: dict[str, TableReading] = {}
        self._row_layers: dict[str, set[str]] | None = None
        self.by_type: dict[str, list[Page]] = defaultdict(list)
        for p in vault.pages:
            if p.type_key in PAGE_TYPES:
                self.by_type[p.type_key].append(p)
        self.typeless: dict[str, str] = {}  # name -> path of a `.md` file that is not a page
        for path in vault.non_pages:
            self.typeless.setdefault(path.rsplit("/", 1)[-1].removesuffix(".md"), path)
        self.taken = {n.lower() for n in vault.by_name} | {n.lower() for n in self.typeless}
        self._by_path = {p.path: p for p in vault.pages}

    # problems

    def problem(
        self,
        rule: str,
        file: str,
        where: str,
        what: str,
        fix: str | Fix,
        *,
        line: int | None = None,
        column: int | None = None,
        pos: int = 0,
        target: str = "",
        field: str = "",  # a sort-key tail; the front-matter field's name when `on` is given
        on: str | None = None,  # the front-matter field the problem is about
    ) -> Problem:
        data = Fix.legacy(fix) if isinstance(fix, str) else fix
        return Problem(
            rule,
            self.severity(rule, file),
            file,
            where,
            what,
            data.render(),
            line,
            column,
            (pos, target, field or on or ""),
            fix_data=data,
            field=on,
        )

    def severity(self, rule: str, file: str) -> str:
        """The rule's severity; for a rule marked by status, the tier its ladder gives at the status of the page
        at `file` (`coupling.ini`); where that status is not read, the least strict tier."""
        fixed = SEVERITY[rule]
        if fixed != BY_STATUS:
            return fixed
        page = self._by_path.get(file)
        tier = None if page is None else self._tier(rule, page)
        return coupling.NOT_JUDGED_TIER if tier is None else tier

    def _tier(self, rule: str, page: Page) -> str | None:
        """The tier the evaluator gives a finding of `rule` on `page` at the status read for it: None when the
        status is missing or invalid, or the declarations are silent at it. The hypothetical status, when one is
        held, is handed to the evaluator."""
        status = self.status_of(page)
        if status is None:
            return None
        return coupling.tier_judged(rule, page.path, status, self.hypothetical)

    # pages

    def page(self, name: str) -> Page | None:
        """The page of that name, when there is exactly one."""
        pages = self.vault.by_name.get(name, ())
        return pages[0] if len(pages) == 1 else None

    def type_of(self, name: str) -> str | None:
        """The page type of the page named `name`: None when it has none, is unreadable or is ambiguous."""
        p = self.page(name)
        return self.type_key(p) if p else None

    def names_of_type(self, *types: str) -> list[str]:
        return sorted({p.name for t in types for p in self.by_type[t]}, key=lambda s: s.encode())

    def shares_name(self, page: Page) -> bool:
        """Whether another `.md` file has this page's name, compared without regard to case."""
        low = page.name.lower()
        others = [p for p in self.vault.pages if p is not page and p.name.lower() == low]
        return bool(others) or low in {n.lower() for n in self.typeless}

    # what the cascade guard asks (catalogue section 1)

    @staticmethod
    def type_key(page: Page) -> str | None:
        """The page's `type` when it is one of the page types of a Markdown page."""
        return page.type_key if page.type_key in PAGE_TYPES else None

    @classmethod
    def typed(cls, page: Page) -> bool:
        """Readable frontmatter and a valid `type`: a source for rules that need the type."""
        return page.frontmatter_error is None and cls.type_key(page) is not None

    def is_narrative(self, page: Page) -> bool:
        return self.typed(page) and page.type_key == NARRATIVE

    def status_of(self, page: Page) -> str | None:
        """The status the status rules read: None when missing or invalid (they then say nothing).

        The page judged under the hypothetical status reads that status whatever it says (section 5): the base's
        substitution, a view over the recorded status; nothing is written.
        """
        if self.hypothetical is None:
            return self._recorded(page)
        return overlay(lambda _record: self._recorded(page), *self.hypothetical)(page.path)

    @staticmethod
    def _recorded(page: Page) -> str | None:
        s = page.status
        return s if isinstance(s, str) and s in TBOX.statuses else None

    def by_status(self, page: Page, rule: str) -> str | None:
        """`rule` (a condition whose severity follows status) for the page: itself, or None when the page's status is
        missing or invalid (the status error is the page's, once) or the rule's declarations are silent at it."""
        return None if self._tier(rule, page) is None else rule

    # the file as written (the reader keeps parsed values, not text)

    def file_lines(self, path: str) -> list[str]:
        if path not in self._lines:
            text = (self.vault.root / path).read_bytes().decode("utf-8", errors="replace")
            self._lines[path] = re.split(r"\r\n|\n", text.removeprefix("﻿"))
        return self._lines[path]

    def lines(self, page: Page) -> list[str]:
        return self.file_lines(page.path)

    def current(self, page: Page, key: str) -> str:
        """`<current>`: the text after the colon of the key's line, as written."""
        n = page.field_lines.get(key)
        if n is None:
            return ""
        return self.lines(page)[n - 1].split(":", 1)[-1].strip()

    def pos(self, page: Page, key: str | None) -> int:
        return page.field_lines.get(key, 0) if key else 0

    # a narrative's table (page contracts 4)

    def reading(self, page: Page) -> TableReading | None:
        """The table of a narrative as the loader reads it; None for a page that tells no table (not a narrative)."""
        if not self.is_narrative(page):
            return None
        if page.path not in self._tables:
            self._tables[page.path] = read_table(page.body.split("\n"), page.body_line)
        return self._tables[page.path]

    def body_text(self, page: Page, line: int) -> str:
        """The body line at file line `line`, as written (LF; the table reader's lines)."""
        return page.body.split("\n")[line - page.body_line]

    @property
    def row_layers(self) -> dict[str, set[str]]:
        """For each name some row end of the vault names: the layers (node types) those rows fix for it."""
        if self._row_layers is None:
            found: dict[str, set[str]] = defaultdict(set)
            for p in self.by_type[NARRATIVE]:
                reading = self.reading(p)
                for row in reading.table.rows if reading and reading.table else ():
                    et = TBOX.edge_types.get(row.edge_type or "")
                    if et is None or not row.well_formed:
                        continue
                    for target, layer in (
                        (row.from_target, et.from_type),
                        (row.to_target, et.to_type),
                    ):
                        if target and layer:
                            found[target].add(layer)
            self._row_layers = dict(found)
        return self._row_layers

    def row_ends(self, page: Page) -> set[tuple[int, int]]:
        """(file line, column) of the first character of every `from` and `to` cell of the rows read: the links
        there are row ends, graded by the end rules and not by SCAT-LINK-DANGLING-BODY."""
        reading = self.reading(page)
        if reading is None or reading.table is None:
            return set()
        spots = set()
        for row in reading.table.rows:
            for holds in ("from", "to"):
                cell = row.cell(holds)
                if cell is not None:
                    spots |= {
                        (cell.line, c) for c in range(cell.column, cell.column + len(cell.raw))
                    }
        return spots


__all__ = [
    "DEFERRED",
    "NARRATIVE",
    "NODE_TYPES",
    "PAGE_RULES",
    "PAGE_TYPES",
    "VAULT_RULES",
    "Ctx",
    "page_rule",
    "vault_rule",
]
