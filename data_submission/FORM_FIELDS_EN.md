# Data Submission Form — Copy-ready English Content

## 1. Task Short Name

`ros2_nav2_localization_recovery_04`

## 2. Your Name

Enter your legal or platform-registered personal name.

## 3. Industry Domain

Robotics and Autonomous Navigation

## 4. Software & Version

Ubuntu 24.04 LTS (WSL2); ROS 2 Jazzy; Gazebo Harmonic 8.15.0; Nav2 1.3.13; RViz2 14.1.24; ros_gz 1.0.24; SLAM Toolbox 2.8.5; TurtleBot3 2.3.6 / TurtleBot3 Gazebo 2.3.7; colcon 0.3.0; rosdep 0.27.0; Python 3.12.3.

## 5. Software Licensing

Free / Open Source

## 6. Software Usage Screen Recording

Upload `screen_recording/ros2_nav2_localization_recovery_04_software_usage.mp4`. The 109-second H.264 recording contains privacy-cropped Gazebo Harmonic and live RViz2 views from a genuine Nav2 LiDAR-blackout recovery run, followed by a result card generated from the retained raw result. The matching `result.json` and `events.jsonl` are stored beside the video for audit.

## 7. Operating System

Linux

## 8. Task Description

Use the complete text in `instruction.md`.

Revision note: the Agent-visible instruction now explicitly declares partial-sector LiDAR loss, intentionally unrecoverable faults, contact-positive controls, and no-fault controls, together with the expected behavior for each class. Exact seeds and scenario parameters remain withheld.

## 9. Specific Requirements

Output directory: `ros2_nav2_localization_recovery_04_output`.

The output must contain the completed ROS 2 source workspace, exactly one final public result batch, per-case JSON/CSV/JSONL/log/version evidence, an English README, and a SHA-256 manifest. JSON must be UTF-8, must use the field contract defined in the task description, and must not contain NaN or Infinity. Time is measured in seconds, distance in metres, and angles in radians. The final package must not contain generated build artifacts, VCS metadata, caches, symbolic links, or absolute user-specific paths. The supplied ground-truth recorder, fault event record, case assignments, and result contract must not be bypassed or falsified.

## 10. Hidden Challenges and Evaluation Points

Use the complete text in `hidden_challenges.md`. This field is reviewer-only and must not be copied into the Agent-visible task description.

## 11. Input Materials

Upload `archives/ros2_nav2_localization_recovery_04_input.zip`.

## 12. Reference Output & Evaluation Dependencies

Upload `archives/ros2_nav2_localization_recovery_04_reference.zip` and `archives/ros2_nav2_localization_recovery_04_evaluation.zip`. The reference archive contains the expert implementation and a genuine final run. The evaluation archive contains the independent verifier, hidden scenario generator, controls, and scoring configuration.

## 13. Google Drive / Dropbox Link

Leave blank if all archives are below the platform upload limit. Otherwise provide a public-access review link only after confirming permissions in a private/incognito browser session.

## 14. How Should We Verify Success?

Use the complete 100-point rubric in `rubric.md`.

## 15. Time Required to Complete the Task

6–10 hours for an experienced ROS 2 / Nav2 engineer, excluding environment installation.

