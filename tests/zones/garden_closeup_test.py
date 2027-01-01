"""Zach's sparse gallery order, including cursors between surviving works.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 16:41 PST.
The native companion is scripts/garden_closeup_walk.py --sparse.
"""
from itertools import permutations
import operator
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from garden_closeup import better_serial


def evaluate(node, values):
    if node['kind'] in (3, 4):
        combine = all if node['kind'] == 3 else any
        return combine(evaluate(child, values) for child in node['children'])
    assert node['kind'] == 0
    compare = (operator.eq, operator.ne, operator.lt, operator.le, operator.gt, operator.ge)[node['op']]
    rhs = values[node['operandPath']] if 'operandPath' in node else node['operand']['v']
    return compare(values[node['path']], rhs)


class SculptureOrder(unittest.TestCase):
    def test_sparse_order_does_not_depend_on_registration_order(self):
        for forward in (False, True):
            rule = better_serial('rank','cursor','best',forward)
            for cursor in (-1, 1, 2, 3, 4, 8, 11, 59, 60, 1000):
                for works in [(), (3,), (3,11,59), (1,3,8,59)]:
                    order = sorted(works, reverse=not forward)
                    ahead = [n for n in order if (n > cursor if forward else n < cursor)]
                    expected = (ahead or order or [0])[0]
                    for sequence in permutations(works):
                        best = 0
                        for rank in sequence:
                            if evaluate(rule, dict(cursor=cursor, rank=rank, best=best)):
                                best = rank
                        self.assertEqual(best, expected, (forward, cursor, sequence))


if __name__ == '__main__':
    unittest.main()
