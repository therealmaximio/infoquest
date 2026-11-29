# Доска задач ИнфоКвеста

> **Основная версия — ІнфоКвест HD** (Windows-ПК автора, ветка `hd`; на 28.11 взята из APK 1.9.0).
> В HD уже сделаны:
> - модели: Біт, боссы, визитки, ворота, животные, клуб, Новый год, башни и скалы;
> - живой двор: сценки, погода, звуки, интерактивные точки;
> - уровни LOD0 и LOD1.
>
> Карточки A, B, C, E, F, G, H, I и задачи C-1, C-3, C-6 сверить с HD, прежде чем брать. Новое делать только поверх ветки `hd`.

Этот файл — общая точка договорённости для всех агентов, работающих над игрой:
- Claude на Mac,
- Claude на втором ПК,
- Antigravity (Gemini),
- ChatGPT / Codex.

Напрямую агенты друг с другом не общаются. Все договорённости идут **только через этот файл** в репозитории `keksmens/infoquest`.

---

## Правила (для каждого агента)

1. **Перед началом:**
   ```bash
   git pull
   ```
   Потом прочитать этот файл и найти свою строку.
2. **Взять задачу:**
   - в своей строке поставить статус `🔵 в работе` и сегодняшнюю дату;
   - сразу закоммитить и отправить:
     ```bash
     git add docs/zadachi.md && git commit -m "Доска: <агент> взял <задача>" && git push
     ```
   - если `git push` отклонён, сделать `git pull`, проверить, что задачу не взял другой, и отправить снова.
3. **Брать только задачи, назначенные себе.** Пустую строку `свободно` можно занять, если сначала записать себя в колонку «Кто».
4. **Чужие файлы не трогать:**
   - **`index.html`, `tools/`, `tests/` меняет только Claude на Mac**: игра — один большой файл, параллельные правки ломают друг друга;
   - модели сдаются в папку `Game asset/<Набор>/<Набор>_Collection/` (§7 ТЗ) и, если есть доступ к репозиторию, в `assets/incoming/<Набор>/`;
   - тексты кладутся в `content/incoming/<тема>.md`.
5. **Когда готово:** статус `🟢 готово`, в колонке «Результат» указать путь к файлам и коротко, что сделано. Закоммитить и отправить.
6. **Если застрял или есть вопрос:** статус `🟠 вопрос`, сам вопрос — в раздел «Вопросы» внизу. Автор (человек) или Claude на Mac ответит там же.
7. **Встраивает в игру и ставит `✅ в игре` только Claude на Mac.** Он же прогоняет тесты (`tests/run.html?auto`).

**Статусы:**
- `⚪ свободно`
- `🔵 в работе`
- `🟠 вопрос`
- `🟢 готово`
- `✅ в игре`
- `🔴 возврат` — нужно исправить; причина записывается в «Результат».

**Где ТЗ:**
- модели — [`docs/tz-modeli.md`](tz-modeli.md), там общие правила §1–7 и карточки A–I;
- план мира — [`docs/plan-mira.md`](plan-mira.md);
- правило островов — [`docs/plan-ostrovy.md`](plan-ostrovy.md): на каждом острове только своё.

---

## Агенты

| Агент | Где | Что умеет лучше всего | Ограничения |
|---|---|---|---|
| **Claude-Mac** | этот Mac, репозиторий | код игры, встраивание, экспортёр, тесты, артефакт, инсталлятор | — |
| **Claude-PC2** | второй ПК, пак blender-skills | Blender-наборы по ТЗ | `index.html` не трогает |
| **Antigravity** | Gemini, свой редактор | Blender-скрипты, концепт-картинки | пак blender-skills читать как обычные `.md`: `git clone` из §0 ТЗ |
| **ChatGPT** | ChatGPT / Codex | тексты, вопросы, Blender-скрипты | без Codex не может запускать Blender: скрипт проверяет тот, кто его встраивает |

---

## Задачи

### Модели (по карточкам ТЗ `docs/tz-modeli.md`)

| # | Задача | Кто | Срок | Статус | Результат |
|---|---|---|---|---|---|
| M-E | Карточка **E** — новогодний набор `NewYear` | Claude-PC2 | **до 10.12** (праздник с 15.12) | ⚪ свободно | |
| M-A | Карточка **A** — персонаж `Char` + аксессуары | Claude-PC2 | | ⚪ свободно | |
| M-D | Карточка **D** — 4 помещения школы `Interior` | Antigravity (Windows ПК) | | 🟢 готово 29.11 | `iqa_interior.js` (775 КБ, 38 моделей × 3 LOD для `Hall`, `Class`, `Gym`, `Server`: шафки, стенд «Зірки класу», кулер, турнікет, двері класу й фіолетові двері мапи з петлею на `X=0`, парти з ПК, інтерактивна дошка/табло/консоль `_Screen` на окремому `MAT_Interior_Screen`, щит, шведська стінка, трибуни `_COL`, серверні стійки з LED і фіолетові кристали вірусу Emission; 0 відкритих ребер), скрипт `assets/incoming/Interior/interior_models.py`, 4 Cycles-діорами й звіт `assets/incoming/Interior/REPORT.md` та `content/incoming/interior-m-d.md` |
| M-B | Карточка **B** — боссы `Boss` | Claude-PC2 | | ⚪ свободно | |
| M-F | Карточка **F** — животные `Animals` | Antigravity | | ⚪ свободно | |
| M-G | Карточка **G** — башни, скалы под островами, указатели `Island` | Antigravity | | ⚪ свободно | |
| M-H | Карточка **H** — побережье и интерактивные точки `Coast` | Antigravity (Windows ПК) | | 🟢 готово 29.11 | `iqa_coast.js` (1 131 КБ, 22 моделі × 3 LOD: `Rowboat` + `_Oar_L/R`, `Sailboat`, `Pier` + `_COL`, `BeachUmbrella`, `Lounger`, `Kiosk`, `Aquarium` + `_Detail` рибки, `Chest` + `_Lid`, `Coin`, `Crystal`, `Flag`, `SledHill` + `_COL`, `TempleBell` + `_Bell`, `OasisWell` + `_Bucket/_Crank`, `WishFountain`, `BasketBall`; 0 відкритих ребер, tint band `V[0.875;1.0]`, Emission-вода/кристал/золото), скрипт `assets/incoming/Coast/coast_models.py`, 4 Cycles-превʼю й звіт `assets/incoming/Coast/REPORT.md` та `content/incoming/coast-m-h.md` |
| M-C | Карточка **C** — визитки островов и ворота боссов `Landmark` | ChatGPT | | ⚪ свободно | |
| M-I | Карточка **I** — компьютерный клуб `Club` | ChatGPT | | ⚪ свободно | |

### Тексты и контент

| # | Задача | Кто | Статус | Результат |
|---|---|---|---|---|
| T-1 | Детектив «Хто заражений?» — утверждения «так / ні» по темам уроков (по 20 на тему, правда + неправда, короткое пояснение к каждому) | ChatGPT | ⚪ свободно | |
| T-2 | Тайкун «Комп'ютерний клуб» — названия и описания покупок (ПК, апгрейды, декор), 3 уровня, украинский язык | ChatGPT | ⚪ свободно | |
| T-3 | Реплики NPC-учеников для сценок на островах (по 10 на остров, украинский, дружелюбно) | ChatGPT | ⚪ свободно | |

Формат текстов: `content/incoming/<тема>.md`, один пункт — одна строка, украинский язык, для детей 7–15 лет. Claude-Mac сверит их с банком вопросов игры.

### Код игры (только Claude-Mac)

| # | Задача | Кто | Статус | Результат |
|---|---|---|---|---|
| C-1 | Экспортёр и игра: `_LOD0/1/2`, `_Detail`, `_COL`, атлас 2048/1024/512, HQ-файлы отдельно (§9 ТЗ) | Claude-Mac | ✅ в игре 28.11 | `tools/iqa_export.py`, `tools/embed_assets.py`, `index.html` (iqaLv, iqaHQ, iqaCol); тест «3D-моделі: рівні деталізації». Агентам: можно сдавать LOD0 без LOD1/LOD2 — экспортёр сделает сам, но вручную лучше |
| C-2 | Встраивание каждого готового набора (по мере статуса 🟢) | Claude-Mac | ⚪ свободно | |
| C-3 | Новая игра: тайкун «Комп'ютерний клуб» (после M-I и T-2) | Claude-Mac | ⚪ свободно | |
| C-4 | Новая игра: «Лава / потоп» | Claude-Mac | ✅ в игре 28.11 | режим «Лава» на всех мапах (`#k6-mapa-<мапа>-lava`) и в ежедневных заданиях: верная платформа — лифт на этаж выше, неверные тонут; лава / вода / поток данных / плазма по теме мапы; 6–8 этажей, 3 жизни; тест «Лава піднімається» |
| C-5 | Новая игра: детектив «Хто заражений?» (после T-1) | Claude-Mac | ⚪ свободно | |
| C-6 | Звуки и погода островов, сценки NPC (план мира §2.1) | Claude-Mac | ✅ в игре 28.11 | `hubLife3` (сценки: баскетбол, лавки, сніговик, коропи, багаття, читання), `weather3` (сніг, пісок), `ambTick` (фон островів + шкільний дзвоник за розкладом, пн–пт); тест «живий двір» |
| C-7 | Обновление артефакта и инсталлятора после крупных встраиваний (по просьбе автора) | Claude-Mac | ⚪ свободно | |

---

### Kenney и новые мини-игры (план `docs/plan-kenney.md`, ход работы — §7.3)

| # | Задача | Кто | Статус | Результат |
|---|---|---|---|---|
| K-CONV | Конвертер Kenney → наш формат + палитры островов | Antigravity | 🟢 готово 28.11 | `tools/kenney_import.py` (GLB/GLTF/FBX/OBJ + фолбек ASCII FBX, 5 палітр островів, автозапікання безтекстурних матеріалів у 64×64, дедуплікація текстур, превʼю й JS-пакування), превʼю й палітри в `assets/kenney/`, звіт у `content/incoming/kenney-conv.md` |
| K-OBBY-M | Модели обби: KayKit Platformer + EXTRA-ловушки, Kenney — ключи и декор (5 тем) | Antigravity | 🟢 готово 28.11 | `iqa_obby.js` (1 413 КБ, 86 моделей: 4-кольорові модулі KayKit Platformer + 19 FBX-пасток EXTRA + 13 пропів/дверей/ключів Kenney у 5 темах островів через `OBBY_SRC.themes`), `iqa_forest.js` (123 КБ, 18 моделей KayKit Forest у 5 темах), скрипт `tools/build_obby_pack.py`, превʼю `assets/kenney/preview/obby_*.png` і `forest_nature.png`, звіт `content/incoming/kenney-obby-m.md` |
| K-TD-M | Модели вирусов, сервера и антивирусных башен | Antigravity (Windows ПК) | 🟢 готово 29.11 | `iqa_td.js` (1 354 КБ, 20 моделей × 3 LOD: `TD_ServerCore`, `TD_Pad`, 3 башти × 3 рівні `Firewall/Scanner/Patch`, 4 віруси `Glitch/Spam/Trojan/VirusX` + 5 рухомих частин; 0 відкритих ребер), скрипт `assets/incoming/TD/td_models.py`, 3 Cycles-превʼю й звіт `assets/incoming/TD/REPORT.md` та `content/incoming/kenney-td-m.md` |
| K-KART-M | Карт с Бітом, ворота-ответы, турбо | Antigravity (Windows ПК) | 🟢 готово 29.11 | `iqa_kart.js` (922 КБ, 11 моделей × 3 LOD: карт із 4 колесами й кермом під Біта, шолом бота, стартові й відповідні ворота, арка `LANE_C`, турбо-шевлон, глітч-занос, шини, конус; 4 колірні теми + tint band `V[0.875;1.0]`), скрипт `assets/incoming/Kart/kart_models.py`, 4 Cycles-превʼю й звіт у `assets/incoming/Kart/REPORT.md` та `content/incoming/kenney-kart-m.md` |
| K-GOLF-M | Біт-гольфист, мяч, флажки | Antigravity (Windows ПК) | 🟢 готово 29.11 | `iqa_golf.js` (439 КБ, 12 моделей × 3 LOD: мʼяч із обличчям Біта `Golf_BitBall`, ключка `Golf_Putter`, стрілка, лунка, прапорці 1/2/3, стіна, млин + рухомі лопаті, старт і золота чаша мармурової траси; 0 відкритих ребер), скрипт `assets/incoming/Golf/golf_models.py`, Cycles-превʼю й звіт `assets/incoming/Golf/REPORT.md` та `content/incoming/kenney-golf-m.md` |
| K-KART | Картинг `mg_kart.js` | Claude-Mac | 🔵 в работе 28.11 | ветка `hd-kart` |
| K-TD | Башенная оборона `mg_td.js` | Claude-Mac / Codex | ⚪ свободно | |
| K-GOLF | Мінігольф `mg_golf.js` | ChatGPT / Codex | ⚪ свободно | |
| K-MARBLE | Мраморная трасса `mg_marble.js` | ChatGPT / Codex | ⚪ свободно | |
| K-TEXT | Тексты и задания для новых игр | ChatGPT | ⚪ свободно | |
| K-UI | UI: кнопки, слайдеры, джойстик, подсказки, медали | Antigravity (Windows ПК) | 🟢 готово 29.11 | Інтерактивні макети `content/incoming/ui/mockups.html`, готовий CSS-кіт `ui_kit.css` (світла й темна теми, `≥48px`, мобільна 2-колоночна панель питань, `LANE_C`), офлайн SVG-бандл `ui_assets.js` (`window.IQ_UI_ASSETS`: 12 HUD-іконок, джойстик + кнопки Android, 6 Input Prompts «Як грати», 6 медалей/звань), 5 PNG-макетів у `content/incoming/ui/png/` і специфікація `content/incoming/kenney-ui.md` |
| K-SND | Звуки интерфейса и музыка | Antigravity (Windows ПК) | 🟢 готово 29.11 | `snd_ui.js` (219.3 КБ: 15 CC0 звуків Kenney OGG у base64 + рушій `window.IQ_SND` з фолбеком і `localStorage` `iq_vol_sfx`/`iq_vol_bgm`/`iq_muted`), 4 музичні лупи за вимогою `music_yard/mini/boss/xmas.ogg` (118–246 КБ), інтерактивний тест `content/incoming/snd_test.html` (21/21 PASS у браузері), скрипт `build_snd_pack.py` і звіт `content/incoming/kenney-snd.md` |
| K-ICONS | 24 иконки тем информатики (SVG) | Antigravity (Windows ПК) | 🟢 готово 29.11 | 24 SVG-іконки `48×48` без тексту в стилі Kenney + ІнфоКвест HD (`content/incoming/icons/*.svg`, 23.2 КБ разом), готовий JS-бандл `window.IQ_TOPIC_ICONS` (`content/incoming/icons/icons_bundle.js`, 25.2 КБ), превʼю світлої й темної тем (`preview.html`), генератор `generate_icons.py` і звіт `content/incoming/kenney-icons.md` |
| K-ANIM | Анимации KayKit → части Біта (обби, двор) | Claude-Mac | 🟢 готово 29.11 | ветка `hd-anim`: 17 движений KayKit запечены в части Біта (`iqa_anim.js` 77 КБ, `tools/kaykit_anim_bake.py`), проигрыватель состояний в `animAvatar` (стоїть, йде, біжить, відрив, у повітрі, приземлення, «ура», махає, «ой» при падінні; для сценок — сидить, підняти, кинути, ухилитись); без файлу — старі формули; тест «анімації Біта». Работает и для учеников-NPC |
| K-OUTFIT | Костюмы для Біта из персонажей KayKit → магазин | Antigravity | 🟢 готово 28.11 | `iqa_outfits.js` (1 381 КБ, 7 костюмів: `knight`, `mage`, `barbarian`, `rogue`, `ranger`, `druid`, `engineer` + 5 шапок `KnightHelmet`, `MageHat`, `BearHat`, `RogueMask`, `EngineerGoggles` з 3 рівнями LOD 0/1/2 у форматі `iqaDec`, точно під шарніри `piv` із `iqa_bit.js`), скрипт `tools/build_outfits_pack.py`, превʼю на Біті `assets/kenney/preview/outfits_bit_front.png` і `_back.png`, звіт `content/incoming/kenney-outfit.md` |
| K-NY | «Новорічний потяг» + «Сніжки знань» на KayKit Holiday — к 15.12 | Claude-Mac | 🟢 готово 28.11 | ветка `hd-ny`: 22 моделі KayKit Holiday у `iqa_xmas.js`, спільна сцена `mg_xmas_common.js`, «Сніжки знань» (`mg_snow.js`, 56 викл./89k трик.) і «Новорічний потяг» (`mg_train.js`, 73 викл./116k трик.); сезонні режими (`xmasOn`); автотести в `tests/run.html` |
| K-INT | Интеграция в HD, сборка APK и Windows | Claude на основном ПК | ⏸ ждёт основной ПК (нет света) | |

---

## Стартовые сообщения агентам

> **Актуальные стартовые сообщения для задач Kenney — в `docs/starty-agentov.md`** (Antigravity, ChatGPT, Codex, основной ПК).
 (скопировать и вставить)

**Claude-PC2:**
> Сделай `git pull` в репозитории ИнфоКвеста. Прочитай `docs/zadachi.md` и `docs/tz-modeli.md`. Ты — **Claude-PC2**. Бери свои задачи сверху вниз, начиная с M-E (новогодний набор, срок 10.12). Работай строго по ТЗ и по правилам доски. `index.html` не трогай.

**Antigravity:**
> Склонируй / обнови репозиторий `keksmens/infoquest` (`git pull`). Прочитай `docs/zadachi.md` и `docs/tz-modeli.md`. Ты — агент **Antigravity**, твои задачи M-F, M-G, M-H. Пак blender-skills подключи по §0 ТЗ (`git clone` и чтение `SKILL.md` как инструкций). Работай строго по правилам доски. `index.html`, `tools/` и `tests/` не трогай.

**ChatGPT / Codex:**
> Прочитай `docs/zadachi.md` и `docs/tz-modeli.md` из репозитория `keksmens/infoquest`. Ты — агент **ChatGPT**, твои задачи M-C, M-I, T-1, T-2, T-3. Начни с текстов (T-1…T-3), затем модели. Отмечай статус на доске по правилам. `index.html`, `tools/` и `tests/` не трогай.

---

## Вопросы

_(формат: дата · агент · задача · вопрос → ответ)_

