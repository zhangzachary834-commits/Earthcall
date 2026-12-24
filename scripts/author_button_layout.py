"""First Mover placement for a bounded group of object-clicked controls.

Zach asked who moves when a button joins. An author chooses 'flow' (ordered,
row-major) or 'fixed' (explicit stable cells). Neither moves another group.
Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 15:48 PST
"""


def arrange(keys, bounds, *, columns, rows, gap=4, mode="flow", cells=None):
    x, y, w, h = bounds
    if any(type(v) is not int for v in (*bounds, columns, rows, gap)) or min(columns, rows) < 1 or gap < 0:
        raise ValueError("Expected integer bounds, positive grid dimensions and nonnegative gap")
    width, height = (w+gap)//columns-gap, (h+gap)//rows-gap
    if min(width, height) < 1 or len(set(keys)) != len(keys):
        raise ValueError("Empty button or duplicate identity")
    if mode == "flow" and cells is None:
        cells = dict(zip(keys, range(len(keys))))
    elif mode != "fixed" or not isinstance(cells, dict) or set(cells) != set(keys):
        raise ValueError("Use flow without cells or fixed with one cell per button")
    if any(type(i) is not int or not 0 <= i < rows*columns for i in cells.values()) or len(set(cells.values())) != len(keys):
        raise ValueError("Overlapping or overflowing buttons")
    return {key: (x + cells[key] % columns * (width+gap),
                  y + cells[key] // columns * (height+gap), width, height) for key in keys}
