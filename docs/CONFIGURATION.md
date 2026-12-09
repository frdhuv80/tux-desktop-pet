# Configuration

Hyprlang (`hyprland.conf`):

```ini
bind = SUPER ALT, A, exec, bash ~/.local/share/tux-desktop-pet/start.sh --wardrobe
bind = SUPER ALT, B, exec, bash ~/.local/share/tux-desktop-pet/start.sh --toy ball
bind = SUPER ALT, F, exec, bash ~/.local/share/tux-desktop-pet/start.sh --toy fish
exec-once = bash ~/.local/share/tux-desktop-pet/start.sh
```

Lua (Hyprland versions supporting Lua configuration):

```lua
hl.bind("SUPER + ALT + A", hl.dsp.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh --wardrobe"))
hl.bind("SUPER + ALT + B", hl.dsp.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh --toy ball"))
hl.bind("SUPER + ALT + F", hl.dsp.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh --toy fish"))
hl.on("hyprland.start", function()
  hl.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh")
end)
```

Use only one autostart entry. Reload your Hyprland configuration after editing bindings.

Outfits and preferences are saved locally in `${XDG_CONFIG_HOME:-$HOME/.config}/tux-desktop-pet/life.json`.

## OCR & terminal reactions

Automatic OCR is limited to supported focused game windows; screenshots are processed locally with grim and Tesseract. Configure installed `games.json` to add game classes and optional regions (relative `[x,y,width,height]` fractions):

```json
{"languages":["eng","rus"],"game_window_classes":["my-game"],"game_regions":{"my-game":[0.1,0.1,0.8,0.5]}}
```

Use `hyprctl -j clients` to obtain the exact window class. Add one actual game banner per line under `[win]` or `[loss]` in installed `outcomes.txt`. Restart after editing. Select installed languages with `TUX_OCR_LANGS=eng+rus` if needed. Do not put ambiguous team-result messages into the dictionary without context. Disable OCR in Behaviour to stop automatic screen recognition.

Terminal reactions are explicit, not shell-history monitoring. For example:

```bash
tuxrun() {
  local rc=0
  "$@" || rc=$?
  bash "$HOME/.local/share/tux-desktop-pet/start.sh" --terminal "$rc"
  return "$rc"
}
```

---

# Настройки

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
