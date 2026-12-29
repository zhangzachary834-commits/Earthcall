"""Open Zach's isolated Garden Room with Earthcall's WebGPU engine (macOS).
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 22:03 PST.
"""
import argparse
import fcntl
import hashlib
import re
import filecmp
import json
import os
from pathlib import Path
import shutil
import shlex
import subprocess
import tempfile
import uuid
import zlib

import home_swatch_trial as sw
import home_exhibition_trial as ex
from home_exhibition_trial import all_of, button, eq, put
from law_projections import observe_then, source_match
from law_transfers import bind_together, cell, screen_handoff
from home_swatch_trial import add_tool, identity, law, relation, value, write, zone

REPO = Path(__file__).resolve().parents[1]
SIGN = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 22:03 PST"
ROOM, SHOP, INK = "SwatchHouse", "ShapeGarden", "BasicPixelChanger"
TEAL, NAVY, GOLD = (.085, .33, .35), (.11, .16, .24), (.58, .29, .085)
W = "__WORK__"
work = f"@{SHOP}.{W}."
link = f"@{ROOM}.room-open."
choice = f"@{SHOP}.room-show."


def rotation_candidate(rank, cursor, best, empty):
    """Prefer the lowest rank above the cursor, then wrap to the lowest rank."""
    import author_home_neighbors as art
    above = dict(kind=0,path=rank,op=4,operandPath=cursor)
    best_above = dict(kind=0,path=best,op=4,operandPath=cursor)
    earlier = dict(kind=0,path=rank,op=2,operandPath=best)
    return art._any(empty,all_of(above,art._not(best_above)),
                        all_of(above,best_above,earlier),
                        all_of(art._not(above),art._not(best_above),earlier))


def strictly_later(rank, cursor, best):
    """Positive evidence only. A failed comparison cannot prove a loss."""
    from author_home_neighbors import _any
    def compare(left, op, right):
        return dict(kind=0,path=left,op=op,operandPath=right)
    above = compare(rank,4,cursor)
    wrapped = compare(rank,3,cursor)
    best_above = compare(best,4,cursor)
    best_wrapped = compare(best,3,cursor)
    later = compare(rank,4,best)
    return _any(all_of(best_above,wrapped), all_of(best_above,above,later),
                all_of(best_wrapped,wrapped,later))


def seed(root, *, atelier=False, exhibition=False, pair=False, gallery=False, source=None, collection=False, pinning=False, coherent=False, compact=False, deferred=False, archived=False, discovery=False, live=False, rotation=False, providers=False, scoped=False, catalogs=False, projections=False, orientation=False, checked=False, distinct=False, recheck=False):
    """Only first seeds reach here. Resume never reauthors an existing save."""
    root.mkdir()
    signature = SIGN if not atelier else (
        "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-18"
        " with Gemini 4 Hydrogen / 70a22166-cb42-458f-8eb5-b20dcddbadc7")
    if pair:
        signature += " / two paintings 2026-12-19"
    if gallery:
        signature += " / gallery 2026-12-20"
    if collection:
        signature += " / collection 2026-12-20"
    if pinning:
        signature += " / independent pins 2026-12-20"
    if coherent:
        signature += " / coherent selection 2026-12-20"
    if compact:
        signature += " / compact history 2026-12-20"
    if deferred:
        signature += " / on-demand field decoding 2026-12-21"
    if archived:
        signature += " / disk-backed fields 2026-12-21"
    if discovery:
        signature += " / authored offers 2026-12-21"
    if live:
        signature += " / live workshop offer 2026-12-21"
    if rotation:
        signature += " / independent listings 2026-12-21"
    if providers:
        signature += " / two live providers 2026-12-22"
    if scoped:
        signature += " / scoped providers 2026-12-22"
    if catalogs:
        signature += " / declared collections 2026-12-22"
    if projections:
        signature += " / grouped native projections 2026-12-22"
    if orientation:
        signature += " / orientation and exhibit feedback 2026-12-22"
    if checked:
        signature += " / checked listing search 2026-12-22"
    if distinct:
        signature += " / distinct contributions v21 2026-12-22"
    if recheck:
        if not distinct:
            raise ValueError("Recheck requires distinct participation")
        signature += " / rechecked listings v22 2026-12-22"
    sw.INJECTOR = ex.INJECTOR = signature
    edition = str(uuid.uuid4())
    manifest = dict(schema=4 if exhibition else 1, start=ROOM, author=sw.AUTHOR, injected_by=signature, routes=[],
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
              template=False, event="visit-requested", confirm=None):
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
        if confirm:
            manifest["routes"][-1]["requireEvent"] = confirm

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
    button(home, "room-make", "Add sculpture" if gallery else "Shape Garden", 188, 604, 210, TEAL)
    button(home, "room-ink", "Ink studio", 418, 604, 190, NAVY)
    button(home, "room-open", "No exhibit", 628, 604, 220, TEAL, original="", listed=False, savePending=False)
    home["world"]["objects"][-1]["authoredProperties"]["serial"] = scalar
    paths = ("field.expr", "field.extent", "rotation", "color")
    display = [put("position", (1.55 if atelier else 0, 1, 0)),
               put("@SwatchHouse.room-title.displayName", "GARDEN ROOM    /    "+W),
               put(link+"displayName", "Open "+W)]
    connected = dict(kind=2, relationType="displays-from", otherId=SHOP)
    notice = "@SwatchHouse.room-exhibit-notice."
    attempt = []
    if orientation:
        # The message reports the outcome, never a guessed policy cause.
        button(home,"room-exhibit-notice","Could not exhibit solid",-400,535,316,NAVY,unconfirmed=False)
        for on in (True,False):
            declare(home,"room-notice-"+str(on).lower(),"room-exhibit-notice",eq("unconfirmed",on),
                    [dict(kind=0,path="x2D",operand=dict(t="float",v=704. if on else -400.))],level=True)
        attempt = [put(notice+"unconfirmed",True)]

    def project(*metadata):
        visuals = [dict(kind=25,propertyName="copyOrientation",input=work+k,path=k)
                   if orientation and k=="rotation" else copy(k,work+k) for k in paths]
        group = dict(kind=5,bindTogether=[*metadata,*visuals])
        # Refreshing a previous work cannot confirm a new request.
        success = [*display,put(notice+"unconfirmed",False)] if orientation and metadata else display
        return [dict(kind=5,afterWrite=[group,dict(kind=5,children=success)])]

    if providers:
        # The selected exhibit survives an empty sweep. Only the working rank resets.
        button(home,"room-next-solid","Next solid",1108,604,150,GOLD)
        home["world"]["objects"][-1]["authoredProperties"].update(origin=scalar,best=scalar)
        selector = "@SwatchHouse.room-next-solid."
        route(home,"room-next-solid",ROOM,checkpoint=True,event="solid-next-requested",
              arrival="solid-next-started")
        sweep = [copy(selector+"origin",link+"serial"),dict(kind=0,path=selector+"best",operand=scalar),
                 dict(kind=10,eventType="solid-listings-requested",publishSubject=ROOM)]
        if projections:
            # Only the winner may publish. A denied winner cannot be replaced
            # by an intermediate candidate just because it was enumerated first.
            sweep.append(dict(kind=10,eventType="solid-search-completed",publishSubject="room-form"))
        if checked:
            one = dict(t="double",v=1.)
            home["world"]["objects"][-1]["authoredProperties"].update(
                emptyRank=scalar, winnerUnit=one, accounted=scalar)
            reset = dict(kind=5,bindTogether=[copy(selector+"origin",link+"serial"),
                copy(selector+"best",selector+"emptyRank"),copy(selector+"accounted",selector+"winnerUnit")])
            # Only a completed reset may dispatch the search stages. In
            # particular a denied reset cannot reuse last click's result.
            phases = [sweep[2],dict(kind=10,eventType="solid-ranking-finished",publishSubject=ROOM),sweep[3]]
            if recheck:
                home["world"]["objects"][-1]["authoredProperties"].update(
                    rechecked=scalar,spent=dict(t="double",v=0.))
                reset["bindTogether"].append(copy(selector+"rechecked",selector+"winnerUnit"))
                phases.insert(-1,dict(kind=10,eventType="solid-accounting-finished",publishSubject=ROOM))
            sweep = [dict(kind=5,afterWrite=[reset,dict(kind=5,children=phases)])]
        declare(home,"room-solid-search",ROOM,identity(ROOM),[*attempt,*sweep],"solid-next-started")
        rank = work+"offerOrder"
        better = rotation_candidate(rank,selector+"origin",selector+"best",
                                    dict(kind=0,path=selector+"best",op=0,operand=scalar))
        listing = [eq(work+"listedAtHome",True),eq(work+"offerKey",W),
                   dict(kind=0,path=rank,op=0,operandPath=work+"gallery.serial")]
        eligible = all_of(valid,*listing)
        # Rank using only listing metadata. A denied field read during
        # acquisition must not silently turn into a successful fallback.
        ranked = all_of(eq(work+"shapeGardenGenerated",True),eq(work+"gallery.edition",edition),
                        *listing) if orientation else eligible
        metadata = [copy(link+"serial",rank),copy(link+"original",work+"offerKey"),
                    copy(link+"listed",work+"listedAtHome")]
        if projections:
            declare(home,"room-solid-rank-"+W,ROOM,all_of(ranked,better),
                    [copy(selector+"best",rank)],"solid-listings-requested",template=True)
            gates = []
            if checked:
                from author_home_neighbors import _any
                # Reserve one slot for the provisional winner. Count exactly
                # one positive exclusion per other generated work. A tie at
                # the winning rank, an unreadable listing or a missing template
                # leaves the total short under the forge's dense birth contract.
                excluded = _any(eq(work+"listedAtHome",False),
                                all_of(ranked,strictly_later(rank,selector+"origin",selector+"best")))
                evidence = all_of(eq(work+"shapeGardenGenerated",True),eq(work+"gallery.edition",edition),excluded)
                increment = dict(kind=1,path=selector+"accounted",operand=one)
                contribution = increment
                if distinct:
                    # A Home scratch slot per source identifier, shared by all
                    # instances of its accounting template. Reset during ranking,
                    # never during accounting. No writes into the offered work.
                    mark = "counted-"+W
                    declare(home,"room-solid-reset-"+W,ROOM,identity(ROOM),
                            [dict(kind=12,path=selector.rstrip("."),propertyName=mark,operand=scalar)],
                            "solid-listings-requested",template=True)
                    exclusion = evidence
                    evidence = all_of(exclusion,dict(kind=0,path=selector+mark,op=0,operand=scalar))
                    claim = dict(kind=5,bindTogether=[copy(selector+mark,selector+"winnerUnit")])
                    contribution = dict(kind=5,afterWrite=[claim,dict(kind=5,children=[increment])])
                declare(home,"room-solid-account-"+W,ROOM,evidence,[contribution],
                        "solid-ranking-finished",template=True)
                gates = [dict(kind=0,path=selector+"accounted",op=0,operandPath="@ShapeGarden.forge.count"),
                         dict(kind=0,path=selector+"winnerUnit",op=0,operand=one),
                         dict(kind=0,path=selector+"emptyRank",op=0,operand=scalar),
                         dict(kind=0,path=rank,op=4,operand=dict(t="double",v=0.))]
                if recheck:
                    # A work may have become eligible after its first contribution.
                    # Re-evaluate the exclusion and consume only its own mark.
                    # This narrows the observation window, not an atomic snapshot.
                    zero = dict(t="double",v=0.)
                    spend = dict(kind=5,bindTogether=[copy(selector+mark,selector+"spent")])
                    credit = dict(kind=1,path=selector+"rechecked",operand=one)
                    declare(home,"room-solid-recheck-"+W,ROOM,
                            all_of(exclusion,dict(kind=0,path=selector+mark,op=0,operand=one),
                                   dict(kind=0,path=selector+"spent",op=0,operand=zero)),
                            [dict(kind=5,afterWrite=[spend,dict(kind=5,children=[credit])])],
                            "solid-accounting-finished",template=True)
                    gates.append(dict(kind=0,path=selector+"rechecked",op=0,
                                      operandPath="@ShapeGarden.forge.count"))
            declare(home,"room-solid-candidate-"+W,"room-form",
                    all_of(eligible,connected,dict(kind=0,path=rank,op=0,operandPath=selector+"best"),*gates),
                    project(*metadata),"solid-search-completed",template=True)
        else:
            declare(home,"room-solid-candidate-"+W,ROOM,all_of(eligible,better),
                    [dict(kind=5,bindTogether=[copy(selector+"best",rank),*metadata])],
                    "solid-listings-requested",template=True)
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
    if orientation:
        clear_on_remove = [put(notice+"unconfirmed",False)]
    else:
        clear_on_remove = []
    declare(home, "room-unlist", ROOM, eq(link + "listed", True),
            [put(link + "listed", False), *clear, *clear_on_remove], "withdrawal-confirmed")
    declare(home, "room-reset", ROOM, identity(ROOM), clear, "zone-entered")
    # The release is tied to arrival and the exact pair left by this workshop.
    declare(home, "room-release", ROOM,
            all_of(eq("@screen-channel.output.colorPath", "@ShapeGarden.forge.panel"),
                   eq("@screen-channel.output.opacityPath", "@ShapeGarden.forge.opacity")),
            [dict(kind=14, path="@screen-channel", propertyName="output."+k)
             for k in ("colorPath", "opacityPath")], "garden-returned")
    if projections:
        declare(home,"room-exhibit-request",ROOM,identity(ROOM),
                [*attempt,dict(kind=10,eventType="solid-exhibit-requested",publishSubject="room-form")],
                "exhibition-confirmed")
        declare(home,"room-list-"+W,"room-form",all_of(selected,connected,eq(choice+"exhibit",True)),
                project(copy(link+"original",choice+"selected"),copy(link+"serial",choice+"serial"),
                        copy(link+"listed",choice+"exhibit")),"solid-exhibit-requested",template=True)
    else:
        declare(home, "room-list-"+W, ROOM, selected,
                [put(link + "original", W), copy(link + "serial", work + "gallery.serial"),
                 put(link + "listed", True)], "exhibition-confirmed", template=True)
    same = all_of(*(dict(kind=0, path=k, op=0, operandPath=work+k) for k in paths))
    if providers:
        same = all_of(same,eq(link+"displayName","Open "+W))
    declare(home, "room-display-"+W, "room-form",
            all_of(shown, dict(kind=2, relationType="displays-from", otherId=SHOP),
                   dict(kind=5, children=[same])),
            project() if projections else [copy(k, work+k) for k in paths] + display,
            template=True, level=True)
    # Composition belongs to the seed author. Only invited providers participate.
    invited = [dawn_study] if discovery else []
    if scoped:
        from garden_tide_studio import tide_studio
        invited.append(lambda bounds: tide_studio(bounds,declare,catalogs))
    if atelier:
        connect_atelier(root, home, route, declare, signature, exhibition, pair, gallery, source, collection, pinning, coherent, compact, deferred, archived, manifest if discovery else None, invited, live, rotation, catalogs)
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
        if projections:
            doc["world"]["objects"][-1]["authoredProperties"]["exhibit"] = value(True)
        button(doc, "room-back", "Save & return Home", 976, 44, 252, NAVY)
        button(doc, "room-guide", "Create a solid, then click it to select it", 362, 654, 574, NAVY)
        # Preserve the original forge and Create actions. Record the birth
        # ordinal on the event's subject, never by walking the Object list.
        birth = law("room-stamp", SHOP, eq("shapeGardenGenerated", True),
                    [dict(kind=12, propertyName="gallery.edition", operand=value(edition)),
                     dict(kind=12, propertyName="gallery.serial", operand=scalar),
                     copy("gallery.serial", "@ShapeGarden.forge.count")], event="object-created")
        if providers:
            birth["law"]["actionModel"]["children"].extend([
                dict(kind=12,propertyName="listedAtHome",operand=value(False)),
                dict(kind=12,propertyName="offerKey",operand=value("")),
                dict(kind=12,propertyName="offerOrder",operand=scalar),
                copy("offerOrder","@ShapeGarden.forge.count")])
        if orientation:
            # The workshop presets describe a resting pose. The rotation
            # controller otherwise chases its own differently decomposed angles.
            # Settle only at birth, leaving later motion under its own Laws.
            birth["law"]["actionModel"]["children"].append(copy("targetRotation","rotation"))
        birth["law"].update(scope=0, targets=[])
        write(root, "law", "room-stamp", birth)
        doc["lawRefs"].append("room-stamp")
        select = [put(choice+"selected", W), copy(choice+"serial", work+"gallery.serial"),
                  put(choice+"displayName", "Exhibit "+W+" at Home"),
                  put("@ShapeGarden.room-guide.displayName", "Selected "+W+"    /    Choose a color, then Repaint")]
        if providers:
            button(doc,"solid-list","List solid",952,654,136,TEAL)
            button(doc,"solid-unlist","Unlist solid",1096,654,148,NAVY)
            select.append(put(work+"offerKey",W))
            for on,handle in ((True,"solid-list"),(False,"solid-unlist")):
                declare(doc,handle+"-"+W,handle,all_of(selected,eq(work+"offerKey",W)),
                        [put(work+"listedAtHome",on)],"object-clicked",template=True)
                declare(doc,handle+"-status-"+W,"solid-list",all_of(selected,eq(work+"listedAtHome",on)),
                        [put("displayName","Listed" if on else "List solid")],level=True,template=True)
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
        if gallery:
            # One Material root, referenced by both Zones. Home never paints it.
            from author_basic_material_color_picker import material, solid_texture
            page, = (o for o in doc["world"]["objects"] if o["objectID"]=="basic-pixel-canvas")
            page["materialId"] = "material.basic-pixel-canvas"
            canvas = material("basic-pixel-canvas", solid_texture(size=64), texture_size=64)
            if source and (source/"zones"/INK/"zone.ecform").is_file():
                ink = sw.migration_root(source/"zones"/INK/"zone.ecform")
                page_old, = (o for o in ink["world"]["objects"] if o["objectID"]=="basic-pixel-canvas")
                if page_old["materialId"] != "material.default":
                    saved, = (m for m in ink["materials"] if "material."+m["name"]==page_old["materialId"])
                    canvas["faceTextures"] = saved["faceTextures"]
            doc["materialRefs"] = ["material.basic-pixel-canvas"]
            write(root, "material", canvas["name"], dict(identifier=doc["materialRefs"][0],
                material=canvas, authors=[sw.AUTHOR], injected_by=signature))
        button(doc, "room-ink-back", "Save & Home", 24, 650, 108, NAVY)
        route(doc, "room-ink-back", ROOM, save=["home-palette", INK])

    add_tool(REPO/"examples/law_line_shape_garden_bundle", root, SHOP, extend=garden)
    add_tool(REPO/"saves", root, INK, extend=picker)
    (root/"persons").mkdir()
    (root/"persons/Zach.json").write_text(json.dumps(dict(displayName="Zach", soulName="Zach",
        position=[0, 0, 6], velocity=[0, 0, 0], body=dict(shape="humanoid", height=1.8), injected_by=signature)))
    if source:
        manifest["copiedFrom"] = dict(edition=source.parent.name, works=["atelier-original-A","atelier-original-B"])
    if pair:
        manifest["heldZones"] = ["atelier-presentation"]
        if pinning:
            # Cold Home entry needs the workshop in the Everyone sweep.
            # Held participation does not select the editor for display.
            manifest["heldZones"].append("PixelAtelier")
    for provider in manifest.get("offerProviders", []):
        if provider not in manifest["heldZones"]:
            manifest["heldZones"].append(provider)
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


def offer_member(doc, member, key, caption, field):
    """A provider declares one directed presentation, never a file or executable path."""
    edge = relation(doc["identifier"], member, "presents-"+key)
    edge["authoredProperties"] = {
        "authoring.person": value(sw.AUTHOR), "authoring.firstMover": value(sw.INJECTOR),
        "offer.contract": value("screen-vector-v1"), "offer.key": value(key),
        "offer.caption": value(caption), "offer.field": value(field)}
    doc["formationRelations"].append(edge)


def dawn_study(bounds):
    """A second provider uses its own vocabulary and has no dependency on Home."""
    import author_home_neighbors as art
    sunrise = sw.data_object("first-light", {})
    light = art._single_color_field((.14,.13,.32))
    pieces = light["v"]["astDefinition"]["pieces"]
    u,v,w,h = bounds
    def tile(x,y,r,b,rgb):
        pieces.insert(-1, dict(mathNode=art._vec3_math_node(rgb),
                               where=art._rect_where_node(u+x*w,v+y*h,u+r*w,v+b*h)))
    # First matching piece wins. A low sun, a broken reflection and two ridgelines.
    for i in range(16):
        radius = (.14**2 - ((i-7.5)*.017)**2)**.5
        tile(.62-radius,.29+i*.017,.62+radius,.307+i*.017,(1,.92,.57))
    for i in range(9):
        x = .62 + (.035 if i%2 else -.035)
        tile(x-.055-i*.006,.61+i*.044,x+.055+i*.006,.622+i*.044,(1,.72,.42))
    for i,y in enumerate([.36,.40,.44,.48,.51,.54,.56,.58,.58,.57,.55,.51,.46,.43,.39,.37]):
        tile(i/16,y,(i+1)/16,.59,(.20,.17,.36))
    for y,rgb in [(.18,(.34,.29,.60)),(.32,(.73,.39,.61)),(.45,(.98,.54,.44)),
                  (.59,(1,.73,.48)),(.72,(.28,.42,.61)),(.86,(.19,.31,.51))]:
        tile(0,0,1,y,rgb)
    sunrise["authoredProperties"]["light"] = light
    doc = zone("DawnStudy", [sunrise], [], [])
    offer_member(doc, "first-light", "dawn", "Hang dawn", "light")
    return doc


def screen_offers(providers):
    """Compile only explicit offers from this seed's invited Zones. No ambient search."""
    found = {}
    zones = set()
    for doc in providers:
        name = doc["identifier"]
        if name in zones or not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", name):
            raise ValueError("Ambiguous or invalid provider")
        zones.add(name)
        edges = doc["formationRelations"]
        for edge in edges:
            props = edge.get("authoredProperties", {})
            scoped = props.get("offer.contract") == value("screen-vector-v2")
            if not scoped and props.get("offer.contract") != value("screen-vector-v1"):
                continue
            def text(k):
                p = props.get("offer."+k, {})
                if p.get("t") != "string" or not isinstance(p.get("v"), str):
                    raise ValueError("Invalid offer "+k)
                return p["v"]
            key, field, caption = map(text, ("key","field","caption"))
            # Length prefix keeps (a-b,c) and (a,b-c) distinct. Legacy keys
            # keep their exact spelling so older pins and controls still resolve.
            token = f"zone-{len(name)}-{name}-{key}" if scoped else key
            role = edge["type"]
            sources = [o for o in doc["world"]["objects"] if o["objectID"] == edge["entityB"]]
            if (not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", key)
                    or not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", field)
                    or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 -]{0,13}", caption)
                    or key in {"edit","current","pinning","live","listing"} or token in found
                    or role != "presents-"+key or edge["entityA"] != name or edge["directed"] is not True
                    or sum(e["type"] == role and name in (e["entityA"],e["entityB"]) for e in edges) != 1
                    or len(sources) != 1
                    or sources[0]["authoredProperties"].get(field,{}).get("t") != "vector_field"):
                raise ValueError("Invalid or ambiguous screen offer "+key)
            spec = (caption,name,role,field)
            if scoped:
                gate, label, back = map(text,("available","open","return"))
                member = edge["entityB"]
                if (text("continuation")!="live" or
                        not all(re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*",x) for x in (gate,back,member))
                        or not re.fullmatch(r"[A-Za-z][A-Za-z0-9 -]{0,13}",label)
                        or sources[0]["authoredProperties"].get(gate,{}).get("t")!="bool"
                        or sum(o["objectID"]==back for o in doc["world"]["objects"])!=1
                        or any(v[1]==name and len(v)>4 for v in found.values())):
                    raise ValueError("Invalid scoped workshop "+name)
                spec += (member,gate,label,back)
            found[token] = spec
    if len(found)>7:
        raise ValueError("Home needs another page of offer controls")
    return sorted(found.items())


def connect_atelier(root, home, route, declare, signature, exhibition, pair, gallery, source, collection, pinning, coherent, compact, deferred, archived, discovery, invited, live, rotation, catalogs):
    """Two simultaneous Home views. Only the workshop can edit its picture."""
    import author_home_neighbors as art
    from author_basic_material_color_picker import material, object_2d
    # One square of 16 x 16 cells, at 28 window points per cell. Use the
    # same normalized domain for the input Laws, artwork and Screen mask.
    u, v, w, h = 196/1280, 128/720, 448/1280, 448/720
    empty = None
    if exhibition:
        # Home owns a quiet inset field. The same Screen path and opacity mask
        # remain live when the exhibit relinquishes its borrowed canvas.
        empty = art._single_color_field((.17, .29, .34))
        empty["v"]["astDefinition"]["pieces"].insert(0, dict(
            mathNode=art._vec3_math_node((.055, .068, .11)),
            where=art._rect_where_node(u+3/1280, v+3/720, u+w-3/1280, v+h-3/720)))
    request = "painting-observation-requested"
    if gallery:
        art.INJECTOR = signature
    # Only the presented editor accepts raw pointer rectangles. In particular,
    # Home pin choices overlap palette swatches in physical screen coordinates.
    guard = all_of(*(eq("@screen-channel.output."+key, "@PixelAtelier.atelier-artwork."+prop)
                     for key, prop in (("colorPath","canvas"), ("opacityPath","frame"))))
    editor, exhibit = art.author_atelier(root, home, bounds=(u, v, w, h), direct=False,
                                        empty_frame=empty, request_event=request if exhibition else None,
                                        history=4 if gallery else 1, pins="ABC" if gallery and not discovery else (), offered=bool(discovery),
                                        pointer_guard=guard if pinning else None, compact_history=compact, deferred=deferred, archived=archived)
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
    if exhibition:
        # Use the same released-click, arrival and save/retry route as sculpture.
        # Only the Exhibition trial receives this control. No Zone switch is needed.
        # Opening and compensation also request a binding. Only promote
        # the candidate when the host has matched this particular request.
        accepted = "painting-change-confirmed"
        exhibit["authoredProperties"].update(paintingRequest=value(""), paintingOccurrence=value(""))
        declare(home, "room-record-request", "atelier-exhibit", identity("atelier-exhibit"),
                [cell("paintingRequest", "@event.occurrenceId", "copy")], request)
        declare(home, "room-record-change", "atelier-exhibit", identity("atelier-exhibit"),
                [cell("paintingOccurrence", "paintingRequest", "copy")], accepted)
        control = "room-hang"
        requested = PICTURE+"wantsPainting"
        button(home, control, "Take down painting", 1002, 60, 192, NAVY)
        confirm = dict(target="atelier-exhibit", intent="wantsPainting",
                           candidate="paintingRequest", accepted=accepted, occurrence="paintingOccurrence",
                           event="painting-observation-bound", refused="painting-change-refused",
                           request=request, requester="room-change-painting",
                           whenTrue="atelier-home-bind", whenFalse="atelier-home-empty")
        route(home, control, ROOM, checkpoint=True, event="painting-change-requested",
              arrival="painting-change-started", confirm=confirm)
        # Every observation has its own occurrence, including restoration.
        # Only the request descended from this click can confirm a checkpoint.
        ask = dict(kind=10, eventType=request, publishSubject="atelier-exhibit")
        declare(home, "room-open-painting", ROOM, identity(ROOM), [ask], "zone-entered")
        declare(home, "room-change-painting", ROOM, identity(ROOM),
                [art._flip_bool_map(requested), ask], "painting-change-started")
        declare(home, "room-restore-painting-request", ROOM, identity(ROOM),
                [art._flip_bool_map(requested), ask], "painting-change-refused")
        if gallery:
            # Only offer a new source when the current work is down. A
            # refused removal therefore retains its original source.
            reset_pin = [put("pin", "edit")]
            if live:
                # Neither a released display nor a refused candidate retains a selection.
                reset_pin.append(put("pinnedKey", ""))
            declare(home, "room-unpin", "atelier-exhibit", eq("wantsPainting", False),
                    reset_pin, "painting-observation-bound")
            def pin_button(i, letter, caption, gate=None):
                x, y = (22.,128+i*56) if i<3 else (1108.,128+(i-3)*56)
                key = "room-pin-"+letter
                button(home, key, caption, -300, y, 150, TEAL)
                allowed = eq(requested,False)
                if gate:
                    allowed = all_of(allowed,eq(gate,True))
                for wanted in (True, False):
                    condition = eq("wantsPainting",wanted)
                    if gate:
                        condition = art._any(condition,eq(gate,False)) if wanted else allowed
                    declare(home, key+"-position-"+str(wanted).lower(), "atelier-exhibit",
                            condition, [dict(kind=0, path="@SwatchHouse."+key+".x2D",
                                  operand=dict(t="float", v=-300. if wanted else x))],
                            "painting-observation-bound")
                route(home, key, ROOM, allowed, checkpoint=True,
                      event=key+"-requested", arrival=key+"-started",
                      confirm=dict(confirm, requester=key+"-change", whenTrue="atelier-pin-"+letter))
                declare(home, key+"-change", ROOM, allowed,
                        [put(PICTURE+"pin",letter), put(requested,True), ask], key+"-started")
            if not discovery:
                for i,letter in enumerate("ABC"):
                    pin_button(i,letter,"Hang "+letter)
            home["materialRefs"] = ["material.basic-pixel-canvas"]
            frame_obj = object_2d("room-ink-frame", -300, 421, 150, 150, "material.basic-pixel-canvas",
                                  "", color=(1,1,1), z=40, properties={"pickPriority":dict(t="double",v=-1.)})
            frame_obj.update(authors=[sw.AUTHOR], injected_by=signature)
            home["world"]["objects"].append(frame_obj)
            button(home, "room-ink-toggle", "Hang ink", 22, 358, 150, NAVY, shown=False)
            route(home, "room-ink-toggle", ROOM, checkpoint=True, event="ink-toggle-requested",
                  arrival="ink-toggle-started")
            declare(home, "room-toggle-ink", ROOM, identity(ROOM),
                    [art._flip_bool_map("@SwatchHouse.room-ink-toggle.shown")], "ink-toggle-started")
            for visible in (True, False):
                declare(home, "room-ink-position-"+str(visible).lower(), "room-ink-toggle",
                        eq("shown", visible), [put("displayName", "Hide ink" if visible else "Hang ink"),
                        dict(kind=0,path="@SwatchHouse.room-ink-frame.x2D",
                             operand=dict(t="float",v=22. if visible else -300.))])
        for wanted, label in ((True, "Take down painting"), (False, "Hang painting")):
            declare(home, "room-hang-label-"+str(wanted).lower(), "atelier-exhibit",
                    eq("wantsPainting", wanted), [put("@SwatchHouse.room-hang.displayName", label)],
                    "painting-observation-bound")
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
    if pair:
        author_pair(root, home, editor, objects, declare, gallery, source, collection, coherent, discovery, rotation)
    if pinning:
        book = next(o for o in editor["world"]["objects"] if o["objectID"]=="atelier-sheet")["authoredProperties"]["book"]["v"]
        exhibit["authoredProperties"]["pinnedKey"] = value("")
        key = "room-pin-current"
        button(home, key, "Pin current", -300, 296, 150, GOLD)
        for wanted in (True, False):
            declare(home, key+"-position-"+str(wanted).lower(), "atelier-exhibit",
                    eq("wantsPainting", wanted),
                    [dict(kind=0, path="@SwatchHouse."+key+".x2D",
                          operand=dict(t="float", v=-300. if wanted else 22.))],
                    "painting-observation-bound")
        route(home, key, ROOM, eq(requested, False), checkpoint=True,
              event=key+"-requested", arrival=key+"-started",
              confirm=dict(confirm, requester=key+"-change", whenTrue="atelier-pin-current"))
        declare(home, key+"-change", ROOM, eq(requested, False),
                [cell(PICTURE+"pinnedKey", "@PixelAtelier.atelier-artwork.activeWork", "copy"),
                 put(PICTURE+"pin","pinning"), put(requested,True), ask], key+"-started")
        # Only the observed write for this click can confirm the checkpoint.
        # Subsequent entries look up the original independently of the easel.
        def observe(lid, condition, dst, src, everyone=False):
            rec = law(lid, "atelier-exhibit", condition, [], event=request)
            rec["law"].update(scope=1 if everyone else 0, targets=[] if everyone else ["atelier-exhibit"],
                actionModel=observe_then(dst, src,
                    dict(kind=10,eventType="painting-observation-bound",publishSubject="atelier-exhibit")))
            write(root,"law",lid,rec)
            home["lawRefs"].append(lid)
        via = "@viaZone(weak-atelier-artwork).via.presents."
        observe("atelier-pin-current", all_of(identity("atelier-exhibit"), eq("wantsPainting", True),
                eq("pin","pinning"), art._cmp_ne("pinnedKey",value("")),
                art._cmp_eq_path("pinnedKey","@PixelAtelier.atelier-artwork.activeWork")), "canvas", via+"canvas")
        declare(home,"room-confirm-pin","atelier-exhibit",eq("pin","pinning"),
                [put("pin","current")],accepted)
        observe("atelier-restore-pin",source_match(eq("book",book),eq("isPainting",True),
                eq(PICTURE+"wantsPainting",True),eq(PICTURE+"pin","current"),
                equal_paths=[("paintingKey",PICTURE+"pinnedKey")]),PICTURE+"canvas","canvas",True)
        if discovery:
            providers = [editor, *(author((u,v,w,h)) for author in invited)]
            offers = screen_offers(providers)
            discovery["offerProviders"] = sorted({spec[1] for _,spec in offers})
            doors = 0
            for i,(key,(caption,provider,member,field,*workshop)) in enumerate(offers):
                gate = None
                if workshop:
                    source,availability,label,back = workshop
                    doc = next(d for d in providers if d["identifier"]==provider)
                    obj = next(o for o in doc["world"]["objects"] if o["objectID"]==source)
                    prefix = f"@{provider}.{source}."
                    gate = prefix+availability
                    if "offerMask" in obj["authoredProperties"] or doors>=3:
                        raise ValueError("Workshop needs another frame or doorway")
                    obj["authoredProperties"]["offerMask"] = frame
                    door = "room-open-"+key
                    button(home,door,label,1108,418+doors*56,150,TEAL)
                    doors += 1
                    route(home,door,provider)
                    route(doc,back,ROOM,save=[provider])
                    declare(doc,"offer-view-"+key,provider,identity(provider),
                            [dict(kind=12,path="@screen-channel",propertyName="output."+k,
                                  operand=value(prefix+prop)) for k,prop in
                             (("colorPath",field),("opacityPath","offerMask"))],"zone-entered")
                    declare(doc,"offer-release-"+key,provider,
                            all_of(eq("@screen-channel.output.colorPath",prefix+field),
                                   eq("@screen-channel.output.opacityPath",prefix+"offerMask")),
                            [dict(kind=14,path="@screen-channel",propertyName="output."+k)
                             for k in ("colorPath","opacityPath")],"zone-exited")
                role = "offer-"+key
                home["formationRelations"].append(relation("atelier-exhibit",provider,role))
                observe("atelier-pin-"+key, all_of(identity("atelier-exhibit"), eq("wantsPainting",True),
                        eq("pin",key), dict(kind=2,relationType=role)), "canvas",
                        f"@viaZone({role}).via.{member}.{field}")
                pin_button(i,key,caption,gate)
        if live:
            # Listing is a workshop decision. An accepted pin keeps its own
            # key and must still pass the borrow Law on every restoration.
            studio = "@PixelAtelier.atelier-artwork."
            offered = studio+"offeredKey"
            objects["atelier-artwork"]["authoredProperties"]["offeredKey"] = value("")
            available = art._cmp_ne(offered,value(""))
            if rotation:
                objects["atelier-artwork"]["authoredProperties"]["offerPage"] = dict(t="double",v=0.)
                author_listing_controls(editor,declare)
                primary = dict(group="book",scope=book,member="isPainting",listed="listedAtHome",
                               key="paintingKey",rank="page",field="canvas",caption="Hang next")
                if catalogs:
                    edge = relation(name,"atelier-artwork","offers-collection")
                    edge["authoredProperties"] = {"collection."+k:value(v) for k,v in
                        dict(primary,contract="ascending-live-vector-v1").items()}
                    editor["formationRelations"].append(edge)
                    specs = collection_specs(providers)
                    discovery["offerProviders"] = sorted(set(discovery["offerProviders"]) | specs.keys())
                    if any(k in {"live-"+z,"listing-"+z} for k,_ in offers for z in specs):
                        raise ValueError("Collection state collides with named pin")
                else:
                    specs = {name:dict(primary,zone=name,selector="atelier-artwork")}
                spec = specs.pop(name)
                compile_collection(root,home,exhibit,declare,route,observe,confirm,ask,accepted,spec,"",352)
                if doors+len(specs)>3:
                    raise ValueError("Additional collection controls need another page")
                for i,(zone_id,spec) in enumerate(sorted(specs.items())):
                    compile_collection(root,home,exhibit,declare,route,observe,confirm,ask,accepted,
                                       spec,"-"+zone_id,418+(doors+i)*56)
            else:
                button(editor,"atelier-offer","Offer current",692,562,160,TEAL)
                button(editor,"atelier-withdraw","No offer",870,562,160,NAVY)
                declare(editor,"atelier-offer-current","atelier-offer",art._cmp_ne(studio+"activeWork",value("")),
                        [cell(offered,studio+"activeWork","copy")],"object-clicked")
                declare(editor,"atelier-withdraw-offer","atelier-withdraw",available,
                        [put(offered,"")],"object-clicked")
                for on, condition in ((True,available),(False,eq(offered,""))):
                    declare(editor,"atelier-offer-status-"+str(on).lower(),"atelier-withdraw",condition,
                            [put("displayName","Withdraw offer" if on else "No offer")],level=True)
                same = art._cmp_eq_path(studio+"activeWork",offered)
                for on,condition in ((True,same),(False,art._not(same))):
                    declare(editor,"atelier-offer-selection-"+str(on).lower(),"atelier-offer",condition,
                            [put("displayName","Offered" if on else "Offer current")],level=True)

                control = "room-live-offer"
                button(home,control,"Hang offer",-300,352,150,GOLD,
                       mode="live",show=True)
                can_hang = all_of(eq(requested,False),available)
                for on,condition in ((True,can_hang),(False,art._any(eq(requested,True),eq(offered,"")))):
                    declare(home,control+"-position-"+str(on).lower(),control,condition,
                            [dict(kind=0,path="x2D",operand=dict(t="float",v=1108. if on else -300.))],level=True)
                receipt = dict(confirm, requester=control+"-change", whenTrue="atelier-pin-live",
                               sourceActor=dict(zone=name, selector="atelier-artwork", selected="offeredKey",
                                                key="paintingKey", source="canvas", destination="canvas"))
                route(home,control,ROOM,can_hang,checkpoint=True,event=control+"-requested",
                      arrival=control+"-started",confirm=receipt)
                handle = "@SwatchHouse."+control+"."
                group = dict(kind=5,bindTogether=[cell(PICTURE+"pinnedKey",offered,"copy"),
                             cell(PICTURE+"pin",handle+"mode","copy"),cell(requested,handle+"show","copy")])
                declare(home,control+"-change",ROOM,can_hang,
                        [dict(kind=5,afterWrite=[group,dict(kind=5,children=[ask])])],control+"-started")
                eligible = eq(PICTURE+"pin","live")
                observe("atelier-pin-live",source_match(eq("book",book),eq("isPainting",True),
                        eq(requested,True),eligible,art._cmp_ne("paintingKey",value("")),
                        equal_paths=[("paintingKey",PICTURE+"pinnedKey")]),PICTURE+"canvas","canvas",True)
        if discovery:
            for provider in providers[1:]:
                write(root,"zone",provider["identifier"],provider)
    write(root, "zone", name, editor)


def author_listing_controls(editor, declare):
    """Each original owns its listing. A successful pin advances the Home cursor."""
    import author_home_neighbors as art
    studio = "@PixelAtelier.atelier-artwork."
    listed = studio+"listedAtHome"
    button(editor,"atelier-offer","List this",692,562,160,TEAL)
    button(editor,"atelier-withdraw","Unlisted",870,562,160,NAVY)
    for on,handle in ((True,"atelier-offer"),(False,"atelier-withdraw")):
        declare(editor,handle+"-this",handle,eq(listed,not on),[put(listed,on)],"object-clicked")
    for on in (True,False):
        declare(editor,"atelier-list-status-"+str(on).lower(),"atelier-offer",eq(listed,on),
                [put("displayName","Listed" if on else "List this")],level=True)
        declare(editor,"atelier-unlist-status-"+str(on).lower(),"atelier-withdraw",eq(listed,on),
                [put("displayName","Unlist this" if on else "Unlisted")],level=True)

    # Opus, The Easel Said "No Offer": unlisting never freezes a live cell.
    # Report the authored wall selection, without inferring permission from it.
    button(editor,"atelier-wall-status","Unlisting keeps pins live",692,618,338,NAVY)
    match = art._cmp_eq_path
    wall = all_of(eq(PICTURE+"wantsPainting",True),art._any(
        eq(PICTURE+"pin","edit"),match(PICTURE+"pin",studio+"activeWork"),
        all_of(art._any(eq(PICTURE+"pin","live"),eq(PICTURE+"pin","current")),
               match(PICTURE+"pinnedKey",studio+"activeWork"))))
    for on,condition in ((True,wall),(False,art._not(wall))):
        declare(editor,"atelier-wall-status-"+str(on).lower(),"atelier-wall-status",condition,
                [put("displayName","Home follows this painting" if on else "Unlisting keeps pins live")],level=True)


def collection_specs(providers):
    """Trusted first seed. One rotating vector collection per invited Zone."""
    import math
    groups, specs = set(), {}
    for doc in providers:
        name = doc["identifier"]
        objects = doc["world"]["objects"]
        for edge in doc["formationRelations"]:
            if edge["type"] != "offers-collection":
                continue
            props = edge.get("authoredProperties",{})
            def text(k):
                p = props.get("collection."+k,{})
                if p.get("t")!="string" or not isinstance(p.get("v"),str):
                    raise ValueError("Missing collection "+k)
                return p["v"]
            spec = {k:text(k) for k in ("group","scope","member","listed","key","rank","field","caption")}
            selector = edge["entityB"]
            roles = [spec[k] for k in ("group","member","listed","key","rank","field")]
            owners = [o for o in objects if o["objectID"]==selector]
            if (name in specs or edge["entityA"]!=name or edge["directed"] is not True
                    or len(owners)!=1 or len(set(roles))!=len(roles)
                    or text("contract")!="ascending-live-vector-v1"
                    or not all(re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*",x) for x in [name,selector,*roles])
                    or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 -]{0,13}",spec["caption"])
                    or not spec["scope"] or spec["scope"] in groups):
                raise ValueError("Invalid or ambiguous collection in "+name)
            slots = owners[0]["authoredProperties"]
            if (slots.get("offeredKey")!=value("") or slots.get("offerPage")!=dict(t="double",v=0.)):
                raise ValueError("Expected empty collection selector in "+name)
            groups.add(spec["scope"])
            keys, ranks = set(), set()
            for obj in objects:
                p = obj.get("authoredProperties",{})
                if p.get(spec["group"])!=value(spec["scope"]) or p.get(spec["member"])!=value(True):
                    continue
                key = p.get(spec["key"],{}).get("v")
                rank = p.get(spec["rank"],{}).get("v")
                if (not isinstance(key,str) or not key or p[spec["key"]]!=value(key) or key in keys
                        or type(rank) not in (int,float) or not math.isfinite(rank) or rank<=0
                        or p[spec["rank"]].get("t")!="double" or rank in ranks
                        or p.get(spec["listed"],{}).get("t")!="bool"
                        or type(p[spec["listed"]].get("v")) is not bool
                        or p.get(spec["field"],{}).get("t")!="vector_field"):
                    raise ValueError("Invalid collection member in "+name)
                keys.add(key)
                ranks.add(rank)
            specs[name] = dict(spec,zone=name,selector=selector)
    return specs


def compile_collection(root,home,exhibit,declare,route,observe,confirm,ask,accepted,spec,suffix,y):
    """Emit selection, acquisition, confirmation and restoration from the same roles."""
    import author_home_neighbors as art
    rank,key,field = (spec[k] for k in ("rank","key","field"))
    provider,selector = spec["zone"],spec["selector"]
    prefix = f"@{provider}.{selector}."
    cursor = "lastOfferPage"+suffix
    exhibit["authoredProperties"][cursor] = dict(t="double",v=0.)
    offered,best = prefix+"offeredKey",prefix+"offerPage"
    pending,live = "listing"+suffix,"live"+suffix
    member = all_of(eq(spec["group"],spec["scope"]),eq(spec["member"],True),
                    art._cmp_ne(key,value("")))
    listed = eq(spec["listed"],True)
    declare(home,"room-remember-offer"+suffix,"atelier-exhibit",
            all_of(eq("pin",pending),eq("wantsPainting",True)),
            [put("pin",live),cell(cursor,best,"copy")],accepted)
    event = "listed-works-requested"+suffix
    declare(home,"room-find-offer"+suffix,"atelier-exhibit",eq("wantsPainting",False),
            [put(offered,""),dict(kind=0,path=best,operand=dict(t="double",v=0.)),dict(kind=10,eventType=event)],
            "painting-observation-bound")
    improves = rotation_candidate(rank,PICTURE+cursor,best,eq(offered,""))
    lid = "room-select-listed"+suffix
    record = law(lid,selector,all_of(member,listed,improves),
                 [dict(kind=5,bindTogether=[cell(best,rank,"copy"),cell(offered,key,"copy")])],event=event)
    record["law"].update(scope=1,targets=[])
    write(root,"law",lid,record)
    home["lawRefs"].append(lid)
    requested = PICTURE+"wantsPainting"
    control = "room-live-offer"+suffix
    button(home,control,spec["caption"],-300,y,150,GOLD,mode=pending,show=True)
    can_hang = all_of(eq(requested,False),art._cmp_ne(offered,value("")))
    for on,condition in ((True,can_hang),(False,art._any(eq(requested,True),eq(offered,"")))):
        declare(home,control+"-position-"+str(on).lower(),control,condition,
                [dict(kind=0,path="x2D",operand=dict(t="float",v=1108. if on else -300.))],level=True)
    binder = "atelier-pin-live"+suffix
    receipt = dict(confirm,requester=control+"-change",whenTrue=binder,
                   sourceActor=dict(zone=provider,selector=selector,selected="offeredKey",
                                    key=key,source=field,destination="canvas"))
    route(home,control,ROOM,can_hang,checkpoint=True,event=control+"-requested",
          arrival=control+"-started",confirm=receipt)
    handle = "@SwatchHouse."+control+"."
    group = dict(kind=5,bindTogether=[cell(PICTURE+"pinnedKey",offered,"copy"),
                 cell(PICTURE+"pin",handle+"mode","copy"),cell(requested,handle+"show","copy")])
    declare(home,control+"-change",ROOM,can_hang,
            [dict(kind=5,afterWrite=[group,dict(kind=5,children=[ask])])],control+"-started")
    eligible = art._any(eq(PICTURE+"pin",live),all_of(eq(PICTURE+"pin",pending),listed))
    observe(binder,all_of(member,eq(requested,True),eligible,
            art._cmp_eq_path(key,PICTURE+"pinnedKey")),PICTURE+"canvas",field,True)


def author_pair(root, home, editor, objects, declare, gallery, source, collection, coherent, discovery, rotation):
    # Each original starts from the blank easel. Apply any imported
    # canvas to the easel only after every original has been created.
    from copy import deepcopy
    easel = objects["atelier-artwork"]["authoredProperties"]
    selector = "activeWork" if gallery else "second"
    easel[selector] = value("A" if gallery else False)
    prefix = "@PixelAtelier.atelier-artwork."
    keys = ("canvas", "undo", "redo", "canUndo", "canRedo", "revision")
    if gallery:
        keys += tuple(k+str(n) for n in range(2,5) for k in ("undo","redo","canUndo","canRedo"))
    if rotation:
        easel["listedAtHome"] = value(False)
        keys += ("listedAtHome",)
    if collection:
        # Scope Everyone can see other Zones. A page number is meaningful
        # only inside the authored collection that assigned it.
        book = str(uuid.uuid4())
        author_collection(root, editor, easel, keys, declare, book, coherent)
    saved = {}
    if source:
        old = sw.migration_root(source/"zones/PixelAtelier/zone.ecform")
        saved = {o["objectID"]: o["authoredProperties"] for o in old["world"]["objects"]}
    for letter in ("ABC" if gallery else "AB"):
        second = letter if gallery else letter=="B"
        x = 870 if letter=="B" else 692
        handle = "atelier-select-" + letter
        work = "atelier-original-" + letter
        original = sw.data_object(work, {})
        original["authoredProperties"].update({k: deepcopy(easel[k]) for k in keys})
        if source and letter in "AB":
            canvas = saved[work]["canvas"]
            if canvas["t"] != "vector_field" or len(canvas["v"]["astDefinition"]["pieces"]) != 257:
                raise ValueError("Expected a complete Atelier canvas")
            original["authoredProperties"]["canvas"] = deepcopy(canvas)
        if collection:
            original["authoredProperties"].update(isPainting=value(True), book=value(book), paintingKey=value(letter),
                page=dict(t="double",v=float(ord(letter)-64)), caption=value("PAINTING "+letter+"    /    16 x 16"))
        if coherent:
            original["authoredProperties"].update(previousPage=dict(t="double",v=float(ord(letter)-65)),
                                                   nextPage=dict(t="double",v=float(ord(letter)-63)))
        editor["world"]["objects"].append(original)
        if discovery:
            offer_member(editor,work,letter,"Hang "+letter,"canvas")
        button(editor, handle, "Painting "+letter, x, 436 if letter=="C" else 378, 160, TEAL)
        if coherent:
            group = selection_group(keys, "@PixelAtelier."+work+".")
            declare(editor, "atelier-choose-"+letter, handle, identity(handle), [group], "object-clicked")
            declare(editor, "atelier-resume-"+letter, "PixelAtelier", eq(prefix+selector, second),
                    [group], "zone-entered")
            continue
        attach = [cell(prefix+k, "@PixelAtelier."+work+"."+k, "share") for k in keys]
        attach.append(put("@PixelAtelier.atelier-label.displayName", "PAINTING "+letter+"    /    16 x 16"))
        if collection:
            attach.append(cell(prefix+"page", "@PixelAtelier."+work+".page", "copy"))
        declare(editor, "atelier-choose-"+letter, handle, identity(handle),
                [*attach, put(prefix+selector, second)], "object-clicked")
        declare(editor, "atelier-resume-"+letter, "PixelAtelier", eq(prefix+selector, second),
                attach, "zone-entered")
    if source:
        easel["canvas"] = deepcopy(saved["atelier-original-A"]["canvas"])
        if original["authoredProperties"]["canvas"] != easel["blank"]:
            raise ValueError("A new painting inherited an existing canvas")
    presentation = zone("atelier-presentation", [], [], [])
    for doc, path in ((editor, prefix), (home, PICTURE)):
        name = doc["identifier"]
        declare(presentation, "release-on-exit-"+name, name,
                all_of(eq("@screen-channel.output.colorPath", path+"canvas"),
                       eq("@screen-channel.output.opacityPath", path+"frame")),
                [dict(kind=14, path="@screen-channel", propertyName="output."+k)
                 for k in ("colorPath", "opacityPath")], "zone-exited")
    write(root, "zone", presentation["identifier"], presentation)


def selection_group(keys, source=""):
    # The same authored unit for clicks, page turns, birth and restart.
    prefix="@PixelAtelier.atelier-artwork."
    return bind_together(*(cell(prefix+k,source+k,"share") for k in keys),
        cell(prefix+"activeWork",source+"paintingKey","copy"),
        cell(prefix+"page",source+"page","copy"),
        cell("@PixelAtelier.atelier-label.displayName",source+"caption","copy"))


def author_collection(root, editor, easel, keys, declare, book, coherent):
    """The prototype is never a selectable original. Only a successful
    Create runs its children, advances the count and attaches the newborn."""
    from copy import deepcopy
    prefix = "@PixelAtelier.atelier-artwork."
    number = lambda n: dict(t="double", v=float(n))
    easel.update(page=number(1), total=number(3))
    blank = sw.data_object("atelier-sheet", {"isPainting":False, "paintingKey":"", "book":book,
                                             "caption":"ORIGINAL    /    16 x 16"})
    blank["authoredProperties"].update({k:deepcopy(easel[k]) for k in keys}, page=number(0))
    editor["world"]["objects"].append(blank)
    button(editor, "atelier-new", "+ New painting", 870, 436, 160, GOLD)
    attach = [cell(prefix+k, k, "share") for k in keys] + [
        cell(prefix+"activeWork", "paintingKey", "copy"),
        cell("@PixelAtelier.atelier-label.displayName", "caption", "copy")]
    assign_page = [cell(prefix+"page", "page", "copy")]
    if coherent:
        # Previous/Next select by adjacency. No speculative write to the easel.
        blank["authoredProperties"].update(previousPage=number(0), nextPage=number(0))
        assign_page = [cell("previousPage","page","copy"),dict(kind=1,path="previousPage",operand=number(-1)),
                       cell("nextPage","page","copy"),dict(kind=1,path="nextPage",operand=number(1))]
        attach = [selection_group(keys)]
    create = dict(kind=11, path="@PixelAtelier.atelier-sheet", children=[
        dict(kind=1, path=prefix+"total", operand=number(1)),
        cell("page", prefix+"total", "copy"),
        *assign_page,
        cell("paintingKey", "@event.occurrenceId", "copy"),
        put("isPainting", True), *attach])
    declare(editor, "atelier-create", "atelier-new", identity("atelier-new"), [create], "object-clicked")
    turns = []
    for handle, text, x, delta, bound in (
            ("atelier-prev","Previous",692,-1,dict(kind=0,path=prefix+"page",op=4,operand=number(1))),
            ("atelier-next","Next",870,1,dict(kind=0,path=prefix+"page",op=2,operandPath=prefix+"total"))):
        button(editor, handle, text, x, 198, 160, NAVY)
        if coherent:
            event = handle+"-requested"
            # Freeze the origin for this sweep. Otherwise a later candidate
            # could see the newly committed page and advance a second time.
            editor["world"]["objects"][-1]["authoredProperties"]["originPage"]=number(0)
            origin="@PixelAtelier."+handle+".originPage"
            declare(editor, handle+"-request", handle, bound,
                    [cell("originPage",prefix+"page","copy"),dict(kind=10,eventType=event)], "object-clicked")
            turns.append((handle+"-turn",event,all_of(
                dict(kind=0,path="nextPage" if delta<0 else "previousPage",op=0,operandPath=origin),
                dict(kind=0,path=prefix+"page",op=0,operandPath=origin))))
            continue
        declare(editor, handle+"-request", handle, bound,
                [dict(kind=1,path=prefix+"page",operand=number(delta)),
                 dict(kind=10,eventType="atelier-page-requested")], "object-clicked")
    if not coherent:
        turns.append(("atelier-turn-page","atelier-page-requested",dict(kind=0,path="page",op=0,operandPath=prefix+"page")))
    for lid, event, match in (
        *turns,
        ("atelier-resume-created","zone-entered",all_of(dict(kind=0,path="page",op=4,operand=number(3)),
             dict(kind=0,path="paintingKey",op=0,operandPath=prefix+"activeWork")))):
        # Scope Everyone lets the authored predicate find the participant
        # without registering a new per-painting click handler or Law.
        record = law(lid, "atelier-sheet", all_of(eq("book", book), eq("isPainting", True), match), attach, event=event)
        record["law"].update(scope=1,targets=[])
        write(root,"law",lid,record)
        editor["lawRefs"].append(lid)


def verify_history(root, deferred=False, archived=False):
    """Inspect the native save independently of any live aliases."""
    doc = sw.migration_root(root/"zones/PixelAtelier/zone.ecform")
    for obj in doc["world"]["objects"]:
        props = obj.get("authoredProperties", {})
        if props.get("isPainting") != value(True) and obj["objectID"] != "atelier-artwork":
            continue
        for kind in ("undo","redo"):
            for suffix in ("","2","3","4"):
                available = props["can"+kind.title()+suffix]["v"]
                field = props[kind+suffix]
                if deferred:
                    if field["t"] != "string" or bool(field["v"]) != available:
                        raise ValueError(f"Invalid stored snapshot {kind}{suffix}")
                    if not available:
                        continue
                    text = field["v"]
                    if archived:
                        if not re.fullmatch(r"field-z1:[0-9a-f]{64}", text):
                            raise ValueError("Expected a content key")
                        digest = text.split(":")[1]
                        packed = (root/"field-archive"/digest).read_bytes()
                        text = zlib.decompress(packed[4:])
                        if len(text)!=int.from_bytes(packed[:4],"big"):
                            raise ValueError("Invalid uncompressed length")
                        if hashlib.sha256(text).hexdigest()!=digest:
                            raise ValueError("Snapshot bytes do not match the key")
                    field = json.loads(text)
                    if field["t"] != "vector_field":
                        raise ValueError("Expected an archived vector field")
                pieces = field["v"]["astDefinition"]["pieces"]
                if len(pieces) != (257 if available else 1):
                    raise ValueError(f"{obj['objectID']} retained incorrect {kind}{suffix} history")


def verify_collection(root, previous, count):
    """Independently check native identity, continuity and origin after each process."""
    doc = sw.migration_root(root/"zones/PixelAtelier/zone.ecform")
    edges = {(r["entityA"], r["type"], r["entityB"]) for r in doc["formationRelations"]}
    born = {}
    for obj in doc["world"]["objects"]:
        props = obj.get("authoredProperties", {})
        if props.get("isPainting") != value(True) or props["page"]["v"] <= 3:
            continue
        name = obj["objectID"]
        if ((name, "branched-from", "atelier-sheet") not in edges or
                (name, "authored-by", sw.AUTHOR) not in edges):
            raise SystemExit("Missing prototype or author for "+name)
        key = props["paintingKey"]["v"]
        if not key or key in born:
            raise SystemExit("Missing or repeated painting key")
        born[key] = (name, props["page"]["v"])
    if (len(born) != count or len({name for name, _ in born.values()}) != count or
            {n for _, n in born.values()} != set(range(4, 4+count)) or
            not previous.items() <= born.items()):
        raise SystemExit("Collection changed identity, size or order")
    return born


def build(stage, verify):
    # Reuse configured flags and libraries. Replace the entry point and,
    # for verification only, compile storage with a publication probe.
    build_dir = REPO / "build"
    target = build_dir / "CMakeFiles/earthcall_webgpu.dir"
    src = REPO / "scripts/garden_room_main.cpp"
    exe = stage / ("walk" if verify else "GardenRoom")
    obj = exe.with_suffix(".o")
    with (stage/"build.log").open("w") as log:
        print(f"Building Garden Room. This can take several minutes. Keep Terminal open.\nBuild log: {log.name}", flush=True)
        def run(command):
            last = None
            with subprocess.Popen(command, cwd=build_dir, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, errors="replace") as proc:
                for line in proc.stdout:
                    log.write(line)
                    progress = re.match(r"^\[\s*(\d+)%\]", line)
                    if progress and progress[1] != last:
                        last = progress[1]
                        print(line.rstrip(), flush=True)
                        log.flush()
                if proc.wait():
                    raise SystemExit(f"Garden Room build failed. See {log.name}")
        run(["cmake", "--build", ".", "--target", "earthcall_webgpu", "-j6"])
        if not verify and exe.exists() and all(p.stat().st_mtime_ns < exe.stat().st_mtime_ns
                for p in (src, src.with_name("checkpoint_occurrence.hpp"), src.with_name("garden_projection.hpp"), build_dir/"earthcall_webgpu", target/"flags.make", target/"link.txt")):
            return exe
        flags = dict(line.split(" = ", 1) for line in (target/"flags.make").read_text().splitlines()
                     if " = " in line)
        compiler = ["/usr/bin/c++", *shlex.split(flags["CXX_DEFINES"]),
                    *shlex.split(flags["CXX_INCLUDES"]), *shlex.split(flags["CXX_FLAGS"])]
        print("Compiling the Garden Room launcher…", flush=True)
        run([*compiler, *(["-DGARDEN_ROOM_VERIFY"] if verify else []), "-c", str(src), "-o", str(obj)])
        link = shlex.split((target/"link.txt").read_text())
        link[next(i for i, arg in enumerate(link) if arg.endswith("/src/entry.cpp.o"))] = str(obj)
        if verify:
            storage = Path("src/Singularity/Storage/SaveSystem.cpp")
            probe = stage/"storage-probe.o"
            run([*compiler, "-DEARTHCALL_TEST_PUBLICATION_BOUNDARY", "-c", str(REPO/storage), "-o", str(probe)])
            slot, = (i for i, arg in enumerate(link) if arg.endswith("/"+str(storage)+".o"))
            link[slot] = str(probe)
        # A failed or interrupted link must not replace a playable edition.
        print("Linking Garden Room…", flush=True)
        with tempfile.TemporaryDirectory(dir=stage) as tmp:
            candidate = Path(tmp)/exe.name
            link[link.index("-o")+1] = str(candidate)
            run(link)
            candidate.replace(exe)
    return exe


def play_or_build(stage, prepared, verify):
    exe = stage/"GardenRoom"
    host = REPO/"scripts/garden_room_main.cpp"
    if stage.name == "garden-room-one-v1" and exe.is_file() and any(
            p.stat().st_mtime_ns >= exe.stat().st_mtime_ns for p in (host, host.with_name("garden_projection.hpp"))):
        prepared = False
    if prepared and not verify and exe.is_file() and not exe.is_symlink() and os.access(exe, os.X_OK):
        print("Opening the prepared Garden Room. Keep Terminal open while playing.", flush=True)
        return exe
    return build(stage, verify)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--play-prepared", action="store_true", help="Play this edition without rebuilding if already prepared")
    mode.add_argument("--prepare", action="store_true", help="Build and seed only")
    mode.add_argument("--verify", action="store_true", help="Exercise a separate disposable copy")
    mode.add_argument("--verify-safety", action="store_true", help="Exercise Pass 3 save, entry, link, and scale checks")
    parser.add_argument("--atelier", action="store_true", help="Use the separate Garden Room with Pixel Atelier")
    parser.add_argument("--exhibition", action="store_true", help="Use a separate Atelier with reversible hanging")
    parser.add_argument("--atomic", action="store_true", help="Continue v22 with guarded publication")
    parser.add_argument("--recheck", action="store_true", help="Continue v21 and recheck exclusions before exhibit")
    parser.add_argument("--distinct", action="store_true", help="Continue v20 with one contribution per work")
    parser.add_argument("--checked", action="store_true", help="Continue v19 with checked sculpture ranking")
    parser.add_argument("--continuity", action="store_true", help="Continue a saved v17 room in a separate v19 edition")
    parser.add_argument("--orientation", action="store_true", help="Preserve native orientation and report unsuccessful exhibits")
    parser.add_argument("--projections", action="store_true", help="Group native copies with the selected work")
    parser.add_argument("--catalogs", action="store_true", help="Invite declared rotating collections")
    parser.add_argument("--scoped", action="store_true", help="Invite scoped live screen providers")
    parser.add_argument("--providers", action="store_true", help="Rotate Shape Garden and Pixel Atelier listings independently")
    parser.add_argument("--listings", action="store_true", help="List multiple originals and rotate the wall")
    parser.add_argument("--live-offers", action="store_true", help="Offer or withdraw an original while running")
    parser.add_argument("--discovery", action="store_true", help="Compile invited workshop offers into a separate room")
    parser.add_argument("--archive", action="store_true", help="Retain field snapshots on disk in a separate room")
    parser.add_argument("--deferred", action="store_true", help="Decode retained history only on undo or redo")
    parser.add_argument("--compact", action="store_true", help="Allocate full history fields only when used")
    parser.add_argument("--coherent", action="store_true", help="Group selection transfers under one admission")
    parser.add_argument("--pins", action="store_true", help="Pin any current original independently")
    parser.add_argument("--collection", action="store_true", help="Create and browse new originals")
    parser.add_argument("--gallery", action="store_true", help="Three paintings, deeper history and a shared Ink frame")
    parser.add_argument("--pair", action="store_true", help="Open two paintings in a separate exhibition")
    resume = parser.add_mutually_exclusive_group()
    for edition in (1, 2, 3):
        resume.add_argument(f"--resume-exhibition-v{edition}", action="store_const", const=edition,
                            dest="resume", help=f"Open an existing v{edition} trial")
    parser.add_argument("--verify-canvas", action="store_true", help="Check Radiance recovery with --atomic --verify")
    args = parser.parse_args()
    if args.verify_canvas and not (args.atomic and args.verify):
        parser.error("--verify-canvas requires --atomic --verify")
    if args.atomic:
        args.recheck = True
    if args.recheck:
        args.distinct = True
    if args.distinct:
        args.checked = True
    if args.checked:
        args.continuity = True
    if args.continuity:
        if args.resume:
            parser.error("Continuity uses a separate v19 destination")
        args.orientation = True
    if args.orientation:
        args.projections = True
    if args.projections:
        args.catalogs = True
    if args.catalogs:
        args.scoped = True
    if args.scoped:
        args.providers = True
    if args.providers:
        args.listings = True
    if args.listings:
        args.live_offers = True
    if args.live_offers:
        args.discovery = True
    if args.discovery:
        args.archive = True
    if args.archive:
        args.deferred = True
    if args.deferred:
        args.compact = True
    if args.compact:
        args.coherent = True
    if args.coherent:
        args.pins = True
    if args.pins:
        args.collection = True
    if args.collection:
        args.gallery = True
    if args.gallery:
        args.pair = True
    if args.pair:
        args.exhibition = True
    if args.resume:
        if args.verify or args.verify_safety or args.exhibition:
            parser.error("Resume opens an existing trial only")
        args.exhibition = True
    if args.exhibition:
        args.atelier = True
    parent = REPO/"scratch/capture-verification"
    parent.mkdir(parents=True, exist_ok=True)
    verify_mode = args.verify or args.verify_safety
    if args.atelier and args.verify_safety:
        parser.error("The safety suite targets the original Garden Room layout")
    room_dir = "garden-room-atelier-v1" if args.atelier else "garden-room-v1"
    if args.exhibition:
        editions = [(23,args.atomic), (22,args.recheck), (21,args.distinct), (20,args.checked), (19,args.continuity), (18,args.orientation), (17,args.projections), (16,args.catalogs), (15,args.scoped), (14,args.providers), (13,args.listings), (12,args.live_offers), (11,args.discovery), ("10.2",args.archive), ("10.1",args.deferred), (10,args.compact), (9,args.coherent), (8,args.pins), (7,args.collection),
                    (6,args.gallery), (5,args.pair)]
        edition = args.resume or next((v for v, enabled in editions if enabled), 4)
        room_dir = f"garden-room-exhibition-v{edition}"
        if args.resume and not (parent/room_dir/"data/garden-room.json").is_file():
            parser.error(f"No v{args.resume} trial to reopen")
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
        if not (stage/"AGENTS.md").exists():
            (stage/"AGENTS.md").write_text("Disposable verification.\n" if verify_mode else
                "Playable Garden Room. Preserve authored work and all prior saves.\n")
        (stage/"saves").mkdir(exist_ok=True)
        for name in ("src", "imgui"):
            if not (stage/name).exists():
                (stage/name).symlink_to(REPO/name, target_is_directory=True)
        exe = play_or_build(stage, args.play_prepared, verify_mode)
        data = stage/"data"
        if not data.exists() and args.continuity:
            from garden_continuity import fork
            prior = 22 if args.atomic else 21 if args.recheck else 20 if args.distinct else 19 if args.checked else 17
            fork(parent/f"garden-room-exhibition-v{prior}"/"data",data,seed,sw.AUTHOR,verify_history,
                 checked=args.checked,distinct=args.distinct,recheck=args.recheck,atomic=args.atomic)
        elif not data.exists():
            with tempfile.TemporaryDirectory(dir=stage) as fresh:
                initial = Path(fresh)/"data"
                source = parent/"garden-room-exhibition-v5"/"data"
                import_previous = args.gallery and not verify_mode and (source/"zones/PixelAtelier/zone.ecform").exists()
                seed(initial, atelier=args.atelier, exhibition=args.exhibition, pair=args.pair,
                     gallery=args.gallery, source=source if import_previous else None, collection=args.collection, pinning=args.pins, coherent=args.coherent, compact=args.compact, deferred=args.deferred, archived=args.archive, discovery=args.discovery, live=args.live_offers, rotation=args.listings, providers=args.providers, scoped=args.scoped, catalogs=args.catalogs, projections=args.projections, orientation=args.orientation)
                initial.rename(data)
        elif (not (data/"garden-room.json").is_file() or data.is_symlink()
              or any(p.is_symlink() for p in data.rglob("*"))):
            raise SystemExit("Unexpected trial contents. Preserving them untouched.")
        elif not args.prepare:
            shutil.copytree(data, stage/("before-"+str(uuid.uuid4())))
        if args.prepare:
            return
        env = {k: v for k, v in os.environ.items() if not k.startswith("EARTHCALL_")}
        def run_phase(exe_path, substage, phase, log_name=None, *, expected_exit=0):
            log_path = stage/((log_name or phase or "session")+".log")
            if not verify_mode:
                print("Starting the Earthcall window…", flush=True)
            print("Session log", log_path, flush=True)
            with log_path.open("w") as log:
                result = subprocess.run([str(exe_path), phase], cwd=substage, env=dict(env, EARTHCALL_DATA=str(substage/"data")),
                               check=False, timeout=120 if verify_mode else None, stdout=log,
                               stderr=subprocess.STDOUT, pass_fds=(lock.fileno(),))
            if result.returncode != expected_exit:
                raise SystemExit(f"{phase} exited {result.returncode}, expected {expected_exit}. See {log_path}")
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

        if args.verify_canvas:
            verify_canvas(make_substage("canvas", copy_from=data), exe, run_phase, make_substage)
        if args.verify and args.checked:
            if args.atomic:
                # Test-only route restriction. Never add a prohibition to
                # the playable manifest or infer one from authorship.
                sub=make_substage("absence",copy_from=data)
                manifest=sub/"data/garden-room.json"
                trial=json.loads(manifest.read_text())
                candidate,=(r for r in trial["templates"][ROOM]
                            if r["identifier"]=="room-solid-candidate-"+W)
                body=candidate["law"]
                body["conditionModel"]=all_of(body["conditionModel"],
                    dict(kind=5,children=[dict(kind=2,relationType="fixture-suspended",otherId=SHOP)]))
                manifest.write_text(json.dumps(trial))
                run_phase(exe,sub,"checked-absence")
                sub=make_substage("alternatives",copy_from=data)
                original,absence=body["conditionModel"]["children"]
                body["conditionModel"]=all_of(original,dict(kind=4,children=[
                    absence,dict(kind=2,relationType="fixture-allowed",otherId=SHOP)]))
                (sub/"data/garden-room.json").write_text(json.dumps(trial))
                run_phase(exe,sub,"checked-alternatives")
                sub=make_substage("mixed",copy_from=data)
                route,=(r for r in trial["routes"] if r["button"]=="room-next-solid")
                route["readSet"]["alternativeSource"]=dict(subject="room-form",
                    keys=["fixtureFirst","fixtureBackup"])
                body["conditionModel"]=all_of(original,dict(kind=4,children=[
                    eq("@ShapeGarden.fixtureFirst",True),eq("@ShapeGarden.fixtureBackup",True),
                    dict(kind=2,relationType="fixture-allowed",otherId=SHOP)]))
                (sub/"data/garden-room.json").write_text(json.dumps(trial))
                run_phase(exe,sub,"checked-mixed")
                run_phase(exe,make_substage("relation",copy_from=data),"checked-relation")
                run_phase(exe,make_substage("cell",copy_from=data),"checked-cell")
                # Same temporary departure under two independently authored contracts.
                run_phase(exe,make_substage("snapshot",copy_from=data),"checked-snapshot")
                sub=make_substage("continuous",copy_from=data)
                manifest=sub/"data/garden-room.json"
                trial=json.loads(manifest.read_text())
                route,=(r for r in trial["routes"] if r["button"]=="room-next-solid")
                route["readSet"]["continuousSourceRoster"]=True
                manifest.write_text(json.dumps(trial))
                run_phase(exe,sub,"checked-continuous")
                del route["readSet"]["continuousSourceRoster"]
                for via in ("roster","formation"):
                    sub=make_substage("named-"+via,copy_from=data)
                    route["readSet"]["continuousSourceMembers"]=[dict(member="object-11",via=via)]
                    (sub/"data/garden-room.json").write_text(json.dumps(trial))
                    run_phase(exe,sub,"checked-named-"+via)
                del route["readSet"]["continuousSourceMembers"]
                route["readSet"]["continuousRoleMembers"]=[dict(
                    relationZone=SHOP, role="featured-work", formationZone=ROOM, formation="exhibited")]
                # The route never names a work. Only this disposable edge chooses one.
                for endpoint in ("object-11","object-6"):
                    sub=make_substage("role-"+endpoint,copy_from=data)
                    trial["membershipFixture"]=dict(
                        edge=dict(type="featured-work",entityA=SHOP,entityB=endpoint,directed=True),
                        group=dict(identifier="exhibited",members=[dict(id="object-11"),dict(id="object-6")]))
                    # Native Save Zone requires all named workshop Laws in the
                    # register. Hold the workshop for the writer process only.
                    writer=dict(trial,heldZones=[*trial["heldZones"],SHOP])
                    (sub/"data/garden-room.json").write_text(json.dumps(writer))
                    marker=sub/"data/.zone-group-v1"
                    room_path=sub/"data/homes"/ROOM/"home.ecform"
                    shop_path=sub/"data/zones"/SHOP/"zone.ecform"
                    interrupted=endpoint=="object-11"
                    if interrupted:
                        old=(shop_path.read_bytes(),room_path.read_bytes())
                        run_phase(exe,sub,"checked-role-save-precommit",expected_exit=83)
                        if marker.exists() or old!=(shop_path.read_bytes(),room_path.read_bytes()):
                            raise SystemExit("Uncommitted Zone group changed identity files")
                    run_phase(exe,sub,"checked-role-save-"+endpoint,expected_exit=84 if interrupted else 0)
                    if interrupted and (not marker.is_file() or old[0]==shop_path.read_bytes()
                                        or old[1]!=room_path.read_bytes()):
                        raise SystemExit("Did not interrupt between Zone publications")
                    # A fresh process receives the route but no seed graph.
                    del trial["membershipFixture"]
                    (sub/"data/garden-room.json").write_text(json.dumps(trial))
                    def check_saved_graph():
                        home_doc=sw.migration_root(sub/"data"/"homes"/ROOM/"home.ecform")
                        workshop=sw.migration_root(sub/"data"/"zones"/SHOP/"zone.ecform")
                        group,=(r for r in home_doc["storedSingulars"] if r["id"]=="exhibited")
                        edge,=(r for r in workshop["formationRelations"] if r["type"]=="featured-work")
                        if (group.get("memberZones")!={"object-11":SHOP,"object-6":SHOP} or
                                edge["entityA"]!=SHOP or edge["entityB"]!=endpoint or not edge["directed"]):
                            raise SystemExit("Incorrect persisted role or membership")
                    if interrupted:
                        # Simulate an independent edit in a separate disposable copy.
                        conflict=make_substage("role-conflict",copy_from=sub/"data")
                        edited=conflict/"data/homes"/ROOM/"home.ecform"
                        edited.write_bytes(old[1]+b"external edit")
                        run_phase(exe,conflict,"recover-role-conflict",expected_exit=1)
                        if ("Independent edit prevents group recovery" not in
                                (stage/"recover-role-conflict.log").read_text(errors="replace") or
                                edited.read_bytes()!=old[1]+b"external edit" or
                                not (conflict/"data/.zone-group-v1").exists()):
                            raise SystemExit("Recovery failed to preserve conflicting edit")
                        run_phase(exe,sub,"recover-role-interrupt",expected_exit=84)
                        if not marker.exists():
                            raise SystemExit("Marker retired before publication completed")
                    check_saved_graph()
                    run_phase(exe,sub,"checked-role-"+endpoint)
                    if marker.exists():
                        raise SystemExit("Zone group recovery did not retire journal")
                    check_saved_graph()
            if args.recheck:
                run_phase(exe,make_substage("late",copy_from=data),"checked-late")
                if args.atomic:
                    print("Late relisting and policy callback refused, retry accepted")
                else:
                    print("Known limit reproduced: relisting after the last per-work check can still allow a stale wrap.")
            if args.distinct:
                run_phase(exe,make_substage("change",copy_from=data),"checked-change")
                run_phase(exe,make_substage("duplicate",copy_from=data),"checked-duplicate")
            else:
                run_phase(exe,make_substage("control",copy_from=data),"checked-control")
            for phase in ("checked-refuse","checked-retry","checked-return"):
                run_phase(exe,stage,phase)
            for name in ("incomplete","wrapped"):
                if not filecmp.cmp(stage/(name+".png"),stage/(name+"-again.png"),shallow=False):
                    raise SystemExit("Changed on reopening: "+name)
            verify_history(data,True,True)
            print("Checked search, refusal, retry and wrap passed")
            return
        if args.verify and args.continuity and not args.checked:
            # Recorded December 22 v17 fixture only. The playable route has
            # no hardcoded page, pin or sculpture count.
            identities = verify_collection(data,{},2)
            ink_path = data/"materials/basic-pixel-canvas/material.json"
            def ink_texture():
                return json.loads(ink_path.read_bytes())["material"]["faceTextures"]
            original_ink = ink_texture()
            for phase in ("continuity-first","continuity-return"):
                run_phase(exe,stage,phase)
                identities = verify_collection(data,identities,3)
                if ink_texture()!=original_ink:
                    raise SystemExit("Ink changed during continuity check")
            def same(a,b):
                return filecmp.cmp(stage/(a+".png"),stage/(b+".png"),shallow=False)
            if (same("inherited","undone") or not same("inherited","redone") or
                    not same("inherited","inherited-again") or
                    not same("continuity-first-home","continuity-return-home")):
                raise SystemExit("Continuity viewport mismatch")
            verify_history(data,True,True)
            print("Home, inherited undo/redo, new page and reopening passed")
            return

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
            phases = ["paint", "repaint", "revisit"]
            pairs = [("together", "repaint-home"), ("repainted", "revisit-home")]
            if args.exhibition:
                phases[2:2] = ["unhang", "rehang"]
                pairs.extend([("taken-down", "still-down"), ("still-down", "edited-off-wall"),
                              ("still-down", "still-down-after-denial"), ("together", "rehung"),
                              ("repainted", "restored-painting")])
            if args.pair:
                phases.extend(["pair-paint", "pair-reopen", "pair-sanctum"])
                pairs.extend([("pair-paint-home", "pair-cold-home"),
                              ("pair-paint-home", "pair-reopen-home"),
                              ("pair-paint-easel", "pair-reopen-easel")])
            if args.catalogs:
                trial = make_substage("catalogs",copy_from=data)
                for phase in ("catalog-first","catalog-second","catalog-return"):
                    run_phase(exe,trial,phase)
            if args.scoped:
                trial = make_substage("scoped",copy_from=data)
                for phase in ("scope-hang","scope-unlist","scope-return"):
                    run_phase(exe,trial,phase)
                if filecmp.cmp(trial/"ebb.png",trial/"flow.png",shallow=False):
                    raise ValueError("Edited tide did not reach Home")
                if not filecmp.cmp(trial/"flow.png",trial/"flow-again.png",shallow=False):
                    raise ValueError("Tide changed on restart")
            if args.providers:
                trial = make_substage("providers", copy_from=data)
                start = ("providers-refuse","providers-retry") if args.projections else ("providers-create",)
                for phase in (*start,"providers-reopen","providers-return"):
                    run_phase(exe,trial,phase)
                if args.projections and not filecmp.cmp(trial/"projection-refused.png",
                                                        trial/"projection-reopened.png",shallow=False):
                    raise ValueError("Refused projection changed on reopen")
            if args.listings:
                trial = make_substage("listings", copy_from=data)
                for phase in ("list-create","list-reopen","list-unlisted"):
                    run_phase(exe,trial,phase)
                if filecmp.cmp(trial/"before-stroke.png",trial/"after-stroke.png",shallow=False):
                    raise ValueError("Later stroke did not reach the live pin")
            elif args.live_offers:
                trial = make_substage("live", copy_from=data)
                for phase in ("live-create","live-reopen","live-withdrawn"):
                    run_phase(exe,trial,phase)
                if not filecmp.cmp(trial/"live-hung.png",trial/"live-retained.png",shallow=False):
                    raise ValueError("Withdrawal changed a previously accepted pin")
            if args.discovery:
                trial = make_substage("offers", copy_from=data)
                for phase in ("offer-hang","offer-reopen"):
                    run_phase(exe,trial,phase)
                if not filecmp.cmp(trial/"dawn.png",trial/"dawn-again.png",shallow=False):
                    raise ValueError("Offer changed across restart")
            if args.compact:
                history = make_substage("history", copy_from=data)
                identities = {}
                for phase in ("history-fill","history-drain","history-return"):
                    run_phase(exe,history,phase)
                    verify_history(history/"data", args.deferred, args.archive)
                    identities = verify_collection(history/"data", identities, 7)
                    if args.archive and phase=="history-fill":
                        # Corrupt only a disposable copy. Keep the successful
                        # checkpoint intact for the normal retry and branch.
                        doc = sw.migration_root(history/"data/zones/PixelAtelier/zone.ecform")
                        easel, = (o for o in doc["world"]["objects"] if o["objectID"]=="atelier-artwork")
                        key = easel["authoredProperties"]["redo"]["v"].split(":")[1]
                        work = make_substage("damaged",copy_from=history/"data")
                        archive = work/"data/field-archive"
                        if len(list(archive.iterdir()))!=5:
                            raise ValueError("Repeated grabs of the same five fields failed to deduplicate")
                        original = archive/key
                        original.rename(work/"withheld")
                        run_phase(exe,work,"history-unavailable","archive-missing")
                        original.write_bytes(b"damaged")
                        run_phase(exe,work,"history-unavailable","archive-corrupt")
                        if original.read_bytes()!=b"damaged":
                            raise ValueError("Corrupt snapshot overwritten")
                        original.rename(work/"damaged-record")
                        (work/"withheld").rename(original)
                        run_phase(exe,work,"history-drain","archive-retry")
                        verify_history(work/"data",True,True)
            if args.coherent:
                run_phase(exe,make_substage("selection",copy_from=data),"selection-denied")
            if args.pins:
                pins = make_substage("pins", copy_from=data)
                for step in ("pin-create","pin-reopen","pin-return"):
                    run_phase(exe,pins,step)
                if not filecmp.cmp(pins/"four.png", pins/"four-again.png", shallow=False):
                    raise SystemExit("Pinned Home changed across restart")
            if args.collection:
                books = make_substage("books", copy_from=data)
                previous = {}
                for step, count in (("book-create", 3), ("book-reopen", 4), ("book-return", 4)):
                    run_phase(exe, books, step)
                    previous = verify_collection(books/"data", previous, count)
            if args.gallery:
                gallery = make_substage("gallery", copy_from=data)
                for step in ("gallery-create", "gallery-undo", "gallery-return"):
                    run_phase(exe, gallery, step)
                if not filecmp.cmp(gallery/"gallery-create-ink.png", gallery/"gallery-undo-ink.png", shallow=False):
                    raise SystemExit("Ink frame changed across restart")
            for phase in phases:
                if phase == "rehang":
                    # Interrupt a separate copy so no failed attempt can be
                    # hidden by a later successful retry in the same process.
                    trial = make_substage("interruption", copy_from=data)
                    shutil.copyfile(stage/"unhang.id", trial/"unhang.id")
                    identity = trial/"data"/"homes"/ROOM/"home.ecform"
                    prior = identity.read_bytes()
                    run_phase(exe, trial, "before-save", expected_exit=81)
                    if identity.read_bytes() != prior:
                        raise SystemExit("Interrupted request replaced Home before save")
                    run_phase(exe, trial, "after-save", expected_exit=82)
                    committed = identity.read_bytes()
                    if committed == prior:
                        raise SystemExit("Confirmed request did not replace Home")
                    # Simulate stale staging debris. Even a complete earlier
                    # identity at the newer timestamp must not win on reopen.
                    with identity.with_suffix(".ecform.tmp-abandoned").open("xb") as debris:
                        debris.write(prior)
                    run_phase(exe, trial, "recover")

                    # Interrupt the actual atomicWriteFile on each side of
                    # rename. Leave the complete losing file beside Home.
                    edge = make_substage("publication", copy_from=data)
                    shutil.copyfile(stage/"unhang.id", edge/"unhang.id")
                    final = edge/"data"/"homes"/ROOM/"home.ecform"

                    def verify_hanging(path, attempt):
                        saved = sw.migration_root(path)
                        item, = (o for o in saved["world"]["objects"] if o["objectID"] == "atelier-exhibit")
                        props = item["authoredProperties"]
                        expected = (edge/(attempt+".id")).read_text()
                        if (not expected or props["wantsPainting"] != value(True)
                                or props["paintingOccurrence"] != value(expected)):
                            raise SystemExit(f"Wrong painting request in {path}")

                    run_phase(exe, edge, "before-rename", expected_exit=83)
                    staged, = final.parent.glob("home.ecform.tmp-*")
                    verify_hanging(staged, "before-rename")
                    if final.read_bytes() != prior:
                        raise SystemExit("Staging changed the published Home")
                    run_phase(exe, edge, "after-rename", expected_exit=84)
                    verify_hanging(final, "after-rename")
                    verify_hanging(staged, "before-rename")
                    if (edge/"before-rename.id").read_bytes() == (edge/"after-rename.id").read_bytes():
                        raise SystemExit("The second request reused the abandoned occurrence")
                    run_phase(exe, edge, "recover-rename")
                run_phase(exe, stage, phase)
                if phase == "unhang":
                    # Check the saved projection AND the cell payload. The visible
                    # frame alone cannot establish what this checkpoint retained.
                    saved = sw.migration_root(data/"homes"/ROOM/"home.ecform")
                    item, = (o for o in saved["world"]["objects"] if o["objectID"] == "atelier-exhibit")
                    props = item["authoredProperties"]
                    view, = (b for b in item["propertyCellBindings"] if b["property"] == "canvas")
                    frame, = (b for b in item["propertyCellBindings"] if b["property"] == "emptyFrame")
                    if (props["wantsPainting"] != value(False) or view["mode"] != "Weak"
                            or frame["mode"] != "Shared" or view["cellKey"] != frame["cellKey"]
                            or not (props["canvas"] == props["emptyFrame"] == view["value"] == frame["value"])):
                        raise SystemExit("Home checkpoint did not relinquish the painting")
                    print("Saved exhibit and weak binding both contain only the local frame", flush=True)
            for before, after in pairs:
                if not filecmp.cmp(stage/(before+".png"), stage/(after+".png"), shallow=False):
                    raise SystemExit(f"Painting or sculpture changed between {before} and {after}")
            print(f"{len(pairs)} pairs of Home views matched byte for byte")
            return
        for phase in (["choose", "edit", "remove", "return"] if args.verify else [""]):
            run_phase(exe, stage, phase)
        if args.verify:
            for a, b in (("listed", "restored"), ("removed", "reopened")):
                if not filecmp.cmp(stage/(a+".png"), stage/(b+".png"), shallow=False):
                    raise SystemExit(f"Viewport changed across restart between {a} and {b}")
            print("Both Home frames matched byte for byte across restart")


def verify_canvas(sub, exe, run_phase, make_substage):
    import math
    import garden_canvas
    import garden_radiance

    root = sub/"data"
    garden_radiance.dress_in_place(root)
    garden_canvas.give(root)
    import garden_palette
    palette = make_substage("palette", copy_from=root)
    garden_palette.give(palette/"data", {})
    for phase in ("palette-write", "palette-read"):
        run_phase(exe, palette, phase)
    layout = make_substage("layout", copy_from=root)
    garden_palette.give(layout/"data", garden_palette.room.load(REPO/"scripts/garden_live_layout.json"))
    for phase in ("layout-write", "layout-read"):
        run_phase(exe, layout, phase)
    manifest = root/"garden-room.json"
    original = manifest.read_bytes()
    def paintings(folder):
        doc = sw.migration_root(folder/"zones/PixelAtelier/zone.ecform")
        works = {}
        for obj in doc["world"]["objects"]:
            props = obj.get("authoredProperties", {})
            if props.get("isPainting") == value(True):
                key = props["paintingKey"]["v"]
                if key in works:
                    raise AssertionError("Duplicate painting key")
                works[key] = props
        return works

    def strokes(work, width, height):
        if (work["columns"]["v"], work["rows"]["v"]) != (width, height):
            raise AssertionError("Wrong original size")
        canvas = work["canvas"]["v"]
        for field, expected in garden_canvas.geometry(width, height).items():
            actual = garden_canvas.at(canvas["astDefinition"], garden_canvas.PLACE[field])
            if not math.isclose(actual, expected, rel_tol=1e-6):
                raise AssertionError(f"Wrong canvas geometry for {field}: {actual} vs {expected}")
        cells = garden_canvas.read(canvas, width, height)
        return {(x, y): ink for y, row in enumerate(cells)
                for x, ink in enumerate(row) if ink != garden_canvas.PAPER}

    prior = set(paintings(root))
    run_phase(exe, sub, "canvas-create")
    saved = paintings(root)
    key, = saved.keys() - prior
    first = strokes(saved[key], 17, 16)
    if set(first) != {(0, 0)}:
        raise AssertionError(f"Unexpected first stroke {first}")
    split = make_substage("canvas-split", copy_from=root)

    # Only this writer defers Save, Hang and Pin into one group.
    trial = json.loads(original)
    close, = (r for r in trial["routes"] if r["button"] == "atelier-close")
    hang, = (r for r in trial["routes"] if r["button"] == "room-hang")
    pin, = (r for r in trial["routes"] if r["button"] == "room-pin-current")
    close["save"] = []
    hang["checkpoint"] = pin["checkpoint"] = False
    def interrupt_and_reopen(stage, separate):
        folder = stage/"data"
        home = folder/"homes"/ROOM/"home.ecform"
        marker = folder/".zone-group-v1"
        recipe = folder/"garden-room.json"
        prefix = stage.name
        recipe.write_text(json.dumps(trial))
        old_home = home.read_bytes()
        run_phase(exe, stage, prefix+"-write", expected_exit=84)
        if not marker.exists() or home.read_bytes() != old_home:
            raise AssertionError("Expected pending group and previous Home")
        published = paintings(folder)
        if strokes(published[key], 17, 16) != {**first, (16, 0): first[0, 0]}:
            raise AssertionError("Workshop did not publish both landscape strokes")
        if separate:
            other, = published.keys() - saved.keys()
            if strokes(published[other], 16, 17) != {(8, 16): first[0, 0]}:
                raise AssertionError("Wrong portrait stroke")
        recipe.write_bytes(original)
        run_phase(exe, stage, prefix+"-reopen")
        wall, = (o for o in sw.migration_root(home)["world"]["objects"] if o["objectID"] == "atelier-exhibit")
        if marker.exists() or wall["authoredProperties"]["pinnedKey"]["v"] != key or paintings(folder) != published:
            raise AssertionError("Incomplete painting recovery")
        return published

    interrupt_and_reopen(sub, False)
    before = interrupt_and_reopen(split, True)
    if not filecmp.cmp(sub/"recovered-painting.png", split/"recovered-painting.png", shallow=False):
        raise AssertionError("Changing the easel changed the recovered Home view")

    # Release the view explicitly while preserving the accepted selection.
    # The denial exists only in this disposable writer process.
    run_phase(exe, split, "canvas-suspend")
    folder = split/"data"
    home = folder/"homes"/ROOM/"home.ecform"
    wall, = (o for o in sw.migration_root(home)["world"]["objects"] if o["objectID"] == "atelier-exhibit")
    props = wall["authoredProperties"]
    bindings = {b["property"]: b for b in wall["propertyCellBindings"]}
    view, frame = bindings["canvas"], bindings["emptyFrame"]
    if (props["pinnedKey"]["v"] != key or props["wantsPainting"] != value(True)
            or props["pin"]["v"] != "current" or view["mode"] != "Weak"
            or view["cellKey"] != frame["cellKey"]
            or not (props["canvas"] == props["emptyFrame"] == view["value"] == frame["value"])):
        raise AssertionError("Suspended Home lost intent or retained a painting in the wall slot")
    other, = before.keys() - saved.keys()
    after = paintings(folder)
    if after[key] != before[key] or strokes(after[other], 16, 17) != {(x, 16): first[0, 0] for x in (7, 8)}:
        raise AssertionError("Editing the portrait changed the landscape or lost the new stroke")
    reference = split/"recovered-painting.png"
    if filecmp.cmp(reference, split/"suspended-painting.png", shallow=False):
        raise AssertionError("Suspension left the displayed picture unchanged")
    run_phase(exe, split, "canvas-return")
    if paintings(folder) != after or not filecmp.cmp(reference, split/"returned-painting.png", shallow=False):
        raise AssertionError("Returning the pin changed the originals or displayed a different view")

    policy = make_substage("canvas-policy", copy_from=folder)
    verify_persistent_pause(policy, split, key, exe, run_phase)
    verify_screen_handoff(make_substage("handoff", copy_from=policy/"data"), policy, exe, run_phase)


def verify_persistent_pause(stage, source, key, exe, run_phase):
    """Exercise an authored restoration condition in a disposable fork only."""
    import garden_continuity as codec

    root = stage/"data"
    home = root/"homes"/ROOM/"home.ecform"
    workshop = root/"zones/PixelAtelier/zone.ecform"
    initial = workshop.read_bytes()
    restore = root/codec.law_file("atelier-restore-pin")
    provenance = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24"
    doc = codec.load(home)
    wall, = (o for o in doc["world"]["objects"] if o["objectID"] == "atelier-exhibit")
    if "pausedKey" in wall["authoredProperties"] or "atelier-restore-pin" not in doc["lawRefs"]:
        raise AssertionError("Unexpected pin fixture")
    wall["authoredProperties"]["pausedKey"] = value("")
    record = codec.load(restore)
    condition = record["law"]["conditionModel"]
    record["law"]["conditionModel"] = all_of(condition, dict(
        kind=0, path="paintingKey", op=1, operandPath=PICTURE+"pausedKey"))
    for event, gate, actions in (
        ("trial-pin-paused", eq("pausedKey", ""),
         [cell("pausedKey", "pinnedKey", "copy"), cell("canvas", "emptyFrame", "weak")]),
        ("trial-pin-resumed", dict(kind=0, path="pausedKey", op=0, operandPath="pinnedKey"),
         [put("pausedKey", "")]),
    ):
        entry = law(event, "atelier-exhibit", all_of(identity("atelier-exhibit"), eq("pin", "current"),
                    eq("wantsPainting", True), gate), actions, event=event)
        entry["law"]["scope"] = 0
        if event == "trial-pin-paused":
            entry["law"]["actionModel"] = bind_together(*actions)
        entry["injected_by"] = provenance
        write(root, "law", event, entry)
        doc["lawRefs"].append(event)
    # The untouched source is the retained copy. Publish only verified encodings.
    for path, payload in ((restore, record), (home, doc)):
        candidate = path.with_name("staged-"+path.name)
        codec.store(candidate, payload)
        candidate.replace(path)

    def checkpoint(expected):
        saved, = (o for o in codec.load(home)["world"]["objects"] if o["objectID"] == "atelier-exhibit")
        props = saved["authoredProperties"]
        if (props["pausedKey"] != value(expected) or props["pinnedKey"] != value(key)
                or workshop.read_bytes() != initial):
            raise AssertionError("Pause changed the original or lost the pin")

    run_phase(exe, stage, "canvas-pause")
    checkpoint(key)
    run_phase(exe, stage, "canvas-cold")
    checkpoint("")
    run_phase(exe, stage, "canvas-resumed")
    checkpoint("")
    if not filecmp.cmp(stage/"live.png", stage/"resumed-late.png", shallow=False):
        raise AssertionError("Live return differs from the matching frame after restart")
    for name, baseline in (("cold", "suspended-painting"), ("resumed", "returned-painting")):
        if not filecmp.cmp(stage/(name+".png"), source/(baseline+".png"), shallow=False):
            raise AssertionError("Unexpected observation during "+name)


def verify_screen_handoff(stage, source, exe, run_phase):
    """Compare a still-current view, a released view and an admitted replacement."""
    import garden_continuity as codec

    root = stage/"data"
    home = root/"homes"/ROOM/"home.ecform"
    route = root/codec.law_file("room-atelier-route")
    doc, edit = codec.load(home), codec.load(route)
    wall, = (o for o in doc["world"]["objects"] if o["objectID"] == "atelier-exhibit")
    props = wall["authoredProperties"]
    prepared = dict(nextCanvas=props["emptyFrame"], nextFrame=props["frame"],
                    nextOpacityPath=value(PICTURE+"nextFrame"), nextColorPath=value(PICTURE+"nextCanvas"))
    if props.keys() & prepared.keys():
        raise AssertionError("Existing candidate slots")
    props.update(prepared)
    # Only the current, unsuspended Home presentation may invoke its Edit route.
    edit["law"]["conditionModel"] = all_of(edit["law"]["conditionModel"], eq(PICTURE+"pausedKey", ""),
        eq("@screen-channel.output.colorPath", PICTURE+"canvas"),
        eq("@screen-channel.output.opacityPath", PICTURE+"frame"))
    event = "trial-screen-request"
    request = law(event, "atelier-exhibit", identity("atelier-exhibit"), [], event=event)
    request["injected_by"] = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24"
    request["law"].update(scope=0, actionModel=screen_handoff(
        "nextCanvas", "@PixelAtelier.atelier-artwork.canvas",
        opacity_from="nextOpacityPath", color_from="nextColorPath"))
    write(root, "law", event, request)
    doc["lawRefs"].append(event)
    for path, payload in ((home, doc), (route, edit)):
        candidate = path.with_name("staged-"+path.name)
        codec.store(candidate, payload)
        candidate.replace(path)
    for phase, baseline in (("screen-retain", "resumed"), ("screen-release", "cold"), ("screen-accept", None)):
        run_phase(exe, stage, phase)
        for name in ("resumed", "cold"):
            same = filecmp.cmp(stage/(phase+".png"), source/(name+".png"), shallow=False)
            if same != (baseline == name):
                raise AssertionError("Wrong visible result for "+phase)
    run_phase(exe, stage, "screen-reference")
    if not filecmp.cmp(stage/"screen-accept.png", stage/"screen-reference.png", shallow=False):
        raise AssertionError("Admitted Screen differs from the ordinary portrait pin")


if __name__ == "__main__":
    main()
