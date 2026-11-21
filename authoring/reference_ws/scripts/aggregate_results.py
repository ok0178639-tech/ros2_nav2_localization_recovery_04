#!/usr/bin/env python3
"""Create a batch summary without inventing records for missing cases."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('batch_directory', type=Path)
    parser.add_argument('case_ids', nargs='+')
    arguments = parser.parse_args()

    records = []
    missing = []
    for case_id in arguments.case_ids:
        path = arguments.batch_directory / case_id / 'result.json'
        if not path.is_file():
            missing.append(case_id)
            continue
        with path.open('r', encoding='utf-8') as stream:
            record = json.load(stream, parse_constant=lambda value: (_ for _ in ()).throw(
                ValueError(f'non-finite JSON constant: {value}')))
        records.append(record)

    successful = sum(record.get('success') is True for record in records)
    summary = {
        'schema_version': 1,
        'generated_utc': datetime.now(timezone.utc).isoformat(),
        'batch_id': arguments.batch_directory.name,
        'expected_case_ids': arguments.case_ids,
        'recorded_case_ids': [record.get('case_id') for record in records],
        'missing_case_ids': missing,
        'case_count': len(records),
        'successful_case_count': successful,
        'success_rate': successful / len(arguments.case_ids),
        'all_successful': not missing and successful == len(arguments.case_ids),
        'cases': records,
    }
    output = arguments.batch_directory / 'batch_summary.json'
    output.write_text(
        json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + '\n',
        encoding='utf-8')
    print(output)
    print(json.dumps({
        'successful': successful,
        'expected': len(arguments.case_ids),
        'missing': missing,
    }, sort_keys=True))
    return 0 if summary['all_successful'] else 2


if __name__ == '__main__':
    raise SystemExit(main())

