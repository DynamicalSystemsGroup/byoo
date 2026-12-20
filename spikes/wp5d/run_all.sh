#!/usr/bin/env bash
# WP5d-U1 (R-1): run the end-to-end prototype and write spikes/wp5d/results.md. Throwaway spike.
# Run from anywhere: bash spikes/wp5d/run_all.sh   (exit 0 only if every ask() assert holds)
set -u
cd "$(dirname "$0")/../.." || exit 1
uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp5d/run.py
