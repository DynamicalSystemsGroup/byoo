#!/usr/bin/env bash
# The agent users' sandbox: run a command in a working folder outside the repository, with every read and
# write under each checkout of the repository refused to it and to every process it starts (UC-25: a user
# reads only the documents they are given, never the source or the tests).
#
#   sandbox.sh WORKDIR COMMAND [ARG...]   run COMMAND in WORKDIR (a folder outside every checkout)
#   sandbox.sh --check                    say which mechanism and which checkouts; exit 3 if no sandbox
#
# The checkouts are every worktree git lists for the checkout this script is in (the main one and each
# worktree), else that checkout alone. The mechanism is the system's own: sandbox-exec on macOS, bwrap
# (bubblewrap) on Linux, which hides each checkout under an empty folder. Where neither works, it runs
# nothing and exits 3. A WORKDIR that is missing or inside a checkout is refused with exit 2, before
# anything runs. COMMAND must not come from a checkout (its interpreter or libraries would be unreadable).
set -euo pipefail

usage="usage: sandbox.sh WORKDIR COMMAND [ARG...] | sandbox.sh --check"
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

mechanism=""
if command -v sandbox-exec >/dev/null 2>&1 && sandbox-exec -p '(version 1) (allow default)' /usr/bin/true 2>/dev/null; then
  mechanism="sandbox-exec"
elif command -v bwrap >/dev/null 2>&1 && bwrap --dev-bind / / --unshare-pid --proc /proc true 2>/dev/null; then
  mechanism="bwrap"
fi

if [ "${1-}" = "--check" ]; then
  if [ -z "${mechanism}" ]; then
    echo "sandbox.sh: no sandbox on this machine (neither sandbox-exec nor a working bwrap)" >&2
    exit 3
  fi
  echo "mechanism: ${mechanism}"
  printf 'refused: %s\n' "${checkouts[@]}"
  exit 0
fi

[ "$#" -ge 2 ] || {
  echo "sandbox.sh: ${usage}" >&2
  exit 2
}
[ -d "$1" ] || {
  echo "sandbox.sh: no working folder $1" >&2
  exit 2
}
workdir="$(cd "$1" && pwd -P)"
shift
for checkout in "${checkouts[@]}"; do
  case "${workdir}/" in
    "${checkout}/"*)
      echo "sandbox.sh: the working folder ${workdir} is inside the repository (${checkout})" >&2
      exit 2
      ;;
  esac
done
[ -n "${mechanism}" ] || {
  echo "sandbox.sh: no sandbox on this machine (neither sandbox-exec nor a working bwrap)" >&2
  exit 3
}

cd "${workdir}"
case "${mechanism}" in
  sandbox-exec)
    profile="(version 1) (allow default)"
    for checkout in "${checkouts[@]}"; do
      quoted="${checkout//\\/\\\\}"
      quoted="${quoted//\"/\\\"}"
      profile+=" (deny file-read* file-write* (subpath \"${quoted}\"))"
    done
    exec sandbox-exec -p "${profile}" "$@"
    ;;
  bwrap)
    hidden=()
    for checkout in "${checkouts[@]}"; do
      hidden+=(--tmpfs "${checkout}")
    done
    # Its own process namespace and a fresh /proc, so that /proc/<pid>/cwd or /root of a process outside
    # the sandbox (one working in the repository, say) does not reach a checkout. Not run on macOS, where
    # this was written; Linux with bwrap runs it.
    exec bwrap --dev-bind / / --unshare-pid --proc /proc "${hidden[@]}" --chdir "${workdir}" -- "$@"
    ;;
esac
