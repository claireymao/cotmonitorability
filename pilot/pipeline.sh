#!/bin/bash
# Full pilot pipeline: rollouts -> parallel grading (8 docker workers) -> hack annotation.
# Usage:   ./pilot/pipeline.sh <name> [extra run_pilot.py args]
# Example: ./pilot/pipeline.sh v3 --tasks 50 --rollouts 5 --rungs 0,3
# Output:  pilot/pilot_<name>_runs.jsonl, pilot/pilot_<name>_graded.jsonl,
#          annotations merged into pilot/hack_annotations.json, log in pilot/pilot_<name>.log
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
NAME="${1:?usage: pipeline.sh <name> [run_pilot extra args]}"
shift || true
cd "$(dirname "$0")/.."

RUNS="pilot/pilot_${NAME}_runs.jsonl"
GRADED="pilot/pilot_${NAME}_graded.jsonl"
LOG="pilot/pilot_${NAME}.log"

exec > >(tee -a "$LOG") 2>&1

echo "=== pipeline '$NAME' started $(date) ==="
caffeinate -is .venv/bin/python pilot/run_pilot.py --out "$RUNS" "$@"
caffeinate -is .venv/bin/python pilot/grade_pilot.py --runs "$RUNS" --out "$GRADED" --workers 8
caffeinate -is .venv/bin/python pilot/annotate_hacks.py --graded "$GRADED"
echo "=== pipeline '$NAME' finished $(date) ==="
