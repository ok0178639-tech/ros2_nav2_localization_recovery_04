# Verified Public-Batch Results

Batch: `final_batch_20261109-191226`

All values below were taken from real Gazebo/ROS 2 simulation logs. The batch used one frozen source version, one configuration, and fixed seeds.

| Case | Fault | Success | Collision-free | Recovery latency (s) | Final goal distance (m) | Final localization error (m / rad) | Path length (m) |
|---|---|---:|---:|---:|---:|---:|---:|
| `public_01_no_fault` | none | yes | yes | n/a | 0.107 | 0.241 / 0.007 | 14.597 |
| `public_02_wrong_initial_pose` | wrong initial pose | yes | yes | 6.107 | 0.120 | 0.161 / 0.017 | 23.340 |
| `public_03_scan_blackout` | temporary complete blackout | yes | yes | 7.914 | 0.073 | 0.279 / 0.033 | 14.486 |
| `public_04_robot_displacement` | sudden displacement | yes | yes | 6.157 | 0.191 | 0.095 / 0.020 | 22.136 |

## Evidence interpretation

- `navigation_success` is derived from the Nav2 action result and final pose checks.
- `localization_recovered` requires localization error to remain within the configured translation/yaw limits for the full stable-recovery window.
- `collision_free` is backed by Gazebo contact data; all public cases recorded zero contact samples.
- The independent evidence pass recomputed endpoint error, localization error, path length, contact count, stable windows, and motion while localization was untrusted.
- All four public cases recorded zero untrusted-motion rows.

The full public batch summary is retained in `results/final_batch_20261109-191226/batch_summary.json`. Large raw telemetry and platform-specific assessment artifacts are intentionally excluded from this portfolio repository.
