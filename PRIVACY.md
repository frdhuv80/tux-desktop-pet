# Privacy / Конфиденциальность

Tux does not implement analytics, advertising, accounts, or telemetry. The application uses the local Hyprland compositor for window geometry, application classes and pointer coordinates. Work Together uses the focused application class, not typing or terminal history.

Automatic game recognition uses grim to capture the focused supported game window (or a configured crop) and passes the image to local Tesseract through subprocess pipes. It does not deliberately store screenshots or upload them. Only the recognized win/loss event is sent to the local UI. Disable Game screen recognition (OCR) in Behaviour to stop automatic recognition; a capture or subprocess already underway may take a short time to finish. Explicit diagnostic `--check` may capture entire monitors, and manual `--image` processes a file you choose. These commands are separate from the automatic switch. Screen content can contain private information: enable OCR only when comfortable with local screen capture.

Settings, mood and optional weather cache are stored under `${XDG_CONFIG_HOME:-$HOME/.config}/tux-desktop-pet/`. Local runtime messages include toy coordinates, wardrobe events and explicitly supplied terminal exit-status categories. No command text or keystrokes are collected. Music status is obtained via local MPRIS.

The installer can download the verified original frame archive from GitHub. Optional automatic weather sends manually supplied latitude and longitude to Open-Meteo (HTTPS); it is off by default, does not automatically look up your location, and caches results for 30 minutes. The provider receives normal network connection information. Updates are installed manually. No background update download or installation is implemented in this build.

Remove local settings/cache and runtime files if you want to reset data; see the README for paths. Other software, such as system package managers, GitHub and the compositor, follows its own privacy policy.

## Кратко по-русски
OCR обрабатывает игровые снимки локально; его можно выключить в Behaviour. Снимки не отправляются в облако. Диагностика --check может захватывать целый монитор. История команд и нажатия клавиш не записываются. Погода по заданным координатам — необязательная сетевая функция. Установка и ручная проверка обновлений могут обращаться к GitHub.

Release preparation note: the reviewed build has no automatic update downloader or telemetry endpoint. The documented optional weather endpoint is present in `life.py`; the installer retains a checksum-pinned GitHub fallback for missing original frames. The full prepared ZIP includes those frames. This is a source inspection, not a network trace of a live compositor session.
