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


def test(stage, exe):
    root = stage/'data'
    for name in ('src','imgui'):
        (stage/name).symlink_to(walk.REPO/name)
    (stage/'saves').mkdir()
    (stage/'AGENTS.md').write_text('Disposable close-up trial')
    if not view.applied(root):
        view.install(root)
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
        test(stage,args.probe.resolve() if args.probe else walk.build(stage/'probe'))
