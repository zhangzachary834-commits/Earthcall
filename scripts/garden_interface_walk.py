"""Check Zach's continuing room on disposable copies with the December 27 selection fixture.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 00:57 PST.
"""
import argparse
from pathlib import Path
import tempfile

import garden_closeup_walk as browser
import garden_herbarium as leaves
import garden_one_room as one
import garden_one_room_walk as history
import garden_living_ink_walk as walk


def verify(stage, exe):
    # Each visit paints, moves history or removes works only in its own room.
    source = one.living.ROOMS/one.EDITION/"data"
    for name in ("painting", "sculpture", "history"):
        trial = stage/name
        trial.mkdir()
        root = trial/"data"
        if name == "history":
            one.begin(root)
            history.test(trial, exe)
            continue
        one.renew(source, root)
        before = one.room.inventory(root)
        if one.renew(root, root) or before != one.room.inventory(root):
            raise ValueError("Second launch would change the room")
        if name == "painting":
            browser.setup(trial)
            leaves.verify(trial, exe)
        else:
            browser.sparse(trial, exe)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=one.living.ROOMS) as temp:
        stage = Path(temp).resolve()
        verify(stage, args.probe.resolve() if args.probe else walk.build(stage/"probe"))
