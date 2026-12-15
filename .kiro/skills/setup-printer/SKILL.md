---
name: setup-printer
description: Set up or change the user's 3D printer, slicer, materials and fit tolerances in TECHNOLOGY.md for CompanyBadgeMaker3D. Use on first run after cloning, when the user has a new printer or slicer, or when printed badge parts are too tight or too loose.
metadata:
  project: CompanyBadgeMaker3D
---

# Set up the printer profile

`TECHNOLOGY.md` holds one printer profile in a YAML block between
`<!-- profile:start -->` and `<!-- profile:end -->`. Builds read it for the bed
layout, thin-line checks, the colour-change layer and the slicer steps.

## 1. Ask

Ask only what you cannot look up. Most users know the printer model and slicer.

1. Printer model (for example "Prusa MK4", "Bambu Lab A1", "Ender 3 V3").
2. Slicer: Cura, PrusaSlicer, OrcaSlicer, Bambu Studio, or other.
3. Nozzle size (default 0.4 mm) and usual layer height (default 0.2 mm), and the
   first layer height their slicer profile uses (it sets the colour-change layer).
   With a 0.6 mm or larger nozzle, warn that small text must be bigger and bolder.
4. How they do two colours: manual filament change (pause), a multi-material
   unit (AMS, MMU, CFS, ...), or single colour only.
5. Materials they print (PLA, PETG, ...) and their usual temperatures, if they
   want their own values instead of the defaults.

## 2. Fill in the specs

- Look up the bed size (X, Y) and max height for the model. Use the web if you
  are not sure, and tell the user the source. Do not guess a bed size.
- Known examples: Prusa MK4 250 x 210 x 220; Prusa MINI 180 x 180 x 180;
  Bambu Lab A1 256 x 256 x 256; Bambu Lab A1 mini 180 x 180 x 180;
  Bambu Lab P1S / X1C 256 x 256 x 256; Creality Ender 3 V3 SE 220 x 220 x 250;
  Creality CR-200B 200 x 200 x 200; Original Prusa XL 360 x 360 x 360.
  Check the exact variant with the user.
- Multi-tool printers (Prusa XL with 2+ toolheads, Bambu AMS, Prusa MMU) are
  `multi-material`: floor colour in tool / slot 1, top colour in 2.
- `printer.multicolor`: `filament-change` (manual pause, M600),
  `multi-material` (AMS / MMU), or `single-color`.
- Bowden printers (most Creality, older Ender) use longer retraction than
  direct drive (Prusa, Bambu). Adjust the `retraction` text in `materials`.

## 3. Edit TECHNOLOGY.md

- Change values inside the YAML block only. Keep the markers, the comments,
  and every existing key. `print.material` must be a key under `materials`.
- Replace the notes under "Notes about this printer" when the printer changes;
  otherwise add to them.

## 4. Verify

1. Run `python build_badge.py --check-printer`. It must print
   `TECHNOLOGY.md OK` and show each holder as `fits`. Fix any error it reports.
2. If a holder is `TOO BIG FOR BED`, tell the user which one; it cannot be
   printed on this printer. When the parts of a holder only fit one at a time, the
   build writes one `_plate-<part>.3mf` per part automatically.
3. Rebuild the user's badges so their outputs match the new printer:
   `python build_badge.py badges/<name>.yaml` for each file in `badges/`
   (not `examples/`, not `_template.yaml`).

## Fit problems after a print

Best first step: `python build_badge.py --fit-test` and the table in
`output/fit-test/FIT_TEST.md`. Otherwise:

| Symptom | Change |
| --- | --- |
| Front does not go onto the pins | `fit.pin_clearance` up by 0.05-0.1 |
| Front falls off the pins | `fit.pin_clearance` down by 0.05 (or glue) |
| Card loose, falls out | `fit.card_grip` up by 0.1 (one more layer of bump) |
| Card hard to push past the bumps | `fit.card_grip` down by 0.05 |
| Card rattles in the slot (front to back) | `fit.slot_play` down by 0.1 |
| Card too wide for the pocket / rail | `fit.card_clearance` up by 0.2 |

Record the change and the reason as a bullet under "Notes about this printer",
then rebuild the badge.
