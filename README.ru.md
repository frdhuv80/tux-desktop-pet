<p align="center"><img src="docs/media/tux.png" alt="Tux" width="112"></p>

# Tux Desktop Pet · v1.3.1

**Bug Fix & Stability Update** — маленький пингвин Linux с гардеробом, мультяшной физикой и собственным характером.

[English](README.md) · [Русский](README.ru.md) · [Релизы](https://github.com/trinadcatyi/tux-desktop-pet/releases) · [Ошибки](https://github.com/trinadcatyi/tux-desktop-pet/issues)

![GitHub release](https://img.shields.io/github/v/release/trinadcatyi/tux-desktop-pet) ![License](https://img.shields.io/github/license/trinadcatyi/tux-desktop-pet) ![Platform](https://img.shields.io/badge/platform-Hyprland%20%2F%20Wayland-1698a5)

[Скачать v1.3.1](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.1) · [История изменений](CHANGELOG.md)

[![VirusTotal — 0 обнаружений](https://img.shields.io/badge/VirusTotal-0%20detections-brightgreen)](https://www.virustotal.com/gui/file/ff633f5a4873176f53de7f400a9350030527105459ba2d4b479dca286b797a7c?nocache=1) — по результату проверки полного ZIP v1.3.1, сообщённому автором проекта. Отсутствие обнаружений не гарантирует безопасность.

![Демонстрация кадров приложения](docs/media/demo.gif)

*Офлайн-демонстрация из настоящих спрайтов и атласов одежды; не запись работающего рабочего стола.*

## Возможности

- Ходит, бегает, карабкается, прыгает, спит, кувыркается, смеётся и стреляет лазерами.
- Играет с мячом, ловит рыбку, реагирует на курсор и поглаживание. Распознаёт игровые надписи через локальный OCR.
- Работает за ноутбуком в режиме Work Together и танцует под включённую музыку. Дополнительные реакции на батарею, терминал и режим компаньона.
- Темы Black Liquid Glass, OLED и Paper, три уровня эффектов, пять цветов акцента, поиск по гардеробу.
- 40 предметов в четырёх слотах (18 на голову, 8 на лицо, 9 на шею, 5 аудио), до 12 сохраняемых комплектов, предпросмотр анимаций.

![Все 40 предметов на исходных спрайтах](docs/media/wardrobe.png)

Демонстрационные материалы выше входят в скачиваемый архив и исходники, но не копируются в каталог запуска.

## Системные требования

Сеанс Hyprland Wayland, Bash, Python 3, Quickshell (`qs` или `quickshell`), `hyprctl`, `grim`, Tesseract с английским и русским словарями для стандартного OCR. Дополнительно: `playerctl` для музыки, `canberra-gtk-play` для звуков, Git для клонирования. Qt Quick и Qt Quick Controls требуются для панели, устанавливаются вместе с соответствующей средой Quickshell. Другие композиторы текущим кодом не поддерживаются.

**Arch Linux:** установите зависимости из настроенных репозиториев. Наличие пакетов зависит от системы; см. [поиск пакетов Arch](https://archlinux.org/packages/). Типовые имена: `python`, `quickshell`, `grim`, `tesseract`, `tesseract-data-eng`, `tesseract-data-rus`, `playerctl`. Сам Tux не опубликован в AUR. Установка зависимостей и приложения проверена в контейнере Arch.

**NixOS:** при обнаружении недостающих зависимостей скрипт запуска использует `nix-shell` и включённый `shell.nix` с Python, Quickshell, grim, Tesseract и словарями, playerctl. Запускайте внутри Hyprland. Установка зависимостей и приложения проверена в контейнере Nix.

## Установка и запуск

Скачайте `tux-desktop-pet-v1.3.1.zip` и `SHA256SUMS-full.txt` из файлов релиза. В каталоге загрузки:

```bash
sha256sum -c SHA256SUMS-full.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1.zip tux-extracted
cd tux-extracted/tux-desktop-pet
bash install.sh
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

Полный пакет устанавливается офлайн, без sudo, в `~/.local/share/tux-desktop-pet/`. Можно передать другой каталог в `install.sh`, изменив пути запуска. Установщик проверяет контрольные суммы кадров и гардероба до записи файлов.

**Обновление с v1.3 небольшим патчем:** скачайте `tux-desktop-pet-v1.3.1-patch.zip` и `SHA256SUMS.txt` из того же релиза. Понадобится ранее полученный локальный ZIP v1.3. Остановите Tux перед обновлением (если уже остановлен, пропустите первую команду).

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
sha256sum -c SHA256SUMS.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1-patch.zip tux-1.3.1-patch
bash tux-1.3.1-patch/update.sh "$PWD/tux-desktop-pet-v1.3.zip"
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

Для новой установки используйте полный ZIP выше, а не автоматически созданный GitHub Source code ZIP: тег сохранён как исходный снимок патча. При обновлении полным ZIP сначала остановите Tux. Настройки и пользовательские словари сохраняются.

## Управление

| Действие | Управление |
|---|---|
| Погладить | ЛКМ / ПКМ по Tux |
| Переместить или бросить | ЛКМ, перетащить и отпустить |
| Гардероб и настройки | Super + Alt + A |
| Мяч | Super + Alt + B |
| Рыбка | Super + Alt + F |
| Бросить игрушку | ЛКМ, перетащить и отпустить |

В обновлении реализована обработка Delete при наведении на свободный мяч; требуется проверка доставки клавиши в реальном Hyprland. Новая игрушка заменяет предыдущую. Скрипт запуска пытается зарегистрировать A/B/F в текущем сеансе, не перезаписывая чужие сочетания. Для постоянных настроек добавьте один подходящий формат и удалите дублирующие или устаревшие записи Tux.

Hyprlang (`hyprland.conf`):

```ini
bind = SUPER ALT, A, exec, bash ~/.local/share/tux-desktop-pet/start.sh --wardrobe
bind = SUPER ALT, B, exec, bash ~/.local/share/tux-desktop-pet/start.sh --toy ball
bind = SUPER ALT, F, exec, bash ~/.local/share/tux-desktop-pet/start.sh --toy fish
exec-once = bash ~/.local/share/tux-desktop-pet/start.sh
```

Lua (для версий Hyprland с Lua-конфигурацией):

```lua
hl.bind("SUPER + ALT + A", hl.dsp.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh --wardrobe"))
hl.bind("SUPER + ALT + B", hl.dsp.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh --toy ball"))
hl.bind("SUPER + ALT + F", hl.dsp.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh --toy fish"))
hl.on("hyprland.start", function()
  hl.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh")
end)
```

Используйте только одну запись автозапуска. Перезагрузите конфигурацию Hyprland после редактирования сочетаний.

## Гардероб и настройки

Откройте **Tux Studio** сочетанием `Super + Alt + A`. Гардероб и настройки собраны в четырёх вкладках.

### Гардероб

<p align="center"><img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/04-wardrobe.png" alt="Предпросмотр гардероба Tux Studio" width="760"></p>

- **40 аксессуаров:** 18 головных уборов, 8 очков, 9 шейных и 5 аудиоаксессуаров.
- Сочетайте по одному предмету из каждого слота. Новый предмет заменяет только свой слот, повторное нажатие снимает надетый аксессуар.
- Поиск и фильтры по каталогу, анимированная примерочная и сохранение до 12 именованных образов.
- Предпросмотр движений, карабканья, сна и других анимаций прямо в панели.

### Настройки

| Вкладка | Возможности |
|---|---|
| **Behaviour** | Музыка, работа за ноутбуком, взаимодействие с курсором, второй пингвин, игровые реакции, терминал, батарея, звуки, производительность. |
| **Displays** | Текущий монитор и необязательное перемещение между мониторами в состоянии покоя. |
| **Appearance** | Три темы, три уровня эффектов и пять акцентных цветов. |

| Black Liquid Glass | OLED | Paper |
| :---: | :---: | :---: |
| <img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-dark.png" alt="Предпросмотр Black Glass" width="270"> | <img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-oled.png" alt="Предпросмотр OLED" width="270"> | <img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-light.png" alt="Предпросмотр Paper" width="270"> |
| Полупрозрачная тёмная тема | Глубокий чёрный без прозрачности | Тёплая светлая тема |

Доступны режимы **Performance**, **Balanced** и **Ultra Glass**, а также золотой, голубой, мятный, розовый и фиолетовый акценты. Эффекты Ultra Glass применяются к теме Black Glass.

*Предпросмотры панели взяты из файлов релиза, это не запись работающего Hyprland.*

Образы и настройки сохраняются локально в `${XDG_CONFIG_HOME:-$HOME/.config}/tux-desktop-pet/life.json`.

## OCR и терминал

Автоматический OCR ограничен активными поддерживаемыми игровыми окнами. Снимки обрабатывают локальные grim и Tesseract. В установленном `games.json` можно добавить классы окон и области (`[x,y,width,height]` в долях окна):

```json
{"languages":["eng","rus"],"game_window_classes":["my-game"],"game_regions":{"my-game":[0.1,0.1,0.8,0.5]}}
```

Точный класс окна показывает `hyprctl -j clients`. Добавляйте реальные игровые надписи по одной строке в `[win]` или `[loss]` установленного `outcomes.txt`. После правок перезапустите Tux. Можно выбрать установленные языки через `TUX_OCR_LANGS=eng+rus`. Не добавляйте неоднозначные командные результаты без контекста. Автоматический OCR отключается в Behaviour.

Реакции на терминал передаются явно, без чтения истории команд. Например:

```bash
tuxrun() {
  local rc=0
  "$@" || rc=$?
  bash "$HOME/.local/share/tux-desktop-pet/start.sh" --terminal "$rc"
  return "$rc"
}
```

## Обслуживание

| Параметр | Назначение |
|---|---|
| `--version` | Версия |
| `--status` | Список экземпляров Quickshell для конфигурации |
| `--stop` | Остановить эту конфигурацию |
| `--restart` | Перезапустить |
| `--demo` | Демонстрация игровых реакций |
| `--check` | Диагностика захвата экрана и OCR |
| `--wardrobe` | Гардероб |
| `--wardrobe-debug` | Отдельный инспектор кадров и креплений |
| `--toy ball` / `--toy fish` | Создать игрушку |
| `--terminal STATUS` | Передать код завершения команды |

Передавайте параметр в `bash ~/.local/share/tux-desktop-pet/start.sh`.

**Обновление:** остановите старую версию, распакуйте новый ZIP в отдельный каталог и запустите его установщик. Словари, настройки и комплекты сохраняются; новые образцы словарей записываются как `.dist`. При установке из полного репозитория получите теги и переключитесь на нужную проверенную версию. Не смешивайте ассеты разных версий.

**Удаление:**

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
bash ~/.local/share/tux-desktop-pet/uninstall.sh
```

Удаляются только зарегистрированные файлы установки; настройки и словари остаются. Уберите вручную добавленные сочетания и автозапуск отдельно. Перед удалением каталога настроек создайте резервную копию.

## Диагностика

- Зависимости: `command -v qs quickshell python3 grim hyprctl tesseract`; достаточно одного имени Quickshell. Проверьте словари через `tesseract --list-langs`.
- Старая версия: проверьте `start.sh --version` в установленном каталоге, остановите старые экземпляры, установите из свежей распаковки, исключите дублирование автозапуска.
- Нет реакций: запустите `start.sh --check` внутри Hyprland. Диагностика может захватывать весь монитор; отсутствие события без надписи нормально. `grim /tmp/tux-check.png` помогает проверить захват; после проверки удалите снимок.
- Конфликт клавиш: проверьте A/B/F через `hyprctl -j binds`. Чужие сочетания намеренно не заменяются.
- Неверная посадка одежды: используйте `--wardrobe-debug`, укажите предмет, анимацию, кадр и направление.
- В Issues укажите дистрибутив, версии Quickshell/Hyprland, мониторы и шаги воспроизведения. Удаляйте личные сведения из логов.

## Конфиденциальность, лицензия и статус

OCR работает локально; в проверенном коде не обнаружена реализация телеметрии. При отсутствии оригинальных кадров установщик может загрузить проверенный старый архив. См. [конфиденциальность](PRIVACY.md) и [безопасность](SECURITY.md).

Код проекта: [MIT](LICENSE). Для старых ассетов Fluent действует отдельная атрибуция MIT; происхождение и права распространения оригинальных спрайтов ещё не подтверждены. См. [атрибуцию](ASSET_CREDITS.md). По словам автора проекта, кадры созданы в ChatGPT с визуальным референсом из Reddit; независимое юридическое подтверждение прав не заявляется.

Живой Hyprland/Quickshell, GPU и FPS не проверены независимо; установка в контейнерах Arch и Nix прошла успешно. См. [историю изменений](CHANGELOG.md) и [участие в проекте](CONTRIBUTING.md).
