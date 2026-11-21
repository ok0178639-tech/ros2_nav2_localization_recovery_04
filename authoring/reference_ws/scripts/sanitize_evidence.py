#!/usr/bin/env python3
"""Remove user-specific absolute paths from retained text evidence."""

from pathlib import Path
import re
import sys


def main() -> int:
    case_dir = Path(sys.argv[1]).resolve()
    workspace = Path(sys.argv[2]).resolve()
    replacements = [
        (str(workspace), '<WORKSPACE>'),
        (str(Path.home()), '<HOME>'),
    ]
    patterns = [
        (re.compile(r'/mnt/[a-zA-Z]/Users/[^/\s]+'), '<WINDOWS_USER>'),
        (re.compile(r'[A-Za-z]:\\Users\\[^\\\s]+', re.IGNORECASE),
         '<WINDOWS_USER>'),
    ]
    for name in ('launch.log', 'runner.log', 'versions.txt'):
        path = case_dir / name
        if not path.is_file():
            continue
        text = path.read_text(encoding='utf-8', errors='replace')
        for source, target in replacements:
            text = text.replace(source, target)
        for pattern, target in patterns:
            text = pattern.sub(target, text)
        path.write_text(text, encoding='utf-8', newline='\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
