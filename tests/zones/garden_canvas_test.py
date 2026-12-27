"""Authored painting sizes: the room gains them, and keeps every colour and every file. Disposable fixtures only.

python3 tests/zones/garden_canvas_test.py

What a stroke draws is judged in the engine, not here: see the task document
Atelier_Authored_Size.md for that evidence.
"""
import copy
from pathlib import Path
import random
import shutil
import sys
import tempfile
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[2]/"scripts"), str(Path(__file__).resolve().parent)]
import garden_canvas as canvas
import garden_continuity as bridge
import garden_radiance as radiance
import garden_room as room
from garden_radiance_test import ATELIER, EVERYTHING, HOME

RED, WHITE_INK = (1.0, 0.0, 0.5), (0.96, 0.96, 0.97)


def being(doc, name):
    found, = (o for o in doc["world"]["objects"] if o["objectID"] == name)
    return found["authoredProperties"]


class Canvas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name).resolve()
        cls.first, cls.sized = cls.root/"first", cls.root/"sized"
        room.seed(cls.first, **EVERYTHING)
        radiance.record(cls.first, radiance.dress(cls.first), "fixture")
        doc = bridge.load(cls.first/ATELIER)
        for name in ("atelier-artwork", "atelier-original-A"):      # someone has painted, and undone
            pieces = being(doc, name)["canvas"]["v"]["astDefinition"]["pieces"]
            pieces[0]["mathNode"], pieces[17]["mathNode"], pieces[255]["mathNode"] = map(canvas.vec, (RED, WHITE_INK, (0., 0., 0.)))
            for key, value in being(doc, name).items():
                if key in canvas.HISTORY:
                    value["v"] = canvas.archive(cls.first, being(doc, name)["canvas"]["v"])
        bridge.store(cls.first/ATELIER, doc)
        shutil.copytree(cls.first, cls.sized)
        cls.kept = canvas.give(cls.sized)
        cls.before, cls.after = bridge.load(cls.first/ATELIER), bridge.load(cls.sized/ATELIER)

    def copy(self, source):
        target = self.root/self.id().rsplit(".", 1)[1]/"data"
        target.parent.mkdir(exist_ok=True)
        shutil.copytree(source, target)
        return target

    def test_the_laws_aim_at_the_numbers_they_mean(self):
        shape = canvas.geometry(24, 10)
        inks = random.Random(1).sample(range(canvas.PAPER), canvas.SIDE**2)
        tree = canvas.picture(24, 10, inks)["v"]["astDefinition"]
        self.assertEqual({k: canvas.at(tree, path) for k, path in canvas.PLACE.items()}, shape)
        self.assertEqual([canvas.at(tree, canvas.cell_path(i, j)) for j in range(canvas.SIDE) for i in range(canvas.SIDE)], inks)

    def test_size_and_paint_change_numbers_and_never_the_shape_of_the_expression(self):
        def bones(x):
            if isinstance(x, dict):
                return {k: bones(v) for k, v in x.items()}
            return [bones(v) for v in x] if isinstance(x, list) else type(x) if isinstance(x, (int, float)) else x
        inks = [0]*canvas.SIDE**2
        a, b = (canvas.picture(*size) for size in ((16, 16), (3, 31)))
        self.assertEqual(bones(a), bones(b))
        c = canvas.picture(32, 32, inks)
        self.assertEqual(len(canvas.json.dumps(bones(a), default=str)), len(canvas.json.dumps(bones(c), default=str)))

    def test_what_was_painted_is_still_painted(self):
        for name in ("atelier-artwork", "atelier-original-A"):
            inks = canvas.read(being(self.after, name)["canvas"]["v"], 16, 16)
            painted = {(i, j): ink for j, row in enumerate(inks) for i, ink in enumerate(row) if ink != canvas.PAPER}
            self.assertEqual(painted, {(0, 0): 0xFF0080, (1, 1): 0xF5F5F7, (15, 15): 0})
            self.assertEqual([being(self.after, name)[k]["v"] for k in canvas.SIZE], [16, 16])
            for key in canvas.HISTORY:
                step = being(self.after, name)[key]["v"]
                self.assertEqual(canvas.read(canvas.snapshot(self.sized, step), 16, 16), inks)

    def test_bad_history_refuses_before_publication(self):
        data = self.copy(self.first)
        ref = being(self.before, "atelier-artwork")["undo"]["v"]
        file = data/"field-archive"/ref[9:]
        file.write_bytes(file.read_bytes()+b"extra")
        before = bridge.inventory(data)
        with self.assertRaises(ValueError):
            canvas.give(data)
        self.assertEqual(before, bridge.inventory(data))

    def test_no_picture_is_left_in_the_first_form(self):
        left = []
        for path in bridge.inventory(self.sized):
            if path.parts[0] in ("homes", "zones"):
                canvas._pictures(bridge.load(self.sized/path), lambda v: left.append(path) or v)
        self.assertEqual(left, [])

    def test_nothing_is_erased_and_the_earlier_room_is_kept_whole(self):
        self.assertEqual(bridge.inventory(self.kept), bridge.inventory(self.first))
        old, new = bridge.inventory(self.first), bridge.inventory(self.sized)
        self.assertFalse(old.keys() - new.keys())
        beings = lambda doc: [o["objectID"] for o in doc["world"]["objects"]]
        self.assertEqual(beings(self.after)[:len(beings(self.before))], beings(self.before))
        self.assertTrue(all((self.sized/bridge.law_file(f"atelier-pixel-{i}-{i}")).is_file() for i in range(16)))
        self.assertFalse([r for r in self.after["lawRefs"] if r.startswith(canvas.OLD_CELL)])

    def test_aiming_is_heard_before_laying(self):
        refs = self.after["lawRefs"]
        self.assertLess(refs.index("atelier-aim"), refs.index("atelier-lay"))
        self.assertTrue(all((self.sized/bridge.law_file(r)).is_file() for r in refs))

    def test_every_painting_carries_its_size_when_it_is_chosen(self):
        seen = 0
        for folder in (self.sized/"laws").glob("atelier-*"):
            text = canvas.json.dumps(bridge.load(self.sized/bridge.law_file(folder.name))["law"]["actionModel"])
            shares = text.count('"path": "@PixelAtelier.atelier-artwork.revision", "function"')
            sizes = text.count('"path": "@PixelAtelier.atelier-artwork.columns", "function"')
            if "bindTogether" in text and shares:
                self.assertEqual(shares, sizes, folder.name)
                seen += 1
        self.assertGreaterEqual(seen, 8)

    def test_new_controls_say_who_made_them_and_wear_the_rooms_plates(self):
        added = self.after["world"]["objects"][len(self.before["world"]["objects"]):]
        self.assertEqual(len(added), 10)
        materials = {m["name"]: m for m in self.after["materials"]}
        for o in added:
            self.assertEqual(o["authoredProperties"]["authoring.person"], {"t": "string", "v": canvas.AUTHOR}
                             if isinstance(o["authoredProperties"]["authoring.person"], dict) else canvas.AUTHOR)
            self.assertIn("faceTextures", materials[o["objectID"] + "-paint"])

    def test_it_is_given_once(self):
        data = self.copy(self.sized)
        self.assertIsNone(canvas.give(data))
        self.assertEqual(bridge.inventory(data), bridge.inventory(self.sized))

    def test_the_check_sees_a_changed_colour_and_a_lost_file(self):
        data = self.copy(self.sized)
        doc = bridge.load(data/ATELIER)
        tree = being(doc, "atelier-original-A")["canvas"]["v"]["astDefinition"]
        spot = canvas.at(tree, canvas.cell_path(0, 0).rsplit(".", 1)[0])
        spot["c"] = 5.0
        bridge.store(data/ATELIER, doc)
        with self.assertRaisesRegex(ValueError, "painting changed"):
            canvas.check(self.first, data)
        shutil.rmtree(data/"laws/atelier-tool-undo")
        with self.assertRaisesRegex(ValueError, "erased"):
            canvas.check(self.first, data)

    def test_a_room_it_does_not_know_is_left_alone(self):
        data = self.copy(self.first)
        law = data/bridge.law_file("atelier-tool-clear")
        record = bridge.load(law)
        record["law"]["actionModel"]["children"][0]["afterWrite"][1]["children"].append(canvas.setting("revision", 0))
        bridge.store(law, record)
        before = bridge.inventory(data)
        with self.assertRaisesRegex(ValueError, "not the Law"):
            canvas.give(data)
        self.assertEqual(bridge.inventory(data), before)
        self.assertEqual([p.name for p in data.parent.iterdir()], ["data"])


if __name__ == "__main__":
    unittest.main()
