#!/usr/bin/env bash
set -o pipefail

WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RESULTS_ROOT="${1:-${WORKSPACE_DIR}/results}"
BATCH_ID="final_batch_$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="${RESULTS_ROOT}/${BATCH_ID}"
CASE_IDS=(
  public_01_no_fault
  public_02_wrong_initial_pose
  public_03_scan_blackout
  public_04_robot_displacement
)

mkdir -p "${BATCH_DIR}"
OVERALL_STATUS=0
for CASE_ID in "${CASE_IDS[@]}"; do
  echo "=== ${CASE_ID} ==="
  if ! "${WORKSPACE_DIR}/scripts/run_case.sh" \
      "${CASE_ID}" "${BATCH_DIR}/${CASE_ID}"; then
    OVERALL_STATUS=2
  fi
done

python3 "${WORKSPACE_DIR}/scripts/aggregate_results.py" \
  "${BATCH_DIR}" "${CASE_IDS[@]}" || OVERALL_STATUS=2
echo "${BATCH_DIR}"
exit "${OVERALL_STATUS}"

