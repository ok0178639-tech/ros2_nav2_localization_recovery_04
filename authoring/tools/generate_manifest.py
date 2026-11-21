#!/usr/bin/env python3
"""Write a deterministic SHA-256 manifest for a directory tree."""

import hashlib
from pathlib import Path
import sys


def main() -> int:
    root = Path(sys.argv[1]).resolve()
    output = root / 'MANIFEST.sha256'
    paths = sorted(
        path for path in root.rglob('*')
        if path.is_file() and path != output
    )
    lines = []
    for path in paths:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f'{digest}  {path.relative_to(root).as_posix()}')
    output.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print(f'{output}: {len(lines)} files')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
