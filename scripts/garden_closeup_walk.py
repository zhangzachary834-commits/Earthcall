"""Walk all current Shape Garden serials, then restart. Operates on a copy only.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 13:45 PST.
"""
import argparse
from pathlib import Path
import shutil
import tempfile
import time

import garden_closeup as view
import garden_living_ink_walk as walk
import garden_one_room as one


def require(condition, message):
    if not condition:
        raise ValueError(message)


def setup(stage):
    root = stage/'data'
    for name in ('src','imgui'):
        (stage/name).symlink_to(walk.REPO/name)
    (stage/'saves').mkdir()
    (stage/'AGENTS.md').write_text('Disposable close-up trial')
    if not view.applied(root):
        view.install(root)
    if not view.live(root):
        view.synchronize(root)
    if not view.guarded(root):
        view.guard(root)


def sparse(stage, exe):
    """Exercise gaps, missing selection, wrap, duplicates and live changes on a copy."""
    root = stage/'data'
    setup(stage)
    path = one.g.saved(root, 'zones', 'ShapeGarden')
    doc = one.room.load(path)
    keep = {3, 11, 59}
    def serial(o):
        return o.get('authoredProperties', {}).get('gallery.serial', {}).get('v')
    rows = doc['world']['objects']
    works = {serial(o):o['objectID'] for o in rows if serial(o) in keep}
    require(set(works) == keep, 'This fixture needs serials 3, 11 and 59')
    # Keep forge.count as originally recorded. No special count or sort order.
    doc['world']['objects'] = [o for o in rows if serial(o) is None or serial(o) in keep]
    one.room.store(path, doc)
    for visit in range(2):
        with (stage/f'sparse-{visit}.log').open('w') as log:
            h = walk.Hand(exe, stage, log)
            def read(key):
                return h.ask('read @'+key)
            def select(x, n):
                h.click(x,610)
                require(h.value('@room-show.serial') == n and h.value('@room-show.selected') == works[n],
                        'Expected serial '+str(n))
                require(h.value('@solid-closeup.position.y') > 0, 'Preview dismissed')
            key = works[59]
            try:
                h.shot(stage/'home.raw')
                h.click(220,620)
                require(h.ask('zone') == 'ShapeGarden','Workshop')
                if visit:
                    require(read(key+'.color') == painted, 'Repaint did not survive restart')
                    select(510,3)
                    select(350,59)
                else:
                    if h.value('@room-show.serial') != 1:
                        h.tell('write @room-show.serial 1')
                    for x,n in [(510,3),(510,11),(510,59),(510,3),(350,59),(350,11),(350,3),(350,59)]:
                        select(x,n)
                    print('PASS both sparse directions and wrap')
                    if one.garden_interface.applied(root):
                        for x,y in [(424,614),(449,614),(595,595)]:
                            h.click(x,y)
                            require(h.value('@room-show.serial') == 59 and
                                    h.value('@solid-closeup.position.y') > 0,
                                    'A ribbon notch or empty seal corner caught the click')
                        print('PASS both ribbon notches and the seal corner')
                    before = read('solid-closeup.color')
                    h.shot(stage/'before.raw')
                    h.tell('deny solid-closeup color')
                    h.click(560,65)
                    painted = read(key+'.color')
                    require(before != painted, 'Choose different forge ink for this fixture')
                    require(read('solid-closeup.color') == before, 'Denied color leaked')
                    h.tell('allow')
                    h.frames(5)
                    require(read('solid-closeup.color') == painted and h.value('@solid-closeup.position.y') > 0,
                            'Recovery without reselecting')
                    h.shot(stage/'after.raw')
                    h.click(1080,64)
                    require(h.ask('zone') == 'SwatchHouse','Save')
                    print('PASS repaint, denial and recovery')
                    continue
                initial = read(key+'.rotation')
                h.tell('write @'+key+'.rotation.y 50')
                h.frames(5)
                require(initial != read(key+'.rotation') == read('solid-closeup.rotation'), 'Live pose')
                h.tell('write @'+key+'.gallery.serial 11')
                h.frames(5)
                require(h.value('@solid-closeup.position.y') < 0, 'Reused name with new serial')
                h.tell('write @room-show.serial 3')
                h.click(510,610)
                require(h.value('@solid-closeup.browseMatches') == 2 and h.value('@room-show.serial') == 3,
                        'Ambiguous winner published')
                h.click(640,610)
                h.frames(4)
                require(h.value('@solid-closeup.position.y') < 0, 'Closed view returned')
                print('PASS restart, rotation, duplicate refusal and Close')
                h.tell('write @'+key+'.gallery.serial 59')
                select(510,11)
                require(h.ask('remove '+key), 'Remove unrelated work')
                h.frames(5)
                require(h.value('@solid-closeup.position.y') > 0, 'Unrelated removal dismissed preview')
                require(h.ask('remove '+works[11]), 'Remove selected work')
                h.frames(5)
                require(h.value('@solid-closeup.position.y') < 0, 'Removed work remained visible')
                require(h.value('@room-show.serial') == 11, 'Lost browsing cursor')
                select(510,3)
                require(h.ask('remove '+works[3]), 'Remove final work')
                h.frames(5)
                h.click(350,610)
                require(h.value('@solid-closeup.position.y') < 0, 'Empty workshop displayed stale image')
                print('PASS unrelated removal, selected removal, surviving work and empty workshop')
            finally:
                require(h.close() == 0, 'Native exit')


def test(stage, exe):
    setup(stage)
    root = stage/'data'
    def originals():
        doc = one.room.load(one.g.saved(root, 'zones', 'ShapeGarden'))
        return {o['objectID']: o for o in doc['world']['objects']
                if o.get('authoredProperties',{}).get('shapeGardenGenerated',{}).get('v')}
    works = originals()
    by_serial = {o['authoredProperties']['gallery.serial']['v']:k for k,o in works.items()}
    count = len(works)
    require(count > 1 and set(by_serial) == set(range(1,count+1)), 'Need contiguous birth serials')
    for visit in range(2):
        with (stage/f'visit-{visit}.log').open('w') as log:
            start = time.monotonic()
            hand = walk.Hand(exe,stage,log)
            def read(key):
                return hand.value('@'+key)
            def chosen():
                return read('room-show.serial'),read('room-show.selected')
            try:
                require(hand.ask('zone') == 'SwatchHouse', 'Home')
                print('Startup', time.monotonic()-start, flush=True)
                hand.shot(stage/'home.raw')
                hand.click(220,620)
                require(hand.ask('zone') == 'ShapeGarden', 'Enter workshop')
                if not visit:
                    start_serial = chosen()[0]
                    require(start_serial in by_serial, 'Select an initial sculpture before this walk')
                    def browse(x, n):
                        hand.click(x,610)
                        key = by_serial[n]
                        require(chosen() == (n,key), f'Wrong selection for {n}: {chosen()}')
                        require(read('solid-closeup.field.expr') == works[key]['field']['expr'], 'Field '+key)
                        require(read('solid-closeup.position.y') > 0, 'Invisible '+key)
                        if n in (1,count):
                            hand.shot(stage/f'view-{int(n)}.raw')
                    for offset in range(count):
                        browse(350, (start_serial-offset-2)%count+1)
                    print('All serials', count, flush=True)
                    expected = start_serial%count+1
                    old = chosen()
                    hand.tell('deny solid-closeup color')
                    hand.click(510,610)
                    require(chosen() == old, 'Denied projection changed selection')
                    hand.tell('allow')
                    browse(510,expected)
                    hand.click(640,610)
                    require(read('solid-closeup.position.y') < 0,'Close')
                    # A fresh workshop starts with serial -1. Simulate that
                    # starting point only in the disposable test copy.
                    hand.tell('write @room-show.serial -1')
                    browse(510, 1)
                    hand.tell('write @room-show.serial -1')
                    browse(350, count)
                    expected = count
                    hand.click(640,610)
                require(chosen() == (expected,by_serial[expected]), 'Retain selection')
                require(read('solid-closeup.position.y') < 0, 'Unexpected preview')
                hand.click(1080,64)
                require(hand.ask('zone') == 'SwatchHouse','Save and return')
            finally:
                require(hand.close() == 0, 'Native exit')
        current = originals()
        require(current.keys() == works.keys(), 'Collection changed')
        for key,obj in works.items():
            for field in ('field','fieldExtent','materialId','faceColors'):
                require(current[key][field] == obj[field], key+' changed '+field)
            require(max(abs(a-b) for a,b in zip(obj['transform'],current[key]['transform'])) < .001, 'Pose '+key)
            require(current[key]['authoredProperties']['listedAtHome']==obj['authoredProperties']['listedAtHome'],'Listing '+key)
        print('PASS visit', visit, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--sparse',action='store_true')
    parser.add_argument('--probe',type=Path)
    parser.add_argument('--keep',type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=one.living.ROOMS) as temp:
        stage = (args.keep or Path(temp)/'test').resolve()
        stage.mkdir()
        src = one.living.ROOMS/one.EDITION/'data'
        before = one.room.inventory(src)
        shutil.copytree(src,stage/'data',symlinks=True)
        require(before == one.room.inventory(stage/'data') == one.room.inventory(src),'Changed during copy')
        (sparse if args.sparse else test)(stage,args.probe.resolve() if args.probe else walk.build(stage/'probe'))
