"""Zach's Button Garden. Sample emitted field data independently of the plate compiler.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 00:58 PST.
"""
import base64
from functools import partial
import operator
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"scripts"))
import garden_interface as garden
import garden_layouts as layouts
import garden_mosaic as mosaic
import garden_mosaic_pages as pages
import garden_mosaic_geometry as geometry


def evaluate(node, uv):
    op = node["op"]
    if op == 0:
        return node["scalarForm"]["terms"][0]["c"]
    if op == 1:
        return uv[node["var"]]
    operation = {4: operator.add, 5: operator.sub, 6: operator.mul, 25: abs}[op]
    return operation(*(evaluate(child, uv) for child in node["children"]))


class Controls(unittest.TestCase):
    def test_alpha_and_eligibility(self):
        for field in [layouts.stone, layouts.nib, garden.cartouche, *(partial(garden.ribbon, direction=d) for d in (-1, 0, 1)),
                      *(partial(garden.orbit, top=t) for t in (True, False)),
                      *(partial(garden.herb.leaf, left=t) for t in (True, False))]:
            with self.subTest(field=field):
                w, h = 48, 28
                if field in (layouts.nib, layouts.stone):
                    texture = layouts.pigment_plate(w, h, field)
                elif getattr(field, "func", None) == garden.herb.leaf:
                    texture = garden.herb.plate(w, h, field.keywords["left"])
                else:
                    texture = garden.enamel(w, h, (.1, .2, .3), field)
                props = {}
                obj = dict(objectID="sample", authoredProperties=props)
                doc = dict(world=dict(objects=[obj]), materials=[])
                garden.dress(doc, "sample", field, texture, [1., 1., 1.])
                ast = props["interaction.region"]["v"]["astDefinition"]["pieces"][0]["mathNode"]
                alpha = base64.b64decode(doc["materials"][0]["faceTextures"][0]["pixelsB64"])[3::4]
                self.assertEqual(set(alpha), {0, 255})
                self.assertEqual(alpha, bytes(255 if evaluate(ast, {"u": (i+.5)/w, "v": (j+.5)/h}) <= 0
                                              else 0 for j in range(h) for i in range(w)))
                with self.assertRaisesRegex(ValueError, "Existing authored"):
                    garden.dress(doc, "sample", field, texture, [1., 1., 1.])

    def test_only_the_legacy_box_is_retired(self):
        def box():
            return garden._pointer_in_rect(.84, .153, .945, .247)
        old = box()
        enabled = garden.palette.eq("canUndo", True)
        model = dict(kind=3, children=[old, enabled])
        record = {"law": {"conditionModel": model}}
        garden.follow_press(record, "atelier-undo", box())
        self.assertEqual(model["children"], [
            dict(kind=3, children=box()["children"][:3]+[
                garden.palette.eq("@interaction-channel.pressedId", "atelier-undo")]), enabled])
        for children in ([enabled], [box(), box()], [garden._pointer_in_rect(.1, .1, .2, .2)]):
            model["children"] = children
            with self.assertRaisesRegex(ValueError, "pointer conditions"):
                garden.follow_press(record, "atelier-undo", box())

    def test_palette_seats_leave_canvas_and_neighbors_clear(self):
        for coords in (layouts.strip, layouts.bearings):
            seats = [coords(i) for i in range(13)]
            for index, (x, y, w, h) in enumerate(seats):
                if coords == layouts.strip:
                    self.assertLessEqual(y+h, 60)
                    self.assertTrue(190 <= x and x+w < 1075)
                else:
                    self.assertTrue(18 <= x and x+w <= 174 and 275 <= y and y+h < 638)
                for a, b, aw, ah in seats[:index]:
                    if coords == layouts.bearings:
                        # Diagonal neighbors have overlapping bounding boxes.
                        # Even the full inscribed disks must have a clear gap.
                        self.assertGreater((x-a)**2+(y-b)**2, w*w)
                    else:
                        self.assertTrue(x+w <= a or a+aw <= x or y+h <= b or b+ah <= y)

    def test_mosaic_reservations_and_clearance(self):
        seats = [mosaic.seat(i) for i in range(21)]
        self.assertEqual(len(set(mosaic.START)), 13)
        self.assertEqual(len(set(seats)-{seats[i] for i in mosaic.START}), 8)
        for i, (x, y) in enumerate(seats):
            self.assertTrue(22 <= x and x+42 <= 170 and 268 < y and y+42 < 638)
            for a, b in seats[:i]:
                self.assertTrue(abs(x-a) >= 42 or abs(y-b) >= 42)

    def test_empty_ring_matches_stone_and_halo_leaves_center_open(self):
        def alpha(highlight):
            return base64.b64decode(mosaic.socket(highlight=highlight)["pixelsB64"])[3::4]
        ring, halo = alpha(False), alpha(True)
        self.assertEqual(len(ring), 84*84)
        self.assertEqual(halo[42*84+42], 0)
        self.assertIn(255, halo)
        for i, opacity in enumerate(ring):
            self.assertEqual(bool(opacity), layouts.stone((i%84+.5)/84, (i//84+.5)/84) <= 0)

    def test_page_seeds_keep_custom_positions_and_are_independent(self):
        def point(i):
            x, y = mosaic.seat(i)
            return dict(seatX=mosaic.number(x), seatY=mosaic.number(y))
        stones = [point(i) for i in reversed(mosaic.START)]
        pages.seed_positions(stones)
        for stone in stones:
            for page in pages.PAGES:
                for axis in "XY":
                    self.assertEqual(stone["seat"+page+axis], stone["seat"+axis])
                    self.assertIsNot(stone["seat"+page+axis], stone["seat"+axis])
        for invalid in [[point(4), point(4)], [point(21)], [dict(point(1), seat1X=mosaic.number(1))]]:
            with self.assertRaises(ValueError):
                pages.seed_positions(invalid)

    def test_page_switch_groups_all_seats_and_no_pigments(self):
        for old in pages.PAGES:
            for new in pages.PAGES:
                if old == new:
                    continue
                for axes in ("XY", "XYWH"):
                    group = pages.exchange([str(i) for i in range(13)], old, new, axes=axes)
                    backup, after = group["afterWrite"]
                    install, = after["children"]
                    self.assertEqual(len(backup["bindTogether"]), 13*len(axes))
                    self.assertEqual(len(install["bindTogether"]), 13*len(axes)+5)
                    for key in ("swatchColor", "brush", "canvas", "shown"):
                        self.assertNotIn(key, str(group))

    def test_resize_recognizes_native_saved_displacement_only(self):
        gate = geometry.either(geometry.compare("x2D", 1, "seatX"),
                               geometry.compare("y2D", 1, "seatY"))
        self.assertTrue(geometry.original_displacement(gate))
        for child in gate["children"]:
            child["operand"] = {"t": "none"}
        self.assertTrue(geometry.original_displacement(gate))
        gate["children"][0]["operand"] = mosaic.number(0)
        self.assertFalse(geometry.original_displacement(gate))
        gate["children"][0].update(operand={"t": "none"}, operandPath="customX")
        self.assertFalse(geometry.original_displacement(gate))

    def test_mosaic_resize_preserves_center_and_stops_at_rest(self):
        for axis, size, shape in (("X", "W", "shape.width2D"), ("Y", "H", "shape.height2D")):
            gates, writes = geometry.centered_axis(axis, size, shape)
            self.assertEqual(writes[1]["path"], shape)
            mismatch = gates[0]["function"]["pieces"][0]["mathNode"]
            offset = writes[0]["function"]["pieces"][0]["mathNode"]
            for origin in (24, 75, 282, 582):
                for extent in range(geometry.MINIMUM, geometry.FULL+1, geometry.STEP):
                    values = dict(origin=origin, extent=extent)
                    coord = evaluate(offset, values)
                    self.assertEqual(coord+extent/2, origin+21)
                    self.assertGreaterEqual(coord, origin)
                    self.assertLessEqual(coord+extent, origin+42)
                    self.assertLess(evaluate(mismatch, dict(values, actual=coord)), gates[0]["lo"]["v"])
                    self.assertGreater(evaluate(mismatch, dict(values, actual=coord+1)), gates[0]["lo"]["v"])

    def test_opposed_openings(self):
        for u in (.05, .5, .95):
            for y in (.1, .5, .9):
                self.assertAlmostEqual(garden.ribbon(u, y, 1), garden.ribbon(1-u, y, -1))
                self.assertAlmostEqual(garden.orbit(u, y, True), garden.orbit(u, 1-y, False))
        self.assertGreater(garden.orbit(.5, .9, True), 0)
        self.assertGreater(garden.ribbon(.05, .5, 1), 0)
        self.assertLess(garden.ribbon(.95, .5, 1), 0)


if __name__ == "__main__":
    unittest.main()
