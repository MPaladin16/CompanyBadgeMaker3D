"""Cross-platform font lookup.

A font can be given as a file path, a file name ("ariblk.ttf"), or a family
name with an optional weight ("Arial Black", "Segoe UI Bold", "DejaVu Sans").
Fonts in assets/fonts/ are found first, so a fork can ship its own (check the
font licence before committing it). When nothing matches, DejaVu Sans Bold
(bundled with matplotlib) is used and a warning is returned.
"""
import os

from matplotlib import font_manager as fm

from .config import ROOT

ASSET_FONTS = os.path.join(ROOT, "assets", "fonts")
FALLBACK = "DejaVu Sans Bold"
WEIGHTS = {
    "thin": 100, "extralight": 200, "light": 300, "regular": 400, "normal": 400,
    "medium": 500, "semibold": 600, "demibold": 600, "bold": 700,
    "extrabold": 800, "black": 900, "heavy": 900,
}

_cache = {}


def _all_files():
    files = []
    if os.path.isdir(ASSET_FONTS):
        files += fm.findSystemFonts(fontpaths=[ASSET_FONTS])
    files += [f.fname for f in fm.fontManager.ttflist]
    return files


def _by_family(family, weight):
    family = family.lower()
    cands = [f for f in fm.fontManager.ttflist if f.name.lower() == family and f.style == "normal"]
    if os.path.isdir(ASSET_FONTS):
        for path in fm.findSystemFonts(fontpaths=[ASSET_FONTS]):
            try:
                e = fm.ttfFontProperty(fm.get_font(path))
            except Exception:
                continue
            if e.name.lower() == family:
                cands.insert(0, e)
    if not cands:
        return None
    w = weight or 400
    best = min(cands, key=lambda f: abs((f.weight if isinstance(f.weight, int) else 400) - w))
    return best.fname


def find_font(name):
    """Returns (path, warning_or_None)."""
    key = name or FALLBACK
    if key in _cache:
        return _cache[key]
    res = _find(key)
    _cache[key] = res
    return res


def _find(name):
    if os.path.isfile(name):
        return name, None
    if os.path.isfile(os.path.join(ROOT, name)):
        return os.path.join(ROOT, name), None
    low = name.lower()
    for path in _all_files():
        base = os.path.basename(path).lower()
        if base == low or os.path.splitext(base)[0] == low:
            return path, None
    path = _by_family(name, None)
    if path:
        return path, None
    words = name.split()
    if len(words) > 1 and words[-1].lower() in WEIGHTS:
        path = _by_family(" ".join(words[:-1]), WEIGHTS[words[-1].lower()])
        if path:
            return path, None
    fb = _by_family("DejaVu Sans", 700)
    return fb, "font %r not found on this computer, using DejaVu Sans Bold" % name


def list_fonts():
    names = sorted({f.name for f in fm.fontManager.ttflist})
    return names
