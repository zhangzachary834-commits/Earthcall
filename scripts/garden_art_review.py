"""Make a private, offline visual inventory without opening or saving any room.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 12:26 PST.
Zach's one-room request. Pixel equality groups previews only, never authorizes a merge.
"""
from collections import defaultdict
import json
from pathlib import Path

import author_law_line_shape_garden as forge
import garden_canvas as canvas
import garden_invite as invite
import garden_one_room as one


def forms():
    # Match the generator's exact text. Never execute a field supplied by a save.
    for name, expression in forge.SHAPES.items():
        yield expression, (name, 1)
        for size in (.6, 1, 1.4):
            s = forge.n(size)
            field = expression
            for axis in 'xyz':
                field = field.replace(axis, f'({axis}/{s})')
            yield f'{s}*({field})', (name, size)


KNOWN = dict(forms())


def picture(p):
    v = p['canvas']
    if canvas.is_first(v):
        return 16, 16, tuple(canvas.first_inks(v))
    w, h = (p[k] for k in canvas.SIZE)
    if not all(1 <= i <= 32 and i == int(i) for i in (w, h)):
        raise ValueError('Unsupported painting dimensions')
    w, h = int(w), int(h)
    return w, h, tuple(x for row in canvas.read(v, w, h) for x in row)


def collect(rooms):
    pictures, shapes = defaultdict(list), defaultdict(list)
    scanned = []
    for root in sorted(rooms.glob('garden-room*/data')):
        edition = root.parent.name
        paths = [invite.saved(root, 'zones', z) for z in ('PixelAtelier', 'ShapeGarden')
                 if (root/'zones'/z).is_dir()]
        if not paths:
            continue
        scanned.append(edition)
        origins = {}
        if edition == one.EDITION and (root/one.RECORD).exists():
            receipt = one.room.load(root/one.RECORD).get('artReview20261227', {})
            for entry in receipt.get('sculptures', []):
                origins[(entry['id'], entry['localSerial'])] = (entry['edition'], entry['serial'])
        for path in paths:
            for obj in one.room.load(path)['world']['objects']:
                p = {k: a['v'] for k, a in obj.get('authoredProperties', {}).items() if 'v' in a}
                ident = obj['objectID']
                if path.parent.name == 'PixelAtelier':
                    if 'canvas' not in p or ident == 'atelier-sheet':
                        continue
                    pictures[picture(p)].append(dict(room=edition, id=ident, page=p.get('page'),
                        revision=p.get('revision'), key=p.get('paintingKey')))
                elif p.get('shapeGardenGenerated') is True and not p.get('shapeGardenFloor'):
                    key = (p['gallery.edition'], p['gallery.serial'])
                    if not key[0] or not key[1]:
                        raise ValueError(f'Unresolved sculpture in {edition}')
                    form, scale = KNOWN.get(obj['field']['expr'], ('UNKNOWN', 1))
                    # Local copies have new identities. Group the review by documented
                    # lineage while retaining each live identity and source.
                    origin = origins.get((ident, key[1]), key)
                    shapes[origin].append(dict(room=edition, id=ident, local=key, form=form, scale=scale,
                        color=canvas.packed(obj['faceColors'][0]), matrix=obj['transform']))
    if one.EDITION not in scanned:
        raise ValueError('Prepare the continuing room first')
    def present(rows):
        return any(r['room'] == one.EDITION for r in rows)
    return dict(rooms=scanned, current=one.EDITION,
        paintings=[dict(w=w, h=h, pixels=px, sources=rows, current=present(rows))
                   for (w, h, px), rows in pictures.items()],
        sculptures=[dict(edition=e, serial=n, sources=rows, current=present(rows))
                    for (e, n), rows in sorted(shapes.items())])


def main():
    rooms = one.living.ROOMS
    result = collect(rooms)
    out = rooms/'art-review'
    out.mkdir(exist_ok=True)
    template = Path(__file__).with_suffix('.html').read_text()
    payload = json.dumps(result, allow_nan=False).replace('<', r'\u003c')
    (out/'index.html').write_text(template.replace('/*INVENTORY*/', payload))
    print(out/'index.html', len(result['rooms']), 'rooms')
    for k in ('paintings', 'sculptures'):
        print(k, len(result[k]), 'including', sum(not x['current'] for x in result[k]), 'outside')


if __name__ == '__main__':
    main()
