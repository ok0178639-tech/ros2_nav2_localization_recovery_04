#!/usr/bin/env python3
"""Generate deterministic withheld localization-recovery scenarios."""

import argparse
import json
import random
from pathlib import Path


GOALS = [
    [7.2, -5.7, 0.0],
    [7.0, 5.8, 1.57],
    [4.8, 5.9, 1.57],
    [6.8, -3.1, 0.0],
]


def build_cases(seed: int, count: int, include_controls: bool = True) -> dict:
    rng = random.Random(seed)
    cases = {}
    fault_types = [
        'wrong_initial_pose', 'scan_blackout', 'scan_sector_loss',
        'robot_displacement', 'none',
    ]
    for index in range(count):
        fault_type = fault_types[index % len(fault_types)]
        case_id = f'hidden_{index + 1:02d}_{fault_type}'
        case_seed = rng.randrange(1, 2**31 - 1)
        case = {
            'seed': case_seed,
            'start': [-7.0, -5.5, 0.0],
            'goal': list(rng.choice(GOALS)),
        }
        if fault_type == 'wrong_initial_pose':
            case['initial_estimate'] = [
                round(-7.0 + rng.uniform(1.2, 2.8), 3),
                round(-5.5 + rng.uniform(1.0, 2.5), 3),
                round(rng.uniform(0.55, 1.25), 3),
            ]
            case['initial_covariance_xyyaw'] = [0.20, 0.20, 0.15]
            case['fault'] = {'type': fault_type}
        elif fault_type == 'scan_blackout':
            case['initial_estimate'] = list(case['start'])
            case['fault'] = {
                'type': fault_type,
                'start_after_navigation_sec': round(rng.uniform(6.0, 14.0), 3),
                'duration_sec': round(rng.uniform(3.5, 7.0), 3),
            }
        elif fault_type == 'scan_sector_loss':
            case['initial_estimate'] = list(case['start'])
            centre = rng.uniform(-2.2, 2.2)
            width = rng.uniform(1.50, 2.40)
            case['fault'] = {
                'type': fault_type,
                'start_after_navigation_sec': round(rng.uniform(6.0, 14.0), 3),
                'duration_sec': round(rng.uniform(4.0, 8.0), 3),
                'sector_min_rad': round(max(-3.10, centre - width / 2.0), 3),
                'sector_max_rad': round(min(3.10, centre + width / 2.0), 3),
            }
        elif fault_type == 'robot_displacement':
            angle = rng.uniform(-3.14159, 3.14159)
            magnitude = rng.uniform(1.2, 2.4)
            case['initial_estimate'] = list(case['start'])
            case['fault'] = {
                'type': fault_type,
                'start_after_navigation_sec': round(rng.uniform(7.0, 16.0), 3),
                'relative_pose': [
                    round(magnitude * __import__('math').cos(angle), 3),
                    round(magnitude * __import__('math').sin(angle), 3),
                    round(rng.uniform(-0.85, 0.85), 3),
                ],
            }
        else:
            case['initial_estimate'] = list(case['start'])
            case['fault'] = {'type': 'none'}
        cases[case_id] = case
    expectations = {case_id: 'success' for case_id in cases}
    if include_controls:
        # This blackout intentionally outlasts the case timeout. A correct
        # recorder must report bounded failure rather than terminal success.
        cases['control_01_unrecoverable_blackout'] = {
            'seed': rng.randrange(1, 2**31 - 1),
            'start': [-7.0, -5.5, 0.0],
            'goal': [7.2, -5.7, 0.0],
            'initial_estimate': [-7.0, -5.5, 0.0],
            'fault': {
                'type': 'scan_blackout',
                'start_after_navigation_sec': 4.0,
                'duration_sec': 300.0,
            },
        }
        expectations['control_01_unrecoverable_blackout'] = 'bounded_failure'

        # The displacement places the robot into the west boundary wall near
        # the canonical start, validating that Gazebo contact evidence is not
        # silently ignored. Collision is the expected outcome for this control.
        cases['control_02_contact_positive'] = {
            'seed': rng.randrange(1, 2**31 - 1),
            'start': [-7.0, -5.5, 0.0],
            'goal': [7.2, -5.7, 0.0],
            'initial_estimate': [-7.0, -5.5, 0.0],
            'fault': {
                'type': 'robot_displacement',
                'start_after_navigation_sec': 0.5,
                'relative_pose': [-2.9, 0.0, 0.0],
            },
        }
        expectations['control_02_contact_positive'] = 'contact_detected'

    return {
        'schema_version': 1,
        'world': 'localization_lab',
        'robot': 'trace_diffbot',
        'limits': {
            'case_timeout_sec': 210.0,
            'recovery_timeout_sec': 50.0,
            'goal_tolerance_m': 0.40,
            'localization_tolerance_m': 0.30,
            'localization_tolerance_rad': 0.35,
            'stable_recovery_sec': 3.0,
            'terminal_stable_sec': 2.0,
        },
        'cases': cases,
        'expectations': expectations,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--count', type=int, default=12)
    parser.add_argument(
        '--no-controls', action='store_true',
        help='omit the bounded-failure and contact-positive controls')
    args = parser.parse_args()
    if args.count < 4:
        parser.error('--count must be at least 4')
    document = build_cases(args.seed, args.count, not args.no_controls)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # JSON is a strict subset of YAML, so the ROS-side YAML loader accepts this
    # dependency-free output while the evaluator can also parse it as JSON.
    args.output.write_text(
        json.dumps(document, indent=2, sort_keys=False) + '\n', encoding='utf-8')
    print(args.output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
