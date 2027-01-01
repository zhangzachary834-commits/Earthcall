"""Pixel Atelier paintings whose size a Person authors, and whose ink fills its cells edge to edge.

Zach, 2026-12-24: "I WANT TO BE ABLE TO AUTHOR THE DIMENSIONS OF THE PIXEL PAINTING INSTEAD OF BEING
STUCK WITH 16 x 16", and "FILLING A PIXEL IN SHOULD ALSO FILL IN THE EDGES ... each pixel filling in
their own half of the outline space".

Authored data only; the engine is unchanged. The Atelier and its Laws are Astra's (Codex / GPT-6.3
Astra; the first grid was Gemini 4 Hydrogen's). This edition changes three things:

  the picture  was 256 rectangles and an outline colour. It is now one expression that finds the cell
               under a point from the size of a cell, so five numbers resize it. It holds SIDE x SIDE
               cells whatever is showing: a smaller size hides cells and never erases them.
  the paper    is one number past the last ink. An ink is one number, 0xRRGGBB. Only paper draws an
               outline, inside its own cell, so an ink reaches all four edges of its cell: its half
               of every outline it shares.
  the Laws     were one per cell. Now one finds the cell under the pointer, one lays the ink, and one
               per row writes it. Clear, Undo and Redo keep the size.

The text of the expression never changes with paint or size, only its numbers, so the engine
compiles its shader once.

Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-24.
"""
from __future__ import annotations

import copy
import hashlib
import re
import zlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import uuid

import author_home_neighbors as art
import garden_continuity as room
from home_swatch_trial import AUTHOR, cell, identity, law

AGENT = "Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm / authored painting size 2026-12-24"
RECORD = "paintingSize"                                   # in the room's manifest: this edition is applied
DRESSED = Path("garden-radiance.json")
SIDE = 32                                                 # the most cells a side can show
ERASER = (2.0, 2.0, 2.0)                                  # a brush past white lays PAPER
SMALLEST = 1
BLOCKS = (SIDE + 2)//3
SIZES = ((8, 8), (16, 16), (24, 24), (32, 32))
U, V, W, H = 196/1280, 128/720, 448/1280, 448/720         # Astra's square, as the pointer Laws read it
PAPER = 0x1000000                                         # an unpainted cell; an ink is 0xRRGGBB
WHITE, OUTLINE, MAT = (1.0, 1.0, 1.0), (0.055, 0.068, 0.11), (0.055, 0.068, 0.11)
RIM = 0.8/448                                             # half an outline, as a part of the square
ATELIER = "zones/PixelAtelier/zone"
EASEL = "@PixelAtelier.atelier-artwork."
SIZE = ("columns", "rows")
OLD_CELL = "atelier-pixel-"

num = art._const_math_node
vec = art._vec3_math_node


def n(op, *kids, **more):
    return dict(more, op=op, children=[num(k) if isinstance(k, (int, float)) else copy.deepcopy(k) for k in kids])


def var(name):
    return {"op": 1, "var": name}


def add(a, b): return n(4, a, b)
def sub(a, b): return n(5, a, b)
def times(a, b, op=6): return n(op, a, b)               # op 9 is part by part
def largest(a, b): return n(21, a, b)
def absolute(a): return n(25, a)
def unit(a): return n(26, a, 0.0, 1.0)
def lane(a, which): return n(3, a, arg=which)
def floor(a): return n(12, a, arg="Floor")               # the engine floors a vector
def floored(a): return lane(floor(n(2, a, 0.0, 0.0)), "x")
def let(name, value, body): return n(41, value, body, var=name)


def number(v):
    return dict(t="double", v=float(v))


# ---- the picture ----------------------------------------------------------------------------------

def _balanced(items, op=32):
    """Sum in a balanced tree. Returns the node and each item's path of child numbers."""
    if len(items) == 1:
        return items[0], [()]
    half = len(items)//2
    (a, pa), (b, pb) = _balanced(items[:half], op), _balanced(items[half:], op)
    return {"op": op, "children": [a, b]}, [(0, *p) for p in pa] + [(1, *p) for p in pb]


def geometry(columns, rows):
    """The five numbers that depend on the size, by the place each has in the picture."""
    fit = float(max(columns, rows))                       # cells along the square's side: cells stay square
    return dict(fit=fit, middleU=columns/2 + 1, middleV=rows/2 + 1,      # cells count from 1: a stored 0 is no term
                halfU=W*columns/fit/2, halfV=H*rows/fit/2)


def one_of(which):
    """(1,0,0), (0,1,0) or (0,0,1) as `which` is 1, 2 or 3."""
    apart = absolute(sub(n(2, which, which, which), vec((1.0, 2.0, 3.0))))
    return n(26, sub(vec((1.0, 1.0, 1.0)), apart), vec((0.0,)*3), vec((1.0,)*3))     # scalar limits do not lower


def _build(columns, rows, inks):
    g = geometry(columns, rows)
    across = lambda axis, at, size: times(sub(var(axis), at), 1/size)     # -1/2 .. 1/2 across the square
    x = add(times(var("fit"), across("u", U + W/2, W)), g["middleU"])
    y = add(times(var("fit"), across("v", V + H/2, H)), g["middleV"])
    cell_at = lambda axis: floored(var(axis))                              # counted from 1
    block_at = lambda axis: floored(times(add(var(axis), 2.0), 1/3))        # its block of three, from 1
    on = lambda which, wanted: unit(sub(1.0, absolute(sub(which, wanted + 1.0))))
    # Nine cells stand in a matrix M. Between a row vector e and a column vector f, e M f is one of them,
    # and the same e and f serve every block, so one masked sum of blocks picks the cell under the point.
    bands, inside = [], None
    for down in range(BLOCKS):
        def block(over):
            held = [inks[y*SIDE + x] if (x := 3*over + a) < SIDE and (y := 3*down + b) < SIDE else PAPER
                    for b in range(3) for a in range(3)]
            return dict(op=30, rows=3, cols=3, children=[num(v) for v in held])
        band, inside = _balanced([dict(op=34, children=[on(block_at("across"), k), block(k)]) for k in range(BLOCKS)])
        bands.append(dict(op=34, children=[on(block_at("down"), down), band]))
    total, outside = _balanced(bands)
    # Clamped, so a point the two roundings disagree about still belongs to a cell.
    within = lambda axis: one_of(n(26, sub(cell_at(axis), times(sub(block_at(axis), 1.0), 3.0)), 1.0, 3.0))
    picked = n(7, within("down"), n(36, total, within("across")))
    # 0xRRGGBB to its three parts. Paper is one past the last ink, so its red reads 256.
    shifted = times(var("ink"), vec((1/65536, 1/256, 1.0)))
    parts = sub(floor(shifted), times(floor(times(shifted, vec((0.0, 1/256, 1/256)), op=9)), 256.0))
    blank = unit(sub(var("ink"), 0xFFFFFF))
    off = lambda axis: absolute(sub(sub(var(axis), cell_at(axis)), 0.5))
    rim = unit(times(sub(largest(off("across"), off("down")), sub(0.5, times(var("fit"), RIM))), 400.0))
    paper = sub(vec((WHITE[0] - 256/255, *WHITE[1:])), times(rim, vec(tuple(w - o for w, o in zip(WHITE, OUTLINE)))))
    shown = let("ink", picked, add(times(parts, 1/255), times(blank, paper)))
    box = n(21, sub(absolute(sub(var("u"), U + W/2)), g["halfU"]), sub(absolute(sub(var("v"), V + H/2)), g["halfV"]))
    drawn = let("fit", g["fit"], let("across", x, let("down", y, shown)))
    pieces = [dict(mathNode=drawn, where=box), dict(mathNode=vec(MAT))]
    return pieces, {(3*k + a, 3*down + b): (*o, 1, *i, 1, 3*b + a) for down, o in enumerate(outside)
                    for k, i in enumerate(inside) for b in range(3) for a in range(3)}


def field(pieces):
    return dict(t="vector_field", v=dict(mode="AST", astDefinition=dict(input="u", pieces=pieces)))


def picture(columns=16, rows=16, inks=None):
    """A painting. `inks` is one number a stored cell, left to right and top to bottom."""
    return field(_build(columns, rows, inks or [PAPER]*(SIDE*SIDE))[0])


_PATHS = _build(16, 16, [PAPER]*(SIDE*SIDE))[1]
_LETS = "pieces.0.mathNode" + ".children.1"*3             # inside fit, across, down: let ink = e . (sum f)
_SUM = _LETS + ".children.0.children.1.children.0"
_NUMBER = ".scalarForm.terms.0.c"
PLACE = dict(fit="pieces.0.mathNode.children.0" + _NUMBER,
             middleU="pieces.0.mathNode.children.1.children.0.children.1" + _NUMBER,
             middleV="pieces.0.mathNode.children.1.children.1.children.0.children.1" + _NUMBER,
             halfU="pieces.0.where.children.0.children.1" + _NUMBER,
             halfV="pieces.0.where.children.1.children.1" + _NUMBER)


def cell_path(column, row):
    return ".".join([_SUM, *(f"children.{k}" for k in _PATHS[column, row])]) + _NUMBER


def at(tree, path):
    for step in path.split("."):
        tree = tree[int(step)] if isinstance(tree, list) else tree[step]
    return tree


# ---- reading a painting, old or new ---------------------------------------------------------------

def is_first(v):
    """The first edition's grid: 256 rectangles, one constant colour each, and an outline."""
    ps = v["astDefinition"]["pieces"] if v.get("mode") == "AST" else ()
    return len(ps) == 257 and "where" not in ps[-1] and all(
        "where" in p and p["mathNode"]["op"] == 2 and all(c["op"] == 0 for c in p["mathNode"]["children"]) for p in ps[:-1])


def colour(node):
    return tuple(sum(t["c"] for t in c["scalarForm"]["terms"]) for c in node["children"])


def packed(rgb):
    """A colour as 0xRRGGBB, the nearest a screen of eight bits a channel can show."""
    return sum(int(min(max(c, 0.0), 1.0)*255 + 0.5) << shift for c, shift in zip(rgb, (16, 8, 0)))


def first_inks(v):
    """The first grid's 256 colours. Its blank cells and its eraser were both pure white: they are paper."""
    got = [colour(p["mathNode"]) for p in v["astDefinition"]["pieces"][:256]]
    return [PAPER if c == WHITE else packed(c) for c in got]


def grown(v):
    """The same painting in the new form, its 16 x 16 cells in the first corner of the larger store."""
    old, inks = first_inks(v), [PAPER]*(SIDE*SIDE)
    for k, ink in enumerate(old):
        inks[(k//16)*SIDE + k % 16] = ink
    return picture(16, 16, inks)["v"]


def read(v, columns, rows):
    """What a new painting shows: rows of 0xRRGGBB numbers, PAPER where nothing is painted."""
    tree = v["astDefinition"]
    return [[int(at(tree, cell_path(i, j))) for i in range(columns)] for j in range(rows)]


# ---- the Laws ------------------------------------------------------------------------------------

def compare(path, op, other):
    """op: 0 is equal, 1 differs, 2 below, 3 at most, 4 above, 5 at least. `other`: a value or a path."""
    if isinstance(other, str):
        return dict(kind=0, path=path, op=op, operandPath=other)
    return dict(kind=0, path=path, op=op, operand=dict(t="bool", v=other) if isinstance(other, bool) else number(other))


def every(*conditions): return dict(kind=3, children=list(conditions))
def either(*conditions): return dict(kind=4, children=list(conditions))
def sequence(*actions): return dict(kind=5, children=list(actions))
def setting(path, v): return dict(kind=0, path=path, operand=number(v))


def mapped(path, node, where=None, **reads):
    piece = dict(mathNode=node)
    if where:
        piece["where"] = where
    return dict(kind=8, path=path, function=dict(input="x", pieces=[piece]), bindings=reads)


def only_at(path, source, chooser, wanted):
    """Copy `source` to `path` when `chooser` reads `wanted`. A `copy` binding would ignore the guard."""
    return mapped(path, var("source"), sub(absolute(sub(var("chosen"), wanted)), 0.25), source=source, chosen=chooser)


def fitting():
    """Give the picture on the easel the five numbers of its columns and rows."""
    c, r, fit = var("columns"), var("rows"), largest(var("columns"), var("rows"))
    of = dict(fit=fit, middleU=add(times(c, .5), 1), middleV=add(times(r, .5), 1),
              halfU=n(23, times(c, W/2), fit), halfV=n(23, times(r, H/2), fit))
    return [mapped(EASEL + "canvas.astDefinition." + PLACE[k], node, columns=EASEL + "columns", rows=EASEL + "rows")
            for k, node in of.items()]


def remembering(clear):
    """Astra's undo step: the guarded pair whose first half keeps the picture. Read from her Clear."""
    pair, = clear["law"]["actionModel"]["children"]
    keep, edits = pair["afterWrite"]
    if "bindTogether" not in keep or edits["children"] != [cell("canvas", "blank", "copy")]:
        raise ValueError("Clear is not the Law this edition knows")
    return keep


def laws(clear):
    """The painting and sizing Laws, in the order they are to be heard."""
    guard = copy.deepcopy(clear["law"]["conditionModel"]["children"][0])      # the Atelier's picture is the one shown
    pointer = "@interaction-channel."
    pressed = every(guard, identity("atelier-artwork"), compare("@atelier-chrome.enabled", 0, True),
                    compare(pointer + "pointerLocked", 0, False), compare(pointer + "leftDown", 0, True),
                    compare(pointer + "pointerU", 5, U), compare(pointer + "pointerU", 2, U + W),
                    compare(pointer + "pointerV", 5, V), compare(pointer + "pointerV", 2, V + H))
    made = []

    def declare(name, subject, condition, actions, *, event=None, level=False):
        record = law(name, subject, condition, actions, event=event)
        record["injected_by"] = AGENT
        record["law"]["activation"] = 0 if event else 1 if level else 2
        if event == "object-clicked":
            record["law"]["scope"] = 0
        made.append(record)

    fit = largest(var("columns"), var("rows"))
    under = lambda size, middle, half: floored(add(n(23, times(sub(var("at"), middle), fit), 2*half), times(var(size), .5)))
    both = dict(columns="columns", rows="rows")
    bytes_ = floor(add(times(n(2, var("r"), var("g"), var("b")), 255.0), vec((.5, .5, .5))))
    ink = mapped("laidInk", n(26, n(7, bytes_, vec((65536.0, 256.0, 1.0))), 0.0, PAPER), **{      # as `packed`
        c: f"brush.astDefinition.pieces.0.mathNode.children.{k}{_NUMBER}" for k, c in enumerate("rgb")})
    declare("atelier-aim", "atelier-artwork", pressed,
            [mapped("aimColumn", under("columns", U + W/2, W/2), at=pointer + "pointerU", **both),
             mapped("aimRow", under("rows", V + H/2, H/2), at=pointer + "pointerV", **both)], level=True)
    declare("atelier-lay", "atelier-artwork",
            every(pressed, compare("aimColumn", 5, 0), compare("aimColumn", 2, "columns"),
                  compare("aimRow", 5, 0), compare("aimRow", 2, "rows"),
                  either(compare("aimColumn", 1, "laidColumn"), compare("aimRow", 1, "laidRow"))),
            [cell("laidColumn", "aimColumn", "copy"), cell("laidRow", "aimRow", "copy"), ink,
             dict(kind=5, afterWrite=[remembering(clear), sequence(
                 dict(kind=1, path="revision", operand=dict(t="int", v=1)),
                 dict(kind=10, eventType="atelier-ink-laid"))])], level=True)
    declare("atelier-lift", "atelier-artwork", every(identity("atelier-artwork"), compare(pointer + "leftDown", 0, False)),
            [setting(k, -1) for k in ("aimColumn", "aimRow", "laidColumn", "laidRow")])
    for row in range(SIDE):
        declare(f"atelier-lay-row-{row}", "atelier-artwork", every(identity("atelier-artwork"), compare("laidRow", 0, row)),
                [only_at("canvas.astDefinition." + cell_path(column, row), "laidInk", "laidColumn", column) for column in range(SIDE)], event="atelier-ink-laid")

    for axis, what in (("columns", "width"), ("rows", "height")):
        for sign, step, bound in (("less", -1, compare(EASEL + axis, 4, SMALLEST)), ("more", 1, compare(EASEL + axis, 2, SIDE))):
            handle = f"atelier-{what}-{sign}"
            declare(handle + "-step", handle, every(identity(handle), bound),
                    [dict(kind=1, path=EASEL + axis, operand=number(step)), *fitting()], event="object-clicked")
        label = f"atelier-{what}"
        declare(label + "-says", label, every(identity(label), compare("said", 1, EASEL + axis)),
                [cell("said", EASEL + axis, "copy"),
                 *(only_at("displayName", f"say{k}", "said", k) for k in range(SMALLEST, SIDE + 1))], level=True)
    for columns, rows in SIZES:
        handle = f"atelier-size-{columns}x{rows}"
        declare(handle + "-choose", handle, identity(handle),
                [setting(EASEL + "columns", columns), setting(EASEL + "rows", rows), *fitting()], event="object-clicked")
    return made


def controls(doc):
    """Width and height under the painting, and four sizes to jump to. Returns the handles added."""
    import home_exhibition_trial as ex
    before, keep = len(doc["world"]["objects"]), ex.INJECTOR
    ex.INJECTOR = AGENT
    try:
        teal, navy = (.085, .33, .35), (.11, .16, .24)
        for what, called, x in (("width", "Width", 196), ("height", "Height", 424)):
            ex.button(doc, f"atelier-{what}-less", "-", x, 590, 44, teal)
            ex.button(doc, f"atelier-{what}", f"{called} 16", x + 50, 590, 120, navy)
            props = doc["world"]["objects"][-1]["authoredProperties"]
            props["said"] = number(16)
            props.update({f"say{k}": dict(t="string", v=f"{called} {k}") for k in range(SMALLEST, SIDE + 1)})
            ex.button(doc, f"atelier-{what}-more", "+", x + 176, 590, 44, teal)
        for k, (columns, rows) in enumerate(SIZES):
            ex.button(doc, f"atelier-size-{columns}x{rows}", f"{columns} x {rows}", 196 + 114*k, 642, 106, teal)
    finally:
        ex.INJECTOR = keep
    return [o["objectID"] for o in doc["world"]["objects"][before:]]


# ---- a room --------------------------------------------------------------------------------------

def _pictures(x, change):
    """Apply `change` to every first-edition grid under x, wherever it is kept."""
    if isinstance(x, dict):
        if isinstance(x.get("astDefinition"), dict) and is_first(x):
            return change(x)
        return {k: _pictures(v, change) for k, v in x.items()}
    return [_pictures(v, change) for v in x] if isinstance(x, list) else x


def _easels(doc):
    return [o for o in doc["world"]["objects"] if o["objectID"] == "atelier-artwork" or "isPainting" in o.get("authoredProperties", {})]


def applied(root):
    return RECORD in room.load(root/room.MANIFEST)


# Zach asked for one continuing room without losing the hand's previous marks.
# Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-27 11:17 PST.
# Match SaveSystem::readFieldSnapshot. No change to the engine codec.
HISTORY = {side + suffix for side in ("undo", "redo") for suffix in ("", "2", "3", "4")}
LIMIT = 16*1024*1024


def snapshot(root, ref):
    if not re.fullmatch("field-z1:[0-9a-f]{64}", ref):
        raise ValueError("Unknown painting history reference")
    file = root/"field-archive"/ref[9:]
    if file.resolve() != file.absolute() or not file.is_file() or file.stat().st_size > LIMIT + 65536:
        raise ValueError(f"Missing, redirected or oversized history: {file}")
    data = file.read_bytes()
    size = int.from_bytes(data[:4], "big")
    if not 0 < size <= LIMIT:
        raise ValueError("Invalid painting history length")
    stream = zlib.decompressobj()
    try:
        raw = stream.decompress(data[4:], size+1)
    except zlib.error as exc:
        raise ValueError("Corrupt painting history") from exc
    if (len(raw) != size or not stream.eof or stream.unused_data or
            hashlib.sha256(raw).hexdigest() != ref[9:]):
        raise ValueError("Painting history payload mismatch")
    field = json.loads(raw)
    if field.get("t") != "vector_field":
        raise ValueError("Unexpected painting history type")
    return field["v"]


def archive(root, picture_value):
    # ActionModel::convertField accepts only byte-exact native JSON. Preserve
    # the VectorField defaults and the native sorted key order, including on undo.
    raw = json.dumps(dict(t="vector_field", v=picture_value), allow_nan=False,
                     sort_keys=True, separators=(",", ":")).encode()
    if len(raw) > LIMIT:
        raise ValueError("Oversized painting history")
    digest = hashlib.sha256(raw).hexdigest()
    path = root/"field-archive"/digest
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        with path.open("xb") as out:
            out.write(len(raw).to_bytes(4, "big")+zlib.compress(raw, 1))
    ref = "field-z1:"+digest
    if snapshot(root, ref) != picture_value:
        raise ValueError("History did not round trip")
    return ref


def convert_history(root, ref):
    old = snapshot(root, ref)
    if not is_first(old):
        raise ValueError("Expected a legacy 16 × 16 history picture")
    new = archive(root, {**old, **grown(old)})
    rows = read(snapshot(root, new), 16, 16)
    if sum(rows, []) != first_inks(old):
        raise ValueError("Undo picture changed during conversion")
    return new


def install(root):
    """Give the room under `root` this edition. Every Law it retires stays on disk, unreferenced."""
    root = Path(root)
    if applied(root):
        raise ValueError("This room already has authored painting sizes")
    found = [p for s in (".json", ".ecform") if (p := root/(ATELIER + s)).exists()]
    if not found:
        raise ValueError("No Pixel Atelier in this room")
    clear = room.load(root/room.law_file("atelier-tool-clear"))
    new = laws(clear)
    for record in new:
        if (root/room.law_file(record["identifier"])).exists():
            raise ValueError("A Law of that name exists: " + record["identifier"])

    documents = [p for folder in ("homes", "zones") for p in sorted((root/folder).rglob("*")) if p.suffix in (".json", ".ecform")]
    for path in documents:
        doc = room.load(path)
        after = _pictures(doc, grown)
        if path in found:
            _atelier(root, after, [r["identifier"] for r in new], (root/DRESSED).is_file())
        if after != doc:
            room.store(path, after)
    for record in new:
        room.store(root/room.law_file(record["identifier"]), record)
    _retrofit(root, clear)
    manifest = room.load(root/room.MANIFEST)
    manifest[RECORD] = dict(side=SIDE, author=AUTHOR, injected_by=AGENT)
    room.store(root/room.MANIFEST, manifest)


def _atelier(root, doc, names, dressed):
    kept = {}                                             # a shared cell's value is also written where it is bound
    for being in _easels(doc):
        props = being["authoredProperties"]
        props.update(columns=number(16), rows=number(16))
        for slot in [props, *({b["property"]: b["value"]} for b in being.get("propertyCellBindings", []) if "value" in b)]:
            for key in list(slot):
                # docs/Reflections on Earthcall's Progression/The_Small_Difference_That_Carries_the_World.md#act-vi--the-hand-finds-what-another-hand-has-made
                if key in HISTORY and slot[key].get("t") == "string" and slot[key]["v"]:
                    ref = slot[key]["v"]
                    if ref not in kept:
                        kept[ref] = convert_history(root, ref)
                    slot[key]["v"] = kept[ref]
        if "caption" in props:
            props["caption"]["v"] = props["caption"]["v"].replace("    /    16 x 16", "")
    easel, = (o for o in doc["world"]["objects"] if o["objectID"] == "atelier-artwork")
    easel["authoredProperties"].update(
        {k: number(-1) for k in ("aimColumn", "aimRow", "laidColumn", "laidRow")}, laidInk=number(PAPER))
    brush = easel["authoredProperties"]["brush"]["v"]["astDefinition"]["pieces"][0]
    if colour(brush["mathNode"]) == WHITE:                # the eraser was in hand
        brush["mathNode"] = vec(ERASER)
    title, = (o for o in doc["world"]["objects"] if o["objectID"] == "atelier-label")
    for key in ("displayName", "label2D"):
        if key in title["authoredProperties"]:
            title["authoredProperties"][key]["v"] = title["authoredProperties"][key]["v"].replace("    /    16 x 16", "")
    added = set(controls(doc))
    if dressed:
        import garden_radiance_plates as plates
        plates.dress_buttons(doc, skip={o["objectID"] for o in doc["world"]["objects"]} - added)
    doc["lawRefs"] = [r for r in doc["lawRefs"] if not r.startswith(OLD_CELL)] + names


def _retrofit(root, clear):
    """Five Laws of Astra's gain a line each: sizes travel with a painting, and history keeps the size."""
    for name in sorted(p.name for p in (root/"laws").iterdir() if p.name.startswith("atelier-")):
        record = room.load(root/room.law_file(name))
        was = copy.deepcopy(record)
        model = record["law"]["actionModel"]

        def share(x):
            if isinstance(x, dict):
                group = x.get("bindTogether")
                if group and any(g.get("path") == EASEL + "revision" for g in group):
                    group.extend(cell(EASEL + k, b["path"].removesuffix("revision") + k, "share") for k in SIZE
                                 for g in group[:] if g.get("path") == EASEL + "revision" for b in g["bindings"].values())
                for v in x.values():
                    share(v)
            elif isinstance(x, list):
                for v in x:
                    share(v)
        share(model)
        if name in ("atelier-tool-undo", "atelier-tool-redo"):
            model["children"] += fitting()
        elif name == "atelier-tool-clear":
            model["children"][0]["afterWrite"][1]["children"] += fitting()
        elif name == "atelier-tool-eraser":
            model["children"][0]["operand"]["v"]["astDefinition"]["pieces"][0]["mathNode"] = vec(ERASER)
        if record != was:
            record["law"].pop("actionDescriptions", None)
            record["resized_by"] = AGENT
            room.store(root/room.law_file(name), record)


def check(before, after):
    """Raise unless `after` is `before` with this edition and nothing else changed."""
    old, new = room.inventory(before), room.inventory(after)
    if old.keys() - new.keys():
        raise ValueError("Something was erased")
    for path in (p for p in old if old[p] != new[p]):
        if path.parts[0] not in ("homes", "zones"):
            if path != Path(room.MANIFEST) and not path.parts[1].startswith("atelier-"):
                raise ValueError(f"Changed outside the Atelier: {path}")
            continue
        a, b = room.load(before/path), room.load(after/path)
        paints = []
        _pictures(a, lambda v: paints.append(first_inks(v)) or v)
        seen = []

        def look(x):
            if isinstance(x, dict):
                v = x.get("astDefinition")
                if isinstance(v, dict) and len(v.get("pieces", [])) == 2 and v["pieces"][0].get("mathNode", {}).get("var") == "fit":
                    seen.append([ink for line in read(x, 16, 16) for ink in line])
                else:
                    for v in x.values():
                        look(v)
            elif isinstance(x, list):
                for v in x:
                    look(v)
        look(b)
        if paints != seen:
            raise ValueError(f"A painting changed in {path}")
        if path.with_suffix("") != Path(ATELIER) and _pictures(a, lambda v: None) != _pictures(b, lambda v: None) and not paints:
            raise ValueError(f"Changed without a painting in it: {path}")


def give(data):
    """Upgrade a saved room: work on a copy, prove it, then swap it in. The earlier room is kept beside it."""
    data = Path(data).resolve()
    if applied(data):
        return None
    with tempfile.TemporaryDirectory(dir=data.parent) as temp:
        clone = Path(temp).resolve()/"copy"
        shutil.copytree(data, clone, symlinks=True)
        install(clone)
        check(data, clone)
        kept = data.with_name(f"{data.name}-before-sizes-{uuid.uuid4()}")
        os.rename(data, kept)
        os.rename(clone, data)
    print(f"Paintings can now be 1 to {SIDE} cells a side. Undo and redo pictures were carried forward. The room as it was is kept in {kept}", flush=True)
    return kept
