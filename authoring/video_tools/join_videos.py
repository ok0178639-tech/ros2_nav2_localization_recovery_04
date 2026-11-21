#!/usr/bin/env python3
"""Join same-format MP4 evidence segments without re-encoding."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import tempfile

import imageio_ffmpeg


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('inputs', nargs='+', type=Path)
    args = parser.parse_args()
    if len(args.inputs) < 2 or any(not path.is_file() for path in args.inputs):
        parser.error('at least two existing input videos are required')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
            mode='w', suffix='.txt', encoding='utf-8', delete=False) as stream:
        list_path = Path(stream.name)
        for path in args.inputs:
            escaped = str(path.resolve()).replace("'", "'\\''")
            stream.write(f"file '{escaped}'\n")
    try:
        command = [
            imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-f', 'concat', '-safe', '0',
            '-i', str(list_path), '-c', 'copy', '-movflags', '+faststart',
            str(args.output),
        ]
        subprocess.run(command, check=True)
    finally:
        list_path.unlink(missing_ok=True)
    print(args.output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
