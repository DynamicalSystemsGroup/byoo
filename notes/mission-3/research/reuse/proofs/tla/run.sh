#!/bin/sh
# Check the fishery's TLA+ specification and the base's trace with TLC, from the pinned tla2tools.jar of the
# public v1.8.0 release. Everything stays outside the repository, in TLA_CACHE (by default
# ${XDG_CACHE_HOME:-$HOME/.cache}/byoo-tla), which must be a directory, not a symbolic link, owned by you and
# writable only by you: the jar is fetched there once and refused unless its size and SHA-256 are the pinned
# ones, and the modules and configurations are copied to its work/ folder, where TLC runs and leaves its state
# folders and any trace files.
# Needs curl and a JVM: JAVA names it, java on PATH by default.
#   TLA_CACHE=/path/outside/the/repo JAVA=/path/to/jdk/bin/java sh run.sh
set -eu
here=$(cd "$(dirname "$0")" && pwd)
url=https://github.com/tlaplus/tlaplus/releases/download/v1.8.0/tla2tools.jar
sha=31fe0a81bb10c68f42b1a3fbfb9b3134122e866bfe6191869291b4d41a55191c
size=4516775
cache=${TLA_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/byoo-tla}
cache=${cache%/}
(umask 077; mkdir -p "$cache")
if [ -L "$cache" ] || [ -z "$(find "$cache" -prune -type d -user "$(id -u)" ! -perm -020 ! -perm -002)" ]; then
  echo "refusing $cache: not a directory owned by you and writable only by you" >&2
  exit 1
fi
cache=$(cd -P "$cache" && pwd -P); jar=$cache/tla2tools.jar

sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
pinned() { [ "$(wc -c <"$1" | tr -d ' ')" = "$size" ] && [ "$(sha256 "$1")" = "$sha" ]; }

if [ ! -f "$jar" ]; then
  curl -fsSL -o "$jar.part" "$url"
  if ! pinned "$jar.part"; then
    rm -f "$jar.part"
    echo "refused: the download is not the pinned tla2tools.jar (size $size, SHA-256 $sha)" >&2
    exit 1
  fi
  mv "$jar.part" "$jar"
fi
[ -n "$(find "$jar" -prune -type f -user "$(id -u)" ! -perm -020 ! -perm -002)" ] || { echo "refused: $jar is not owned by you and writable only by you" >&2; exit 1; }
if ! pinned "$jar"; then
  echo "refused: $jar is not the pinned tla2tools.jar; delete it to fetch it again" >&2
  exit 1
fi

tlc() { dir=$1; shift; "${JAVA:-java}" -XX:+UseParallelGC -cp "$jar" tlc2.TLC -metadir "$cache/work/$dir" "$@"; }
mkdir -p "$cache/work"
cp "$here"/Fishery.tla "$here"/Fishery.cfg "$here"/FisheryTrace.tla "$here"/FisheryTrace.cfg "$cache/work/"
cd "$cache/work"
date
spec=0
tlc Fishery -workers auto -deadlock -config Fishery.cfg Fishery.tla || spec=$?
trace=0
tlc FisheryTrace -workers 1 -config FisheryTrace.cfg FisheryTrace.tla || trace=$?
echo "TLC exit status: the specification $spec, the trace $trace"
[ "$spec" -eq 0 ]
