"""classic: landscape slide-in NFC badge (the original ENT / FER badge).

The card is fully hidden, so the whole 106 x 66 mm front is artwork space.
Two parts: a back with a card pocket open along the bottom edge and 4 pins,
and a 2.4 mm front cover that presses onto the pins.
"""
from shapely.geometry import box

from .. import geometry as G
from .base import CARD_H, CARD_W, Face, HolderInfo
from .pocket import BUMP_D, FRONT_FLOOR, FRONT_T, PocketHolder

W, H = 106.0, 66.0


class Classic(PocketHolder):
    info = HolderInfo(
        key="classic",
        title="Classic slide-in badge (landscape, card hidden)",
        summary="106 x 66 mm. The card slides into a pocket from the bottom edge and clicks past two "
                "bumps; a thumb notch pushes it out. The full front is artwork space. Lanyard slot on the right.",
        parts="2 parts (back with pocket + pins, front cover). Total 6.5 mm thick.",
        inspired_by=["The ENT / XR Developer NFC badge this project started from"],
        options={
            "back_window": (True, "window in the back so the card's back side shows"),
            "thumb_notch": (True, "half-round notch at the bottom to push the card out"),
        },
    )

    def __init__(self, options, profile):
        super().__init__(options, profile)
        self.outline = G.chamfered_rect(0, 0, W, H, bl=7, tl=7, tr=14, br=14)
        cut = [G.stadium(97, 33, 18, 4.2, vertical=True)]
        if self.opt["thumb_notch"]:
            cut.append(G.circle(47.3, 0, 18, 96))
        self.cutouts = G.union(cut)
        x0 = 4.0
        x1 = x0 + CARD_W + self.card_clear
        top = 60.5
        self.pocket = box(x0, -1, x1, top)
        card_bottom = top - CARD_H - 0.3
        by = card_bottom - BUMP_D / 2 - 0.3
        self.bumps = [(23.3, by), (71.3, by)]
        self.pins = [(18, 62.6), (76.6, 62.6), (97, 20), (97, 46)]
        self.back_window = G.chamfered_rect(7.5, 11.5, 87.1, 57.0, 4, 4, 4, 4) if self.opt["back_window"] else None

    def face(self):
        return Face(
            outline=self.front_2d(),
            keepout=self.base_keepout(),
            regions={
                "title": (10, 31, 62, 49),
                "subtitle": (10, 19.5, 77, 28),
                "icon": (65, 30, 84, 50),
                "footer": (8, 5, 36, 15),
                "footer-right": (59, 5, 89, 15),
                "top": (24, 52, 72, 60),
                "full": (3, 3, 103, 63),
            },
            top=FRONT_T, floor=FRONT_FLOOR, part="front", edge_margin=2.5,
            aliases={"logo": "icon", "footer-left": "footer"},
        )

    def assembly(self):
        return "\n".join([
            "- Put a drop of superglue on each of the 4 pins and a thin line along the 4 mm left rim of the back, then press the front on, artwork facing out. The rim line holds the bottom-left corner, which has no pin.",
            "- Slide the card in through the open bottom edge until it clicks past the two bumps.",
            "- To take the card out, put your thumb in the notch and slide the card down and out.",
        ])
