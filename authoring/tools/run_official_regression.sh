#!/usr/bin/env bash
set -eo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
REFERENCE_ZIP="${TASK_ROOT}/data_submission/archives/ros2_nav2_localization_recovery_04_reference.zip"
EVALUATION_ZIP="${TASK_ROOT}/data_submission/archives/ros2_nav2_localization_recovery_04_evaluation.zip"
RUN_ROOT="$(mktemp -d /tmp/trace-review-20261119-XXXXXX)"

echo "run_root=${RUN_ROOT}"
echo "started_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "cpu_count=$(nproc)"
echo "memory_kib=$(awk '/MemTotal/ {print $2}' /proc/meminfo)"

mkdir -p "${RUN_ROOT}/reference" "${RUN_ROOT}/evaluation"
python3 -m zipfile -e "${REFERENCE_ZIP}" "${RUN_ROOT}/reference"
python3 -m zipfile -e "${EVALUATION_ZIP}" "${RUN_ROOT}/evaluation"

OUTPUT_ROOT="${RUN_ROOT}/reference/ros2_nav2_localization_recovery_04_output"
CLEAN_WORKSPACE="${RUN_ROOT}/clean_ws"
RESULTS_ROOT="${RUN_ROOT}/fresh_results"

# Keep the extracted reference package untouched for package-safety scoring.
mkdir -p "${CLEAN_WORKSPACE}"
cp -a "${OUTPUT_ROOT}/trace_nav_recovery_ws/." "${CLEAN_WORKSPACE}/"

source /opt/ros/jazzy/setup.bash
if [[ -f /opt/ros/jazzy/lib/librmw_cyclonedds_cpp.so ]]; then
  export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
else
  unset RMW_IMPLEMENTATION
  echo "rmw_notice=Cyclone DDS library absent; using installed default RMW"
fi
export LIBGL_ALWAYS_SOFTWARE=1

dpkg-query -W ros-jazzy-nav2-bringup ros-jazzy-ros-gz \
  ros-jazzy-rmw-cyclonedds-cpp || true
gz sim --versions

cd "${CLEAN_WORKSPACE}"
chmod +x scripts/*.sh
colcon build --symlink-install
source install/setup.bash
./scripts/run_public_batch.sh "${RESULTS_ROOT}"

BATCH_DIR="$(find "${RESULTS_ROOT}" -maxdepth 1 -type d -name 'final_batch_*' | sort | tail -n 1)"
python3 "${RUN_ROOT}/evaluation/score_evaluation.py" \
  "${OUTPUT_ROOT}" \
  "${CLEAN_WORKSPACE}/src/trace_localization_recovery/config/public_cases.yaml" \
  --results-dir "${BATCH_DIR}" \
  --report "${TASK_ROOT}/authoring/official_runtime_regression_20261119.json"

echo "batch_dir=${BATCH_DIR}"
echo "report=${TASK_ROOT}/authoring/official_runtime_regression_20261119.json"
echo "finished_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
