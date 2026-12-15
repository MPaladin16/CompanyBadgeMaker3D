"""rail: one-piece, supportless open-face holder.

Inspired by the popular "supportless ID card / badge holder" designs on
Printables: the card slides in from the side under 45-degree lips on three
edges, so the part prints flat in one go with no supports. The card front
stays fully visible; the artwork goes on the header band above it.
"""
from shapely.geometry import box

from .. import geometry as G
from .base import CARD_H, CARD_W, Face, HolderInfo, Holder, Part

WALL = 1.6        # solid wall outside the card edge
LIP = 1.6         # how far the 45-degree lip reaches over the card
FLOOR_T = 1.2     # floor under the card (slot and bump heights: Holder.card_fit)
ENGRAVE_DEPTH = 1.2
BUMP_D = 2.0


class Rail(Holder):
    info = HolderInfo(
        key="rail",
        title="Rail one-piece holder (supportless, card visible)",
        summary="About 91 x 80 mm, 3.8 mm thick. One part. The card slides in from the right under "
                "45-degree lips and clicks past two bumps. Artwork goes on the header band with the lanyard slot.",
        parts="1 part, prints flat without supports.",
        inspired_by=[
            "ID Card / Badgeholder - supportless by Chrismettal: https://www.printables.com/model/42136",
            "Supportless ID Card / Badge Holder by JesseW3D: https://www.printables.com/model/286327",
        ],
        options={
            "header_height": (22.0, "height of the artwork band above the card in mm (16-40)"),
            "back_window": (True, "finger window in the floor for pushing the card out"),
        },
    )

    def __init__(self, options, profile):
        super().__init__(options, profile)
        hh = float(self.opt["header_height"])
        if not 16 <= hh <= 40:
            from ..config import ConfigError
            raise ConfigError("rail header_height must be between 16 and 40 mm")
        self.slot_w = CARD_H + self.card_clear
        self.L = WALL + CARD_W + 0.6 + 3.5            # room for the retaining bumps at the open end
        self.card_top = WALL + self.slot_w
        self.W = self.L
        self.H = self.card_top + WALL + hh
        # heights on the user's layer grid (3.8 mm at 0.2 mm layers)
        self.floor_t = self.on_grid(FLOOR_T)
        self.gap, self.bump_h = self.card_fit()
        self.z0 = self.floor_t + self.gap             # top of the card slot
        self.lip = self.layers_up(LIP)               # 45 degrees: reach = height
        self.top = round(self.z0 + self.lip, 4)
        self.outline = G.rounded_rect(0, 0, self.L, self.H, 3)
        self.hole = G.stadium(self.L / 2, self.H - 4.4, 16, 4.2)
        self.slot = box(WALL, WALL, self.L + 5, self.card_top)
        self.header_y = self.card_top + WALL

    def face(self):
        L, H, hy = self.L, self.H, self.header_y
        slot_bottom = H - 4.4 - 2.1
        keep = G.union([box(-1, -1, L + 1, hy + 0.6), self.hole.buffer(1.5)])
        return Face(
            outline=self.outline.difference(self.hole),
            keepout=keep,
            regions={
                "title": (4, hy + 2.5, L - 4, slot_bottom - 1.2),
                "subtitle": (4, slot_bottom, L / 2 - 11, H - 2.5),
                "icon": (L / 2 + 11, slot_bottom, L - 4, H - 2.5),
                "full": (3, hy + 1.5, L - 3, H - 2),
            },
            top=self.top, floor=self.top - ENGRAVE_DEPTH, part="holder", edge_margin=2.0,
            card_view=box(WALL + self.lip, WALL + self.lip, L - 3.5, self.card_top - self.lip),
            aliases={"left": "subtitle", "right": "icon", "logo": "icon", "footer": "subtitle", "top": "title"},
        )

    def build(self, engrave, floor):
        z0, ft = self.z0, self.floor_t
        body = G.extrude(self.outline.difference(self.hole), 0, self.top)
        low = G.extrude(self.slot, ft, z0 + 0.01)
        lip = G.loft_hull(self.slot, z0, self.slot.buffer(-(self.lip + 0.5), join_style=2), self.top + 0.5)
        cut = [low, lip]
        if self.opt["back_window"]:
            # card still rests on a >= 5.5 mm floor strip on every side
            win = G.rounded_rect(WALL + 5.5, WALL + 5.5, self.L - 11, self.card_top - 5.5, 4)
            cut.append(G.extrude(win, -1, ft + 0.05))
        body = G.boolean_difference(body, cut)
        bumps = [G.cylinder(self.L - 1.75, y, BUMP_D, ft - 0.01, ft + self.bump_h)
                 for y in (WALL + 12, self.card_top - 12)]
        body = G.boolean_union([body] + bumps)
        cutter = G.extrude(engrave, floor, self.top + 0.5)
        return G.boolean_difference(body, [cutter])

    def parts(self, engrave, floor=None):
        floor = self.top - ENGRAVE_DEPTH if floor is None else floor
        return [Part("holder", self.build(engrave, floor), "flat side on the bed, lips up")]

    def assembly(self):
        return "\n".join([
            "- Slide the card in from the open right side, under the lips, until it clicks past the two bumps and touches the left wall.",
            "- To take it out, push the card to the right through the finger window in the back.",
            "- Thread the lanyard clip through the slot in the header.",
        ])

