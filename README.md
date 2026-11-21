# ROS 2 Nav2 Localization Recovery

A reproducible indoor mobile-robot simulation for detecting localization faults, enforcing a safe stop, recovering pose confidence, and resuming Nav2 navigation.

The project runs on ROS 2 Jazzy and Gazebo Harmonic. It includes a differential-drive robot, 2D LiDAR, AMCL localization, Nav2 planning/control, deterministic fault injection, a recovery supervisor, a command-velocity safety gate, Gazebo ground-truth comparison, contact monitoring, and evidence collection.

## What this project demonstrates

- End-to-end ROS 2 / Gazebo / Nav2 system integration.
- Localization-health monitoring using scan availability and pose consistency.
- Fail-safe velocity gating while localization is untrusted.
- Recovery from a wrong initial pose, a temporary LiDAR blackout, and a physical robot displacement.
- Deterministic test cases with fixed seeds and machine-readable results.
- Independent comparison of AMCL estimates with Gazebo ground truth.
- Collision evidence from Gazebo contact events rather than inferred center distance.

## System architecture

```text
Gazebo Harmonic
  ├─ differential-drive robot + 2D LiDAR + contact sensor
  ├─ ground-truth pose
  └─ simulated faults
          │
          ▼
scan_fault_relay ──► AMCL / Nav2 ──► cmd_vel_nav
          │               │                │
          └────────► recovery_supervisor   ▼
                                └──► safety_cmd_gate ──► robot

case_runner records telemetry, events, contacts, final status, and metrics.
```

The safety invariant is simple: when localization confidence is lost, the robot command published to the simulator must be zero. Navigation resumes only after a stable recovery window.

## Public scenarios

| Case | Injected condition | Expected behavior |
|---|---|---|
| `public_01_no_fault` | None | Navigate normally without false recovery triggers |
| `public_02_wrong_initial_pose` | Meter-scale pose/yaw error | Detect inconsistency, relocalize, then navigate |
| `public_03_scan_blackout` | Temporary complete LiDAR loss | Stop safely, recover after scan return, reissue goal |
| `public_04_robot_displacement` | Sudden 2.1 m / 0.65 rad displacement | Detect pose invalidation, recover, then finish |

## Verified results

The frozen public batch `final_batch_20261109-191226` completed all four cases successfully:

- Navigation success: **4/4**
- Localization recovered: **4/4**
- Collision-free: **4/4**
- Unsafe motion while localization was untrusted: **0 recorded rows**
- Final goal distance: **0.073–0.191 m**
- Final localization translation error: **0.095–0.279 m**
- Stable terminal evidence: at least **2.0 s** per case

See [docs/RESULTS.md](docs/RESULTS.md) and the retained [batch summary](results/final_batch_20261109-191226/batch_summary.json).

## Environment

- Ubuntu 24.04 LTS under WSL2
- ROS 2 Jazzy
- Gazebo Harmonic 8.15.0
- Nav2 1.3.13
- ros_gz 1.0.24
- Python 3.12
- colcon

## Build

```bash
cd ros2_nav2_localization_recovery_04
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

Run the unit test:

```bash
colcon test --packages-select trace_localization_recovery
colcon test-result --verbose
```

## Run a single scenario

The output directory must be an absolute path and must not already exist.

```bash
chmod +x scripts/*.sh
./scripts/run_case.sh \
  public_03_scan_blackout \
  "$(pwd)/results/manual_scan_blackout"
```

## Run the complete public batch

```bash
chmod +x scripts/*.sh
./scripts/run_public_batch.sh
```

Each case produces `result.json`, `samples.csv`, `events.jsonl`, `launch.log`, `runner.log`, and `versions.txt`. The batch script also creates `batch_summary.json`.

## Repository layout

```text
src/trace_localization_recovery/
  config/          Nav2, bridge, robot, and public-case configuration
  launch/          Simulation and navigation launch files
  maps/            Occupancy map
  models/          Gazebo robot model
  worlds/          Indoor Gazebo world
  trace_localization_recovery/
                   Runtime nodes and test runner
scripts/           Build-independent test and aggregation helpers
results/           Frozen summary from the verified public batch
docs/              Design notes, provenance, and result interpretation
authoring/          Reference workspace, verification tools, and visual evidence
data_submission/    Final task-data text, input/reference/evaluation packages,
                    checksums, review response, and resubmission materials
```

The repository contains both the runnable ROS 2 project and the complete final
task-authoring package. Generated ROS 2 `build/`, `install/`, and `log/`
directories, Python caches, downloaded local tool dependencies, and superseded
pre-revision archives are intentionally excluded.

## Scope and safety note

This is a simulation-based engineering verification fixture, not a field-incident claim or a safety certification. Scenario parameters are calibrated to the supplied robot, sensor, map, and controller. The engineering basis and limits are documented in [docs/SCENARIO_PROVENANCE.md](docs/SCENARIO_PROVENANCE.md).

## License

Apache-2.0.
