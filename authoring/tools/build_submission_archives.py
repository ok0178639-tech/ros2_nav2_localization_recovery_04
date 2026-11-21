#!/usr/bin/env python3
"""Build deterministic submission ZIPs with portable Linux permissions."""

from __future__ import annotations

import argparse
from pathlib import Path, PurePosixPath
import stat
import zipfile


EPOCH = (2026, 11, 19, 0, 0, 0)


def add_tree(archive: zipfile.ZipFile, source: Path, include_root: bool) -> None:
    source = source.resolve()
    prefix = PurePosixPath(source.name) if include_root else PurePosixPath()
    if include_root:
        info = zipfile.ZipInfo(prefix.as_posix() + '/', EPOCH)
        info.create_system = 3
        info.external_attr = (stat.S_IFDIR | 0o755) << 16
        archive.writestr(info, b'')

    for path in sorted(source.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'symbolic links are not allowed: {path}')
        relative = PurePosixPath(path.relative_to(source).as_posix())
        member = prefix / relative
        if path.is_dir():
            info = zipfile.ZipInfo(member.as_posix() + '/', EPOCH)
            info.create_system = 3
            info.external_attr = (stat.S_IFDIR | 0o755) << 16
            archive.writestr(info, b'')
            continue
        mode = 0o755 if path.suffix == '.sh' else 0o644
        info = zipfile.ZipInfo(member.as_posix(), EPOCH)
        info.create_system = 3
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = (stat.S_IFREG | mode) << 16
        archive.writestr(info, path.read_bytes())


def build(source: Path, destination: Path, include_root: bool) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + '.tmp')
    with zipfile.ZipFile(
            temporary, 'w', compression=zipfile.ZIP_DEFLATED,
            compresslevel=9, allowZip64=True) as archive:
        add_tree(archive, source, include_root)
    with zipfile.ZipFile(temporary, 'r') as archive:
        corrupt = archive.testzip()
        if corrupt is not None:
            raise ValueError(f'ZIP CRC failed: {corrupt}')
    temporary.replace(destination)
    print(f'{destination}: {destination.stat().st_size} bytes')


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--include-root', action='store_true')
    args = parser.parse_args()
    build(args.source, args.destination, args.include_root)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
