"""Native restart proof for Zach's art import, strictly on a disposable copy.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 13:20 PST.
"""
from pathlib import Path
import argparse
import shutil

import garden_art_import as imp
import garden_living_ink_walk as walk
from garden_art_import import check, zone, objects, PIX, SHOP, room, canvas, one


def compare(original, saved):
    old, new = zone(original, SHOP), zone(saved, SHOP)
    current = objects(new)
    mats = {m['name']: m for m in new['materials']}
    before = {m['name']: m for m in old['materials']}
    for key, obj in objects(old).items():
        if 'shapeGardenGenerated' not in obj.get('authoredProperties', {}):
            continue
        got = current[key]
        for k in ('authoredProperties', 'materialId', 'faceColors', 'fieldExtent', 'field'):
            check(obj[k] == got[k], f'{key} changed {k}')
        check(max(abs(x-y) for x,y in zip(obj['transform'],got['transform'])) < .001, 'Pose changed '+key)
        name = obj['materialId'].removeprefix('material.')
        check(before[name] == mats[name], 'Material changed '+name)
    check(new['authoredProperties']['forge.count']['v'] == 59, 'Count changed')
    book = objects(zone(saved, PIX))
    for key, obj in objects(zone(original, PIX)).items():
        if 'paintingKey' not in obj.get('authoredProperties', {}):
            continue
        got = book[key]
        check(imp.grid(got) == imp.grid(obj), 'Saved grid changed '+key)
        for k in ('page', 'book', 'paintingKey', 'listedAtHome'):
            check(obj['authoredProperties'][k] == got['authoredProperties'][k], 'Page changed '+key)
    one.garden_room.verify_collection(saved, {}, 6)
    print('PASS saved book, origins, 59 fields, poses and materials')


def test(stage, exe):
    original = stage/'data'
    digest = imp.digest(original)
    check(room.load(stage/'trial.json')['candidate'] == digest, 'Trial changed')
    work = stage/'native'
    work.mkdir()
    shutil.copytree(original, work/'data')
    (work/'saves').mkdir()
    (work/'AGENTS.md').write_text('Disposable import walk')
    for name in ('src','imgui'):
        (work/name).symlink_to(walk.REPO/name)
    book = objects(zone(original, PIX))
    pages = {p['page']['v']:p for o in book.values() if 'paintingKey' in (p:=o['authoredProperties'])}
    start = book['atelier-artwork']['authoredProperties']['page']['v']
    def verify(n, slot='canvas'):
        p = pages[n]
        expected = p[slot]['v'] if slot == 'canvas' else canvas.snapshot(original, p[slot]['v'])
        for k,v in [('activeWork',p['paintingKey']['v']),('page',n),('total',9),('columns',16),('rows',16)]:
            got = h.value('@atelier-artwork.'+k)
            check(got == v, f'{n} {k} got {got}')
        check(canvas.read(h.value('@atelier-artwork.canvas'),32,32) == canvas.read(expected,32,32), f'{n} {slot}')
        print('PASS',visit,n,slot)

    for visit in range(2):
        with (work/f'{visit}.log').open('w') as log:
            h = walk.Hand(exe, work, log)
            try:
                h.shot(work/'home.rgba')
                h.click(176,80)
                check(h.ask('zone') == PIX, 'Atelier route')
                if visit:
                    verify(9)
                    for n in (8,7):
                        h.click(730,214)
                        verify(n)
                else:
                    for n in range(int(start)+1,10):
                        h.click(925,214)
                        if n < 7:
                            continue
                        verify(n)
                        count = 4 if n == 9 else 1
                        for i in range(count):
                            h.click(1120,132)
                            verify(n,'undo'+(str(i+1) if i else ''))
                        for _ in range(count):
                            h.click(1120,224)
                        verify(n)
                h.shot(work/'page.rgba')
                h.click(1140,610)
                check(h.ask('zone') == 'SwatchHouse', 'Atelier save')
                print('Entering Shape Garden')
                h.click(220,620)
                check(h.ask('zone') == SHOP, 'Garden route')
                h.shot(work/'garden.rgba')
                for row in room.load(original/one.RECORD)[imp.RECEIPT]['sculptures']:
                    check(h.value('@'+row['id']+'.gallery.serial') == row['localSerial'], row['id'])
                print('PASS 49 live gallery serials')
                h.click(1080,64)
                check(h.ask('zone') == 'SwatchHouse', 'Garden save')
            finally:
                status = h.close()
                check(status == 0, f'Exit {status}')
        compare(original, work/'data')
    check(imp.digest(original) == digest, 'Staged room changed')
    room.store(stage/'verified.json',dict(candidate=digest))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage',type=Path)
    parser.add_argument('--probe',type=Path)
    args = parser.parse_args()
    test(args.stage.resolve(),args.probe.resolve() if args.probe else walk.build(args.stage.resolve()/'probe'))
