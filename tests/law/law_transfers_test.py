"""Authoring contracts. Native admission is exercised by action_model_test.

Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 15:36 PST.
"""
import doctest
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]
import author_chess_conservatory as conservatory
import author_cross_zone_chess_study as study
import garden_room
from law_transfers import bind_together, cell, screen_handoff


class Transfers(unittest.TestCase):
    def test_guide(self):
        result = doctest.testfile(str(ROOT / "docs/architecture/law/GROUPED_PROPERTY_TRANSFERS.md"),
                                  module_relative=False)
        self.assertGreater(result.attempted, 0)
        self.assertEqual(result.failed, 0)

    def test_screen_paths_are_sources_and_omissions_are_preserved(self):
        args = ("view", "@producer.work.field")
        bare = screen_handoff(*args, color_from="nextColor")
        self.assertEqual(bare, {"kind": 5, "bindTogether": [
            cell(*args, "weak"), cell("@screen-channel.output.colorPath", "nextColor", "copy")]})
        full = screen_handoff(*args, color_from="nextColor", time_from="nextTime", opacity_from="nextMask")
        self.assertEqual([(a["path"], a["bindings"]["_cell_src"]["path"]) for a in full["bindTogether"]],
                         [args, ("@screen-channel.output.opacityPath", "nextMask"),
                          ("@screen-channel.output.timePath", "nextTime"),
                          ("@screen-channel.output.colorPath", "nextColor")])

    def test_reject_malformed_or_ambiguous_declarations(self):
        write = cell("a", "b", "copy")
        for invalid in [(), (write, write), (write, cell("b", "c", "copy")),
                        (cell("a", "a", "weak"),), (cell("a", "@event.subject.x", "copy"),),
                        (cell("a", "@viaZone(source).work.field", "weak"),),
                        (dict(write, function={}),), ({"kind": 14},)]:
            with self.subTest(group=invalid), self.assertRaises(ValueError):
                bind_together(*invalid)
        for args in [("", "b", "weak"), ("a", " ", "copy"), ("a", "b", "typo")]:
            with self.assertRaises(ValueError):
                cell(*args)
        with self.assertRaises(ValueError):
            bind_together(write, then={"kind": 10})

    def test_repeated_inputs_and_independent_results(self):
        group = bind_together(cell("left", "source", "weak"), cell("right", "source", "share"))
        self.assertEqual(len(group["bindTogether"]), 2)
        self.assertNotIn("afterWrite", group)
        group["bindTogether"][0]["bindings"]["_cell_src"]["mode"] = "copy"
        self.assertEqual(group["bindTogether"][1]["bindings"]["_cell_src"]["mode"], "share")

    def test_two_workshops(self):
        selection = garden_room.selection_group(["canvas", "undo"])["bindTogether"]
        self.assertEqual([a["bindings"]["_cell_src"]["mode"] for a in selection],
                         ["share", "share", "copy", "copy", "copy"])
        self.assertEqual(study.cell("x", "y", "weak"), cell("x", "y", "weak"))
        archives = [l["law"]["actionModel"] for l in conservatory.build_laws()
                    if l["identifier"].startswith("law-conservatory-archive-")]
        self.assertEqual(len(archives), len(conservatory.VARIANTS))
        for archive in archives:
            group, continuation = archive["afterWrite"]
            self.assertTrue(group["bindTogether"])
            self.assertTrue(all(a["bindings"]["_cell_src"]["mode"] == "copy"
                                for a in group["bindTogether"]))
            self.assertEqual(continuation["children"][-1]["eventType"], "folio-archived")


if __name__ == "__main__":
    unittest.main()
