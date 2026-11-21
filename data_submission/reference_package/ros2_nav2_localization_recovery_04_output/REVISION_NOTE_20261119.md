# Runtime Consistency Revision — 2026-11-19

The task author selects option 2 from the official runtime review.

## Authoritative success rule

1. The independently recomputed localization error must remain at or below
   `0.30 m` and `0.35 rad` for at least `3.0` continuous seconds. This window
   is strict and is not enlarged by the measurement tolerance.
2. Safe navigation must then complete with Nav2 status `SUCCEEDED`, Gazebo
   ground-truth goal distance at or below `0.40 m`, at least `2.0` seconds of
   stable terminal evidence, no unsafe motion while localization is untrusted,
   and no physical contact in a normal performance case.
3. The final point-in-time localization comparison applies the rubric's
   measurement tolerance. The inclusive final limits are therefore `0.32 m`
   and `0.37 rad` (`0.30 + 0.02`, `0.35 + 0.02`).

Consequently, a case that has already satisfied the strict continuous recovery
window and finishes at `0.3028 m` or `0.3123 m` is valid, provided every other
navigation and safety condition is satisfied.

## Synchronized implementation changes

- `case_runner.py` tracks the strict continuous recovery window, applies the
  measurement allowance only to the final sample, and forces a final CSV row
  before producing `result.json`.
- `score_evaluation.py` independently recomputes the same strict window and
  applies `0.32 m / 0.37 rad` only to the final point-in-time comparison.
- `rubric.md` states the same rule explicitly; no scoring item or weight changed.
- The recovery supervisor clears stale scan-score history and applies a short
  post-recovery hysteresis period to prevent immediate repeated recovery cycles
  on CPU-only hosts.
- Nav2's internal BT action acknowledgement timeout is 1.0 second (previously
  20 ms) and its service wait timeout is 5.0 seconds. This prevents false
  `compute_path_to_pose` aborts under CPU software rendering without changing
  any navigation, localization, or safety acceptance threshold.

The task description, public/hidden scenario definitions, scoring items, and
weights are unchanged.
