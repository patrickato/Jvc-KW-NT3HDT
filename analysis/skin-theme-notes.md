# Phase 2 (appearance) — skin/theme system notes & resume point

Kickoff RE for the approved appearance work: B1 dark theme, B2 boot splash,
B4 cursor icons, B6 UI text/branding. All are **resource edits** (swap/edit files in
the NaviNk ROM, repack, re-sum, flash) — reversible via stock reflash, and verifiable
by eye. Logged so the visual iteration can start fast (ideally with the unit in front
of you).

## How the UI is built (confirmed from the ROM)
- **`.skn` files are the UI definition set** (all in the NaviNk FILES TOC):
  `MainSkin.skn` (12 KB — top-level definition), `Theme.skn` (1.45 MB — theme:
  colors/images), `Resource.skn` (6.83 MB — bulk resources), `bitmap.skn`,
  `Font.skn` (13.3 MB), and `Lang_*.skn` ×21 (per-language strings → the B6 lever).
- The skin data mixes **binary records with embedded PNG filenames + rectangles**
  (e.g. a record at ROM file-offset `0xc501ec` holds `horizon_3d_day.png` followed by
  `0 0 W H` rect fields) **and ~1931 XML `<bitmap>` sprite definitions** of the form
  `<bitmap>Gui/<file>.png,srcx,srcy,w,h,offx,offy</bitmap>`.
- Art is **PNG sprite sheets** under `Gui/`: `horizon_3d_day.png`/`horizon_3d_night.png`,
  `vehicle_arrow_car.png`, `vehicle_arrow_car_3D.png`, `POI*.png`, `RoadIcons*.png`,
  `SpecialBitmaps.png`, `stopover_flags.png`.

## The two levers this hands us
- **B1 dark theme → use the existing day/night split.** The map already ships
  `horizon_3d_day.png` vs `horizon_3d_night.png` (and night road/POI art), so a
  day/night skin path already exists. Dark theme = (a) force night mode on, and/or
  (b) edit the night palette in `Theme.skn`, rather than inventing a theme. (The user
  also prefers dark UIs generally — this is the natural default.)
- **B4 cursor icons → swap `vehicle_arrow_car.png` + `_3D.png`.** The XML shows the
  layout exactly: a **48×48 sprite, 25 rotation frames stacked vertically** (Y = 0, 48,
  96 … 1152), each with a per-frame hotspot offset. To add the dinosaur / spaceship /
  witch's-broom cursors (slick/realistic, alongside stock jet + car): render each as a
  48×48 ×25-frame heading-rotated sheet in that exact layout and swap the PNG (+ add a
  selectable entry). Our Bambu/print pipeline + a renderer can generate the frames.

## Next steps (focused, for the visual pass)
1. Extract `MainSkin.skn` + `Theme.skn` from the ROM (FILES TOC: `loadoff`/`comp`,
   CE-decompress if `comp != real`) and map the **palette/color record format** in
   `Theme.skn` — the exact dark-theme edit.
2. Decode the `.skn` binary record header (the `0xc501ec`-style records) so edits are
   surgical and length-preserving where possible.
3. Generate candidate cursor sheets (dino/spaceship/broom) in the 48×48×25 layout.
4. Build one change at a time, repack (`analysis/scripts/repack.py`), flash, eyeball,
   reflash stock if off. **Best done with the unit in hand** — appearance can't be
   validated from static analysis alone.

Status: system mapped; dark-theme + cursor levers identified. Pixel/palette work is
the visual pass (your eyes), not blind static edits.
