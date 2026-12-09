# Changelog

## v1.3.5 — Window Fix

- Ignore covered windows when a fullscreen or maximized window obscures them, preventing invisible platforms, floating wet edges and snow accumulation on hidden windows.
- Preserve ordinary window platforms, the existing weather modes, wardrobe and movement.
- Add regression coverage for fullscreen, maximized, scaled monitors and workspace transitions.

## v1.3.4 — Weather Update

- Local desktop weather: snow, rain, sun and off, selectable in Tux Studio.
- Fluffy snow accumulates on eligible window tops and along the bottom edge, then melts when switched off.
- Rain creates puddle ripples, upward spray and wet window edges; sunshine adds animated rays and the original sand texture.
- Performance, Balanced and Ultra settings control the particle budget; static sunshine needs no weather simulation timer.
- Asynchronously preload the wardrobe, hide immediately when closing and watch fallback shortcut events independently of life polling.
- Weather preferences persist locally. Installer and uninstaller include the weather module and assets.
- Preserve the 40 public accessories, Caps Fix, original sprites and motion.

## v1.3.3 — Caps Fix

- Reduced the black cap, white cap and varsity baseball cap width by 16% and height by 32%.
- Rebuilt their overlays for all 599 poses while preserving anatomical attachment and mirroring.
- Other accessories, original character frames and movement remain unchanged.

## v1.3.2 — Wardrobe & Interaction Fixes

- Recalibrated all 40 accessories for the existing pose set, including Climb shoulder and neck occlusion.
- More consistent hat, lens, neckwear and headphone proportions; refined material shading.
- Immediate airborne re-grab and full first pointer velocity sample; ground click-to-pet behaviour retained.
- Original character frames and movement engine retained.
- Rebuilt the anatomy inspector index from the current atlas data.

### Repository cleanup

- Shorter bilingual README; detailed guides and historical reports moved to `docs/`.
- Retired unused weather settings and old fitted PNGs; legacy saved weather keys are ignored.
- Runtime-only installation with the frame inspector retained; development tools and legacy generator inputs remain in source.
- Uninstall ownership validation and disabled-OCR regression coverage.
- No changes to original frames, physics, themes, wardrobe catalog or retained artwork. Published releases and tags remain unchanged.

## v1.3.1 — Bug Fix & Stability Update

- Reject invalid zero/negative-height window platforms.
- Prevent ball pickup during dragging, preserve catching a raised fish, reset stale pursuit on toy replacement, ignore obsolete drag callbacks.
- Add a scoped Delete handler for a hovered loose ball; live compositor key routing remains unverified.
- Detect duplicate, conflicting and stale A/B/F bindings without overwriting other applications' shortcuts.
- Fix vertically misplaced fitting room and overflow of long equipped-item labels without changing the visual design.
- Retire obsolete release workflows and extend read-only regression CI.
- Original sprites, accessory catalog, themes and physics parameters unchanged.

Distribution: full offline ZIP and a separate small code-only patch. Arch and Nix container checks passed; live Hyprland and GPU measurements remain unverified. See [artwork credits](ASSET_CREDITS.md).

## v1.3 — Massive Update

Based on the internal 1.6.3 Fit & Runtime build. Internal preview numbering is separate from public release versions.

- Black Liquid Glass, OLED and Paper themes; wardrobe navigation, search, previews, onboarding and appearance options.
- 40 accessories across four mutually exclusive slots; up to 12 saved outfits. Per-pose atlas mapping and individual attachment calibration, including deeper headwear placement and Climb/Sleep adjustments.
- Work/laptop, dance, local desktop signals and optional companion. Original physics, character proportions and original animation assets retained in this packaging pass.
- Game-window OCR with region configuration, custom result phrases and bounded subprocess execution; recovery after worker exit.
- Improved startup, shortcut registration, Unicode/space-containing paths, configuration preservation, uninstall and runtime diagnostics.
- Updated bilingual documentation and integrity-checked offline installer.

Known limitations: no live compositor or GPU verification in the release preparation environment; snowball projectiles and Delete-to-remove-ball are absent in the supplied build. Original sprite redistribution provenance remains unresolved. See [artwork credits](ASSET_CREDITS.md) and [privacy](PRIVACY.md).

## Earlier releases

See the [existing GitHub releases](https://github.com/trinadcatyi/tux-desktop-pet/releases) for the preserved publication history.
