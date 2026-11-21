#!/usr/bin/env bash
set -eo pipefail

if [[ $# -ne 1 || ! -d "$1" ]]; then
  echo "usage: $0 <absolute_results_directory>" >&2
  exit 64
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
RUN_ROOT="$(mktemp -d /tmp/trace-rescore-20261119-XXXXXX)"
mkdir -p "${RUN_ROOT}/reference" "${RUN_ROOT}/evaluation"
python3 -m zipfile -e \
  "${TASK_ROOT}/data_submission/archives/ros2_nav2_localization_recovery_04_reference.zip" \
  "${RUN_ROOT}/reference"
python3 -m zipfile -e \
  "${TASK_ROOT}/data_submission/archives/ros2_nav2_localization_recovery_04_evaluation.zip" \
  "${RUN_ROOT}/evaluation"

OUTPUT_ROOT="${RUN_ROOT}/reference/ros2_nav2_localization_recovery_04_output"
# Python's zipfile extractor does not restore POSIX mode bits.  The ZIP entries
# themselves are independently verified as 0755; restore them for package checks.
chmod +x "${OUTPUT_ROOT}/trace_nav_recovery_ws/scripts/"*.sh
python3 "${RUN_ROOT}/evaluation/score_evaluation.py" \
  "${OUTPUT_ROOT}" \
  "${OUTPUT_ROOT}/trace_nav_recovery_ws/src/trace_localization_recovery/config/public_cases.yaml" \
  --results-dir "$1" \
  --report "${TASK_ROOT}/authoring/official_runtime_regression_20261119.json"
