"""preview.png: front in the chosen colours, a shaded 3D view, the other
part(s) coloured by height, and the plate on the user's bed."""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.patches import PathPatch, Rectangle  # noqa: E402
from matplotlib.path import Path  # noqa: E402

from . import geometry as G  # noqa: E402

CARD = "#d9e4ec"


def draw(ax, g, **kw):
    for p in G.polys(g):
        verts, codes = [], []
        for ring in [p.exterior] + list(p.interiors):
            c = np.asarray(ring.coords)
            verts += list(c)
            codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), **kw))


def _mm_axes(ax, bounds, pad=3):
    x0, y0, x1, y1 = bounds
    ax.set_xlim(x0 - pad, x1 + pad)
    ax.set_ylim(y0 - pad, y1 + pad)
    ax.set_aspect("equal")
    ax.grid(True, color="#bbbbbb", lw=0.4, alpha=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=7)


def face_panel(ax, face, engrave, thin, colors, regions=False):
    draw(ax, face.outline, fc=colors["top"], ec="k", lw=0.8)
    if face.card_view is not None and not face.card_view.is_empty:
        draw(ax, face.card_view, fc=CARD, ec="#7a8a99", lw=0.6, ls="--")
        c = face.card_view.centroid
        ax.text(c.x, c.y, "card shows here", ha="center", va="center", fontsize=8, color="#5a6a79")
    draw(ax, engrave, fc=colors["floor"], ec="none")
    if not thin.is_empty:
        for p in G.polys(thin):
            c = p.centroid
            ax.add_patch(plt.Circle((c.x, c.y), 1.6, fill=False, ec="#ff00ff", lw=1.2))
    if regions:
        for name, (x0, y0, x1, y1) in face.regions.items():
            if name == "full":
                continue
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="#00a0ff", lw=0.8, ls="--"))
            ax.text(x0 + 0.5, y1 - 0.5, name, fontsize=6, color="#0070c0", va="top")
    _mm_axes(ax, face.outline.bounds)
    ax.set_title("Front as printed (mm). Floor colour = engraved%s" % (
        ", magenta circles = too thin to print" if not thin.is_empty else ""), fontsize=9)


def _shade(normals, base_rgb):
    light = np.array([-0.4, -0.5, 0.75])
    light /= np.linalg.norm(light)
    k = np.clip(normals @ light, 0, 1) * 0.65 + 0.35
    return np.clip(base_rgb * k[:, None], 0, 1)


def _rotation(elev, azim):
    a, e = np.radians(azim), np.radians(elev)
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, np.sin(e), np.cos(e)], [0, -np.cos(e), np.sin(e)]])
    return rx @ rz


def rasterize(mesh, face_rgb, elev=35, azim=-25, width=900, z_scale=2.0, bg=(1, 1, 1)):
    """Tiny orthographic z-buffer renderer (matplotlib's 3D sorts polygons by
    centroid, which garbles thin engraving walls)."""
    v = mesh.vertices * np.array([1, 1, z_scale])
    r = _rotation(elev, azim)
    p = v @ r.T                                    # x right, y up, z towards viewer
    n = (mesh.face_normals * np.array([1, 1, 1 / z_scale]))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    n = n @ r.T
    light = np.array([-0.35, 0.55, 0.76])
    light /= np.linalg.norm(light)
    k = np.clip(n @ light, 0, 1) * 0.6 + 0.4
    cols = np.clip(face_rgb * k[:, None], 0, 1)
    lo, hi = p[:, :2].min(0), p[:, :2].max(0)
    s = (width - 20) / (hi[0] - lo[0])
    h = int((hi[1] - lo[1]) * s) + 20
    xy = (p[:, :2] - lo) * s + 10
    xy[:, 1] = h - xy[:, 1]
    img = np.empty((h, width, 3))
    img[:] = bg
    zb = np.full((h, width), -np.inf)
    for fi, (i0, i1, i2) in enumerate(mesh.faces):
        if n[fi, 2] <= 0:
            continue
        x0, y0 = xy[i0]
        x1, y1 = xy[i1]
        x2, y2 = xy[i2]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        bx0, bx1 = int(max(0, np.floor(min(x0, x1, x2)))), int(min(width - 1, np.ceil(max(x0, x1, x2))))
        by0, by1 = int(max(0, np.floor(min(y0, y1, y2)))), int(min(h - 1, np.ceil(max(y0, y1, y2))))
        if bx1 < bx0 or by1 < by0:
            continue
        gx, gy = np.meshgrid(np.arange(bx0, bx1 + 1) + 0.5, np.arange(by0, by1 + 1) + 0.5)
        w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
        w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        z = w0 * p[i0, 2] + w1 * p[i1, 2] + w2 * p[i2, 2]
        sub = zb[by0:by1 + 1, bx0:bx1 + 1]
        upd = inside & (z > sub)
        sub[upd] = z[upd]
        img[by0:by1 + 1, bx0:bx1 + 1][upd] = cols[fi]
    return img


def _face_colours(mesh, face, colors):
    zmax = mesh.triangles[:, :, 2].max(axis=1)
    is_floor = zmax <= face.floor + 1e-3
    return np.where(is_floor[:, None], np.array(to_rgb(colors["floor"])), np.array(to_rgb(colors["top"])))


def save_render(path, mesh, face, colors, width=1100):
    """render.png: just the 3D view of the face part, for READMEs and galleries."""
    from PIL import Image
    img = rasterize(mesh, _face_colours(mesh, face, colors), elev=58, azim=-20, width=width, z_scale=1.0)
    Image.fromarray((img * 255).astype(np.uint8)).save(path)


def view3d_panel(ax, mesh, face, colors):
    ax.imshow(rasterize(mesh, _face_colours(mesh, face, colors), elev=52, azim=-22, z_scale=1.5))
    ax.set_axis_off()
    ax.set_title("3D view of the %s (height x1.5)" % face.part, fontsize=9)


def height_panel(ax, mesh, title):
    tri = mesh.triangles
    up = mesh.face_normals[:, 2] > 0.5
    t = tri[up]
    z = t[:, :, 2].mean(axis=1)
    order = np.argsort(z)
    cmap = plt.get_cmap("viridis")
    zr = (z - z.min()) / max(1e-6, np.ptp(z))
    coll = PolyCollection(t[order][:, :, :2], facecolors=cmap(zr[order]), edgecolors="face", linewidths=0.3)
    ax.add_collection(coll)
    lo, hi = mesh.bounds
    _mm_axes(ax, (lo[0], lo[1], hi[0], hi[1]))
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(z.min(), z.max()))
    cb = plt.colorbar(sm, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label("height mm", fontsize=7)
    cb.ax.tick_params(labelsize=6)
    ax.set_title(title, fontsize=9)


def bed_panel(ax, placed, info, printer_name):
    bx, by = info["bed"]
    ax.add_patch(Rectangle((0, 0), bx, by, fc="#f4f4f4", ec="#444444", lw=1.0))
    colors = ["#4c72b0", "#dd8452", "#55a868", "#c44e52"]
    for i, (name, mesh) in enumerate(placed.items()):
        try:
            from trimesh.path.polygons import projected
            fp = projected(mesh, normal=[0, 0, 1])
        except Exception:
            fp = None
        if fp is None or fp.is_empty:
            lo, hi = mesh.bounds
            ax.add_patch(Rectangle(lo[:2], *(hi - lo)[:2], fc=colors[i % 4], alpha=0.7))
        else:
            draw(ax, fp, fc=colors[i % 4], ec="k", lw=0.5, alpha=0.8)
        c = mesh.bounds.mean(axis=0)
        ax.text(c[0], c[1], name, ha="center", va="center", fontsize=8, color="white", weight="bold")
    _mm_axes(ax, (0, 0, bx, by), pad=5)
    ok = "fits" if info["fits"] else ("plate 1 of %d" % info["plates"] if info["arrangement"] else "DOES NOT FIT")
    ax.set_title("%s bed %d x %d mm: %s" % (printer_name, bx, by, ok), fontsize=9,
                 color="k" if info["arrangement"] else "#c00000")


def render(path, spec, holder, face, engrave, thin, parts, plates, info, profile, summary_lines,
           regions=False, fast=False):
    fig = plt.figure(figsize=(14, 9.5))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], height_ratios=[1, 1], hspace=0.28, wspace=0.12)
    face_panel(fig.add_subplot(gs[0, 0]), face, engrave, thin, spec["colors"], regions)
    face_mesh = next(p.mesh for p in parts if p.name == face.part)
    if fast:
        ax = fig.add_subplot(gs[0, 1])
        ax.axis("off")
        ax.text(0.5, 0.5, "3D view skipped (--fast)", ha="center", va="center")
    else:
        view3d_panel(fig.add_subplot(gs[0, 1]), face_mesh, face, spec["colors"])
    others = [p for p in parts if p.name != face.part]
    hp = others[0] if others else parts[0]
    height_panel(fig.add_subplot(gs[1, 0]), hp.mesh, "%s, top view coloured by height" % hp.name)
    bed_panel(fig.add_subplot(gs[1, 1]), plates[0], info, profile["printer"]["name"])
    fig.suptitle("%s  |  holder: %s" % (spec["name"], holder.info.title), fontsize=12, weight="bold")
    fig.text(0.01, 0.005, "\n".join(summary_lines), fontsize=8, family="monospace", va="bottom")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
