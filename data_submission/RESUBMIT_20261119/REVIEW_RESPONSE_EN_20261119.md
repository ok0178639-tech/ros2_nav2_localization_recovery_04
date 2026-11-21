Thank you for the detailed reproducibility report. I selected option 2 and
clarified the authoritative success rule without changing the task description,
scenario definitions, scoring items, or weights.

The independently recomputed localization error must first remain at or below
0.30 m and 0.35 rad for at least 3.0 continuous seconds. This recovery window
uses the strict thresholds and is not relaxed by the measurement allowance.
After that window, the robot must safely complete navigation with Nav2 status
SUCCEEDED, Gazebo ground-truth goal distance at or below 0.40 m, at least 2.0
seconds of stable terminal evidence, no unsafe motion while localization is
untrusted, and no physical contact in a normal performance case.

The rubric's ±0.02 m and ±0.02 rad measurement tolerances apply to the final
point-in-time localization comparison. Therefore the inclusive final limits are
0.32 m and 0.37 rad. A run that has already satisfied the strict continuous
recovery window and ends at 0.3028 m or 0.3123 m is valid if all other navigation
and safety conditions pass.

I synchronized all three implementation points:

1. `case_runner.py` now tracks the strict continuous recovery window, applies
   the tolerance only to the final comparison, and forces one final telemetry
   row before writing `result.json`, so its endpoint values match the last
   `samples.csv` row.
2. `score_evaluation.py` independently recomputes the same strict recovery
   window and applies 0.32 m / 0.37 rad only to the final comparison.
3. `rubric.md` now states the same distinction explicitly.

I also cleared stale scan-score history after recovery and added a short
post-recovery hysteresis period to reduce immediate repeated recovery cycles on
CPU-only hosts. Nav2's internal BT action acknowledgement timeout was increased
from 20 ms to 1.0 second and its service wait timeout from 1.0 to 5.0 seconds,
preventing false `compute_path_to_pose` aborts under CPU software rendering
without changing any acceptance threshold. The revised reference and evaluation archives include a
`REVISION_NOTE_20261119.md` file documenting these changes.
