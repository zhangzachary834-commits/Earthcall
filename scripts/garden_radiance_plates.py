"""Glass, enamel and glaze for the buttons of Astra's Garden Room.

A button there is a flat rectangle of one colour. Its Material may carry a picture, and the engine
draws that picture in the button's own rectangle, so a button can be made beautiful without moving
it, resizing it or touching what it does. The colour it already had decides what it becomes, which
means an unfamiliar button is dressed as well as a familiar one.

The label is never painted in: Laws rewrite labels while the room runs.

Standard library only. Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-24.
"""
from __future__ import annotations

import base64
import math

SCALE = 2          # samples per window point: one for one on a Retina display
GOLD = (0.93, 0.76, 0.46)


def _over(under, over, alpha):
    """Straight-alpha `over` on straight-alpha `under`; both (r, g, b, a)."""
    a = alpha + under[3] * (1.0 - alpha)
    if a <= 0.0:
        return (0.0, 0.0, 0.0, 0.0)
    return tuple((over[i] * alpha + under[i] * under[3] * (1.0 - alpha)) / a for i in range(3)) + (a,)


def plate(width, height, colour, kind="glass", radius=11.0):
    """One button's picture: {width, height, pixelsB64}. Only the corners differ along a row, so
    each row is its two ends and one repeated middle."""
    w, h = int(round(width * SCALE)), int(round(height * SCALE))
    inset = 1.5                                           # room for the shadow under the plate
    r = min(radius, 0.5 * min(width, height) - inset)
    ends = min(w // 2, int(math.ceil((r + inset + 3.0) * SCALE)))
    luma = 0.299 * colour[0] + 0.587 * colour[1] + 0.114 * colour[2]
    line = GOLD if kind != "glaze" else tuple(0.45 + 0.55 * c for c in colour)

    def sample(px, py):
        x, y = (px + 0.5) / SCALE, (py + 0.5) / SCALE
        def edge(dy=0.0, grow=0.0):                       # distance outside the rounded rectangle
            qx = abs(x - 0.5 * width) - (0.5 * width - inset - r + grow)
            qy = abs(y - dy - 0.5 * height) - (0.5 * height - inset - r + grow)
            return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r
        d = edge()
        body = min(max(0.5 - d * SCALE, 0.0), 1.0)
        shade = 0.34 * min(max(1.0 - (edge(0.9, -0.6) + 1.2) / 2.4, 0.0), 1.0)
        out = (0.02, 0.02, 0.03, shade)
        if body > 0.0:
            t = min(max((y - inset) / (height - 2.0 * inset), 0.0), 1.0)
            if kind == "glaze":                           # the colour itself, under a thin glaze
                fill, alpha = [c + 0.10 * (1 - c) * max(0.0, 1 - 3.2 * t) - 0.10 * c * max(0.0, 3.2 * t - 2.2) for c in colour], 1.0
            else:                                         # deep glass: light above, colour below
                lift = 0.16 * (1.0 - t) ** 2 + 0.05 * t ** 3
                fill = [min(1.0, c * (1.08 - 0.42 * t) + lift * (0.5 + 0.5 * c)) for c in colour]
                alpha = 0.90 if luma < 0.5 else 0.96
            gleam = math.exp(-((d + 2.6) / 0.9) ** 2) * max(0.0, 1.0 - 2.1 * t) * 0.42
            fill = [f + (1.0 - f) * gleam for f in fill]
            out = _over(out, tuple(fill), alpha * body)
            hair = min(max(1.0 - abs(d + 0.75) * 1.35, 0.0), 1.0) * body
            bright = 0.95 - 0.38 * t
            out = _over(out, tuple(c * bright for c in line), hair * (0.88 if kind != "glaze" else 0.75))
        return bytes(min(255, max(0, int(round(c * 255.0)))) for c in out)

    rows = []
    for py in range(h):
        left = b"".join(sample(px, py) for px in range(ends))
        right = b"".join(left[4 * i:4 * i + 4] for i in range(ends - 1, -1, -1))
        rows.append(left + sample(w // 2, py) * (w - 2 * ends) + right)
    return {"width": w, "height": h, "pixelsB64": base64.b64encode(b"".join(rows)).decode()}


def dress_buttons(doc, skip=(), glaze=()):
    """Give every one-colour button of a document its plate. Returns the handles dressed.

    A button qualifies when it is on a rectangle, wears its own `<handle>-paint` material, and that
    material carries no picture: so nothing a Person has painted is ever painted over."""
    materials, done = {m["name"]: m for m in doc.get("materials", [])}, []
    for being in doc["world"]["objects"]:
        handle = being["objectID"]
        m = materials.get(f"{handle}-paint")
        if (being.get("shapeKind") != 12 or m is None or handle in skip or m.get("faceTextures")
                or being.get("materialId") not in (f"{handle}-paint", f"material.{handle}-paint")):
            continue
        width, height = being["shapeParams"][9:11]
        if width < 8 or height < 8:
            continue
        colour = being["faceColors"][0]
        kind = "glaze" if any(handle.startswith(g) for g in glaze) else "glass"
        m["faceTextures"] = [plate(width, height, colour, kind)]
        m["baseColor"] = [1.0, 1.0, 1.0]
        being.setdefault("authoredProperties", {})["border.visible"] = {"t": "bool", "v": False}
        done.append(handle)
    return done


INK_GLASS = ("tool-panel", "basic-pixel-canvas-frame", "canvas-header-bar", "canvas-footer-bar", "material-color-picker-panel",
             "studio-specs-card", "layers-deck-card")
INK_LIVE = ("swatch-tone-light", "swatch-tone-mid", "swatch-tone-dark", "swatch-tone-accent", "material-brush-preview")
SAID = "radiance.saidBefore"                 # what a caption said, kept beside what it says now


def plain(text):
    """The label font holds ASCII alone; anything else is drawn as a run of broken glyphs."""
    for odd, even in (("\u2014", "-"), ("\u2013", "-"), ("\u2022", "/"), ("\u2192", "->"), ("\u00d7", "x"), ("\u2264", "<="), ("\u2265", ">=")):
        text = text.replace(odd, even)
    return "".join(ch if ord(ch) < 127 else "" for ch in text)


def flat_colour(material):
    """The one colour of a flat texture; None when it is a picture. The engine saves a 4-square
    one back at 32, so size says nothing: every sample is read."""
    images = material.get("faceTextures") or []
    if len(images) != 1 or not images[0].get("pixelsB64"):
        return None
    raw = base64.b64decode(images[0]["pixelsB64"])
    if any(raw[i:i + 4] != raw[:4] for i in range(0, len(raw), 4)):
        return None
    return [raw[i] / 255.0 for i in range(3)]


def dress_ink(doc):
    """The Ink studio's chrome. The canvas, the pickers, the sliders and every colour a Law keeps
    are left alone; a tone's plate keeps its texture's colour and its tint stays the Law's, so it
    shows exactly the colour it showed before."""
    materials, done = {m["name"]: m for m in doc["materials"]}, []
    beings = {o["objectID"]: o for o in doc["world"]["objects"]}
    def worn(being):
        name = being.get("materialId", "")
        return materials.get(name) or materials.get(name.removeprefix("material."))
    def say(being, text):
        props = being.setdefault("authoredProperties", {})
        now = next((props[k] for k in ("label2D", "controlLabel", "displayName") if props.get(k, {}).get("v")), None)
        if now is None or now["v"] == text:
            return
        props.setdefault(SAID, {"t": "string", "v": now["v"]})
        props["label2D"] = {"t": "string", "v": text}
    for handle in INK_GLASS:
        if handle in beings and worn(beings[handle]) is not None:
            worn(beings[handle])["opacity"] = 0.0
            beings[handle].setdefault("authoredProperties", {})["border.visible"] = {"t": "bool", "v": False}
            done.append(handle)
    for handle, being in beings.items():
        live = handle in INK_LIVE
        if not (live or handle.startswith("tool-btn-") or handle.startswith("swatch-")) or being.get("shapeKind") != 12:
            continue
        m = worn(being)
        colour = flat_colour(m) if m is not None else None
        if colour is None:
            continue
        width, height = being["shapeParams"][9:11]
        m.pop("textureResolution", None)         # it would squash the plate to 32 squares
        being.pop("textureResolution", None)
        if not live:
            colour, m["baseColor"] = [k * tint for k, tint in zip(colour, m["baseColor"])], [1.0, 1.0, 1.0]
        m["faceTextures"] = [plate(width, height, colour, "glass" if handle.startswith("tool-btn-") else "glaze", 6.0)]
        being.setdefault("authoredProperties", {})["border.visible"] = {"t": "bool", "v": False}
        done.append(handle)
    # captions: mend the glyphs, and quiet the ones that lie under something else
    for handle, being in beings.items():
        props = being.get("authoredProperties", {})
        said = next((props[k]["v"] for k in ("label2D", "controlLabel", "displayName") if props.get(k, {}).get("v")), "")
        covered = (handle.startswith("tool-guide-") and handle != "tool-guide-title") or handle in ("studio-specs-title", "studio-specs-body")
        if covered or handle in ("basic-pixel-canvas", "material-color-picker-chromatic"):
            say(being, " ")
        elif being.get("shapeKind") in (12, 13) and plain(said) != said:
            say(being, plain(said))
    return done
