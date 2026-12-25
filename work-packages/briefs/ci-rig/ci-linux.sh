#!/bin/bash
# Run a command in the Linux rig (the CI runner's environment: Linux, python 3.12, uv, git, an ordinary user).
#   ci-linux.sh build                      build the image byoo-ci-rig (fetches the base image, git and uv: local only)
#   ci-linux.sh fresh                      empty the state volume (a fresh runner: no uv cache)
#   ci-linux.sh run <tree> <command...>    run the command with <tree> mounted at /work (the tree's own .venv is not used:
#                                          the Linux environment is the volume byoo-ci-state, kept between runs)
# Example: ci-linux.sh run /path/to/gate-tree scripts/check.sh --full
# Caveat (PM5): /work is a colima virtiofs mount of the host folder; a path of control characters there makes
# stat fail with EBADMSG (errno 74) where the runner's ext4 gives ENAMETOOLONG, so a failure that names an OSError on such
# a path is checked again with the tree copied into the container's own /tmp before it counts.
# USER and LOGNAME are set as on the runner (uid 501 has no name in the image; the local mode's identity reads
# them). The VM has about 8 GiB against the runner's 16 GB: a pool worker lost to SIGKILL there is checked on CI.
# Only the PM runs it. Memory: the colima VM's (8 GiB); one run at a time.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
case "${1:-}" in
  build)
    docker build --tag byoo-ci-rig --file "$here/Dockerfile" "$here"
    docker volume create byoo-ci-state >/dev/null
    docker run --rm --user 0:0 --volume byoo-ci-state:/opt/ci byoo-ci-rig sh -c "mkdir -p /opt/ci/venv /opt/ci/uvcache /opt/ci/home && chown -R $(id -u):$(id -g) /opt/ci"
    ;;
  fresh)  # a new empty state volume: the uv cache and the environment of a fresh CI runner
    docker volume rm byoo-ci-state >/dev/null 2>&1
    docker volume create byoo-ci-state >/dev/null
    docker run --rm --user 0:0 --volume byoo-ci-state:/opt/ci byoo-ci-rig sh -c "mkdir -p /opt/ci/venv /opt/ci/uvcache /opt/ci/home && chown -R $(id -u):$(id -g) /opt/ci"
    ;;
  run)
    tree="$2"; shift 2
    exec docker run --rm --user "$(id -u):$(id -g)" --volume byoo-ci-state:/opt/ci --volume "$tree":/work --workdir /work \
      --env CI=true --env GITHUB_ACTIONS=true --env BYOO_FULL --env USER=runner --env LOGNAME=runner byoo-ci-rig "$@"
    ;;
  *) echo "usage: ci-linux.sh build | run <tree> <command...>" >&2; exit 2 ;;
esac
