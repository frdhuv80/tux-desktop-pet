# Artwork credits

- Additional artwork: Microsoft Fluent Emoji 3D PNGs, copyright Microsoft Corporation, MIT. Exact source revision and license in [art/README.md](art/README.md) and [art/LICENSE](art/LICENSE). Fitted clothing is derived from those images by fit_outfits.py.
- Original pet animation frames (v38): according to the project maintainer, these images were generated using ChatGPT specifically for Tux Desktop Pet. The frames are preserved byte-for-byte from the project's v1.2 archive and listed in `frames.sha256`. This provenance statement is not a grant of third-party rights. The maintainer confirms that an image from Reddit was used as a visual reference when generating the original frames through ChatGPT. The identity and license of that reference have not been independently established. OpenAI's [Terms of Use](https://openai.com/policies/terms-of-use/) assign OpenAI's rights in output to the user to the extent permitted by law, but do not clear third-party input or output rights. The exact generation-date terms have not been independently established. No change to the original artwork or animation is made by v1.3.1.
- Work animation: make_work.py derives frames from the existing pet sprite and draws a laptop. Its underlying sprite has the same provenance limitation.
- AI-generated promotional mockups are not application assets and should not be represented as live screenshots.

- motion_art.py derives transparent clothing layers and dance frames from the existing original frames and fitted Fluent PNGs. The original sprite provenance limitation still applies.

- attachment.py uses original vector-style glasses, headphone and scarf geometry; headwear and bow tie retain the licensed Fluent PNG artwork. The underlying pet frames are unchanged.

- 1.6 wardrobe: `wardrobe_art.py` generates original shaded SVG artwork specific to this project's pose overlay system. SVG sources and a reproducible compositor are included. The new runtime overlays use these assets, not the legacy Fluent emoji artwork. Prior credits remain for the legacy inputs retained in the archive.

## Code license and artwork provenance

The project's MIT license applies to its original source code. It does not automatically license third-party images, reference artwork, or AI-generated output; separately credited resources retain their own applicable terms. The maintainer's statement establishes the reported method of creation, not the scope of permission to redistribute the resulting images.

The v1.2 release description and its English/Russian README were inspected: they describe mechanics but do not identify the upstream sprite author or a redistribution license. No LICENSE file was found at that historical tag. The preserved frame checksums establish identity, not permission. The maintainer has requested distribution of the unchanged generated frames in the full v1.3.1 package, alongside a code-only patch. This records the maintainer's instructions and does not represent independent legal clearance or an assertion about the reference image's license. The existing release history remains untouched.
