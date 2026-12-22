"""First-seed offer contract. Run with python3 -B tests/zones/garden_room_offers_test.py."""
from itertools import permutations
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
    def test_rotation_does_not_depend_on_object_order(self):
        # Exercise the authored predicate in every traversal order. The native
        # walkthrough separately checks its execution by both providers.
        condition = room.rotation_candidate("rank", "origin", "best", room.eq("empty", True))
        def evaluate(node, values):
            kind = node["kind"]
            if kind == 0:
                a = values[node["path"]]
                b = values[node["operandPath"]] if "operandPath" in node else node["operand"]["v"]
                return {0:a == b, 2:a < b, 4:a > b}[node["op"]]
            children = [evaluate(child, values) for child in node["children"]]
            if kind == 5:
                return not children[0]
            return {3:all, 4:any}[kind](children)

        for order in permutations([1, 3, 5, 8]):
            for origin in range(-1, 11):
                best = None
                for rank in order:
                    if evaluate(condition, dict(rank=rank, origin=origin, best=best or 0, empty=best is None)):
                        best = rank
                expected = min(order, key=lambda x: (x <= origin, x))
                self.assertEqual(best, expected, (order, origin))

    def test_participants_and_order(self):
        a, b = provider(), provider("Forest", "trees")
        self.assertEqual(room.screen_offers([a,b]), room.screen_offers([b,a]))
        self.assertEqual(room.screen_offers([a]), [("sky", ("Hang mist","Sky","presents-sky","mist"))])
        del a["formationRelations"][0]["authoredProperties"]["offer.contract"]
        self.assertEqual(room.screen_offers([a]), [])

    def test_scoped_keys_survive_provider_reordering(self):
        from garden_tide_studio import tide_studio
        tide = tide_studio((0,0,1,1), lambda *args, **kwargs: None)
        other = provider("Other","A")
        first = room.screen_offers([tide,other])
        self.assertEqual(first,room.screen_offers([other,tide]))
        self.assertEqual([key for key,_ in first],["A","zone-10-TideStudio-A"])
        self.assertEqual(first[1][1][1:4],("TideStudio","presents-A","sea"))
        with self.assertRaises(ValueError):
            room.screen_offers([tide,provider("Clash","zone-10-TideStudio-A")])

    def test_scoped_contract_rejects_unsupported_claims(self):
        from garden_tide_studio import tide_studio
        for key,bad in (("continuation","freeze"), ("available","sea"),
                        ("available","missing"), ("return","unknown"), ("field","sea.x")):
            doc = tide_studio((0,0,1,1), lambda *args, **kwargs: None)
            doc["formationRelations"][0]["authoredProperties"]["offer."+key] = room.value(bad)
            with self.assertRaises(ValueError):
                room.screen_offers([doc])

    def test_collection_roles_and_ambiguity(self):
        from copy import deepcopy
        from garden_tide_studio import tide_studio
        tide = tide_studio((0,0,1,1), lambda *a,**kw: None, True)
        specs = room.collection_specs([tide])
        self.assertEqual(specs["TideStudio"]["field"],"horizon")
        self.assertEqual(specs["TideStudio"]["rank"],"sequence")
        tide["world"]["objects"].reverse()
        self.assertEqual(room.collection_specs([tide]),specs)
        for prop,bad in (("sequence",dict(t="double",v=10.)),("sequence",dict(t="double",v=float("nan"))),
                         ("plate",room.value("B")),("published",room.value("false")),
                         ("horizon",room.value("wrong type"))):
            doc = deepcopy(tide)
            member = next(o for o in doc["world"]["objects"] if o["objectID"]=="plate-A")
            member["authoredProperties"][prop] = bad
            with self.assertRaises(ValueError):
                room.collection_specs([doc])
        for key,bad in (("contract","snapshot"),("rank","sequence.other"),("field","key")):
            doc = deepcopy(tide)
            doc["formationRelations"][-1]["authoredProperties"]["collection."+key] = room.value(bad)
            with self.assertRaises(ValueError):
                room.collection_specs([doc])
        doc = deepcopy(tide)
        doc["formationRelations"][-1]["entityB"]="tide-window"
        with self.assertRaises(ValueError):
            room.collection_specs([doc])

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
