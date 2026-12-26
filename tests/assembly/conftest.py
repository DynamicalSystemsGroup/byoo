"""Fixtures the assembly tests share.

`outcomes`: what each job of `declared_flags_support` gave for each group, held for the session. Each job runs
in a child process with a time limit (`declared_flags_support.outcome`), so the two files that read them
(`test_declared_flag_text_kinds.py`, `test_declared_place_words.py`) run each job once, not once per test; the
fixture holds the results and gives them back when the session ends, where a cache on the helper would have kept
them in the module for whatever imported it next.
"""

import declared_flags_support as dfs
import pytest


@pytest.fixture(scope="session")
def outcomes():
    held: dict[tuple[str, str], dict | list | str] = {}

    def outcome(job: str, group: str) -> dict | list | str:
        if (job, group) not in held:
            held[job, group] = dfs.outcome(job, group)
        return held[job, group]

    yield outcome
    held.clear()
