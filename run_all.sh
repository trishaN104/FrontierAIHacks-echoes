#!/bin/bash
# One command, end to end: generate tasks -> baselines -> run models -> summarize.
# Writes to a NEW timestamped results file so re-runs never mix with earlier results.
# Needs MODAL_MODEL_KEY set in your shell (never commit it).
set -e
cd "$(dirname "$0")"
OUT="results/run_$(date +%Y%m%d_%H%M%S).jsonl"
python3 scripts/generate.py
python3 scripts/baselines.py
python3 scripts/run.py --out "$OUT" "$@"
python3 scripts/summarize.py --results "$OUT"
