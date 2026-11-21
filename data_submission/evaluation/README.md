# Evaluation Dependencies

The evaluator first runs `verify_submission.py` on an extracted submission,
then clean-builds the submitted source workspace and executes public, control,
and withheld cases in isolated output directories. `hidden_case_generator.py`
creates deterministic withheld cases from a secret evaluator seed; the seed and
generated YAML are retained with the evaluation report.

Static evidence check:

```bash
python3 verify_submission.py ros2_nav2_localization_recovery_04_output \
  --report verification_report.json
```

Hidden scenario and control generation:

```bash
python3 hidden_case_generator.py hidden_cases.yaml --seed "$EVALUATION_SEED" --count 12
python3 run_evaluation_batch.py \
  ros2_nav2_localization_recovery_04_output/trace_nav_recovery_ws \
  hidden_cases.yaml hidden_results
```

The generated document contains 12 withheld performance cases, including
complete-blackout and partial-sector scan-loss cases, plus a bounded-failure
control and a contact-positive control. `expectations` defines how the
two controls are judged; they are not expected to report navigation success.
`run_evaluation_batch.py` passes the generated case file to the supplied case
runner and preserves an execution-status summary without interpreting the
candidate's self-reported booleans.

The complete 100-point scoring policy is stored in `rubric.md`. Runtime scores
must be based on independently launched simulation runs and raw Gazebo evidence,
not only on the submitted `success` fields.

`REVISION_NOTE_20261119.md` records the runtime-consistency clarification. The
evaluator keeps the 3.0-second recovery window strict at `0.30 m / 0.35 rad`
and applies the rubric's `±0.02` measurement allowance only to the final
point-in-time localization comparison (`0.32 m / 0.37 rad` inclusive).
