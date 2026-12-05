#!/bin/bash
# ASSUMPTION TO VERIFY: reward path. Valkyrie docs don't specify it.
export REWARD_PATH=${REWARD_PATH:-/logs/verifier/reward.txt}
python3 "$(dirname "$0")/grade_task.py"
