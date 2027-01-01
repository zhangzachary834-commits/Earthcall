#!/usr/bin/env python3
"""Check retained heading anchors and local links in reorganized documents."""
from pathlib import Path
from urllib.parse import unquote
from collections import Counter
import json
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[6]
HERE = Path(__file__).resolve().parent


def headings(text):
    counts = Counter()
    found = []
    fenced = False
    for line in text.splitlines():
        if re.match(r'^\s*(```|~~~)', line):
            fenced = not fenced
            continue
        if fenced:
            continue
        found.extend(re.findall(r'<a\s+id="([^"]+)"', line))
        match = re.match(r'^#{1,6}\s+(.+?)\s*$', line)
        if match:
            slug = ''.join(c for c in match.group(1).lower()
                           if c in ' -_' or unicodedata.category(c)[0] in 'LMN').replace(' ', '-')
            count = counts[slug]
            counts[slug] += 1
            found.append(slug + (f'-{count}' if count else ''))
    return found


def main():
    data = json.loads((HERE / 'preservation-manifest.json').read_text())
    pairs = [
        ('docs/plans/RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17.md',
         'docs/plans/RAY_DOMAIN_TRANSPORT_RUNG_2_RADIAL_PIECEWISE_SEGMENTATION_2026-10-17_ORIGINAL.md'),
        ('docs/architecture/law/DERIVED_STATE_LEDGER.md',
         'docs/architecture/law/DERIVED_STATE_LEDGER_ORIGINAL.md'),
    ]
    problems = []
    for index, original in pairs:
        if headings((ROOT / index).read_text()) != headings((ROOT / original).read_text()):
            problems.append(f'original heading anchors changed: {index}')
    paths = [ROOT / index for index, _ in pairs]
    paths += [ROOT / x['path'] for x in data['reading_volumes']]
    paths += [ROOT / x['record'] for x in data['agenda']['entries']]
    paths += [ROOT / 'docs/README.md', ROOT / 'docs/AGENT_COMPASS.md',
              ROOT / 'docs/audits/evidence/gpu-ray-transport/README.md',
              ROOT / 'docs/plans/security_audit_remediation.md']
    count = 0
    for p in set(paths):
        fenced = False
        for line in p.read_text().splitlines():
            if re.match(r'^\s*(```|~~~)', line):
                fenced = not fenced
                continue
            if fenced:
                continue
            for url in re.findall(r'\]\(([^\s)]+)', line):
                if url.startswith(('https:', 'http:', 'mailto:', '#', '/', 'data:')):
                    continue
                path, _, fragment = url.partition('#')
                target = p.parent / unquote(path.strip('<>'))
                count += 1
                if not target.exists():
                    problems.append(f'{p.relative_to(ROOT)}: missing {url}')
                elif fragment and ('ray-domain-transport-rung-2/' in path or 'derived-state-history/' in path):
                    if fragment not in headings(target.read_text()):
                        problems.append(f'{p.relative_to(ROOT)}: missing section {url}')
    agenda = ROOT / 'docs/Agenda/Tasks/To-do list.md'
    for line in agenda.read_text().splitlines():
        if 'preserved full ' not in line:
            continue
        for url in re.findall(r'\]\(([^\s)]+)', line):
            path, _, fragment = url.partition('#')
            target = agenda.parent / unquote(path)
            count += 1
            if not target.exists():
                problems.append(f'Agenda: missing {url}')
            elif fragment.startswith('preserved-agenda-entry-') and fragment not in headings(target.read_text()):
                problems.append(f'Agenda: missing section {url}')
    if problems:
        print('\n'.join(problems), file=sys.stderr)
        return 1
    print(f'PASS: original heading sequences retained; {count} local links resolved, including volume sections.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
