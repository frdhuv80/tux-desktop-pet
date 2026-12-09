# Contributing

Report reproducible bugs through [GitHub Issues](https://github.com/trinadcatyi/tux-desktop-pet/issues). Include the installed version, distro, Hyprland and Quickshell versions, monitor setup, steps and expected/actual behaviour. Remove private screen contents and logs before sharing.

For code changes, create a separate branch. Preserve original animation assets and physics unless the change explicitly requires them. Run the [regression workflow](.github/workflows/post-release-audit.yml) test commands from the repository root. Use Pillow and CairoSVG for asset work, PySide6 for the Qt tests, Node for JS tests, and Tesseract with English/Russian and DejaVu fonts for OCR integration. See [developer guide](docs/DEVELOPMENT.md) and the regression workflow for commands. Mocked IPC or offscreen rendering is not a substitute for testing the app in Hyprland.

Do not commit release ZIPs, credentials or screenshots containing personal data. Include source/provenance for new artwork. See [SECURITY.md](SECURITY.md) for private vulnerability reports.
