"""Zach's button insertion question. Codex / GPT-6.3 Astra /
01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 15:52 PST
"""
import unittest
from author_button_layout import arrange


class TestPlacement(unittest.TestCase):
    def grid(self, names, **kwargs):
        return arrange(names, (10, 20, 64, 44), columns=2, rows=2, **kwargs)

    def test_flow_wraps_in_order(self):
        before = self.grid("ac")
        after = self.grid("abc")
        self.assertEqual(before["a"], after["a"])
        self.assertEqual(before["c"], after["b"])
        self.assertEqual(after["c"], (10, 44, 30, 20))

    def test_fixed_leaves_neighbors(self):
        cells = {"a": 0, "c": 2}
        before = self.grid("ac", mode="fixed", cells=cells)
        after = self.grid("abc", mode="fixed", cells=dict(cells, b=1))
        self.assertEqual(before, {k: after[k] for k in before})

    def test_refusal(self):
        for keys, values in (("ab", dict(a=1, b=1)), ("ab", dict(a=1)), ("a", dict(a=4))):
            with self.assertRaises(ValueError):
                self.grid(keys, mode="fixed", cells=values)
        for keys in ("abcde", "aa"):
            with self.assertRaises(ValueError):
                self.grid(keys)


if __name__ == "__main__":
    unittest.main()
