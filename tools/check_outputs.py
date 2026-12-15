#!/usr/bin/env python3
"""Checks built badges before you print or publish them.

  python tools/check_outputs.py                 check every folder in output/
  python tools/check_outputs.py output/my-badge

For every STL and 3MF it verifies what slicers rely on:
- each part is one closed, consistently wound volume with positive volume
  and no degenerate triangles (Cura, PrusaSlicer, OrcaSlicer, Bambu Studio
  and Creality Print all repair or reject meshes that are not)
- the part lies flat on z = 0 and fits the bed in TECHNOLOGY.md
- the 3MF opens, uses millimetres, and holds the same parts as the STLs
- horizontal slices contain no walls thinner than two extrusion lines
  (they would print as gaps or not at all)
Exit code 1 when something fails.
"""
import glob
import json
import os
import sys
import zipfile

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from badgemaker import geometry as G  # noqa: E402
from badgemaker.config import load_profile  # noqa: E402

problems = []


def fail(msg):
    problems.append(msg)
    print("  FAIL", msg)


def section_polys(mesh, z):
    """Horizontal cross-section at height z as shapely geometry (no rtree needed)."""
    from shapely.geometry import MultiLineString
    from shapely.ops import polygonize, unary_union
    segs = trimesh.intersections.mesh_plane(mesh, plane_normal=[0, 0, 1], plane_origin=[0, 0, z])
    if len(segs) == 0:
        return G.EMPTY
    lines = unary_union(MultiLineString([s[:, :2].round(6).tolist() for s in segs]))
    g = G.EMPTY
    from shapely.geometry import Polygon
    rings = [Polygon(p.exterior) for p in polygonize(lines)]
    for p in sorted(rings, key=lambda p: -p.area):   # nested closed rings: even-odd fill
        g = g.symmetric_difference(p)
    return g


def check_mesh(name, mesh, profile, engrave_floor=None):
    pr = profile["printer"]
    if not mesh.is_watertight:
        fail("%s: not watertight" % name)
    if not mesh.is_winding_consistent:
        fail("%s: inconsistent triangle winding" % name)
    if mesh.volume <= 0:
        fail("%s: negative volume (normals point inwards)" % name)
    bodies = mesh.split(only_watertight=False)
    if len(bodies) != 1:
        fail("%s: %d separate bodies (expected 1)" % (name, len(bodies)))
    deg = int((mesh.area_faces < 1e-9).sum())
    if deg:
        fail("%s: %d degenerate triangles" % (name, deg))
    if abs(mesh.bounds[0][2]) > 1e-3:
        fail("%s: lowest point is z = %.3f, not on the bed" % (name, mesh.bounds[0][2]))
    w, d = sorted(mesh.extents[:2])
    ux, uy = sorted([pr["bed"][0] - 2 * pr["bed_margin"], pr["bed"][1] - 2 * pr["bed_margin"]])
    if w > ux or d > uy:
        fail("%s: %.0f x %.0f mm does not fit the bed" % (name, mesh.extents[0], mesh.extents[1]))
    # bottom face area: enough contact with the bed
    bottom = mesh.area_faces[(mesh.face_normals[:, 2] < -0.99) & (mesh.triangles_center[:, 2] < 1e-3)].sum()
    if bottom < 0.3 * mesh.extents[0] * mesh.extents[1] * 0.5:
        fail("%s: only %.0f mm² touches the bed" % (name, bottom))
    # thin walls in horizontal slices (structure only, not the engraving which build.py reports)
    min_wall = 2 * pr["nozzle"] * 0.95
    lh = profile["print"]["layer_height"]
    zs = np.arange(lh / 2, mesh.bounds[1][2], lh)
    worst = (0.0, None)
    for z in zs:
        if engrave_floor is not None and z > engrave_floor:
            continue
        thin = G.thin_parts(section_polys(mesh, z), min_wall)
        if thin.area > worst[0]:
            worst = (thin.area, z)
    if worst[0] > 1.0:
        fail("%s: %.1f mm² of walls thinner than %.2f mm at z = %.2f" % (name, worst[0], min_wall, worst[1]))
    return {"volume_cm3": round(mesh.volume / 1000, 2), "faces": len(mesh.faces), "bodies": len(bodies),
            "bed_contact_mm2": round(bottom)}


def check_3mf(path, profile):
    """Package structure, units, watertight objects, all of it on the bed."""
    base = os.path.basename(path)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        for need in ("[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model"):
            if need not in names:
                fail("%s: missing %s" % (base, need))
        model = z.read("3D/3dmodel.model").decode("utf-8")
        if 'unit="millimeter"' not in model:
            fail("%s: unit is not millimetre" % base)
    scene = trimesh.load(path)
    if isinstance(scene, trimesh.Scene):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            geoms = list(scene.dump())          # meshes with their placement applied
    else:
        geoms = [scene]
    bx, by = profile["printer"]["bed"]
    lo = np.min([g.bounds[0] for g in geoms], axis=0)
    hi = np.max([g.bounds[1] for g in geoms], axis=0)
    fits_alone = all(max(g.extents[:2]) <= max(bx, by) and min(g.extents[:2]) <= min(bx, by) for g in geoms)
    if fits_alone and (lo[0] < -1e-3 or lo[1] < -1e-3 or hi[0] > bx + 1e-3 or hi[1] > by + 1e-3):
        fail("%s: objects lie outside the %d x %d mm bed (%s .. %s)" % (base, bx, by, lo[:2].round(1), hi[:2].round(1)))
    if abs(lo[2]) > 1e-3:
        fail("%s: objects do not sit on z = 0" % base)
    for g in geoms:
        if not g.is_watertight:
            fail("%s: object not watertight after loading" % base)
    return geoms


def check_folder(folder, profile):
    name = os.path.basename(folder.rstrip("/\\"))
    report_path = os.path.join(folder, "build.json")
    if not os.path.exists(report_path):
        print("%s: no build.json, skipped" % name)
        return
    report = json.load(open(report_path, encoding="utf-8"))
    print("%s (%s)" % (name, report["holder"]))
    floor = report.get("colour_change", {}).get("boundary")
    part_meshes = []
    for path in sorted(glob.glob(os.path.join(folder, "*.stl"))):
        if "_plate" in os.path.basename(path):
            continue
        mesh = trimesh.load(path)
        part = os.path.basename(path)
        is_face = part.endswith(("_front.stl", "_holder.stl"))
        before = len(problems)
        info = check_mesh(part, mesh, profile, engrave_floor=floor if is_face else None)
        part_meshes.append(mesh)
        if len(problems) == before:
            print("  ok  %-40s %s" % (part, {k: float(v) if hasattr(v, "item") else v for k, v in info.items()}))
    plates = sorted(glob.glob(os.path.join(folder, "*_plate*.3mf")))
    if not plates:
        fail("%s: no plate 3MF" % name)
    geoms = []
    for path in plates:
        geoms += check_3mf(path, profile)
    vols = sorted(round(g.volume, 0) for g in geoms)
    ref = sorted(round(m.volume, 0) for m in part_meshes)
    if vols != ref:
        fail("%s: 3MF object volumes %s differ from the STLs %s" % (name, vols, ref))
    elif plates:
        print("  ok  %s" % ", ".join(os.path.basename(p) for p in plates))


def main(argv):
    profile = load_profile()
    folders = argv or sorted(d for d in glob.glob(os.path.join(ROOT, "output", "*")) if os.path.isdir(d))
    if not folders:
        print("nothing to check: build a badge first")
        return 1
    for f in folders:
        check_folder(f, profile)
    print()
    print("%d problem(s)" % len(problems) if problems else "all checks passed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
