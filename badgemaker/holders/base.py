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

    def face(self):
        raise NotImplementedError

    def parts(self, engrave, floor):
        """Returns [Part] in print orientation (z = 0 on the bed), the face part
        with `engrave` (2D geometry) cut down to `floor` (face.floor snapped to the layer grid)."""
        raise NotImplementedError

    def assembly(self):
        """Markdown bullet list: how the printed parts go together."""
        raise NotImplementedError
