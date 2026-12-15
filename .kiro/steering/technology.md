---
inclusion: always
---

# Technology: this user's printer

`TECHNOLOGY.md` in the repo root is the user's printer profile. Every build
reads it. Its current content:

#[[file:TECHNOLOGY.md]]

## Rules for editing TECHNOLOGY.md

- Only the YAML block between `<!-- profile:start -->` and
  `<!-- profile:end -->` is read by the scripts. Keep it valid YAML, keep the
  markers, keep every key that is already there.
- Allowed values: `printer.multicolor` is `filament-change`, `multi-material`
  or `single-color`; `slicer` is `Cura`, `PrusaSlicer`, `OrcaSlicer`,
  `Bambu Studio` or `Other`. `print.material` must be a key under `materials`.
- After any edit run `python build_badge.py --check-printer` and fix what it
  reports.
- Record what the user learns about their printer (fit results, failed
  prints, settings that worked) as bullets under "Notes about this printer".
- When the user changes printers, update the profile instead of adding a
  second one.
- Python 3.9+ with the packages in `requirements.txt`. Install with
  `pip install -r requirements.txt`.
