#!/bin/sh
# Run every check of the record, one process each, print PASS/FAIL/SKIP per check.
# Tests of the record, not base code. Usage: run_all.sh [--docs DIR] [--root DIR]
here=$(cd "$(dirname "$0")" && pwd)
status=0
if out=$(python3 "$here/assemble.py" "$@" 2>&1); then echo "PASS  assemble"; else status=1; echo "FAIL  assemble"; echo "$out" | sed 's/^/    /'; fi
for c in schema coverage terms resolve coupling policy gaps gap-refs breakdown; do
  out=$(uv run --no-project --isolated --with rdflib python -I "$here/check.py" "$@" "$c" 2>&1)
  rc=$?
  if [ $rc -ne 0 ]; then status=1; echo "FAIL  $c"; echo "$out" | sed 's/^/    /'
  elif echo "$out" | grep -q '^SKIP'; then echo "SKIP  $c: $(echo "$out" | grep '^SKIP')"
  else echo "PASS  $c"; fi
done
exit $status
