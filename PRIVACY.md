# Privacy / Конфиденциальность

Tux does not implement analytics, advertising, accounts, or telemetry. The application uses the local Hyprland compositor for window geometry, application classes and pointer coordinates. Work Together uses the focused application class, not typing or terminal history.

Automatic game recognition uses grim to capture the focused supported game window (or a configured crop) and passes the image to local Tesseract through subprocess pipes. It does not deliberately store screenshots or upload them. Only the recognized win/loss event is sent to the local UI. Disable Game recognition (OCR) in Behaviour to stop automatic recognition; a capture or subprocess already underway may take a short time to finish. Explicit diagnostic `--check` may capture entire monitors, and manual `--image` processes a file you choose. These commands are separate from the automatic switch. Screen content can contain private information: enable OCR only when comfortable with local screen capture.

Settings and mood are stored under `${XDG_CONFIG_HOME:-$HOME/.config}/tux-desktop-pet/`. Local runtime messages include toy coordinates, wardrobe events and explicitly supplied terminal exit-status categories. No command text or keystrokes are collected. Music status is obtained via local MPRIS.

The installer can download the verified original frame archive from GitHub. Legacy weather preferences are ignored; weather is not implemented. Updates are installed manually. No background update download or installation is implemented in this build.

Remove local settings/cache and runtime files if you want to reset data; see [Configuration](docs/CONFIGURATION.md) for paths. Other software, such as system package managers, GitHub and the compositor, follows its own privacy policy.

## Конфиденциальность

Tux не использует аналитику, рекламу, аккаунты и телеметрию. Для геометрии окон, классов приложений и координат указателя используются локальные данные Hyprland. Work Together учитывает класс активного приложения, а не ввод с клавиатуры.

Автоматическое распознавание захватывает поддерживаемое активное игровое окно через grim и обрабатывает снимок локально в Tesseract через каналы процессов. Снимки не сохраняются намеренно и не отправляются; интерфейс получает только событие победы или поражения. Отключение Game recognition в Behaviour прекращает новые автоматические захваты после завершения текущего цикла. Явная диагностика `--check` может захватывать весь монитор; `--image` обрабатывает выбранный файл. Эти команды работают отдельно.

Настройки и настроение сохраняются в `${XDG_CONFIG_HOME:-$HOME/.config}/tux-desktop-pet/`. Локальные сообщения содержат координаты игрушек, события гардероба и явно переданные категории завершения команд. История команд и нажатия клавиш не записываются. Музыка определяется через локальный MPRIS.

Полный ZIP включает оригинальные кадры; установщик может скачать проверенный по SHA-256 архив кадров при их отсутствии. Погода отключена, старые настройки игнорируются. Обновления устанавливаются вручную, фоновой загрузки обновлений нет.

Для сброса удалите локальные настройки и кэш; пути приведены в [настройках](docs/CONFIGURATION.md). У сторонних системных инструментов и GitHub собственные политики конфиденциальности.

These statements describe the inspected source and tests, not a live network trace. / Описание основано на исходном коде и тестах, а не на трассировке сети в живом сеансе.
