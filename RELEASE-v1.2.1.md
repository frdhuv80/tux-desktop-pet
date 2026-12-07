# Tux Desktop Pet v1.2.1 — Game Detection Hotfix

**English**
- Recognizes 2,000+ dictionary phrases inside longer game banners, including death messages containing player names.
- Automatic OCR reactions are restricted to the focused supported game window. Add other game classes in `games.json`.
- Updated default phrases are merged with your existing custom dictionary.
- Existing sprites, physics, lasers, ball and fish mechanics are unchanged.

**Note:** Tux may not react immediately when busy (sleeping, running, climbing, flying, playing with a toy, or eating). Detected results may be queued until the animation can safely start. Short-lived banners can still be missed by OCR.

**Русский**
- Распознаёт более 2000 фраз внутри игровых надписей, включая сообщения о смерти с никами игроков.
- Автоматические реакции только в активном поддерживаемом игровом окне. Другие игры можно добавить по классу окна в `games.json`.
- Новые фразы объединяются с пользовательским словарём.
- Физика, спрайты, лазеры, мячик и рыбка без изменений.

**Важно:** Тукс может реагировать не сразу, если занят: спит, бегает, лезет по стене, летит, играет или ест. Обнаруженное событие может ожидать подходящего момента для запуска анимации. Очень короткие надписи OCR иногда пропускает.
