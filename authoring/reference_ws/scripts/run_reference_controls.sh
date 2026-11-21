#!/usr/bin/env bash
set -o pipefail

WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RESULTS_ROOT="${1:-${WORKSPACE_DIR}/results}"
CASES_FILE="${WORKSPACE_DIR}/src/trace_localization_recovery/config/reference_validation_cases.yaml"
BATCH_ID="reference_validation_$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="${RESULTS_ROOT}/${BATCH_ID}"
CASE_IDS=(
  reference_01_sector_loss
  reference_02_unrecoverable_blackout
  reference_03_contact_positive
)

mkdir -p "${BATCH_DIR}"
for CASE_ID in "${CASE_IDS[@]}"; do
  echo "=== ${CASE_ID} ==="
  set +e
  bash "${WORKSPACE_DIR}/scripts/run_case.sh" \
    "${CASE_ID}" "${BATCH_DIR}/${CASE_ID}" "${CASES_FILE}"
  STATUS=$?
  set -e
  printf '%s %s\n' "${CASE_ID}" "${STATUS}" >>"${BATCH_DIR}/runner_status.txt"
done

echo "${BATCH_DIR}"
