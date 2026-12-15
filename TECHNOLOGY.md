# Technology: your printer, slicer and materials

This file belongs to whoever cloned the repo. `build_badge.py` reads the YAML
block below for every build: bed size for the plate layout, nozzle for the
thin-line checks, layer height for the colour-change layer, slicer for the
step-by-step instructions, and clearances for how tight the parts fit.

Change it by hand, or ask Kiro: "set up my printer" (skill `setup-printer`).
After editing, run `python build_badge.py --check-printer`.

The values committed upstream are the maintainer's printer (Creality CR-200B),
so replace them with your own after you fork.

<!-- profile:start -->
```yaml
printer:
  name: Creality CR-200B
  bed: [200, 200]          # usable X, Y in mm
  max_height: 200          # mm
  nozzle: 0.4              # mm
  bed_margin: 5            # keep parts this far from the bed edge, mm
  multicolor: filament-change   # filament-change | multi-material | single-color

slicer: Cura               # Cura | PrusaSlicer | OrcaSlicer | Bambu Studio | Other

print:
  material: PETG           # must be one of the materials below
  layer_height: 0.2
  first_layer_height: 0.2

fit:                       # tune after a test print
  pin_clearance: 0.24      # pin hole diameter minus pin diameter, mm
  card_clearance: 1.0      # card pocket width minus card width, mm

materials:
  PETG:
    nozzle: 235-240 °C
    bed: 75-80 °C
    fan: 30-50 % (0 % first 3 layers)
    speed: 35 mm/s, outer wall 20 mm/s
    retraction: 6 mm @ 35 mm/s (Bowden)
    adhesion: skirt, glue stick on smooth PEI
  PLA:
    nozzle: 205-210 °C
    bed: 60 °C
    fan: 100 % (0 % first 2 layers)
    speed: 45 mm/s, outer wall 25 mm/s
    retraction: 5 mm @ 40 mm/s (Bowden)
    adhesion: skirt
```
<!-- profile:end -->

## Notes about this printer

Free-form notes Kiro keeps for you (quirks, what worked, what failed).

- CR-200B: stock Bowden extruder, enclosed. PETG prints well with the door closed.
- First badge (FER / XR Spiderman, classic holder) printed in PETG, black floor and red top, colour change at layer 5.
