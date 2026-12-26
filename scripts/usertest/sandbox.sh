#!/usr/bin/env bash
# The agent users' sandbox: run a command with reads denied by default (UC-25: a user reads only the
# documents they are given, never the source, the tests or anyone's notes).
#
#   sandbox.sh [--client SOURCE] [--keep] [--share FOLDER]... -- COMMAND [ARG...]
#   sandbox.sh --check     say which mechanism; exit 3 if no sandbox can be made
#
# It takes no folder from its caller. It makes a fresh working folder and a fresh home (mktemp, in the system's
# shared temporary folder: /private/tmp on macOS, /tmp on Linux, never where TMPDIR points), copies the
# client SOURCE (a file or a folder) into the home, and runs COMMAND in the working folder with HOME and TMPDIR
# naming the home and SANDBOX_CLIENT naming the copy. Before the command starts, its first lines on standard
# error name them:
#   sandbox.sh: working folder <path>
#   sandbox.sh: home <path>
#   sandbox.sh: client <path>          (with --client only)
#   sandbox.sh: shared <path>          (one for each --share)
# A run puts the brief in the working folder after reading the first line, before its agent reads it (or
# gives it on the command's standard input); with --keep both folders stay after the run, for the record,
# and the caller removes them (their parent folder); without it the sandbox removes the one folder it made
# for them, and nothing else, when the command ends.
#
# The command, and every process it starts, reads only those two folders and the system's libraries and
# tools (the lists below), and on macOS it sees the metadata, never a listing, of each folder on the way to
# its two, so that a shell can enter them (cd, mkdir -p). Every other folder is denied: the repository's
# checkouts, ~/.claude and every scratch folder among them. It writes only in those two folders and to the
# null device, the terminal and its own open files (/dev/fd); every other write is denied as reads are. Every
# file the caller left open, past standard input, output and error, is closed first. The network is not
# limited.
#
# SOURCE is the one path read outside the sandbox, once, to copy it in. A source that is, holds or sits inside
# a denied place is refused, as a defence: every checkout of the repository (every worktree git lists for the
# checkout this script is in), ~/.claude, a scratch folder (/tmp/claude-*), the home or /. The home is the
# account's, as the system's account records give it (dscl on macOS, getent on Linux), whatever HOME says;
# where HOME names another folder, that folder and its .claude are refused too.
#
# A shared FOLDER (--share) is read and written by the command beside its two folders, in place, so that a
# process outside the sandbox (a container's mount, say) reads what the command writes there while it runs. It
# must be an existing empty folder, and it is refused as a source is, except that it may sit inside a home
# (never be one): a container runtime shares the home's folders. Nothing else is opened by it: its neighbours
# and the folders above it stay denied (with macOS's sandbox-exec, their metadata is read, never a listing, as
# above; under bwrap the folders above it are bwrap's own empty folders, which can be listed but hold nothing
# of the caller's).
#
# A signal to the sandbox (an interrupt, a termination or a hang-up, to it or to its process group) stops
# the command's whole process group (the command runs in a group of its own), waits for it, removes the
# folder made for the run as above (unless --keep) and exits with 128 and the signal's number. An interrupt
# ignored when the sandbox starts (as a shell gives a command it starts in the background) stays ignored: a
# shell cannot trap a signal ignored at its start. A termination always stops the run and removes its folder
# as above; a caller that stops a run sends it TERM.
# On Linux the stop is bwrap's: TERM ends bwrap, and with it the command's pid namespace whole
# (--die-with-parent), so every process inside is killed at once, without a trap of the command's running, and
# every process the command left (detached or not) ends with the namespace, as it does when the command ends
# by itself. Runs are made on macOS, where the command's group is sent TERM and waited for as above.
#
# Exit status: the command's; 2 for a usage error or a refused source, before anything runs; 3 where no
# mechanism works; 128 and the signal's number after a signal. The mechanism is the system's own:
# sandbox-exec on macOS (a profile that denies every read and every write, then allows the paths below), bwrap
# (bubblewrap) on Linux (a new root holding only those paths, the system's read-only).
set -euo pipefail

usage="usage: sandbox.sh [--client SOURCE] [--keep] [--share FOLDER]... -- COMMAND [ARG...]"
usage+=" | sandbox.sh --check"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
own="$(cd "${here}/../.." && pwd -P)"

# macOS: what the system's tools read. Each entry, and why:
#   /usr /bin /sbin      the system's tools and libraries
#   /System              the system's frameworks and the loader's shared cache
#   /private/var/select  where /bin/sh finds the shell it runs
#   /private/etc         the system's configuration (hosts, certificates) a networked client reads
#   /dev                 the null device and the terminal
#   /Library/Developer/CommandLineTools   the command-line tools, which the system's shims (/usr/bin/python3
#                        among them) run
# and, each literal (the entry itself, nothing below it):
#   / /etc /var /private /private/var   the root folder (the loader reads it to start any program), the
#                        root's links into /private and the folders they pass through (the name resolver
#                        follows them: without them no host name resolves and the network is closed)
#   /private/var/db/xcode_select_link /Library /Library/Developer   the link naming the tools a shim runs,
#                        and the folders their path passes through
# Each is read only: writes stay denied there as everywhere outside the command's own folders. Besides
# these, the metadata (and only the metadata: never a listing) of each folder from / down to the working
# folder and the home, each literal (/private/tmp and the folder made for the run among them): /bin/sh's cd
# and mkdir -p look at each folder on the way down, and without them they fail ("Not a directory").
MAC_SYSTEM=(/usr /bin /sbin /System /private/var/select /private/etc /dev /Library/Developer/CommandLineTools)
MAC_LITERAL=(/ /etc /var /private /private/var /private/var/db/xcode_select_link /Library /Library/Developer)
# Linux: the same, bound read-only where they exist (/lib and /lib64 hold the libraries, /etc the
# configuration, /run/systemd/resolve the name resolver's file that /etc/resolv.conf often links to, so the
# network stays open); only the working folder and the home are bound writable; /dev, /proc and /tmp are
# bwrap's own, fresh and empty of the host's processes and files, and gone when the command ends. Its own
# process namespace (--unshare-pid), a new session (--new-session: no writing to the caller's terminal), and
# ended with bwrap (--die-with-parent: when a signal stops bwrap, every process inside goes with it); the
# network namespace is the host's. Not run on the machine this was written on (macOS); Linux with bwrap
# runs it.
LINUX_SYSTEM=(/usr /bin /sbin /lib /lib64 /etc /run/systemd/resolve)

quoted() {
  local q="${1//\\/\\\\}"
  printf '"%s"' "${q//\"/\\\"}"
}

# macOS: what any process writes besides its own folders: the null device, the terminal and its own open
# files (/dev/fd, where a command names its standard output or error by path).
MAC_WRITE_LITERAL=(/dev/null /dev/tty)
MAC_WRITE=(/dev/fd)

profile() { # the macOS profile allowing reads and writes of the paths given, besides the system's
  local p="(version 1) (allow default) (deny file-read*) (allow file-read*"
  local path
  for path in "${MAC_LITERAL[@]}"; do
    p+=" (literal $(quoted "${path}"))"
  done
  for path in "${MAC_SYSTEM[@]}" "$@"; do
    p+=" (subpath $(quoted "${path}"))"
  done
  p+=")"
  local up=() # the metadata of each folder above the paths given, from / down (each literal)
  for path in "$@"; do
    while [ "${path}" != / ]; do
      path="$(dirname "${path}")"
      up+=(" (literal $(quoted "${path}"))")
    done
  done
  [ "${#up[@]}" -eq 0 ] || p+=" (allow file-read-metadata${up[*]})"
  p+=" (deny file-write*) (allow file-write*"
  for path in "${MAC_WRITE_LITERAL[@]}"; do
    p+=" (literal $(quoted "${path}"))"
  done
  for path in "${MAC_WRITE[@]}" "$@"; do
    p+=" (subpath $(quoted "${path}"))"
  done
  printf '%s)' "${p}"
}

bwrap_system() { # bwrap's arguments for the system's paths and its own /dev, /proc and /tmp
  local path
  printf '%s\0' --unshare-pid --new-session --die-with-parent --proc /proc --dev /dev --tmpfs /tmp
  for path in "${LINUX_SYSTEM[@]}"; do
    printf '%s\0' --ro-bind-try "${path}" "${path}"
  done
}

# macOS: what starts the command in a session of its own (perl's POSIX module; macOS has no setsid command).
NEW_SESSION='use POSIX (); POSIX::setsid(); $SIG{INT} = $SIG{QUIT} = "DEFAULT";
  exec { $ARGV[0] } @ARGV or die "sandbox.sh: $ARGV[0]: $!\n"'

mechanism=""
system=()
if command -v sandbox-exec >/dev/null 2>&1 && [ -x /usr/bin/perl ] &&
  sandbox-exec -p "$(profile)" /usr/bin/true 2>/dev/null; then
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
account_home() { # the account's home from the system's account records, never from HOME
  local user
  user="$(id -un)"
  case "$(uname -s)" in
    Darwin) # "NFSHomeDirectory: /Users/a", or the key alone with the value on the next line
      dscl . -read "/Users/${user}" NFSHomeDirectory 2>/dev/null |
        awk 'NR == 1 { sub(/^NFSHomeDirectory:/, ""); sub(/^ /, ""); if ($0 != "") { print; exit } }
             NR == 2 { sub(/^ /, ""); print; exit }'
      ;;
    *) getent passwd "${user}" 2>/dev/null | cut -d: -f6 ;;
  esac
}
denied_places() { # every denied place that exists, resolved, one per line; $1 is the account's home
  local line path homes=("$1" "$1/.claude")
  [ -z "${HOME-}" ] || homes+=("${HOME}" "${HOME}/.claude")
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
  for path in "${homes[@]}" /tmp/claude-* /private/tmp/claude-*; do
    if [ -e "${path}" ]; then
      resolved "${path}"
      echo
    fi
  done
}

client="" keep=0 shares=()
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
    --share)
      [ "$#" -ge 2 ] || refuse "--share needs a folder"
      [ -d "$2" ] || refuse "the shared folder $2 is not a folder"
      [ -z "$(ls -A "$2")" ] || refuse "the shared folder $2 is not empty"
      shares+=("$(resolved "$2")")
      shift 2
      ;;
    --)
      shift
      break
      ;;
    *) refuse "the command follows -- (no working folder is taken: the sandbox makes its own)" ;;
  esac
done
[ "$#" -ge 1 ] || refuse "a command is needed after --"

checked() { # refuse $2 (resolved), named $1, where it is, holds or sits inside a denied place; with $3 = 1
  # it may sit inside a home (never be or hold one)
  local place home homes=$'\n'
  [ "$2" != "/" ] || refuse "$1 / holds every denied place"
  account="$(account_home)"
  [ -n "${account}" ] || refuse "$1 cannot be checked: the account's home is unknown"
  for home in "${account}" "${HOME-}"; do
    [ "$3" -eq 0 ] || [ ! -d "${home}" ] || homes+="$(resolved "${home}")"$'\n'
  done
  while IFS= read -r place; do
    [ -n "${place}" ] || continue
    case "$2/" in
      "${place}/"*)
        case "${homes}" in
          *$'\n'"${place}"$'\n'*) [ "$2" != "${place}" ] || refuse "$1 $2 is ${place}" ;;
          *) refuse "$1 $2 is or sits inside ${place}" ;;
        esac
        ;;
    esac
    case "${place}/" in
      "$2/"*) refuse "$1 $2 holds ${place}" ;;
    esac
  done < <(denied_places "${account}")
}
[ -z "${client}" ] || checked "the client source" "${client}" 0
for share in ${shares[@]+"${shares[@]}"}; do
  checked "the shared folder" "${share}" 1
done
# The refusals say "the client source" or "the shared folder" first: a reader can tell them from the
# command's own errors.
[ -n "${mechanism}" ] || {
  echo "${no_sandbox}" >&2
  exit 3
}

made="" child=""
remove_made() { # only the folder mktemp made below, and only while it has the name mktemp gave it
  # Read-only folders the command left (a module cache, say) are made writable first. The removal never
  # changes the exit status: where it fails, it says so and leaves the folder to the caller.
  if [ "${keep}" -eq 0 ]; then
    case "${made##*/}" in
      sandbox.??????)
        chmod -R u+w -- "${made}" 2>/dev/null || true
        rm -r -f -- "${made}" || echo "sandbox.sh: could not remove ${made}; it is left for the caller" >&2
        ;;
    esac
  fi
}
stop() { # on a signal ($1, its number): stop the command's process group, wait for it, remove the folder
  trap '' INT TERM HUP
  if [ -n "${child}" ]; then
    kill -TERM -- "-${child}" 2>/dev/null || true
    local tenths=0 # up to five seconds for the group to end, then it is killed
    while kill -0 -- "-${child}" 2>/dev/null && [ "${tenths}" -lt 50 ]; do
      sleep 0.1
      tenths=$((tenths + 1))
    done
    kill -KILL -- "-${child}" 2>/dev/null || true
    wait "${child}" 2>/dev/null || true
  fi
  cd /
  remove_made
  exit $((128 + $1))
}
trap 'stop 2' INT
trap 'stop 15' TERM
trap 'stop 1' HUP

case "$(uname -s)" in
  Darwin) shared=/private/tmp ;;
  *) shared=/tmp ;;
esac
made="$(mktemp -d "${shared}/sandbox.XXXXXX")"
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
for share in ${shares[@]+"${shares[@]}"}; do
  echo "sandbox.sh: shared ${share}" >&2
done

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
# The command runs in the background in a process group of its own, so that the script waits for it where a
# signal's trap runs at once, and stops the group whole. On macOS the group is a session of its own (as
# bwrap's --new-session on Linux), so that a command reading the caller's terminal is never stopped for it;
# its standard input is kept (<&0) and its interrupt and quit signals are restored (a background command
# starts with them ignored). bwrap's group is made by job control (set -m, for its start only): bwrap
# makes the session inside.
case "${mechanism}" in
  sandbox-exec)
    HOME="${home}" TMPDIR="${home}" SANDBOX_CLIENT="${copy}" \
      /usr/bin/perl -e "${NEW_SESSION}" sandbox-exec \
      -p "$(profile "${work}" "${home}" ${shares[@]+"${shares[@]}"})" "$@" <&0 &
    ;;
  bwrap)
    binds=()
    for share in ${shares[@]+"${shares[@]}"}; do
      binds+=(--bind "${share}" "${share}")
    done
    set -m
    bwrap "${system[@]}" --bind "${work}" "${work}" --bind "${home}" "${home}" ${binds[@]+"${binds[@]}"} \
      --setenv HOME "${home}" --setenv TMPDIR "${home}" --setenv SANDBOX_CLIENT "${copy}" \
      --chdir "${work}" -- "$@" &
    set +m
    ;;
esac
child=$!
wait "${child}" || status=$?
child=""
cd /
remove_made
exit "${status}"
