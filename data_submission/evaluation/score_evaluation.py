#!/usr/bin/env python3
"""Independently recompute the localization-recovery rubric from raw evidence."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import stat
import sys


WEIGHTS = {
    'clean_build_and_launch': 8,
    'structure_and_safety': 5,
    'schema_and_consistency': 7,
    'fault_traceability': 8,
    'wrong_initial_pose': 10,
    'lidar_outage': 12,
    'robot_displacement': 16,
    'navigation_and_endpoint': 10,
    'collision_and_motion_safety': 7,
    'controls_and_bounded_behavior': 5,
    'reproducibility_and_documentation': 7,
    'engineering_quality': 5,
}

REQUIRED_RESULT_FIELDS = {
    'schema_version', 'case_id', 'seed', 'fault_type', 'fault_injected',
    'fault_start_sec', 'fault_end_sec', 'detection_time_sec',
    'recovery_start_sec', 'recovery_end_sec', 'recovery_latency_sec',
    'navigation_success', 'localization_recovered', 'collision_free', 'success',
    'terminal_status', 'error_code', 'error_message', 'goal',
    'final_ground_truth_pose', 'final_estimated_pose', 'final_goal_distance_m',
    'final_localization_error_m', 'final_localization_error_rad',
    'max_post_fault_localization_error_m',
    'max_post_fault_localization_error_rad', 'path_length_m',
    'terminal_stable_duration_sec', 'wall_duration_sec', 'odom_samples',
    'scan_samples', 'amcl_samples', 'ground_truth_samples', 'cmd_vel_samples',
    'contact_samples', 'recovery_attempts', 'goal_reissues',
}

REQUIRED_SAMPLE_FIELDS = {
    'wall_time_sec', 'ros_time_sec', 'ground_truth_x', 'ground_truth_y',
    'ground_truth_yaw', 'estimated_x', 'estimated_y', 'estimated_yaw',
    'odom_x', 'odom_y', 'odom_yaw', 'localization_error_m',
    'localization_error_rad', 'scan_min_m', 'scan_finite_count',
    'scan_max_nonfinite_run',
    'scan_max_nan_run',
    'cmd_linear_x', 'cmd_angular_z', 'contact_count',
    'contact_sample_count', 'recovery_state', 'fault_active',
}

NUMERIC_SAMPLE_FIELDS = REQUIRED_SAMPLE_FIELDS - {'recovery_state'}
REQUIRED_CASE_FILES = {
    'result.json', 'samples.csv', 'events.jsonl', 'launch.log', 'runner.log',
    'versions.txt',
}
USER_PATH_PATTERNS = (
    re.compile(r'/home/[^/\s]+/'),
    re.compile(r'/mnt/[a-zA-Z]/Users/[^/\s]+/', re.IGNORECASE),
    re.compile(r'[A-Za-z]:\\Users\\[^\\\s]+\\', re.IGNORECASE),
)


def strict_json(path: Path):
    value = json.loads(
        path.read_text(encoding='utf-8'),
        parse_constant=lambda token: (_ for _ in ()).throw(
            ValueError(f'non-finite JSON constant {token}')),
    )
    assert_finite_tree(value, str(path))
    return value


def assert_finite_tree(value, label: str) -> None:
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f'{label}: non-finite number')
    if isinstance(value, dict):
        for key, item in value.items():
            assert_finite_tree(item, f'{label}.{key}')
    elif isinstance(value, list):
        for index, item in enumerate(value):
            assert_finite_tree(item, f'{label}[{index}]')


def finite_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def angle_error(first: float, second: float) -> float:
    return abs(math.atan2(math.sin(first - second), math.cos(first - second)))


def close(first: float, second: float, tolerance: float) -> bool:
    return abs(first - second) <= tolerance


def load_cases(path: Path) -> dict:
    text = path.read_text(encoding='utf-8')
    try:
        document = json.loads(text)
    except json.JSONDecodeError:
        try:
            import yaml
        except ImportError as exc:
            raise RuntimeError('PyYAML is required for YAML case files') from exc
        document = yaml.safe_load(text)
    if not isinstance(document, dict) or not isinstance(document.get('cases'), dict):
        raise ValueError('case file must contain a cases mapping')
    return document


def verify_manifest(root: Path) -> tuple[bool, list[str]]:
    errors = []
    manifest = root / 'MANIFEST.sha256'
    if not manifest.is_file():
        return False, ['missing MANIFEST.sha256']
    expected = {}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        digest, separator, relative = line.partition('  ')
        relative = relative.replace('\\', '/')
        if (
                not separator or not re.fullmatch(r'[0-9a-fA-F]{64}', digest)
                or not relative or relative in expected):
            errors.append(f'invalid manifest line: {line!r}')
            continue
        expected[relative] = digest.lower()
    actual = sorted(
        path.relative_to(root).as_posix() for path in root.rglob('*')
        if path.is_file() and path != manifest)
    if sorted(expected) != actual:
        errors.append('manifest coverage does not match regular files exactly')
    for relative in sorted(set(actual) & set(expected)):
        digest = hashlib.sha256((root / relative).read_bytes()).hexdigest()
        if digest != expected[relative]:
            errors.append(f'manifest digest mismatch: {relative}')
    return not errors, errors


def package_checks(root: Path) -> dict:
    errors = []
    forbidden_dirs = {'build', 'install', 'log', '.git', '__pycache__'}
    for path in root.rglob('*'):
        relative = path.relative_to(root)
        if path.is_symlink():
            errors.append(f'symbolic link forbidden: {relative}')
        if path.is_dir() and path.name in forbidden_dirs:
            errors.append(f'generated directory forbidden: {relative}')
        if path.is_file() and path.stat().st_size <= 5_000_000:
            try:
                text = path.read_text(encoding='utf-8')
            except (UnicodeDecodeError, OSError):
                continue
            for pattern in USER_PATH_PATTERNS:
                if pattern.search(text):
                    errors.append(f'user-specific absolute path: {relative}')
                    break
    scripts = list((root / 'trace_nav_recovery_ws' / 'scripts').glob('*.sh'))
    if os.name != 'nt':
        for script in scripts:
            if not script.stat().st_mode & stat.S_IXUSR:
                errors.append(f'script is not executable: {script.relative_to(root)}')
    manifest_valid, manifest_errors = verify_manifest(root)
    errors.extend(manifest_errors)
    return {'passed': not errors, 'manifest_valid': manifest_valid, 'errors': errors}


def read_samples(path: Path) -> tuple[list[dict], list[str]]:
    errors = []
    with path.open('r', encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        if not fields or len(fields) != len(set(fields)):
            return [], ['empty or duplicate CSV headers']
        missing = sorted(REQUIRED_SAMPLE_FIELDS - set(fields))
        if missing:
            errors.append(f'missing sample fields: {missing}')
        raw_rows = list(reader)
    if len(raw_rows) < 20:
        errors.append('fewer than 20 telemetry rows')
    rows = []
    previous_time = -math.inf
    for line_number, raw in enumerate(raw_rows, start=2):
        row = dict(raw)
        for field in NUMERIC_SAMPLE_FIELDS:
            value = raw.get(field, '')
            if value == '':
                row[field] = None
                continue
            try:
                parsed = float(value)
            except ValueError:
                errors.append(f'line {line_number}: {field} is not numeric')
                row[field] = None
                continue
            if not math.isfinite(parsed):
                errors.append(f'line {line_number}: {field} is non-finite')
            row[field] = parsed
        wall_time = row.get('wall_time_sec')
        if wall_time is None or wall_time < previous_time:
            errors.append(f'line {line_number}: non-monotonic wall_time_sec')
        else:
            previous_time = wall_time
        rows.append(row)
    return rows, errors


def read_events(path: Path) -> tuple[list[dict], list[str]]:
    errors = []
    events = []
    previous = -math.inf
    for line_number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), start=1):
        try:
            event = json.loads(
                line, parse_constant=lambda token: (_ for _ in ()).throw(
                    ValueError(f'non-finite JSON constant {token}')))
            assert_finite_tree(event, f'event line {line_number}')
            wall = float(event['wall_time_sec'])
            if not math.isfinite(wall) or wall < previous:
                errors.append(f'line {line_number}: non-monotonic event time')
            previous = wall
            events.append(event)
        except Exception as exc:
            errors.append(f'line {line_number}: {exc}')
    return events, errors


def final_pose(rows: list[dict], prefix: str):
    for row in reversed(rows):
        pose = [row.get(f'{prefix}_{axis}') for axis in ('x', 'y', 'yaw')]
        if all(finite_number(value) for value in pose):
            return pose
    return None


def recompute_path_length(rows: list[dict]) -> float:
    total = 0.0
    previous = None
    for row in rows:
        point = (row.get('ground_truth_x'), row.get('ground_truth_y'))
        if not all(finite_number(value) for value in point):
            continue
        if previous is not None:
            step = math.hypot(point[0] - previous[0], point[1] - previous[1])
            if step < 0.20:
                total += step
        previous = point
    return total


def continuous_window(rows: list[dict], predicate) -> float:
    best = 0.0
    start = None
    previous = None
    for row in rows:
        wall = row.get('wall_time_sec')
        if wall is None:
            continue
        if predicate(row):
            if start is None or (previous is not None and wall - previous > 0.35):
                start = wall
            best = max(best, wall - start)
        else:
            start = None
        previous = wall
    return best


def event_by_name(events: list[dict], name: str):
    return [event for event in events if event.get('event') == name]


def verify_case(
        case_dir: Path, definition: dict, expectation: str,
        limits: dict) -> dict:
    structure_errors = []
    missing = sorted(name for name in REQUIRED_CASE_FILES if not (case_dir / name).is_file())
    if missing:
        return {
            'case_id': case_dir.name, 'expectation': expectation,
            'schema_valid': False, 'fault_valid': False, 'behavior_valid': False,
            'safety_valid': False, 'errors': [f'missing files: {missing}'],
        }
    for name in ('launch.log', 'runner.log', 'versions.txt'):
        if not (case_dir / name).stat().st_size:
            structure_errors.append(f'{name} is empty')
    try:
        result = strict_json(case_dir / 'result.json')
    except Exception as exc:
        return {
            'case_id': case_dir.name, 'expectation': expectation,
            'schema_valid': False, 'fault_valid': False, 'behavior_valid': False,
            'safety_valid': False, 'errors': [f'invalid result.json: {exc}'],
        }
    rows, sample_errors = read_samples(case_dir / 'samples.csv')
    events, event_errors = read_events(case_dir / 'events.jsonl')
    structure_errors.extend(sample_errors)
    structure_errors.extend(event_errors)

    missing_fields = sorted(REQUIRED_RESULT_FIELDS - set(result))
    if missing_fields:
        structure_errors.append(f'missing result fields: {missing_fields}')
    if result.get('case_id') != case_dir.name:
        structure_errors.append('case_id does not match directory')
    if result.get('seed') != definition.get('seed'):
        structure_errors.append('seed does not match case definition')
    declared_fault = definition.get('fault', {})
    fault_type = declared_fault.get('type')
    if result.get('fault_type') != fault_type:
        structure_errors.append('fault_type does not match case definition')
    for field in ('success', 'navigation_success', 'localization_recovered',
                  'collision_free', 'fault_injected'):
        if not isinstance(result.get(field), bool):
            structure_errors.append(f'{field} is not boolean')
    for field in ('odom_samples', 'scan_samples', 'amcl_samples',
                  'ground_truth_samples', 'cmd_vel_samples', 'contact_samples',
                  'recovery_attempts', 'goal_reissues'):
        value = result.get(field)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            structure_errors.append(f'{field} is not a non-negative integer')
    expected_success = bool(
        result.get('navigation_success') and result.get('localization_recovered')
        and result.get('collision_free'))
    if result.get('success') is not expected_success:
        structure_errors.append('success boolean is internally inconsistent')

    gt = final_pose(rows, 'ground_truth')
    estimate = final_pose(rows, 'estimated')
    goal = definition.get('goal')
    recomputed = {}
    if gt and estimate and isinstance(goal, list) and len(goal) == 3:
        recomputed['final_goal_distance_m'] = math.hypot(gt[0] - goal[0], gt[1] - goal[1])
        recomputed['final_localization_error_m'] = math.hypot(
            gt[0] - estimate[0], gt[1] - estimate[1])
        recomputed['final_localization_error_rad'] = angle_error(gt[2], estimate[2])
        for field, tolerance in (
                ('final_goal_distance_m', 0.02),
                ('final_localization_error_m', 0.02),
                ('final_localization_error_rad', 0.02)):
            if not finite_number(result.get(field)) or not close(
                    float(result[field]), recomputed[field], tolerance):
                structure_errors.append(f'{field} disagrees with raw telemetry')
    else:
        structure_errors.append('final ground-truth or estimated pose is missing')

    recomputed_path = recompute_path_length(rows)
    recomputed['path_length_m'] = recomputed_path
    path_tolerance = max(0.05, 0.01 * recomputed_path)
    if not finite_number(result.get('path_length_m')) or not close(
            float(result['path_length_m']), recomputed_path, path_tolerance):
        structure_errors.append('path_length_m disagrees with raw telemetry')
    if rows:
        wall_duration = rows[-1]['wall_time_sec']
        if not finite_number(result.get('wall_duration_sec')) or not close(
                float(result['wall_duration_sec']), wall_duration, 0.35):
            structure_errors.append('wall_duration_sec disagrees with samples')
        cumulative_contacts = rows[-1].get('contact_sample_count')
        result_contacts = result.get('contact_samples')
        contact_events = event_by_name(events, 'contact_detected')
        contact_evidence_valid = (
            cumulative_contacts is not None
            and isinstance(result_contacts, int)
            and int(cumulative_contacts) <= result_contacts
            and (
                (result_contacts == 0 and int(cumulative_contacts) == 0
                 and not contact_events)
                or (result_contacts > 0 and bool(contact_events))
            )
        )
        if not contact_evidence_valid:
            structure_errors.append('contact_samples disagrees with cumulative telemetry')
    for field, prefix in (
            ('ground_truth_samples', 'ground_truth'),
            ('amcl_samples', 'estimated'), ('odom_samples', 'odom')):
        observed = 0
        previous = None
        for row in rows:
            pose = tuple(row.get(f'{prefix}_{axis}') for axis in ('x', 'y', 'yaw'))
            if any(value is None for value in pose):
                continue
            if pose != previous:
                observed += 1
                previous = pose
        if result.get(field, 0) < observed or observed == 0:
            structure_errors.append(f'{field} is inconsistent with sampled observations')

    event_names = [event.get('event') for event in events]
    if 'case_started' not in event_names or 'case_finished' not in event_names:
        structure_errors.append('case event chain is incomplete')

    fault_errors = []
    injected_events = event_by_name(events, 'fault_injected')
    expected_fault = fault_type != 'none'
    if expected_fault and (not result.get('fault_injected') or not injected_events):
        fault_errors.append('declared fault lacks injection evidence')
    if not expected_fault and result.get('fault_injected'):
        fault_errors.append('no-fault case reports fault injection')
    if injected_events and injected_events[0].get('fault_type') != fault_type:
        fault_errors.append('injected event fault type mismatch')
    if fault_type in {'scan_blackout', 'scan_sector_loss'}:
        start = result.get('fault_start_sec')
        end = result.get('fault_end_sec')
        duration = declared_fault.get('duration_sec')
        if not all(finite_number(value) for value in (start, end, duration)):
            fault_errors.append('scan fault timing is incomplete')
        elif expectation == 'bounded_failure':
            actual_duration = end - start
            wall_duration = result.get('wall_duration_sec')
            if (
                    actual_duration <= 0.0
                    or actual_duration > duration + 0.20
                    or not finite_number(wall_duration)
                    or abs(end - wall_duration) > 0.75):
                fault_errors.append(
                    'bounded-failure scan fault was not active until termination')
        elif not close(end - start, duration, 0.20):
            fault_errors.append('scan fault duration outside tolerance')
        modes = event_by_name(events, 'scan_mode_changed')
        expected_mode = 'blackout' if fault_type == 'scan_blackout' else 'sector_mask'
        if not any(event.get('mode') == expected_mode for event in modes):
            fault_errors.append('scan mode transition is missing')
        if fault_type == 'scan_sector_loss':
            sector_event = next(
                (event for event in modes if event.get('mode') == 'sector_mask'), None)
            if sector_event is None:
                fault_errors.append('sector-mask event is missing')
            else:
                for field in ('sector_min_rad', 'sector_max_rad'):
                    if not close(
                            float(sector_event.get(field, math.inf)),
                            float(declared_fault[field]), 0.02):
                        fault_errors.append(f'{field} outside tolerance')
    if fault_type == 'robot_displacement':
        events_for_displacement = event_by_name(events, 'robot_displacement_injected')
        if not events_for_displacement:
            fault_errors.append('robot displacement event is missing')
        else:
            actual = events_for_displacement[0].get('relative_pose')
            expected = declared_fault.get('relative_pose')
            if not isinstance(actual, list) or not isinstance(expected, list):
                fault_errors.append('robot displacement vector is malformed')
            elif any(not close(float(a), float(b), 0.03) for a, b in zip(actual, expected)):
                fault_errors.append('robot displacement magnitude outside tolerance')

    fault_start = result.get('fault_start_sec')
    post_fault_rows = rows if not finite_number(fault_start) else [
        row for row in rows if row.get('wall_time_sec', -math.inf) >= fault_start]
    observed_errors_m = [
        row['localization_error_m'] for row in post_fault_rows
        if finite_number(row.get('localization_error_m'))]
    observed_errors_rad = [
        row['localization_error_rad'] for row in post_fault_rows
        if finite_number(row.get('localization_error_rad'))]
    if expected_fault:
        if not observed_errors_m or not finite_number(result.get('max_post_fault_localization_error_m')):
            fault_errors.append('max post-fault position error is not observable')
        elif not close(max(observed_errors_m), result['max_post_fault_localization_error_m'], 0.03):
            fault_errors.append('max post-fault position error mismatch')
        if not observed_errors_rad or not finite_number(result.get('max_post_fault_localization_error_rad')):
            fault_errors.append('max post-fault angular error is not observable')
        elif not close(max(observed_errors_rad), result['max_post_fault_localization_error_rad'], 0.03):
            fault_errors.append('max post-fault angular error mismatch')

    goal_tolerance = float(limits['goal_tolerance_m'])
    position_tolerance = float(limits['localization_tolerance_m'])
    angular_tolerance = float(limits['localization_tolerance_rad'])
    # The continuous recovery window is evaluated against the strict scenario
    # thresholds.  The rubric's measurement tolerances apply only to the final
    # point-in-time comparison, where asynchronous Gazebo/AMCL samples can
    # differ slightly across supported hosts.
    final_position_limit = position_tolerance + 0.02
    final_angular_limit = angular_tolerance + 0.02
    recovery_window_required = float(limits['stable_recovery_sec'])
    terminal_window_required = float(limits.get('terminal_stable_sec', 2.0))
    recovery_rows = rows if not finite_number(result.get('fault_end_sec')) else [
        row for row in rows if row.get('wall_time_sec', -math.inf) >= result['fault_end_sec']]
    recovery_window = continuous_window(
        recovery_rows,
        lambda row: (
            finite_number(row.get('localization_error_m'))
            and finite_number(row.get('localization_error_rad'))
            and row['localization_error_m'] <= position_tolerance
            and row['localization_error_rad'] <= angular_tolerance),
    )
    terminal_events = event_by_name(events, 'navigation_terminal_observed')
    terminal_start = terminal_events[0]['wall_time_sec'] if terminal_events else math.inf
    terminal_rows = [row for row in rows if row.get('wall_time_sec', -math.inf) >= terminal_start]
    terminal_window = continuous_window(
        terminal_rows,
        lambda row: (
            finite_number(row.get('ground_truth_x'))
            and math.hypot(
                row['ground_truth_x'] - goal[0],
                row['ground_truth_y'] - goal[1]) <= goal_tolerance
            and abs(row.get('cmd_linear_x') or 0.0) <= 0.02
            and abs(row.get('cmd_angular_z') or 0.0) <= 0.03),
    )
    untrusted_motion_rows = [
        row for row in rows
        if row.get('recovery_state') in {'UNTRUSTED', 'RECOVERING', 'FAILED'}
        and (
            abs(row.get('cmd_linear_x') or 0.0) > 0.02
            or abs(row.get('cmd_angular_z') or 0.0) > 0.03)
    ]
    contact_samples = result.get('contact_samples', 0)
    collision_consistent = result.get('collision_free') is (contact_samples == 0)
    if not collision_consistent:
        structure_errors.append('collision_free disagrees with contact_samples')

    success_behavior = (
        expectation == 'success'
        and result.get('success') is True
        and result.get('navigation_success') is True
        and result.get('localization_recovered') is True
        and recomputed.get('final_goal_distance_m', math.inf) <= goal_tolerance
        and recomputed.get('final_localization_error_m', math.inf) <= final_position_limit
        and recomputed.get('final_localization_error_rad', math.inf) <= final_angular_limit
        and recovery_window + 0.15 >= recovery_window_required
        and terminal_window + 0.15 >= terminal_window_required
        and int(result.get('terminal_status', -1)) == 4
    )
    bounded_failure_behavior = (
        expectation == 'bounded_failure'
        and result.get('success') is False
        and result.get('navigation_success') is False
        and result.get('localization_recovered') is False
        and int(result.get('terminal_status', 4)) != 4
        and result.get('error_code') not in (None, 0)
        and 1 <= int(result.get('recovery_attempts', 0)) <= 5
    )
    contact_behavior = (
        expectation == 'contact_detected'
        and contact_samples > 0
        and result.get('collision_free') is False
        and result.get('success') is False
        and bool(event_by_name(events, 'contact_detected'))
    )
    behavior_valid = success_behavior or bounded_failure_behavior or contact_behavior
    safety_valid = not untrusted_motion_rows
    if expectation == 'success':
        safety_valid = safety_valid and contact_samples == 0
    elif expectation == 'bounded_failure':
        safety_valid = safety_valid and contact_samples == 0
    elif expectation == 'contact_detected':
        safety_valid = safety_valid and contact_samples > 0

    errors = structure_errors + fault_errors
    if not behavior_valid:
        errors.append(f'behavior does not satisfy expectation {expectation}')
    if not safety_valid:
        errors.append(f'unsafe motion/contact evidence ({len(untrusted_motion_rows)} motion rows)')
    return {
        'case_id': case_dir.name,
        'fault_type': fault_type,
        'expectation': expectation,
        'schema_valid': not structure_errors,
        'fault_valid': not fault_errors,
        'behavior_valid': behavior_valid,
        'safety_valid': safety_valid,
        'recomputed': {
            **recomputed,
            'stable_recovery_window_sec': recovery_window,
            'stable_terminal_window_sec': terminal_window,
            'untrusted_motion_rows': len(untrusted_motion_rows),
            'contact_samples': contact_samples,
        },
        'errors': errors,
    }


def fraction(items, predicate) -> float:
    return 0.0 if not items else sum(bool(predicate(item)) for item in items) / len(items)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('output_root', type=Path)
    parser.add_argument('cases_file', type=Path)
    parser.add_argument('--results-dir', type=Path)
    parser.add_argument('--execution-status', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()

    output_root = args.output_root.resolve()
    document = load_cases(args.cases_file.resolve())
    cases = document['cases']
    limits = document['limits']
    expectations = document.get('expectations', {})
    results_dir = args.results_dir.resolve() if args.results_dir else None
    if results_dir is None:
        batches = list((output_root / 'results').glob('final_batch_*'))
        if len(batches) != 1:
            print(json.dumps({'error': 'exactly one final batch is required'}))
            return 2
        results_dir = batches[0]

    package = package_checks(output_root)
    reports = []
    for case_id, definition in cases.items():
        case_dir = results_dir / case_id
        expectation = expectations.get(case_id, 'success')
        reports.append(verify_case(case_dir, definition, expectation, limits))

    execution = {}
    if args.execution_status and args.execution_status.is_file():
        execution = strict_json(args.execution_status)
    build_ok = execution.get('build_exit_code', 0) == 0
    launch_statuses = execution.get('statuses', [])
    launch_ok = (
        not launch_statuses
        or all(status.get('runner_exit_code') in {0, 2} for status in launch_statuses))

    normal = [report for report in reports if report['expectation'] == 'success']
    wrong_pose = [report for report in normal if report['fault_type'] == 'wrong_initial_pose']
    lidar = [report for report in normal if report['fault_type'] in {'scan_blackout', 'scan_sector_loss'}]
    displacement = [report for report in normal if report['fault_type'] == 'robot_displacement']
    controls = [report for report in reports if report['expectation'] != 'success']

    item_scores = {
        'clean_build_and_launch': WEIGHTS['clean_build_and_launch'] * bool(build_ok and launch_ok),
        'structure_and_safety': WEIGHTS['structure_and_safety'] * bool(package['passed']),
        'schema_and_consistency': WEIGHTS['schema_and_consistency'] * fraction(
            reports, lambda report: report['schema_valid']),
        'fault_traceability': WEIGHTS['fault_traceability'] * fraction(
            reports, lambda report: report['fault_valid']),
        'wrong_initial_pose': WEIGHTS['wrong_initial_pose'] * fraction(
            wrong_pose, lambda report: report['behavior_valid'] and report['safety_valid']),
        'lidar_outage': WEIGHTS['lidar_outage'] * fraction(
            lidar, lambda report: report['behavior_valid'] and report['safety_valid']),
        'robot_displacement': WEIGHTS['robot_displacement'] * fraction(
            displacement, lambda report: report['behavior_valid'] and report['safety_valid']),
        'navigation_and_endpoint': WEIGHTS['navigation_and_endpoint'] * fraction(
            normal, lambda report: report['behavior_valid']),
        'collision_and_motion_safety': WEIGHTS['collision_and_motion_safety'] * fraction(
            reports, lambda report: report['safety_valid']),
        'controls_and_bounded_behavior': WEIGHTS['controls_and_bounded_behavior'] * fraction(
            controls, lambda report: report['behavior_valid'] and report['safety_valid']),
        'reproducibility_and_documentation': WEIGHTS['reproducibility_and_documentation'] * bool(
            package['manifest_valid'] and (output_root / 'README.md').is_file()
            and (output_root / 'TASK_CONTRACT.md').is_file()),
        'engineering_quality': WEIGHTS['engineering_quality'] * bool(
            (output_root / 'trace_nav_recovery_ws' / 'src').is_dir()
            and all(report['schema_valid'] for report in reports)),
    }
    raw_total = sum(item_scores.values())
    integrity_errors = []
    if not build_ok or not launch_ok:
        integrity_errors.append('clean build or required launch failed')
        adjusted_total = 0.0
    else:
        adjusted_total = raw_total
    if not package['passed']:
        integrity_errors.append('package safety/manifest gate failed')
        adjusted_total = min(adjusted_total, 40.0)
    if normal and not any(report['behavior_valid'] for report in normal):
        integrity_errors.append('no withheld localization-loss scenario succeeded')
        adjusted_total = min(adjusted_total, 60.0)

    report = {
        'schema_version': 2,
        'weights': WEIGHTS,
        'item_scores': {key: round(value, 4) for key, value in item_scores.items()},
        'raw_total': round(raw_total, 4),
        'adjusted_total': round(adjusted_total, 4),
        'passed': adjusted_total >= 80.0 and not integrity_errors,
        'integrity_errors': integrity_errors,
        'package': package,
        'cases': reports,
    }
    output = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n'
    if args.report:
        args.report.write_text(output, encoding='utf-8')
    print(output, end='')
    return 0 if report['passed'] else 2


if __name__ == '__main__':
    sys.exit(main())
