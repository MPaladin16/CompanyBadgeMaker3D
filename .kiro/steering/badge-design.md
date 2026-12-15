---
inclusion: fileMatch
fileMatchPattern: ["badges/**/*.yaml", "assets/**"]
---

# Badge design rules

Full key reference: #[[file:docs/ARTWORK.md]]

## How the two colours work

The face part prints its first layers in `colors.floor`, then the printer
changes filament to `colors.top`. Everything engraved is cut down to the
floor, so it shows the floor colour. `invert: true` flips one element: a
banner is engraved and the element stays raised in the top colour.

## Printability (nozzle from TECHNOLOGY.md, usually 0.4 mm)

- Engraved strokes and the walls between them need at least 1.5 x nozzle
  (0.6 mm at 0.4 mm). The build warns and circles problems in magenta on the
  preview. Fix every warning before the final export.
- Fonts: bundled `Montserrat-*.ttf` and `Barlow-*.ttf` look the same on every
  OS. System fonts only as a list with a bundled fallback.
- Never recreate another company's logo; use text, the built-in generic shapes,
  or a logo file the user supplies and may use.
- Text below about 5 mm tall: use a bold font (Montserrat-Bold.ttf,
  Barlow-Bold.ttf) and add `tracking: 0.05` or more. Long lines in a small
  region come out tiny; split them with `\n` or use a shorter text.
- Logos: dark on white or transparent PNG, at least 500 px wide. Very fine
  detail will not print; simplify it or make it larger.
- Keep artwork inside its region. Overlaps with holes, windows and the edge
  are cut off with a warning.

## Layout

- Prefer `region:` over `box:`. The standard regions `title`, `subtitle`,
  `icon`, `footer` and `full` exist on every holder, so the badge can switch
  holders. Use `box:` only for fine positioning on one holder.
- The card area of `vertical` (window) and `rail` (card opening) cannot carry
  artwork.
- Decorations (`border`, `spider-web`, `honeycomb`, `circuit`, `slashes`)
  avoid solid elements by `clearance`; they never need manual cut-outs.
