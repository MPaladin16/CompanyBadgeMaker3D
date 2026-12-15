# CompanyBadgeMaker3D

Design a company badge / NFC card holder, preview it, and get STL and 3MF
files sized for **your** printer. Pick one of three holder designs, write
your text, add a logo, choose two filament colours. A script builds the 3D
parts with the artwork engraved down to a colour-change layer, so a single
filament swap gives a two-colour badge.

It works from the command line, and it is set up for [Kiro](https://kiro.dev):
open the folder in Kiro and say "make me a badge".

| classic | vertical | rail |
| --- | --- | --- |
| ![classic](docs/images/holder-classic.png) | ![vertical](docs/images/holder-vertical.png) | ![rail](docs/images/holder-rail.png) |

## The three holders

| Holder | Size | What it is | Parts |
| --- | --- | --- | --- |
| `classic` | 106 x 66 mm | Landscape slide-in NFC badge. The card is hidden, so the whole front is artwork. Card slides in from the bottom and clicks past two bumps; thumb notch to push it out; lanyard slot on the side. | Back with pocket + 4 pins, front cover |
| `vertical` | 68 x 116 mm | Portrait photo-ID badge in the style of classic office / contractor badge holders. Photo window, header band with lanyard slot. | Back with pocket + 4 pins, front frame |
| `rail` | 91 x 80 mm | One-piece holder that prints flat with no supports. The card slides under 45° lips and stays fully visible. Artwork on the header. | 1 part |

`rail` is inspired by the popular supportless holders on Printables:
[Chrismettal's ID Card / Badgeholder](https://www.printables.com/model/42136) and
[JesseW3D's remix](https://www.printables.com/model/286327).
`vertical` follows the classic rigid vertical badge holder, for example
[ChiefGeek's dual badge holder](https://www.printables.com/model/380859-dual-badge-holder-designed-for-vertical-bulk-print).
All three are generated from code in this repo; no third-party model files
are included.

## Quick start

Python 3.9 or newer.

```bash
git clone https://github.com/MPaladin16/CompanyBadgeMaker3D.git
cd CompanyBadgeMaker3D
pip install -r requirements.txt

python build_badge.py --check-printer                     # check TECHNOLOGY.md
python build_badge.py badges/examples/acme-vertical.yaml  # build an example
```

Output lands in `output/<badge name>/`:

| File | What it is |
| --- | --- |
| `preview.png` | Front in your colours, 3D view, the other part, and the plate on your bed |
| `<name>_plate.3mf` | All parts on one plate, in print orientation. Open this in your slicer |
| `<name>_plate.stl`, `<name>_<part>.stl` | The same as STL, plate and per part |
| `PRINT_NOTES.md` | Settings, the colour-change layer and slicer steps for your printer, assembly |
| `build.json` | Machine-readable summary and warnings |

## Make your own badge

```bash
python build_badge.py --new my-badge --holder classic   # creates badges/my-badge.yaml
# edit the file: text, logo, colours, decorations
python build_badge.py badges/my-badge.yaml --preview-only --regions   # fast preview with layout boxes
python build_badge.py badges/my-badge.yaml                            # final STL + 3MF
python build_badge.py badges/my-badge.yaml --holder rail --preview-only   # try another holder
```

A badge file looks like this:

```yaml
name: my-badge
holder: vertical
colors: {floor: "#0b2545", top: "#f4f4f4"}   # floor colour shows in the engraving
artwork:
  - {type: text, text: ACME, font: Arial Black, region: title}
  - {type: text, text: Jane Doe, font: Arial Bold, region: subtitle}
  - {type: image, file: assets/acme_logo.png, region: icon}
  - {type: border}
```

Elements: `text`, `image` (PNG/JPG logo), `shape` (star, heart, bolt,
chevrons, hexagon, spider-mask) and the decorations `border`, `spider-web`,
`honeycomb`, `circuit`, `slashes`. Decorations stay clear of text and logos
automatically. Every key is in [docs/ARTWORK.md](docs/ARTWORK.md).

Each build checks the engraving against your nozzle and circles lines that are
too thin to print on the preview.

## Your printer: TECHNOLOGY.md

[TECHNOLOGY.md](TECHNOLOGY.md) holds your printer profile: bed size, nozzle,
layer height, slicer (Cura, PrusaSlicer, OrcaSlicer, Bambu Studio), how you do
two colours (manual filament change, AMS / MMU, or single colour), material
settings, and fit clearances. Builds use it for the plate layout, the
thin-line checks, the colour-change layer and the slicer instructions.

The committed file describes the maintainer's Creality CR-200B. After you fork,
change it by hand or ask Kiro to "set up my printer".

## Using it with Kiro

The repo ships a `.kiro/` folder:

| File | What it does |
| --- | --- |
| `.kiro/skills/make-badge` | Asks for holder, text, logo and colours, writes the badge file, builds, shows the preview, and repeats until you approve. Then exports STL / 3MF |
| `.kiro/skills/setup-printer` | Asks for your printer and slicer, looks up the bed size, edits TECHNOLOGY.md and verifies it. Also tunes fit clearances after a test print |
| `.kiro/skills/add-holder-design` | Guide for adding a fourth holder design to the code |
| `.kiro/steering/*.md` | Project context Kiro always has: product, structure, your printer profile, design rules |

Open the folder in Kiro and type `/make-badge`, or just describe the badge you want.

## Printing

- PETG is recommended (tough pins, survives a hot car). PLA works indoors.
- Use plain filament; carbon-fibre or metal-filled filament can block NFC readers.
- Everything is already oriented. Supports off, 100 % infill.
- Two colours: the build tells you the layer for the filament change and how
  to add it in your slicer.

## Adding a holder design

Holders are Python classes in `badgemaker/holders/`. See
[.kiro/skills/add-holder-design/SKILL.md](.kiro/skills/add-holder-design/SKILL.md)
for the steps and checks. Pull requests with new designs are welcome.

## License

[MIT](LICENSE).
