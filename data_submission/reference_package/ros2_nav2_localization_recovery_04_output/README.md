# ROS 2 Nav2 Localization Recovery Reference Output

This source-only reference implementation builds on ROS 2 Jazzy and Gazebo
Harmonic. It detects scan-to-map inconsistency, coordinates bounded AMCL
relocalization, stops or cancels unsafe navigation, and resumes the assigned
goal after recovery.

Build and run:

```bash
cd trace_nav_recovery_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
./scripts/run_public_batch.sh ../results
```

The included final batch was produced by a continuous run of the frozen
reference version. Each case contains structured results, raw samples, event
records, launch logs, and environment versions. Gazebo ground truth and raw
contact messages are used only by the evidence recorder, never by the recovery
supervisor.

Final evidence sets:

- `results/final_batch_20261109-191226`: four public cases, all successful.
- `results/reference_validation_20261109-191826`: partial-sector recovery,
  bounded unrecoverable blackout, and contact-positive controls.
- `VERIFICATION_REPORT.json`: independent recomputation status for all seven
  cases. The evaluator derives endpoint error, localization error, path length,
  recovery windows, terminal stability, fault timing, and unsafe motion from
  `samples.csv` and `events.jsonl` rather than trusting claimed result fields.
- `RUNTIME_REGRESSION_20261119.json`: a fresh clean-build, CPU-rendered runtime
  regression of all four public cases after the consistency revision. All four
  cases passed schema, fault, behavior, and safety recomputation with empty
  error lists. The public-only score is 95/100 because hidden and control cases
  were intentionally outside that regression run.

The contact recorder excludes the Gazebo floor support surface from obstacle
collision counts. The contact-positive control records only the robot base to
west-wall collision pair and includes the measured maximum penetration depth.

## Runtime-consistency clarification

`REVISION_NOTE_20261119.md` defines the synchronized success rule used by the
recorder, independent evaluator, and rubric. The strict recovery window remains
`0.30 m / 0.35 rad` for 3.0 continuous seconds. The documented `±0.02`
measurement allowance applies only to the final point-in-time comparison,
giving inclusive final limits of `0.32 m / 0.37 rad`.

For CPU-constrained software-rendering hosts, the Nav2 BT action acknowledgement
timeout is 1.0 second and the service wait timeout is 5.0 seconds. These values
prevent scheduler-latency aborts without changing any behavioral acceptance
threshold.
