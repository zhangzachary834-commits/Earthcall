"""Zach's live painted surfaces. First Mover on the unpublished One Room copy.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 15:47 PST.
"""
import base64
from contextlib import contextmanager
import json
import socket
import struct
import threading

import garden_stencil as old
from garden_stencil import CUT, QUEUE, STATUS, canvas, mosaic, palette, room, saved, select, value

AGENT = "Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29 15:47 PST"
RECORD = "garden-live-stencil.json"


def applied(root):
    return (root/RECORD).is_file()


def give(root):
    # Drain a real previous-edition request once before installing live Laws.
    if old.pending(root):
        old.publish(root)
    zone = saved(root, "zones", palette.PIXEL)
    doc = room.load(zone)
    props = select(doc, CUT)["authoredProperties"]
    if "liveTarget" in props:
        raise ValueError("Existing live stencil slot")
    props["liveTarget"] = value("")
    status = select(doc, STATUS)
    status.update(displayName="Paint a shape", label2D="Paint a shape")
    originals = room.load(root/old.RECORD)["originals"]
    resets = {}
    for key in room.load(root/mosaic.RECORD)["roster"]:
        obj = select(doc, key)
        name = "garden-inlay-"+key
        mat, = (m for m in doc["materials"] if m["name"] == name)
        if obj["materialId"] != name:
            raise ValueError("Review changed stone material")
        if "stencilSource" in obj["authoredProperties"]:
            raise ValueError("Existing stencil provenance")
        obj["authoredProperties"]["stencilSource"] = value("")
        resets[key] = originals.get(key, [obj["authoredProperties"][old.REGION], mat["faceTextures"][0]])
    for key in (CUT, "garden-stencil-round"):
        path = root/room.law_file(key+"-request")
        rec = room.load(path)
        group, notify = rec["law"]["actionModel"]["children"][0]["afterWrite"]
        write = group["bindTogether"][0]
        if (rec["law"]["targets"] != [key] or write != old.cell(QUEUE+"targetStone", mosaic.STATE+"moving", "copy")
                or notify["children"] != [old.cell("@"+STATUS+".displayName", "receipt", "copy")]):
            raise ValueError("Review changed stencil request")
        write["path"] = QUEUE+"liveTarget"
        notify["children"] = [dict(kind=10, eventType="surface-projection-requested", publishSubject=key)]
        rec.update(projection_by=AGENT)
        room.store(path, rec)
    room.store(zone, doc)
    room.store(root/RECORD, dict(authors=[palette.AUTHOR], injected_by=AGENT, resets=resets))


def compile_surface(root, resets, request):
    original = resets[request["key"]]
    if request["operation"] == "round":
        return original
    if request["operation"] != "cut":
        raise ValueError("Unexpected projection")
    w, h = (request[k] for k in canvas.SIZE)
    if any(d != int(d) or not 1 <= d <= canvas.SIDE for d in (w, h)):
        raise ValueError("Bad dimensions")
    inks = canvas.read(canvas.snapshot(root, request["imprint"]), int(w), int(h))
    return old.surface([[p != canvas.PAPER for p in row] for row in inks])


def serve(sock, root, resets):
    # The worker only reads immutable snapshots. No room edits or executable
    # paths cross the socket. The native caller retains publication authority.
    try:
        with sock, sock.makefile("rb") as reader:
            while line := reader.readline(1024):
                if not line.endswith(b"\n"):
                    return
                pixels = b""
                try:
                    result = compile_surface(root, resets, json.loads(line))
                    if result:
                        region, plate = result
                        side = plate["width"]
                        raw = base64.b64decode(plate["pixelsB64"], validate=True)
                        if not 1 <= side <= 1024 or side != plate["height"] or len(raw) != 4*side*side:
                            raise ValueError("Invalid plate")
                        header = dict(side=side, region=region)
                        pixels = raw
                    else:
                        header = dict(error="Blank painting")
                except (ValueError, KeyError, IndexError, TypeError, OSError) as error:
                    print("Cannot project stencil:", error, flush=True)
                    header = dict(error="Invalid snapshot")
                message = json.dumps(header, separators=(",", ":"), allow_nan=False).encode()
                sock.sendall(struct.pack("=I", len(message))+message+pixels)
    except (BrokenPipeError, ConnectionResetError):
        pass


@contextmanager
def channel(root, env):
    if not applied(root):
        yield ()
        return
    resets = room.load(root/RECORD)["resets"]
    local, child = socket.socketpair()
    worker = threading.Thread(target=serve, args=(local, root, resets), daemon=True)
    worker.start()
    with child:
        env["EARTHCALL_PROJECTION_FD"] = str(child.fileno())
        yield (child.fileno(),)
    worker.join(timeout=2)
