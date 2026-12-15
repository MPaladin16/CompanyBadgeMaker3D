# Changelog

## v1.0.0

First public release.

- Three parametric holders for ISO ID-1 / CR80 cards: `classic` (landscape,
  card hidden), `vertical` (portrait photo-ID), `rail` (one piece, supportless).
- Badge files in YAML: text, SVG / PNG / JPG logos, built-in icons, borders,
  spider webs, honeycomb, circuit traces, slashes, reversed banners.
- Per-user printer profile in `TECHNOLOGY.md`: plate layout for your bed,
  thin-line checks for your nozzle, engraving floor and fit heights on your
  layer grid, colour-change steps for Cura, PrusaSlicer, OrcaSlicer and
  Bambu Studio (including tool changes on multi-tool printers).
- Outputs: `preview.png`, `render.png`, per-part STLs, a plate STL and 3MF,
  `PRINT_NOTES.md`.
- Fit test print (`--fit-test`) and `tools/check_outputs.py` for mesh checks.
- Kiro skills (`make-badge`, `setup-printer`, `add-holder-design`) and steering.
- Bundled Montserrat and Barlow fonts (SIL OFL 1.1).
