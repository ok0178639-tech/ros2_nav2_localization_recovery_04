#!/usr/bin/env python3
"""Run generated evaluator cases through the submission's isolated launcher."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('workspace', type=Path)
    parser.add_argument('cases_file', type=Path)
    parser.add_argument('results_dir', type=Path)
    parser.add_argument('--skip-build', action='store_true')
    args = parser.parse_args()

    workspace = args.workspace.resolve()
    cases_file = args.cases_file.resolve()
    results_dir = args.results_dir.resolve()
    source_runner = workspace / 'scripts' / 'run_case.sh'
    if not source_runner.is_file() or not cases_file.is_file():
        parser.error('workspace runner and cases file must exist')
    if results_dir.exists():
        parser.error('results_dir must not already exist')

    document = json.loads(cases_file.read_text(encoding='utf-8'))
    cases = document.get('cases')
    expectations = document.get('expectations', {})
    if not isinstance(cases, dict) or not cases:
        parser.error('cases_file must contain a non-empty cases mapping')

    results_dir.mkdir(parents=True)
    evaluation_workspace = results_dir / '_evaluation_workspace'
    shutil.copytree(workspace, evaluation_workspace)
    runner = evaluation_workspace / 'scripts' / 'run_case.sh'
    build_exit_code = 0
    if not args.skip_build:
        build_log = results_dir / 'clean_build.log'
        command = (
            'source /opt/ros/jazzy/setup.bash && '
            f'cd {shlex.quote(str(evaluation_workspace))} && '
            'colcon build --symlink-install')
        with build_log.open('w', encoding='utf-8') as stream:
            completed = subprocess.run(
                ['bash', '-lc', command], stdout=stream,
                stderr=subprocess.STDOUT, check=False)
        build_exit_code = completed.returncode
        if build_exit_code != 0:
            summary = {
                'schema_version': 2,
                'cases_file': cases_file.name,
                'case_count': 0,
                'build_exit_code': build_exit_code,
                'statuses': [],
            }
            (results_dir / 'execution_status.json').write_text(
                json.dumps(summary, indent=2, sort_keys=True) + '\n',
                encoding='utf-8')
            print(f'clean build failed: exit={build_exit_code}', file=sys.stderr)
            return build_exit_code
    statuses = []
    for case_id in sorted(cases):
        output_dir = results_dir / case_id
        completed = subprocess.run(
            ['bash', str(runner), case_id, str(output_dir), str(cases_file)],
            cwd=workspace,
            check=False,
        )
        statuses.append({
            'case_id': case_id,
            'expectation': expectations.get(case_id, 'success'),
            'runner_exit_code': completed.returncode,
        })
        print(f'{case_id}: exit={completed.returncode}', flush=True)

    summary = {
        'schema_version': 2,
        'cases_file': cases_file.name,
        'case_count': len(statuses),
        'build_exit_code': build_exit_code,
        'statuses': statuses,
    }
    (results_dir / 'execution_status.json').write_text(
        json.dumps(summary, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    scorer = Path(__file__).with_name('score_evaluation.py')
    report = results_dir / 'rubric_score.json'
    completed = subprocess.run([
        sys.executable, str(scorer), workspace.parent,
        str(cases_file), '--results-dir', str(results_dir),
        '--execution-status', str(results_dir / 'execution_status.json'),
        '--report', str(report),
    ], check=False)
    return completed.returncode


if __name__ == '__main__':
    sys.exit(main())
