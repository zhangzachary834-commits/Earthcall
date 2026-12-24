#!/usr/bin/env python3
"""The three-Zone patcher adds, and mends only what Zach named. Run: python3 tests/zones/deepened_zones_validation.py

Works on temporary copies of this checkout's saves/. Needs msgpack.
Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-23.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import deepen_three_zones as d  # noqa: E402

ORIGINAL = {"Temple of Echoes": 1, "Cavern of Light": 71, "Celestial Zenith": 27}
ZENITH = "Celestial Zenith"
MENDED = {f"zenith.pillar.{i}.base" for i in range(12)} | {"zenith.floor", "zenith.altar.base"}
VERSION_1 = "b9287b83"                    # the commit whose Celestial Zenith had no mends yet
NOTHING = {k: [] for k in ("objects", "materials", "spatialFields")}


def bare(doc, extra):
    """The Zone as it was before this work, whether or not the checkout is already patched."""
    doc = copy.deepcopy(doc)
    mine = {k: {e[key] for e in extra[k]} for k, key in (("objects", "objectID"), ("materials", "name"), ("spatialFields", "id"))}
    doc["world"]["objects"] = [o for o in doc["world"]["objects"] if o["objectID"] not in mine["objects"]]
    doc["materials"] = [m for m in doc["materials"] if m["name"] not in mine["materials"]]
    doc.pop("spatialFields", None)
    doc.pop("lawRefs", None)
    doc["spatialRoot"].pop("authoredProperties", None)
    beings = {o["objectID"]: o for o in doc["world"]["objects"]}
    for one in extra.get("mends", []):
        being = beings.get(one["id"]) if one["kind"] == "objects" else None
        if being is None or "authoredProperties" not in being:
            continue
        del being["authoredProperties"]
        for path, (was, _) in one["keys"].items():
            where, key = d.slot(being, path)
            where[key] = was
            if was is d.ABSENT:
                del where[key]
    return doc


def by_id(doc):
    return {o["objectID"]: o for o in doc["world"]["objects"]}


class DeepenedZones(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root, self.backups = Path(self.tmp.name) / "saves", Path(self.tmp.name) / "backups"
        self.extra, self.before = {}, {}
        for name, build in d.BUILDERS.items():
            self.extra[name] = build(d.STAMP)
            raw, doc = d.read_doc(REPO / "saves" / "zones" / name / "zone.ecform")
            self.before[name] = bare(doc, self.extra[name])
            folder = self.root / "zones" / name
            folder.mkdir(parents=True)
            (folder / "zone.ecform").write_bytes(d.encode(folder / "zone.ecform", self.before[name], raw, NOTHING))

    def patch(self, name, apply=True):
        d.deepen(self.root, name, apply, self.backups)

    def load(self, name):
        return d.read_doc(self.root / "zones" / name / "zone.ecform")

    def store(self, name, doc):
        path = self.root / "zones" / name / "zone.ecform"
        path.write_bytes(d.encode(path, doc, path.read_bytes(), NOTHING))

    def test_everything_already_there_is_unchanged(self):
        for name in d.BUILDERS:
            with self.subTest(name):
                self.patch(name)
                _, after = self.load(name)
                old = self.before[name]
                self.assertEqual(len(old["world"]["objects"]), ORIGINAL[name])
                keep = [o for o in old["world"]["objects"] if name != ZENITH or o["objectID"] not in MENDED]
                self.assertEqual(len(keep), ORIGINAL[name] - (len(MENDED) if name == ZENITH else 0))
                self.assertEqual([by_id(after)[o["objectID"]] for o in keep], keep)
                self.assertEqual(after["materials"][:len(old["materials"])], old["materials"])
                for key in old:
                    if key not in ("world", "materials", "spatialRoot"):
                        self.assertEqual(after[key], old[key], key)

    def test_a_dry_run_writes_nothing(self):
        raw, _ = self.load("Temple of Echoes")
        self.patch("Temple of Echoes", apply=False)
        self.assertEqual(self.load("Temple of Echoes")[0], raw)
        self.assertFalse((self.root / "laws").exists())

    def test_twice_is_once(self):
        for name in d.BUILDERS:
            self.patch(name)
            raw, _ = self.load(name)
            self.patch(name)
            self.assertEqual(self.load(name)[0], raw, name)

    def test_a_persons_later_change_is_kept(self):
        name = "Temple of Echoes"
        self.patch(name)
        _, doc = self.load(name)
        halo = next(o for o in doc["world"]["objects"] if o["objectID"] == "temple.echo.halo.1")
        halo["materialId"] = "material.zachs.own"
        self.store(name, doc)
        law = self.root / "laws" / "law-temple-echo-halos" / "law.json"
        law.write_text("{}")
        self.patch(name)
        self.assertEqual(self.load(name)[1], doc)
        self.assertEqual(law.read_text(), "{}")

    def test_the_old_file_is_kept_outside_the_root(self):
        raw, _ = self.load("Celestial Zenith")
        self.patch("Celestial Zenith")
        self.assertEqual((self.backups / "Celestial Zenith" / "zone.ecform").read_bytes(), raw)

    def test_the_stones_stand_and_the_floor_and_altar_meet_them(self):
        self.patch(ZENITH)
        old, new = by_id(self.before[ZENITH]), by_id(self.load(ZENITH)[1])
        for i in range(12):
            stone, was, orb = new[f"zenith.pillar.{i}.base"], old[f"zenith.pillar.{i}.base"], new[f"zenith.pillar.{i}.orb"]
            m = stone["transform"]
            self.assertEqual([abs(a) for a in m[8:11]], [0, 1, 0])          # its length, local z, is now up
            self.assertEqual(m[12:], was["transform"][12:])                 # and it has not moved
            self.assertEqual(stone["targetRotation"], [90, 0, 0])
            half = stone["shapeParams"][3]
            self.assertEqual((m[13] - half, m[13] + half), (0, 10))
            self.assertEqual(orb["transform"][13] - orb["shapeParams"][0] - (m[13] + half), 0.5)
        for oid, bottom, top in (("zenith.floor", -2, 0), ("zenith.altar.base", 0, 2)):
            self.assertEqual(new[oid]["transform"], old[oid]["transform"])
            self.assertEqual((new[oid]["transform"][13] - old[oid]["shapeParams"][1], new[oid]["transform"][13] + old[oid]["shapeParams"][1]), (bottom, top))
            for r, extent in zip(old[oid]["shapeParams"][:3], new[oid]["fieldExtent"]):
                self.assertTrue(r < extent <= r + 0.5)                      # the Field's box holds the seed's size
        self.assertEqual(self.load(ZENITH)[1]["world"]["objects"][-1]["objectID"], "zenith.floor")
        for oid in MENDED:
            self.assertIn("for Zach", new[oid]["authoredProperties"]["mended_by"]["v"])
            changed = {k for k in old[oid] if new[oid][k] != old[oid][k]}
            self.assertLessEqual(changed, {"transform", "targetRotation"} if "pillar" in oid
                                 else {"geometryType", "shapeKind", "shape", "materialId"}, oid)

    def test_a_stone_a_person_has_moved_is_not_mended(self):
        doc = copy.deepcopy(self.before[ZENITH])
        moved = by_id(doc)["zenith.pillar.4.base"]
        moved["transform"][12] += 3.0
        was = copy.deepcopy(moved)
        self.store(ZENITH, doc)
        self.patch(ZENITH)
        after = by_id(self.load(ZENITH)[1])
        self.assertEqual(after["zenith.pillar.4.base"], was)
        self.assertEqual(after["zenith.pillar.5.base"]["targetRotation"], [90, 0, 0])

    def test_a_property_a_person_gave_a_stone_is_kept(self):
        doc = copy.deepcopy(self.before[ZENITH])
        by_id(doc)["zenith.pillar.4.base"]["authoredProperties"] = {"name": {"t": "string", "v": "Zach's"}}
        self.store(ZENITH, doc)
        self.patch(ZENITH)
        stone = by_id(self.load(ZENITH)[1])["zenith.pillar.4.base"]
        self.assertEqual((stone["authoredProperties"]["name"]["v"], stone["targetRotation"]), ("Zach's", [90, 0, 0]))

    def test_version_1_arrives_at_the_same_zone(self):
        def shown(path):
            return subprocess.run(["git", "show", f"{VERSION_1}:{path}"], cwd=REPO, capture_output=True)
        zone = shown(f"saves/zones/{ZENITH}/zone.ecform")
        if zone.returncode:
            self.skipTest(f"this clone does not reach {VERSION_1}")
        self.patch(ZENITH)
        want = self.load(ZENITH)[1]
        (self.root / "zones" / ZENITH / "zone.ecform").write_bytes(zone.stdout)
        turn = self.root / "laws" / "law-zenith-bands-turn" / "law.json"
        law = turn.read_text()
        turn.write_bytes(shown("saves/laws/law-zenith-bands-turn/law.json").stdout)
        self.assertNotEqual(turn.read_text(), law)
        self.patch(ZENITH)
        got = self.load(ZENITH)[1]
        self.assertEqual(turn.read_text(), law)
        for kind in ("objects", "materials", "spatialFields"):
            a, b = ({e[key]: e for e in entries} for entries, key in (d.lists(want)[kind], d.lists(got)[kind]))
            self.assertEqual(a, b, kind)
        self.assertEqual(got["world"]["objects"][-1]["objectID"], "zenith.floor")

    def test_a_value_reads_the_same_after_an_engine_save(self):
        as_floats = {"pieces": [{"c": 0.10000000149011612, "trans": [{"kind": 1, "var": "x"}]}], "input": "x"}
        self.assertEqual(d.fingerprint({"pieces": [{"c": 0.1, "trans": [{"kind": 1, "var": "x", "scale": 1.0, "shift": 0.0}]}]}), d.fingerprint(as_floats))
        self.assertNotEqual(d.fingerprint(0.1), d.fingerprint(0.1001))

    def test_every_new_being_names_its_author(self):
        for name, extra in self.extra.items():
            for being in extra["objects"] + extra["spatialFields"]:
                props = being["authoredProperties"]
                self.assertEqual([a["v"] for a in props["authors"]["v"]], ["Zach"])
                self.assertTrue(props["injected_by"]["v"])
            for one in extra["laws"]:
                law = one["law"]
                self.assertEqual((one["authors"], law["authors"], law["authority"]), (["Zach"], ["Zach"], 0))
                self.assertEqual(law["id"], one["identifier"])
                self.assertIn("authored-by", [p["type"] for p in law["provenance"]])
            ids = [o["objectID"] for o in extra["objects"]]
            self.assertEqual(len(ids), len(set(ids)), name)
            named = {"material." + m["name"] for m in extra["materials"]}
            self.assertTrue({o["materialId"] for o in extra["objects"]} <= named, name)

    def test_an_indented_file_keeps_its_lines(self):
        name = "Cavern of Light"
        old = json.dumps(self.before[name], ensure_ascii=False, indent=2)
        new, added = d.merge(self.before[name], self.extra[name])
        text = d.encode(Path("zone.json"), new, old.encode(), added).decode()
        self.assertEqual(json.loads(text), new)
        kept = set(text.splitlines())
        moved = [line for line in old.splitlines() if line not in kept and line + "," not in kept]
        self.assertEqual(moved, [])


if __name__ == "__main__":
    unittest.main()
