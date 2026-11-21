# Initial Real Runtime Smoke Test — 2026-11-08

This record contains observed results from the first independently authored project build and simulation run. It is not a final benchmark result batch.

## Environment observed

- ROS 2 distribution: Jazzy
- Gazebo Sim: 8.15.0 (Harmonic)
- Nav2 packages: 1.3.13
- RViz2: 14.1.24
- ros_gz: 1.0.24
- rosdep: 0.27.0
- Python: 3.12.3

## Clean build

Command:

```bash
source /opt/ros/jazzy/setup.bash
cd "$HOME/ros2_nav2_localization_recovery_04/reference_ws"
colcon build --symlink-install --event-handlers console_direct+
```

Observed terminal summary:

```text
Finished <<< trace_localization_recovery [3.10s]
Summary: 1 package finished [3.41s]
```

## Gazebo and ROS bridge

Observed topics included:

```text
/clock
/cmd_vel
/contacts_raw
/ground_truth/poses
/odom
/scan
/scan_raw
/tf
/tf_static
```

Observed fault-injection service:

```text
/world/localization_lab/set_pose
```

The scan relay returned a 720-sample range array. The first observed values were approximately `2.8772`, `2.8732`, and `2.8769` metres.

The Gazebo ground-truth stream initially reported the robot near `(-6.9945, -5.5000)`. A real `SetEntityPose` service request moved the model to `(-6.0, -4.5, 0.16)` and returned:

```text
ros_gz_interfaces.srv.SetEntityPose_Response(success=True)
```

The next ground-truth sample reported approximately `(-6.0000002, -4.5, 0.16264)`, proving that the displacement fault path changed simulator state.

## AMCL and Nav2 closed loop

After publishing the correct initial pose `(-7.0, -5.5, 0.0)`, AMCL reported approximately:

```text
position:
  x: -7.00428337659457
  y: -5.502490077317415
orientation:
  z: -0.0023380450469386747
  w: 0.999997266768944
```

A real `NavigateToPose` goal was sent from the current location to `(-5.0, -5.5, 0.0)`. The robot moved under Nav2 control and the action completed with:

```text
Result:
    error_code: 0
error_msg: ''

Goal finished with status: SUCCEEDED
```

Nav2 runtime logging independently confirmed:

```text
Begin navigating from current location (-7.00, -5.50) to (-5.00, -5.50)
Reached the goal!
Goal succeeded
```

## Current limitations

- This was a baseline navigation smoke test, not yet a localization-fault recovery case.
- The final case runner, evidence recorder, recovery supervisor, hidden-case generator, and submission archives are still under construction.
- Manual Ctrl-C shutdown exposed a Python scan-relay exit traceback; the source has been corrected and must be rechecked on the next run.

