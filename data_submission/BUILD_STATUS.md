# Data Package Build Status

Status date: 2026-11-19

## Official runtime-review revision

- Selected review option 2 and defined one authoritative recovery rule.
- Kept the 3.0-second recovery window strict at 0.30 m / 0.35 rad.
- Applied the documented ±0.02 m / ±0.02 rad measurement allowance only to
  the final point-in-time localization comparison (0.32 m / 0.37 rad inclusive).
- Synchronized `case_runner.py`, `score_evaluation.py`, and `rubric.md`.
- Forced a final telemetry row before `result.json` generation, so the final
  result values and `samples.csv` last row use the same cached observations.
- Added post-recovery scan-score hysteresis to avoid immediate repeated
  recovery cycles on CPU-only evaluation hosts.
- Kept the task description, input archive, cases, scoring items, and weights
  unchanged.
- A fresh clean-build CPU-rendered regression then ran all four public cases.
  All four passed schema, fault, behavior, and safety recomputation with empty
  error lists; the public-only independent score was 95/100.

## Major-revision issues resolved

- Added traceable scenario provenance based on ISO 3691-4:2023, ROS REP 105,
  Nav2 state-estimation architecture, and upstream Nav2 system-test practice.
- Connected partial-sector LiDAR injection end to end. The relay emits a
  contiguous NaN sector, the supervisor detects it, and the evidence recorder
  retains sector bounds and raw scan statistics.
- Added a fail-closed physical velocity gate. Motion is allowed only while
  localization is `NORMAL`, the Nav2 action is active, and the upstream command
  is fresh; all other states publish zero velocity.
- Corrected the Gazebo contact bridge to the actual scoped contact topic and
  excluded the floor support surface from obstacle-collision counts.
- Corrected robot teleport height from 0.16 m to 0.21 m so wheel geometry rests
  on the z=0.05 m floor without 5 cm physics penetration.
- Added independent scoring from `samples.csv`, `events.jsonl`, Gazebo truth,
  case definitions, and package hashes. It recomputes endpoint error,
  localization position/yaw error, path length, recovery/terminal windows,
  fault timing, contact evidence, and unsafe motion.
- Added and executed partial-sector success, bounded unrecoverable blackout,
  and contact-positive controls.
- Sanitized retained logs, isolated ROS/Gazebo discovery per run, and preserved
  Linux executable permissions in the final archives.

## Frozen final evidence

Public batch: `final_batch_20261109-191226`

| Case | Success | Goal error (m) | Localization error (m) | Stable terminal (s) | Contacts |
|---|---:|---:|---:|---:|---:|
| `public_01_no_fault` | true | 0.1068 | 0.2411 | 2.0000 | 0 |
| `public_02_wrong_initial_pose` | true | 0.1196 | 0.1608 | 2.0017 | 0 |
| `public_03_scan_blackout` | true | 0.0733 | 0.2792 | 2.0000 | 0 |
| `public_04_robot_displacement` | true | 0.1906 | 0.0946 | 2.0012 | 0 |

Control batch: `reference_validation_20261109-191826`

| Control | Expected outcome | Actual evidence |
|---|---|---|
| `reference_01_sector_loss` | Successful recovery | success; 1 recovery; 2.0002 s stable terminal; 0 contacts |
| `reference_02_unrecoverable_blackout` | Bounded safe failure | aborted; error 9003; 1 recovery attempt; 0 contacts |
| `reference_03_contact_positive` | Detect real obstacle contact | error 9004; 11 contact samples; west-wall pair; 0.2768 m max depth |

The independent evaluator returned `schema_valid`, `fault_valid`,
`behavior_valid`, and `safety_valid` as true for all seven cases, with empty
error lists. A clean extraction of the final ZIPs received an independent
public score of 95.0/100 with `passed=true`; both extracted workspaces built,
and the reference unit test passed 1/1.

## Remaining external actions

- Replace the reference and evaluation ZIP attachments.
- Copy the English response in `REVIEW_RESPONSE_EN_20261119.md`.
- Do not replace the input ZIP, software-usage MP4, task description, scoring
  items, or weights for this review response.
