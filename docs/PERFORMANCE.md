# Performance / Производительность

No live CPU/GPU/RAM/FPS numbers are claimed. Measure on a real Hyprland session, recording hardware, driver, resolution, scaling, refresh, distro, Quickshell and commit. Keep power profile and game scene fixed.

1. Record the Quickshell PID for this exact config using `start.sh --status`. Record its descendants and short-lived grim/Tesseract/helper processes (sample process tree and CPU every second; use pidstat or equivalent, including exited-child accounting where available).
2. Sum **PSS**, not RSS, from `/proc/<pid>/smaps_rollup` for related live processes; log RSS separately. Sample every second and report median, p95 and maximum. Track process creation and exit.
3. Measure 5 minutes each: idle OCR off; walking/playing; OCR on in a supported game with fixed banner scene; wardrobe open for each effects preset. Repeat 3 times, with identical baseline conditions. Measure a 60-minute run for memory trend and repeated wardrobe opening.
4. GPU: use vendor-appropriate per-process monitoring if supported (e.g. nvidia-smi pmon); otherwise report system-wide GPU utilization with and without Tux, not attributed VRAM. Record compositor load and limitations.
5. FPS: capture identical gameplay runs with Tux off/on (OCR off/on); report median and 1% low FPS/frame times. Do not use classifier microbenchmarks as full app metrics.

Timer review: motion uses the existing fixed step, world polling is state-dependent, life polling uses 1.5/5 s, mood writes only on change, shortcut repair every 30 s, OCR supervision every 500 ms with backoff. Preserve intervals unless a measured problem supports a change. OCR checks saved preferences before scanning; explicit diagnostics bypass the automatic switch.

Русский: измеряйте все процессы и PSS, CPU в простое/движении/OCR, память с гардеробом, GPU и FPS в одинаковых условиях. Повторяйте замеры, фиксируйте медиану, p95, пик и длительный тренд. Без реального сеанса показатели не заявляются.
