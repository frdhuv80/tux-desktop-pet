# Tux Desktop Pet 1.6 — Wardrobe Studio preview

Test build; no stable release was published. Baseline: original v1.5 Black Glass ZIP, archived unchanged and committed to a local Git backup before editing.

## Implemented

- 40 accessories (18 headwear, 8 eyewear, 9 neckwear, 5 audio), including all seven compatible legacy IDs. New editable, shaded SVG drawings are in `art/wardrobe-*.svg` with a reproducible offline compositor (`wardrobe_art.py`). They are original project drawings rather than imported emoji.
- Per-frame fitted overlays for all 599 available poses, including reaction sheets. Headwear has stable sizing and 32 pixels of transparent rendering margin, while the original pet size and input hitbox remain 128×128. Neckwear is masked to the visible silhouette and face accessories respect the beak. A few special poses still use the prior calibrated head transform; live visual tuning remains necessary.
- The same `WardrobeOverlay.qml` renders wardrobe and desktop, including mirroring and inherited pose transforms. Exclusive slots, existing combinations, old preferences, OLED/Black Glass theme and underlying actions remain. Search, categories, twelve named presets, apply/remove controls, and additional run/fly/laugh/victory previews.
- 83 pages of at most eight 192px tiles for each accessory, loaded only when that item and page are active. This avoids loading the entire catalog or changing the texture file for each frame within the same page. The theoretical four active page images use about 4.5 MiB of uncompressed RGBA pixel data, not including Qt overhead, base sprites or transient decode buffers. Runtime RSS/CPU/GPU are not measured.
- Installer validates exact atlas map and SHA-256 asset manifest, keeps user configuration, and removes obsolete generated overlay files only if listed in the previous install manifest. Prepared release requires no CairoSVG/Pillow just to render wardrobe assets.
- Preview timeline now follows elapsed time (not tick count), so reducing UI refresh frequency no longer slows animation timing.

## Deliberately unchanged / unfinished

- The 599 original pose cells, all original base PNGs, victory/laugh atlases, dance/work frames and gameplay physics are unchanged. There are no newly drawn intermediate character frames; adding 2–4× genuine animation poses requires a separate hand-animated art pass or an original rig. Existing dance has 48 frames; no new morphing or blur was introduced. The requested full animation overhaul is therefore NOT complete.
- No body clothing slot: appropriate per-frame body occlusion was not established. No artificial filler items.
- Snowballs were already removed in the v1.5 baseline (along with FEED ME). This update does not restore retired features.
- Live Hyprland / Quickshell, actual mouse throws, real desktop compositor rendering, multi-monitor transitions, GPU profiling, and frame pacing cannot be certified in this environment. Offline sprite comparisons are made from actual runtime assets and are not full application recordings. No claim is made that every visual fit is perfect or that the build is production-ready.
- Original sprite provenance caveat remains in ASSET_CREDITS.md; verify rights before public distribution.

## Build and test

The prepared archive includes runtime atlases. To rebuild locally from the original source sprite set and existing dance/work art: install Pillow and CairoSVG, run `python3 wardrobe_art.py`. Individual layer PNGs are intermediate build artifacts; they are intentionally omitted from the prepared ZIP.

`python3 tests/test_audit.py`; `node tests/test_motion.js`; `node tests/test_wardrobe.js`. Optional live Qt panel test: `python3 tests/test_ui_qt.py qt-previews` (requires PySide6). See the accompanying test report for checks actually executed.

## 1.6.1 — shared slot registration
The 40 items now have contact coordinates in the original SVG coordinate system, preserved independently of the raster crop. Headwear registers at a common skull seat; a hood's forehead intersection, a cap's band and a crown's base are registered rather than their lowest pixel. Neckwear uses the same neckline instead of offsets based on total height; lenses and earcups register to eye/ear centres. Natural tails, brims and ear flaps may extend beyond their seating line. The current pose tracking and reaction templates remain unchanged. Runtime atlases and icons have been regenerated; the 128px original sprites, motion.js and game behaviour are unchanged. No live Hyprland performance claim is made.

Verification of this build: 400 raster marker tests across all 40 items, five angles and two directions; common slot target test; all 23,960 atlas tiles checked for nonempty in-bounds alpha and hash integrity; motion, OCR, settings, JS catalog and preset tests; install/reinstall and version check. Visual comparison sampled standing, walk, flight, fall, sleep, dance, laugh, and work art. These comparisons are offline sprite composites, not a compositor capture. A live Quickshell/Hyprland session and live CPU/GPU measurement were not available.
