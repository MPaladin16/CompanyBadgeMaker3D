"""vertical: portrait corporate badge with a photo window.

The look of the classic hard-plastic vertical ID holders issued at offices
and defence contractors: lanyard slot on top, a header band for the company
name, and a window that shows the photo part of the card.
Two parts: a back with a portrait card pocket (open at the bottom) and 4 pins,
and a front frame that presses onto the pins.
"""
from shapely.geometry import box

from .. import geometry as G
from ..config import ConfigError
from .base import CARD_H, CARD_W, Face, HolderInfo
from .pocket import BUMP_D, FRONT_FLOOR, FRONT_T, PocketHolder

W, H = 68.0, 116.0


class Vertical(PocketHolder):
    info = HolderInfo(
        key="vertical",
        title="Vertical photo-ID badge (portrait, card visible)",
        summary="68 x 116 mm. Portrait card pocket open at the bottom, photo window in the front, "
                "header band with the lanyard slot on top. Artwork goes on the header and around the window.",
        parts="2 parts (back with pocket + pins, front frame). Total 6.5 mm thick.",
        inspired_by=[
            "Classic vertical rigid badge holders (office / DoD contractor style), e.g. "
            "https://www.printables.com/model/380859-dual-badge-holder-designed-for-vertical-bulk-print",
        ],
        options={
            "window": (True, "photo window in the front frame"),
            "window_height": (52.0, "height of the photo window in mm (from 10 mm above the bottom edge)"),
            "back_window": (True, "window in the back for pushing the card out"),
        },
    )

    def __init__(self, options, profile):
        super().__init__(options, profile)
        self.outline = G.rounded_rect(0, 0, W, H, 6)
        self.cutouts = G.stadium(W / 2, 109.5, 16, 4.2)
        pw = CARD_H + self.card_clear          # portrait: card width is CARD_H
        x0 = (W - pw) / 2
        card_bottom = 6.0
        top = card_bottom + CARD_W + 0.6
        self.pocket = box(x0, -1, x0 + pw, top)
        by = card_bottom - BUMP_D / 2 - 0.3
        self.bumps = [(20, by), (W - 20, by)]
        px = x0 / 2
        self.pins = [(px, 18), (W - px, 18), (px, 84), (W - px, 84)]
        self.win_top = 10 + float(self.opt["window_height"])
        if self.opt["window"]:
            if not 20 <= self.win_top <= top - 4:
                raise ConfigError("window_height must be between 10 and %.0f mm" % (top - 14))
            self.front_window = G.rounded_rect(10, 10, W - 10, self.win_top, 3)
        # card rests on a >= 4.5 mm floor strip on every side
        self.back_window = G.rounded_rect(11, 12, W - 11, 86, 4) if self.opt["back_window"] else None

    def face(self):
        art_bottom = (self.win_top + 2.5) if self.opt["window"] else 10
        regions = {
            "title": (8, 91, W - 8, 104.5),
            "subtitle": (8, 79.5, W - 8, 88),
            "icon": (6, max(art_bottom, 64.5), W - 6, 77),
            "footer": (11, 2.5, W - 11, 7.5),
            "full": (3, 3, W - 3, H - 3),
        }
        if self.opt["window"]:
            regions["window"] = (10, 10, W - 10, self.win_top)
        return Face(
            outline=self.front_2d(),
            keepout=self.base_keepout(),
            regions=regions,
            top=FRONT_T, floor=FRONT_FLOOR, part="front", edge_margin=2.5,
            card_view=self.front_window,
            aliases={"logo": "icon", "top": "title"},
        )

    def assembly(self):
        return "\n".join([
            "- Press the front frame onto the 4 pins of the back, artwork facing out. Glue the pins if the fit is loose.",
            "- Slide the card (photo side to the front) in through the open bottom edge until it clicks past the two bumps.",
            "- To take the card out, push it down through the back window with your thumb.",
        ])
