# Troubleshooting

[Home / Главная](../README.md) · [Installation](INSTALLATION.md) · [Configuration](CONFIGURATION.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Development](DEVELOPMENT.md) · [Performance](PERFORMANCE.md)

- Missing dependencies: run `command -v qs quickshell python3 grim hyprctl tesseract`; either Quickshell executable name is sufficient. Run `tesseract --list-langs` and ensure the selected dictionaries exist.
- Old version: run `start.sh --version` at the installed path, stop old instances, install from a fresh extraction and avoid duplicate autostarts.
- Missing reactions: run `start.sh --check` from the active Hyprland session. This diagnostic can capture whole monitors; “no event” is normal without a result banner. `grim /tmp/tux-check.png` can help isolate capture errors; remove the diagnostic image afterwards.
- Shortcut conflict: use `hyprctl -j binds` and check A/B/F. The launcher deliberately preserves unrelated shortcuts.
- Incorrect clothing: use `--wardrobe-debug` and record the item, animation, frame and direction.
- Report your distro, Quickshell/Hyprland versions, monitor layout and reproducible steps in [Issues](https://github.com/trinadcatyi/tux-desktop-pet/issues). Redact private data.

---

# Диагностика

- Зависимости: `command -v qs quickshell python3 grim hyprctl tesseract`; достаточно одного имени Quickshell. Проверьте словари через `tesseract --list-langs`.
- Старая версия: проверьте `start.sh --version` в установленном каталоге, остановите старые экземпляры, установите из свежей распаковки, исключите дублирование автозапуска.
- Нет реакций: запустите `start.sh --check` внутри Hyprland. Диагностика может захватывать весь монитор; отсутствие события без надписи нормально. `grim /tmp/tux-check.png` помогает проверить захват; после проверки удалите снимок.
- Конфликт клавиш: проверьте A/B/F через `hyprctl -j binds`. Чужие сочетания намеренно не заменяются.
- Неверная посадка одежды: используйте `--wardrobe-debug`, укажите предмет, анимацию, кадр и направление.
- В [Issues](https://github.com/trinadcatyi/tux-desktop-pet/issues) укажите дистрибутив, версии Quickshell/Hyprland, мониторы и шаги воспроизведения. Удаляйте личные сведения из логов.
