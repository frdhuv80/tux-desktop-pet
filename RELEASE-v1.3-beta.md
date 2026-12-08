## v1.3 — Performance Beta 1

**Pre-release:** automated regression checks passed before packaging. Interactive behavior in a real Hyprland session and actual AUR installation still need testing. v1.2.1 remains the stable version.

- 113 exact game-window aliases plus automatic Steam game-class detection; actual game banners may vary.
- Optional per-game OCR crop in games.json; full game window remains the default.
- Passive animations can be interrupted by results; active physics and toys retain priority.
- Bounded reaction queue, focus-switch deduplication and recovery from malformed configuration.
- Arch PKGBUILD recipe in the development branch (not published to AUR).
- Original sprite frames verified against the existing SHA-256 manifest.

Download tux-desktop-pet.zip and install as usual. To test without replacing the stable installation, extract the archive into a separate directory and run bash start.sh there. Existing XDG config overrides may still apply. Stop any other Tux instance first.

## Русский

**Тестовый релиз.** Автоматические проверки пройдены, но живой запуск в Hyprland и установка через AUR ещё не проверены. Стабильной остаётся версия 1.2.1.

- 113 классов игровых окон и автоматическое обнаружение Steam-игр.
- Настраиваемая область OCR для каждой игры, по умолчанию всё окно.
- Реакции прерывают пассивные анимации, не отменяя активную физику и игрушки.
- Ограниченная очередь, защита от повторных событий при смене окна и восстановление при повреждённом конфиге.
- PKGBUILD в тестовой ветке; пакет в AUR ещё не опубликован.
- Оригинальные кадры проверены по SHA-256.

Для тестирования без замены стабильной версии распакуйте ZIP в отдельную папку и запустите bash start.sh. Перед запуском остановите другую копию Тукса. Пользовательские XDG-настройки могут применяться к обеим версиям.
