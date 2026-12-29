"""Observe real Garden requests using a test Law and a pre-projection Hand.
No projection service, rendering claims or edits to the inhabited room.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 15:58 PST.
"""
from contextlib import nullcontext
from pathlib import Path
import sys
from unittest.mock import patch

import garden_closeup_walk as browser
import garden_live_stencil as live
import garden_one_room as one
from garden_closeup_walk import require
from home_exhibition_trial import all_of, eq, identity, law, put


def check(stage, exe):
    require(b"surface-projection-requested" not in exe.read_bytes(), "Use a pre-projection Hand")
    root = stage/"data"
    one.renew(one.living.ROOMS/one.EDITION/"data", root)
    browser.setup(stage)
    zone = live.saved(root, "zones", live.palette.PIXEL)
    doc = live.room.load(zone)
    status = "@"+live.STATUS+".displayName"
    # A test-only consumer checks the actual second participant. No liveTarget
    # read here. Publish a synthetic completion only for the second stone.
    for i, button in enumerate((live.CUT, "garden-stencil-round")):
        name = "test-surface-receiver-"+str(i)
        path = root/live.room.law_file(name)
        require(not path.exists() and name not in doc["lawRefs"], "Existing test receiver")
        actions = ([put(status, "First received")] if i == 0 else
                   [dict(kind=10, eventType="surface-projected", publishSubject=button)])
        observer = law(name, button, all_of(identity(button), eq("@event.object.moveKey", "garden-orbit-"+str(2*i))),
                       actions, event="surface-projection-requested")
        observer.update(injected_by=live.LAW_AGENT)
        observer["law"].update(scope=0, activation=0)
        live.room.store(path, observer)
        doc["lawRefs"].append(name)
    live.room.store(zone, doc)
    with patch.object(live, "channel", lambda *_: nullcontext(())), (stage/"route.log").open("w") as log:
        h = browser.walk.Hand(exe, stage, log)
        try:
            h.shot(stage/"home.rgba")
            for point in ((176,80), (1140,81), (96,694), (45,303)):
                h.click(*point)
            prior = h.value(status)
            h.tell("deny "+live.CUT+" imprint")
            h.click(710,28)
            require(h.value(status) == prior, "Denied capture emitted")
            h.tell("allow")
            h.click(710,28)
            require(h.value(status) == "First received", str(h.value(status)))
            h.click(830,28)
            require(h.value(status) == "Awaiting surface", "Wrong participant or stale receipt")
            h.click(147,303)
            h.click(830,28)
            require(h.value(status) == "Round restored", str(h.value(status)))
            require(h.value("@garden-orbit-0.stencilSource") == "", "Unexpected projection")
            print("PASS captured, delivered actual participants, synthetic receipt, no surface driver")
        finally:
            require(h.close() == 0, "Exit")


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
