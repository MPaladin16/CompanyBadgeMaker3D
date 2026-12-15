"""Interface every holder design implements.

A holder owns the mechanical design (outline, card pocket, pins, lanyard
slot). The artwork code only ever sees the `Face`: the 2D top surface of the
part that carries the engraving, in millimetres, face up, origin at the
bottom-left corner.
"""
from dataclasses import dataclass, field

from shapely.geometry import Polygon

from ..config import ConfigError

CARD_W, CARD_H, CARD_T = 85.6, 53.98, 0.76   # ISO/IEC 7810 ID-1 (CR80)


@dataclass
class Face:
    outline: Polygon            # top face incl. through-holes as interiors
    keepout: object             # geometry where artwork may not go
    regions: dict               # name -> (x0, y0, x1, y1) layout boxes
    top: float                  # z of the top face
    floor: float                # z the engraving is cut down to (= colour change)
    part: str                   # name of the part that carries the face
    edge_margin: float = 2.0    # artwork stays this far inside the outline
    card_view: object = None    # where the card shows through (preview only)
    aliases: dict = field(default_factory=dict)  # standard region name -> region on this holder


@dataclass
class Part:
    name: str
    mesh: object
    note: str = ""


@dataclass
class HolderInfo:
    key: str
    title: str
    summary: str
    parts: str
    inspired_by: list = field(default_factory=list)
    options: dict = field(default_factory=dict)   # option -> (default, help)


class Holder:
    info = None

    def __init__(self, options, profile):
        unknown = set(options or {}) - set(self.info.options)
        if unknown:
            raise ConfigError("unknown holder_options for %s: %s (valid: %s)" % (
                self.info.key, ", ".join(sorted(unknown)), ", ".join(self.info.options) or "none"))
        self.opt = {k: v[0] for k, v in self.info.options.items()}
        self.opt.update(options or {})
        self.profile = profile
        self.pin_clear = profile["fit"]["pin_clearance"]
        self.card_clear = profile["fit"]["card_clearance"]

    # --- layer grid -------------------------------------------------------
    # Slicers print a feature up to the layer boundary nearest its top, so a
    # 0.45 mm bump on 0.2 mm layers can come out 0.4 or 0.6 mm. The card fit
    # depends on differences of ~0.1 mm, so fit heights are put on the grid.
    def layer(self):
        lh = float(self.profile["print"]["layer_height"])
        fl = float(self.profile["print"].get("first_layer_height") or lh)
        return lh, fl

    def on_grid(self, z):
        """Nearest layer boundary to z (at least the first layer)."""
        lh, fl = self.layer()
        return round(fl + max(0, round((z - fl) / lh)) * lh, 4)

    def layers_up(self, h):
        """Smallest whole number of layers that is at least h tall."""
        import math
        lh, _ = self.layer()
        return round(max(1, math.ceil(h / lh - 1e-6)) * lh, 4)

    def card_fit(self):
        """(slot height, bump height), both whole layers.
        fit.slot_play: room above the card in the slot (default 0.2 mm).
        fit.card_grip: how far the card must flex to pass a bump (default 0.1 mm);
        raise it if the card slides out, lower it if it is hard to push in."""
        fit = self.profile["fit"]
        slot = self.layers_up(CARD_T + float(fit.get("slot_play", 0.2)))
        bump = self.layers_up(slot - (CARD_T - float(fit.get("card_grip", 0.1))))
        return slot, bump

    def face(self):
        raise NotImplementedError

    def parts(self, engrave, floor):
        """Returns [Part] in print orientation (z = 0 on the bed), the face part
        with `engrave` (2D geometry) cut down to `floor` (face.floor snapped to the layer grid)."""
        raise NotImplementedError

    def assembly(self):
        """Markdown bullet list: how the printed parts go together."""
        raise NotImplementedError
