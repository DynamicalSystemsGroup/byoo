"""The command's boundary: whatever a person types, the command answers in bounded printable lines and never
raises.

- The parser's own messages (an unknown record type or subcommand, a value outside a field's choices, an extra
  positional argument, an unknown option) are at most the bound of a text and print a name as one escaped line
  (SN-22, the record-name half, through `main`), written whole by `byoo.shown` (each message runs the combined
  hostile text; every hostile text runs once at the formatter itself); the list of names an invalid choice offers
  is capped.
- `--since` and `--vault` may hold what the file system or the process cannot (a name too long, a NUL, a lone
  surrogate, a name git lists that is not UTF-8): a refusal, one bounded line, the exit status the command already
  uses for that, and no exception.
- A fork's heads are listed in one order whatever the hash seed.
"""

from __future__ import annotations

import io
import os
import subprocess
import sys
import textwrap
import unicodedata
from datetime import UTC, datetime

import pytest
from support.hostile import TAG, bypassed, combined, formatter_spy

from byoo.records import Declaration, KindRegistry, KindSpec
from byoo.records import command as cmd
from byoo.records.kinds import TEXT
from byoo.shown import TEXT_BOUND, shown_name

BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")


def printable_line(text: str) -> bool:
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


def go(*argv: str, **more) -> tuple[int, str, str]:
    """`main` with every source injected; an exception out of it is a failure of the test, not an error."""
    out, err = io.StringIO(), io.StringIO()
    try:
        code = cmd.main(
            list(argv),
            env=more.pop("env", {}),
            git_config=lambda key: None,
            os_user=lambda: "osuser",
            clock=lambda: datetime(2026, 1, 1, tzinfo=UTC),
            stdout=out,
            stderr=err,
            **more,
        )
    except Exception as raised:  # noqa: BLE001 (the test reports what escaped)
        pytest.fail(f"main raised {type(raised).__name__}: {str(raised)[:100]!r}")
    return code, out.getvalue(), err.getvalue()


def one_line(text: str, lines: int = 1) -> None:
    assert text.count("\n") == lines, text.count("\n")
    for line in text.split("\n"):
        assert len(line) <= TEXT_BOUND, len(line)
        assert printable_line(line), repr(line[:80])


# ---- the parser's messages

# one case per message: the combined text (this file's astral case, five thousand astral characters, was cut, not
# shown unchanged, so it is not kept)
HOSTILE = {"combined": combined()}


def messages(vault: str, name: str) -> dict[str, list[str]]:
    return {
        "unknown record type": [name, "--vault", vault],
        "unknown option": ["check", "--vault", vault, "--" + name],
        "unknown option, a value": ["check", "--vault", vault, "--bogus", name],
        "extra positional": ["check", "--vault", vault, name],
        "extra positional on a kind": ["sign-off", "--vault", vault, "--over", "x", name],
        "value outside the choices": [
            "renaming", "--vault", vault, "--from", "a", "--to", "b", "--how", name,
        ],
    }  # fmt: skip


SHAPES = list(messages("v", "n"))


@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("key", HOSTILE)
def test_sn_22_the_commands_own_usage_errors_show_a_hostile_name_as_one_bounded_printable_line(
    tmp_path, key, shape
):
    """SN-22 (the record-name half, through `main`): an unknown record type, option, argument or choice that holds
    a newline, an escape, a NUL, bidirectional controls, a lone surrogate, an astral character and 10^6 characters
    is printed through the formatter as one escaped line within the bound; the exit status is the usage status."""
    name = HOSTILE[key]
    code, out, err = go(*messages(str(tmp_path), name)[shape])
    assert code == cmd.EXIT_USAGE
    assert out == ""
    assert len(err) < 3 * TEXT_BOUND, len(err)
    for line in err.split("\n"):
        assert printable_line(line), repr(line[:80])
        assert len(line) <= TEXT_BOUND, len(line)
    error_lines = [ln for ln in err.split("\n") if ": error: " in ln]
    assert len(error_lines) == 1, err[:300]
    assert shown_name(name[:20]) in error_lines[0]


@pytest.mark.parametrize("shape", SHAPES)
def test_each_usage_error_is_written_whole_by_the_formatter(tmp_path, shape, monkeypatch):
    """The routing check: the message of the error line is, whole and alone, a text the formatter returned (marked
    by the spy) of a message that holds the name, and the rest of what the command printed holds no trace of it."""
    name = HOSTILE["combined"]
    formatter_spy(monkeypatch)
    returned: list[str] = []
    real = cmd.bounded_text
    monkeypatch.setattr(
        cmd, "bounded_text", lambda text: returned.append(real(text)) or returned[-1]
    )
    _code, _out, err = go(*messages(str(tmp_path), name)[shape])
    (line,) = [ln for ln in err.split("\n") if ": error: " in ln]
    message = line.split(": error: ", 1)[1]
    assert message.startswith(TAG) and message in returned, ascii(line[-300:])
    assert "n" * 16 in message and not bypassed(err.replace(message, ""), name), ascii(err[:400])


def test_a_usage_error_with_an_ordinary_name_reads_as_it_always_did():
    code, _, err = go("nonsense", "--vault", "v")
    assert code == cmd.EXIT_USAGE
    assert (
        "error: argument subcommand: invalid choice: 'nonsense' (choose from init, check, " in err
    )
    assert "sign-off" in err and "more" not in err
    code, _, err = go("check", "--vault", "v", "--bogus")
    assert err.rstrip().endswith("error: unrecognized arguments: --bogus")


def test_the_choices_an_invalid_choice_offers_are_capped_for_a_registry_of_thousands():
    kinds = KindRegistry([KindSpec(f"K{i}", required={"x": TEXT}) for i in range(2000)])
    code, _, err = go("nope", "--vault", "v", declaration=Declaration(kinds=kinds))
    assert code == cmd.EXIT_USAGE
    assert len(err) < 3 * TEXT_BOUND, len(err)
    assert "(choose from init, check, k0, k1, " in err and "k47 and 1952 more)" in err
    code, _, err = go("--vault", "v", declaration=Declaration(kinds=kinds))
    assert code == cmd.EXIT_USAGE and len(err) < 3 * TEXT_BOUND, len(err)


# ---- `--since` and `--vault`: what a name may hold


def a_repository(path):
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True, capture_output=True)
    return path


SINCE = {"nul": "a\x00b", "surrogate": "\ud800x", "too long": "x" * 300, "newline": "a\nb"}


@pytest.mark.parametrize("key", SINCE)
def test_a_since_the_process_cannot_pass_to_git_is_no_such_ref(tmp_path, key):
    vault = a_repository(tmp_path / "v")
    code, _out, err = go("check", "--vault", str(vault), "--since", SINCE[key])
    assert code == cmd.EXIT_SINCE, (code, err[:200])
    one_line(err)
    assert "[no-such-ref]" in err


@pytest.mark.parametrize("key", ["nul", "surrogate", "too long"])
def test_a_since_in_no_repository_is_refused_the_same_way(tmp_path, key):
    code, _out, err = go("check", "--vault", str(tmp_path), "--since", SINCE[key])
    assert code == cmd.EXIT_SINCE, (code, err[:200])
    one_line(err)
    assert "[not-a-git-repository]" in err


VAULTS = {"component over 255": "x" * 300, "nul": "a\x00b", "surrogate": "\ud800"}


@pytest.mark.parametrize("key", VAULTS)
def test_a_vault_the_file_system_cannot_hold_is_refused_by_every_subcommand(
    tmp_path, monkeypatch, key
):
    monkeypatch.chdir(tmp_path)
    vault = VAULTS[key]
    code, out, err = go("init", "--vault", vault)
    assert code == cmd.EXIT_STORE, (code, out[:100], err[:100])
    one_line(err)
    assert err.startswith("store error: cannot make the store at ")
    code, out, err = go("check", "--vault", vault)
    assert code == cmd.EXIT_NO_STORE, (code, out[:100], err[:100])
    one_line(out)
    code, out, err = go("sign-off", "--vault", vault, "--over", "x")
    assert code == cmd.EXIT_REFUSED, (code, out[:100], err[:100])
    one_line(err)
    assert list(tmp_path.iterdir()) == []


# ---- a stand-in git: what git lists is shown, and a name that is not UTF-8 is a refusal


def stand_in_git(directory, listing: bytes, shows: bool = False):
    script = directory / "git"
    script.write_text(
        textwrap.dedent(f"""\
            #!{sys.executable}
            import sys
            args = sys.argv[1:]
            if args[:1] == ["-C"]:
                args = args[2:]
            if args[0] == "rev-parse":
                print(".git" if "--git-dir" in args else "0" * 40)
            elif args[0] == "ls-tree":
                sys.stdout.buffer.write({listing!r})
            elif args[0] == "show":
                sys.exit({0 if shows else 1})
            """),
        encoding="utf-8",
    )
    script.chmod(0o755)
    return {"PATH": str(directory)}


def test_a_name_git_lists_that_cannot_be_read_is_shown_as_one_escaped_line(tmp_path):
    listed = "a\x1b[31m\nb\u202e.ttl"
    env = stand_in_git(tmp_path, listed.encode() + b"\0")
    vault = tmp_path / "v"
    vault.mkdir()
    code, _out, err = go("check", "--vault", str(vault), "--since", "main", env=env)
    assert code == cmd.EXIT_SINCE, (code, err[:300])
    one_line(err)
    assert "a\\x1b[31m\\nb\\u202e.ttl could not be read" in err
    assert "[git-failed]" in err


def test_a_name_git_lists_that_is_not_utf_8_is_a_refusal_not_a_raise(tmp_path):
    env = stand_in_git(tmp_path, b"ok.ttl\0\xff\xfe.ttl\0")
    vault = tmp_path / "v"
    vault.mkdir()
    code, _out, err = go("check", "--vault", str(vault), "--since", "main", env=env)
    assert code == cmd.EXIT_SINCE, (code, err[:300])
    one_line(err)
    assert "[git-failed]" in err


# ---- a fork's heads are listed in one order whatever the hash seed

HEADS = """
from byoo.records import Record
from byoo.records.store import RecordStore

names = ["pear", "apple", "mango", "fig", "kiwi", "lime", "plum", "date"]
heads = tuple(Record("StatusChange", {"at": "2026-01-01T00:00:00+00:00", "subject": "s", "to": n}) for n in names)
record = Record("StatusChange", {"at": "2026-01-01T00:00:00+00:00", "subject": "s", "to": "x", "from": "nope"})
try:
    RecordStore._check_from(record, "s", heads)
except Exception as err:
    print(err.required)
    print(err.detail["heads"])
"""


def test_the_heads_a_from_refusal_lists_are_in_one_order_whatever_the_hash_seed():
    seen = []
    for seed in ("1", "2"):
        done = subprocess.run(
            [sys.executable, "-c", HEADS],
            env={**os.environ, "PYTHONHASHSEED": seed},
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert done.returncode == 0, done.stderr[-300:]
        seen.append(done.stdout)
    assert seen[0] == seen[1]
    assert "apple, date, fig, kiwi, lime, mango, pear, plum" in seen[0]
    assert "['apple', 'date', 'fig', 'kiwi', 'lime', 'mango', 'pear', 'plum']" in seen[0]
