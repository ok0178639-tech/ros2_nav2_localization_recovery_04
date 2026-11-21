#!/usr/bin/env python3
"""Verify a submitted public batch using the independent raw-evidence scorer."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from score_evaluation import load_cases, package_checks, strict_json, verify_case


def verify_batch_summary(batch_dir: Path, case_reports: list[dict]) -> list[str]:
    errors = []
    summary_path = batch_dir / 'batch_summary.json'
    if not summary_path.is_file():
        return ['missing batch_summary.json']
    try:
        summary = strict_json(summary_path)
    except Exception as exc:
        return [f'invalid batch_summary.json: {exc}']
    expected_ids = sorted(report['case_id'] for report in case_reports)
    listed_ids = None
    for key in ('recorded_case_ids', 'case_ids', 'expected_case_ids'):
        candidate = summary.get(key)
        if isinstance(candidate, list):
            listed_ids = candidate
            break
    if listed_ids is None:
        items = summary.get('cases', summary.get('results', []))
        listed_ids = [
            item.get('case_id') for item in items
            if isinstance(item, dict)]
    if sorted(listed_ids) != expected_ids:
        errors.append('batch summary case IDs disagree with retained cases')
    successful = sum(report['behavior_valid'] and report['safety_valid'] for report in case_reports)
    for key in ('successful_case_count', 'success_count'):
        if key in summary and summary[key] != successful:
            errors.append(f'batch summary {key} disagrees with raw evidence')
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('output_root', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    root = args.output_root.resolve()
    errors = []
    if root.name != 'ros2_nav2_localization_recovery_04_output':
        errors.append('unexpected top-level output directory name')

    package = package_checks(root)
    errors.extend(package['errors'])
    cases_file = (
        root / 'trace_nav_recovery_ws' / 'src' / 'trace_localization_recovery'
        / 'config' / 'public_cases.yaml')
    if not cases_file.is_file():
        errors.append('public case definition is missing from submitted source')
        document = {'cases': {}, 'limits': {}, 'expectations': {}}
    else:
        document = load_cases(cases_file)

    batches = list((root / 'results').glob('final_batch_*')) if (root / 'results').is_dir() else []
    if len(batches) != 1:
        errors.append(f'exactly one final batch is required, found {len(batches)}')
        reports = []
    else:
        batch_dir = batches[0]
        expected_ids = set(document['cases'])
        actual_ids = {path.name for path in batch_dir.iterdir() if path.is_dir()}
        if actual_ids != expected_ids:
            errors.append('final batch case directories do not match public case definitions')
        reports = [
            verify_case(
                batch_dir / case_id, definition,
                document.get('expectations', {}).get(case_id, 'success'),
                document['limits'])
            for case_id, definition in document['cases'].items()
        ]
        errors.extend(verify_batch_summary(batch_dir, reports))

    invalid = [report['case_id'] for report in reports if report['errors']]
    report = {
        'schema_version': 2,
        'root_name': root.name,
        'manifest_valid': package['manifest_valid'],
        'case_count': len(reports),
        'valid_case_count': sum(not item['errors'] for item in reports),
        'successful_case_count': sum(
            item['behavior_valid'] and item['safety_valid'] for item in reports),
        'invalid_case_ids': invalid,
        'cases': reports,
        'errors': errors,
        'passed_static_evidence_gate': (
            not errors and bool(reports) and not invalid),
    }
    output = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n'
    if args.report:
        args.report.write_text(output, encoding='utf-8')
    print(output, end='')
    return 0 if report['passed_static_evidence_gate'] else 2


if __name__ == '__main__':
    sys.exit(main())
