"""Plate layout on the user's bed and STL / 3MF export.

All parts go on one plate when they fit. When they do not fit together,
each part gets its own plate (and its own 3MF) so every file opens centred
on the bed in any slicer.
"""
import os

import numpy as np
import trimesh

GAP = 6.0


def _rot_z90(mesh):
    m = mesh.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 0, 1]))
    return m


def _to_origin(mesh):
    m = mesh.copy()
    m.apply_translation(-m.bounds[0])
    return m


def _arrange(parts, bx, by, ux, uy):
    """One plate with all parts, or None. Bed coordinates, centred."""
    for rotate in (False, True):
        meshes = [_to_origin(_rot_z90(p.mesh) if rotate else p.mesh) for p in parts]
        ext = [mm.extents[:2] for mm in meshes]
        for mode in ("row", "column"):
            if mode == "row":
                w = sum(e[0] for e in ext) + GAP * (len(ext) - 1)
                h = max(e[1] for e in ext)
            else:
                w = max(e[0] for e in ext)
                h = sum(e[1] for e in ext) + GAP * (len(ext) - 1)
            if w <= ux + 1e-6 and h <= uy + 1e-6:
                x, y = (bx - w) / 2, (by - h) / 2
                placed = {}
                for p, mm, e in zip(parts, meshes, ext):
                    q = mm.copy()
                    if mode == "row":
                        q.apply_translation([x, y + (h - e[1]) / 2, 0])
                        x += e[0] + GAP
                    else:
                        q.apply_translation([x + (w - e[0]) / 2, y, 0])
                        y += e[1] + GAP
                    placed[p.name] = q
                arrangement = mode if len(parts) > 1 else "single part"
                return placed, arrangement + (", turned 90°" if rotate else "")
    return None, None


def layout(parts, profile):
    """Returns (plates, info). plates is a list of {part name: placed mesh}."""
    bx, by = profile["printer"]["bed"]
    m = profile["printer"]["bed_margin"]
    ux, uy = bx - 2 * m, by - 2 * m
    info = {"bed": [bx, by], "fits": False, "arrangement": None, "plates": 0, "problems": []}
    for p in parts:
        h = p.mesh.extents[2]
        if h > profile["printer"]["max_height"]:
            info["problems"].append("%s is %.1f mm tall, more than the printer's max height" % (p.name, h))
        w, d = sorted(p.mesh.extents[:2])
        if w > min(ux, uy) or d > max(ux, uy):
            info["problems"].append("%s (%.0f x %.0f mm) does not fit on the %d x %d mm bed even when turned"
                                    % (p.name, p.mesh.extents[0], p.mesh.extents[1], bx, by))

    placed, arrangement = _arrange(parts, bx, by, ux, uy)
    if placed:
        info.update(fits=True, arrangement=arrangement, plates=1)
        return [placed], info

    plates = []
    for p in parts:
        one, _ = _arrange([p], bx, by, ux, uy)
        if one is None:                      # too big even alone: keep it at the origin
            one = {p.name: _to_origin(p.mesh)}
        plates.append(one)
    fits_alone = not any("even when turned" in s for s in info["problems"])
    info.update(fits=False, plates=len(plates),
                arrangement="one plate per part" if fits_alone else None)
    if fits_alone:
        info["problems"].append("the parts do not fit on one %d x %d mm plate together, so each part has its own "
                                "plate file" % (bx, by))
    return plates, info


def _export_plate(placed, base, name, stl=True):
    files = {}
    if stl:
        files["stl"] = base + ".stl"
        trimesh.util.concatenate(list(placed.values())).export(files["stl"])
    scene = trimesh.Scene()
    for pname, mesh in placed.items():
        scene.add_geometry(mesh, node_name="%s_%s" % (name, pname), geom_name="%s_%s" % (name, pname))
    files["3mf"] = base + ".3mf"
    scene.export(files["3mf"])
    return files


def export_all(parts, plates, out_dir, name):
    files = {}
    for p in parts:
        path = os.path.join(out_dir, "%s_%s.stl" % (name, p.name))
        _to_origin(p.mesh).export(path)
        files[p.name + "_stl"] = path
    if len(plates) == 1:
        f = _export_plate(plates[0], os.path.join(out_dir, "%s_plate" % name), name)
        files["plate_stl"], files["plate_3mf"] = f["stl"], f["3mf"]
    else:
        for placed in plates:
            pname = next(iter(placed))
            f = _export_plate(placed, os.path.join(out_dir, "%s_plate-%s" % (name, pname)), name, stl=False)
            files["plate_%s_3mf" % pname] = f["3mf"]
    return files
