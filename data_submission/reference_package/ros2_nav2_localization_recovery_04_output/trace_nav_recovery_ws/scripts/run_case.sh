#!/usr/bin/env bash
set -o pipefail

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "usage: $0 <case_id> <absolute_output_directory> [absolute_cases_file]" >&2
  exit 64
fi

CASE_ID="$1"
OUTPUT_DIR="$2"
WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CASES_FILE="${3:-${WORKSPACE_DIR}/install/trace_localization_recovery/share/trace_localization_recovery/config/public_cases.yaml}"

if [[ "${OUTPUT_DIR}" != /* ]]; then
  echo "output directory must be absolute" >&2
  exit 64
fi
if [[ -e "${OUTPUT_DIR}" ]]; then
  echo "refusing to overwrite existing output: ${OUTPUT_DIR}" >&2
  exit 73
fi
if [[ "${CASES_FILE}" != /* || ! -f "${CASES_FILE}" ]]; then
  echo "cases file must be an existing absolute path: ${CASES_FILE}" >&2
  exit 66
fi

mkdir -p "${OUTPUT_DIR}"
source /opt/ros/jazzy/setup.bash
source "${WORKSPACE_DIR}/install/setup.bash"
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-47}"
# Gazebo Transport discovery is independent from ROS_DOMAIN_ID.  A unique
# partition prevents a just-terminated server from capturing a new bridge's
# clock and service requests during consecutive cases.
export GZ_PARTITION="trace_recovery_${ROS_DOMAIN_ID}_$$_${RANDOM}"

LAUNCH_PID=""
cleanup() {
  if [[ -n "${LAUNCH_PID}" ]]; then
    if kill -0 "${LAUNCH_PID}" 2>/dev/null; then
      # Signal ros2 launch itself first so lifecycle nodes can shut down once.
      kill -INT "${LAUNCH_PID}" 2>/dev/null || true
    fi
    # The wrapper can exit before Gazebo.  Success therefore means the entire
    # dedicated process group is gone, not merely that LAUNCH_PID exited.
    for _ in $(seq 1 150); do
      kill -0 -- "-${LAUNCH_PID}" 2>/dev/null || break
      sleep 0.10
    done
    if kill -0 -- "-${LAUNCH_PID}" 2>/dev/null; then
      kill -TERM -- "-${LAUNCH_PID}" 2>/dev/null || true
      for _ in $(seq 1 50); do
        kill -0 -- "-${LAUNCH_PID}" 2>/dev/null || break
        sleep 0.10
      done
    fi
    if kill -0 -- "-${LAUNCH_PID}" 2>/dev/null; then
      kill -KILL -- "-${LAUNCH_PID}" 2>/dev/null || true
    fi
    wait "${LAUNCH_PID}" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

setsid ros2 launch trace_localization_recovery navigation.launch.py use_rviz:=false \
  >"${OUTPUT_DIR}/launch.log" 2>&1 &
LAUNCH_PID=$!

# Publish the initial pose well before Nav2's lifecycle activation timeout.
sleep 5

set +e
timeout 240 ros2 run trace_localization_recovery case_runner --ros-args \
  -p use_sim_time:=true \
  -p "case_id:=${CASE_ID}" \
  -p "cases_file:=${CASES_FILE}" \
  -p "output_dir:=${OUTPUT_DIR}" \
  >"${OUTPUT_DIR}/runner.log" 2>&1
RUNNER_STATUS=$?
set -e

cleanup
trap - EXIT INT TERM

python3 "${WORKSPACE_DIR}/scripts/sanitize_evidence.py" \
  "${OUTPUT_DIR}" "${WORKSPACE_DIR}"

if [[ ${RUNNER_STATUS} -eq 124 ]]; then
  echo "case timed out: ${CASE_ID}" >&2
elif [[ ${RUNNER_STATUS} -ne 0 ]]; then
  echo "case failed: ${CASE_ID} (exit ${RUNNER_STATUS})" >&2
fi
exit "${RUNNER_STATUS}"

