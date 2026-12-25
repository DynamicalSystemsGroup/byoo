#!/usr/bin/env bash
# The agent users' sandbox: run a command with reads denied by default (UC-25: a user reads only the
# documents they are given, never the source, the tests or anyone's notes).
#
#   sandbox.sh [--client PATH] [--home DIR] WORKDIR COMMAND [ARG...]
#   sandbox.sh --check     say which mechanism and which checkouts; exit 3 if no sandbox can be made
#
# The command, and every process it starts, reads only:
#   - WORKDIR, its working folder, outside every checkout of the repository;
#   - its home: DIR if given (it must exist and be empty), else a fresh empty folder made here and removed
#     after; HOME and TMPDIR name it;
#   - the system's libraries and tools (the list below, per mechanism);
#   - PATH given with --client: the client it runs (a file or a folder), outside every checkout.
# Every other folder is denied, the checkouts of the repository, ~/.claude and every scratch folder among them.
# The network is not limited. A missing or misplaced WORKDIR, home or client is refused with exit 2 before
# anything runs; where no mechanism works, nothing runs and the exit is 3.
#
# The mechanism is the system's own: sandbox-exec on macOS (a profile that denies every read, then allows the
# paths above), bwrap (bubblewrap) on Linux (a new root holding only the paths above, its own process
# namespace and a fresh /proc). The checkouts are every worktree git lists for the checkout this script is in.
set -euo pipefail

usage="usage: sandbox.sh [--client PATH] [--home DIR] WORKDIR COMMAND [ARG...] | sandbox.sh --check"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
own="$(cd "${here}/../.." && pwd -P)"

checkouts=()
while IFS= read -r line; do
  case "${line}" in
    "worktree "*)
      path="${line#worktree }"
      [ -d "${path}" ] && checkouts+=("$(cd "${path}" && pwd -P)")
      ;;
  esac
done < <(git -C "${own}" worktree list --porcelain 2>/dev/null || true)
[ "${#checkouts[@]}" -gt 0 ] || checkouts=("${own}")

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
# files. The network namespace is the host's (no --unshare-net). Not run on the machine this was written on.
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
  p+=")"
  for path in "${checkouts[@]}"; do
    p+=" (deny file-write* (subpath $(quoted "${path}")))"
  done
  printf '%s' "${p}"
}

bwrap_system() { # bwrap's arguments for the system's paths and its own /dev, /proc and /tmp
  local path
  printf '%s\0' --unshare-pid --proc /proc --dev /dev --tmpfs /tmp
  for path in "${LINUX_SYSTEM[@]}"; do
    printf '%s\0' --ro-bind-try "${path}" "${path}"
  done
}

mechanism=""
if command -v sandbox-exec >/dev/null 2>&1 && sandbox-exec -p "$(profile)" /usr/bin/true 2>/dev/null; then
  mechanism="sandbox-exec"
elif command -v bwrap >/dev/null 2>&1; then
  system=()
  while IFS= read -r -d '' a; do system+=("${a}"); done < <(bwrap_system)
  # Not run on the machine this was written on (macOS); Linux with bwrap runs it.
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
  printf 'checkout: %s\n' "${checkouts[@]}"
  exit 0
fi

refuse() {
  echo "sandbox.sh: $1. ${usage}" >&2
  exit 2
}
outside() { # $1 (a resolved path) is outside every checkout, or the run is refused naming $2
  local checkout
  for checkout in "${checkouts[@]}"; do
    case "$1/" in
      "${checkout}/"*) refuse "the $2 $1 is inside the repository (${checkout})" ;;
    esac
  done
}
resolved() { # the physical path of an existing file or folder
  if [ -d "$1" ]; then
    (cd "$1" && pwd -P)
  else
    printf '%s/%s' "$(cd "$(dirname "$1")" && pwd -P)" "$(basename "$1")"
  fi
}

client="" home=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --client | --home)
      [ "$#" -ge 2 ] && [ -e "$2" ] || refuse "$1 needs a path that exists"
      if [ "$1" = "--client" ]; then client="$(resolved "$2")"; else home="$(resolved "$2")"; fi
      shift 2
      ;;
    *) break ;;
  esac
done
[ "$#" -ge 2 ] || refuse "a working folder and a command are needed"
[ -d "$1" ] || refuse "no working folder $1"
workdir="$(resolved "$1")"
shift
outside "${workdir}" "working folder"
[ -z "${client}" ] || outside "${client}" "client"
if [ -n "${home}" ]; then
  [ -d "${home}" ] && [ -z "$(ls -A "${home}")" ] || refuse "the home ${home} is not an empty folder"
  outside "${home}" "home"
fi
[ -n "${mechanism}" ] || {
  echo "${no_sandbox}" >&2
  exit 3
}

made=""
if [ -z "${home}" ]; then
  made="$(mktemp -d "${TMPDIR:-/tmp}/sandbox-home.XXXXXX")"
  home="$(resolved "${made}")"
fi
allowed=("${workdir}" "${home}")
[ -z "${client}" ] || allowed+=("${client}")

cd "${workdir}"
status=0
case "${mechanism}" in
  sandbox-exec)
    HOME="${home}" TMPDIR="${home}" sandbox-exec -p "$(profile "${allowed[@]}")" "$@" || status=$?
    ;;
  bwrap)
    binds=(--bind "${workdir}" "${workdir}" --bind "${home}" "${home}")
    [ -z "${client}" ] || binds+=(--ro-bind "${client}" "${client}")
    bwrap "${system[@]}" "${binds[@]}" --setenv HOME "${home}" --setenv TMPDIR "${home}" \
      --chdir "${workdir}" -- "$@" || status=$?
    ;;
esac
if [ -n "${made}" ]; then
  rm -rf -- "${made}"
fi
exit "${status}"
