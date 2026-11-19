# Scenario Provenance and Calibration Basis

## Status of this fixture

This task is a simulation-based engineering verification fixture, not a claim
that a field incident occurred and not an ISO certification test. The fault
classes are traceable to published mobile-robot architecture and machinery
safety verification principles; the numeric ranges are calibrated to the
supplied robot, sensor, map, and controller. Exact withheld seeds vary only
within the documented ranges.

## External engineering basis

1. **ISO 3691-4:2023, _Industrial trucks — Safety requirements and
   verification — Part 4: Driverless industrial trucks and their systems_.**
   The standard covers autonomous mobile robots, operating-zone hazards,
   protective/risk-reduction measures, stop functions, loss of communication,
   and verification. This task uses those general principles to require a
   fail-safe stop when localization evidence is untrusted and objective
   verification of stop/contact behavior. Official record:
   https://www.iso.org/standard/83545.html
2. **ROS REP 105, _Coordinate Frames for Mobile Platforms_.** The task follows
   the `map -> odom -> base_link` localization/odometry separation and tests
   recovery of the globally referenced transform without corrupting continuous
   odometry. https://www.ros.org/reps/rep-0105.html
3. **Navigation2 state-estimation architecture.** Nav2 documents that the
   positioning system supplies `map -> odom` and odometry supplies
   `odom -> base_link`; this is the runtime boundary used by the fixture.
   https://docs.nav2.org/jazzy/getting_started/navigation_concepts/state_estimation/
4. **Navigation2 system tests.** The upstream Navigation2 repository includes
   system-level tests that launch the actual navigation stack and determine
   results from runtime behavior. This fixture extends that pattern with fault
   injection, Gazebo truth, contact evidence, and retained telemetry.
   https://github.com/ros-navigation/navigation2/tree/main/nav2_system_tests

## Local parameter calibration

| Parameter | Basis in supplied assets | Verification intent |
|---|---|---|
| Robot chassis | 0.46 m × 0.32 m, from `model.sdf` | Converts error/displacement magnitudes into robot-body scale. |
| LiDAR | 720 rays over 2π rad at 10 Hz; 0.12–12.0 m range | Supports time-window and partial-field-of-view degradation tests. |
| Map | 0.05 m/cell; 400 × 320 cells | Sets the numerical resolution floor for pose comparisons. |
| Goal tolerance | 0.40 m | Smaller than one chassis length while allowing Nav2 terminal settling. |
| Localization tolerance | 0.30 m and 0.35 rad | Requires map alignment materially tighter than one chassis length and about 20°. |
| Stable recovery | 3.0 s | Requires about 30 consecutive LiDAR updates, not a one-sample recovery claim. |
| Stable terminal state | 2.0 s | Requires about 20 LiDAR updates and 40 velocity-smoother cycles at the endpoint. |
| Complete blackout | 3.5–7.0 s in withheld performance cases | Exceeds the 0.75 s missing-scan detector while remaining recoverable. |
| Partial-sector loss | contiguous 1.50–2.40 rad sector for 4.0–8.0 s | Removes about 24–38% of a 360° scan, representing substantial partial occlusion rather than a single bad ray. |
| Robot displacement | 1.2–2.4 m plus bounded yaw change | About 2.6–5.2 chassis lengths, large enough to invalidate local pose continuity. |
| Wrong initial pose | metre-scale translation and 0.55–1.25 rad yaw offset | Forces real global localization rather than ordinary AMCL jitter correction. |

## Required controls

- A no-fault control detects false recovery triggers.
- A persistent blackout control verifies bounded safe failure rather than false
  success.
- A deliberate contact-positive control verifies that the Gazebo contact path
  can report a real positive event; it is not treated as a successful
  navigation case.

These controls, raw evidence, and tolerances make the result independently
falsifiable. Candidate booleans never override Gazebo truth or recomputed
telemetry.
