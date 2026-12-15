"""One badge file in, preview + STL + 3MF + print notes out."""
import json
import os
import time

from . import artwork, export, notes, preview
from .config import ROOT, load_badge, load_profile
from .holders import get_holder

OUTPUT = os.path.join(ROOT, "output")


def _rel(path):
    try:
        rel = os.path.relpath(path, ROOT)
    except ValueError:          # other drive on Windows
        return path
    return (path if rel.startswith("..") else rel).replace("\\", "/")


def _clean(out_dir, name, preview_only):
    """Removes files from an earlier build of this badge so no stale plate is left."""
    import glob
    pats = ["preview.png", "render.png"]
    if not preview_only:
        pats += [name + "_*.stl", name + "_*.3mf", "PRINT_NOTES.md", "build.json"]
    for pat in pats:
        for f in glob.glob(os.path.join(out_dir, pat)):
            os.remove(f)


def build(badge_path, holder_override=None, preview_only=False, regions=False, fast=False, out_root=OUTPUT,
          technology=None):
    t0 = time.time()
    profile = load_profile(technology)
    spec = load_badge(badge_path)
    spec["_path"] = badge_path
    if holder_override:
        spec["holder"] = holder_override
        spec["holder_options"] = {}
        spec["name"] = "%s-%s" % (spec["name"], holder_override)
    holder = get_holder(spec["holder"], spec["holder_options"], profile)
    pre = []
    if holder_override:
        fixed = [i for i, el in enumerate(spec["artwork"], 1) if any(k in el for k in ("box", "points", "hub"))]
        if fixed:
            pre.append("elements %s use exact mm coordinates (box/points/hub) made for another holder; "
                       "they may land in the wrong place. Use region: instead." % ", ".join("#%d" % i for i in fixed))
    face = holder.face()
    face.floor = notes.snap_floor(face.floor, face.top, profile)
    engrave, elements, warnings, thin = artwork.compose(face, spec["artwork"], spec["_dir"], profile["printer"]["nozzle"])
    warnings = pre + warnings
    parts = holder.parts(engrave, face.floor)
    for p in parts:
        if not p.mesh.is_watertight:
            warnings.append("%s mesh is not watertight; the slicer may repair it" % p.name)
    plates, info = export.layout(parts, profile)
    warnings += info["problems"]

    out_dir = os.path.join(out_root, spec["name"])
    os.makedirs(out_dir, exist_ok=True)
    _clean(out_dir, spec["name"], preview_only)
    files = {}
    if not preview_only:
        files = export.export_all(parts, plates, out_dir, spec["name"])
    cc = notes.colour_change(face.floor, profile)
    summary = [
        "parts: " + ", ".join("%s %.0fx%.0fx%.1f mm" % ((p.name,) + tuple(p.mesh.extents)) for p in parts),
        ("one colour: no filament change, engraving %.1f mm deep, %.2f mm layers, %s" % (
            face.top - face.floor, profile["print"]["layer_height"], profile["slicer"])
         if profile["printer"].get("multicolor") == "single-color" else
         "colour change: start of layer %d (Z %.2f mm) at %.2f mm layers, %s" % (
            cc["layer"], cc["z"], profile["print"]["layer_height"], profile["slicer"])),
        "plate: %s" % (info["arrangement"] or "does not fit"),
    ] + ["WARNING: " + w for w in warnings[:6]]
    files["preview"] = os.path.join(out_dir, "preview.png")
    preview.render(files["preview"], spec, holder, face, engrave, thin, parts, plates, info, profile, summary,
                   regions=regions, fast=fast)
    if not fast:
        files["render"] = os.path.join(out_dir, "render.png")
        face_mesh = next(p.mesh for p in parts if p.name == face.part)
        preview.save_render(files["render"], face_mesh, face, spec["colors"])
    if not preview_only:
        files["notes"] = os.path.join(out_dir, "PRINT_NOTES.md")
        notes.write(files["notes"], spec, holder, face, parts, files, info, profile, warnings)
    report = {
        "badge": spec["name"],
        "holder": spec["holder"],
        "printer": profile["printer"]["name"],
        "fits_on_bed": info["fits"],
        "plate_arrangement": info["arrangement"],
        "plates": info["plates"],
        "parts": {p.name: [round(v, 2) for v in p.mesh.extents] for p in parts},
        "colour_change": cc,
        "single_colour": profile["printer"].get("multicolor") == "single-color",
        "warnings": warnings,
        "files": {k: _rel(v) for k, v in files.items()},
        "seconds": round(time.time() - t0, 1),
    }
    with open(os.path.join(out_dir, "build.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
