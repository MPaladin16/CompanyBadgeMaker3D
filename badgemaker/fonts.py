"""Cross-platform font lookup.

A font can be given as a file path, a file name ("Montserrat-Black.ttf",
"ariblk.ttf"), or a family name with an optional weight ("Arial Black",
"Segoe UI Bold", "Montserrat Black"). A list tries each entry in turn, so a
badge can name a system font and a bundled fallback:

    font: [Arial Black, Montserrat-Black.ttf]

assets/fonts/ is searched first. It ships Montserrat and Barlow (SIL Open Font
License), which work the same on Windows, macOS and Linux. With no font given,
Montserrat Bold is used. When nothing matches, DejaVu Sans Bold (bundled with
matplotlib) is used and a warning is returned.
"""
import os

from matplotlib import font_manager as fm

from .config import ROOT

ASSET_FONTS = os.path.join(ROOT, "assets", "fonts")
DEFAULT = "Montserrat-Bold.ttf"
WEIGHTS = {
    "thin": 100, "extralight": 200, "light": 300, "regular": 400, "normal": 400,
    "medium": 500, "semibold": 600, "demibold": 600, "bold": 700,
    "extrabold": 800, "black": 900, "heavy": 900,
}

_cache = {}
_assets = None


def _asset_entries():
    global _assets
    if _assets is None:
        _assets = []
        if os.path.isdir(ASSET_FONTS):
            for path in sorted(fm.findSystemFonts(fontpaths=[ASSET_FONTS])):
                try:
                    _assets.append(fm.ttfFontProperty(fm.get_font(path)))
                except Exception:
                    continue
    return _assets


def _by_file(name):
    low = name.lower()
    for e in _asset_entries() + list(fm.fontManager.ttflist):
        base = os.path.basename(e.fname).lower()
        if base == low or os.path.splitext(base)[0] == low:
            return e.fname
    return None


def _by_family(family, weight):
    family = family.lower()
    for pool in (_asset_entries(), fm.fontManager.ttflist):
        cands = [f for f in pool if f.name.lower() == family and f.style == "normal"]
        if cands:
            w = weight or 400
            return min(cands, key=lambda f: abs((f.weight if isinstance(f.weight, int) else 400) - w)).fname
    return None


def _find_one(name):
    for cand in (name, os.path.join(ROOT, name), os.path.join(ASSET_FONTS, name)):
        if os.path.isfile(cand):
            return cand
    path = _by_file(name) or _by_family(name, None)
    if path:
        return path
    words = name.split()
    if len(words) > 1 and words[-1].lower() in WEIGHTS:
        return _by_family(" ".join(words[:-1]), WEIGHTS[words[-1].lower()])
    return None


def find_font(name):
    """Returns (path, warning_or_None). `name` may be a string or a list."""
    names = name if isinstance(name, (list, tuple)) else [name or DEFAULT]
    key = tuple(str(n) for n in names)
    if key in _cache:
        return _cache[key]
    for n in names:
        path = _find_one(str(n))
        if path:
            res = (path, None)
            break
    else:
        res = (_find_one(DEFAULT) or _by_family("DejaVu Sans", 700),
               "font %s not found on this computer, using Montserrat Bold" % " / ".join(map(repr, names)))
    _cache[key] = res
    return res


def list_fonts():
    bundled = sorted({"%s (%s)" % (os.path.basename(e.fname), e.name) for e in _asset_entries()})
    system = sorted({f.name for f in fm.fontManager.ttflist})
    return ["bundled in assets/fonts:"] + ["  " + b for b in bundled] + ["system:"] + ["  " + s for s in system]
