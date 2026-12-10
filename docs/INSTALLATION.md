# Installation and maintenance

[Home / Главная](../README.md) · [Installation](INSTALLATION.md) · [Configuration](CONFIGURATION.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Development](DEVELOPMENT.md) · [Performance](PERFORMANCE.md)

## Requirements

A Hyprland Wayland session; Bash, Python 3, Quickshell (`qs` or `quickshell`), `hyprctl`, `grim`, and Tesseract with English/Russian dictionaries for the default OCR configuration. Optional: `playerctl` for music, `canberra-gtk-play` for sound, Git for source checkout. Qt/QML modules are supplied by the Quickshell installation; the panel uses Qt Quick and Qt Quick Controls. Other compositors are not supported by the current implementation.

**Arch Linux:** install the required tools from your configured repositories. Package availability varies; see the [Arch package search](https://archlinux.org/packages/) for Quickshell and Tesseract. The project itself is not published on AUR. Typical package names: `python`, `quickshell`, `grim`, `tesseract`, `tesseract-data-eng`, `tesseract-data-rus`, `playerctl`. Dependency installation and app install/uninstall passed in an Arch container.

**NixOS:** the included `shell.nix` provides Python, Quickshell, grim, Tesseract dictionaries and playerctl through `nix-shell` when the launcher detects missing dependencies. Run within Hyprland. Dependency setup and app install/uninstall passed in a Nix container.

## Install and run

Paste this command into Bash, Zsh or Fish. Stop any running Tux first when upgrading; curl and sha256sum are required.

```bash
bash -ec '
base="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.5"
work="$(mktemp -d)"
cd "$work"
curl -fL --retry 3 -O "$base/tux-desktop-pet-v1.3.5.zip"
curl -fL --retry 3 -O "$base/SHA256SUMS-full.txt"
sha256sum -c SHA256SUMS-full.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.5.zip extracted
cd extracted/tux-desktop-pet
bash install.sh
bash "$HOME/.local/share/tux-desktop-pet/start.sh" --version
bash "$HOME/.local/share/tux-desktop-pet/start.sh"
'
```

The full package installs offline to `~/.local/share/tux-desktop-pet/` without sudo. To use a different directory, pass it to `install.sh`; adjust all launcher paths accordingly. The installer validates both sprite and wardrobe manifests before writing.

**Small patch for existing v1.3 users:** download `tux-desktop-pet-v1.3.1-patch.zip` and `SHA256SUMS.txt` from the historical v1.3.1 release (not v1.3.5). Keep your existing local v1.3 ZIP. Stop Tux first (skip the first command if already stopped).

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
sha256sum -c SHA256SUMS.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1-patch.zip tux-1.3.1-patch
bash tux-1.3.1-patch/update.sh "$PWD/tux-desktop-pet-v1.3.zip"
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

For a fresh installation, use the full ZIP above, not the automatic GitHub Source code ZIP: the full ZIP contains the verified release assets and installer. For an upgrade with the full ZIP, stop Tux first. Settings and custom dictionaries are retained.

## Maintenance

All the following are supported launcher arguments:

| Option | Purpose |
|---|---|
| `--version` | Print version |
| `--status` | List Quickshell instance for this config |
| `--stop` | Stop this config |
| `--restart` | Restart this config |
| `--demo` | Demonstrate game reactions |
| `--check` | Diagnose screen capture and OCR |
| `--wardrobe` | Toggle wardrobe |
| `--wardrobe-debug` | Open separate frame/attachment inspector |
| `--toy ball` / `--toy fish` | Spawn toy |
| `--terminal STATUS` | Send explicit exit status |

Pass these to `bash ~/.local/share/tux-desktop-pet/start.sh`.

**Update:** stop the old pet, extract the matching new ZIP into a fresh directory, and rerun its installer. Existing dictionaries, preferences and outfits are preserved; new dictionary defaults are stored as `.dist` files. The v1.3.1 tag contains the original patch snapshot, not the full tree. For source-based reproduction of the full v1.3.1 ZIP use the recorded snapshot `6274cb679a76d92c6a23b25a2b3784ef807367d0`; prefer the checksum-verified published full ZIP for installation. Do not mix asset files from different versions.

**Uninstall:**

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
bash ~/.local/share/tux-desktop-pet/uninstall.sh
```

The uninstaller removes tracked installation files, keeping settings and dictionaries. Remove any manually added Hyprland bindings/autostart separately. Back up settings before manually deleting the config directory.

---

# Установка и обслуживание

## Системные требования

Сеанс Hyprland Wayland, Bash, Python 3, Quickshell (`qs` или `quickshell`), `hyprctl`, `grim`, Tesseract с английским и русским словарями для стандартного OCR. Дополнительно: `playerctl` для музыки, `canberra-gtk-play` для звуков, Git для клонирования. Qt Quick и Qt Quick Controls требуются для панели, устанавливаются вместе с соответствующей средой Quickshell. Другие композиторы текущим кодом не поддерживаются.

**Arch Linux:** установите зависимости из настроенных репозиториев. Наличие пакетов зависит от системы; см. [поиск пакетов Arch](https://archlinux.org/packages/). Типовые имена: `python`, `quickshell`, `grim`, `tesseract`, `tesseract-data-eng`, `tesseract-data-rus`, `playerctl`. Сам Tux не опубликован в AUR. Установка зависимостей и приложения проверена в контейнере Arch.

**NixOS:** при обнаружении недостающих зависимостей скрипт запуска использует `nix-shell` и включённый `shell.nix` с Python, Quickshell, grim, Tesseract и словарями, playerctl. Запускайте внутри Hyprland. Установка зависимостей и приложения проверена в контейнере Nix.

## Установка и запуск

Вставьте команду в Bash, Zsh или Fish. Перед обновлением остановите Tux; требуются curl и sha256sum.

```bash
bash -ec '
base="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.5"
work="$(mktemp -d)"
cd "$work"
curl -fL --retry 3 -O "$base/tux-desktop-pet-v1.3.5.zip"
curl -fL --retry 3 -O "$base/SHA256SUMS-full.txt"
sha256sum -c SHA256SUMS-full.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.5.zip extracted
cd extracted/tux-desktop-pet
bash install.sh
bash "$HOME/.local/share/tux-desktop-pet/start.sh" --version
bash "$HOME/.local/share/tux-desktop-pet/start.sh"
'
```

Полный пакет устанавливается офлайн, без sudo, в `~/.local/share/tux-desktop-pet/`. Можно передать другой каталог в `install.sh`, изменив пути запуска. Установщик проверяет контрольные суммы кадров и гардероба до записи файлов.

**Обновление с v1.3 небольшим патчем:** скачайте `tux-desktop-pet-v1.3.1-patch.zip` и `SHA256SUMS.txt` из предыдущего релиза v1.3.1 (не v1.3.5). Понадобится ранее полученный локальный ZIP v1.3. Остановите Tux перед обновлением (если уже остановлен, пропустите первую команду).

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
sha256sum -c SHA256SUMS.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1-patch.zip tux-1.3.1-patch
bash tux-1.3.1-patch/update.sh "$PWD/tux-desktop-pet-v1.3.zip"
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

Для новой установки используйте полный ZIP выше, а не автоматически созданный GitHub Source code ZIP: полный ZIP содержит проверенные ресурсы релиза и установщик. При обновлении полным ZIP сначала остановите Tux. Настройки и пользовательские словари сохраняются.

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

**Обновление:** остановите старую версию, распакуйте новый ZIP в отдельный каталог и запустите его установщик. Словари, настройки и комплекты сохраняются; новые образцы словарей записываются как `.dist`. Тег v1.3.1 содержит первоначальный снимок патча, а не полное дерево. Снимок исходников полной сборки: `6274cb679a76d92c6a23b25a2b3784ef807367d0`; для установки предпочтителен опубликованный ZIP с проверенной SHA-256. Не смешивайте ассеты разных версий.

**Удаление:**

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
bash ~/.local/share/tux-desktop-pet/uninstall.sh
```

Удаляются только зарегистрированные файлы установки; настройки и словари остаются. Уберите вручную добавленные сочетания и автозапуск отдельно. Перед удалением каталога настроек создайте резервную копию.
