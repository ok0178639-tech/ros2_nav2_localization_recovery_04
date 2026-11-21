# Delivery Index

Task: `ros2_nav2_localization_recovery_04`  
Prepared: 2026-11-19 (runtime-consistency revision)

## Final archives

| Archive | Purpose | Size | SHA-256 |
|---|---|---:|---|
| `ros2_nav2_localization_recovery_04_input.zip` | Sanitized Agent input | 42,545 bytes | `73432bd41f1ae2342b40c38bf8ec3a36899f5474b24a96a5a3f28e3593bfbb67` |
| `ros2_nav2_localization_recovery_04_reference.zip` | Revised reference source, frozen public/control evidence, and fresh runtime regression report | 467,797 bytes | `5c766e24d72a2e06a27450b63db37d1c27bae610e83f1313879bd8d4902527cd` |
| `ros2_nav2_localization_recovery_04_evaluation.zip` | Revised independent scorer, verifier, hidden generator, and evaluation runner | 21,484 bytes | `8d22cb13d5be77247556c7ae6a3ce3a01f83ee133fbec4f2cff7a66c22981174` |

## 2026-11-19 runtime-consistency revision

- Selected official-review option 2.
- The continuous recovery window remains strict at 0.30 m / 0.35 rad for
  3.0 seconds.
- The ±0.02 m / ±0.02 rad measurement allowance applies only to the final
  point-in-time comparison, yielding inclusive final limits of 0.32 m / 0.37 rad.
- `case_runner.py`, `score_evaluation.py`, and `rubric.md` now implement the
  same rule.
- No task item, weight, public/hidden case definition, or input archive changed.

## Final verification summary

- Frozen public batch: `final_batch_20261109-191226`.
- Public cases: 4/4 valid and 4/4 successful.
- Control batch: `reference_validation_20261109-191826`.
- Partial-sector recovery: passed.
- Persistent-blackout bounded failure: passed with error code 9003.
- Gazebo contact-positive control: passed with error code 9004, 11 samples,
  west-wall collision pair, and 0.2768 m maximum penetration.
- Independent public score from extracted ZIP: 95.0/100, `passed=true`.
- Fresh post-revision CPU-rendered public regression: 4/4 cases passed schema,
  fault, behavior, and safety checks; `RUNTIME_REGRESSION_20261119.json` records
  the independently recomputed measurements.
- All seven cases: schema, fault, behavior, and safety checks passed with no
  errors after independent raw-evidence recomputation.
- Final ZIP manifests and archive SHA-256 checks: passed.
- Linux executable permissions in ZIP: passed.
- Clean extracted builds: input passed; reference passed.
- Reference unit test: 1 passed; 0 failed; 0 errors; 0 skipped.
- Hidden generator smoke test: 12 performance cases plus 2 controls; includes
  partial-sector, bounded-failure, and contact-positive paths.

## Screen recording

- File: `ros2_nav2_localization_recovery_04_software_usage.mp4`
- Size: 398,049 bytes
- SHA-256: `0897987d39c4269bd0a97711d5e6660924cf1dbfdbd3f4e8579878fd5c5d78f3`

For this returned review, replace only the reference and evaluation archives;
the input archive, video, task description, scoring items, and weights remain
unchanged.
