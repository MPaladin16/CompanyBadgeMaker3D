"""2D (shapely) and 3D (trimesh + manifold) helpers shared by holders and artwork."""
import numpy as np
import trimesh
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath, text_to_path
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

EMPTY = Polygon()


# ---------- 2D -------------------------------------------------------------
def polys(g):
    """Flattens any shapely geometry into a list of non-empty Polygons."""
    if g is None or g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    out = []
    for x in getattr(g, "geoms", []):
        out += polys(x)
    return out


def union(items):
    items = [g for g in items if g is not None and not g.is_empty]
    return unary_union(items) if items else EMPTY


def clean(g, min_area=1e-3):
    return union([p for p in polys(g.buffer(0)) if p.area > min_area])


def drop_small(g, min_area):
    return union([p for p in polys(g) if p.area >= min_area])


def rounded_rect(x0, y0, x1, y1, r):
    r = max(0.0, min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3))
    if r <= 0:
        return box(x0, y0, x1, y1)
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, 16)


def chamfered_rect(x0, y0, x1, y1, bl=0, tl=0, tr=0, br=0):
    pts = []
    pts += [(x0, y0 + bl), (x0 + bl, y0)] if bl else [(x0, y0)]
    pts += [(x1 - br, y0), (x1, y0 + br)] if br else [(x1, y0)]
    pts += [(x1, y1 - tr), (x1 - tr, y1)] if tr else [(x1, y1)]
    pts += [(x0 + tl, y1), (x0, y1 - tl)] if tl else [(x0, y1)]
    return Polygon(pts)


def stadium(cx, cy, length, width, vertical=False):
    h = max(0.0, (length - width) / 2)
    seg = [(cx, cy - h), (cx, cy + h)] if vertical else [(cx - h, cy), (cx + h, cy)]
    if h == 0:
        return Point(cx, cy).buffer(width / 2, 32)
    return LineString(seg).buffer(width / 2, 32)


def circle(cx, cy, d, res=48):
    return Point(cx, cy).buffer(d / 2, res)


def fit_into(g, bx, align="center", valign="middle", stretch=False):
    """Scales g uniformly to the largest size that fits in box (x0,y0,x1,y1)."""
    if g.is_empty:
        return g
    x0, y0, x1, y1 = bx
    minx, miny, maxx, maxy = g.bounds
    w, h = maxx - minx, maxy - miny
    if stretch:
        kx, ky = (x1 - x0) / w, (y1 - y0) / h
    else:
        kx = ky = min((x1 - x0) / w if w else 1e9, (y1 - y0) / h if h else 1e9)
    g = affinity.scale(g, kx, ky, origin=(minx, miny))
    minx, miny, maxx, maxy = g.bounds
    w, h = maxx - minx, maxy - miny
    tx = {"left": x0, "right": x1 - w}.get(align, x0 + (x1 - x0 - w) / 2)
    ty = {"bottom": y0, "top": y1 - h}.get(valign, y0 + (y1 - y0 - h) / 2)
    return affinity.translate(g, tx - minx, ty - miny)


def _signed_area(r):
    x, y = r[:, 0], r[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def path_to_geom(path):
    """matplotlib Path -> shapely. Uses contour winding to tell outlines from
    holes, so overlapping contours in variable fonts do not cancel out."""
    rings = [np.asarray(p) for p in path.to_polygons() if len(p) > 2]
    rings = [r for r in rings if abs(_signed_area(r)) > 1e-6]
    if not rings:
        return EMPTY
    sign = np.sign(_signed_area(max(rings, key=lambda r: abs(_signed_area(r)))))
    outers = [Polygon(r).buffer(0) for r in rings if np.sign(_signed_area(r)) == sign]
    holes = [Polygon(r).buffer(0) for r in rings if np.sign(_signed_area(r)) != sign]
    g = union(outers)
    return g.difference(union(holes)) if holes else g


def text_line(s, font_path, tracking=0.0, size=10.0):
    """One line of text at font size `size`, glyph by glyph so tracking
    (extra letter spacing, as a fraction of the font size) can be applied."""
    fp = FontProperties(fname=font_path)
    parts = []
    for i, ch in enumerate(s):
        if ch.isspace():
            continue
        x = text_to_path.get_text_width_height_descent(s[:i], fp, ismath=False)[0] * size / fp.get_size_in_points() if i else 0.0
        x += i * tracking * size
        parts.append(path_to_geom(TextPath((x, 0), ch, size=size, prop=fp)))
    return union(parts)


def text_block(text, font_path, tracking=0.0, line_spacing=1.25, align="center", size=10.0):
    """Multi-line text ('\\n' separated). Lines share one font size."""
    lines = [ln for ln in str(text).split("\n")]
    geoms = [text_line(ln, font_path, tracking, size) for ln in lines]
    out, y = [], 0.0
    widths = [g.bounds[2] - g.bounds[0] if not g.is_empty else 0 for g in geoms]
    wmax = max(widths) if widths else 0
    for g, w in zip(geoms, widths):
        if not g.is_empty:
            minx = g.bounds[0]
            dx = {"left": 0, "right": wmax - w}.get(align, (wmax - w) / 2) - minx
            out.append(affinity.translate(g, dx, y))
        y -= size * line_spacing
    return union(out)


def trace_image(path, threshold=128, invert=False, resolution=700):
    """Traces dark-on-light artwork (PNG/JPG) into polygons (unit-less)."""
    import contourpy
    from PIL import Image

    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    im = im.convert("L")
    w, h = im.size
    scale = resolution / max(w, h)
    im = im.resize((max(2, int(w * scale)), max(2, int(h * scale))))
    a = np.array(im, float)
    if invert:
        a = 255 - a
    a = np.pad(a, 2, constant_values=255)
    gen = contourpy.contour_generator(z=-a[::-1], line_type=contourpy.LineType.Separate)
    ps = [Polygon(l).buffer(0) for l in gen.lines(-threshold) if len(l) > 3]
    g = EMPTY
    for p in sorted(ps, key=lambda p: -p.area):
        g = g.symmetric_difference(p)
    return clean(g)


def trace_svg(path, invert=False):
    """Vector logo (SVG) -> polygons (unit-less, y up). Dark fills and strokes
    become artwork; light (white) fills drawn on top cut it away again, like
    the knock-outs most logos use. Respects transforms and fill-rule."""
    from svgelements import SVG, Path, Shape

    svg = SVG.parse(path, reify=True)
    shapes = [e for e in svg.elements() if isinstance(e, Shape)]
    if not shapes:
        return EMPTY
    xs = []
    for e in shapes:
        b = e.bbox()
        if b:
            xs += [b[0], b[1], b[2], b[3]]
    span = (max(xs) - min(xs)) if xs else 100.0
    step = max(span / 1500.0, 1e-4)

    def dark(color):
        if color is None or color.value is None or color.alpha == 0:
            return None
        lum = (0.299 * color.red + 0.587 * color.green + 0.114 * color.blue) / 255.0
        return (lum < 0.6) != bool(invert)

    def rings_of(shape):
        out = []
        p = abs(Path(shape))                # abs() bakes the element's transform into the points
        for sub in p.as_subpaths():
            sp = Path(sub)
            try:
                n = max(12, int(sp.length(error=1e-3) / step))
            except Exception:
                n = 64
            pts = sp.npoint(np.linspace(0, 1, n))
            pts = np.asarray([q for q in pts if q[0] is not None and np.isfinite(q).all()], float)
            if len(pts) >= 2:
                out.append(pts)
        return out

    g = EMPTY
    for e in shapes:
        if e.values.get("visibility") in ("hidden", "collapse") or e.values.get("display") == "none":
            continue
        rings = rings_of(e)
        fill_dark = dark(e.fill)
        if fill_dark is not None:
            closed = [r for r in rings if len(r) >= 3 and abs(_signed_area(r)) > 1e-9]
            if closed:
                if str(e.values.get("fill-rule", "nonzero")).lower() == "evenodd":
                    area = EMPTY
                    for r in sorted(closed, key=lambda r: -abs(_signed_area(r))):
                        area = area.symmetric_difference(Polygon(r).buffer(0))
                else:                       # nonzero: rings wound like the largest one are solid
                    sign = np.sign(_signed_area(max(closed, key=lambda r: abs(_signed_area(r)))))
                    solid = union([Polygon(r).buffer(0) for r in closed if np.sign(_signed_area(r)) == sign])
                    holes = union([Polygon(r).buffer(0) for r in closed if np.sign(_signed_area(r)) != sign])
                    area = solid.difference(holes)
                g = g.union(area) if fill_dark else g.difference(area)
        stroke_dark = dark(e.stroke)
        width = float(e.stroke_width or 0) if e.stroke is not None else 0.0
        if stroke_dark is not None and width > 0:
            line = union([LineString(r).buffer(width / 2) for r in rings])
            g = g.union(line) if stroke_dark else g.difference(line)
    return clean(affinity.scale(g, 1, -1, origin=(0, 0)))     # SVG y points down


def thin_parts(g, width):
    """Parts of g narrower than `width` (what an opening by width/2 removes)."""
    if g.is_empty:
        return EMPTY
    r = width / 2
    # erode by r, grow back by 2r: sharp corners of thick shapes are covered
    # again, strokes thinner than `width` vanish in the erosion and stay out.
    rest = g.difference(g.buffer(-r).buffer(2 * r))
    return union([p for p in polys(rest) if p.area > 0.15])


# ---------- 3D -------------------------------------------------------------
def extrude(g, z0, z1, min_area=0.01):
    """Extrudes 2D geometry between z0 and z1 with manifold3d, which always
    returns a closed volume (glyph outlines that touch themselves or nearly
    overlap break trimesh's own extrusion)."""
    import manifold3d as m3
    from shapely.geometry.polygon import orient

    contours = []
    for p in polys(g.buffer(0)):
        if p.area < min_area:
            continue
        p = orient(p, 1.0)                  # outer CCW, holes CW (positive fill rule)
        contours.append(np.asarray(p.exterior.coords)[:-1])
        contours += [np.asarray(r.coords)[:-1] for r in p.interiors]
    if not contours:
        return None
    solid = m3.Manifold.extrude(m3.CrossSection(contours), z1 - z0).translate((0.0, 0.0, z0))
    return _from_manifold(solid)


# Booleans run directly in manifold3d. Its meshes are always closed and
# consistently wound, which is what every slicer needs.
def _to_manifold(mesh):
    import manifold3d as m3
    m = m3.Manifold(m3.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                            tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))
    if m.status() != m3.Error.NoError:
        mesh = mesh.copy()
        mesh.merge_vertices()
        trimesh.repair.fix_normals(mesh)
        m = m3.Manifold(m3.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                                tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))
        if m.status() != m3.Error.NoError:
            raise RuntimeError("mesh is not a closed volume (%s)" % m.status())
    return m


def _from_manifold(m):
    mesh = m.to_mesh()
    if len(mesh.tri_verts) == 0:
        return None
    return trimesh.Trimesh(np.asarray(mesh.vert_properties, dtype=np.float64)[:, :3],
                           np.asarray(mesh.tri_verts, dtype=np.int64), process=False)


def boolean_union(meshes):
    meshes = [m for m in meshes if m is not None]
    if len(meshes) == 1:
        return meshes[0]
    import manifold3d as m3
    return _from_manifold(m3.Manifold.batch_boolean([_to_manifold(m) for m in meshes], m3.OpType.Add))


def boolean_difference(a, cutters):
    cutters = [c for c in cutters if c is not None]
    if not cutters:
        return a
    import manifold3d as m3
    cut = m3.Manifold.batch_boolean([_to_manifold(c) for c in cutters], m3.OpType.Add)
    return _from_manifold(_to_manifold(a) - cut)


def cylinder(cx, cy, d, z0, z1, sections=40):
    return trimesh.creation.cylinder(radius=d / 2, height=z1 - z0, sections=sections).apply_translation(
        [cx, cy, (z0 + z1) / 2])


def pin(cx, cy, d, z0, h, lead=0.3):
    """Pin with a stepped lead-in at the top so it finds its hole easily."""
    body = cylinder(cx, cy, d, z0, z0 + h - lead)
    tip = cylinder(cx, cy, d - 2 * lead * 0.7, z0 + h - lead - 0.01, z0 + h)
    return boolean_union([body, tip])


def loft_hull(poly_a, z_a, poly_b, z_b):
    """Convex hull between two convex polygons at two heights."""
    pa = np.array(poly_a.exterior.coords)[:-1]
    pb = np.array(poly_b.exterior.coords)[:-1]
    pts = np.vstack([np.c_[pa, np.full(len(pa), z_a)], np.c_[pb, np.full(len(pb), z_b)]])
    return trimesh.convex.convex_hull(pts)
