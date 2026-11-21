# Input Materials

`trace_nav_recovery_ws` is the source-only ROS 2 workspace supplied to the
task solver. The simulator, map, robot, public scenarios, fault interfaces,
evidence recorder, scripts, and result contract are complete. The recovery
supervisor is intentionally incomplete.

The solver may modify files inside the supplied workspace except for the
ground-truth recording fields, fault event record, assigned case definitions,
and result contract. Generated build artifacts are not included.
