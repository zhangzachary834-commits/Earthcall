"""First-seed offer contract. Run with python3 -B tests/zones/garden_room_offers_test.py."""
from itertools import permutations
from pathlib import Path
import sys
import json
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import garden_room as room


def provider(name="Sky", key="sky"):
    source = room.sw.data_object("horizon", {})
    source["authoredProperties"]["mist"] = dict(t="vector_field", v={})
    doc = room.zone(name, [source], [], [])
    room.offer_member(doc, "horizon", key, "Hang mist", "mist")
    return doc


def evaluate(node, values):
    kind = node["kind"]
    if kind == 0:
        if node["path"] not in values or ("operandPath" in node and node["operandPath"] not in values):
            return False
        a = values[node["path"]]
        b = values[node["operandPath"]] if "operandPath" in node else node["operand"]["v"]
        return {0:a == b, 2:a < b, 3:a <= b, 4:a > b}[node["op"]]
    children = [evaluate(child, values) for child in node["children"]]
    if kind == 5:
        return not children[0]
    return {3:all, 4:any}[kind](children)

class Offers(unittest.TestCase):
    def test_play_prepared_only_skips_build_for_a_local_executable(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(room, "build") as build:
            stage = Path(folder)
            exe = stage/"GardenRoom"
            room.play_or_build(stage, True, False)
            build.assert_called_once_with(stage, False)
            build.reset_mock()
            exe.touch(mode=0o700)
            self.assertEqual(room.play_or_build(stage, True, False), exe)
            build.assert_not_called()
            room.play_or_build(stage, False, False)
            build.assert_called_once_with(stage, False)
            build.reset_mock()
            room.play_or_build(stage, True, True)
            build.assert_called_once_with(stage, True)

    def test_solid_ranking_is_separate_from_projection(self):
        previous = room.sw.INJECTOR, room.ex.INJECTOR
        try:
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder) / "data"
                room.seed(root, providers=True, projections=True)
                recipe = json.loads((root / "garden-room.json").read_text())
        finally:
            room.sw.INJECTOR, room.ex.INJECTOR = previous
        actions = {r["identifier"]:r["law"]["actionModel"]["children"]
                   for r in recipe["templates"][room.ROOM]}
        rank, = actions["room-solid-rank-"+room.W]
        self.assertEqual(rank["path"], "@SwatchHouse.room-next-solid.best")
        fields = ["field.expr", "field.extent", "rotation", "color"]
        for prefix in ("room-solid-candidate-", "room-list-", "room-display-"):
            action, = actions[prefix+room.W]
            write, labels = action["afterWrite"]
            copies = write["bindTogether"]
            self.assertEqual([m["path"] for m in copies[-4:]], fields)
            self.assertEqual([m["bindings"]["_cell_src"]["path"] for m in copies[-4:]],
                             [room.work+k for k in fields])
            expected = [] if prefix=="room-display-" else ["serial","original","listed"]
            self.assertCountEqual([m["path"] for m in copies[:-4]], [room.link+k for k in expected])
            if prefix=="room-list-":
                # gallery.serial is a dotted dynamic key, unsupported as a
                # whole-slot transfer. Selection already checked this mirror.
                serial, = (m for m in copies if m["path"]==room.link+"serial")
                self.assertEqual(serial["bindings"]["_cell_src"]["path"], room.choice+"serial")
            self.assertIn(room.link+"displayName", [m["path"] for m in labels["children"]])

    def test_orientation_ranks_metadata_and_confirms_only_on_acquisition(self):
        previous = room.sw.INJECTOR, room.ex.INJECTOR
        try:
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder) / "data"
                room.seed(root, providers=True, projections=True, orientation=True)
                recipe = json.loads((root / "garden-room.json").read_text())
                birth = json.loads((root / "laws/room-stamp/law.json").read_text())
        finally:
            room.sw.INJECTOR, room.ex.INJECTOR = previous
        templates = {r["identifier"]:r["law"] for r in recipe["templates"][room.ROOM]}
        ranking = json.dumps(templates["room-solid-rank-"+room.W]["conditionModel"])
        for key in ("gallery.edition","gallery.serial","listedAtHome","offerOrder","offerKey"):
            self.assertIn(room.work+key, ranking)
        self.assertNotIn("field.expr", ranking)
        rest = birth["law"]["actionModel"]["children"][-1]
        self.assertEqual(rest, room.cell("targetRotation","rotation","copy"))
        for prefix in ("room-solid-candidate-", "room-list-", "room-display-"):
            model = templates[prefix+room.W]["actionModel"]
            group, success = model["children"][0]["afterWrite"]
            rotation, = (a for a in group["bindTogether"] if a["path"]=="rotation")
            self.assertEqual(rotation, dict(kind=25,propertyName="copyOrientation",
                                            input=room.work+"rotation",path="rotation"))
            confirmations = [a for a in success["children"]
                             if a["path"]=="@SwatchHouse.room-exhibit-notice.unconfirmed"]
            self.assertEqual(len(confirmations), int(prefix!="room-display-"))
            for a in confirmations:
                self.assertEqual(a["operand"],room.value(False))

    def test_proof_of_later_rank_needs_readable_operands(self):
        condition = room.strictly_later("rank", "origin", "best")
        for origin in range(-1, 6):
            for rank in range(1, 6):
                for best in range(1, 6):
                    values = dict(rank=rank, origin=origin, best=best)
                    self.assertEqual(evaluate(condition, values),
                                     (rank <= origin, rank) > (best <= origin, best))
                    for missing in values:
                        self.assertFalse(evaluate(condition, {k:v for k,v in values.items() if k != missing}))

    def test_rotation_does_not_depend_on_object_order(self):
        # Exercise the authored predicate in every traversal order. The native
        # walkthrough separately checks its execution by both providers.
        condition = room.rotation_candidate("rank", "origin", "best", room.eq("empty", True))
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
