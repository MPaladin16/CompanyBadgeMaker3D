"""Shared builder for two-part holders: a back with a card pocket and pins,
and a flat front cover that presses onto the pins and carries the artwork."""
from .. import geometry as G
from .base import Holder, Part

BASE_T = 1.6          # back floor thickness (moved onto the layer grid)
FRONT_T = 2.4         # front cover thickness
FRONT_FLOOR = 0.8     # engraving floor / colour change height in the front
PIN_D = 2.6
PIN_H = 1.4
BUMP_D = 2.4          # pocket depth and bump height come from Holder.card_fit()


class PocketHolder(Holder):
    """Subclasses set: outline (Polygon), cutouts (through all parts), pocket
    (Polygon, may extend past the outline on the open side), pins [(x, y)],
    bumps [(x, y)], back_window (Polygon or None), front_window (or None)."""

    outline = cutouts = pocket = back_window = front_window = None
    pins = bumps = ()

    def pin_holes(self):
        return G.union([G.circle(x, y, PIN_D + self.pin_clear) for x, y in self.pins])

    def front_2d(self):
        g = self.outline.difference(self.cutouts).difference(self.pin_holes())
        if self.front_window is not None:
            g = g.difference(self.front_window)
        return g

    def base_keepout(self):
        k = [self.cutouts.buffer(1.5), self.pin_holes().buffer(2.0)]
        if self.front_window is not None:
            k.append(self.front_window.buffer(2.0))
        return G.union(k)

    def build_back(self):
        base2d = self.outline.difference(self.cutouts)
        if self.back_window is not None:
            base2d = base2d.difference(self.back_window)
        rim2d = self.outline.difference(self.cutouts).difference(self.pocket)
        base_t = self.on_grid(BASE_T)
        depth, bump_h = self.card_fit()
        rim_top = base_t + depth
        meshes = [
            G.extrude(base2d, 0, base_t),
            G.extrude(rim2d, base_t - 0.01, rim_top),
        ]
        meshes += [G.cylinder(x, y, BUMP_D, base_t - 0.01, base_t + bump_h) for x, y in self.bumps]
        meshes += [G.pin(x, y, PIN_D, rim_top - 0.01, PIN_H + 0.01) for x, y in self.pins]
        back = G.boolean_union(meshes)
        return back

    def build_front(self, engrave, floor=FRONT_FLOOR):
        plate = G.extrude(self.front_2d(), 0, FRONT_T)
        cutter = G.extrude(engrave, floor, FRONT_T + 0.5)
        return G.boolean_difference(plate, [cutter])

    def parts(self, engrave, floor=FRONT_FLOOR):
        return [
            Part("front", self.build_front(engrave, floor), "face up, flat side on the bed"),
            Part("back", self.build_back(), "flat side on the bed, pins up"),
        ]
