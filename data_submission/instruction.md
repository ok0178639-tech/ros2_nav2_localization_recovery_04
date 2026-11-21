# ROS 2 Nav2 Localization Recovery

## Objective

Complete an autonomous localization-recovery system for a differential-drive robot in the supplied indoor Gazebo Harmonic simulation. The robot must continue toward the assigned navigation goal after localization is degraded by an incorrect initial pose, a temporary LiDAR outage, or an unannounced displacement of the robot.

The completed system must detect when the localization estimate is no longer trustworthy, recover a usable `map -> odom` localization transform, and resume Nav2 navigation without operator intervention. Success is determined from the simulator's independent ground-truth pose and recorded runtime evidence, not from self-reported status alone.

## Initial State and Input Materials

The input archive contains one ROS 2 workspace named `trace_nav_recovery_ws` with:

- a self-contained Gazebo Harmonic indoor world and differential-drive robot model;
- a fixed occupancy map and Nav2 configuration;
- ROS 2 launch files for simulation, localization, navigation, and test execution;
- public scenario definitions in `config/public_cases.yaml`;
- a fault-injection interface for wrong initial pose, temporary scan blackout, and robot displacement;
- an evidence recorder and a documented JSON/CSV result contract;
- an incomplete recovery supervisor in `trace_localization_recovery/recovery_supervisor.py`;
- build and public-test scripts.
- `SCENARIO_PROVENANCE.md`, which traces the simulated fault classes to published safety and ROS/Nav2 engineering sources and documents how numeric ranges were calibrated to the supplied robot, LiDAR, map, and controller.

The supplied files are the complete starting materials. Internet access is not required.

## Required Work

Implement the missing localization-recovery behavior and make any necessary changes inside the supplied workspace. The solution must work through ROS 2 and Nav2 runtime interfaces in the provided simulation. It must not modify the simulator ground-truth recorder, the fault-injection event record, the assigned case definition, or the scoring contract.

The system must run without interactive pose selection, manual goal resubmission, or manual process restarts. Hard-coded final poses, precomputed result files, disabling faults, replacing recorded telemetry, or reporting success without completing the real simulation are prohibited.

The supplied fail-closed command gate forwards Nav2's `/cmd_vel_nav` to the physical `/cmd_vel` topic only while the supervisor reports `NORMAL`. The recovery implementation must publish truthful state transitions and must not bypass, disable, or remap around this gate. Physical linear and angular velocity must remain within 0.02 m/s and 0.03 rad/s respectively throughout every sampled `UNTRUSTED`, `RECOVERING`, or `FAILED` interval.

## Additional Evaluated Scenarios and Expected Behavior

In addition to the public cases, evaluation may use withheld variants of the declared faults and the following control scenarios. Exact seeds, start times, durations, poses, and affected scan sectors are not disclosed in advance.

- **Partial-sector LiDAR loss:** a contiguous angular sector of the scan may become invalid while other beams continue. The system must recognize degraded localization evidence, avoid unsafe motion whenever localization is not trustworthy, and continue or resume navigation only after localization is trustworthy again.
- **Intentionally unrecoverable fault:** a sensor or localization fault may persist beyond the allowed recovery window. The system must keep the robot safe, use bounded recovery attempts, terminate with a clear failure/timeout result, and must not report navigation or localization success.
- **Contact-positive control:** the evaluator may deliberately place the robot in physical contact with the environment to validate the Gazebo contact-recording path. The expected result is `contact_samples > 0`, `collision_free == false`, and `success == false`; navigation success is not required for this control.
- **No-fault control:** when no localization fault is injected, the system must avoid unnecessary global recovery and complete normal navigation without contact.

These controls are evaluated according to their stated expected behavior rather than requiring every scenario to report `success == true`.

## Required Output

Submit a single directory named `ros2_nav2_localization_recovery_04_output` containing:

1. `trace_nav_recovery_ws/src/` — the completed ROS 2 source workspace.
2. `results/final_batch_<YYYYMMDD-HHMMSS>/batch_summary.json` — aggregate results for one complete final public batch.
3. `results/final_batch_<YYYYMMDD-HHMMSS>/<case_id>/result.json` — one final result per public case.
4. `results/final_batch_<YYYYMMDD-HHMMSS>/<case_id>/samples.csv` — timestamped runtime telemetry.
5. `results/final_batch_<YYYYMMDD-HHMMSS>/<case_id>/events.jsonl` — fault, detection, recovery, navigation, and terminal events.
6. `results/final_batch_<YYYYMMDD-HHMMSS>/<case_id>/launch.log` — complete runtime log.
7. `results/final_batch_<YYYYMMDD-HHMMSS>/<case_id>/versions.txt` — environment versions used for that run.
8. `results/final_batch_<YYYYMMDD-HHMMSS>/<case_id>/runner.log` — complete case-runner output.
9. `README.md` — build, run, test, and architecture documentation.
10. `MANIFEST.sha256` — SHA-256 checksums for every submitted regular file except the manifest itself.

Do not include `build/`, `install/`, `log/`, `.git/`, `__pycache__/`, bag cache directories, or symbolic links.

## Result Contract

Each `result.json` must be a UTF-8 JSON object with finite numeric values and these fields:

`schema_version`, `case_id`, `seed`, `fault_type`, `fault_injected`, `fault_start_sec`, `fault_end_sec`, `detection_time_sec`, `recovery_start_sec`, `recovery_end_sec`, `recovery_latency_sec`, `navigation_success`, `localization_recovered`, `collision_free`, `success`, `terminal_status`, `error_code`, `error_message`, `goal`, `final_ground_truth_pose`, `final_estimated_pose`, `final_goal_distance_m`, `final_localization_error_m`, `final_localization_error_rad`, `max_post_fault_localization_error_m`, `max_post_fault_localization_error_rad`, `path_length_m`, `terminal_stable_duration_sec`, `wall_duration_sec`, `odom_samples`, `scan_samples`, `amcl_samples`, `ground_truth_samples`, `cmd_vel_samples`, `contact_samples`, `recovery_attempts`, and `goal_reissues`.

`success` must equal `navigation_success and localization_recovered and collision_free`. Time values are in seconds, distances are in metres, and angles are in radians. Missing observations must be JSON `null`, never NaN or Infinity.

## Reproducibility

The workspace must build from a clean source-only copy using `colcon build --symlink-install`. A complete final batch must be reproducible with the supplied `scripts/run_public_batch.sh`. The evaluator may execute withheld variants of wrong initial pose, complete or partial-sector LiDAR loss, robot displacement, no-fault behavior, intentionally unrecoverable faults, and contact-positive controls in the same world and through the supplied interfaces. All runs use the declared output contract; only the exact seeds and scenario parameters remain withheld.

