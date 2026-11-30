# K-SND — Звуки інтерфейсу (`snd_ui.js`) та 4 музичні треки (`music_*.ogg`)

- **Задача:** `K-SND` (`docs/plan-kenney.md` §5, §7.2–7.3)
- **Виконавець:** Antigravity (Windows ПК)
- **Дата:** 29.11
- **Ліцензія:** CC0 1.0 (офіційні аудіопаки `Kenney Game Assets All-in-1`: `Interface Sounds`, `Digital Audio`, `Music Jingles`, `RPG Audio`, `Music Loops`)
- **Сумісність:** офлайн Web Audio + `<audio>` фолбек (працює у `file://` і Android APK), синхронізовано з ключами `localStorage` із `K-UI` (`iq_vol_sfx`, `iq_vol_bgm`, `iq_muted`).

## Створені файли

| Файл | Розмір | Призначення |
|---|---:|---|
| `snd_ui.js` | **219.3 КБ** | 15 звуків інтерфейсу й 3D-ігор у base64 OGG + рушій `window.IQ_SND` |
| `music_yard.ogg` | **156.4 КБ** | Фон шкільного двору й островів (`Farm Frolics`, `10.7 с` луп) |
| `music_mini.ogg` | **117.7 КБ** | Фон міні-ігор: картинг, оббі, гольф (`Time Driving`, `8.0 с` луп) |
| `music_boss.ogg` | **150.6 КБ** | Фон битв із босами та «Захисти сервер» (`Mission Plausible`, `10.5 с` луп) |
| `music_xmas.ogg` | **245.9 КБ** | Фон «Новорічного потяга» і «Сніжок знань» (`Polka Train`, `16.0 с` луп) |
| `content/incoming/snd_test.html` | — | Інтерактивна сторінка прослуховування + автотест декодування всіх 15 SFX і 4 треків (`21/21 PASS`) |
| `content/incoming/build_snd_pack.py` | — | Відтворюваний скрипт перезбірки з `Kenney Game Assets All-in-1` |

## 15 звуків у `snd_ui.js` (`window.IQ_SND.KINDS`)

Покрито всі 8 наявних `kind` із `beep()` в `index.html` (`ok`, `combo`, `win`, `bad`, `tick`, `pop`, `coin`, `jump`) + 7 нових звуків для UI та міні-ігор:

| `kind` | Джерело Kenney (CC0) | Тривалість | Призначення |
|---|---|---:|---|
| `click` | `Interface Sounds/Audio/select_002.ogg` | 40 мс | Натискання кнопки UI |
| `ok` | `Interface Sounds/Audio/confirmation_001.ogg` | 290 мс | Правильна відповідь |
| `bad` | `Interface Sounds/Audio/error_004.ogg` | 102 мс | Неправильна відповідь |
| `combo` | `Digital Audio/Audio/powerUp7.ogg` | 484 мс | Серія правильних відповідей |
| `coin` | `Digital Audio/Audio/pepSound3.ogg` | 406 мс | Монета / +XP |
| `jump` | `Digital Audio/Audio/phaseJump2.ogg` | 337 мс | Стрибок Біта в 3D |
| `pop` | `Interface Sounds/Audio/pluck_001.ogg` | 100 мс | Поп-ефект / картка |
| `tick` | `Interface Sounds/Audio/tick_001.ogg` | 22 мс | Тік таймера (`≤ 3 с`) |
| `win` | `Music Jingles/Audio (Pizzicato)/jingles-pizzicato_10.ogg` | 993 мс | Перемога / фініш |
| `lose` | `Digital Audio/Audio/lowThreeTone.ogg` | 981 мс | Поразка / кінець спроб |
| `chest` | `RPG Audio/Audio/handleCoins2.ogg` | 338 мс | Відкрити скриню / нагорода |
| `boost` | `Digital Audio/Audio/phaserUp5.ogg` | 244 мс | Турбо в картингу |
| `hit` | `Digital Audio/Audio/zap1.ogg` | 981 мс | Постріл башти TD / удар |
| `open` | `Interface Sounds/Audio/open_001.ogg` | 148 мс | Відкриття вікна / дверей |
| `close` | `Interface Sounds/Audio/close_001.ogg` | 148 мс | Закриття / «Назад» |

## Як підключити у `K-INT` (2 рядки в `index.html`)

1. Підключити поруч з `index.html`:
   ```html
   <script src="snd_ui.js"></script>
   ```
2. На самому початку `function beep(kind)` додати виклик із фолбеком на старий синтез:
   ```js
   if (window.IQ_SND && window.IQ_SND.play(kind)) return;
   ```
3. При вході в 3D-режим вмикати фонову музику за вимогою (`bgmVol` за замовчуванням `0.25` — тихо):
   ```js
   window.IQ_SND && window.IQ_SND.bgm(mode); // "yard" | "mini" | "boss" | "xmas"
   // при виході в меню:
   window.IQ_SND && window.IQ_SND.stopBgm();
   ```

## Перевірка

- Прогнано `http://localhost:8000/content/incoming/snd_test.html` у браузері: **`21/21` автотестів пройдено**, `0` помилок у консолі, усі 15 OGG SFX і 4 `music_*.ogg` декодуються чисто, перемикач `Mute` і `localStorage` працюють коректно.
- `index.html`, `tests/` та файли в `tools/` не змінювались.
