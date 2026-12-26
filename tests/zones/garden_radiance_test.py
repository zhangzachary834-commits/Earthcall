"""Garden Radiance may change how Astra's room looks and nothing it does. Disposable fixtures only.

python3 tests/zones/garden_radiance_test.py
"""
import copy
import fcntl
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"scripts"))
import garden_continuity as bridge
import garden_radiance as radiance
import garden_radiance_math as gm
import garden_radiance_plates as plates
import garden_room as room

EVERYTHING = dict(atelier=True, exhibition=True, pair=True, gallery=True, collection=True, pinning=True, coherent=True,
                  compact=True, deferred=True, archived=True, discovery=True, live=True, rotation=True, providers=True,
                  scoped=True, catalogs=True, projections=True, orientation=True, checked=True, distinct=True, recheck=True)
HOME, GARDEN, TIDE, ATELIER, INK = (Path(p) for p in (
    "homes/SwatchHouse/home.json", "zones/ShapeGarden/zone.json", "zones/TideStudio/zone.json",
    "zones/PixelAtelier/zone.json", "zones/BasicPixelChanger/zone.json"))
# The whole list of what may differ on a being that was already there.
PRESENTATION = {"label2D", "border.visible", plates.SAID}


class Radiance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name).resolve()
        cls.plain, cls.dressed = cls.root/"plain", cls.root/"dressed"
        room.seed(cls.plain, **EVERYTHING)
        shutil.copytree(cls.plain, cls.dressed)
        cls.report = radiance.dress(cls.dressed)

    def pair(self, path):
        return bridge.load(self.plain/path), bridge.load(self.dressed/path)

    def copy(self, name, source=None):
        target = self.root/self.id().rsplit(".", 1)[1]/name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source or self.dressed, target)
        return target

    def test_every_law_route_and_record_is_the_same_file(self):
        before, after = bridge.inventory(self.plain), bridge.inventory(self.dressed)
        self.assertEqual(before.keys(), after.keys())
        changed = {str(k) for k in before if before[k] != after[k]}
        self.assertEqual(changed, {str(p) for p in (HOME, GARDEN, TIDE, ATELIER, INK)} | {"zones/DawnStudy/zone.json"})
        self.assertFalse([k for k in changed if k.startswith("laws/") or k == "garden-room.json"])

    def test_every_being_keeps_its_name_place_size_and_state(self):
        for path in (HOME, GARDEN, TIDE, ATELIER, INK):
            before, after = self.pair(path)
            theirs = [o for o in after["world"]["objects"] if not radiance.ours(o)]
            self.assertEqual([o["objectID"] for o in before["world"]["objects"]], [o["objectID"] for o in theirs])
            for old, new in zip(before["world"]["objects"], theirs):
                a, b = dict(old), dict(new)
                pa, pb = a.pop("authoredProperties", {}), b.pop("authoredProperties", {})
                if a != b:           # a plate is drawn at its own size, not squashed to 32 squares
                    self.assertIn(old["objectID"], self.report[str(INK)]["plates"])
                    self.assertEqual(a.pop("textureResolution"), 32)
                self.assertEqual(a, b, old["objectID"])
                for key in pa.keys() | pb.keys():
                    if key not in PRESENTATION and pa.get(key) != pb.get(key):
                        self.assertEqual(pa[key]["t"], "vector_field", f"{old['objectID']}.{key}")
                        self.assertEqual({k for k in pa[key]["v"] if pa[key]["v"][k] != pb[key]["v"][k]}, {"astDefinition"})
            rest = {k for k in before if before[k] != after.get(k)} | (after.keys() - before.keys())
            self.assertLessEqual(rest, {"world", "materials", "spatialFields"}, str(path))
            self.assertEqual({k: v for k, v in before["world"].items() if k != "objects"},
                             {k: v for k, v in after["world"].items() if k != "objects"})

    def test_live_colours_are_still_the_laws(self):
        before, after = ({m["name"]: m for m in d["materials"]} for d in self.pair(INK))
        for name in plates.INK_LIVE:
            self.assertEqual(before[name]["baseColor"], after[name]["baseColor"], name)
        for name in ("material-color-picker", "material-color-target", "material-color-picker-chromatic"):
            self.assertEqual(before.get(name), after.get(name), name)
        for path in (HOME, ATELIER):
            before, after = ({m["name"]: m for m in d["materials"]} for d in self.pair(path))
            for name in ("home-forge-chip-paint", "atelier-chip-paint", "atelier-chip", "home-forge-chip"):
                self.assertEqual(before.get(name), after.get(name), name)

    def test_the_check_sees_a_change_of_function(self):
        def button(doc):
            return next(o for o in doc["world"]["objects"] if o["objectID"] == "room-next-solid")
        def moved(doc):
            button(doc)["shapeParams"][9] += 1
        def renamed(doc):
            button(doc)["authoredProperties"]["displayName"] = {"t": "string", "v": "Something else"}
        def lost(doc):
            doc["world"]["objects"].remove(button(doc))
        def unruled(doc):
            doc["lawRefs"] = doc["lawRefs"][:-1]
        for spoil in (moved, renamed, lost, unruled):
            with self.subTest(spoil.__name__):
                target = self.copy(spoil.__name__)
                radiance.compare(self.plain, target, self.report)
                doc = bridge.load(target/HOME)
                spoil(doc)
                bridge.store(target/HOME, doc)
                with self.assertRaises(ValueError):
                    radiance.compare(self.plain, target, self.report)
        target = self.copy("law")
        law = next((target/"laws").rglob("law.json"))
        law.write_text(law.read_text() + "\n")
        with self.assertRaises(ValueError):
            radiance.compare(self.plain, target, self.report)

    def test_the_pointer_passes_through_everything_added(self):
        for path in (HOME, GARDEN, TIDE, ATELIER, INK):
            _, doc = self.pair(path)
            added = [o for o in doc["world"]["objects"] if radiance.ours(o)]
            self.assertTrue(added, str(path))
            for being in added:
                self.assertTrue(gm.untouchable(being["field"]["mathNode"], being["fieldExtent"]), being["objectID"])
                self.assertGreaterEqual(being["fieldCellSize"], 2 * max(being["fieldExtent"]))

    def test_the_guard_notices_a_solid_block(self):
        gm.begin("test")
        with self.assertRaises(ValueError):
            gm.scenery("block", "A Block", "in the way", (0, 0, 0), (1, 1, 1), gm.c(-1.0), radiance.AUTHOR)

    def test_what_was_added_says_who_made_it(self):
        for path in (HOME, GARDEN, TIDE, ATELIER, INK):
            _, doc = self.pair(path)
            for thing in [o for o in doc["world"]["objects"] + doc["spatialFields"] if radiance.ours(o)]:
                props = thing["authoredProperties"]
                self.assertIn(radiance.AUTHOR, json.dumps(props["authors"]), thing.get("objectID") or thing.get("id"))
                self.assertEqual(radiance.AGENT, props["injected_by"]["v"])

    def test_every_room_has_a_medium_so_its_controls_are_drawn(self):
        # A room with scenery but neither medium nor Screen picture draws that scenery over its buttons.
        for path in (HOME, GARDEN, TIDE, ATELIER, INK):
            _, doc = self.pair(path)
            self.assertTrue([f for f in doc["spatialFields"] if radiance.ours(f) and f.get("volumeDensity")], str(path))

    def test_no_two_rooms_share_a_material_name(self):
        seen = {}
        for path in (HOME, GARDEN, TIDE, ATELIER, INK):
            for m in filter(radiance.ours, bridge.load(self.dressed/path)["materials"]):
                self.assertNotIn(m["name"], seen)
                seen[m["name"]] = path

    def test_dressing_twice_changes_nothing_more(self):
        again = self.copy("again")
        radiance.dress(again)
        self.assertEqual(bridge.inventory(again), bridge.inventory(self.dressed))

    def test_a_painting_a_person_changed_is_left_alone(self):
        target = self.copy("own", self.plain)
        doc = bridge.load(target/TIDE)
        field = next(v for o in doc["world"]["objects"] for v in o.get("authoredProperties", {}).values() if v["t"] == "vector_field")
        def nudge(x):
            if isinstance(x, dict):
                return {k: nudge(v) for k, v in x.items()}
            if isinstance(x, list):
                return [nudge(v) for v in x]
            return x + 0.001 if isinstance(x, float) else x
        field["v"]["astDefinition"] = mine = nudge(copy.deepcopy(field["v"]["astDefinition"]))
        bridge.store(target/TIDE, doc)
        radiance.dress(target)
        self.assertIn(mine, [v["v"].get("astDefinition") for o in bridge.load(target/TIDE)["world"]["objects"]
                             for v in o.get("authoredProperties", {}).values() if v["t"] == "vector_field"])

    def saved_room(self):
        source = self.copy("v23/data", self.plain)
        (source.parent/".lock").touch()
        for path in (HOME, ATELIER, TIDE):
            bridge.store((source/path).with_suffix(".ecform"), bridge.load(source/path))
            (source/path).unlink()
        destination = source.parents[1]/"radiance/data"
        destination.parent.mkdir()
        return source, destination

    def test_a_saved_room_is_continued_and_never_written(self):
        source, destination = self.saved_room()
        before = bridge.inventory(source)
        radiance.continue_room(source, destination)
        self.assertEqual(before, bridge.inventory(source))
        record = bridge.load(destination/radiance.RECORD)
        self.assertEqual(record["author"], radiance.AUTHOR)
        self.assertEqual(record["injected_by"], radiance.AGENT)
        self.assertTrue((destination/HOME).with_suffix(".ecform").is_file())
        kept = bridge.inventory(destination)
        with self.assertRaises(ValueError):
            radiance.continue_room(source, destination)
        self.assertEqual(kept, bridge.inventory(destination))

    def test_an_open_room_is_not_read(self):
        source, destination = self.saved_room()
        with (source.parent/".lock").open("rb") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            with self.assertRaises(SystemExit):
                radiance.continue_room(source, destination)
        self.assertFalse(destination.exists())

    def test_the_launcher_makes_it_once_then_reopens_what_was_saved(self):
        source, _ = self.saved_room()
        repo = source.parents[1]/"repo"
        trials = repo/"scratch/capture-verification"
        for folder in (trials, repo/"src", repo/"imgui"):
            folder.mkdir(parents=True)
        source.parent.rename(trials/radiance.SOURCE)
        source, stage = trials/radiance.SOURCE/"data", trials/radiance.EDITION
        before = bridge.inventory(source)
        def window(stage, verify):
            exe = stage/"GardenRoom"
            exe.write_text('#!/bin/sh\necho visit >> "$EARTHCALL_DATA/visits"\n')
            exe.chmod(0o755)
            return exe
        with mock.patch.object(radiance, "REPO", repo), mock.patch.object(room, "build", window), mock.patch.object(sys, "argv", ["garden_radiance"]):
            radiance.main()
            dressed = bridge.inventory(stage/"data")
            radiance.main()
        self.assertEqual((stage/"data/visits").read_text(), "visit\nvisit\n")
        kept, = stage.glob("before-*")
        self.assertEqual(bridge.inventory(kept), dressed)
        self.assertEqual(bridge.inventory(source), before)


if __name__ == "__main__":
    unittest.main()
