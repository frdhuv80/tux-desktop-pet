# Artwork credits

- Additional artwork: Microsoft Fluent Emoji 3D PNGs, copyright Microsoft Corporation, MIT. Exact source revision and license in [art/README.md](art/README.md) and [art/LICENSE](art/LICENSE). Fitted clothing is derived from those images by fit_outfits.py.
- Original pet animation frames: preserved byte-for-byte from this project's v1.2 archive, listed in frames.sha256. The upstream authorship and redistribution terms for every original sprite have not yet been independently established. The repository's MIT license alone does not establish third-party asset rights. Verify original provenance before public distribution.
- Work animation: make_work.py derives frames from the existing pet sprite and draws a laptop. Its underlying sprite has the same provenance limitation.
- AI-generated promotional mockups are not application assets and should not be represented as live screenshots.

- motion_art.py derives transparent clothing layers and dance frames from the existing original frames and fitted Fluent PNGs. The original sprite provenance limitation still applies.

- attachment.py uses original vector-style glasses, headphone and scarf geometry; headwear and bow tie retain the licensed Fluent PNG artwork. The underlying pet frames are unchanged.

- 1.6 wardrobe: `wardrobe_art.py` generates original shaded SVG artwork specific to this project's pose overlay system. SVG sources and a reproducible compositor are included. The new runtime overlays use these assets, not the legacy Fluent emoji artwork. Prior credits remain for the legacy inputs retained in the archive.

## v1.3.1 publication gate

The v1.2 release description and its English/Russian README were inspected: they describe mechanics but do not identify the upstream sprite author or a redistribution license. No LICENSE file was found at that historical tag. The preserved frame checksums establish identity, not permission. No new distributable archive or stable release is authorized until the provenance and applicable redistribution terms are documented. The existing release history remains untouched.
