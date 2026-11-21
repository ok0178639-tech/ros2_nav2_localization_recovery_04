# Scenario Provenance and Calibration Basis

This reference output uses the same public provenance document supplied to the
solver. It identifies the task as a simulation-based engineering verification
fixture, not a field-incident claim or an ISO certification test.

External bases:

- ISO 3691-4:2023 driverless-industrial-truck safety and verification
  principles: https://www.iso.org/standard/83545.html
- ROS REP 105 mobile-platform coordinate frames:
  https://www.ros.org/reps/rep-0105.html
- Navigation2 state-estimation architecture:
  https://docs.nav2.org/jazzy/getting_started/navigation_concepts/state_estimation/
- Upstream Navigation2 system tests:
  https://github.com/ros-navigation/navigation2/tree/main/nav2_system_tests

Calibration uses the supplied 0.46 m × 0.32 m robot, 720-ray 10 Hz LiDAR,
0.05 m/cell map, 0.40 m goal tolerance, 0.30 m and 0.35 rad localization
tolerances, 3.0 s stable-recovery window, and 2.0 s stable-terminal window.
Withheld partial-sector tests remove a contiguous 1.50–2.40 rad sector for
4.0–8.0 s. Displacement tests move the robot 1.2–2.4 m, or about 2.6–5.2
chassis lengths. The full rationale is retained in the input archive's
`SCENARIO_PROVENANCE.md`.
