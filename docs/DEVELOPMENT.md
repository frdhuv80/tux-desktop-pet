# Development / Разработка

[Home / Главная](../README.md) · [Installation](INSTALLATION.md) · [Configuration](CONFIGURATION.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Development](DEVELOPMENT.md) · [Performance](PERFORMANCE.md)

The source checkout contains runtime assets and developer tools. See [brand assets](media/BRANDING.md) for the editable SVG headers and social card. Ordinary installation does not require Pillow or CairoSVG. Keep original frames and prepared work/dance frames unchanged unless deliberately changing artwork.

- `wardrobe_art.py`, `anatomy.py`, `attachment.py`, `extra_attachments.py`: current atlas generator and pose helpers. SVG and source PNG pairs in art/ are reproducible inputs.
- `fit_outfits.py`, `motion_art.py`, `make_work.py`: legacy fitting and dance/work generators; retained for reproducibility. Do not run legacy generators over a release tree: they overwrite old inventory icons. Use a disposable checkout.
- `wardrobe_audit.py`: offline anatomical audit, contact sheets, and debug index generation.
- `WardrobeDebug.qml` and `anatomy_debug.js`: installed inspector; run `bash start.sh --wardrobe-debug`.

Use a separate Python environment with Pillow, CairoSVG, PySide6 for Qt tests, Node, Tesseract with eng/rus and DejaVu fonts. From the repository root:

```bash
python3 wardrobe_art.py
python3 wardrobe_audit.py --metadata-only
```

Only regenerate assets deliberately; check diffs, manifests and pixel fidelity before committing. The [regression workflow](../.github/workflows/post-release-audit.yml) is the full test command list.

Future release process: commit the complete source tree first, create the archive from that exact commit (no overlay from another release), record the commit and SHA-256, test the archive, then create the tag at that commit and publish. Verify release assets by redownloading. Do not retag existing releases. v1.3.1 historically has a patch-source tag and full-package snapshot `6274cb679a76d92c6a23b25a2b3784ef807367d0`; see [v1.3.1 release notes](history/RELEASE_NOTES.md).

## Разработка

В исходниках находятся runtime-ресурсы и инструменты разработки. Для обычной установки Pillow и CairoSVG не нужны. Исходные кадры и готовые анимации работы и танца сохраняются.

- `wardrobe_art.py`, `anatomy.py`, `attachment.py`, `extra_attachments.py` — генератор атласов и анатомические расчёты.
- `fit_outfits.py`, `motion_art.py`, `make_work.py` — исторические генераторы. Запускайте их только в отдельной копии: они могут перезаписать текущие иконки.
- `wardrobe_audit.py` — офлайн-проверка посадки и генерация отладочного индекса.
- `WardrobeDebug.qml`, `anatomy_debug.js` — инспектор, доступный через `bash start.sh --wardrobe-debug`.

Для генерации используйте отдельное Python-окружение с Pillow и CairoSVG; для тестов — PySide6, Node, Tesseract eng/rus и DejaVu. Команды выше запускаются из корня репозитория. Проверяйте изменения контрольных сумм и пиксельное совпадение при регенерации. Полный перечень тестов — в [CI](../.github/workflows/post-release-audit.yml).

Для будущих релизов создавайте архив из проверенного коммита, фиксируйте SHA-256, тестируйте архив, публикуйте тег на том же коммите и повторно скачивайте опубликованные файлы для проверки. Не перемещайте существующие теги. Историческое различие тега и полной сборки v1.3.1 описано в [Release Notes](history/RELEASE_NOTES.md).

## Bilingual release notes / Двуязычные описания релизов

For every future public release:

1. Prepare the full English notes for GitHub Releases and a faithful Russian translation in [RELEASES.ru.md](../RELEASES.ru.md), including installation commands, checks and known limitations. Keep the newest version first and add its table-of-contents entry.
2. Use a stable explicit anchor: `<a name="release-v1-3-6"></a>` for `v1.3.6` (replace dots in the tag with hyphens; preserve the prerelease suffix). Put the anchor directly before the version heading. Never change existing anchors.
3. Begin the English release body with `[English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.6) | [Русский](https://github.com/trinadcatyi/tux-desktop-pet/blob/main/RELEASES.ru.md#release-v1-3-6)`. In the Russian section, link directly to the original ZIP, release page, matching checksum file (if present) and English release. For patch packages, link the corresponding checksum separately.
4. Commit both descriptions before packaging; preserve the existing build, test, archive and checksum workflow. After uploading the draft, check that its English header, Russian section, links and assets agree; publish only after the usual integrity checks.
5. After publishing, run the [release language links workflow](../.github/workflows/release-language-links.yml) in `verify` mode, or run `python3 .github/scripts/release_language_links.py verify` from the repository root with an authenticated GitHub CLI. It checks existing published releases without writing to them. The optional `sync` mode only prepends the navigation line to release bodies, preserving the original text; it does not replace assets, retag, or edit application code. Immutable or explicitly protected releases are left unchanged and reported; the Russian document remains their navigation entry point.

Для каждого следующего публичного релиза подготовьте полное английское описание и точный русский перевод в [RELEASES.ru.md](../RELEASES.ru.md). Добавьте новую версию первой в оглавление и документ; используйте постоянный якорь по схеме выше. В начале английского описания разместите строку English | Русский, а в русском разделе — ссылки на оригинальный ZIP, страницу релиза, соответствующий файл SHA-256 (если есть) и английское описание. Ссылки на патч и его сумму указывайте отдельно.

Зафиксируйте описания до упаковки. Не меняйте существующие правила сборки, тестирования и контроля целостности. Перед публикацией проверьте черновик и двусторонние ссылки; после публикации запустите workflow в режиме `verify` или команду выше. Режим `sync` предназначен только для добавления языковой навигации к уже опубликованным описаниям; защищённые релизы не обходятся. Теги, архивы, контрольные суммы и статистика скачиваний не меняются.
