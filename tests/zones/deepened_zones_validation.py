#!/usr/bin/env python3
"""The Zone patcher adds, and mends only what Zach named. Run: python3 tests/zones/deepened_zones_validation.py

Works on temporary copies of this checkout's saves/. Needs msgpack.
Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-23, 2026-12-31, 2027-01-01.
"""
import contextlib
import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import author_merry_dancers  # noqa: E402
import deepen_three_zones as d  # noqa: E402

ORIGINAL = {"Temple of Echoes": 1, "Cavern of Light": 71, "Celestial Zenith": 27}
ZENITH, MERRY = "Celestial Zenith", "The Merry Dancers"
MENDED = {f"zenith.pillar.{i}.base" for i in range(12)} | {"zenith.floor", "zenith.altar.base"}
LIT = {"zenith.gold", "zenith.obsidian", "zenith.glow_blue", "zenith.glow_pink"}        # Zach's materials that were given an answer to light
EARLIER = {"version 1": "b9287b83", "version 2": "a2f2591e"}                             # the commits that hold them
# what the renderer binds for each kind of expression; anything else is an unknown name there
PLACE = {"p", "x", "y", "z"}
BOUND = {"field": PLACE, "colorExpr": PLACE, "lightChroma": PLACE | {"t"}, "volumeDensity": PLACE | {"t"}, "volumeEmission": PLACE | {"t"},
         "environmentResponseExpr": PLACE | {"n", "surfaceColor", "environmentRadiance", "wo.x", "wo.y", "wo.z"}, "responseExpr": PLACE | {"n"}}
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
    entries = {"objects": by_id(doc), "materials": {m["name"]: m for m in doc["materials"]}}
    for one in extra.get("mends", []):
        entry = entries.get(one["kind"], {}).get(one["id"])
        if entry is None or "authoredProperties" not in entry:
            continue
        del entry["authoredProperties"]
        for path, (was, _) in one["keys"].items():
            where, key = d.slot(entry, path)
            where[key] = was["@@any"][0] if isinstance(was, dict) and "@@any" in was else was
            if where[key] is d.ABSENT:
                del where[key]
    return doc


def unknown_names(x, bound):
    """The names an expression reads that neither it nor the renderer binds."""
    if x.get("op") == 41:
        value, body = x["children"]
        return unknown_names(value, bound) | unknown_names(body, bound | {x["var"]})
    out = {x["var"]} if x.get("op") == 1 else set()
    for t in x.get("scalarForm", {}).get("terms", []):
        out |= set(t.get("factors", {})) | {q["var"] for q in t.get("trans", [])}
    for child in x.get("children", []):
        out |= unknown_names(child, bound)
    return out - bound


def new_values(one):
    """What a mend brings. One with a print for its old values gives only the new; else each key has both."""
    return one["keys"] if "print" in one else {k: now for k, (_, now) in one["keys"].items()}


def by_id(doc):
    return {o["objectID"]: o for o in doc["world"]["objects"]}


def every_zone():
    return {name: build(d.STAMP) for name, build in d.BUILDERS.items()}


class DeepenedZones(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root, self.backups = Path(self.tmp.name) / "saves", Path(self.tmp.name) / "backups"
        self.extra, self.before = {}, {}
        for name in ORIGINAL:
            self.extra[name] = d.BUILDERS[name](d.STAMP)
            raw, doc = d.read_doc(REPO / "saves" / "zones" / name / "zone.ecform")
            self.before[name] = bare(doc, self.extra[name])
            folder = self.root / "zones" / name
            folder.mkdir(parents=True)
            (folder / "zone.ecform").write_bytes(d.encode(folder / "zone.ecform", self.before[name], raw, NOTHING))

    def patch(self, name, apply=True):
        return d.deepen(self.root, name, apply, self.backups)

    def load(self, name):
        return d.read_doc(self.root / "zones" / name / "zone.ecform")

    def store(self, name, doc):
        path = self.root / "zones" / name / "zone.ecform"
        path.write_bytes(d.encode(path, doc, path.read_bytes(), NOTHING))

    def test_everything_already_there_is_unchanged(self):
        for name in ORIGINAL:
            with self.subTest(name):
                self.patch(name)
                _, after = self.load(name)
                old = self.before[name]
                self.assertEqual(len(old["world"]["objects"]), ORIGINAL[name])
                keep = [o for o in old["world"]["objects"] if name != ZENITH or o["objectID"] not in MENDED]
                self.assertEqual(len(keep), ORIGINAL[name] - (len(MENDED) if name == ZENITH else 0))
                self.assertEqual([by_id(after)[o["objectID"]] for o in keep], keep)
                for was, now in zip(old["materials"], after["materials"]):
                    if name == ZENITH and was["name"] in LIT:
                        self.assertIn("for Zach", now["authoredProperties"]["mended_by"]["v"])
                        now = {k: v for k, v in now.items() if k in was}
                    self.assertEqual(now, was)
                for key in old:
                    if key not in ("world", "materials", "spatialRoot"):
                        self.assertEqual(after[key], old[key], key)

    def test_a_dry_run_writes_nothing(self):
        raw, _ = self.load("Temple of Echoes")
        self.patch("Temple of Echoes", apply=False)
        self.assertEqual(self.load("Temple of Echoes")[0], raw)
        self.assertFalse((self.root / "laws").exists())

    def test_twice_is_once(self):
        for name in ORIGINAL:
            self.patch(name)
            raw, _ = self.load(name)
            self.patch(name)
            self.assertEqual(self.load(name)[0], raw, name)

    def test_it_says_when_a_zone_needs_a_newer_build(self):
        for name in ORIGINAL:
            for apply in (False, True):
                self.assertEqual(self.patch(name, apply) is not None, name == ZENITH, name)
            self.assertIsNone(self.patch(name), f"{name}: nothing changed, so there is nothing to say")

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

    def earlier(self, version):
        """Put the Zone, and the Law about its bands, back to how an earlier version left them."""
        def shown(path):
            return subprocess.run(["git", "show", f"{EARLIER[version]}:{path}"], cwd=REPO, capture_output=True)
        zone, law = shown(f"saves/zones/{ZENITH}/zone.ecform"), shown("saves/laws/law-zenith-bands-turn/law.json")
        if zone.returncode:
            self.skipTest(f"this clone does not reach {EARLIER[version]}")
        (self.root / "zones" / ZENITH / "zone.ecform").write_bytes(zone.stdout)
        turn = self.root / "laws" / "law-zenith-bands-turn" / "law.json"
        turn.parent.mkdir(parents=True, exist_ok=True)
        turn.write_bytes(law.stdout)
        return turn

    def test_every_earlier_version_arrives_at_the_same_zone(self):
        self.patch(ZENITH)
        want = self.load(ZENITH)[1]
        law = (self.root / "laws" / "law-zenith-bands-turn" / "law.json").read_text()
        for version in EARLIER:
            with self.subTest(version):
                turn = self.earlier(version)
                self.assertNotEqual(self.load(ZENITH)[1], want)
                self.patch(ZENITH)
                got = self.load(ZENITH)[1]
                self.assertEqual(turn.read_text(), law)
                for kind in ("objects", "materials", "spatialFields"):
                    a, b = ({e[key]: e for e in entries} for entries, key in (d.lists(want)[kind], d.lists(got)[kind]))
                    self.assertEqual(sorted(a), sorted(b), kind)
                    self.assertEqual([k for k in a if a[k] != b[k]], [], kind)
                self.assertEqual(got["world"]["objects"][-1]["objectID"], "zenith.floor")

    def test_the_temples_first_version_gains_the_cubes_light_and_nothing_else(self):
        name = "Temple of Echoes"
        self.patch(name)
        want = self.load(name)[1]
        first = subprocess.run(["git", "show", f"{EARLIER['version 1']}:saves/zones/{name}/zone.ecform"], cwd=REPO, capture_output=True)
        if first.returncode:
            self.skipTest(f"this clone does not reach {EARLIER['version 1']}")
        (self.root / "zones" / name / "zone.ecform").write_bytes(first.stdout)
        old = self.load(name)[1]
        self.patch(name)
        new = self.load(name)[1]
        changed = [(a["id"], k) for a, b in zip(old["spatialFields"], new["spatialFields"]) for k in a if a[k] != b.get(k)]
        self.assertEqual(changed, [("temple.echo.voice", "lightChroma")])
        self.assertEqual({**old, "spatialFields": 0}, {**new, "spatialFields": 0})
        self.assertEqual(new["spatialFields"], want["spatialFields"])
        # and a colour a Person has since given that light is theirs
        voice = next(f for f in old["spatialFields"] if f["id"] == "temple.echo.voice")
        voice["lightChroma"] = {"input": "x", "pieces": [{"mathNode": d.zone_temple_of_echoes.vec3(1.0, 0.0, 0.0)}]}
        self.store(name, old)
        self.patch(name)
        self.assertEqual(self.load(name)[1], old)

    def test_what_a_person_has_changed_is_not_brought_up_to_date(self):
        self.earlier("version 2")
        _, doc = self.load(ZENITH)
        gold = next(m for m in doc["materials"] if m["name"] == "zenith.gold")
        band = next(m for m in doc["materials"] if m["name"] == "zenith.heavens.band")
        sea = next(f for f in doc["spatialFields"] if f["id"] == "zenith.heavens.sea")
        altar = by_id(doc)["zenith.altar.base"]
        gold["colorExpr"] = {"input": "x", "pieces": [{"mathNode": d.zone_celestial_zenith.vec3(1.0, 0.8, 0.0)}]}
        band["colorExpr"] = copy.deepcopy(gold["colorExpr"])
        sea["scale"] = [5.0, 5.0, 5.0]
        altar["materialId"] = "material.zachs.own"
        self.store(ZENITH, doc)
        self.patch(ZENITH)
        after = self.load(ZENITH)[1]
        mats = {m["name"]: m for m in after["materials"]}
        self.assertEqual((mats["zenith.gold"], mats["zenith.heavens.band"]), (gold, band))
        self.assertEqual(by_id(after)["zenith.altar.base"], altar)
        self.assertIn(sea, after["spatialFields"])
        self.assertIn("environmentResponseExpr", mats["zenith.obsidian"])            # and the rest still is

    def test_a_note_another_hand_left_is_kept(self):
        doc = copy.deepcopy(self.before[ZENITH])
        gold = next(m for m in doc["materials"] if m["name"] == "zenith.gold")
        gold["authoredProperties"] = {"mended_by": {"t": "string", "v": "someone else, earlier"}}
        self.store(ZENITH, doc)
        self.patch(ZENITH)
        note = next(m for m in self.load(ZENITH)[1]["materials"] if m["name"] == "zenith.gold")["authoredProperties"]["mended_by"]["v"]
        self.assertTrue(note.startswith("someone else, earlier | ") and "for Zach" in note)

    def test_a_value_reads_the_same_after_an_engine_save(self):
        as_floats = {"pieces": [{"c": 0.10000000149011612, "trans": [{"kind": 1, "var": "x"}]}], "input": "x"}
        self.assertEqual(d.fingerprint({"pieces": [{"c": 0.1, "trans": [{"kind": 1, "var": "x", "scale": 1.0, "shift": 0.0}]}]}), d.fingerprint(as_floats))
        self.assertNotEqual(d.fingerprint(0.1), d.fingerprint(0.1001))
        # the engine sorts the factors of a product, and only those
        one, two = {"kind": 2, "var": "cc", "scale": -2.0}, {"kind": 2, "var": "b", "scale": 9.0, "shift": -9.0}
        self.assertEqual(d.fingerprint({"c": 1.0, "trans": [one, two]}), d.fingerprint({"c": 1.0, "trans": [two, one]}))
        self.assertNotEqual(d.fingerprint({"children": [one, two]}), d.fingerprint({"children": [two, one]}))

    def test_an_indented_file_keeps_its_lines(self):
        name = "Cavern of Light"
        old = json.dumps(self.before[name], ensure_ascii=False, indent=2)
        new, added = d.merge(self.before[name], self.extra[name])
        text = d.encode(Path("zone.json"), new, old.encode(), added).decode()
        self.assertEqual(json.loads(text), new)
        kept = set(text.splitlines())
        moved = [line for line in old.splitlines() if line not in kept and line + "," not in kept]
        self.assertEqual(moved, [])


class EveryZone(unittest.TestCase):
    """What holds of all of them: the first three, and The Merry Dancers."""

    def test_every_expression_reads_only_names_the_renderer_binds(self):
        for name, extra in every_zone().items():
            given = [(e, k, x) for kind in ("objects", "materials", "spatialFields") for e in extra[kind] for k, x in e.items() if k in BOUND]
            given += [(one, k, now) for one in extra.get("mends", []) for k, now in new_values(one).items() if k in BOUND and now is not d.ABSENT]
            read = set()
            for entry, key, x in given:
                where = entry.get("objectID") or entry.get("name") or entry.get("id")
                for piece in x.get("pieces", [x]):                              # a shape's field is a single piece
                    for part in ("mathNode", "where"):
                        if part in piece:
                            read |= {key for _ in unknown_names(piece[part], set())}
                            self.assertEqual(unknown_names(piece[part], BOUND[key]), set(), f"{where}.{key}")
            self.assertLessEqual({"field", "lightChroma", "volumeEmission"}, read, name)      # and it did look inside them

    def test_every_new_being_names_its_author(self):
        for name, extra in every_zone().items():
            for being in extra["objects"] + extra["spatialFields"] + [m for m in extra["materials"] if m["name"] == "zenith.altar"]:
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

    def test_no_law_waits_for_a_time_it_will_not_be_woken_for(self):
        """The engine looks at a condition again when the property on its left changes, and time passing
        changes none. One that weighs a property against the time has to name its being outright: such
        a one is looked at every tick."""
        def waits(x):
            if x.get("operandPath") == "time":
                yield x["path"]
            for child in x.get("children", []):
                yield from waits(child)
        found = [path for extra in every_zone().values() for one in extra["laws"] for path in waits(one["law"]["conditionModel"])]
        self.assertTrue(found)
        self.assertEqual([path for path in found if not path.startswith("@")], [])

    def test_every_sound_is_sung_by_a_being_that_has_a_voice(self):
        def sounds(x):
            if x.get("kind") == 18:
                yield x["propertyName"]
            for child in x.get("children", []):
                yield from sounds(child)
        extra = every_zone()[MERRY]
        singers = {o["objectID"] for o in extra["objects"] if "acoustic.form" in o["authoredProperties"]}
        self.assertEqual({who for one in extra["laws"] for who in sounds(one["law"]["actionModel"])}, singers)
        self.assertEqual(singers, {"merry.ice", "merry.sky"})


class MerryDancersMadeAgain(unittest.TestCase):
    """Zach, 2026-12-31: "MAKE THE MERRY DANCERS ZONE WAY BETTER TOO". The script that made the first one
    is still here, so the Zone he had can always be made again and patched."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root, self.backups = Path(self.tmp.name) / "saves", Path(self.tmp.name) / "backups"
        self.path = self.root / "zones" / MERRY / "zone.json"
        self.path.parent.mkdir(parents=True)
        self.old = author_merry_dancers.build_zone()
        self.path.write_text(json.dumps(self.old, indent=1))
        self.extra = d.BUILDERS[MERRY](d.STAMP)

    def patch(self, apply=True):
        """Returns what it said, and what it says the Zone needs."""
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            needs = d.deepen(self.root, MERRY, apply, self.backups)
        return said.getvalue(), needs

    def load(self):
        return json.loads(self.path.read_text())

    def test_it_starts_from_the_zone_zach_had(self):
        kept = subprocess.run(["git", "show", f"8ade118c:saves/zones/{MERRY}/zone.json"], cwd=REPO, capture_output=True)
        if kept.returncode:
            self.skipTest("this clone does not reach 8ade118c")
        self.assertEqual(self.path.read_bytes(), kept.stdout)

    def test_it_changes_what_it_says_it_changes_and_nothing_else(self):
        self.patch()
        new, given = self.load(), {one["id"]: one for one in self.extra["mends"]}
        self.assertEqual({k: v for k, v in new.items() if k not in ("world", "materials", "spatialRoot", "spatialFields", "lawRefs")},
                         {k: v for k, v in self.old.items() if k not in ("world", "materials", "spatialRoot", "spatialFields")})
        pairs = [(was, by_id(new)[was["objectID"]], was["objectID"]) for was in self.old["world"]["objects"]]
        pairs += [(was, next(m for m in new["materials"] if m["name"] == was["name"]), was["name"]) for was in self.old["materials"]]
        pairs.append((self.old["spatialRoot"], new["spatialRoot"], self.old["spatialRoot"]["id"]))
        self.assertEqual(len(pairs), 28 + 3 + 1)
        for was, now, oid in pairs:
            named = {one for mend in self.extra["mends"] if mend["id"] == oid for one in mend["keys"]}
            whole = {k for k in named if not k.startswith("authoredProperties.")}
            props = {k.removeprefix("authoredProperties.") for k in named - whole} | {"mended_by"}
            self.assertLessEqual({k for k in {**was, **now} if was.get(k) != now.get(k)}, whole | {"authoredProperties"}, oid)
            held, holds = was.get("authoredProperties", {}), now["authoredProperties"]
            self.assertLessEqual({k for k in {**held, **holds} if held.get(k) != holds.get(k)}, props, oid)
            self.assertIn("for Zach", holds["mended_by"]["v"])
            self.assertIn(oid, given)
        self.assertEqual([f["id"] for f in new["spatialFields"]], [f["id"] for f in self.extra["spatialFields"]])        # the curtains are gone

    def test_what_a_person_changed_is_left_alone_and_named(self):
        doc = self.load()
        tree, shore = by_id(doc)["merry.spruce.east.05"], next(m for m in doc["materials"] if m["name"] == "merry.shore")
        curtain = next(f for f in doc["spatialFields"] if f["id"] == "merry.aurora.far-band")
        tree["transform"][12] += 4.0
        shore["colorExpr"] = {"input": "x", "pieces": [{"mathNode": d.zone_merry_dancers.vec3(1.0, 0.0, 0.0)}]}
        curtain["origin"][1] += 10.0
        kept = copy.deepcopy((tree, shore, curtain))
        self.path.write_text(json.dumps(doc, indent=1))
        said, _ = self.patch()
        new = self.load()
        self.assertEqual((by_id(new)["merry.spruce.east.05"], next(m for m in new["materials"] if m["name"] == "merry.shore"),
                          next(f for f in new["spatialFields"] if f["id"] == "merry.aurora.far-band")), kept)
        for oid in ("merry.spruce.east.05", "merry.shore", "merry.aurora.far-band"):
            self.assertIn(f"{oid}: changed since, so left as it is", said)
        self.assertIn("mended_by", by_id(new)["merry.spruce.east.06"]["authoredProperties"])                             # and the rest still comes
        self.assertNotIn("merry.aurora.overhead-arc", [f["id"] for f in new["spatialFields"]])

    def test_a_dry_run_writes_nothing_and_twice_is_once(self):
        before = self.path.read_bytes()
        _, needs = self.patch(apply=False)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertFalse((self.root / "laws").exists())
        self.assertIn("2026-12-25", needs)                                                                               # it says which build it needs
        self.patch()
        after = self.path.read_bytes()
        self.assertNotEqual(after, before)
        self.assertEqual((self.backups / MERRY / "zone.json").read_bytes(), before)
        self.assertEqual(sorted(p.name for p in (self.root / "laws").iterdir()), sorted(one["identifier"] for one in self.extra["laws"]))
        self.assertIsNone(self.patch()[1])
        self.assertEqual(self.path.read_bytes(), after)

    def test_what_was_not_mended_keeps_its_line(self):
        self.patch()
        stays = copy.deepcopy(self.old)
        stays["spatialFields"] = []
        for one in self.extra["mends"]:
            entry = next((e for e in d.lists(stays)[one["kind"]][0] if e[d.lists(stays)[one["kind"]][1]] == one["id"]), None)
            for key in one["keys"] if entry else ():                                # some mends are for what came later
                where, name = d.slot(entry, key)
                where.pop(name, None)
        lines = {line.rstrip(",") for line in self.path.read_text().splitlines()}
        empty = {"{}", "[]"}                                                       # a list or a dict that the pops above left bare
        lost = [line for line in json.dumps(stays, indent=1).splitlines() if line.rstrip(",") not in lines and line.rstrip(",")[-2:] not in empty]
        self.assertEqual(lost, [])

    def test_the_ice_is_last_and_a_touch_reaches_all_that_stands_near(self):
        self.patch()
        beings = self.load()["world"]["objects"]
        self.assertEqual((beings[-1]["objectID"], len(beings)), ("merry.ice", 57))
        near = {o["objectID"] for o in beings if "merryTouch" in o["authoredProperties"]}
        far = {o["objectID"] for o in beings if "merrySky" in o["authoredProperties"]}
        self.assertEqual({o["objectID"] for o in beings} - near - far, {"merry.crystal"})
        self.assertEqual(far, {"merry.sky"} | {f"merry.mountain.{key}" for key in ("horn", "spire", "west", "east", "southwest", "southeast")})

    def as_first_remade(self):
        kept = subprocess.run(["git", "show", f"2b8147e6b:saves/zones/{MERRY}/zone.json"], cwd=REPO, capture_output=True)
        if kept.returncode:
            self.skipTest("this clone does not reach 2b8147e6b")
        self.path.write_bytes(kept.stdout)
        return json.loads(kept.stdout)

    def test_the_zone_of_new_years_eve_arrives_at_the_same_zone(self):
        self.patch()
        want = self.load()
        old = self.as_first_remade()
        self.patch()
        got = self.load()
        self.assertNotEqual(old, got)
        for kind in ("objects", "materials", "spatialFields", "spatialRoot"):
            a, b = ({e[key]: e for e in entries} for entries, key in (d.lists(want)[kind], d.lists(got)[kind]))
            self.assertEqual(sorted(a), sorted(b), kind)
            looks = lambda e: {k: v for k, v in e.items() if k != "authoredProperties"} | {"props": {k: v for k, v in e.get("authoredProperties", {}).items() if k != "mended_by"}}
            self.assertEqual([k for k in a if looks(a[k]) != looks(b[k])], [], kind)
        self.assertEqual(got["world"]["objects"][-1]["objectID"], "merry.ice")
        self.assertEqual(got["spatialRoot"]["authoredProperties"]["view.farPlane"]["v"], 7000.0)
        self.assertLess(len(self.path.read_text().splitlines()), len(json.dumps(got, indent=1).splitlines()) / 10)       # what stood on one line still does

    def test_what_a_person_did_since_new_years_eve_is_theirs(self):
        doc = self.as_first_remade()
        sky, hour = next(m for m in doc["materials"] if m["name"] == "merry.sky"), next(f for f in doc["spatialFields"] if f["id"] == "merry.hour")
        doc["spatialRoot"]["authoredProperties"]["view.farPlane"]["v"] = 1500.0
        sky["environmentResponseExpr"] = {"input": "x", "pieces": [{"mathNode": d.zone_merry_dancers.vec3(0.0, 0.0, 1.0)}]}
        hour["lightChroma"] = copy.deepcopy(sky["environmentResponseExpr"])
        self.path.write_text(json.dumps(doc, indent=1))
        said, _ = self.patch()
        new = self.load()
        self.assertEqual(next(m for m in new["materials"] if m["name"] == "merry.sky"), sky)
        self.assertEqual(next(f for f in new["spatialFields"] if f["id"] == "merry.hour"), hour)
        self.assertEqual(new["spatialRoot"], doc["spatialRoot"])
        for oid in ("merry.sky", "merry.hour", "merry.moonlight"):
            self.assertIn(f"{oid}: changed since, so left as it is", said)


if __name__ == "__main__":
    unittest.main()
