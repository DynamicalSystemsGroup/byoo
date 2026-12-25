#!/usr/bin/env bash
# The agent users' sandbox: run a command with reads denied by default (UC-25: a user reads only the
# documents they are given, never the source, the tests or anyone's notes).
#
#   sandbox.sh [--client SOURCE] [--keep] -- COMMAND [ARG...]
#   sandbox.sh --check     say which mechanism; exit 3 if no sandbox can be made
#
# It takes no folder from its caller. It makes a fresh working folder and a fresh home (mktemp), copies the
# client SOURCE (a file or a folder) into the home, and runs COMMAND in the working folder with HOME and TMPDIR
# naming the home and SANDBOX_CLIENT naming the copy. Before the command starts, its first lines on standard
# error name them:
#   sandbox.sh: working folder <path>
#   sandbox.sh: home <path>
#   sandbox.sh: client <path>          (with --client only)
# A run puts the brief in the working folder after reading the first line, before its agent reads it (or
# gives it on the command's standard input); with --keep both folders stay after the run, for the record,
# and the caller removes them (their parent folder); without it the sandbox removes the one folder it made
# for them, and nothing else, when the command ends.
#
# The command, and every process it starts, reads only those two folders and the system's libraries and
# tools (the lists below). Every other folder is denied: the repository's checkouts, ~/.claude and every
# scratch folder among them. Every file the caller left open, past standard input, output and error, is
# closed first. The network is not limited.
#
# SOURCE is the one path read outside the sandbox, once, to copy it in. A source that is, holds or sits inside
# a denied place is refused, as a defence: every checkout of the repository (every worktree git lists for the
# checkout this script is in), ~/.claude, a scratch folder (/tmp/claude-*), the home ($HOME) or /.
#
# Exit status: the command's; 2 for a usage error or a refused source, before anything runs; 3 where no
# mechanism works. The mechanism is the system's own: sandbox-exec on macOS (a profile that denies every
# read, then allows the paths below), bwrap (bubblewrap) on Linux (a new root holding only those paths).
set -euo pipefail

usage="usage: sandbox.sh [--client SOURCE] [--keep] -- COMMAND [ARG...] | sandbox.sh --check"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
own="$(cd "${here}/../.." && pwd -P)"

# macOS: what the system's tools read. Each entry, and why:
#   /usr /bin /sbin      the system's tools and libraries
#   /System              the system's frameworks and the loader's shared cache
#   /private/var/select  where /bin/sh finds the shell it runs
#   /private/etc         the system's configuration (hosts, certificates) a networked client reads
#   /dev                 the null device and the terminal
# and, each literal (the entry itself, nothing below it):
#   / /etc /var /private /private/var   the root folder (the loader reads it to start any program), the
#                        root's links into /private and the folders they pass through (the name resolver
#                        follows them: without them no host name resolves and the network is closed)
MAC_SYSTEM=(/usr /bin /sbin /System /private/var/select /private/etc /dev)
MAC_LITERAL=(/ /etc /var /private /private/var)
# Linux: the same, bound read-only where they exist (/lib and /lib64 hold the libraries, /etc the
# configuration, /run/systemd/resolve the name resolver's file that /etc/resolv.conf often links to, so the
# network stays open); /dev, /proc and /tmp are bwrap's own, fresh and empty of the host's processes and
# files. Its own process namespace (--unshare-pid) and a new session (--new-session: no writing to the
# caller's terminal); the network namespace is the host's. Not run on the machine this was written on
# (macOS); Linux with bwrap runs it.
LINUX_SYSTEM=(/usr /bin /sbin /lib /lib64 /etc /run/systemd/resolve)

quoted() {
  local q="${1//\\/\\\\}"
  printf '"%s"' "${q//\"/\\\"}"
}

profile() { # the macOS profile allowing reads of the paths given, besides the system's
  local p="(version 1) (allow default) (deny file-read*) (allow file-read*"
  local path
  for path in "${MAC_LITERAL[@]}"; do
    p+=" (literal $(quoted "${path}"))"
  done
  for path in "${MAC_SYSTEM[@]}" "$@"; do
    p+=" (subpath $(quoted "${path}"))"
  done
  printf '%s)' "${p}"
}

bwrap_system() { # bwrap's arguments for the system's paths and its own /dev, /proc and /tmp
  local path
  printf '%s\0' --unshare-pid --new-session --proc /proc --dev /dev --tmpfs /tmp
  for path in "${LINUX_SYSTEM[@]}"; do
    printf '%s\0' --ro-bind-try "${path}" "${path}"
  done
}

mechanism=""
system=()
if command -v sandbox-exec >/dev/null 2>&1 && sandbox-exec -p "$(profile)" /usr/bin/true 2>/dev/null; then
  mechanism="sandbox-exec"
elif command -v bwrap >/dev/null 2>&1; then
  while IFS= read -r -d '' a; do system+=("${a}"); done < <(bwrap_system)
  if bwrap "${system[@]}" true 2>/dev/null; then
    mechanism="bwrap"
  fi
fi
no_sandbox="sandbox.sh: no sandbox on this machine (neither sandbox-exec nor a working bwrap)"

if [ "${1-}" = "--check" ]; then
  [ -n "${mechanism}" ] || {
    echo "${no_sandbox}" >&2
    exit 3
  }
  echo "mechanism: ${mechanism}"
  exit 0
fi

refuse() {
  echo "sandbox.sh: $1. ${usage}" >&2
  exit 2
}
resolved() { # the physical path of an existing file or folder
  if [ -d "$1" ]; then
    (cd "$1" && pwd -P)
  else
    printf '%s/%s' "$(cd "$(dirname "$1")" && pwd -P)" "$(basename "$1")"
  fi
}
denied_places() { # every denied place that exists, resolved, one per line
  local line path
  while IFS= read -r line; do
    case "${line}" in
      "worktree "*)
        path="${line#worktree }"
        [ ! -d "${path}" ] || resolved "${path}"
        echo
        ;;
    esac
  done < <(git -C "${own}" worktree list --porcelain 2>/dev/null || true)
  resolved "${own}"
  echo
  for path in "${HOME-}" "${HOME-}/.claude" /tmp/claude-* /private/tmp/claude-*; do
    if [ -n "${path}" ] && [ -e "${path}" ]; then
      resolved "${path}"
      echo
    fi
  done
}

client="" keep=0
while [ "$#" -gt 0 ]; do
  case "$1" in
    --client)
      [ "$#" -ge 2 ] || refuse "--client needs a source"
      [ -e "$2" ] || refuse "the client source $2 does not exist"
      client="$(resolved "$2")"
      shift 2
      ;;
    --keep)
      keep=1
      shift
      ;;
    --)
      shift
      break
      ;;
    *) refuse "the command follows -- (no working folder is taken: the sandbox makes its own)" ;;
  esac
done
[ "$#" -ge 1 ] || refuse "a command is needed after --"

if [ -n "${client}" ]; then
  [ "${client}" != "/" ] || refuse "the client source / holds every denied place"
  while IFS= read -r place; do
    [ -n "${place}" ] || continue
    case "${client}/" in
      "${place}/"*) refuse "the client source ${client} is or sits inside ${place}" ;;
    esac
    case "${place}/" in
      "${client}/"*) refuse "the client source ${client} holds ${place}" ;;
    esac
  done < <(denied_places)
fi
# The refusals say "the client source" first: a reader can tell them from the command's own errors.
[ -n "${mechanism}" ] || {
  echo "${no_sandbox}" >&2
  exit 3
}

made="$(mktemp -d "${TMPDIR:-/tmp}/sandbox.XXXXXX")"
root="$(resolved "${made}")"
work="${root}/work"
home="${root}/home"
mkdir "${work}" "${home}"
echo "sandbox.sh: working folder ${work}" >&2
echo "sandbox.sh: home ${home}" >&2
copy=""
if [ -n "${client}" ]; then
  copy="${home}/$(basename "${client}")"
  cp -R "${client}" "${copy}"
  echo "sandbox.sh: client ${copy}" >&2
fi

# Close every descriptor the caller left open past 0, 1 and 2 (bash's own script descriptor, 255, is closed
# when a program starts).
for fd in $(ls /dev/fd 2>/dev/null); do
  case "${fd}" in
    0 | 1 | 2 | 255 | *[!0-9]*) ;;
    *) eval "exec ${fd}<&-" ;;
  esac
done

cd "${work}"
status=0
case "${mechanism}" in
  sandbox-exec)
    HOME="${home}" TMPDIR="${home}" SANDBOX_CLIENT="${copy}" \
      sandbox-exec -p "$(profile "${work}" "${home}")" "$@" || status=$?
    ;;
  bwrap)
    bwrap "${system[@]}" --bind "${work}" "${work}" --bind "${home}" "${home}" \
      --setenv HOME "${home}" --setenv TMPDIR "${home}" --setenv SANDBOX_CLIENT "${copy}" \
      --chdir "${work}" -- "$@" || status=$?
    ;;
esac
cd /
# Remove only the folder mktemp made above, and only when it still has the name mktemp gave it.
if [ "${keep}" -eq 0 ]; then
  case "${made##*/}" in
    sandbox.??????) rm -r -f -- "${made}" ;;
  esac
fi
exit "${status}"
