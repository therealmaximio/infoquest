# K-UI — UI-макети, CSS-кіт та офлайн SVG-компоненти

- **Задача:** `K-UI` (`docs/plan-kenney.md` §5, §7.2–7.3)
- **Виконавець:** Antigravity (Windows ПК)
- **Дата:** 29.11
- **Сумісність:** повна відповідність дизайн-системі `index.html` (`Unbounded` / `Nunito` / `JetBrains Mono`, змінні `--bg`, `--surface`, `--k`, `--ok`, `--bad`, `--gold`, підтримка `[data-theme="dark"]`, єдині кольори відповідей `LANE_C`: `#4DABF7`, `#FF922B`, `#9775FA`, `#20C997`). Працює офлайн у `file://` та Android APK.

## Що створено в `content/incoming/ui/`

| Файл | Призначення |
|---|---|
| `content/incoming/ui/mockups.html` | Інтерактивна вітрина всіх 5 екранів/макетів (перемикач світлої/темної теми, тест таймера ≤3 с, інтерактивний джойстик, живі слайдери звуку, клікабельні відповіді А–Г з `whyOf`) |
| `content/incoming/ui/ui_kit.css` | Готові CSS-компоненти для інтеграції в `index.html` (`.iq-btn`, `.iq-mixer`, `.iq-range`, `.iq-hud-bar`, `.iq-timer-wrap.low`, `.iq-qpanel.mobile`, `.iq-joy-pad`, `.iq-touch-btn`, `.iq-mg-card`, `.iq-medal-card`) |
| `content/incoming/ui/ui_assets.js` | Офлайн JS-бандл `window.IQ_UI_ASSETS` (25.4 КБ): **офіційні CC0 SVG-вектори Kenney** (`Mobile Controls` + `Input Prompts`: `sound_on/off`, `music/off`, `fullscreen`, `key`, `star`, джойстик `Style C`, `jump`, `hand`, `steering`, `WASD`, `Space`, `E`, `mouse_move`) + стилізовані HUD-іконки та **6 медалей і звань** (`64×64` SVG) |
| `content/incoming/ui/build_ui_assets.py` | Відтворюваний скрипт імпорту офіційних CC0 SVG-векторів з `Kenney Game Assets All-in-1` → `ui_assets.js` |
| `content/incoming/ui/png/01_minigames_menu.png` | PNG-макет: екран меню міні-ігор (4 колонки на ПК, іконки з `K-ICONS`, зірки, кнопки `≥48px`) |
| `content/incoming/ui/png/02_hud_3d_desktop.png` | PNG-макет: 3D HUD (монети, серця, ключі, таймер, звук/повний екран), картка питання А–Г, `whyOf`, «Як грати» |
| `content/incoming/ui/png/03_mobile_question_joystick.png` | PNG-макет: Android APK портрет (`390×844`) + ландшафт (`844×390`), 2-колоночна панель питання + віртуальний джойстик і кнопки стрибка/дії |
| `content/incoming/ui/png/04_controls_audio_kit.png` | PNG-макет: обʼємні 3D-кнопки, мікшер звуку/музики (SFX + BGM + mute), HUD-іконки та Input Prompts |
| `content/incoming/ui/png/05_prompts_medals.png` | PNG-макет: повна бібліотека підказок керування та 6 медалей/кубків/звань класу |

## Специфікація розмірів і UX-правил (§5)

| Компонент | Розмір / Сітка | Ключове UX-правило |
|---|---|---|
| Обʼємні 3D-кнопки `.iq-btn` | `min-height: 48px` (`lg: 54px`), радіус `16px`, нижня кромка `5px` | Єдина зона торкання `≥ 48×48px` на телефоні; натиск `translateY(4px)` |
| Меню міні-ігор `.iq-mg-grid` | `4 col` (`>960px`), `2 col` (`≤960px`), `gap: 14px` | Кожна картка має тему з `K-ICONS`, бейдж сезону/новинки, 3 зірки, кнопку «Грати» `48px` |
| Верхня панель 3D HUD `.iq-hud-bar` | Висота `58px` (ПК) / `44px` (моб.), кнопки `44×44px` | Монети, серця, ключі, прогрес кола/хвилі, таймер (смуга + цифра), музика, звук, повний екран |
| Таймер `.iq-timer-wrap` | `120–260px` × `38px`, смуга `10px` | За `≤ 3 с` додається клас `.low`: червона смуга + пульсація + тик звуку |
| Мобільна панель питання `.iq-qpanel.mobile` | Верх екрана, висота `≤ 34%`, варіанти **2 колонки** (`repeat(2, 1fr)`), кнопка `≥ 48px` | Не перекриває центр 3D-поля (~46% екрана вільні); у ландшафті — компактно справа зверху |
| Єдині кольори відповідей А–Г (`LANE_C`) | **А** `#4DABF7`, **Б** `#FF922B`, **В** `#9775FA`, **Г** `#20C997` | Ідентичні кольорам воріт, платформ і зон у всіх 3D-іграх |
| Пояснення «чому так» `.iq-why-bar` | 1 рядок під варіантами (`padding: 7px 11px`) | Одразу показує `whyOf` після відповіді без зайвого модального вікна |
| Віртуальний джойстик Android `.iq-joy-pad` | `132×132px` (портрет) / `112×112px` (ландшафт), стик `58px` | Лівий нижній кут, `touch-action: none`, deadzone `12%` |
| Кнопки «Стрибок» і «Дія E» | `76×76px` (зелена, справа) + `58×58px` (помаранчева, зліва), `gap: 12px` | Правий нижній кут, напівпрозорий контрастний обід поверх 3D-сцени |
| Мікшер звуку та музики `.iq-mixer` | Слайдер `16px` трек + `30px` бігунок + кнопки `48×48px` | Ключі `localStorage`: `iq_vol_sfx` (default `0.8`), `iq_vol_bgm` (default `0.25` — тихо), `iq_muted` (`0`/`1`) |
| Підказки «Як грати» `IQ_UI_ASSETS.prompts` | 6 SVG `76×52`: `wasd`, `space`, `key_e`, `mouse_drag`, `touch_joy`, `touch_tap` | На ПК показує клавіші + мишу, на сенсорі (`pointer: coarse`) — стик і тап |
| Медалі та звання `IQ_UI_ASSETS.medals` | 6 SVG `64×64`: `bronze`, `silver`, `gold`, `trophy`, `perfect`, `rank_shield` | Для досягнень, звань класу і кубків за 3D-міні-ігри |

## Як інтегрувати в `K-INT`

1. Підключити `content/incoming/ui/ui_assets.js` (або влити в `iqa_ui.js`) разом із `content/incoming/icons/icons_bundle.js`.
2. Перенести потрібні класи з `content/incoming/ui/ui_kit.css` у `<style>` файлу `index.html` — зокрема замінити на мобільних `.w3q ol { grid-template-columns: 1fr }` (рядок ~1188 `index.html`) на `repeat(2, minmax(0, 1fr))` за зразком `.iq-qpanel.mobile`.
3. Для Android APK підставити SVG `IQ_UI_ASSETS.touch.joy_base`, `joy_knob`, `jump_icon`, `action_icon` у наявні елементи сенсорного керування 3D.
4. Підключити `.iq-mixer` до аудіо-рушія `K-SND` (`snd_ui.js` і `music_*.ogg`) із збереженням у `localStorage`.

## Перевірка

- Усі 5 макетів перевірено в браузері (`1280×800`): **0 помилок консолі**, **90/90** SVG мають коректні розміри без накладень і обрізань.
- Протестовано інтерактивність: перемикання світлої й темної тем (`data-theme`), критичний стан таймера `≤ 3 с`, перетягування джойстика, слайдери SFX/BGM та «Вимкнути все».
- `index.html`, `tests/` та файли в `tools/` не змінювались.
