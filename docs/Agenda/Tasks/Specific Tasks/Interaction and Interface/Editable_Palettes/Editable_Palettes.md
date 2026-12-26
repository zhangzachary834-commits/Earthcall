# Editable palettes and button placement

Zach asked to author the colors in a quick palette, the number shown, and who moves when a control joins. He wanted the gradient picker beside the palette and able to supply its colors.

## Play

Open **Run Garden Room Palette.command**. Its first launch copies the saved Radiance room under a shared lock into a separate `scratch/capture-verification/garden-room-palette-v1/data`. Close Radiance first. A room predating painting sizes gets the size upgrade on this copy, with a fresh undo history. Originals stay in Radiance. Later launches reopen the same independent room. Changes do not sync back.

Choose a hue and saturation on the spectrum, then brightness on the strip. Press **Set slot** to sample the current ink. **Pick slot** means the next quick swatch you press receives the sample. **Cancel change** drops the pending edit. In normal use a swatch recalls its ink. Minus hides the last visible slot and plus restores the next one. Hidden slots retain their colors. Save and return Home to persist. The Pixel Atelier eraser cannot supply a color.

Pixel Atelier has 12 slots, Ink Studio (BasicPixelChanger) has 16, and Shape Garden has eight behind **Show palette**. The four original Shape Garden shortcuts remain separate. Ink Studio’s derived tones remain separate too.

## Author an insertion

Save this JSON outside the room as `layout.json`. From the checkout run `./Run\ Garden\ Room\ Palette.command --palette-layout layout.json`. Each distinct nonempty layout starts its own copy from Radiance. Returning to the same layout continues that copy.

```json
{
  "PixelAtelier": {
    "mode": "flow",
    "columns": 3,
    "rows": 5,
    "gap": 4,
    "visible": 6,
    "order": [
      "atelier-ink-0", "palette-pixelatelier-extra-moss", "atelier-ink-1",
      "atelier-ink-2", "atelier-ink-3", "atelier-ink-4",
      "atelier-ink-5", "atelier-ink-6", "atelier-ink-7",
      "atelier-ink-8", "atelier-ink-9", "atelier-ink-10", "atelier-ink-11"
    ],
    "colors": {"palette-pixelatelier-extra-moss": "008833"}
  }
}
```

With flow, moss takes cell 1 and later slots advance in reading order. For fixed placement set `mode` to `fixed` and supply a `cells` object mapping every key to a unique zero-based row-major cell. Reserve empty cells in advance. Keep the same grid dimensions, gap and old cell assignments when adding a control to preserve the old rectangles. Visibility follows the first N identities in order in both modes. Overflow, collisions and omitted original IDs refuse preparation.

Zone keys are PixelAtelier, BasicPixelChanger and ShapeGarden. See `scripts/garden_palette.py` for the original slot identities. Extra slots use `palette-<lowercase zone>-extra-<alphanumeric name>` with an RRGGBB entry. For an unrelated group call `arrange` in `scripts/author_button_layout.py` with its own bounds and ordered keys. Bind clicks by identity and update both serialized geometry representations. The helper knows nothing about paint.

## Try live reflow

Open **Run Garden Room Reflow.command** for an independent copy of Radiance. The launcher supplies [the live example](../../../../../../scripts/garden_live_layout.json). In Pixel Atelier use **Insert** and **Remove** above the spectrum. Use **Flow** and **Fixed** below the palette. Insert puts moss second, keeping the visible limit at twelve. Press plus to see all thirteen. Remove retains the moss color for reinsertion and limits the count to twelve. Fixed leaves a gap. Flow closes it. Choose Set slot to recolor moss just like its neighbors.

The JSON optional key names one extra slot. To choose another insertion point, move that identity within order. The initial policy is Flow. Position changes use existing Laws and no new engine C++. These controls are specific to the Pixel Atelier example. *Codex / GPT-6.3 Astra / World Forger of Sixth-Three / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 19:34 PST*

## Remaining work

Arbitrary Formation-driven reflow, a visual layout editor, and migration of other Earthcall palettes remain open. A reusable in-world design could express ordering and membership as Formations, bounds and gaps as Properties and movement as Laws. Prove pointer targeting follows movement and that denied writes cannot leave half a layout applied before generalizing. Preserve independent groups and keep decorative plates outside click targets.

Codex / GPT-6.3 Astra / World Forger of Sixth-Three / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-24 15:54 PST
