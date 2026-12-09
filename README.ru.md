<p align="center"><img src="docs/media/tux.png" alt="Tux" width="112"></p>

# Tux Desktop Pet · v1.3.1

**Твой рабочий стол. Его игровая площадка.**

Интерактивный пингвин для Linux: карабкается по окнам, играет, примеряет одежду и смеётся при поражениях.

[English](README.md) · [Русский](README.ru.md) · [Релизы](https://github.com/trinadcatyi/tux-desktop-pet/releases) · [Ошибки](https://github.com/trinadcatyi/tux-desktop-pet/issues)

![GitHub release](https://img.shields.io/github/v/release/trinadcatyi/tux-desktop-pet) ![License](https://img.shields.io/github/license/trinadcatyi/tux-desktop-pet) ![Platform](https://img.shields.io/badge/platform-Hyprland%20%2F%20Wayland-1698a5)

[Скачать v1.3.1](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.1) · [История изменений](CHANGELOG.md)

[![VirusTotal — 0 обнаружений](https://img.shields.io/badge/VirusTotal-0%20detections-brightgreen)](https://www.virustotal.com/gui/file/ff633f5a4873176f53de7f400a9350030527105459ba2d4b479dca286b797a7c?nocache=1)

0/64 обнаружений для полного ZIP v1.3.1 (SHA-256 указан в отчёте).

![Демонстрация кадров приложения](docs/media/demo.gif)

*Офлайн-демонстрация из настоящих спрайтов и атласов одежды; не запись работающего рабочего стола.*

## Возможности

- Ходит, бегает, карабкается, прыгает, спит, кувыркается, смеётся и стреляет лазерами.
- Играет с мячом, ловит рыбку, реагирует на курсор и поглаживание. Распознаёт игровые надписи через локальный OCR.
- Работает за ноутбуком в режиме Work Together и танцует под включённую музыку. Дополнительные реакции на батарею, терминал и режим компаньона.
- Темы Black Liquid Glass, OLED и Paper, три уровня эффектов, пять цветов акцента, поиск по гардеробу.
- 40 предметов в четырёх слотах (18 на голову, 8 на лицо, 9 на шею, 5 аудио), до 12 сохраняемых комплектов, предпросмотр анимаций.

![Все 40 предметов на исходных спрайтах](docs/media/wardrobe.png)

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

## Требования

Hyprland, Quickshell, Python 3, Bash, grim и Tesseract. [Зависимости Arch и Nix](docs/INSTALLATION.md).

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

Для расширенной установки и обновления см. [инструкцию](docs/INSTALLATION.md).

## Управление

| Действие | Управление |
|---|---|
| Погладить | ЛКМ / ПКМ по Tux |
| Переместить или бросить | ЛКМ, перетащить и отпустить |
| Гардероб и настройки | Super + Alt + A |
| Мяч | Super + Alt + B |
| Рыбка | Super + Alt + F |
| Бросить игрушку | ЛКМ, перетащить и отпустить |

Delete над свободным мячом (доставка клавиши в Hyprland пока не проверена). [Настройка сочетаний](docs/CONFIGURATION.md).

**Удаление** (сначала остановите Tux):
```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
bash ~/.local/share/tux-desktop-pet/uninstall.sh
```

## Конфиденциальность

OCR обрабатывает игровые снимки локально. Нет телеметрии. Настройки остаются на устройстве. [Подробнее](PRIVACY.md).

## Документация

[Установка](docs/INSTALLATION.md) · [Настройки](docs/CONFIGURATION.md) · [Диагностика](docs/TROUBLESHOOTING.md) · [Разработка](docs/DEVELOPMENT.md) · [Производительность](docs/PERFORMANCE.md) · [История](docs/history/README.md)

Код: [MIT](LICENSE) · [Графика](ASSET_CREDITS.md) · [Безопасность](SECURITY.md) · [Изменения](CHANGELOG.md).
