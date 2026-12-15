#!/usr/bin/env python3
"""CompanyBadgeMaker3D command line.

  python build_badge.py badges/my-badge.yaml          build preview, STL, 3MF, print notes
  python build_badge.py badges/my-badge.yaml --preview-only --regions
  python build_badge.py badges/my-badge.yaml --holder vertical   try another holder
  python build_badge.py --new my-badge --holder rail  start a badge file from the template
  python build_badge.py --list holders|shapes|elements|fonts|regions
  python build_badge.py --check-printer               validate TECHNOLOGY.md

Outputs go to output/<badge name>/. Printer settings come from TECHNOLOGY.md.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from badgemaker.config import ConfigError, load_profile  # noqa: E402

TEMPLATE = os.path.join(HERE, "badges", "_template.yaml")


def cmd_list(what, holder_key):
    from badgemaker import artwork
    from badgemaker.holders import HOLDERS, get_holder
    if what == "holders":
        for k, cls in HOLDERS.items():
            i = cls.info
            print("%-9s %s\n          %s\n          %s" % (k, i.title, i.summary, i.parts))
            for o, (d, h) in i.options.items():
                print("          option %s (default %r): %s" % (o, d, h))
            for s in i.inspired_by:
                print("          inspired by: %s" % s)
            print()
    elif what == "shapes":
        print("\n".join(artwork.SHAPES))
    elif what == "elements":
        print("solid:      " + ", ".join(artwork.SOLID))
        print("decoration: " + ", ".join(artwork.DECOR))
        print("See docs/ARTWORK.md for every option.")
    elif what == "fonts":
        from badgemaker.fonts import list_fonts
        print("\n".join(list_fonts()))
    elif what == "regions":
        keys = [holder_key] if holder_key else list(HOLDERS)
        prof = load_profile()
        for k in keys:
            f = get_holder(k, {}, prof).face()
            print("%s (face %.0f x %.0f mm):" % (k, f.outline.bounds[2], f.outline.bounds[3]))
            for name, b in f.regions.items():
                print("   %-13s box [%g, %g, %g, %g]" % ((name,) + tuple(round(v, 1) for v in b)))
    else:
        raise ConfigError("--list takes holders, shapes, elements, fonts or regions")


def cmd_new(name, holder):
    if not re.match(r"^[A-Za-z0-9_-]+$", name):
        raise ConfigError("badge name may only contain letters, digits, '-' and '_'")
    path = os.path.join(HERE, "badges", name + ".yaml")
    if os.path.exists(path):
        raise ConfigError("%s already exists" % path)
    with open(TEMPLATE, encoding="utf-8") as f:
        text = f.read()
    text = text.replace("name: my-badge", "name: " + name)
    if holder:
        text = re.sub(r"^holder: \w+", "holder: " + holder, text, flags=re.M)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("created", os.path.relpath(path, HERE))


def cmd_check():
    p = load_profile()
    pr = p["printer"]
    print("%s OK" % os.path.basename(os.environ.get("BADGEMAKER_TECHNOLOGY", "TECHNOLOGY.md")))
    print("  printer   %s, bed %s x %s mm, max height %s mm, nozzle %s mm" % (
        pr["name"], pr["bed"][0], pr["bed"][1], pr["max_height"], pr["nozzle"]))
    print("  slicer    %s, colour mode %s" % (p["slicer"], pr["multicolor"]))
    print("  print     %s, layer %s mm" % (p["print"]["material"], p["print"]["layer_height"]))
    print("  fit       pin clearance %s, card clearance %s, slot play %s, card grip %s (mm)" % (
        p["fit"]["pin_clearance"], p["fit"]["card_clearance"], p["fit"]["slot_play"], p["fit"]["card_grip"]))
    from badgemaker.holders import HOLDERS, get_holder
    from badgemaker.notes import colour_change, snap_floor
    for k in HOLDERS:
        h = get_holder(k, {}, p)
        f = h.face()
        cc = colour_change(snap_floor(f.floor, f.top, p), p)
        w, d = f.outline.bounds[2], f.outline.bounds[3]
        ux, uy = pr["bed"][0] - 2 * pr["bed_margin"], pr["bed"][1] - 2 * pr["bed_margin"]
        ok = (w <= ux and d <= uy) or (d <= ux and w <= uy)
        print("  %-9s %3.0f x %3.0f mm per part: %s; colour change at layer %d" % (
            k, w, d, "fits" if ok else "TOO BIG FOR BED", cc["layer"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("badge", nargs="?", help="badge file, e.g. badges/examples/fer-xr-spiderman.yaml")
    ap.add_argument("--holder", help="classic, vertical or rail (overrides the badge file)")
    ap.add_argument("--preview-only", action="store_true", help="only write preview.png (faster)")
    ap.add_argument("--regions", action="store_true", help="draw the named layout regions on the preview")
    ap.add_argument("--fast", action="store_true", help="skip the 3D view in the preview")
    ap.add_argument("--list", metavar="WHAT", help="holders, shapes, elements, fonts or regions")
    ap.add_argument("--new", metavar="NAME", help="create badges/NAME.yaml from the template")
    ap.add_argument("--check-printer", action="store_true", help="validate TECHNOLOGY.md")
    ap.add_argument("--fit-test", action="store_true", help="build the small fit-test print (output/fit-test/)")
    ap.add_argument("--technology", metavar="FILE", help="use another printer profile file instead of TECHNOLOGY.md")
    ap.add_argument("--out", metavar="DIR", help="output folder (default: output/)")
    a = ap.parse_args(argv)
    if a.technology:
        os.environ["BADGEMAKER_TECHNOLOGY"] = os.path.abspath(a.technology)
    try:
        if a.list:
            return cmd_list(a.list, a.holder)
        if a.new:
            return cmd_new(a.new, a.holder)
        if a.check_printer:
            return cmd_check()
        if a.fit_test:
            from badgemaker.build import OUTPUT
            from badgemaker.fittest import build_fit_test
            files, info = build_fit_test(os.path.abspath(a.out) if a.out else OUTPUT)
            print("built the fit test")
            for k, v in files.items():
                print("  %-12s %s" % (k, os.path.relpath(v, HERE)))
            for w in info["problems"]:
                print("  WARNING:", w)
            return 0
        if not a.badge:
            ap.print_help()
            return 1
        from badgemaker.build import build
        kw = {"out_root": os.path.abspath(a.out)} if a.out else {}
        r = build(a.badge, a.holder, a.preview_only, a.regions, a.fast, **kw)
    except ConfigError as e:
        print("error:", e, file=sys.stderr)
        return 2
    print("built %s (%s) in %ss" % (r["badge"], r["holder"], r["seconds"]))
    for k, v in r["files"].items():
        print("  %-10s %s" % (k, v))
    cc = r["colour_change"]
    if r.get("single_colour"):
        print("  one colour: no filament change")
    else:
        print("  colour change at the start of layer %d (Z %.2f mm)" % (cc["layer"], cc["z"]))
    print("  plate: %s on %s" % (r["plate_arrangement"] or "does not fit", r["printer"]))
    for w in r["warnings"]:
        print("  WARNING:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
