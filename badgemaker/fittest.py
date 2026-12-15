"""Fit test: three small pieces that check every fit setting in TECHNOLOGY.md
before you print a whole badge.

- pocket-back + pocket-front: a short slice of the classic / vertical pocket.
  The card (short edge first) slides between them, clicks past one bump and
  stops at the top band. The front's top band has the 2 assembly holes plus a
  row of 5 test holes from 0.1 mm tighter (left) to 0.1 mm looser (right).
- rail: a short slice of the rail holder with both 45-degree lips.
"""
import os

from shapely.geometry import Polygon, box

from . import export, geometry as G
from .config import load_profile
from .holders.base import CARD_H, HolderInfo, Part
from .holders.pocket import PIN_D, PocketHolder
from .holders.rail import WALL, Rail

STEPS = (-0.1, -0.05, 0.0, 0.05, 0.1)


class FitPocket(PocketHolder):
    info = HolderInfo(key="fit-pocket", title="fit test pocket", summary="", parts="")

    def __init__(self, profile):
        super().__init__({}, profile)
        pw = CARD_H + self.card_clear
        self.W, self.H = pw + 8.0, 32.0
        self.outline = G.rounded_rect(0, 0, self.W, self.H, 3)
        self.cutouts = Polygon()
        self.pocket = box(4.0, -1, 4.0 + pw, 25.0)
        self.pins = [(9.0, 28.5), (self.W - 9.0, 28.5)]
        self.bumps = [(self.W / 2, 5.0)]
        self.back_window = G.rounded_rect(9, 9, self.W - 9, 21, 3)
        self.front_window = G.rounded_rect(8, 7, self.W - 8, 22, 3)
        x0, step = self.W / 2 - 2 * 7.0, 7.0
        self.ladder = [(x0 + i * step, 28.5, PIN_D + self.pin_clear + d) for i, d in enumerate(STEPS)]

    def front_2d(self):
        g = super().front_2d()
        return g.difference(G.union([G.circle(x, y, d) for x, y, d in self.ladder]))

    def parts(self, engrave=None, floor=None):
        return [Part("pocket-front", self.build_front(Polygon(), 0.8), "flat side on the bed"),
                Part("pocket-back", self.build_back(), "flat side on the bed, pins up")]


class FitRail(Rail):
    def __init__(self, profile):
        super().__init__({}, profile)
        self.L = 34.0
        self.H = self.card_top + WALL
        self.outline = G.rounded_rect(0, 0, self.L, self.H, 3)
        self.hole = Polygon()
        self.slot = box(WALL, WALL, self.L + 5, self.card_top)

    def parts(self, engrave=None, floor=None):
        return [Part("rail", self.build(Polygon(), self.top - 1.2), "flat side on the bed, lips up")]


def build_fit_test(out_root, technology=None):
    profile = load_profile(technology)
    pocket, rail = FitPocket(profile), FitRail(profile)
    parts = pocket.parts() + rail.parts()
    plates, info = export.layout(parts, profile)
    out_dir = os.path.join(out_root, "fit-test")
    os.makedirs(out_dir, exist_ok=True)
    files = export.export_all(parts, plates, out_dir, "fit-test")
    slot, bump = pocket.card_fit()
    fit = profile["fit"]
    holes = ", ".join("%.2f" % d for _, _, d in pocket.ladder)
    notes = os.path.join(out_dir, "FIT_TEST.md")
    with open(notes, "w", encoding="utf-8") as f:
        f.write("""# Fit test

Print `fit-test_plate.3mf` (about 25 minutes and 10 g, one colour is fine) with the same
material and settings you will use for the badge. Then test with a real card.

Built from TECHNOLOGY.md: pin_clearance {pc}, card_clearance {cc}, slot_play {sp},
card_grip {cg}. Card slot {slot:.2f} mm high, bump {bump:.2f} mm high.

## 1. Pins (pocket-back + pocket-front)

The front's top band has 2 assembly holes and, between them, 5 test holes
from left to right: {holes} mm (your setting is the middle one).
Push one pin of the back into each test hole.

| What you feel | Change in TECHNOLOGY.md |
| --- | --- |
| Middle hole is a firm push fit | Nothing |
| Middle hole too tight, a hole to the right fits | Raise `fit.pin_clearance` by 0.05 per hole to the right |
| Middle hole loose, a hole to the left fits | Lower `fit.pin_clearance` by 0.05 per hole to the left |

## 2. Card pocket (classic and vertical holders)

Press the front onto the back (no glue). Slide the card in from the open
bottom edge, short edge first.

| What you feel | Change |
| --- | --- |
| Slides in, a light click at the bump, no rattle | Nothing |
| Very hard to push past the bump | `fit.card_grip` down by 0.05 |
| No click, slides out on its own | `fit.card_grip` up by 0.1 |
| Card rattles front to back | `fit.slot_play` down by 0.1 |
| Card rubs on the sides | `fit.card_clearance` up by 0.2 |

## 3. Rail

Slide the card in from the open end, short edge first, under both lips.

| What you feel | Change |
| --- | --- |
| Slides in, light click at the end, lips hold it | Nothing |
| Card pops out from under a lip when you bend it | `fit.card_clearance` down by 0.2 |
| Too stiff to slide | `fit.slot_play` up by 0.1 |

Rebuild the fit test after a change if you are unsure, then build your badge.
""".format(pc=fit["pin_clearance"], cc=fit["card_clearance"], sp=fit.get("slot_play", 0.2),
           cg=fit.get("card_grip", 0.1), slot=slot, bump=bump, holes=holes))
    files["notes"] = notes
    import json
    with open(os.path.join(out_dir, "build.json"), "w", encoding="utf-8") as f:
        json.dump({"badge": "fit-test", "holder": "fit-test", "fits_on_bed": info["fits"],
                   "parts": {p.name: [round(v, 2) for v in p.mesh.extents] for p in parts},
                   "files": {k: os.path.basename(v) for k, v in files.items()}}, f, indent=2)
    return files, info
