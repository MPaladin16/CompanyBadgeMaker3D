# Badge file reference

A badge file (`badges/<name>.yaml`) says which holder to print and what to
engrave on it. All sizes are millimetres. The face is seen from the front,
origin at the bottom-left corner, x to the right, y up.

## Top level

| Key | Default | Meaning |
| --- | --- | --- |
| `name` | file name | Output folder `output/<name>/`. Letters, digits, `-`, `_`. |
| `holder` | `classic` | `classic`, `vertical` or `rail`. See `python build_badge.py --list holders`. |
| `holder_options` | `{}` | Options of the chosen holder (table below). |
| `material` | `print.material` in TECHNOLOGY.md | Must exist under `materials` in TECHNOLOGY.md. |
| `colors.floor` | `#1b1b1b` | Colour of the first layers. Every engraved area shows it. |
| `colors.top` | `#e8e8e8` | Colour of the face above the colour change. |
| `artwork` | `[]` | List of elements, below. |

## Holder options

| Holder | Option | Default | Meaning |
| --- | --- | --- | --- |
| classic | `back_window` | `true` | Window in the back so the card's back shows. |
| classic | `thumb_notch` | `true` | Half-round notch for pushing the card out. |
| vertical | `window` | `true` | Photo window in the front frame. |
| vertical | `window_height` | `52` | Window height; it starts 10 mm above the bottom edge. |
| vertical | `back_window` | `true` | Finger window in the back for pushing the card out. |
| rail | `header_height` | `22` | Artwork band above the card, 16-40 mm. |
| rail | `back_window` | `true` | Finger window in the floor. |

## Placing an element

Every element is placed in a box, given one of two ways:

- `region: title`: a named box from the holder. The names `title`, `subtitle`,
  `icon`, `footer` and `full` exist on every holder, so a badge can switch
  holders without edits. Print the boxes with
  `python build_badge.py --list regions`, or draw them on the preview with
  `--regions`.
- `box: [x0, y0, x1, y1]`: an exact box in mm. Only valid for the holder it was
  made for.

The element is scaled to the largest size that fits the box, keeping its
proportions. Optional keys:

| Key | Default | Meaning |
| --- | --- | --- |
| `align` | `center` | `left`, `center`, `right` inside the box. |
| `valign` | `middle` | `bottom`, `middle`, `top` inside the box. |
| `height` | none | Fixed height in mm instead of filling the box (shrinks if too wide). |
| `rotate` | `0` | Degrees, counter-clockwise (text, shape). |
| `stretch` | `false` | Fill the box exactly, distorting proportions. |
| `invert` | `false` | Engrave a banner that fills the box; the element itself stays raised. |
| `pad`, `radius` | `1.5`, `1.0` | Banner margin and corner radius when `invert: true`. |
| `clearance` | `1.5` | How far decorations stay away from this element. |

Anything that overlaps a hole, a window or the edge is cut off, and the build
prints a warning.

## Solid elements

### text
```yaml
- type: text
  text: "ACME\nROBOTICS"   # \n for a second line
  font: Montserrat-Black.ttf   # bundled file, system family ("Arial Black", "Segoe UI Bold"), path,
                               # or a list tried in order: [Arial Black, Montserrat-Black.ttf]
  tracking: 0.05           # extra letter spacing as a fraction of the font size
  line_spacing: 1.25
  region: title
```
Fonts are looked up in `assets/fonts/` first, then on the system
(`python build_badge.py --list fonts`). Bundled: `Montserrat-Black.ttf`,
`Montserrat-Bold.ttf`, `Barlow-SemiBold.ttf`, `Barlow-Bold.ttf` (SIL Open Font
License), the same on every OS. Without `font`, Montserrat Bold is used. If
no listed font is found, Montserrat Bold is used and the build warns. Bold
fonts print best below 6 mm.

### image
```yaml
- type: image
  file: assets/logo.svg    # SVG, PNG or JPG; path relative to the badge file or the repo root
  threshold: 128           # 0-255, pixels darker than this are engraved
  invert_colors: false     # true for light artwork on a dark background
  region: icon
```
**SVG** (best): dark fills and strokes become engraving, white shapes drawn on
top cut it away again (logo knock-outs), transforms and `fill-rule` are
respected. `threshold` is not used. `invert_colors: true` swaps dark and light.

**PNG / JPG**: dark artwork on a white or transparent background, at least 500 px
wide.

### shape
```yaml
- type: shape
  shape: star              # star, heart, bolt, chevrons, hexagon, person, gear, globe, chip,
                           # laptop, computer, spider-mask
  outline: 0.8             # optional: line width for an outline instead of a filled shape
  region: icon
```

## Decorations

Decorations are added after the solid elements and keep `clearance` mm away
from them. Pieces smaller than `min_fragment` mm² (default 2) are dropped.

| Type | Keys |
| --- | --- |
| `border` | `inset` (1.4), `width` (0.8). A line along the outline. |
| `spider-web` | `corner` (`top-left`, `top-right`, `bottom-left`, `bottom-right`) or `hub: [x, y]` + `angles: [a0, a1]`; `size` (50), `rings` (7), `spokes` (8), `line` (0.7). |
| `honeycomb` | `region` or `box`, `cell` (4.0, across flats), `wall` (0.8). |
| `circuit` | `points: [[x, y], ...]`, `width` (0.8), `pad` (2.0). A PCB trace with round pads at both ends. |
| `slashes` | `region` or `box`, `count` (3), `width` (1.2), `angle` (60). |

## Printability checks

After every build the engraving is checked against the nozzle in
TECHNOLOGY.md. Grooves and walls narrower than 1.5 x nozzle are reported as
warnings and circled in magenta on `preview.png`. Fix them by making the
element bigger, choosing a bolder font, adding `tracking`, or setting a larger
`line` / `wall`.
