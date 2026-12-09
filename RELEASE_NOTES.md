# Tux Desktop Pet v1.3 — Massive Update

A major evolution of Tux Desktop Pet: a refined wardrobe, a more expressive desktop companion and a more robust installation and runtime setup.

This release package preserves the approved Fit & Runtime development build. Live compositor verification remains outstanding.

## Highlights

- A redesigned wardrobe with Black Liquid Glass, OLED and Paper themes, search, fitting previews, effect levels and five accent colours.
- 40 accessories: 18 headwear, 8 eyewear, 9 neckwear and 5 audio items. Four independent slots; up to 12 saved outfits.
- Per-pose attachment maps for 599 poses in 29 groups and checksum-verified texture atlases. Deeper headwear placement and specific Climb and Sleep fitting corrections.
- Original Tux proportions, choreography and physics retained in the release packaging. No claim of newly drawn or additional unique animation frames in this pass.
- Play with a ball and fish, pet or throw Tux, watch game reactions, lasers, dance, sleep and laptop work. Optional desktop signals and local terminal exit-status reactions.

## Interface & wardrobe

![Wardrobe](https://github.com/trinadcatyi/tux-desktop-pet/raw/refs/tags/v1.3/docs/media/wardrobe.png)

![Packaged sprite sampler](https://github.com/trinadcatyi/tux-desktop-pet/raw/refs/tags/v1.3/docs/media/demo.gif)

The images are generated from the actual sprite and atlas files, not live Hyprland captures. No new UI screenshot is claimed.

## Runtime, fixes & stability

The development series improved attachment placement and frame synchronization, atlas caching, focused-window OCR and configurable crops, worker recovery and subprocess timeouts. The launcher supports `qs` and `quickshell`, management commands, automatic A/B/F registration that preserves unrelated shortcuts, and an optional Nix shell fallback. The installer verifies frame/wardrobe manifests and keeps user dictionaries and preferences on update.

No CPU/GPU or FPS improvement percentage is claimed; live latency remains to be measured. Snowball projectiles and Delete-to-remove-ball are absent in the supplied build.

## Install / update

Download the matching `tux-desktop-pet-v1.3.zip` and `SHA256SUMS.txt`. Stop the old instance before updating. Extract to a fresh folder, run `install.sh`, and launch `~/.local/share/tux-desktop-pet/start.sh`. Existing settings and custom phrases are retained. See [README](https://github.com/trinadcatyi/tux-desktop-pet/blob/v1.3/README.md) for complete commands, dependencies and autostart examples, or [Русский README](https://github.com/trinadcatyi/tux-desktop-pet/blob/v1.3/README.ru.md).

```bash
sha256sum -c SHA256SUMS.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.zip tux-extracted
cd tux-extracted/tux-desktop-pet
bash install.sh
bash ~/.local/share/tux-desktop-pet/start.sh
```

## Downloads

| Asset | Purpose |
|---|---|
| `tux-desktop-pet-v1.3.zip` | Complete offline package with source, sprites, atlases and installer |
| `SHA256SUMS.txt` | SHA-256 of the matching ZIP |

## Known issues / verification

- Hyprland/Quickshell integration, Arch/NixOS installation, live GPU/FPS and the complete desktop visual experience were not independently reproduced in the release preparation environment.
- The original sprite redistribution terms remain unverified (see [ASSET_CREDITS.md](https://github.com/trinadcatyi/tux-desktop-pet/blob/v1.3/ASSET_CREDITS.md)); do not treat the project's MIT license as proof of third-party asset rights.
- See the [verification report](https://github.com/trinadcatyi/tux-desktop-pet/blob/v1.3/RELEASE_VERIFICATION.md) for test scope and remaining limitations.

Previous stable release: [v1.2.1](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.2.1). [Full changelog](https://github.com/trinadcatyi/tux-desktop-pet/compare/v1.2.1...v1.3).

---

## Русский

**Massive Update** — крупное обновление Tux Desktop Pet: переработанный гардероб, темы Black Liquid Glass, OLED и Paper, поиск, предпросмотр, 40 предметов в четырёх слотах и до 12 сохранённых комплектов.

Система одежды использует 599 поз в 29 группах, индивидуальную калибровку и проверенные атласы. Доработаны посадка головных уборов, Climb и Sleep, кеширование и управление процессами OCR. Сохранены исходные пропорции, хореография и мультяшная физика. Игры с мячом и рыбкой, лазеры, локальное распознавание игровых надписей, танцы, ноутбук и сон остаются в проекте.

Установщик проверяет целостность ассетов, сохраняет пользовательские словари и настройки. Лаунчер поддерживает управление экземпляром и сочетания A/B/F без перезаписи чужих клавиш. Инструкции по установке, обновлению и диагностике — в [русском README](https://github.com/trinadcatyi/tux-desktop-pet/blob/v1.3/README.ru.md).

Живой Hyprland, GPU/FPS и установка на Arch/NixOS отдельно не проверены. Снежки и удаление мяча клавишей Delete отсутствуют в исходной сборке. Права распространения части исходных спрайтов требуют подтверждения. Проверки и известные ограничения приведены в отчёте подготовки релиза.
