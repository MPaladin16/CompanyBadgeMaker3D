"""Loading the printer profile (TECHNOLOGY.md) and badge specs (badges/*.yaml)."""
import copy
import os
import re

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TECHNOLOGY_MD = os.path.join(ROOT, "TECHNOLOGY.md")
PROFILE_START = "<!-- profile:start -->"
PROFILE_END = "<!-- profile:end -->"

# Used for every key that TECHNOLOGY.md does not set.
DEFAULT_PROFILE = {
    "printer": {
        "name": "Generic FDM printer",
        "bed": [200, 200],
        "max_height": 200,
        "nozzle": 0.4,
        "bed_margin": 5,
        "multicolor": "filament-change",
    },
    "slicer": "Cura",
    "print": {
        "material": "PETG",
        "layer_height": 0.2,
        "first_layer_height": 0.2,
    },
    "fit": {
        "pin_clearance": 0.24,
        "card_clearance": 1.0,
        "slot_play": 0.2,
        "card_grip": 0.1,
    },
    "materials": {
        "PETG": {"nozzle": "235-240 °C", "bed": "75-80 °C", "fan": "30-50 % (0 % first 3 layers)",
                 "speed": "35 mm/s, outer wall 20 mm/s", "retraction": "6 mm @ 35 mm/s"},
        "PLA": {"nozzle": "205-210 °C", "bed": "60 °C", "fan": "100 % (0 % first 2 layers)",
                "speed": "45 mm/s, outer wall 25 mm/s", "retraction": "5 mm @ 40 mm/s"},
    },
}

SLICERS = ("Cura", "PrusaSlicer", "OrcaSlicer", "Bambu Studio", "Other")
MULTICOLOR = ("filament-change", "multi-material", "single-color")


class ConfigError(ValueError):
    pass


def deep_merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _profile_block(text):
    """Returns the YAML text between the profile markers in TECHNOLOGY.md."""
    if PROFILE_START not in text or PROFILE_END not in text:
        raise ConfigError(
            "TECHNOLOGY.md has no printer profile. It needs a ```yaml block between "
            "'%s' and '%s'." % (PROFILE_START, PROFILE_END))
    section = text.split(PROFILE_START, 1)[1].split(PROFILE_END, 1)[0]
    m = re.search(r"```ya?ml\s*\n(.*?)```", section, re.S)
    if not m:
        raise ConfigError("The printer profile in TECHNOLOGY.md must be a ```yaml fenced block.")
    return m.group(1)


def load_profile(path=None):
    path = path or os.environ.get("BADGEMAKER_TECHNOLOGY") or TECHNOLOGY_MD
    if not os.path.exists(path):
        print("note: %s not found, using the default printer profile" % path)
        return copy.deepcopy(DEFAULT_PROFILE)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    try:
        data = yaml.safe_load(_profile_block(text)) or {}
    except yaml.YAMLError as e:
        raise ConfigError("The YAML profile in TECHNOLOGY.md is invalid: %s" % e)
    prof = deep_merge(DEFAULT_PROFILE, data)
    if data.get("materials"):               # the user's materials replace the defaults, not merge into them
        prof["materials"] = copy.deepcopy(data["materials"])
    validate_profile(prof)
    return prof


def validate_profile(p):
    pr = p["printer"]
    bed = pr.get("bed")
    if not (isinstance(bed, (list, tuple)) and len(bed) == 2 and all(isinstance(v, (int, float)) and v > 0 for v in bed)):
        raise ConfigError("printer.bed must be [x, y] in mm, for example [220, 220]")
    for key, lo, hi in (("nozzle", 0.1, 1.2), ("max_height", 10, 2000), ("bed_margin", 0, 50)):
        v = pr.get(key)
        if not isinstance(v, (int, float)) or not lo <= v <= hi:
            raise ConfigError("printer.%s must be a number between %s and %s (got %r)" % (key, lo, hi, v))
    lh = p["print"].get("layer_height")
    if not isinstance(lh, (int, float)) or not 0.04 <= lh <= 0.8 * pr["nozzle"] + 1e-9:
        raise ConfigError("print.layer_height must be between 0.04 mm and 80 %% of the nozzle (got %r)" % lh)
    if pr.get("multicolor") not in MULTICOLOR:
        raise ConfigError("printer.multicolor must be one of %s" % ", ".join(MULTICOLOR))
    for k in ("pin_clearance", "card_clearance", "slot_play", "card_grip"):
        v = p["fit"].get(k)
        if not isinstance(v, (int, float)) or not 0 <= v <= 2:
            raise ConfigError("fit.%s must be between 0 and 2 mm (got %r)" % (k, v))
    if p["print"].get("material") not in p["materials"]:
        raise ConfigError("print.material %r has no entry under materials" % p["print"].get("material"))


def load_badge(path):
    with open(path, encoding="utf-8") as f:
        try:
            spec = yaml.safe_load(f) or {}
        except yaml.YAMLError as e:
            raise ConfigError("%s is not valid YAML: %s" % (path, e))
    if not isinstance(spec, dict):
        raise ConfigError("%s must be a YAML mapping" % path)
    spec.setdefault("name", os.path.splitext(os.path.basename(path))[0])
    if not re.match(r"^[A-Za-z0-9_-]+$", str(spec["name"])):
        raise ConfigError("name may only contain letters, digits, '-' and '_' (got %r)" % spec["name"])
    spec.setdefault("holder", "classic")
    spec.setdefault("holder_options", {})
    spec.setdefault("artwork", [])
    colors = spec.get("colors") or {}
    spec["colors"] = {"floor": colors.get("floor", "#1b1b1b"), "top": colors.get("top", "#e8e8e8")}
    if not isinstance(spec["artwork"], list):
        raise ConfigError("artwork must be a list of elements")
    spec["_dir"] = os.path.dirname(os.path.abspath(path))
    return spec
