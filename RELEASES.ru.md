# История релизов Tux Desktop Pet

[English releases](https://github.com/trinadcatyi/tux-desktop-pet/releases) · [README](README.ru.md)

Полные русскоязычные описания опубликованных версий. Сборки и контрольные суммы ведут на оригинальные файлы GitHub Releases. Состояние проверок и ограничения приведены на момент соответствующего релиза.

## Оглавление

- [v1.3.5 — Исправление окон (Window Fix)](#release-v1-3-5)
- [v1.3.4 — Погодное обновление (Weather Update)](#release-v1-3-4)
- [v1.3.3 — Исправление кепок (Caps Fix)](#release-v1-3-3)
- [v1.3.2 — Исправления гардероба и взаимодействия](#release-v1-3-2)
- [v1.3.1 — Исправления ошибок и стабильность](#release-v1-3-1)
- [v1.3 — Масштабное обновление (Massive Update)](#release-v1-3)
- [v1.3.0-beta.1 — Бета производительности 1 (Performance Beta 1)](#release-v1-3-0-beta-1) · бета
- [v1.2.1 — Исправление распознавания игр](#release-v1-2-1)
- [v1.2 — Исправление лазеров](#release-v1-2)
- [v1.1 — Версия 1.1](#release-v1-1)
- [v1.0 — Первый релиз](#release-v1-0)

<a name="release-v1-3-5"></a>

## v1.3.5 — Исправление окон (Window Fix)

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.5/tux-desktop-pet-v1.3.5.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.5) · [SHA-256](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.5/SHA256SUMS-full.txt) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.5)

### Исправление окон

- Устранены висящие в воздухе мокрые края и накопление снега на окнах, скрытых полноэкранными или развёрнутыми приложениями.
- В этих случаях Tux и игрушки больше не используют закрытые другими окна как физические платформы.
- Обычные видимые окна остаются интерактивными; сохранены все погодные режимы и 40 публичных аксессуаров.
- Добавлены регрессионные проверки полноэкранного и развёрнутого режимов, HiDPI и переходов между рабочими пространствами.

### Погодные эффекты

Превратите рабочее пространство в зимний пейзаж, дождливый день или солнечный пляж. Откройте **Tux Studio → Appearance → Weather** и выберите режим.

#### ❄️ Снег
- Падающие снежинки и пушистый белый слой снега внизу рабочего стола и на подходящих верхних краях окон.
- Снег следует за геометрией отслеживаемых окон и постепенно тает после отключения режима.

#### 🌧️ Дождь
- Наклонные от ветра капли, мокрые края окон, неглубокие лужи, расходящиеся круги и брызги вверх.

#### ☀️ Солнце
- Тёплый ореол, медленно вращающиеся лучи и полоска песка внизу экрана.

#### Ускоренный Tux Studio
- Асинхронная предварительная загрузка гардероба, немедленное скрытие при закрытии и независимая обработка событий сочетаний клавиш.
- Режимы Performance, Balanced и Ultra меняют плотность частиц. Статическое солнце не требует лишнего погодного таймера.

#### Привычный Tux
- Все 40 публичных аксессуаров, уменьшенные кепки из Caps Fix, исходные спрайты и движения сохранены.
- Погодные настройки хранятся локально; погодный API и доступ к геолокации не используются.
- Полный установщик и деинсталлятор поддерживают новые погодные ресурсы.

### Установка и обновление

Перед обновлением остановите запущенный экземпляр Tux. Вставьте команду целиком в Bash, Zsh или Fish:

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

Требуются Hyprland / Wayland, Quickshell, Bash, Python 3, grim и Tesseract. Существующие комплекты одежды, настройки и словари сохраняются. Подробности — в [английском README](README.md) и [русском README](README.ru.md).

**Проверка:** сверены точные хеши публичного runtime и графики, пройдены регрессионные тесты погоды и движения, чистая установка, обновление и удаление. CI не проверял реальный рендеринг, задержки и нагрузку GPU в Hyprland. На момент публикации проверка нового архива VirusTotal ожидалась.

[К оглавлению](#оглавление)

---

<a name="release-v1-3-4"></a>

## v1.3.4 — Погодное обновление (Weather Update)

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.4/tux-desktop-pet-v1.3.4.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.4) · [SHA-256](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.4/SHA256SUMS-full.txt) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.4)

### Погодные эффекты

Превратите рабочее пространство в зимний пейзаж, дождливый день или солнечный пляж. Откройте **Tux Studio → Appearance → Weather** и выберите режим.

#### ❄️ Снег
- Падающие снежинки и пушистый белый слой снега внизу рабочего стола и на подходящих верхних краях окон.
- Снег следует за геометрией отслеживаемых окон и постепенно тает после отключения режима.

#### 🌧️ Дождь
- Наклонные от ветра капли, мокрые края окон, неглубокие лужи, расходящиеся круги и брызги вверх.

#### ☀️ Солнце
- Тёплый ореол, медленно вращающиеся лучи и полоска песка внизу экрана.

#### Ускоренный Tux Studio
- Асинхронная предварительная загрузка гардероба, немедленное скрытие при закрытии и независимая обработка событий сочетаний клавиш.
- Режимы Performance, Balanced и Ultra меняют плотность частиц. Статическое солнце не требует лишнего погодного таймера.

#### Привычный Tux
- Все 40 публичных аксессуаров, уменьшенные кепки из Caps Fix, исходные спрайты и движения сохранены.
- Погодные настройки хранятся локально; погодный API и доступ к геолокации не используются.
- Полный установщик и деинсталлятор поддерживают новые погодные ресурсы.

### Установка и обновление

Перед обновлением остановите запущенный экземпляр Tux. Вставьте команду целиком в Bash, Zsh или Fish:

```bash
bash -ec '
base="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.4"
work="$(mktemp -d)"
cd "$work"
curl -fL --retry 3 -O "$base/tux-desktop-pet-v1.3.4.zip"
curl -fL --retry 3 -O "$base/SHA256SUMS-full.txt"
sha256sum -c SHA256SUMS-full.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.4.zip extracted
cd extracted/tux-desktop-pet
bash install.sh
bash "$HOME/.local/share/tux-desktop-pet/start.sh" --version
bash "$HOME/.local/share/tux-desktop-pet/start.sh"
'
```

Требуются Hyprland / Wayland, Quickshell, Bash, Python 3, grim и Tesseract. Существующие комплекты одежды, настройки и словари сохраняются. Подробности — в [английском README](README.md) и [русском README](README.ru.md).

**Проверка:** сверены точные хеши публичного runtime и графики, пройдены регрессионные тесты погоды и движения, чистая установка, обновление и удаление. Задержки и нагрузка GPU в живом Hyprland не измерялись в CI. На момент публикации проверка нового архива VirusTotal ожидалась.

[К оглавлению](#оглавление)

---

<a name="release-v1-3-3"></a>

## v1.3.3 — Исправление кепок (Caps Fix)

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.3/tux-desktop-pet-v1.3.3.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.3) · [SHA-256](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.3/SHA256SUMS-full.txt) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.3)

Чёрные, белые и университетские (varsity) бейсболки стали компактнее и ниже: на 16% уже и на 32% ниже. Пересобраны все 599 поз; сохранены анатомическая привязка и зеркальное отображение. Остальные 37 аксессуаров и исходные движения не изменены. На момент публикации проверка нового архива VirusTotal ожидалась.

[К оглавлению](#оглавление)

---

<a name="release-v1-3-2"></a>

## v1.3.2 — Исправления гардероба и взаимодействия

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.2/tux-desktop-pet-v1.3.2.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.2) · [SHA-256](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.2/SHA256SUMS-full.txt) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.2)

### Гардероб и взаимодействие

- Перекалиброваны 40 публичных аксессуаров для всех 599 поз, включая карабканье и оба направления.
- Уточнены пропорции аксессуаров, крепление у шеи и перекрытие ластами.
- Мгновенный повторный захват в воздухе и более отзывчивый повторный бросок; обычное поглаживание щелчком сохранено.
- Дополнительный анатомический инспектор синхронизирован с пересобранным гардеробом.
- Очистка репозитория, упрощение установки и улучшение документации.
- Исходные кадры персонажа и прежние движения сохранены.

### Установка или обновление

Скачайте полный ZIP и `SHA256SUMS-full.txt` в одну папку. Перед обновлением остановите Tux. Распакуйте архив в новую папку и запустите установщик; настройки и комплекты одежды сохраняются.

```bash
sha256sum -c SHA256SUMS-full.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.2.zip tux-extracted
cd tux-extracted/tux-desktop-pet
bash install.sh
bash ~/.local/share/tux-desktop-pet/start.sh
```

Требуются прежние зависимости Hyprland/Wayland и Quickshell. Инкрементальный патч для этого релиза не предусмотрен.

### Целостность и проверки

Коммит исходников: `17bcafdf12a1e2a6ffc7cd10c28dc508a4dc7da9`.

SHA-256 полного ZIP: `03e0dd9e3441c46db5961bdc9cf93db096afb29a9e1f6614579dc02a714e9cd7`.

Архив прошёл регрессионные проверки и тесты установки в релизном workflow. Визуальное тестирование в живом Hyprland не завершено. Финальный ZIP отличается от ранее проверенного кандидата; на момент публикации его результат VirusTotal ещё не был подтверждён.

[К оглавлению](#оглавление)

---

<a name="release-v1-3-1"></a>

## v1.3.1 — Исправления ошибок и стабильность

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.1/tux-desktop-pet-v1.3.1.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.1) · [SHA-256](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.1/SHA256SUMS-full.txt) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.1)

[Скачать патч](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.1/tux-desktop-pet-v1.3.1-patch.zip) · [SHA-256 патча](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.1/SHA256SUMS.txt)

Точечное обновление стабильности. Тот же Tux, прежние анимации и физика, все 40 аксессуаров и три темы.

### Что исправлено

- Более безопасная замена и перетаскивание игрушек; обработчик Delete действует только на мяч под курсором.
- Некорректные платформы окон и конфликтующие сочетания клавиш.
- Выравнивание в примерочной и длинные подписи надетых предметов.
- Обновлён CI, сокращены разрешения workflow.

### Выбор сборки

| Пакет | Контрольная сумма | Назначение |
| --- | --- | --- |
| `tux-desktop-pet-v1.3.1.zip` | `SHA256SUMS-full.txt` | Полная офлайн-установка или обновление |
| `tux-desktop-pet-v1.3.1-patch.zip` | `SHA256SUMS.txt` | Небольшое обновление при наличии локального ZIP v1.3 |

Для новой установки скачайте полный ZIP и его контрольную сумму; для обновления с локального архива v1.3 — патч и соответствующую сумму. См. [английский README](README.md) и [русский README](README.ru.md). Оригинальный тег v1.3.1 остаётся снимком только кода; полный пакет содержит тот же проверенный runtime, неизменённую графику v1.3 и обновлённую документацию.

**Проверка:** пройдены проверки 2 022 OCR-фраз, 599 поз, 23 960 слоёв аксессуаров, 47 920 проверок направлений, ввода и рендеринга Qt, обновления и контейнеров Arch и Nix. Маршрутизация клавиш в живом Hyprland и производительность GPU не проверены. [Регрессионный CI](https://github.com/trinadcatyi/tux-desktop-pet/actions/runs/48238019816).

**Графика:** сопровождающий проекта сообщает, что исходные кадры были сгенерированы в ChatGPT с использованием изображения Reddit как визуального референса. MIT распространяется на оригинальный код; независимое юридическое подтверждение прав на референс не заявляется. См. [ASSET_CREDITS.md](ASSET_CREDITS.md).

Снимок исходников полного пакета: `6274cb679a76d92c6a23b25a2b3784ef807367d0`.

[К оглавлению](#оглавление)

---

<a name="release-v1-3"></a>

## v1.3 — Масштабное обновление (Massive Update)

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/tux-desktop-pet-v1.3.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3) · [SHA-256](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/SHA256SUMS.txt) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3)

Крупное развитие Tux Desktop Pet: обновлённый гардероб, более выразительный настольный компаньон, более надёжная установка и runtime.

Пакет сохраняет одобренную разработческую сборку Fit & Runtime. Проверка в реальном композиторе остаётся незавершённой.

### Главное

- Переработанный гардероб с темами Black Liquid Glass, OLED и Paper, поиском, предпросмотром посадки, уровнями эффектов и пятью акцентными цветами.
- 40 аксессуаров: 18 головных уборов, 8 предметов для глаз, 9 шейных и 5 аудиоаксессуаров. Четыре независимых слота; до 12 сохранённых комплектов.
- Карты креплений для каждой из 599 поз в 29 группах и атласы текстур, проверенные по контрольным суммам. Более глубокая посадка головных уборов, отдельные исправления Climb и Sleep.
- Исходные пропорции Tux, хореография и физика сохранены при упаковке. Новые нарисованные или дополнительные уникальные кадры анимации в этом обновлении не заявляются.
- Игры с мячом и рыбкой, поглаживание и броски Tux, игровые реакции, лазеры, танцы, сон и работа за ноутбуком. Дополнительные сигналы рабочего стола и локальные реакции на код завершения команды терминала.

### Интерфейс и гардероб

![Гардероб](https://github.com/trinadcatyi/tux-desktop-pet/raw/refs/tags/v1.3/docs/media/wardrobe.png)

![Демонстрация спрайтов сборки](https://github.com/trinadcatyi/tux-desktop-pet/raw/refs/tags/v1.3/docs/media/demo.gif)

Изображения созданы из фактических файлов спрайтов и атласов, а не записей живого Hyprland. Новый скриншот интерфейса не заявляется.

### Runtime, исправления и стабильность

В ходе разработки улучшены посадка аксессуаров и синхронизация кадров, кеширование атласов, OCR активного окна и настраиваемые области захвата, восстановление рабочих процессов и тайм-ауты подпроцессов. Лаунчер поддерживает `qs` и `quickshell`, команды управления, автоматическую регистрацию сочетаний A/B/F без перезаписи посторонних сочетаний и необязательный резервный запуск через Nix shell. Установщик проверяет манифесты кадров и гардероба, сохраняет словари и настройки при обновлении.

Процент улучшения CPU/GPU или FPS не заявляется; задержки в живой среде ещё предстоит измерить. Снежки и удаление мяча клавишей Delete в предоставленной сборке отсутствуют.

### Установка и обновление

Скачайте соответствующие `tux-desktop-pet-v1.3.zip` и `SHA256SUMS.txt`. Остановите старый экземпляр перед обновлением. Распакуйте в новую папку, запустите `install.sh`, затем `~/.local/share/tux-desktop-pet/start.sh`. Настройки и пользовательские фразы сохраняются. Полные команды, зависимости и примеры автозапуска — в [README](https://github.com/trinadcatyi/tux-desktop-pet/blob/v1.3/README.md) и [русском README](https://github.com/trinadcatyi/tux-desktop-pet/blob/v1.3/README.ru.md).

```bash
sha256sum -c SHA256SUMS.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.zip tux-extracted
cd tux-extracted/tux-desktop-pet
bash install.sh
bash ~/.local/share/tux-desktop-pet/start.sh
```

### Файлы

| Файл | Назначение |
| --- | --- |
| `tux-desktop-pet-v1.3.zip` | Полный офлайн-пакет исходников, спрайтов, атласов и установщика |
| `SHA256SUMS.txt` | SHA-256 соответствующего ZIP |

### Известные ограничения и проверки

- Интеграция Hyprland/Quickshell, установка на Arch/NixOS, GPU/FPS и полный визуальный опыт рабочего стола не были независимо воспроизведены в среде подготовки релиза.
- Условия распространения исходных спрайтов не подтверждены (см. [ASSET_CREDITS.md](https://github.com/trinadcatyi/tux-desktop-pet/blob/v1.3/ASSET_CREDITS.md)); лицензия MIT проекта не является подтверждением прав на сторонние ресурсы.
- Объём тестов и оставшиеся ограничения — в [отчёте проверки](https://github.com/trinadcatyi/tux-desktop-pet/blob/v1.3/RELEASE_VERIFICATION.md).

Предыдущий стабильный релиз: [v1.2.1](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.2.1). [Полная история изменений](https://github.com/trinadcatyi/tux-desktop-pet/compare/v1.2.1...v1.3).

### Проверка CI

Упакованные исходники и ресурсы сверены с одобренным архивом на основе v1.6.3. Автоматические регрессионные проверки, установщик, OCR и внеэкранные тесты Qt прошли в GitHub Actions. Скриншоты тем сделаны в тестовом окружении Qt, а не в живом Hyprland.

[К оглавлению](#оглавление)

---

<a name="release-v1-3-0-beta-1"></a>

## v1.3.0-beta.1 — Бета производительности 1 (Performance Beta 1)

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.0-beta.1/tux-desktop-pet.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.0-beta.1) · [SHA-256](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.0-beta.1/SHA256SUMS.txt) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.0-beta.1)

**Предварительная версия.**

- 113 точных псевдонимов классов игровых окон и автоматическое определение классов Steam-игр; реальные игровые надписи могут отличаться.
- Необязательная область OCR для каждой игры в `games.json`; по умолчанию используется всё игровое окно.
- Результаты игры могут прерывать пассивные анимации; активная физика и игрушки сохраняют приоритет.
- Ограниченная очередь реакций, устранение повторов при смене фокуса и восстановление при повреждённой конфигурации.
- Рецепт Arch PKGBUILD в разработческой ветке; в AUR не опубликован.
- Исходные кадры спрайтов проверены по существующему манифесту SHA-256.

### Установка и тестирование

Скачайте `tux-desktop-pet.zip` и установите обычным способом. Чтобы протестировать версию без замены стабильной установки, распакуйте ZIP в отдельную папку и выполните в ней `bash start.sh`. Пользовательские XDG-настройки могут применяться к обеим версиям. Сначала остановите любой другой экземпляр Tux.

[К оглавлению](#оглавление)

---

<a name="release-v1-2-1"></a>

## v1.2.1 — Исправление распознавания игр

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.2.1/tux-desktop-pet.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.2.1) · [SHA-256](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.2.1/SHA256SUMS.txt) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.2.1)

- Распознаёт более 2 000 фраз словаря внутри длинных игровых надписей, в том числе сообщений о смерти с именами игроков.
- Автоматические OCR-реакции ограничены активным поддерживаемым игровым окном. Другие классы окон можно добавить в `games.json`.
- Обновлённые стандартные фразы объединяются с существующим пользовательским словарём.
- Спрайты, физика, лазеры, механики мяча и рыбки не изменены.

**Важно:** Tux может реагировать не сразу, если занят: спит, бегает, карабкается, летит, играет с игрушкой или ест. Обнаруженный результат может ожидать безопасного момента для запуска анимации. OCR по-прежнему иногда пропускает очень короткие надписи.

[К оглавлению](#оглавление)

---

<a name="release-v1-2"></a>

## v1.2 — Исправление лазеров

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.2/tux-desktop-pet.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.2) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.2)

Отдельный файл контрольной суммы в этом релизе не опубликован.

В полёте лазеры выходят только из видимых глаз Tux на каждом кадре.

[К оглавлению](#оглавление)

---

<a name="release-v1-1"></a>

## v1.1 — Версия 1.1

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.1/tux-desktop-pet.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.1) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.1)

Отдельный файл контрольной суммы в этом релизе не опубликован.

- Установка из клона или ZIP: `bash install.sh`. Все 275 кадров спрайтов проверяются перед установкой.
- Обновление сохраняет ваши `outcomes.txt` и `games.json`; новые стандартные настройки доступны в файлах `.dist`.
- Английский и русский README описывают пользовательские фразы победы и поражения, языки OCR и автозапуск Hyprland (Lua и hyprland.conf).
- Анимации и игровая механика сохранены. Публичная версия реагирует только на победы и поражения, без ника игрока.

### Установка из ZIP

Скачайте **tux-desktop-pet.zip** и из папки загрузки выполните:

```bash
unzip tux-desktop-pet.zip
bash tux-desktop-pet/install.sh
bash ~/.local/share/tux-desktop-pet/start.sh
```

**Win + Alt + B** — мяч; **Win + Alt + F** — рыбка (настройте сочетания по README).

**Проверено:** установка из клона и ZIP, повторные обновления, сохранение пользовательских настроек, пути с пробелами, отклонение повреждённых кадров и неизменность хешей спрайтов.

[К оглавлению](#оглавление)

---

<a name="release-v1-0"></a>

## v1.0 — Первый релиз

[Скачать сборку](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.0/tux-desktop-pet.zip) · [Все файлы релиза](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.0) · [English](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.0)

Отдельный файл контрольной суммы в этом релизе не опубликован.

Первый релиз Tux Desktop Pet для Hyprland. Пингвин радуется победам, смеётся при поражениях, карабкается по стенам, приносит мяч и ловит рыбку. Скачайте `tux-desktop-pet.zip` из файлов релиза. В README описана настройка **Win + Alt + B** для мяча и **Win + Alt + F** для рыбки.

### Установка и запуск

```bash
mkdir -p ~/.local/share
unzip -o tux-desktop-pet.zip -d ~/.local/share
bash ~/.local/share/tux-desktop-pet/start.sh
```

[К оглавлению](#оглавление)

