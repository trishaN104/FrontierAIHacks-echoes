#!/bin/bash
# One command, end to end: generate tasks -> baselines -> run models -> summarize.
# Needs MODAL_MODEL_KEY and/or AI_GATEWAY_API_KEY set in your shell (never commit them).
set -e
cd "$(dirname "$0")"
python3 scripts/generate.py
python3 scripts/baselines.py
python3 scripts/run.py "$@"
python3 scripts/summarize.py
