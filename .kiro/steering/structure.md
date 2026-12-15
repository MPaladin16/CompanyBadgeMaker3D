---
inclusion: always
---

# Project structure

```
build_badge.py            CLI entry point (build, --new, --list, --check-printer)
TECHNOLOGY.md             the user's printer profile (YAML block) + printer notes
badges/
  _template.yaml          starting point for `--new`
  examples/               neutral examples, one per holder (also the README gallery)
  showcase/               unofficial big-company mock-ups (text + generic icons)
  <name>.yaml             the user's own badges
assets/                   logos (PNG/JPG); fonts/ holds bundled OFL fonts (Montserrat, Barlow)
badgemaker/
  config.py               TECHNOLOGY.md + badge file loading and validation
  fonts.py                cross-platform font lookup with fallback
  geometry.py             shapely/trimesh helpers (text, image tracing, extrude, booleans)
  artwork.py              artwork elements, layout, printability checks
  holders/                one module per holder design + registry in __init__.py
  export.py               bed layout, STL and 3MF export
  preview.py              preview.png (2D colours, 3D render, back view, bed)
  notes.py                PRINT_NOTES.md from the printer profile
  build.py                pipeline: profile + badge -> output/<name>/
docs/ARTWORK.md           reference for every badge file key
docs/images/              README pictures (copies of output/*/render.png)
tools/check_outputs.py    mesh / 3MF / bed checks for built badges
.github/workflows/        CI: build on 3 OSes, check, slice with PrusaSlicer + OrcaSlicer
output/<name>/            generated, git-ignored
```

## Commands

```
python build_badge.py badges/<name>.yaml                 full build
python build_badge.py badges/<name>.yaml --preview-only  fast iteration
python build_badge.py badges/<name>.yaml --regions       show layout boxes on the preview
python build_badge.py badges/<name>.yaml --holder rail   try another holder
python build_badge.py --new <name> --holder classic      new badge from the template
python build_badge.py --list holders|regions|shapes|elements|fonts
python build_badge.py --check-printer
python build_badge.py BADGE.yaml --technology FILE --out DIR   other printer profile / output dir
python tools/check_outputs.py [output/<name> ...]               verify built files
```

Each build writes `output/<name>/build.json` with warnings, part sizes, the
colour-change layer and file paths. Read it instead of parsing console output.

## Code conventions

- Python 3.9 compatible. No new dependencies without updating `requirements.txt`.
- All geometry in millimetres; faces are 2D shapely geometry, parts are
  watertight trimesh meshes in print orientation (z = 0 on the bed).
- User mistakes raise `ConfigError` with a message that says how to fix them.
- Extrusions and booleans go through manifold3d (`geometry.extrude`,
  `boolean_union`, `boolean_difference`), which always returns closed volumes.
- After changing geometry code, rebuild every file in `badges/examples` and
  `badges/showcase` and run `python tools/check_outputs.py`.
