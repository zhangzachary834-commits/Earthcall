"""Measure Living Ink v1 on disposable copies of a closed room's data directory.

Run after building earthcall_webgpu on macOS. The 16x16 layout coordinates
exercise input paths. This measures neither presentation nor stroke correctness.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-26 12:51 PST
"""
import argparse
from pathlib import Path
import shutil
import statistics
import tempfile
import time

import garden_continuity as room
import garden_living_ink_walk as walk
import garden_radiance as radiance


def isolate(data, variant):
    if variant == "full":
        return
    for name in ("homes/SwatchHouse/home.ecform", "zones/PixelAtelier/zone.ecform"):
        path = data/name
        doc = room.load(path)
        groups = [(doc, "spatialFields")]
        if variant == "without-scene":
            groups.extend([(doc, "materials"), (doc["world"], "objects")])
        for parent, key in groups:
            parent[key] = [item for item in parent[key] if not radiance.ours(item)]
        room.store(path, doc)


def measure(hand):
    def frames(label):
        samples = hand.ask("ticks")
        print(label, "first and warm median ms", round(samples[0], 2),
              round(statistics.median(samples[6:]), 2), flush=True)

    def clicks(label, points, expected):
        rows = []
        for x, y in points:
            hand.ask("cost")
            start = time.perf_counter()
            refusal = hand.click(x, y, settle=0)
            elapsed = (time.perf_counter() - start) * 1000
            mean, peak = hand.ask("cost")
            if hand.ask("zone") != expected or refusal not in (
                    "", "click-without-route-request", "no-request-and-no-click"):
                raise RuntimeError((label, refusal, hand.ask("zone")))
            rows.append((elapsed, mean * 4, peak))
            hand.frames(6)
        print(label, "median ms for input, observe+Laws, peak observe+Law frame",
              *(round(statistics.median(col), 2) for col in zip(*rows)), flush=True)

    if hand.ask("zone") != "SwatchHouse":
        raise ValueError("Expected Living Ink v1 starting at SwatchHouse")
    frames("Home")
    clicks("Edit", [(176, 80)], "PixelAtelier")
    frames("Atelier")
    clicks("Swatch", [(110, 177), (110, 218)] * 5, "PixelAtelier")
    frames("After swatch")
    clicks("Pixel", [(220 + 28*i, 142) for i in range(10)], "PixelAtelier")
    frames("After pixel")
    clicks("Save and Home", [(1140, 610)], "SwatchHouse")
    clicks("Reopen", [(176, 80)], "PixelAtelier")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("variants", nargs="*", default=["full"])
    args = parser.parse_args()
    if set(args.variants) - {"full", "without-fields", "without-scene"}:
        parser.error("Choose full, without-fields or without-scene")
    source = args.data.resolve(strict=True)
    if any(p.is_symlink() for p in source.rglob("*")):
        parser.error("Use a standalone snapshot without symlinks")
    before = room.inventory(source)
    with tempfile.TemporaryDirectory() as folder:
        exe = walk.build(Path(folder)/"host")
        for variant in args.variants:
            print(variant, flush=True)
            with tempfile.TemporaryDirectory(dir=folder) as stage:
                root = Path(stage).resolve()
                (root/"saves").mkdir()
                (root/"AGENTS.md").write_text("Disposable latency test")
                for name in ("src", "imgui"):
                    (root/name).symlink_to(walk.REPO/name)
                data = shutil.copytree(source, root/"data")
                if room.inventory(data) != before:
                    raise RuntimeError("Source changed during copy")
                isolate(data, variant)
                hand = walk.Hand(exe, root, None)
                try:
                    measure(hand)
                finally:
                    hand.close()
    if room.inventory(source) != before:
        raise RuntimeError("Source changed during measurement")


if __name__ == "__main__":
    main()
