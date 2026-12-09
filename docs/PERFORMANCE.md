# Performance / Производительность

[Home / Главная](../README.md) · [Installation](INSTALLATION.md) · [Configuration](CONFIGURATION.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Development](DEVELOPMENT.md) · [Performance](PERFORMANCE.md)

No live CPU/GPU/RAM/FPS numbers are claimed. Measure on a real Hyprland session, recording hardware, driver, resolution, scaling, refresh, distro, Quickshell and commit. Keep power profile and game scene fixed.

1. Record the Quickshell PID for this exact config using `start.sh --status`. Record its descendants and short-lived grim/Tesseract/helper processes (sample process tree and CPU every second; use pidstat or equivalent, including exited-child accounting where available).
2. Sum **PSS**, not RSS, from `/proc/<pid>/smaps_rollup` for related live processes; log RSS separately. Sample every second and report median, p95 and maximum. Track process creation and exit.
3. Measure 5 minutes each: idle OCR off; walking/playing; OCR on in a supported game with fixed banner scene; wardrobe open for each effects preset. Repeat 3 times, with identical baseline conditions. Measure a 60-minute run for memory trend and repeated wardrobe opening.
4. GPU: use vendor-appropriate per-process monitoring if supported (e.g. nvidia-smi pmon); otherwise report system-wide GPU utilization with and without Tux, not attributed VRAM. Record compositor load and limitations.
5. FPS: capture identical gameplay runs with Tux off/on (OCR off/on); report median and 1% low FPS/frame times. Do not use classifier microbenchmarks as full app metrics.

Timer review: motion uses the existing fixed step, world polling is state-dependent, life polling uses 1.5/5 s, mood writes only on change, shortcut repair every 30 s, OCR supervision every 500 ms with backoff. Preserve intervals unless a measured problem supports a change. OCR checks saved preferences before scanning; explicit diagnostics bypass the automatic switch.

## Методика измерений

Фактические показатели CPU, GPU, RAM и FPS пока не измерены. Используйте настоящий Hyprland, фиксируйте оборудование, драйверы, разрешение, масштабирование, частоту обновления, дистрибутив, Quickshell и коммит.

1. Получите PID Quickshell через `start.sh --status`. Учитывайте дочерние и короткоживущие процессы grim, Tesseract и помощники. Снимайте CPU каждую секунду (например, pidstat).
2. Суммируйте PSS связанных процессов из `/proc/<pid>/smaps_rollup`; RSS записывайте отдельно. Фиксируйте медиану, p95 и пик.
3. По три прогона по пять минут: простой без OCR, движение и игры, OCR в поддерживаемой игре с фиксированной сценой, открытый гардероб с каждым режимом эффектов. Отдельно — 60 минут для динамики памяти.
4. GPU: используйте доступный инструмент производителя для процессов или сравнивайте общую загрузку с Tux и без него. Не приписывайте общую VRAM приложению.
5. FPS: одинаковые игровые сцены с выключенным Tux, с Tux без OCR и с OCR. Сравнивайте медиану и 1% low FPS/время кадров. Микробенчмарк классификатора не характеризует всё приложение.

Интервалы физики сохранены; опрос мира зависит от состояния, life — 1,5/5 с, настроение записывается при изменении, сочетания проверяются раз в 30 с, OCR — каждые 500 мс с задержкой повторного запуска. Автоматический OCR учитывает сохранённые настройки; явная диагностика работает отдельно.
