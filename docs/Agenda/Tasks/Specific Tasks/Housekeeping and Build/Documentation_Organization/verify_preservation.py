#!/usr/bin/env python3
"""Verify preserved documentation against the recorded pre-move SHA-256 values.

Run from the repository root. The Agenda archive was captured after the first
session's one-line task-index addition; its recorded entry line numbers refer to
that snapshot. This checks recorded content, not historical truth or link meaning.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[6]
MANIFEST = Path(__file__).with_name('preservation-manifest.json')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    data = json.loads(MANIFEST.read_text())
    errors = []
    def verify(path, digest):
        try:
            contents = (ROOT / path).read_bytes()
            if sha(contents) != digest:
                errors.append(f'hash mismatch: {path}')
            return contents
        except OSError as error:
            errors.append(f'cannot read {path}: {error}')
            return b''

    for item in data['archives']:
        verify(item['archive'], item['sha256'])
    agenda = data['agenda']
    original = verify(agenda['archive'], agenda['sha256']).splitlines(keepends=True)
    for item in agenda['entries']:
        line_no = item['line']
        if line_no > len(original):
            errors.append(f'Agenda line absent: {line_no}')
            continue
        end_no = item.get('line_end', line_no)
        entry = b''.join(original[line_no - 1:end_no])
        if sha(entry) != item['sha256']:
            errors.append(f'Agenda original line mismatch: {line_no}')
        try:
            if entry.rstrip(b'\r\n') not in (ROOT / item['record']).read_bytes():
                errors.append(f'Agenda entry missing from {item["record"]}')
        except OSError as error:
            errors.append(f'cannot read {item["record"]}: {error}')
    selected = {item['line']: item.get('line_end', item['line']) for item in agenda['entries']}
    current = (ROOT / 'docs/Agenda/Tasks/To-do list.md').read_bytes().splitlines(keepends=True)
    original_index = current_index = 0
    while original_index < len(original) and current_index < len(current):
        number = original_index + 1
        if number in selected:
            if b'preserved full ' not in current[current_index]:
                errors.append(f'Agenda entry lacks its preserved-record link: {number}')
            original_index = selected[number]
        else:
            if original[original_index] != current[current_index]:
                errors.append(f'Unselected Agenda line changed: {number}')
            original_index += 1
        current_index += 1
    if original_index != len(original) or current_index != len(current):
        errors.append('Agenda contains unexpected inserted or removed lines')
    for item in data.get('preserved_task_prefixes', []):
        try:
            prefix = (ROOT / item['path']).read_bytes()[:item['bytes']]
            if len(prefix) != item['bytes'] or sha(prefix) != item['sha256']:
                errors.append(f'Existing task prefix changed: {item["path"]}')
        except OSError as error:
            errors.append(f'cannot read {item["path"]}: {error}')
    for item in data['reading_volumes']:
        verify(item['path'], item['sha256'])
    for item in data['relocated_artifacts']:
        verify(item['old'], item['sha256'])
        verify(item['new'], item['sha256'])
        old, new = ROOT / item['old'], ROOT / item['new']
        if not old.is_symlink() or old.resolve() != new.resolve():
            errors.append(f'old path does not link to new path: {old}')
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print(f'PASS: {len(data["archives"])} full originals, {len(agenda["entries"])} Agenda entries, '
          f'{len(data["reading_volumes"])} reading files, {len(data["relocated_artifacts"])} artifacts at both paths.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
