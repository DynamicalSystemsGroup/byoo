"""Limits of the platforms the tests run on, named once so a test's sizes say what they test.

`MAX_ARG_STRLEN` is the most bytes one element of a program's argument list may hold on Linux, its
terminating zero included: 32 pages of 4096 bytes, 131072 bytes. Its source is the Linux kernel's
`include/uapi/linux/binfmts.h` (`#define MAX_ARG_STRLEN (PAGE_SIZE * 32)`), and execve(2), section "Limits on
size of arguments and environment": a longer argument makes `exec` fail with E2BIG, which Python raises as
`OSError: [Errno 7] Argument list too long`. macOS allows far more for one argument (it bounds only the whole
list, `ARG_MAX`), so a test that passes there can still fail on Linux; a test that spawns a program keeps every
argument within this limit.
"""

from __future__ import annotations

MAX_ARG_STRLEN = 32 * 4096
"""The most bytes one argument may hold on Linux (32 pages of 4096 bytes), its terminating zero included."""
