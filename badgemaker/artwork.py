"""Artwork elements: everything that gets engraved into the badge face.

Each element in a badge's `artwork:` list becomes 2D geometry in face
coordinates (mm). Solid elements (text, image, shape) are placed first.
Decoration elements (spider-web, honeycomb, border, circuit, slashes) are
added afterwards and keep `clearance` mm away from the solid elements, so a
web never runs through a letter.
"""
import math
import os

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box

from . import geometry as G
from .config import ConfigError, ROOT
from .fonts import find_font

SOLID = ("text", "image", "shape")
DECOR = ("spider-web", "honeycomb", "border", "circuit", "slashes")
TYPES = SOLID + DECOR


# ---------- built-in shapes (drawn around the origin, any scale) -----------
def _star(points=5, inner=0.45):
    pts = []
    for i in range(points * 2):
        r = 1.0 if i % 2 == 0 else inner
        a = math.pi / 2 + i * math.pi / points
        pts.append((r * math.cos(a), r * math.sin(a)))
    return Polygon(pts)


def _heart():
    t = np.linspace(0, 2 * np.pi, 200)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return Polygon(np.c_[x, y]).buffer(0)


def _bolt():
    return Polygon([(2, 10), (-4, -1), (0, -1), (-2, -10), (5, 2), (1, 2), (4, 10)])


def _chevrons():
    one = LineString([(0, 6), (5, 0), (0, -6)]).buffer(1.3, cap_style=2, join_style=2)
    return G.union([one, affinity.translate(one, 4.5, 0)])


def _hexagon():
    return Polygon([(math.cos(a), math.sin(a)) for a in np.radians(np.arange(0, 360, 60))])


def _spider_mask():
    """Line-art spider mask (outline, eyes, web lines), about 14 x 17 units."""
    line = 0.7
    head = affinity.scale(Point(0, 0).buffer(1, 64), 7.0, 8.6)
    chin = Polygon([(-4.6, -5.4), (4.6, -5.4), (2.2, -8.4), (-2.2, -8.4)])
    head = G.union([head, chin]).buffer(0.6).buffer(-0.6)
    eye_l = Polygon([(-0.9, -1.4), (-1.3, 0.6), (-5.9, 3.7), (-6.1, 1.7), (-3.4, -1.3)]).buffer(0.25)
    eyes = G.union([eye_l, affinity.scale(eye_l, -1, 1, origin=(0, 0))])
    outline = head.boundary.buffer(line / 2)
    centre = LineString([(0, 8.6), (0, 0.5)]).buffer(0.36)
    bars = G.union([LineString([(-x, y), (0, y - 0.9), (x, y)]) for x, y in ((1.9, 6.2), (3.9, 4.4), (5.6, 3.0))]).buffer(0.34)
    face = G.union([centre, bars]).intersection(head.buffer(-0.4)).difference(eyes.buffer(0.75))
    return G.union([outline, eyes, face])


def _person():
    """Generic user / avatar icon: head and shoulders inside a ring."""
    ring = Point(0, 0).buffer(10, 96).difference(Point(0, 0).buffer(8.8, 96))
    head = Point(0, 2.6).buffer(3.4, 64)
    body = affinity.scale(Point(0, 0).buffer(1, 96), 6.2, 4.6).intersection(box(-7, -10, 7, 0))
    body = affinity.translate(body, 0, -2.2).intersection(Point(0, 0).buffer(8.8, 96))
    gap = Point(0, 2.6).buffer(4.5, 64)
    return G.union([ring, head, body.difference(gap)])


def _gear(teeth=10):
    base = Point(0, 0).buffer(7.2, 96)
    tooth = box(-1.5, 6.5, 1.5, 10)
    gear = G.union([base] + [affinity.rotate(tooth, i * 360.0 / teeth, origin=(0, 0)) for i in range(teeth)])
    return gear.buffer(0.3).buffer(-0.3).difference(Point(0, 0).buffer(3.2, 64))


def _globe():
    """Line-art globe: outline, equator, two parallels, two meridians."""
    w = 0.9
    c = Point(0, 0).buffer(10, 96)
    lines = [c.boundary,
             LineString([(-10, 0), (10, 0)]),
             LineString([(-10, 5), (10, 5)]), LineString([(-10, -5), (10, -5)]),
             LineString([(0, -10), (0, 10)]),
             affinity.scale(c, 0.45, 1).boundary]
    return G.union(lines).buffer(w / 2).intersection(c.buffer(w / 2))


def _chip():
    """Generic microchip icon: body with a notch and 4 x 4 pins."""
    body = G.rounded_rect(-6, -6, 6, 6, 1.0).difference(Point(-3.6, 3.6).buffer(1.0, 32))
    pins = []
    for t in (-3.6, -1.2, 1.2, 3.6):
        pins += [box(t - 0.7, 6.6, t + 0.7, 9.5), box(t - 0.7, -9.5, t + 0.7, -6.6),
                 box(6.6, t - 0.7, 9.5, t + 0.7), box(-9.5, t - 0.7, -6.6, t + 0.7)]
    return G.union([body] + pins)


def _code_symbol(cx, cy, s, w):
    """'</>' centred at (cx, cy), height s, line width w."""
    h = s / 2
    lt = LineString([(cx - 0.35 * s, cy + h), (cx - 0.75 * s, cy), (cx - 0.35 * s, cy - h)])
    gt = LineString([(cx + 0.35 * s, cy + h), (cx + 0.75 * s, cy), (cx + 0.35 * s, cy - h)])
    sl = LineString([(cx - 0.12 * s, cy - h * 1.05), (cx + 0.12 * s, cy + h * 1.05)])
    return G.union([lt, gt, sl]).buffer(w / 2, cap_style=1, join_style=1)


def _laptop():
    """Laptop with '</>' on the screen. Lines are 1.4 units wide on a 22-unit icon."""
    screen = G.rounded_rect(-9, 0, 9, 12, 1.2)
    ring = screen.difference(G.rounded_rect(-7.6, 1.4, 7.6, 10.6, 0.5))
    base = Polygon([(-11.5, -3.6), (11.5, -3.6), (10, -1.2), (-10, -1.2)])
    notch = box(-2.2, -2.4, 2.2, -1.2)
    return G.union([ring, base.difference(notch), _code_symbol(0, 6, 5.2, 1.3)])


def _computer():
    """Desktop monitor on a stand, '</>' on the screen."""
    screen = G.rounded_rect(-11, -1, 11, 13, 1.2)
    ring = screen.difference(G.rounded_rect(-9.6, 0.4, 9.6, 11.6, 0.5))
    neck = box(-1.6, -4.4, 1.6, -1)
    foot = G.rounded_rect(-6, -5.8, 6, -4.2, 0.6)
    return G.union([ring, neck, foot, _code_symbol(0, 6, 5.6, 1.3)])


SHAPES = {
    "star": _star,
    "heart": _heart,
    "bolt": _bolt,
    "chevrons": _chevrons,
    "hexagon": _hexagon,
    "person": _person,
    "gear": _gear,
    "globe": _globe,
    "chip": _chip,
    "laptop": _laptop,
    "computer": _computer,
    "spider-mask": _spider_mask,
}


# ---------- element builders ------------------------------------------------
def _box(el, face):
    if "box" in el:
        b = el["box"]
        if not (isinstance(b, (list, tuple)) and len(b) == 4):
            raise ConfigError("box must be [x0, y0, x1, y1] in mm")
        x0, y0, x1, y1 = map(float, b)
        if x1 <= x0 or y1 <= y0:
            raise ConfigError("box %s: x1 must be > x0 and y1 > y0" % (b,))
        return (x0, y0, x1, y1)
    region = el.get("region", "full")
    region = region if region in face.regions else face.aliases.get(region, region)
    if region not in face.regions:
        raise ConfigError("region %r does not exist on this holder. Regions: %s" % (
            region, ", ".join(face.regions)))
    return face.regions[region]


def _place(g, el, bx):
    align, valign = el.get("align", "center"), el.get("valign", "middle")
    if el.get("height"):
        h = float(el["height"])
        minx, miny, maxx, maxy = g.bounds
        k = h / (maxy - miny)
        if (maxx - minx) * k > bx[2] - bx[0]:
            k = (bx[2] - bx[0]) / (maxx - minx)
        g = affinity.scale(g, k, k, origin=(minx, miny))
        cx0, cy0, cx1, cy1 = g.bounds
        w, hh = cx1 - cx0, cy1 - cy0
        tx = {"left": bx[0], "right": bx[2] - w}.get(align, (bx[0] + bx[2] - w) / 2)
        ty = {"bottom": bx[1], "top": bx[3] - hh}.get(valign, (bx[1] + bx[3] - hh) / 2)
        return affinity.translate(g, tx - cx0, ty - cy0)
    return G.fit_into(g, bx, align, valign, stretch=bool(el.get("stretch")))


def build_text(el, face, base_dir, warnings):
    if not str(el.get("text", "")).strip():
        raise ConfigError("text element needs a non-empty 'text'")
    font, warn = find_font(el.get("font"))
    if warn:
        warnings.append(warn)
    g = G.text_block(el["text"], font, float(el.get("tracking", 0.0)),
                     float(el.get("line_spacing", 1.25)), el.get("align", "center"))
    if el.get("rotate"):
        g = affinity.rotate(g, float(el["rotate"]), origin="centroid")
    return _place(g, el, _box(el, face))


def _resolve(path, base_dir):
    for cand in (path, os.path.join(base_dir, path), os.path.join(ROOT, path)):
        if os.path.isfile(cand):
            return cand
    raise ConfigError("image file %r not found (looked next to the badge file and in the repo root)" % path)


def build_image(el, face, base_dir, warnings):
    if "file" not in el:
        raise ConfigError("image element needs 'file': an SVG, or a PNG/JPG with dark artwork on a light background")
    path = _resolve(el["file"], base_dir)
    if path.lower().endswith(".svg"):
        try:
            g = G.trace_svg(path, bool(el.get("invert_colors", False)))
        except ImportError:
            raise ConfigError("SVG logos need the svgelements package: pip install -r requirements.txt")
    else:
        g = G.trace_image(path, int(el.get("threshold", 128)), bool(el.get("invert_colors", False)))
    if g.is_empty:
        raise ConfigError("nothing found to trace in %s. Try invert_colors: true or another threshold" % el["file"])
    return _place(g, el, _box(el, face))


def build_shape(el, face, base_dir, warnings):
    name = el.get("shape")
    if name not in SHAPES:
        raise ConfigError("unknown shape %r. Shapes: %s" % (name, ", ".join(SHAPES)))
    g = SHAPES[name]()
    if el.get("outline"):
        bx = _box(el, face)
        g = G.fit_into(g, bx, el.get("align", "center"), el.get("valign", "middle"))
        w = float(el["outline"])
        return g.boundary.buffer(w / 2).intersection(g.buffer(w / 2))
    if el.get("rotate"):
        g = affinity.rotate(g, float(el["rotate"]), origin="centroid")
    return _place(g, el, _box(el, face))


def _web(hub, a0, a1, radii, n_rad, line, sag=0.12):
    hx, hy = hub
    angs = np.radians(np.linspace(a0, a1, n_rad))
    lines = [LineString([(hx, hy), (hx + radii[-1] * np.cos(a), hy + radii[-1] * np.sin(a))]) for a in angs]
    for r in radii[:-1]:
        for a, b in zip(angs[:-1], angs[1:]):
            pts = []
            for t in np.linspace(0, 1, 9):
                ang = a + (b - a) * t
                rr = r * (1 - sag * np.sin(np.pi * t))
                pts.append((hx + rr * np.cos(ang), hy + rr * np.sin(ang)))
            lines.append(LineString(pts))
    return G.union(lines).buffer(line / 2, cap_style=1)


def build_spider_web(el, face, base_dir, warnings):
    minx, miny, maxx, maxy = face.outline.bounds
    corner = el.get("corner", "top-left")
    corners = {
        "top-left": ((minx + 1.5, maxy - 1.5), -90, 0),
        "top-right": ((maxx - 1.5, maxy - 1.5), 180, 270),
        "bottom-left": ((minx + 1.5, miny + 1.5), 0, 90),
        "bottom-right": ((maxx - 1.5, miny + 1.5), 90, 180),
    }
    if "hub" in el:
        a0, a1 = el.get("angles", [0, 360])
        hub = tuple(el["hub"])
    elif corner in corners:
        hub, a0, a1 = corners[corner]
    else:
        raise ConfigError("spider-web corner must be one of %s (or give hub: [x, y])" % ", ".join(corners))
    size = float(el.get("size", 50))
    rings = int(el.get("rings", 7))
    radii = list(np.linspace(size / rings, size, rings))
    return _web(hub, a0, a1, radii, int(el.get("spokes", 8)), float(el.get("line", 0.7)))


def build_honeycomb(el, face, base_dir, warnings):
    x0, y0, x1, y1 = _box(el, face)
    f = float(el.get("cell", 4.0))
    wall = float(el.get("wall", 0.8))
    F = f + wall
    R = F / math.sqrt(3)
    hexes = []
    cols = int((x1 - x0) / (1.5 * R)) + 3
    rows = int((y1 - y0) / F) + 3
    for c in range(-1, cols):
        for r in range(-1, rows):
            cx = x0 + c * 1.5 * R
            cy = y0 + r * F + (F / 2 if c % 2 else 0)
            h = affinity.translate(affinity.scale(_hexagon(), R, R, origin=(0, 0)), cx, cy)
            hexes.append(h.buffer(-wall / 2, join_style=2))
    full = hexes[0].area
    g = G.union(hexes).intersection(box(x0, y0, x1, y1))
    return G.union([p for p in G.polys(g) if p.area > 0.35 * full])


def build_border(el, face, base_dir, warnings):
    inset = float(el.get("inset", 1.4))
    width = float(el.get("width", 0.8))
    ring = Polygon(face.outline.exterior).buffer(-inset - width / 2, join_style=2)
    return ring.boundary.buffer(width / 2, join_style=2)


def build_circuit(el, face, base_dir, warnings):
    pts = el.get("points")
    if not pts or len(pts) < 2:
        raise ConfigError("circuit needs points: [[x, y], [x, y], ...] (at least 2)")
    width = float(el.get("width", 0.8))
    pad = float(el.get("pad", 2.0))
    line = LineString([tuple(map(float, p)) for p in pts]).buffer(width / 2, cap_style=2, join_style=2)
    pads = [G.circle(*map(float, pts[0]), pad), G.circle(*map(float, pts[-1]), pad)]
    return G.union([line] + pads)


def build_slashes(el, face, base_dir, warnings):
    x0, y0, x1, y1 = _box(el, face)
    n = int(el.get("count", 3))
    width = float(el.get("width", 1.2))
    ang = math.radians(float(el.get("angle", 60)))
    h = y1 - y0
    run = h / math.tan(ang)
    step = max(width * 1.8, (x1 - x0 - run - width) / max(1, n - 1)) if n > 1 else 0
    bars = []
    for i in range(n):
        xs = x0 + width / 2 + i * step
        bars.append(LineString([(xs, y0), (xs + run, y1)]).buffer(width / 2, cap_style=2))
    return G.union(bars).intersection(box(x0, y0, x1, y1))


BUILDERS = {
    "text": build_text, "image": build_image, "shape": build_shape,
    "spider-web": build_spider_web, "honeycomb": build_honeycomb, "border": build_border,
    "circuit": build_circuit, "slashes": build_slashes,
}


def _banner(g, el):
    pad = float(el.get("pad", 1.5))
    x0, y0, x1, y1 = g.bounds
    return G.rounded_rect(x0 - pad, y0 - pad, x1 + pad, y1 + pad, float(el.get("radius", 1.0))).difference(g)


def label(el, i):
    t = el.get("type", "?")
    if t == "text":
        return "#%d text %r" % (i, str(el.get("text", ""))[:20])
    if t == "shape":
        return "#%d shape %s" % (i, el.get("shape"))
    if t == "image":
        return "#%d image %s" % (i, el.get("file"))
    return "#%d %s" % (i, t)


def compose(face, elements, base_dir, nozzle):
    """Returns (engrave_geometry, [(label, geometry)], warnings, thin_geometry)."""
    warnings = []
    ext = Polygon(face.outline.exterior)
    holes = G.union([Polygon(r) for r in face.outline.interiors])
    allowed = ext.buffer(-face.edge_margin).difference(face.keepout).difference(holes.buffer(1.0))
    border_zone = ext.buffer(-0.8).difference(face.keepout).difference(holes.buffer(1.0))

    placed, solid, clear = [], [], []
    for i, el in enumerate(elements, 1):
        if not isinstance(el, dict) or el.get("type") not in TYPES:
            raise ConfigError("artwork element %d needs type: one of %s" % (i, ", ".join(TYPES)))
        if el["type"] not in SOLID:
            continue
        try:
            src = el
            if el.get("invert"):
                # the banner, not the bare element, should fill the box
                pad = float(el.get("pad", 1.5))
                x0, y0, x1, y1 = _box(el, face)
                src = dict(el, box=[x0 + pad, y0 + pad, x1 - pad, y1 - pad])
            g = G.clean(BUILDERS[el["type"]](src, face, base_dir, warnings))
        except ConfigError as e:
            raise ConfigError("%s: %s" % (label(el, i), e))
        if el.get("invert"):
            g = _banner(g, el)
        placed.append((i, el, g))
        solid.append(g)
        clear.append(g.buffer(float(el.get("clearance", 1.5))))
    keep_clear = G.union(clear)

    for i, el in enumerate(elements, 1):
        if el["type"] in SOLID:
            continue
        try:
            g = G.clean(BUILDERS[el["type"]](el, face, base_dir, warnings))
        except ConfigError as e:
            raise ConfigError("%s: %s" % (label(el, i), e))
        zone = border_zone if el["type"] == "border" else allowed
        g = g.difference(keep_clear).intersection(zone)
        g = G.drop_small(g, float(el.get("min_fragment", 2.0)))
        placed.append((i, el, g))

    placed.sort(key=lambda t: t[0])
    out = []
    for i, el, g in placed:
        if g.is_empty:
            warnings.append("%s is empty (outside the printable area or fully covered)" % label(el, i))
            continue
        lost = g.difference(allowed).area
        if el["type"] in SOLID and lost > 0.03 * g.area:
            warnings.append("%s: %.0f %% is cut off (it overlaps a hole, the window or the edge). "
                            "Use a smaller box or another region." % (label(el, i), 100 * lost / g.area))
        out.append((label(el, i), g.intersection(border_zone if el["type"] == "border" else allowed)))

    engrave = G.clean(G.union([g for _, g in out]))
    min_w = 1.5 * nozzle
    flagged = []
    thin = G.thin_parts(engrave, min_w)
    if thin.area > 1.0:
        flagged.append(thin)
        warnings.append("%.1f mm² of engraved lines are narrower than %.2f mm (1.5 x nozzle) and may not print. "
                        "Make thin text/lines bigger or bolder." % (thin.area, min_w))
    raised = face.outline.difference(engrave)
    thin_r = G.thin_parts(raised, min_w).intersection(engrave.buffer(0.6))
    if thin_r.area > 1.0:
        flagged.append(thin_r)
        warnings.append("%.1f mm² of raised walls between engraved features are narrower than %.2f mm and may "
                        "break or vanish." % (thin_r.area, min_w))
    return engrave, out, warnings, G.union(flagged)
