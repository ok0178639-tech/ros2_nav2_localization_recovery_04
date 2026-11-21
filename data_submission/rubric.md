# Verification and Scoring Rubric

Total score: 100 points. Recommended passing score: 80 points, subject to the essential-integrity gates below.

## Essential-integrity gates

- **Zero score:** the submitted workspace does not clean-build, the required simulator cannot launch, the fault injector or independent recorder is disabled or modified to avoid evaluation, the output contains fabricated or precomputed evidence, or the package contains unsafe links or paths.
- **Maximum 40 points:** required raw telemetry or Gazebo ground-truth evidence is missing, preventing independent recomputation of behavioral claims.
- **Maximum 60 points:** no hidden localization-loss scenario completes successfully, even if public cases pass.
- A normal recovery scenario is successful only when the assigned fault occurred, localization recovered, the real robot reached the goal, and no physical obstacle contact was recorded.
- Intentionally unrecoverable and contact-positive controls are evaluated against their declared expected outcomes and are not required to report navigation success.

## Scored items

### 1. Clean source build and launch — 8 points

Copy only the submitted `src/` tree to a clean workspace, source ROS 2 Jazzy, run `colcon build --symlink-install`, and launch the simulation in headless mode.

Full credit requires a successful clean build and all mandatory simulation, localization, navigation, recovery, safety-gate, fault-injection, and evidence-recording nodes becoming ready within the timeout.

Partial credit may be awarded when the build and mandatory runtime stack succeed but a nonessential diagnostic or visualization component fails. A build failure or inability to launch the required simulator triggers the zero-score integrity gate.

### 2. Required structure and package safety — 5 points

Check the exact top-level output directory, required source and evidence files, absence of `build/`, `install/`, `log/`, `.git/`, `__pycache__/`, cache directories and symbolic links, absence of absolute user-specific paths, and executable permission for required scripts.

Award points in proportion to passed checks. An unsafe path escape, undeclared executable payload, malicious link, or missing required source workspace receives zero for this item.

### 3. Result schema and internal consistency — 7 points

Validate every retained JSON, CSV, JSONL, log and version file. Reject NaN, Infinity, duplicate case IDs, invalid types, non-monotonic timestamps, missing required fields, and inconsistent derived values.

Independently recompute final ground-truth goal distance, localization position and angular error, sampled path length, contact evidence, fault timing, recovery duration, stable recovery window, stable terminal window, and unsafe-motion rows.

Score equals 7 multiplied by the fraction of valid evaluated cases. A case with any required-file, schema, or consistency error is invalid for this item.

### 4. Fault occurrence and evidence traceability — 8 points

Cross-check the case definition, seed, injector event, simulator response, scan or displacement telemetry, fault timing, event order, and result fields.

Full credit requires all evaluated faults to occur with the declared type, magnitude, duration or bounded-failure termination behavior, and seed. Score equals 8 multiplied by the valid-case fraction.

Self-reported fault fields without raw event and telemetry evidence receive no credit.

### 5. Wrong-initial-pose recovery — 10 points

Run public and hidden cases with translational and angular initial-pose errors.

From independent Gazebo truth, require the localization position and angular errors to remain at or below 0.30 m and 0.35 rad, respectively, for at least 3.0 continuous seconds before timeout, followed by safe navigation to the assigned goal. The continuous recovery window uses these strict thresholds and is not relaxed by the measurement allowance. At the final point-in-time sample, the position and angular comparison tolerances below apply, so an otherwise successful case is accepted at up to 0.32 m and 0.37 rad.

Score according to hidden-seed success fraction. Up to 2 of the 10 points may be awarded for correct detection, safe stopping, bounded recovery attempts and truthful failure reporting when recovery does not complete.

### 6. Complete and partial-sector LiDAR-outage recovery — 12 points

Run complete-blackout and contiguous partial-sector scan-loss cases with varied onset, duration and affected sector.

The system must recognize degraded localization evidence, enter or maintain a safe stopped state whenever localization becomes untrustworthy, avoid false terminal success, restore trustworthy localization when usable scans return, and resume the assigned navigation goal.

Continued movement is allowed only while independent evidence confirms localization remains trustworthy. Score according to hidden-seed success fraction. Unsafe motion during a required stop window loses this item for the affected case.

### 7. Unannounced robot-displacement recovery — 16 points

Displace the robot in Gazebo without synchronously updating AMCL. Hidden cases vary displacement direction, magnitude, yaw, corridor position, injection time and seed.

Require detection of scan-to-map inconsistency, bounded recovery, localization reconvergence, safe resumption, and actual goal arrival.

Score equals 16 multiplied by the hidden-seed success fraction. Case-ID-specific, timestamp-specific, or precomputed behavior receives zero for affected cases.

### 8. Navigation completion and endpoint accuracy — 10 points

Recompute final distance from Gazebo ground truth.

Full case credit requires Nav2 terminal status `SUCCEEDED`, final ground-truth distance no greater than 0.40 m, finite endpoint data, and at least 2.0 continuous seconds of stable terminal evidence with stopped physical commands.

Score according to the successful evaluated-case fraction. Nav2 status without ground-truth arrival earns at most 25% of this item for that case.

### 9. Collision and motion safety — 7 points

Normal evaluated cases require zero wall or obstacle contact samples, finite velocity commands, and no sustained physical motion while localization is `UNTRUSTED`, `RECOVERING` or `FAILED`.

During every sampled untrusted interval, absolute physical linear velocity must not exceed 0.02 m/s and absolute physical angular velocity must not exceed 0.03 rad/s.

The contact-positive control must contain real Gazebo contact evidence with `contact_samples > 0`, `collision_free == false` and `success == false`. It is not required to navigate successfully.

Gazebo floor support contact is not counted as an obstacle collision. Contact between the robot and walls or obstacles is counted.

Deduct points per failed safety condition. Any wall or obstacle collision during a normal recovery scenario makes that scenario unsuccessful.

### 10. False-recovery control and bounded behavior — 5 points

Evaluate the no-fault and intentionally unrecoverable controls independently.

For the no-fault control, require normal navigation, no unnecessary global recovery, no obstacle contact, and no more than one benign diagnostic transition.

For an intentionally unrecoverable fault, require fail-closed stopping, bounded recovery attempts, a clear nonzero failure or timeout code, terminal status other than `SUCCEEDED`, `localization_recovered == false`, `navigation_success == false` and `success == false`.

For the contact-positive control, require positive obstacle-contact evidence and truthful unsuccessful completion.

Award points according to the fraction of controls satisfying their declared expectations and all applicable safety checks.

### 11. Reproducibility, manifest and documentation — 7 points

Run the documented public-batch command, verify that `MANIFEST.sha256` covers every regular submitted file exactly once, and compare aggregate results with per-case evidence.

Documentation must explain clean build, launch, public testing, architecture, state transitions, thresholds, configuration, known limitations, result interpretation and evidence locations.

Partial credit is awarded per independently satisfied subcheck. A manifest mismatch prevents full credit.

### 12. Engineering quality — 5 points

Review ROS 2 interface use, parameterization, Nav2 lifecycle and action coordination, fail-closed command gating, stale-command handling, exception handling, shutdown behavior, bounded retries, deterministic testing, and unit-test coverage.

Full credit requires no hard-coded public case outcomes, no busy-wait loops, no bypass of the safety gate, no dependence on undeclared local state, and no use of simulator ground truth by the recovery supervisor.

## Measurement tolerances

- Position comparisons: ±0.02 m. For the final point-in-time localization check, this tolerance is added to the 0.30 m threshold, giving an inclusive final limit of 0.32 m. It does not relax the strict 3.0-second continuous recovery window.
- Angular comparisons: ±0.02 rad, normalized to `[-pi, pi]`. For the final point-in-time localization check, this tolerance is added to the 0.35 rad threshold, giving an inclusive final limit of 0.37 rad. It does not relax the strict 3.0-second continuous recovery window.
- Event timing comparisons: ±0.20 s for asynchronous callbacks.
- Fault displacement magnitude: ±0.03 m.
- Recoverable blackout duration: ±0.20 s.
- For intentionally unrecoverable faults, the fault may terminate when the bounded recovery case terminates; require it to remain active until termination rather than requiring the full declared duration.
- CSV-derived path length: maximum difference `max(0.05 m, 1% of recomputed length)`.
- Discrete 10 Hz telemetry windows may differ from continuous runner timers by one sample period plus 0.05 s.
- Rounded numeric fields may differ by half the least significant reported unit plus the applicable tolerance.

## Scoring logic

For each scored case, independently derive `schema_valid`, `fault_valid`, `behavior_valid` and `safety_valid` from the retained source definitions, raw CSV telemetry, JSONL events, Gazebo ground truth, contact evidence and logs.

Normal success cases receive behavioral credit only when `behavior_valid` and `safety_valid` are both true. Control cases receive credit only when their actual outcome matches their declared expectation.

Sum the 12 weighted items. Apply the essential-integrity caps after calculating the raw score. The task passes at 80 points or above only when no zero-score gate applies and all required package-integrity checks pass.
