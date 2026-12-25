#!/usr/bin/env bash
# The form guard: an evaluator agent brings the disposable form up and down for its own run only, through this.
#
#   form.sh --findings PATH up RUN-LABEL [up.sh args...]          take the lock, check, run up.sh; stay its owner
#   form.sh --findings PATH down RUN-LABEL                        run down.sh, check for leftovers, release the lock
#   form.sh --findings PATH with RUN-LABEL [up.sh args...] -- COMMAND...
#                                                                 up, run COMMAND, down on every path (the briefs' form)
#
# The ruling it holds:
#   (a) No image builds. It uses the service image the PM's gate tree built (the tag compose.yaml gives the service
#       up.sh runs with --no-build), checked with `docker image inspect`; if it is missing, the run stops with one
#       line naming it and asks. It never builds it.
#   (b) One form at a time, through a lock file (BYOO_FORM_LOCK, default /tmp/byoo-surface-disposable.lock) taken
#       with noclobber (`set -C`), holding the run's label and pid. It is never overwritten, and removed only by
#       its owner (the run whose label it holds). A stale lock (its run died) is cleared by that run's label:
#       `form.sh --findings PATH down <label>`, which runs down.sh and the leftover check first; removal checks the
#       label, so no other label clears it.
#   (c) Never while a gate runs: up is refused while the gate's lock file exists. Its path is read from
#       BYOO_GATE_LOCK, which the PM sets, else from scripts/gate-lock-path (where scripts/gate-shards.sh takes its
#       lock unless GATE_LOCK says otherwise); with neither, up is refused. The other side: gate-shards.sh refuses
#       to start while this form lock exists.
#   (d) down.sh on every exit path once up.sh has started, `up` included until up.sh returns (traps on EXIT, INT
#       and TERM; a refusal runs no down.sh, since the form may be someone else's). Each container of the form's compose project still there after
#       down.sh is a harness finding: one line naming it, appended to the findings file PATH; then a non-zero exit.
#
# Exit status: 2 for a refusal (usage, the lock held, a gate running, the image missing); 3 when down.sh failed or
# left containers; otherwise up.sh's status, or for `with` COMMAND's (143 after a TERM, 130 after an INT).
# BYOO_FORM_SCRIPTS names the folder holding up.sh and down.sh (default deploy/disposable; tests point it at
# stand-ins), with compose.yaml in its parent.
set -uo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
scripts="${BYOO_FORM_SCRIPTS:-${root}/deploy/disposable}"
lock="${BYOO_FORM_LOCK:-/tmp/byoo-surface-disposable.lock}"
project="byoo-surface-disposable"
usage="usage: form.sh --findings PATH {up RUN-LABEL [up.sh args...] | down RUN-LABEL | with RUN-LABEL [up.sh args...] -- COMMAND...}"

refuse() {
  echo "form.sh: $*" >&2
  exit 2
}

[ "$#" -ge 2 ] && [ "$1" = --findings ] && [ -n "$2" ] || refuse "${usage}"
findings="$2"
shift 2
[ "$#" -ge 2 ] && [ -n "$2" ] || refuse "${usage}"
action="$1" label="$2"
shift 2
[[ "${label}" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || refuse "a run label is letters, digits, '.', '_' and '-', not: ${label}"

owner() { [ "$(sed -n 's/^label=//p' "${lock}" 2>/dev/null)" = "${label}" ]; }

release() { if owner; then rm -f "${lock}"; fi; }

drop() { # a refusal after the lock is taken: release it first
  release
  refuse "$@"
}

take() { # (b), then (c) and (a)
  (
    set -C
    printf 'label=%s\npid=%s\n' "${label}" "$1" >"${lock}"
  ) 2>/dev/null || refuse "the form is held (lock ${lock}: $(tr '\n' ' ' <"${lock}" 2>/dev/null)); nothing started"
  local gate="${BYOO_GATE_LOCK:-$(cat "${root}/scripts/gate-lock-path" 2>/dev/null)}" image
  [ -n "${gate}" ] || drop "no gate lock path: BYOO_GATE_LOCK is unset and scripts/gate-lock-path names none; nothing started"
  [ ! -e "${gate}" ] || drop "a gate is running (its lock ${gate} exists); nothing started"
  image="$(sed -n 's/^ *image: *\(byoo-surface:[^ ]*\).*/\1/p' "${scripts}/../compose.yaml" | head -1)"
  [ -n "${image}" ] && docker image inspect "${image}" >/dev/null 2>&1 \
    || drop "the image ${image:-byoo-surface:<unknown>} is not on this machine: ask the PM; it is never built here"
}

teardown() { # (d): down.sh, the leftovers, then the lock; 0 when clean, 3 when not
  local status=0 left name
  "${scripts}/down.sh" || status=3
  if left="$(docker ps --all --filter "label=com.docker.compose.project=${project}" --format '{{.Names}}')"; then
    while IFS= read -r name; do
      [ -n "${name}" ] || continue
      echo "harness finding: run ${label}: container ${name} of the compose project ${project} left after down.sh" >>"${findings}"
      status=3
    done <<<"${left}"
  else
    echo "harness finding: run ${label}: the containers of ${project} could not be listed after down.sh" >>"${findings}"
    status=3
  fi
  release
  return "${status}"
}

child="" keep=""
on_exit() { # (d): stop what still runs, then down.sh, unless `up` succeeded and the form stays up
  local status=$?
  trap - EXIT INT TERM
  if [ -n "${child}" ]; then
    kill -TERM "${child}" 2>/dev/null
    wait "${child}" 2>/dev/null
  fi
  if [ -z "${keep}" ]; then teardown || status=3; fi
  exit "${status}"
}
guard() {
  trap on_exit EXIT
  trap 'exit 130' INT
  trap 'exit 143' TERM
}
background() { # in the background, so that a signal to this script runs its trap at once; stdin is passed on
  local status
  "$@" <&0 &
  child=$!
  wait "${child}"
  status=$?
  child=""
  return "${status}"
}

case "${action}" in
  up)
    take "${PPID}"
    guard
    background "${scripts}/up.sh" "$@" || exit $?
    keep=1
    exit 0
    ;;
  down)
    [ "$#" -eq 0 ] || refuse "${usage}"
    [ -e "${lock}" ] || refuse "no form is up (no lock ${lock})"
    owner || refuse "the form is not run ${label}'s (lock ${lock}: $(tr '\n' ' ' <"${lock}")); left as it is"
    teardown
    exit $?
    ;;
  with)
    args=()
    while [ "$#" -gt 0 ] && [ "$1" != -- ]; do
      args+=("$1")
      shift
    done
    [ "$#" -ge 2 ] || refuse "${usage}"
    shift
    take "$$"
    guard
    background "${scripts}/up.sh" "${args[@]+"${args[@]}"}" || exit $?
    background "$@"
    exit $?
    ;;
  *) refuse "${usage}" ;;
esac
