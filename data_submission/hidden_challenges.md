# Hidden Challenges and Evaluation Points

This text is for task authors and reviewers. It must not be included in the Agent-visible instruction or input archive.

1. **Estimator confidence is not ground truth.** AMCL may continue publishing plausible poses during scan loss or after a robot displacement. The solution must infer loss of localization from runtime consistency and recover through real ROS 2 interfaces. Merely checking whether `/amcl_pose` exists is insufficient.

2. **Fault timing is asynchronous.** Injection, simulator state, ROS time, sensor delivery, Nav2 action state, and recorded events do not share a perfectly aligned callback boundary. The evaluator uses event windows and monotonic timestamps rather than requiring equality at one sample.

3. **A navigation action may remain active while localization is wrong.** A valid solution must avoid unsafe motion, coordinate recovery with Nav2 lifecycle/action state, and resume navigation without falsely treating an active goal as proof of success.

4. **Recovery must be bounded and repeatable.** Hidden runs vary the fault start time, blackout duration, displacement direction, displacement magnitude, initial-pose error, and random seed within declared ranges. A solution tuned to public case IDs or exact timestamps should fail.

5. **Independent simulator truth decides success.** Final goal distance, localization error, path length, contact state, and actual fault occurrence are reconstructed from Gazebo ground truth and raw samples. Candidate-generated booleans are cross-checked and cannot independently earn credit.

6. **Positive and negative controls are required.** A no-fault case checks that recovery logic does not create unnecessary resets. An unrecoverable/timeout control checks that the recorder does not label every terminal state as success. A contact-positive control validates the collision evidence path.

7. **Stale and malformed evidence must be rejected.** The verifier checks batch naming, seed/case consistency, monotonic timestamps, finite values, required event ordering, per-case uniqueness, result-to-telemetry recomputation, manifest coverage, and clean-package safety.

8. **No single fixed threshold is universally sufficient.** Sparse scans, corridor symmetry, robot motion, and AMCL covariance can create ambiguous signals. The strongest solutions combine multiple signals and use stateful hysteresis rather than a single instantaneous trigger.

9. **Clean-build behavior matters.** The final archive is copied to a new path and built without generated directories. Undeclared dependencies, absolute paths, hidden user-home files, or reliance on a prior overlay must fail.

10. **Evidence must prove continuous behavior.** A successful terminal pose alone is insufficient. Events and samples must show that the specified fault actually occurred, was detected, recovery ran, localization reconverged, navigation resumed, and the robot reached the assigned goal without contact.

