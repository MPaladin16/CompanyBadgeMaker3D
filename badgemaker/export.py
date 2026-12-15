"""Plate layout on the user's bed and STL / 3MF export."""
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


def layout(parts, profile):
    """Places all parts on one plate, centred on the bed (bed coordinates,
    origin at the front-left corner). Tries side by side, stacked, and both
    with the parts turned 90 degrees.

    Returns (placed_meshes {name: mesh}, info dict)."""
    bx, by = profile["printer"]["bed"]
    m = profile["printer"]["bed_margin"]
    ux, uy = bx - 2 * m, by - 2 * m
    info = {"bed": [bx, by], "fits": False, "arrangement": None, "problems": []}
    for p in parts:
        h = p.mesh.extents[2]
        if h > profile["printer"]["max_height"]:
            info["problems"].append("%s is %.1f mm tall, more than the printer's max height" % (p.name, h))
        w, d = sorted(p.mesh.extents[:2])
        if w > min(ux, uy) or d > max(ux, uy):
            info["problems"].append("%s (%.0f x %.0f mm) does not fit on the %d x %d mm bed even when turned"
                                    % (p.name, p.mesh.extents[0], p.mesh.extents[1], bx, by))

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
                info.update(fits=True, arrangement="%s%s" % (mode, ", turned 90°" if rotate else ""),
                            size=[round(w, 1), round(h, 1)])
                return placed, info
    # does not fit together: lay out side by side anyway, user prints part by part
    placed, x = {}, 0.0
    for p in parts:
        q = _to_origin(p.mesh)
        q.apply_translation([x, 0, 0])
        x += q.extents[0] + GAP
        placed[p.name] = q
    info["problems"].append("the parts do not fit on one %d x %d mm plate; print the per-part STL files one at a time"
                            % (bx, by))
    return placed, info


def export_all(parts, placed, out_dir, name):
    import os
    files = {}
    for p in parts:
        path = os.path.join(out_dir, "%s_%s.stl" % (name, p.name))
        _to_origin(p.mesh).export(path)
        files[p.name + "_stl"] = path
    plate = trimesh.util.concatenate(list(placed.values()))
    files["plate_stl"] = os.path.join(out_dir, "%s_plate.stl" % name)
    plate.export(files["plate_stl"])
    scene = trimesh.Scene()
    for pname, mesh in placed.items():
        scene.add_geometry(mesh, node_name="%s_%s" % (name, pname), geom_name="%s_%s" % (name, pname))
    files["plate_3mf"] = os.path.join(out_dir, "%s_plate.3mf" % name)
    scene.export(files["plate_3mf"])
    return files
