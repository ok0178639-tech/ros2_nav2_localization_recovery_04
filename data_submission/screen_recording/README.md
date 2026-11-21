# Software Usage Screen Recording

Upload `ros2_nav2_localization_recovery_04_software_usage.mp4` in the Software
Usage Screen Recording field.

The 109-second, 1280 x 720 H.264 video contains a privacy-cropped Gazebo
Harmonic indoor-world view and a live RViz2 recording from a genuine ROS 2
Jazzy / Nav2 run. It is followed by a result card generated directly from the
retained `result.json`.
The recorded case is `public_03_scan_blackout`.

Recorded outcome:

- LiDAR blackout: 14.17 to 18.67 seconds;
- localization-loss detection: 14.91 seconds;
- recovery completed: 22.86 seconds;
- recovery latency: 7.95 seconds;
- Nav2 navigation success: true;
- localization recovered: true;
- collision free: true;
- final ground-truth goal distance: 0.076 m;
- final localization error: 0.277 m;
- contact samples: 0;
- terminal status: 4 (`SUCCEEDED`).

`recorded_case_result.json` and `recorded_case_events.jsonl` are the unedited
structured evidence corresponding to the recording. Verify all four files with
`SCREEN_RECORDING.sha256` before upload.
