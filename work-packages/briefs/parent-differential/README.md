# The parent differential (shared tool)

For a unit that judges the KIND of what a public entry is handed (the hand-built-kind units: A14e, A14f, A14g,
A14h, and any after them). Four units narrowed legitimate input on 23 Dec; the rule (ACE, PM): **the accept-tests
come from a differential of the parent over a shape matrix BEFORE the fix is written.**

1. Write `cases.py` (see `cases_example.py`): one case per shape of value an honest caller could hand the entry
   (every iterable kind, duck objects with instance-attribute methods (`SimpleNamespace`), pairs, falsy values, str
   kinds and subclasses of the standard kinds, `None`) and the hostile ones.
2. Run `differential.py` (usage in its docstring): parent revision vs the head's worktree, real scratch copy of the
   parent (it checks `byoo.__file__`: a worktree venv has an editable install of its own tree).
3. Every case the parent ACCEPTED (ran with a result) is an ACCEPT-TEST of the unit: it passes at the parent and
   must pass at the head. Red commit first: the accept-tests that fail at the head's fix-in-progress.
4. A difference that is only a bounded text or an exception class that SUBCLASSES the old one is intended; any other
   difference is a narrowing and is fixed (the ACE rule: a legitimate input is never narrowed).
