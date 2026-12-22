"""First-seed offer contract. Run with python3 -B tests/zones/garden_room_offers_test.py."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import garden_room as room


def provider(name="Sky", key="sky"):
    source = room.sw.data_object("horizon", {})
    source["authoredProperties"]["mist"] = dict(t="vector_field", v={})
    doc = room.zone(name, [source], [], [])
    room.offer_member(doc, "horizon", key, "Hang mist", "mist")
    return doc


class Offers(unittest.TestCase):
    def test_participants_and_order(self):
        a, b = provider(), provider("Forest", "trees")
        self.assertEqual(room.screen_offers([a,b]), room.screen_offers([b,a]))
        self.assertEqual(room.screen_offers([a]), [("sky", ("Hang mist","Sky","presents-sky","mist"))])
        del a["formationRelations"][0]["authoredProperties"]["offer.contract"]
        self.assertEqual(room.screen_offers([a]), [])

    def test_no_priority_by_input_order(self):
        for providers in ([provider(),provider("Lake")], [provider(),provider("Sky","fog")],
                          [provider("Study"+str(i),"art"+str(i)) for i in range(8)]):
            with self.assertRaises(ValueError):
                room.screen_offers(providers)

    def test_reject_invalid_routes(self):
        for field, bad in (("key","current"),("key","live"),("field","mist.other"),("field","missing"),("caption","")):
            doc = provider(key=bad if field=="key" else "sky")
            doc["formationRelations"][0]["authoredProperties"]["offer."+field] = room.value(bad)
            with self.assertRaises(ValueError):
                room.screen_offers([doc])
        for change in ("duplicate", "ambiguous", "reversed", "scalar"):
            doc = provider()
            edges, objects = doc["formationRelations"], doc["world"]["objects"]
            if change=="duplicate":
                edges.append(dict(edges[0], authoredProperties={}))
            elif change=="ambiguous":
                objects.append(objects[0])
            elif change=="reversed":
                edges[0]["entityA"],edges[0]["entityB"] = "horizon","Sky"
            else:
                objects[0]["authoredProperties"]["mist"]["t"] = "scalar_field"
            with self.assertRaises(ValueError):
                room.screen_offers([doc])


if __name__ == "__main__":
    unittest.main()
