"""Offline inventory regression checks. No inhabited data.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 12:28 PST.
"""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
import garden_art_review as review


def obj(name, **props):
    return dict(objectID=name, authoredProperties={k: dict(v=v) for k, v in props.items()})


class Inventory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.rooms = Path(tmp.name)
        self.current = review.one.EDITION
        self.old = 'garden-room-old'

    def store(self, edition, zone, objects):
        path = self.rooms/edition/'data/zones'/zone/'zone.json'
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(dict(world=dict(objects=objects))))

    def test_floor_and_identity(self):
        floor = obj('object-4', shapeGardenFloor=True)
        def piece(edition):
            o = obj('object-5', **{'shapeGardenGenerated': True, 'gallery.edition': edition, 'gallery.serial': 1})
            o.update(field={'expr': 'unrecognized'}, faceColors=[[1, 0, 0]], transform=[0]*16)
            return o
        self.store(self.old, 'ShapeGarden', [floor, piece('a')])
        self.store(self.current, 'ShapeGarden', [floor, piece('b')])
        works = review.collect(self.rooms)['sculptures']
        self.assertEqual([(w['edition'], w['current']) for w in works], [('a', False), ('b', True)])
        self.assertEqual(works[0]['sources'][0]['form'], 'UNKNOWN')

    def test_same_key_different_pixels_and_same_pixels_different_keys(self):
        self.store(self.old, 'PixelAtelier', [obj('a', canvas=1, paintingKey='A'), obj('b', canvas=2, paintingKey='B')])
        self.store(self.current, 'PixelAtelier', [obj('a', canvas=2, paintingKey='A')])
        before = {f: f.read_bytes() for f in self.rooms.rglob('*.json')}
        with patch.object(review, 'picture', lambda p: (1, 1, (p['canvas'],))):
            works = review.collect(self.rooms)['paintings']
        self.assertEqual(sorted((w['current'], len(w['sources'])) for w in works), [(False, 1), (True, 2)])
        self.assertEqual(before, {f: f.read_bytes() for f in self.rooms.rglob('*.json')})

    def test_documented_copy_preserves_both_identities(self):
        for name, edition, serial in [(self.old, 'original', 2), (self.current, 'local', 11)]:
            o = obj('a', **{'shapeGardenGenerated': True, 'gallery.edition': edition, 'gallery.serial': serial})
            o.update(field={'expr': 'unknown'}, faceColors=[[1, 0, 0]], transform=[0]*16)
            self.store(name, 'ShapeGarden', [o])
        path = self.rooms/self.current/'data'/review.one.RECORD
        row = dict(id='a', localSerial=11, edition='original', serial=2)
        path.write_text(json.dumps(dict(artReview20261227=dict(sculptures=[row]))))
        work, = review.collect(self.rooms)['sculptures']
        self.assertTrue(work['current'])
        self.assertEqual((work['edition'], work['serial']), ('original', 2))
        self.assertEqual({s['local'] for s in work['sources']}, {('local', 11), ('original', 2)})
        row['localSerial'] = 12
        path.write_text(json.dumps(dict(artReview20261227=dict(sculptures=[row]))))
        self.assertEqual(len(review.collect(self.rooms)['sculptures']), 2)

    def test_dimensions(self):
        with self.assertRaises(ValueError):
            review.picture(dict(canvas={}, columns=33, rows=1))


if __name__ == '__main__':
    unittest.main()
