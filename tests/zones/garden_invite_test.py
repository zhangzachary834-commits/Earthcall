"""garden_invite.py writes what Astra's compiler wrote, and adds without changing. Needs a prepared Garden Room.

    python3 tests/zones/garden_invite_test.py [ROOM DATA FOLDER]

Claude Code / Claude Opus 5.6 / 2026-12-24.
"""
import copy
from pathlib import Path
import sys
import unittest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO/"scripts"))
import garden_continuity as room
import garden_invite as g

DATA = Path(sys.argv.pop(1)) if len(sys.argv) > 1 and "/" in sys.argv[1] else REPO/"scratch/capture-verification/garden-room-exhibition-v23/data"
SAYS = ("conditionModel", "actionModel", "activation", "scope", "targets", "authority", "authors", "drives", "retrigger")


def plain(x):
    """What a Law says, without the defaults the engine leaves out or writes in."""
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items() if v not in (None, "", [], {}) and not (k == "op" and v == 0)}
    return [plain(v) for v in x] if isinstance(x, list) else float(x) if type(x) is int else x


@unittest.skipUnless((DATA/room.MANIFEST).is_file(), "no prepared Garden Room here")
class Invite(unittest.TestCase):
    def setUp(self):
        self.home = room.load(g.saved(DATA, "homes", g.HOME))
        self.tide = room.load(g.saved(DATA, "zones", "TideStudio"))
        self.manifest = room.load(DATA/room.MANIFEST)
        self.token = "zone-10-TideStudio-A"

    def written(self):
        """What this module writes for Tide Studio's own declaration, as though it had not been invited yet."""
        token, spec, living = g.offer_of(self.tide)
        self.assertEqual((token, living), (self.token, None))
        home, tide, manifest, laws = copy.deepcopy(self.home), copy.deepcopy(self.tide), copy.deepcopy(self.manifest), {}
        size = len(home["world"]["objects"]), len(home["formationRelations"]), len(manifest["routes"])
        g.offer_laws(token, spec, living, home, tide, manifest, (184., 418.), laws, "test")
        return laws, home["world"]["objects"][size[0]:], home["formationRelations"][size[1]:], manifest["routes"][size[2]:]

    def test_same_laws_as_astras_compiler(self):
        laws = self.written()[0]
        hers = {n for n in self.home["lawRefs"] + self.tide["lawRefs"] if self.token in n} | {"tide-back-route"}
        self.assertEqual(set(laws), hers)
        for name, record in laws.items():
            old = room.load(DATA/room.law_file(name))
            self.assertEqual(old["triggers"], record["triggers"], name)
            for k in SAYS:
                self.assertEqual(plain(old["law"].get(k)) or None, plain(record["law"].get(k)) or None, (name, k))

    def test_same_routes_relations_and_buttons(self):
        _, buttons, relations, routes = self.written()
        for r in routes:
            self.assertIn(r, self.manifest["routes"])
        edges = {(e["type"], e["entityA"], e["entityB"]) for e in self.home["formationRelations"]}
        for e in relations:
            self.assertIn((e["type"], e["entityA"], e["entityB"]), edges)
        for b in buttons:
            old, = (o for o in self.home["world"]["objects"] if o["objectID"] == b["objectID"])
            self.assertEqual((old["y2D"], old["shapeParams"][9:11], old["authoredProperties"]["displayName"]),
                             (b["y2D"], b["shapeParams"][9:11], b["authoredProperties"]["displayName"]))

    def test_finds_the_free_rows(self):
        self.assertEqual(g.places(DATA, self.home), (240., 530.))

    def test_a_living_offer_needs_a_clock(self):
        doc = copy.deepcopy(self.tide)
        edge, = (e for e in doc["formationRelations"] if "offer.contract" in e.get("authoredProperties", {}))
        edge["authoredProperties"].update({"offer.contract": g.V3, "offer.clock": g.value("hours"), "offer.begins": g.number(1), "offer.lingers": g.number(60)})
        with self.assertRaises(ValueError):
            g.offer_of(doc)
        next(o for o in doc["world"]["objects"] if o["objectID"] == edge["entityB"])["authoredProperties"]["hours"] = g.number(5)
        self.assertEqual(g.offer_of(doc)[2], ("hours", 1, 60))


if __name__ == "__main__":
    unittest.main()
