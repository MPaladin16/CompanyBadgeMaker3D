# CompanyBadgeMaker3D

[![build](https://github.com/MPaladin16/CompanyBadgeMaker3D/actions/workflows/build.yml/badge.svg)](https://github.com/MPaladin16/CompanyBadgeMaker3D/actions/workflows/build.yml)

Design a company badge / NFC card holder, preview it, and get STL and 3MF
files sized for **your** printer. Pick one of three holder designs, type your
text, add a logo, choose two filament colours. A Python script builds the 3D
parts with the artwork engraved down to a colour-change layer, so one
filament swap gives a two-colour badge.

Use it from the command line, or open the folder in [Kiro](https://kiro.dev)
and say "make me a badge".

| classic | vertical | rail |
| --- | --- | --- |
| ![classic](docs/images/render-lorem-ipsum.png) | ![vertical](docs/images/render-acme-vertical.png) | ![rail](docs/images/render-acme-rail.png) |

## Contents

- [The three holders](#the-three-holders)
- [Showcase](#showcase)
- [Install](#install)
- [Use it with Kiro](#use-it-with-kiro)
- [Use it without Kiro](#use-it-without-kiro)
- [Set up your printer (TECHNOLOGY.md)](#set-up-your-printer-technologymd)
- [Print it](#print-it)
- [Troubleshooting](#troubleshooting)
- [Contributing and forking](#contributing-and-forking)

## The three holders

| Holder | Size | What it is | Parts |
| --- | --- | --- | --- |
| `classic` | 106 x 66 mm, 6.5 mm thick | Landscape slide-in NFC badge. The card is hidden, so the whole front is artwork. The card slides in from the bottom and clicks past two bumps; a thumb notch pushes it out; lanyard slot on the side. | Back with pocket and 4 pins, front cover |
| `vertical` | 68 x 116 mm, 6.5 mm thick | Portrait photo-ID badge in the style of the rigid office / contractor badge holders. Photo window, header band with the lanyard slot. | Back with pocket and 4 pins, front frame |
| `rail` | 91 x 80 mm, 3.8 mm thick | One piece that prints flat with no supports. The card slides under 45° lips and stays fully visible. Artwork goes on the header. | 1 part |

`rail` is inspired by the popular supportless holders on Printables,
[Chrismettal's ID Card / Badgeholder](https://www.printables.com/model/42136) and
[JesseW3D's remix](https://www.printables.com/model/286327). `vertical`
follows the classic rigid vertical badge holder, for example
[ChiefGeek's dual badge holder](https://www.printables.com/model/380859-dual-badge-holder-designed-for-vertical-bulk-print).
All three are generated from code in this repo; no third-party model files
are included.

Every holder fits an ISO ID-1 / CR80 card (85.6 x 54 x 0.76 mm), the size of
bank cards and most NFC access cards.

## Showcase

How a big company's badge could look, made with nothing but text, two
colours and the built-in generic icons. These are unofficial mock-ups, not
affiliated with or endorsed by these companies; the names are trademarks of
their owners and no logos are included. The badge files are in
[`badges/showcase/`](badges/showcase/).

| Meta (classic) | Apple (vertical) |
| --- | --- |
| ![meta](docs/images/render-showcase-meta.png) | ![apple](docs/images/render-showcase-apple.png) |
| **NVIDIA (rail)** | **Google (classic)** |
| ![nvidia](docs/images/render-showcase-nvidia.png) | ![google](docs/images/render-showcase-google.png) |

### Printed

Photos of real prints go here once they exist (see
[`docs/images/photos/`](docs/images/photos/)). Printed one? Open a pull request
with a photo and the printer you used.

The project started with this badge, [`badges/examples/fer-xr-spiderman.yaml`](badges/examples/fer-xr-spiderman.yaml):

![fer](docs/images/render-fer-xr-spiderman.png)

## Install

You need Python 3.9 or newer and git.

- **Windows**: install Python from [python.org](https://www.python.org/downloads/)
  (tick "Add python.exe to PATH") and [Git for Windows](https://git-scm.com/download/win).
- **macOS**: `brew install python git` (or Python from python.org).
- **Linux**: `sudo apt install python3 python3-venv git` (or your distro's equivalent).

Then:

```bash
git clone https://github.com/MPaladin16/CompanyBadgeMaker3D.git
cd CompanyBadgeMaker3D

python -m venv .venv                 # optional but recommended
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -r requirements.txt
python build_badge.py --check-printer
```

On macOS and Linux use `python3` if `python` is not found.

The fonts used by the examples (Montserrat and Barlow, SIL Open Font
License) ship in `assets/fonts/`, so results look the same on every system.

## Use it with Kiro

The repo ships a `.kiro/` folder, so Kiro knows the project as soon as you
open it.

1. Install [Kiro](https://kiro.dev) and open the `CompanyBadgeMaker3D` folder.
2. In the chat, type `/setup-printer` (or just "set up my printer"). Kiro asks
   for your printer and slicer, looks up the bed size, writes
   `TECHNOLOGY.md` and checks it.
3. Type `/make-badge` (or "make me a badge for ACME with my name on it").
   Kiro asks which holder, what text, logo and colours you want, writes the
   badge file, builds it and shows you the preview.
4. Ask for changes in plain words: "bigger title", "move the logo left", "try
   the rail holder", "make it navy and white". Kiro edits the badge file,
   rebuilds and shows the new preview each time.
5. When you are happy, Kiro runs the full export and tells you which file to
   open in your slicer and at which layer to change filament.

What is in `.kiro/`:

| File | What it does |
| --- | --- |
| `skills/make-badge` | The badge workflow above: ask, write the badge file, build, preview, change, export |
| `skills/setup-printer` | Printer, slicer, materials and fit clearances in `TECHNOLOGY.md`; also fixes fit after a test print ("the pins are too tight") |
| `skills/add-holder-design` | Guide for adding a fourth holder design to the code |
| `steering/product.md`, `structure.md` | What the project is and where things are |
| `steering/technology.md` | Loads your `TECHNOLOGY.md` into every conversation, so Kiro always knows your printer |
| `steering/badge-design.md` | Printability and layout rules, loaded when a badge file is open |

## Use it without Kiro

Everything Kiro does is a command you can run yourself.

### 1. Set up your printer

Open [`TECHNOLOGY.md`](TECHNOLOGY.md) and edit the YAML block: bed size,
nozzle, layer height, slicer and how you print two colours. Then run:

```bash
python build_badge.py --check-printer
```

### 2. Print the fit test (once per printer)

```bash
python build_badge.py --fit-test
```

Print `output/fit-test/fit-test_plate.3mf` (three small pieces, about 10 g) and
follow `output/fit-test/FIT_TEST.md`. It tells you which `fit.*` value in
`TECHNOLOGY.md` to change if the pins, the card pocket or the rail are too
tight or too loose.

### 3. Start a badge

```bash
python build_badge.py --list holders           # descriptions of the three holders
python build_badge.py --new my-badge --holder classic
```

This creates `badges/my-badge.yaml` from the template. Or copy an example
from `badges/examples/` or `badges/showcase/`.

### 4. Edit the badge file

```yaml
name: my-badge
holder: vertical                 # classic | vertical | rail
colors:
  floor: "#0b2545"               # first layers; shows in everything engraved
  top: "#f4f4f4"                 # the face
artwork:
  - {type: text, text: ACME, font: Montserrat-Black.ttf, region: title}
  - {type: text, text: Jane Doe, font: Barlow-SemiBold.ttf, region: subtitle}
  - {type: image, file: assets/acme_logo.svg, region: icon}   # your logo, SVG or PNG
  - {type: border}
```

- **Elements**: `text`, `image` (SVG logo, or PNG/JPG dark on white or transparent),
  `shape` (`star`, `heart`, `bolt`, `chevrons`, `hexagon`, `person`, `gear`,
  `globe`, `chip`, `laptop`, `computer`, `spider-mask`), and the decorations `border`,
  `spider-web`, `honeycomb`, `circuit`, `slashes`.
- **Placement**: `region:` uses named boxes that exist on every holder
  (`title`, `subtitle`, `icon`, `footer`, `full`), so a badge can switch
  holders without edits. `box: [x0, y0, x1, y1]` places in exact millimetres.
- **Reversed look**: `invert: true` engraves a banner and leaves the letters raised.

Every key is described in [docs/ARTWORK.md](docs/ARTWORK.md).

### 5. Preview, change, repeat

```bash
python build_badge.py badges/my-badge.yaml --preview-only --regions
```

Open `output/my-badge/preview.png`. It shows the front in your colours, a 3D
view, the other part, and the plate on your bed. `--regions` draws the named
boxes with mm axes so you can place things. Lines too thin for your nozzle
are circled in magenta and listed as warnings.

![preview](docs/images/preview-classic.png)

Try another holder without editing the file:

```bash
python build_badge.py badges/my-badge.yaml --holder rail --preview-only
```

### 6. Export

```bash
python build_badge.py badges/my-badge.yaml
python tools/check_outputs.py output/my-badge      # optional: mesh and 3MF checks
```

`output/my-badge/` then contains:

| File | What it is |
| --- | --- |
| `my-badge_plate.3mf` | All parts on one plate, in print orientation, centred on your bed. Open this in your slicer |
| `my-badge_plate.stl` | The same plate as one STL |
| `my-badge_front.stl`, `_back.stl` (or `_holder.stl`) | Each part on its own |
| `my-badge_plate-<part>.3mf` | Only when the parts do not fit on your bed together: one plate per part |
| `PRINT_NOTES.md` | Your settings, the colour-change layer with steps for your slicer, assembly |
| `preview.png`, `render.png` | Previews |
| `build.json` | Machine-readable summary and warnings |

### All commands

```text
python build_badge.py BADGE.yaml                    full build
python build_badge.py BADGE.yaml --preview-only     preview only, faster
python build_badge.py BADGE.yaml --regions          draw the layout boxes on the preview
python build_badge.py BADGE.yaml --fast             skip the 3D render
python build_badge.py BADGE.yaml --holder rail      try another holder
python build_badge.py BADGE.yaml --technology FILE  use another printer profile
python build_badge.py BADGE.yaml --out DIR          write somewhere other than output/
python build_badge.py --new NAME --holder classic   new badge file from the template
python build_badge.py --list holders|regions|shapes|elements|fonts
python build_badge.py --check-printer               validate TECHNOLOGY.md
python build_badge.py --fit-test                    small print that checks pins, pocket and rail fit
python tools/check_outputs.py [output/NAME ...]     check meshes and 3MF files
```

## Set up your printer (TECHNOLOGY.md)

[`TECHNOLOGY.md`](TECHNOLOGY.md) is your printer profile. The YAML block in it
sets:

| Key | Used for |
| --- | --- |
| `printer.bed`, `bed_margin`, `max_height` | Plate layout. Parts that do not fit together get one plate each |
| `printer.nozzle` | Thin-line warnings (anything under 1.5 x nozzle) |
| `printer.multicolor` | `filament-change` (manual pause, M600), `multi-material` (AMS, MMU, CFS) or `single-color` |
| `slicer` | Step-by-step colour-change instructions for Cura, PrusaSlicer, OrcaSlicer or Bambu Studio |
| `print.layer_height`, `first_layer_height` | The engraving floor is moved onto a layer boundary and the colour-change layer is computed from it |
| `print.material`, `materials` | Temperatures and speeds written into `PRINT_NOTES.md` |
| `fit.pin_clearance`, `card_clearance`, `slot_play`, `card_grip` | How tight the pins, the card pocket and the click are. Tune with the fit test (`--fit-test`) |

The committed file describes the maintainer's Original Prusa XL (2 toolheads,
HF0.4, PrusaSlicer). Replace it with your printer after you clone or fork. A 0.4 mm nozzle is recommended;
with 0.6 mm and larger, small text needs to be bigger and bolder.

## Print it

1. Open the plate `.3mf` in your slicer. The parts are already oriented and
   need **no supports**. Use 3 walls, 4 top and 4 bottom layers and 20 % gyroid
   infill. The thin parts are almost all walls and solid layers anyway; 100 %
   infill only adds about 3 g.
2. Set the first layer and layer height to the values in `TECHNOLOGY.md`.
3. Add the colour change at the layer named in `PRINT_NOTES.md`:
   - **Cura**: Extensions → Post Processing → Modify G-Code → Filament Change, at that layer.
   - **PrusaSlicer**: in the preview, move the layer slider to that layer and click `+`.
     On a multi-tool printer (Prusa XL, MMU) right-click `+` and choose
     **Change extruder → Extruder 2** instead.
   - **OrcaSlicer, Bambu Studio, Creality Print**: in the preview, right-click
     the layer slider at that layer → Add color change (Add pause for a manual swap).
4. PETG is recommended (tough pins, survives a hot car); PLA is fine indoors.
   Use plain filament: carbon-fibre or metal-filled filament can block NFC readers.
5. Assemble as described in `PRINT_NOTES.md`. For the two-part holders, press
   the front onto the pins of the back; glue them if the fit is loose.

Every push builds all examples, checks that each part is a single closed
volume sitting on the bed, and slices the plates with PrusaSlicer. During
development all plates were also sliced with PrusaSlicer 2.9.8 on the stock
"Original Prusa XL - 2T Input Shaper HF0.4" preset, and all parts with Cura
(CuraEngine 5.13).

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` in the same Python (or venv) you run the script with |
| "font ... not found" | Use a bundled font (`Montserrat-Black.ttf`, `Montserrat-Bold.ttf`, `Barlow-SemiBold.ttf`, `Barlow-Bold.ttf`), list several (`font: [Arial Black, Montserrat-Black.ttf]`), or see `--list fonts` |
| Magenta circles / "narrower than" warnings | Make that element bigger, use a bolder font, add `tracking: 0.08`, or increase `line` / `wall` |
| "does not fit on one plate" | Print the `_plate-<part>.3mf` files one after another |
| Pins too tight / too loose | Raise / lower `fit.pin_clearance` in `TECHNOLOGY.md` by 0.05-0.1 mm and rebuild |
| Card falls out / hard to push in | Raise / lower `fit.card_grip` by 0.05-0.1 mm and rebuild |
| Card too wide or loose sideways | Raise / lower `fit.card_clearance` by 0.2 mm |
| Logo comes out as a block | The image needs dark artwork on a light or transparent background; try `invert_colors: true` or another `threshold` |
| Colour change at the wrong height | The slicer's first layer height differs from `TECHNOLOGY.md`; make them the same |

## Contributing and forking

- Fork, then make `TECHNOLOGY.md` yours. Keep personal badges in `badges/`;
  `output/` is git-ignored.
- Only commit logos you are allowed to publish, and fonts whose licence
  allows redistribution.
- New holder designs are Python classes in `badgemaker/holders/`. Follow
  [.kiro/skills/add-holder-design/SKILL.md](.kiro/skills/add-holder-design/SKILL.md)
  (works as a checklist without Kiro too), then run every example with
  `--holder <yours>` and `python tools/check_outputs.py`.
- Pull requests run the same build check as above.

## License

Code: [MIT](LICENSE). Bundled fonts in `assets/fonts/`: SIL Open Font License
1.1 (licence files next to them).
