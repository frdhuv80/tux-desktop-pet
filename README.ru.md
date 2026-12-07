# Tux Desktop Pet 1.2.1

[English](README.md)

![Тукс сидит](https://raw.githubusercontent.com/trinadcatyi/tux-desktop-pet/main/tux-sitting.png)

**Тукс превращает окна Hyprland в платформы.** Он читает их геометрию через `hyprctl`, бегает по верхним краям и перепрыгивает с окна на окно в погоне за мячом. После настройки горячих клавиш вызови мяч через **Win + Alt + B**.

**[Скачать ZIP](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.2/tux-desktop-pet.zip)**

## Запуск

Для запуска в Hyprland нужны Bash, Python 3, Quickshell (`qs`), `hyprctl`, `grim` и Tesseract со словарями нужных языков (`eng` и `rus` для английского и русского). Для установки из клона нужны Git и интернет, для ZIP — `unzip` или Python 3. В NixOS скрипт запуска при необходимости может загрузить зависимости через `nix-shell`.

Из GitHub

```bash
git clone https://github.com/trinadcatyi/tux-desktop-pet.git
cd tux-desktop-pet
bash install.sh
```

Из скачанного ZIP

```bash
# Выполни в папке со скачанным ZIP.
# Распаковка в новую папку, чтобы не установить старую версию.
bash -c 'set -e; archive="$PWD/tux-desktop-pet.zip"; cd "$(mktemp -d)"; python3 -m zipfile -e "$archive" .; bash tux-desktop-pet/install.sh'
```

Установщик копирует приложение и все кадры в `~/.local/share/tux-desktop-pet/`. При установке из клона установщик скачивает ZIP v1.2 из GitHub Releases, проверяет архив и извлекает кадры. Из распакованного ZIP можно установить без интернета. `sudo` не нужен. Зависимости устанавливаются отдельно; установщик не меняет конфигурацию Hyprland.

Запуск из любой папки в сессии Hyprland

```bash
bash ~/.local/share/tux-desktop-pet/start.sh
```

## Возможности

Tux — пингвин для рабочего стола Hyprland. Он гуляет, лазает по стенам, приносит мяч и ловит рыбу. Когда игра показывает победу, Tux подпрыгивает и машет крыльями. При поражении он падает на спину от смеха.

Tesseract читает надписи на экране локально. Список фраз находится в `outcomes.txt`. Пока результат остаётся на экране, реакция срабатывает один раз. Короткая надпись может исчезнуть до следующей проверки. После настройки горячих клавиш нажми **Win + Alt + B** для мяча или **Win + Alt + F** для рыбки. Подними рыбку мышью или подними курсор над пингвином, когда он несёт мяч.

## Горячие клавиши

Выбери блок для своего формата конфигурации Hyprland. Если эти сочетания уже привязаны к старой версии, обнови путь в существующих строках. После сохранения выполни `hyprctl reload`.

**Hyprland Lua**

```lua
hl.bind("SUPER + ALT + B", hl.dsp.exec_cmd("python3 ~/.local/share/tux-desktop-pet/toy.py ball"))
hl.bind("SUPER + ALT + F", hl.dsp.exec_cmd("python3 ~/.local/share/tux-desktop-pet/toy.py fish"))
```

**hyprland.conf**

```ini
bind = SUPER ALT, B, exec, python3 ~/.local/share/tux-desktop-pet/toy.py ball
bind = SUPER ALT, F, exec, python3 ~/.local/share/tux-desktop-pet/toy.py fish
```

## Команды

| Действие | Команда |
| --- | --- |
| Запустить пингвина | `bash ~/.local/share/tux-desktop-pet/start.sh` |
| Посмотреть обе реакции | `bash ~/.local/share/tux-desktop-pet/start.sh --demo` |
| Проверить захват экрана и OCR | `bash ~/.local/share/tux-desktop-pet/start.sh --check` |
| Добавить мяч | `python3 ~/.local/share/tux-desktop-pet/toy.py ball` |
| Добавить рыбу | `python3 ~/.local/share/tux-desktop-pet/toy.py fish` |
| Выбрать языки распознавания | `TUX_OCR_LANGS=eng+rus bash ~/.local/share/tux-desktop-pet/start.sh` |
| Остановить пингвина | `Ctrl+C` |

## Обновление

В папке клона

```bash
git pull --ff-only
bash install.sh
```

Затем перезапусти Tux. Существующие `outcomes.txt` и `games.json` сохраняются; новые стандартные варианты записываются рядом как `outcomes.txt.dist` и `games.json.dist`. Свои изменения вноси в установленную копию, чтобы они не мешали `git pull`. Для обновления из ZIP распакуй его в отдельную папку и запусти её `install.sh`.

## Свои фразы

Открой `~/.local/share/tux-desktop-pet/outcomes.txt`. Добавляй надписи в разделы `[win]` (победа) и `[loss]` (поражение). Одна надпись на строку, без кавычек, комментариев и разделителей. Это фразы **на экране игры**, а не реплики пингвина. Пример формата:

```ini
[win]
Victory
Наша команда победила
[loss]
Defeat
Наша команда проиграла
```

Копируй реальную надпись из своей игры и перезапускай Tux после изменений. Например, в Dota 2 победа Radiant или Dire сама по себе не говорит, выиграл ли ты: не добавляй обе команды в `[win]`. Для игры без текстового баннера результата потребуется другой способ определения исхода. Ник игрока не нужен: публичная версия реагирует только на победы и поражения.

## Языки OCR

`~/.local/share/tux-desktop-pet/games.json` задаёт языки, а не профили отдельных игр. Минимальный пример

```json
{
  "languages": ["eng", "rus"]
}
```

Для другого языка нужен соответствующий словарь Tesseract и фразы в `outcomes.txt`. Посмотреть установленные словари: `tesseract --list-langs`. Явно выбрать языки можно так (пример для английского и немецкого):

```bash
TUX_OCR_LANGS=eng+deu bash ~/.local/share/tux-desktop-pet/start.sh
```

В NixOS комплектный `shell.nix` предоставляет `eng` и `rus`; для дополнительных языков добавь их словари в окружение.

## Частые вопросы

**Тукс пропускает победу или поражение. Как проверить захват экрана?** Запусти проверку из терминала внутри сессии Hyprland.

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --check
```

Если проверка сообщает об ошибке захвата, выполни `grim /tmp/tux-test.png` и посмотри, какую ошибку выводит `grim`. Сообщение «нет события» возможно и при рабочем захвате и OCR, например когда на экране нет баннера с результатом.

**Не подхватывается язык игры.** Выполни `tesseract --list-langs` в окружении, где запускается Тукс. Установи нужный словарь и добавь код языка в `games.json`. Если задана переменная `TUX_OCR_LANGS`, включи код и в неё. Перезапусти Тукса и выполни `--check`, чтобы увидеть выбранные языки в строке `OCR:`.

**Тукс не запрыгивает на окно.** Для проверки расположи два окна рядом, примерно на одной высоте, на одном мониторе и активном рабочем столе. Оставь верхние края открытыми и вызови мяч через **Win + Alt + B**, наведя курсор к краю окна. Если Тукс по-прежнему игнорирует окна, проверь через `hyprctl -j clients`, что Hyprland видит их открытыми и не скрытыми.

## Автозапуск

Добавь **один** подходящий блок в конфигурацию Hyprland. Он запустит Tux при следующем входе.

**hyprland.conf**

```ini
exec-once = bash ~/.local/share/tux-desktop-pet/start.sh
```

**Hyprland Lua**

```lua
hl.on("hyprland.start", function()
    hl.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh")
end)
```

Если автозапуск уже настроен, замени старую строку, чтобы не запускать две копии.

## Реакции только в играх (1.2.1)

Распознавание работает только в активном поддерживаемом игровом окне (Sober/Roblox, классы Steam-игр, Minecraft, CS2, Dota 2). Другие игры можно добавить по точному `class` или `initialClass` из `hyprctl -j clients` в необязательный массив `game_window_classes` установленного `games.json`, сохранив `languages`. Перезапусти Тукса. Все фразы словаря могут распознаваться внутри длинных надписей; возможны ложные реакции на текст внутри самой игры. Новые фразы из `outcomes.txt.dist` объединяются с пользовательскими. `--check` проверяет весь монитор только для диагностики. Установщик клона использует проверенный архив v1.2 только для неизменённых кадров.
