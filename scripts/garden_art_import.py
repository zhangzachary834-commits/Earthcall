"""Zach's December 27 join of the works in the private review, on a staged copy.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 13:19 PST.
Run with a new stage directory. Check it with garden_art_import_walk.py before --publish.
"""
import argparse
from contextlib import ExitStack
from copy import deepcopy
import ctypes
import fcntl
import hashlib
import os
from pathlib import Path
import shutil
import time
import uuid

import garden_art_review as review
import garden_canvas as canvas
import garden_one_room as one

room, rooms = one.room, one.living.ROOMS
AUTHOR = one.sw.AUTHOR
AGENT = 'Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27'
PIX, SHOP = 'PixelAtelier', 'ShapeGarden'
PAGES = [('exhibition-v4', 'atelier-artwork', 301), ('exhibition-v5', 'atelier-original-A', 861),
         ('exhibition-v17', 'atelier-sheet.branch-2', 83)]
GROUPS = [('exhibition-v4', 48), ('v1', 1)]
RECEIPT = 'artReview20261227'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def source(name):
    return rooms/('garden-room-'+name)/'data'


def zone(root, name):
    return room.load(one.g.saved(root, 'zones', name))


def objects(doc):
    rows = doc['world']['objects']
    index = {o['objectID']: o for o in rows}
    check(len(index) == len(rows), 'Ambiguous object')
    return index


def grid(o):
    return review.picture({k: a['v'] for k, a in o['authoredProperties'].items() if 'v' in a})


def grow(v):
    check(canvas.is_first(v), 'Expected original 16 × 16 grid')
    result = {**v, **canvas.grown(v)}
    check(sum(canvas.read(result, 16, 16), []) == canvas.first_inks(v), 'Conversion changed pixels')
    return result


def pages(root, doc, receipt):
    index = objects(doc)
    master = index['atelier-artwork']['authoredProperties']
    total = master['total']
    check(total['v'] == 6, 'Review book again before joining a changed collection')
    seen = {grid(o) for o in index.values() if 'canvas' in o.get('authoredProperties', {})}
    template = 'atelier-sheet.branch-3'
    edges = [r for r in doc['formationRelations'] if r['entityA'] == template]
    check(sorted((r['type'], r['entityB']) for r in edges) ==
          [('authored-by', AUTHOR), ('branched-from', 'atelier-sheet')], 'Unexpected painting origin')
    for n, (name, old, revision) in enumerate(PAGES, 7):
        original = objects(zone(source(name), PIX))[old]
        p = original['authoredProperties']
        image = grid(original)
        check(image not in seen and p['revision']['v'] == revision, 'Review changed painting '+name)
        seen.add(image)
        obj = deepcopy(index[template])
        key = str(uuid.uuid4())
        obj['objectID'] = ident = 'atelier-import-'+key
        # Fresh local values. The normal selection Laws share them on demand.
        obj['propertyCellBindings'] = []
        a = obj['authoredProperties']
        for k, v in dict(page=float(n), previousPage=float(n-1), nextPage=float(n+1),
                         paintingKey=key, listedAtHome=False, columns=16., rows=16.,
                         revision=revision, canvas=grow(p['canvas']['v'])).items():
            a[k]['v'] = v
        for slot in sorted(canvas.HISTORY):
            flag = 'can'+slot.title()
            enabled = p.get(flag, {}).get('v', False)
            a[flag]['v'], a[slot]['v'] = enabled, ''
            if enabled:
                field = p[slot]['v']
                if isinstance(field, str):
                    field = canvas.snapshot(source(name), field)
                a[slot]['v'] = canvas.archive(root, grow(field))
        check(grid(obj) == image and ident not in index, 'Invalid painting copy')
        for edge in deepcopy(edges):
            edge['entityA'] = ident
            for event in edge['events']:
                event['timestamp'] = int(time.time())
            doc['formationRelations'].append(edge)
        doc['world']['objects'].append(obj)
        total['v'] = float(n)
        receipt.append(dict(room=name, source=old, page=n, id=ident, key=key, revision=revision))


def sculptures(root, doc, receipt):
    edition = room.stamp(root)
    forge = doc['authoredProperties']['forge.count']
    existing = objects(doc)
    serials = [o['authoredProperties']['gallery.serial']['v'] for o in existing.values()
               if o.get('authoredProperties', {}).get('shapeGardenGenerated', {}).get('v')]
    check(sorted(serials) == list(range(1, 11)) and forge['v'] == 10, 'Review changed forge')
    names = {m['name'] for m in doc['materials']}
    for name, count in GROUPS:
        src = zone(source(name), SHOP)
        works = [o for o in objects(src).values() if o.get('authoredProperties', {}).get('shapeGardenGenerated', {}).get('v')]
        check(len(works) == count, 'Review changed gallery')
        for obj in sorted(works, key=lambda o: o['authoredProperties']['gallery.serial']['v']):
            p = obj['authoredProperties']
            old, serial = obj['objectID'], p['gallery.serial']['v']
            origin = p['gallery.edition']['v']
            check(origin and origin != edition and not obj.get('propertyCellBindings') and
                  not p.get('shapeGardenFloor', {}).get('v'), 'Unexpected sculpture source')
            material, = [m for m in src['materials'] if 'material.'+m['name'] == obj['materialId']]
            ident = f'archive-{name}-{old}'
            check(ident not in existing and ident not in names, 'Name already used')
            at = len(receipt)
            # Two side galleries leave the central forge's future creation lanes open.
            x = (-1 if at % 2 == 0 else 1)*(5 + 3*((at//2) % 3))
            z = 1 - 3*(at//6)
            receipt.append(dict(room=name, source=old, id=ident, edition=origin, serial=serial,
                                position=obj['transform'][12:15], localSerial=11+at))
            obj['transform'][12:15] = [float(x), obj['transform'][13], float(z)]
            obj['objectID'], obj['materialId'] = ident, 'material.'+ident
            material['name'] = ident
            forge['v'] += 1
            p['gallery.edition']['v'], p['gallery.serial']['v'] = edition, forge['v']
            p.update(listedAtHome=one.sw.value(False), offerKey=one.sw.value(''),
                     offerOrder=dict(t='double', v=forge['v']))
            doc['materials'].append(material)
            doc['world']['objects'].append(obj)
    check(len({(s['edition'], s['serial']) for s in receipt}) == len(receipt), 'Repeated origin')


def prepare(root):
    record = room.load(root/one.RECORD)
    check(RECEIPT not in record and record['author'] == AUTHOR, 'Already joined or unexpected author')
    entry = record[RECEIPT] = dict(authors=[AUTHOR], injected_by=AGENT, pages=[], sculptures=[])
    for name, apply, items in [(PIX, pages, 'pages'), (SHOP, sculptures, 'sculptures')]:
        doc = zone(root, name)
        apply(root, doc, entry[items])
        doc['injected_by'] += ' / '+AGENT
        room.store(one.g.saved(root, 'zones', name), doc)
    room.store(root/one.RECORD, record)


def verify_delta(live, root):
    """Remove only the documented additions in memory. Recover both original documents exactly."""
    record = room.load(root/one.RECORD)
    entry = record.pop(RECEIPT)
    check(record == room.load(live/one.RECORD), 'Prior upgrade record changed')
    permitted = {Path(one.RECORD)}
    for key, name, size in [('pages', PIX, 3), ('sculptures', SHOP, 49)]:
        permitted.add(one.g.saved(live, 'zones', name).relative_to(live))
        old, new = zone(live, name), zone(root, name)
        ids = [row['id'] for row in entry[key]]
        check(len(set(ids)) == size and not set(ids).intersection(objects(old)), 'Identity collision')
        added = new['world']['objects'][-size:]
        check([o['objectID'] for o in added] == ids, 'Unrecorded addition')
        del new['world']['objects'][-size:]
        new['injected_by'] = new['injected_by'].removesuffix(' / '+AGENT)
        if name == PIX:
            check(all(r['entityA'] in ids for r in new['formationRelations'][-6:]), 'Unexpected edges')
            del new['formationRelations'][-6:]
            objects(new)['atelier-artwork']['authoredProperties']['total']['v'] -= size
        else:
            check([m['name'] for m in new['materials'][-size:]] == ids, 'Unrecorded material')
            del new['materials'][-size:]
            new['authoredProperties']['forge.count']['v'] -= size
        check(old == new, 'Prior content changed in '+name)
    original, candidate = room.inventory(live), room.inventory(root)
    check(all(candidate.get(k) == v for k,v in original.items() if k not in permitted), 'Other data changed')
    for k in candidate.keys() - original.keys():
        check(k.parent == Path('field-archive'), 'Unexpected new file')
        canvas.snapshot(root, 'field-z1:'+k.name)


def digest(root):
    return hashlib.sha256(repr(sorted((str(p), h) for p, h in room.inventory(root).items())).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('--publish', action='store_true')
    args = parser.parse_args()
    stage = args.stage.resolve()
    live = rooms/one.EDITION/'data'
    check(stage.parent == rooms and stage.name.startswith('join-trial-'), 'Use a fresh join-trial-* folder beside the rooms')
    root = stage/'data'
    sources = [source(n) for n in sorted({row[0] for row in PAGES+GROUPS})]
    with ExitStack() as stack:
        for folder in [live]+sources:
            lock = stack.enter_context((folder.parent/'.lock').open('rb'))
            fcntl.flock(lock, fcntl.LOCK_NB | (fcntl.LOCK_EX if folder == live else fcntl.LOCK_SH))
        before = [digest(d) for d in [live]+sources]
        if not args.publish:
            stage.mkdir()
            shutil.copytree(live, root, symlinks=True)
            check(digest(root) == before[0], 'Copy mismatch')
            prepare(root)
            verify_delta(live, root)
            check(not list(one.lost(live, root)), 'Loss detected')
            room.store(stage/'trial.json', dict(before=before, candidate=digest(root)))
            print('Prepared', root)
            return
        verify_delta(live, root)
        trial = room.load(stage/'trial.json')
        check(before == trial['before'] and digest(root) == trial['candidate'] ==
              room.load(stage/'verified.json')['candidate'], 'Room changed or unverified')
        backup = live.parent/('before-art-'+time.strftime('%Y%m%d-%H%M%S'))
        check(not os.path.lexists(backup), 'Backup exists')
        # macOS RENAME_SWAP leaves both complete directories present even on interruption.
        libc = ctypes.CDLL(None, use_errno=True)
        if libc.renamex_np(os.fsencode(root), os.fsencode(live), 2):
            raise OSError(ctypes.get_errno(), 'Room exchange failed')
        root.rename(backup)
        check(digest(backup) == before[0] and digest(live) == trial['candidate'], 'Verify exchange')
        print('Kept', backup)


if __name__ == '__main__':
    main()
