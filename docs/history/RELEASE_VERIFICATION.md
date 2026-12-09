# Release preparation report — v1.3

## Scope

Base: user-approved `Tux_v1.6.3_Fit_Runtime_Test.zip`. Runtime code and sprite/atlas files retained; only version labels and installed documentation manifest changed. No public GitHub mutation was made.

Remote inspection: repository `trinadcatyi/tux-desktop-pet` grants push/admin access through the connected GitHub interface. Remote main at inspection: `fb74b6e29548f0f1e50c7360183ca8ce4b29f61c`. Previous stable/latest: v1.2.1; v1.3.0-beta.1 is a prerelease. Exact tag v1.3 was absent. The available GitHub interface lacks create-release/tag/upload-release-asset operations; direct Git access failed DNS resolution. The full local binary tree cannot be transferred by the available interface in this session. No tag, main update or Latest claim is made.

## Test results

- Bash syntax checks and Python compilation passed in the initial test sequence.
- Initial runtime integration test failed at `world['toy']` with a `KeyError`, meaning the world query returned no toy data. A second foreground attempt timed out. Subsequent full runtime integration repeat passed, with no runtime logic changed; the intermittent failure's exact cause was not established. Do not regard it as definitively resolved.
- Actual Bash/Python launcher executions and Tesseract English/Russian synthetic images passed on repeat. Hyprland and Quickshell endpoints were simulated. Cursor/ball/fish event-file and explicit terminal/battery helper checks passed.
- Asset, OCR dictionary, preference, physics-model, JavaScript and attachment registration tests passed. Original sprites and all wardrobe assets match the approved archive byte for byte (3,824 files). Catalog: 40 accessories, 599 mapped poses, 23,960 asset references. Motion tests use extracted JS/model logic, not a live compositor.
- Update/reinstall and uninstall tests in a temporary destination with Unicode/spaces passed. User dictionaries and preferences preserved. The baseline used was 1.6.3.
- Source inspection found optional network weather in `life.py` and a pinned legacy asset fallback in `install.sh`; no telemetry implementation found. This is not a network trace.

## Publication blockers

- No live Hyprland/Quickshell or GPU/FPS measurements here. No PySide6; no actual screenshots of theme panels captured in this pass. Demo GIF is composed of real packaged sprites/atlas tiles, not live application recording.
- Actual Arch and NixOS installation not independently reproduced. AUR package for Tux not published.
- Original sprite provenance and redistribution terms remain unverified (ASSET_CREDITS.md). Project MIT license and separate Fluent artwork license retained.
- Snowballs and Delete-to-remove-ball are absent in the supplied build; intentionally no feature changes at release preparation.
- GitHub Release/tag/asset write interface unavailable and intermittent runtime test failure not fully diagnosed. Candidate must not be represented as a verified stable release.

## Publication packaging follow-up

The single-asset upload uses `tux-desktop-pet-v1.3.zip`. Only documentation was revised for the final asset name and release page. Previous remote observations above are historical. Publication requires a fresh CI run; a successful staging-only job does not constitute a release.
