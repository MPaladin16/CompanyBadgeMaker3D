# Technology: your printer, slicer and materials

This file belongs to whoever cloned the repo. `build_badge.py` reads the YAML
block below for every build: bed size for the plate layout, nozzle for the
thin-line checks, layer height for the colour-change layer, slicer for the
step-by-step instructions, and clearances for how tight the parts fit.

Change it by hand, or ask Kiro: "set up my printer" (skill `setup-printer`).
After editing, run `python build_badge.py --check-printer`.

The values committed upstream are the maintainer's printer (Original Prusa XL
with 2 toolheads, HF0.4 nozzles, PrusaSlicer), so replace them with your own
after you fork.

<!-- profile:start -->
```yaml
printer:
  name: Original Prusa XL - 2T (HF0.4)
  bed: [360, 360]          # usable X, Y in mm
  max_height: 360          # mm
  nozzle: 0.4              # mm (HF = high flow, same width)
  bed_margin: 5            # keep parts this far from the bed edge, mm
  multicolor: multi-material    # filament-change | multi-material | single-color

slicer: PrusaSlicer        # Cura | PrusaSlicer | OrcaSlicer | Bambu Studio | Other

print:
  material: PETG           # must be one of the materials below
  layer_height: 0.2
  first_layer_height: 0.2

fit:                       # tune after a test print
  pin_clearance: 0.24      # pin hole diameter minus pin diameter, mm
  card_clearance: 1.0      # card pocket width minus card width, mm
  slot_play: 0.2           # room above the card in its slot, mm
  card_grip: 0.1           # how far the card flexes past the bumps: higher = holds tighter, mm

materials:                 # from PrusaSlicer 2.9.8 "Generic ... @XL HF0.4"
  PETG:
    nozzle: 250 °C
    bed: 80 °C
    fan: 30-50 % (0 % first 3 layers)
    profile: Generic PETG @XL HF0.4
    adhesion: smooth or textured PEI, no glue needed on textured
  PLA:
    nozzle: 225 °C (230 °C first layer)
    bed: 60 °C
    fan: 100 % (0 % first layer)
    profile: Generic PLA @XL HF0.4
    adhesion: smooth or textured PEI
```
<!-- profile:end -->

## Notes about this printer

Free-form notes Kiro keeps for you (quirks, what worked, what failed).

- Original Prusa XL, 2 toolheads, HF0.4 nozzles, 0.2 mm layers. PrusaSlicer
  printer preset: "Original Prusa XL - 2T Input Shaper HF0.4 nozzle", print
  preset "0.20mm SPEED @XLIS HF0.4".
- Two colours: tool 1 = floor colour, tool 2 = top colour, tool change at the
  layer given in PRINT_NOTES.md. PrusaSlicer adds a wipe tower automatically.
- All example plates sliced cleanly with PrusaSlicer 2.9.8 on this preset
  (about 25 min for a rail holder, about 55 min for a two-part holder).
