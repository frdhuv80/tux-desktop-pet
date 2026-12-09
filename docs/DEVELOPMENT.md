# Development / Разработка

The source checkout contains runtime assets and developer tools. Ordinary installation does not require Pillow or CairoSVG. Keep original frames and prepared work/dance frames unchanged unless deliberately changing artwork.

- `wardrobe_art.py`, `anatomy.py`, `attachment.py`, `extra_attachments.py`: current atlas generator and pose helpers. SVG and source PNG pairs in art/ are reproducible inputs.
- `fit_outfits.py`, `motion_art.py`, `make_work.py`: legacy fitting and dance/work generators; retained for reproducibility. Do not run legacy generators over a release tree: they overwrite old inventory icons. Use a disposable checkout.
- `wardrobe_audit.py`: offline anatomical audit, contact sheets, and debug index generation.
- `WardrobeDebug.qml` and `anatomy_debug.js`: installed inspector; run `bash start.sh --wardrobe-debug`.

Use a separate Python environment with Pillow, CairoSVG, PySide6 for Qt tests, Node, Tesseract with eng/rus and DejaVu fonts. From the repository root:

```bash
python3 wardrobe_art.py
python3 wardrobe_audit.py --metadata-only
```

Only regenerate assets deliberately; check diffs, manifests and pixel fidelity before committing. The CI workflow is the authoritative full regression command list.

Future release process: commit the complete source tree first, create the archive from that exact commit (no overlay from another release), record the commit and SHA-256, test the archive, then create the tag at that commit and publish. Verify release assets by redownloading. Do not retag existing releases. v1.3.1 historically has a patch-source tag and full-package snapshot `6274cb679a76d92c6a23b25a2b3784ef807367d0`; see the release notes.

Русский: инструменты генерации и тестирования остаются в исходниках; обычной установке не нужны Pillow и CairoSVG. Старые генераторы запускайте только в отдельной копии. Инспектор доступен через `--wardrobe-debug`. Для будущих релизов архив, тег и проверенный коммит должны совпадать; старые теги не перемещать.
