"""Open Zach's isolated Garden Room with Earthcall's WebGPU engine (macOS).
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 22:03 PST.
"""
import argparse
import fcntl
import filecmp
import json
import os
from pathlib import Path
import shutil
import shlex
import subprocess
import tempfile
import uuid

import home_swatch_trial as sw
import home_exhibition_trial as ex
from home_exhibition_trial import all_of, button, eq, put
from home_swatch_trial import add_tool, cell, identity, law, relation, value, write, zone

REPO = Path(__file__).resolve().parents[1]
SIGN = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 22:03 PST"
ROOM, SHOP, INK = "SwatchHouse", "ShapeGarden", "BasicPixelChanger"
TEAL, NAVY, GOLD = (.085, .33, .35), (.11, .16, .24), (.58, .29, .085)
W = "__WORK__"
work = f"@{SHOP}.{W}."
link = f"@{ROOM}.room-open."
choice = f"@{SHOP}.room-show."


def seed(root, *, atelier=False):
    """Only first seeds reach here. Resume never reauthors an existing save."""
    root.mkdir()
    signature = SIGN if not atelier else (
        "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-13 15:16 PST"
        " with Gemini 4 Hydrogen / 70a22166-cb42-458f-8eb5-b20dcddbadc7")
    sw.INJECTOR = ex.INJECTOR = signature
    edition = str(uuid.uuid4())
    manifest = dict(schema=1, start=ROOM, author=sw.AUTHOR, injected_by=signature, routes=[],
                    source=SHOP, predicate="shapeGardenGenerated", templates={ROOM: [], SHOP: []})

    def declare(doc, name, target, condition, actions, event=None, *, template=False, level=False):
        record = law(name, target, all_of(identity(target), condition), actions, event=event)
        if event:
            record["law"]["scope"] = 0
        if level:
            record["law"]["activation"] = 1
        if template:
            manifest["templates"][doc["identifier"]].append(record)
        else:
            write(root, "law", name, record)
            doc["lawRefs"].append(name)

    def route(doc, handle, destination, condition=None, *, save=(), arrival="", checkpoint=False,
              template=False, event="visit-requested"):
        doc["formationRelations"].append(relation(handle, destination, "opens-view"))
        allowed = dict(kind=2, relationType="opens-view", otherId=destination)
        if condition:
            allowed = all_of(allowed, condition)
        declare(doc, handle + "-route" + ("-" + W if template else ""), handle, allowed,
                [dict(kind=10, eventType=event, publishObject=destination)],
                "object-clicked", template=template)
        manifest["routes"].append(dict(source=doc["identifier"], button=handle, destination=destination,
                                       event=event, save=list(save), arrival=arrival, checkpoint=checkpoint,
                                       release="garden-returned" if doc["identifier"] == SHOP else ""))

    valid = all_of(eq(work + "shapeGardenGenerated", True), eq(work + "gallery.edition", edition),
                   dict(kind=0, path=work + "field.expr", op=1, operand=value("")))
    shown = all_of(valid, eq(link + "listed", True), eq(link + "original", W),
                   dict(kind=0, path=link + "serial", op=0, operandPath=work + "gallery.serial"))
    selected = all_of(valid, eq(choice + "selected", W),
                      dict(kind=0, path=choice + "serial", op=0, operandPath=work + "gallery.serial"))
    scalar = dict(t="double", v=-1.0)
    copy = lambda dst, src: cell(dst, src, "copy")

    palette = zone("home-palette", [sw.data_object("home-swatch", {"ink": (.18, .38, .92)})], [], [])
    write(root, "zone", "home-palette", palette)
    home = zone(ROOM, [], [], [relation("room-form", SHOP, "displays-from")])
    home.update(being="home", primary=False, name="The Garden Room")
    button(home, "room-title", "GARDEN ROOM    /    Create a work in Shape Garden", 300, 60, 680, NAVY)
    button(home, "room-make", "Shape Garden", 188, 604, 210, TEAL)
    button(home, "room-ink", "Ink studio", 418, 604, 190, NAVY)
    button(home, "room-open", "No exhibit", 628, 604, 220, TEAL, original="", listed=False, savePending=False)
    home["world"]["objects"][-1]["authoredProperties"]["serial"] = scalar
    button(home, "room-remove", "Remove sculpture" if atelier else "Remove exhibit", 868, 604, 224, NAVY)
    home["world"]["objects"].append(dict(objectID="room-form", shapeKind=0, authors=[sw.AUTHOR],
                                           injected_by=signature, authoredProperties={
                                               "authoring.person": value(sw.AUTHOR),
                                               "authoring.firstMover": value(signature)}))
    route(home, "room-make", SHOP, arrival="workshop-opened")
    route(home, "room-ink", INK)
    route(home, "room-title", ROOM, eq(link + "savePending", True), save=[ROOM], event="save-retry-requested")
    route(home, "room-open", SHOP, shown, template=True, arrival="original-opened")
    clear = [put("@SwatchHouse.room-form.field.expr", "1"),
             put("@SwatchHouse.room-title.displayName", "GARDEN ROOM    /    Create or select a work"),
             put(link + "displayName", "No exhibit")]
    route(home, "room-remove", ROOM,
          {"kind": 4, "children": [eq(link + "listed", True), eq(link + "savePending", True)]},
          checkpoint=True, arrival="withdrawal-confirmed", event="withdrawal-requested")
    declare(home, "room-unlist", ROOM, eq(link + "listed", True),
            [put(link + "listed", False), *clear], "withdrawal-confirmed")
    declare(home, "room-reset", ROOM, identity(ROOM), clear, "zone-entered")
    # The release is tied to arrival and the exact pair left by this workshop.
    declare(home, "room-release", ROOM,
            all_of(eq("@screen-channel.output.colorPath", "@ShapeGarden.forge.panel"),
                   eq("@screen-channel.output.opacityPath", "@ShapeGarden.forge.opacity")),
            [dict(kind=14, path="@screen-channel", propertyName="output."+k)
             for k in ("colorPath", "opacityPath")], "garden-returned")
    declare(home, "room-list-"+W, ROOM, selected,
            [put(link + "original", W), copy(link + "serial", work + "gallery.serial"),
             put(link + "listed", True)], "exhibition-confirmed", template=True)
    paths = ("field.expr", "field.extent", "rotation", "color")
    same = all_of(*(dict(kind=0, path=k, op=0, operandPath=work+k) for k in paths))
    declare(home, "room-display-"+W, "room-form",
            all_of(shown, dict(kind=2, relationType="displays-from", otherId=SHOP),
                   dict(kind=5, children=[same])),
            [copy(k, work+k) for k in paths] + [put("position", (1.55 if atelier else 0, 1, 0)),
                put("@SwatchHouse.room-title.displayName", "GARDEN ROOM    /    "+W),
                put(link+"displayName", "Open "+W)], template=True, level=True)
    if atelier:
        connect_atelier(root, home, route, declare, signature)
    write(root, "home", ROOM, home)

    def garden(doc):
        if atelier:
            release_picture(doc, declare)
        # Clear Earthcall's native toolbar as well as the authored sidebar.
        for oid, ny in (("home-apply-ink", 48), ("home-apply-chip", 54), ("home-forge-chip", 48)):
            obj = next((o for o in doc["world"]["objects"] if o["objectID"] == oid), None)
            if obj is not None:
                obj["y2D"] = ny
        button(doc, "room-paint", "Repaint selected", 490, 44, 206, GOLD)
        button(doc, "room-show", "Select a solid", 712, 44, 248, TEAL, selected="")
        doc["world"]["objects"][-1]["authoredProperties"]["serial"] = scalar
        button(doc, "room-back", "Save & return Home", 976, 44, 252, NAVY)
        button(doc, "room-guide", "Create a solid, then click it to select it", 362, 654, 574, NAVY)
        # Preserve the original forge and Create actions. Record the birth
        # ordinal on the event's subject, never by walking the Object list.
        birth = law("room-stamp", SHOP, eq("shapeGardenGenerated", True),
                    [dict(kind=12, propertyName="gallery.edition", operand=value(edition)),
                     dict(kind=12, propertyName="gallery.serial", operand=scalar),
                     copy("gallery.serial", "@ShapeGarden.forge.count")], event="object-created")
        birth["law"].update(scope=0, targets=[])
        write(root, "law", "room-stamp", birth)
        doc["lawRefs"].append("room-stamp")
        select = [put(choice+"selected", W), copy(choice+"serial", work+"gallery.serial"),
                  put(choice+"displayName", "Exhibit "+W+" at Home"),
                  put("@ShapeGarden.room-guide.displayName", "Selected "+W+"    /    Choose a color, then Repaint")]
        declare(doc, "room-select-"+W, W, valid, select, "object-clicked", template=True)
        declare(doc, "room-resume-"+W, SHOP, shown, select, "original-opened", template=True)
        declare(doc, "room-brush-"+W, "room-paint", selected,
                [copy(work+"color", "@ShapeGarden.forge.color")], "object-clicked", template=True)
        declare(doc, "room-reopen-panel", SHOP, eq("forge.installed", True),
                [put("forge.enabled", True)], "zone-entered")
        route(doc, "room-show", ROOM, selected, save=[SHOP], arrival="exhibition-confirmed",
              checkpoint=True, template=True)
        route(doc, "room-back", ROOM, save=[SHOP], checkpoint=True)

    def picker(doc):
        if atelier:
            release_picture(doc, declare)
        button(doc, "room-ink-back", "Save & Home", 24, 650, 108, NAVY)
        route(doc, "room-ink-back", ROOM, save=["home-palette", INK])

    add_tool(REPO/"examples/law_line_shape_garden_bundle", root, SHOP, extend=garden)
    add_tool(REPO/"saves", root, INK, extend=picker)
    (root/"persons").mkdir()
    (root/"persons/Zach.json").write_text(json.dumps(dict(displayName="Zach", soulName="Zach",
        position=[0, 0, 6], velocity=[0, 0, 0], body=dict(shape="humanoid", height=1.8), injected_by=signature)))
    (root/"garden-room.json").write_text(json.dumps(manifest, indent=2))
    (root/"data-home.json").write_text(json.dumps(dict(schema=1, injected_by=signature)))


PICTURE = "@SwatchHouse.atelier-exhibit."


def release_picture(doc, declare):
    """The receiving Zone relinquishes only the pair belonging to this view."""
    name = doc["identifier"]
    declare(doc, "release-picture-"+name, name,
            all_of(eq("@screen-channel.output.colorPath", PICTURE+"canvas"),
                   eq("@screen-channel.output.opacityPath", PICTURE+"frame")),
            [dict(kind=14, path="@screen-channel", propertyName="output."+k)
             for k in ("colorPath", "opacityPath")], "zone-entered")


def connect_atelier(root, home, route, declare, signature):
    """Two simultaneous Home views. Only the workshop can edit its picture."""
    import author_home_neighbors as art
    from author_basic_material_color_picker import material, object_2d
    # One square of 16 x 16 cells, at 28 window points per cell. Use the
    # same normalized domain for the input Laws, artwork and Screen mask.
    u, v, w, h = 196/1280, 128/720, 448/1280, 448/720
    editor, exhibit = art.author_atelier(root, home, bounds=(u, v, w, h), direct=False)
    name = editor["identifier"]
    objects = {obj["objectID"]: obj for obj in editor["world"]["objects"]}
    frame = dict(t="scalar_field", v=dict(mode="AST", astDefinition=dict(input="u", pieces=[
        dict(mathNode=art._const_math_node(1), where=art._rect_where_node(u, v, u+w, v+h)),
        dict(mathNode=art._const_math_node(0))])))
    for doc, obj, prefix in ((home, exhibit, PICTURE),
                              (editor, objects["atelier-artwork"], "@PixelAtelier.atelier-artwork.")):
        obj["authoredProperties"]["frame"] = frame
        zone_id = doc["identifier"]
        declare(doc, "show-picture-"+zone_id, zone_id, identity(zone_id),
                [dict(kind=12, path="@screen-channel", propertyName="output."+key,
                      operand=value(prefix+prop)) for key, prop in
                 (("colorPath", "canvas"), ("opacityPath", "frame"))], "zone-entered")
    button(home, "room-atelier", "Edit painting", 86, 60, 192, TEAL)
    route(home, "room-atelier", name)
    # Material-backed controls are outside the artwork field. Hydrogen's
    # original palette and history use normalized inputs, so keep their hits.
    for handle, obj in objects.items():
        if not obj.get("faceColors"):
            continue
        paint = handle+"-paint"
        obj["materialId"] = paint
        rgb = obj["faceColors"][0]
        if handle == "atelier-close":
            obj["authoredProperties"]["displayName"] = value("Save & Home")
            rgb = TEAL
            obj["faceColors"] = [list(rgb) for _ in range(6)]
        editor["materials"].append(dict(material(paint, color=rgb), authors=[sw.AUTHOR],
                                        injected_by=signature))
    button(editor, "atelier-label", "PIXEL ATELIER    /    16 x 16", 196, 60, 448, NAVY)
    button(editor, "atelier-hint", "Choose ink, then paint a cell", 692, 128, 338, TEAL)
    button(editor, "atelier-ink-label", "Current ink", 692, 270, 182, NAVY)
    # Read the actual brush, including after a restart or an eraser selection.
    # This indicator never carries a second, independently writable brush.
    chip = object_2d("atelier-chip", 890, 270, 140, 44, "", z=46,
                     properties={"pickPriority": dict(t="double", v=-1.0),
                                 "authoring.person": value(sw.AUTHOR), "authoring.firstMover": value(signature)})
    chip.update(authors=[sw.AUTHOR], injected_by=signature)
    editor["world"]["objects"].append(chip)
    channels = {f"color.{lane}": f"@PixelAtelier.atelier-artwork.brush.astDefinition.pieces.0."
                f"mathNode.children.{i}.scalarForm.terms.0.c" for i, lane in enumerate("rgb")}
    declare(editor, "atelier-current-ink", "atelier-chip",
            dict(kind=5, children=[all_of(*(dict(kind=0, path=k, op=0, operandPath=v)
                                            for k, v in channels.items()))]),
            [cell(k, v, "copy") for k, v in channels.items()], level=True)
    button(editor, "atelier-save-hint", "Save & Home keeps this painting", 692, 502, 338, NAVY)
    route(editor, "atelier-close", ROOM, save=[name])
    write(root, "zone", name, editor)


def build(stage, verify):
    # Reuse the exact configured app objects, flags and libraries. Only the
    # entry point differs. Neither install nor replace the engine executable.
    build_dir = REPO / "build"
    target = build_dir / "CMakeFiles/earthcall_webgpu.dir"
    src = REPO / "scripts/garden_room_main.cpp"
    exe = stage / ("walk" if verify else "GardenRoom")
    obj = exe.with_suffix(".o")
    with (stage/"build.log").open("w") as log:
        def run(command):
            subprocess.run(command, cwd=build_dir, check=True, stdout=log, stderr=subprocess.STDOUT)
        run(["cmake", "--build", ".", "--target", "earthcall_webgpu", "-j6"])
        if not verify and exe.exists() and all(p.stat().st_mtime_ns < exe.stat().st_mtime_ns
                for p in (src, build_dir/"earthcall_webgpu", target/"flags.make", target/"link.txt")):
            return exe
        flags = dict(line.split(" = ", 1) for line in (target/"flags.make").read_text().splitlines()
                     if " = " in line)
        run(["/usr/bin/c++", *shlex.split(flags["CXX_DEFINES"]), *shlex.split(flags["CXX_INCLUDES"]),
             *shlex.split(flags["CXX_FLAGS"]), *(["-DGARDEN_ROOM_VERIFY"] if verify else []),
             "-c", str(src), "-o", str(obj)])
        link = shlex.split((target/"link.txt").read_text())
        link[next(i for i, arg in enumerate(link) if arg.endswith("/src/entry.cpp.o"))] = str(obj)
        link[link.index("-o")+1] = str(exe)
        run(link)
    return exe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prepare", action="store_true", help="Build and seed only")
    mode.add_argument("--verify", action="store_true", help="Exercise a separate disposable copy")
    mode.add_argument("--verify-safety", action="store_true", help="Exercise Pass 3 save, entry, link, and scale checks")
    parser.add_argument("--atelier", action="store_true", help="Use the separate Garden Room with Pixel Atelier")
    args = parser.parse_args()
    parent = REPO/"scratch/capture-verification"
    parent.mkdir(parents=True, exist_ok=True)
    verify_mode = args.verify or args.verify_safety
    if args.atelier and args.verify_safety:
        parser.error("The safety suite targets the original Garden Room layout")
    room_dir = "garden-room-atelier-v1" if args.atelier else "garden-room-v1"
    stage = Path(tempfile.mkdtemp(prefix="garden-check-", dir=parent)) if verify_mode else parent/room_dir
    print(stage, flush=True)
    stage.mkdir(exist_ok=True)
    if stage.resolve() != stage:
        raise SystemExit("Refusing a redirected trial directory")
    with (stage/".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("The Garden Room is already running")
        (stage/"AGENTS.md").write_text("Isolated Garden Room trial. No inhabited saves.\n")
        (stage/"saves").mkdir(exist_ok=True)
        for name in ("src", "imgui"):
            if not (stage/name).exists():
                (stage/name).symlink_to(REPO/name, target_is_directory=True)
        exe = build(stage, verify_mode)
        data = stage/"data"
        if not data.exists():
            with tempfile.TemporaryDirectory(dir=stage) as fresh:
                initial = Path(fresh)/"data"
                seed(initial, atelier=args.atelier)
                initial.rename(data)
        elif (not (data/"garden-room.json").is_file() or data.is_symlink()
              or any(p.is_symlink() for p in data.rglob("*"))):
            raise SystemExit("Unexpected trial contents. Preserving them untouched.")
        elif not args.prepare:
            shutil.copytree(data, stage/("before-"+str(uuid.uuid4())))
        if args.prepare:
            return
        env = {k: v for k, v in os.environ.items() if not k.startswith("EARTHCALL_")}
        def run_phase(exe_path, substage, phase, log_name=None):
            log_path = stage/((log_name or phase or "session")+".log")
            print("Session log", log_path, flush=True)
            with log_path.open("w") as log:
                subprocess.run([str(exe_path), phase], cwd=substage, env=dict(env, EARTHCALL_DATA=str(substage/"data")),
                               check=True, timeout=120 if verify_mode else None, stdout=log,
                               stderr=subprocess.STDOUT, pass_fds=(lock.fileno(),))
            print((log_name or phase or "Trial")+" finished", flush=True)

        def make_substage(name, *, copy_from=None):
            sub = stage / name
            sub.mkdir(exist_ok=True)
            (sub/"AGENTS.md").write_text("Isolated Garden Room sub-trial. No inhabited saves.\n")
            (sub/"saves").mkdir(exist_ok=True)
            for link_name in ("src", "imgui"):
                if not (sub/link_name).exists():
                    (sub/link_name).symlink_to(REPO/link_name, target_is_directory=True)
            if copy_from is not None:
                shutil.copytree(copy_from, sub/"data")
            else:
                seed(sub/"data")
            return sub

        if args.verify_safety:
            # 1. Pre-switch, second-write, withdrawal + retry in one root.
            run_phase(exe, stage, "safety-write-failures")
            # 2. Failed second write & withdrawal verified on reopen from disk.
            s2 = make_substage("disk-check")
            run_phase(exe, s2, "safety-second-write-disk")
            run_phase(exe, s2, "safety-reopen-prior")
            run_phase(exe, s2, "safety-withdraw-disk")
            run_phase(exe, s2, "safety-reopen-withdrawn-prior")
            # 3. Entry failure (missing BasicPixelChanger law).
            s_entry = make_substage("entry-fail")
            shutil.rmtree(s_entry / "data/laws/law-basic-pixel-changer")
            run_phase(exe, s_entry, "safety-entry-fail")
            # 4. Link failure cases (missing source, reused serial, duplicate ID, missing predicate).
            s_base = make_substage("link-base")
            run_phase(exe, s_base, "choose", "link-seed")
            chosen_id = (s_base / "chosen.txt").read_text().split()[0]
            for case in ("missing", "reused-serial", "duplicate", "missing-predicate"):
                sc = make_substage(f"link-{case}", copy_from=s_base/"data")
                dc = sc / "data"
                garden_doc = sw.tool_document(dc / "zones/ShapeGarden")
                objs = garden_doc["world"]["objects"]
                if case == "missing":
                    garden_doc["world"]["objects"] = [o for o in objs if o["objectID"] != chosen_id]
                elif case == "reused-serial":
                    for o in objs:
                        if o["objectID"] == chosen_id:
                            o["authoredProperties"]["gallery.serial"] = {"t": "double", "v": 999.0}
                elif case == "duplicate":
                    dup = next(o for o in objs if o["objectID"] == chosen_id)
                    garden_doc["world"]["objects"].append(json.loads(json.dumps(dup)))
                elif case == "missing-predicate":
                    for o in objs:
                        if o["objectID"] == chosen_id:
                            o["authoredProperties"].pop("shapeGardenGenerated", None)
                for stale in ("zone.ecform", "zone.ecsave"):
                    sp = dc / "zones/ShapeGarden" / stale
                    if sp.exists():
                        sp.unlink()
                (dc / "zones/ShapeGarden/zone.json").write_text(json.dumps(garden_doc, indent=2))
                phase_name = "safety-link-duplicate" if case == "duplicate" else "safety-link-unavailable"
                run_phase(exe, sc, phase_name, f"link-{case}")
            # 5. Repeated entry law count & per-birth template rebuild scaling.
            s_scale = make_substage("scale")
            run_phase(exe, s_scale, "safety-repeat-and-scale")
            print("\n".join((stage / "safety-repeat-and-scale.log").read_text().splitlines()[-6:]))
            return

        if args.verify and args.atelier:
            for phase in ("paint", "repaint", "revisit"):
                run_phase(exe, stage, phase)
            for before, after in (("together", "repaint-home"), ("repainted", "revisit-home")):
                if not filecmp.cmp(stage/(before+".png"), stage/(after+".png"), shallow=False):
                    raise SystemExit(f"Painting or sculpture changed between {before} and {after}")
            print("Both side-by-side Home views survived restart byte for byte")
            return
        for phase in (["choose", "edit", "remove", "return"] if args.verify else [""]):
            run_phase(exe, stage, phase)
        if args.verify:
            for a, b in (("listed", "restored"), ("removed", "reopened")):
                if not filecmp.cmp(stage/(a+".png"), stage/(b+".png"), shallow=False):
                    raise SystemExit(f"Viewport changed across restart between {a} and {b}")
            print("Both Home frames matched byte for byte across restart")


if __name__ == "__main__":
    main()
