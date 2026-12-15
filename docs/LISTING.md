# Publishing checklist

Text to paste when you publish the repo and list the models. The GitHub
repository settings and model sites need your login, so these are done by hand.

## GitHub: About box (gear icon next to "About" on the repo page)

Description:

> Design a 3D-printable company badge / NFC card holder in minutes: 3 holder designs, your text and logo, two-colour engraving, STL + 3MF sized for your printer. Works with Kiro.

Website: leave empty, or link the Printables page once it exists.

Topics:

```
3d-printing badge-holder id-card nfc stl 3mf parametric cura prusaslicer kiro python
```

## GitHub: release

1. Repo page → Releases → "Draft a new release".
2. Choose the tag `v1.0.0` (already pushed).
3. Title: `v1.0.0`. Paste the v1.0.0 section of `CHANGELOG.md` as the text.
4. Optional: attach `output/lorem-ipsum/lorem-ipsum_plate.3mf` and
   `output/acme-rail/acme-rail_plate.3mf` so people can print without Python.

## Printables / MakerWorld listing

Title: `Parametric company badge / NFC card holder (3 designs, your logo)`

Summary:

> Three card holders for standard ID / NFC cards (85.6 x 54 mm): a landscape slide-in badge, a vertical photo-ID badge and a one-piece supportless rail. Make your own with free software: your company name, your logo, two-colour engraving, sized for your printer.

Description (keep the link at the top so people find the generator):

```
Make your own version: https://github.com/MPaladin16/CompanyBadgeMaker3D

Included here: ready-to-print example plates for all three holders.

- classic: 106 x 66 mm, two parts pinned together, card hidden, thumb notch
- vertical: 68 x 116 mm, two parts, photo window, lanyard slot on top
- rail: 91 x 80 mm, one part, no supports, card slides under 45-degree lips

Print: PETG or PLA, 0.2 mm layers, 3 walls, 4 top / 4 bottom, 20 % infill,
no supports. Two colours: change filament at layer 5 (classic, vertical)
or layer 14 (rail). Glue the pins of the two-part holders with superglue.

Set up for a Prusa XL and a Creality CR-200B. If your card is too tight or
too loose on your printer, print the fit test from the repo and adjust one number.
```

Files to upload: the example `*_plate.3mf` files, `docs/images/render-*.png`
and your own photos. Licence on the site: MIT is not offered on most model
sites; choose "Creative Commons Attribution" and link the repo for the code
licence.

Tags: `badge`, `badge holder`, `id card`, `nfc`, `card holder`, `lanyard`,
`parametric`, `supportless`.
