#!/bin/zsh
# Captures Mission 1 profile and Mission 2 Before / During / After / On-Closing observations.

set -u
BASE_DIR="/Users/apple/.gemini/antigravity/scratch/computing-systems-investigator"
RESULTS_DIR="$BASE_DIR/results"
mkdir -p "$RESULTS_DIR"

zsh "$BASE_DIR/mission1_profile.sh" > "$RESULTS_DIR/mission1_system_info.txt"

{
  echo "=== STAGE: BEFORE PROCESS LAUNCH ==="
  sysctl vm.swapusage
  python3 -c 'import os; print("loadavg:", os.getloadavg())'
  vm_stat | grep -E 'Pages free|Pages active|Pages inactive|Pages occupied by compressor|Pageins|Pageouts'

  echo ""
  echo "=== STAGE: DURING & AFTER (via /usr/bin/time -l) ==="
  /usr/bin/time -l python3 "$BASE_DIR/mission2_task.py" 2>&1

  echo ""
  echo "=== STAGE: ON CLOSING (after process exit & file cleanup) ==="
  rm -f "$RESULTS_DIR/sample_sensor_data.csv"
  sleep 1
  sysctl vm.swapusage
  python3 -c 'import os; print("loadavg:", os.getloadavg())'
  vm_stat | grep -E 'Pages free|Pages active|Pages inactive|Pages occupied by compressor|Pageins|Pageouts'
} > "$RESULTS_DIR/mission2_observations.txt"
