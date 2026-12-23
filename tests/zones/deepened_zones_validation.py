#!/usr/bin/env python3
"""The three-Zone patcher adds and never takes. Run: python3 tests/zones/deepened_zones_validation.py

Works on temporary copies of this checkout's saves/. Needs msgpack.
Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-23.
"""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import deepen_three_zones as d  # noqa: E402

ORIGINAL = {"Temple of Echoes": 1, "Cavern of Light": 71, "Celestial Zenith": 27}


def bare(doc, extra):
    """The Zone as it was before this work, whether or not the checkout is already patched."""
    doc = copy.deepcopy(doc)
    mine = {k: {e[key] for e in extra[k]} for k, key in (("objects", "objectID"), ("materials", "name"), ("spatialFields", "id"))}
    doc["world"]["objects"] = [o for o in doc["world"]["objects"] if o["objectID"] not in mine["objects"]]
    doc["materials"] = [m for m in doc["materials"] if m["name"] not in mine["materials"]]
    doc.pop("spatialFields", None)
    doc.pop("lawRefs", None)
    doc["spatialRoot"].pop("authoredProperties", None)
    return doc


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
            nothing = {k: [] for k in ("objects", "materials", "spatialFields")}
            (folder / "zone.ecform").write_bytes(d.encode(folder / "zone.ecform", self.before[name], raw, nothing))

    def patch(self, name, apply=True):
        d.deepen(self.root, name, apply, self.backups)

    def load(self, name):
        return d.read_doc(self.root / "zones" / name / "zone.ecform")

    def test_everything_already_there_is_unchanged(self):
        for name in d.BUILDERS:
            with self.subTest(name):
                self.patch(name)
                _, after = self.load(name)
                old = self.before[name]
                self.assertEqual(len(old["world"]["objects"]), ORIGINAL[name])
                self.assertEqual(after["world"]["objects"][:ORIGINAL[name]], old["world"]["objects"])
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
        path = self.root / "zones" / name / "zone.ecform"
        raw, doc = d.read_doc(path)
        halo = next(o for o in doc["world"]["objects"] if o["objectID"] == "temple.echo.halo.1")
        halo["materialId"] = "material.zachs.own"
        path.write_bytes(d.encode(path, doc, raw, {k: [] for k in ("objects", "materials", "spatialFields")}))
        law = self.root / "laws" / "law-temple-echo-halos" / "law.json"
        law.write_text("{}")
        self.patch(name)
        self.assertEqual(self.load(name)[1], doc)
        self.assertEqual(law.read_text(), "{}")

    def test_the_old_file_is_kept_outside_the_root(self):
        raw, _ = self.load("Celestial Zenith")
        self.patch("Celestial Zenith")
        self.assertEqual((self.backups / "Celestial Zenith" / "zone.ecform").read_bytes(), raw)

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
