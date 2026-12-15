---
name: add-holder-design
description: Add a new card holder design (a new holder type) to CompanyBadgeMaker3D's Python code. Use when the user or a contributor wants a holder shape that classic, vertical and rail do not cover, for example a keychain tag, a double-card holder or a clip-on badge.
metadata:
  project: CompanyBadgeMaker3D
---

# Add a holder design

Holders live in `badgemaker/holders/`. Read `base.py` (the interface),
`pocket.py` (shared two-part pocket + pins builder) and the closest existing
holder before you start:

- two parts pinned together, card in a pocket: copy `classic.py` or `vertical.py`
  (subclass `PocketHolder`, set outline, cutouts, pocket, pins, bumps, windows).
- one printed part: copy `rail.py` (subclass `Holder`, write `parts()` yourself).

## Steps

1. Agree the design with the user: card size (ID-1 is 85.6 x 53.98 x 0.76 mm,
   constants in `base.py`), orientation, how the card goes in and is held, how
   it comes out, lanyard attachment, and whether it must print without
   supports. If they point to a published design, take ideas and credit it in
   `inspired_by`; do not copy its files unless its licence allows it.
2. Create `badgemaker/holders/<key>.py` with a `HolderInfo` (key, title,
   summary, parts, inspired_by, options) and the methods `face()`,
   `parts(engrave, floor)` and `assembly()`. `floor` is `face.floor` moved onto the
   user's layer grid; cut the engraving down to it, not to a constant.
3. `face()` must return the standard regions `title`, `subtitle`, `icon`,
   `footer`, `full` (or map them with `aliases`), a `keepout` covering holes,
   windows and pins, and `floor` = the z the engraving is cut to.
4. Use `fit.card_clearance` and `fit.pin_clearance` from the profile
   (`self.card_clear`, `self.pin_clear`) for every fit, never fixed numbers.
5. Every overhang must be 45° or less, or bridged over a short span. Parts sit
   flat on z = 0.
6. Register the class in `HOLDERS` in `badgemaker/holders/__init__.py`.
7. Add `badges/examples/<something>-<key>.yaml` that uses only regions.

## Verify

1. `python build_badge.py --list holders` and `--list regions --holder <key>`.
2. `python build_badge.py badges/examples/<example>.yaml`, then
   `python tools/check_outputs.py output/<example>`: closed single-body meshes,
   on the bed, valid 3MF, no thin walls. Look at `preview.png` and `render.png`.
3. Build every other example with `--holder <key>` and check the artwork lands
   sensibly. Build with a small-bed profile too (`--technology` with a copy of
   TECHNOLOGY.md set to a 180 x 180 bed) and check the plate layout.
4. Check the card fit numerically: section the mesh with `trimesh`
   (`mesh.section(...)` or ray casts) at the card plane and confirm the pocket
   is card size + clearance and the retention features overlap the card.
5. Update the holder tables in `README.md`, `.kiro/steering/product.md` and
   the `make-badge` skill, and copy the example's `render.png` to
   `docs/images/render-<example>.png` for the README gallery. CI
   (`.github/workflows/build.yml`) builds, checks and slices every example on each push.
