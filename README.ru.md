# Tux Desktop Pet v1.3.1 — Bug Fix & Stability Update

Стабильное обновление кода для v1.3 без графических ресурсов. Не самостоятельный установщик.

Поместите ранее полученный локальный `tux-desktop-pet-v1.3.zip`, новый `tux-desktop-pet-v1.3.1-patch.zip` и его `SHA256SUMS.txt` в одну папку. Выполните:

```bash
sha256sum -c SHA256SUMS.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1-patch.zip tux-1.3.1-patch
bash ~/.local/share/tux-desktop-pet/start.sh --stop
bash tux-1.3.1-patch/update.sh "$PWD/tux-desktop-pet-v1.3.zip"
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

Если Tux уже остановлен, пропустите --stop. Для нестандартного каталога установки передайте его вторым аргументом update.sh и измените пути запуска. Скрипт проверяет точную контрольную сумму исходного ZIP, заменяет только проверенные текстовые файлы во временном каталоге и запускает штатный установщик. Одежда, настройки и пользовательские словари сохраняются. Новые изображения не скачиваются. Используйте ранее полученный законным способом локальный архив v1.3.

Автоматические архивы исходников этого тега также не содержат графики. [Полная документация v1.3](https://github.com/trinadcatyi/tux-desktop-pet/blob/46845d5d3eaa66d84927c5c5ccbc8223200b4863/README.ru.md). [English](README.md) · [История изменений](CHANGELOG.md) · [Лицензирование](ASSET_CREDITS.md) · [Результаты тестов](https://github.com/trinadcatyi/tux-desktop-pet/actions/runs/48238019816).
