# 1.6.2 — Anatomical Calibration (test)

Baseline: v1.6.1 Wardrobe Alignment. Local Git tag `backup-v1.6.1-before-anatomy` preserves the preceding source tree. No remote or stable release changed.

## Changes
- `anatomy.py` derives separate per-frame skull, eye, neckline, ear and body landmarks. Exceptional key poses are measured from original sprites; open-eye candidates are refined from constrained white-eye regions. Closed eyes and covered facial features use calibrated anatomical estimates, not a moving eyelid mask. Identical original pixel frames share a canonical set of landmarks across animation families.
- `wardrobe_art.py` fits all 40 original catalog entries using their individual local source contact and true head seat span, including profile projection, one-eye views, tilt, neck position, and ear centers. It no longer rigidly transforms a complete frontal outfit for special poses. The wizard hat has shorter height to preserve padding during victory jumps. Bucket brim and beret size were corrected after a second visual pass. Source SVGs remain editable; actual fitted output atlases were regenerated.
- `WardrobeDebug.qml` is a separate developer window using the actual runtime `WardrobeOverlay.qml`. Launch explicitly with `bash start.sh --wardrobe-debug` (requires Quickshell and Qt Quick Controls). It shows a 2× source sprite, each frame, mirrored direction, selected accessories, fitted bounds, eyes, head seat, neck, ear and body landmarks. It does not load in normal play or change persisted settings. The Qt window itself has not been run in this environment.
- `wardrobe_audit.py` traverses every item and atlas tile and generates contact sheets, before/after raster GIFs, movement review CSV and the debug index `anatomy_debug.js`. The sheets are rendered from the actual packaged sprite/atlas pixels; they are NOT captures of a running Wayland compositor. Visual review used representative frames from all 40 items, including front, profile, flying, climbing, sleep, fall, laughter and victory; not every contact-sheet cell was individually human-inspected. All cells are included for reproducible inspection.
- The runtime atlas structure, themes, 128×128 interaction region, original character sprites, dance/work art, animation choreography, game/throw/physics code, OCR and user settings are preserved. No full body clothing exists in the base catalog; the hood is headwear, not a hoodie. No new body garments or mechanics are added.

## Local usage
```
bash start.sh --version
bash start.sh --wardrobe-debug
```

Offline asset rebuild (Pillow + CairoSVG):
```
python3 wardrobe_art.py
python3 wardrobe_audit.py --metadata-only
```
Full offline audit and optional baseline comparison:
```
python3 wardrobe_audit.py --output wardrobe-audit --baseline /path/to/Tux_v1.6.1_Wardrobe_Alignment.zip
python3 tests/test_attachment_registration.py
python3 tests/test_audit.py
node tests/test_motion.js
node tests/test_wardrobe.js
```

The native application still requires visual acceptance in real Hyprland/Quickshell, including live input, multi-monitor scaling, frame transitions, and CPU/GPU measurements. The `motion-review.csv` flags large changes in source pose and relative eye position; it is not a claim of perfectly smooth physical motion. Landmark matching is calibrated/heuristic for closed eyes and complex poses; do not mistake numeric anchor consistency for independent artistic validation of each cell.
