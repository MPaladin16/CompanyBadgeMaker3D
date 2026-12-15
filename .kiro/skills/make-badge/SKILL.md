---
name: make-badge
description: Design, preview and export a 3D-printable company badge / NFC card holder. Use when the user wants a new badge, wants to change text, logo, colours, holder type or decorations of a badge, or asks for STL / 3MF files. Builds preview.png, STL and 3MF with build_badge.py.
metadata:
  project: CompanyBadgeMaker3D
---

# Make a badge

You turn the user's wishes into a badge file (`badges/<name>.yaml`), build it,
show the preview, and repeat until the user is happy. The script does all
geometry; you never write geometry code for a badge.

## 1. Check the setup (once per session)

1. Run `python build_badge.py --check-printer`.
   - Import error: run `pip install -r requirements.txt` and retry.
   - If `TECHNOLOGY.md` still describes the maintainer's printer (Original Prusa
     XL 2T) and the user has not confirmed that is their printer, ask:
     "Which printer and slicer do you use?" If it differs, run the
     `setup-printer` skill first. Bed size, nozzle and layer height change the
     output.
2. If the user has never printed a badge on this printer, suggest the fit test first:
   `python build_badge.py --fit-test`, then `output/fit-test/FIT_TEST.md`.
3. List the user's existing badges: `badges/*.yaml` (not `_template.yaml`).
   If they want to change one, skip to step 4.

## 2. Ask what they want

Ask in one short message, and offer sensible defaults so they can just say "ok":

1. **Holder**. Show this table:

   | Holder | What it is | Best for |
   | --- | --- | --- |
   | `classic` | Landscape 106 x 66 mm, card hidden, two parts pinned together, thumb notch | NFC / access cards, big logo, the whole front is artwork |
   | `vertical` | Portrait 68 x 116 mm, photo window, header with lanyard slot, two parts | Photo ID badges, the classic office look |
   | `rail` | One piece about 91 x 80 mm, card slides under 45° lips, no supports | Fast single print, card fully visible, artwork on the header |

   Pictures: `docs/images/holder-classic.png`, `holder-vertical.png`, `holder-rail.png`.
2. **Text**: company name (title) and the second line (name, role or team).
3. **Logo**: an SVG (best), or a PNG/JPG (dark on white or transparent), a built-in shape
   (`star`, `heart`, `bolt`, `chevrons`, `hexagon`, `person`, `gear`, `globe`,
   `chip`, `laptop`, `computer`, `spider-mask`), or none. Never draw or trace another company's logo
   unless the user provides the file and says they may use it.
   If they give a file, copy it into `assets/` and reference it from there.
4. **Colours**: two filament colours. The first (floor) colour shows inside the
   engraving, the second (top) is the face. Ask which spools they own.
5. **Decorations** (optional): `border`, `spider-web`, `honeycomb`,
   `circuit`, `slashes`.

## 3. Write the badge file

1. Pick a short slug for the name (lowercase, `-`). Run
   `python build_badge.py --new <slug> --holder <holder>`.
2. Edit `badges/<slug>.yaml`: text, fonts, logo, colours, decorations.
   - Use `region:` (`title`, `subtitle`, `icon`, `footer`, `full`), not `box:`,
     unless the user wants an exact position.
   - Convert colour names to hex (`#101820` black, `#c8102e` red, `#f4f4f4`
     white, `#0b2545` navy, `#f2b134` yellow, `#2e7d32` green).
   - Fonts: prefer the bundled `Montserrat-Black.ttf` / `Montserrat-Bold.ttf` (titles)
     and `Barlow-SemiBold.ttf` / `Barlow-Bold.ttf` (lines below). A system font
     should be a list with a bundled fallback: `[Arial Black, Montserrat-Black.ttf]`.
   - Starting points: `badges/examples/` (neutral) and `badges/showcase/`.
   - Key reference: `docs/ARTWORK.md`.

## 4. Build and show the preview

1. While iterating: `python build_badge.py badges/<slug>.yaml --preview-only`
   (add `--regions` when discussing positions).
2. Read `output/<slug>/build.json`. Fix every warning you can before showing
   the result:
   - "narrower than ... mm": bigger element, bolder font, more `tracking`,
     larger `line` / `wall`.
   - "cut off": smaller box or another region.
   - "is empty": the element sits outside the printable area or is covered.
   - "does not fit on one plate": tell the user, the per-part STLs still work.
3. Open `output/<slug>/preview.png` yourself (read the image) and check it
   looks like what the user asked for. Then give the user the path and a
   two-line summary: what is on the badge and anything you could not do.

## 5. Let the user change anything

Ask: "What would you like to change?" Typical requests and the edit:

| Request | Edit |
| --- | --- |
| bigger / smaller text | another region, or `height:` in mm |
| other font | `font:` (`python build_badge.py --list fonts`) |
| move left / right | `align:`; exact spot: `box: [x0, y0, x1, y1]` (preview axes are mm) |
| other holder | `holder:`; regions carry over. Remove `holder_options` that the new holder lacks |
| colours | `colors.floor` / `colors.top` |
| reversed look | `invert: true` on the element |
| smaller photo window | `holder_options: {window_height: 45}` (vertical) |

Rebuild with `--preview-only` after every change and show the preview again.
Change only what the user asked for.

## 6. Final export

When the user approves:

1. Run the full build: `python build_badge.py badges/<slug>.yaml`, then
   `python tools/check_outputs.py output/<slug>`. Fix anything it reports.
2. Tell them which file to open: `output/<slug>/<slug>_plate.3mf` (or the
   `_plate-<part>.3mf` files when the parts do not fit the bed together), and summarise `output/<slug>/PRINT_NOTES.md`: material,
   colour change layer and slicer steps, assembly.
3. Offer to note the result in TECHNOLOGY.md under "Notes about this printer"
   after they print it (fit too tight or loose, colour change worked).
