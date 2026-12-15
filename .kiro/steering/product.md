---
inclusion: always
---

# Product: CompanyBadgeMaker3D

Makes 3D-printable company badge / NFC card holders. A user describes their
badge (company name, their name or role, logo, colours, decorations), picks
one of three holder designs, and gets a preview, STL files and a 3MF plate
ready for their own printer, plus print notes for their slicer.

Users are often makers, not programmers. Talk in badge terms (title, logo,
colours, holder), not in code terms. Show the preview after every change.

## Which skill to use

- Making or changing a badge: skill `make-badge`.
- First run after a clone, a new printer, a new slicer, or "my parts don't fit":
  skill `setup-printer`. It edits `TECHNOLOGY.md`.
- Adding a fourth holder design to the code: skill `add-holder-design`.

## The three holders

| Key | Look | Parts |
| --- | --- | --- |
| `classic` | Landscape 106 x 66 mm, card hidden, whole front is artwork | back + front, pinned |
| `vertical` | Portrait 68 x 116 mm, photo window, header band with lanyard slot | back + front frame, pinned |
| `rail` | One piece, about 91 x 80 mm, card visible under 45° lips, artwork header | 1 part, supportless |

## Rules

- Never hand-edit files in `output/`. They are rebuilt from the badge file.
- A user's badges live in `badges/<name>.yaml`. `badges/examples/` holds the
  shipped examples; copy one instead of editing it, unless the user asks.
- Do not commit `output/` or personal logos the user has not agreed to publish.
- `badges/showcase/` holds unofficial mock-ups for big companies: text and
  generic icons only, never their logos.
