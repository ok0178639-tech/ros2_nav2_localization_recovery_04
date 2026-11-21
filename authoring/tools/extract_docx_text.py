#!/usr/bin/env python3
"""Extract paragraphs and tables from a DOCX for read-only review."""

from pathlib import Path
import sys

from docx import Document


def main() -> int:
    source = Path(sys.argv[1])
    document = Document(source)
    for index, paragraph in enumerate(document.paragraphs, start=1):
        text = paragraph.text.strip()
        if text:
            print(f'P{index}: {text}')
    for table_index, table in enumerate(document.tables, start=1):
        print(f'\n[TABLE {table_index}]')
        for row_index, row in enumerate(table.rows, start=1):
            cells = [' '.join(cell.text.split()) for cell in row.cells]
            print(f'R{row_index}: ' + ' | '.join(cells))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
