#!/usr/bin/env python3
"""Validate ZIP safety, manifests, CRCs, and Linux script permissions."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import zipfile


def verify(path: Path) -> dict:
    errors: list[str] = []
    with zipfile.ZipFile(path, 'r') as archive:
        corrupt = archive.testzip()
        if corrupt:
            errors.append(f'CRC failure: {corrupt}')
        infos = archive.infolist()
        regular = {}
        for info in infos:
            member = PurePosixPath(info.filename)
            if member.is_absolute() or '..' in member.parts:
                errors.append(f'unsafe path: {info.filename}')
            mode = info.external_attr >> 16
            if stat.S_ISLNK(mode):
                errors.append(f'symbolic link: {info.filename}')
            if not info.is_dir():
                regular[info.filename] = archive.read(info)
                if info.filename.endswith('.sh') and not mode & 0o111:
                    errors.append(f'non-executable shell script: {info.filename}')

        manifests = [name for name in regular if name.endswith('MANIFEST.sha256')]
        root_manifests = [
            name for name in manifests
            if name.count('/') <= 1]
        if len(root_manifests) != 1:
            errors.append(f'expected one root manifest, found {root_manifests}')
        else:
            manifest_name = root_manifests[0]
            prefix = manifest_name[:-len('MANIFEST.sha256')]
            expected = {}
            for line in regular[manifest_name].decode('utf-8').splitlines():
                digest, relative = line.split('  ', 1)
                expected[prefix + relative] = digest
            actual_names = {
                name for name in regular
                if name.startswith(prefix) and name != manifest_name}
            if set(expected) != actual_names:
                errors.append('root manifest coverage mismatch')
            for name in sorted(set(expected) & actual_names):
                digest = hashlib.sha256(regular[name]).hexdigest()
                if digest != expected[name]:
                    errors.append(f'root manifest digest mismatch: {name}')

    return {
        'archive': path.name,
        'size_bytes': path.stat().st_size,
        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'regular_file_count': len(regular),
        'passed': not errors,
        'errors': errors,
    }


def main() -> int:
    reports = [verify(Path(value)) for value in sys.argv[1:]]
    print(json.dumps(reports, indent=2, sort_keys=True))
    return 0 if all(report['passed'] for report in reports) else 2


if __name__ == '__main__':
    raise SystemExit(main())
