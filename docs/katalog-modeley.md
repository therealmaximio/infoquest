# Каталог 3D-моделей ІнфоКвеста

Дата: 30.11.2026, ветка `hd`. Каталог описывает все модели игры: вшитый пакет `IQA` в `index.html` и файлы `iqa_*.js`.

**Как обновить.**
1. `node tools/library/inventory.js` — пересчитывает `assets/library/inventory.json` и таблицы ниже (между метками `TABLES`). Текст вне меток пишется руками.
2. `blender -b --factory-startup -P tools/library/preview_sheets.py` — перерисовывает листы превью в `assets/library/preview/`.

**Как читать таблицы.**
- **Треугольники LOD0 / 1 / 2** — мощные / средние / слабые ПК. У моделей `IQA` LOD0 и LOD1 лежат в `iqa_lod0.js` и `iqa_lod1.js`, а в `index.html` вшит самый простой уровень.
- **В игре** — «важное»: id модели встречается в коде (`index.html`, `mg_*.js`), рядом первая строка. «id собирается в коде» — имя склеивается из частей (`"Lookout_" + тема`), поэтому ссылка найдена по шаблону. «✖ не используется» — модель загружается, но нигде не ставится.
- **Размер** — габариты LOD0 в метрах игры. У моделей из частей на шарнирах (животные, костюмы) это размер самой крупной части, а не всей фигуры.
- **Исходник** — скрипт в репозитории или пометка, что исходника здесь нет.

Листы превью: [деревья](../assets/library/preview/trees.jpg) · [школа снаружи](../assets/library/preview/school_out.jpg) · [школа внутри](../assets/library/preview/school_in.jpg) · [острова](../assets/library/preview/islands.jpg) · [картинг](../assets/library/preview/kart.jpg) · [паркур](../assets/library/preview/obby.jpg) · [персонажи](../assets/library/preview/chars.jpg) · [животные](../assets/library/preview/animals.jpg) · [праздничные](../assets/library/preview/holiday.jpg). На листах модели подогнаны под клетку, масштаб между ними не сохранён.

## Главное

- В игре **342 модели** в 13 пакетах, из них **243 реально стоят в сценах**.
- Стилей два, и они не смешиваются в одной сцене (правило `docs/plan-kenney.md` §1):
  - **HD** — свои модели с нарисованным атласом, 2–10 тыс. треугольников, три уровня детализации (острова, школа снаружи);
  - **плоский лоу-поли** — KayKit / Kenney и ранние свои наборы на палитре, 50–1 500 треугольников, один уровень (клуб, паркур, лес, новогодние мини-игры).
- **Паркур: 85 из 93 моделей не используются.** `iqa_obby.js` (1,4 МБ) содержит полный набор KayKit — платформы, пилы, шипы, пружины, флаги, ключи, сундуки, — но игра берёт из него только `OBK_crate` и `OBK_barrel`. Здесь не хватает не моделей, а расстановки.
- **Исходников нет в репозитории** у шести пакетов: Біт, боссы, животные, клуб, новогодний двор, `iqa_world.js`. Они лежат у автора в папке `Game asset`. Пока их нет здесь, эти модели нельзя пересобрать или поправить.
- У клуба, боссов и `iqa_world.js` все три уровня детализации одинаковые (модели и так лёгкие). Это не ошибка.

## Пробелы по категориям

| Категория | Что есть | Чего не хватает |
|---|---|---|
| Деревья и растения | По 1–3 HD-дерева на остров (яблоня, осеннее, ель, сакура, сосна, бамбук, кактус, пальма, кипарис, олива). KayKit Forest: 6 деревьев, 4 куста, 2 травы — плоские, для картинга и мап | **Кустов, живых изгородей, цветов и клумб в HD-стиле нет вообще.** Нет лиственных деревьев центра кроме яблони (берёза, дуб, каштан), нет сезонных вариантов одного дерева (весна в цвету / лето / осень / зима), пней, брёвен, грибов |
| Школа снаружи | 15 крупных объектов: школа, автобус, фонтан, фонарь, лавка, горка, карусель, баскетбольное кольцо, подиум, ларьки, маяк, шар | **Нет «связующих» мелочей двора:** забор и ворота школы, клумбы, урна, стенд объявлений, флагшток, велопарковка, питьевой фонтанчик. Спортплощадка — только кольцо: нет футбольных ворот, турника, беговой дорожки, скамьи запасных |
| Школа внутри | Только клуб: 15 плоских моделей (ПК трёх уровней, стол, кресло, сервер, касса, автомат) | **Класса нет совсем:** парта, стул, доска, стол учителя, шкаф, стеллаж с книгами, растение в кадке, глобус, часы, шкафчики коридора. Карточка D из `docs/tz-modeli.md` (4 комнаты) не выполнена |
| Декорации островов | 80 моделей, самая полная категория: дома, ворота, колодцы, заборы, пропы всех 4 островов, башни, скалы, визитки, ворота боссов | Мелкие пробелы: у зимы и пустыни нет моста, у античного — отдельного моста и фонаря; нет общих камней и травы в HD-стиле (только KayKit) |
| Картинг | 11 моделей: карт, колёса, руль, ворота старта и ответов, конус, покрышки, турбо, лужа | **Нет окружения трассы:** бордюры-поребрики, трибуны, флаги и растяжки, стрелки поворота, светофор старта, бокс-гараж, пьедестал, стопки шин. `Kart_AnswerArch` сделана, но не стоит |
| Паркур / обби | 93 модели, полный набор KayKit + 4 свои | Моделей хватает. Нет **мостиков** (верёвочный, дощатый) и платформ в теме островов — весь набор «игрушечный» разноцветный. Главный пробел — расстановка в игре (задача для того, кто правит `index.html`) |
| Боссы и персонажи | Біт, 23 шапки, 7 костюмов, 4 босса с руками | Нет учеников-NPC и учителя (карточка A из `docs/tz-modeli.md`) |
| Животные | 17 животных на шарнирах, 3 уровня | Пробелов нет |
| Праздничные | Новогодний двор (11), KayKit Holiday (22), Kenney Holiday (9) | Только зима. Нет 1 сентября, Дня вышиванки, Пасхи, выпускного — если такие события нужны |

## Библиотека новых моделей (этап 2, 30.11.2026)

Двадцать наборов закрывают пробелы из таблицы выше. Они лежат в `assets/library/<набор>/` и **в игру ещё не встроены**: `index.html` не менялся.

| Набор | Категория | Моделей | Треуг. LOD0 / 1 / 2 | Пакет | Превью | Отчёт |
|---|---|---|---|---|---|---|
| `Classroom` | школа внутри | 16 | 7 654 / 3 342 / 1 082 | `classroom.json`, 442 КБ | [сценка](../assets/library/classroom/preview_scene.jpg) · [LOD](../assets/library/classroom/preview_lods.jpg) | `content/incoming/library-classroom.md` |
| `Hall` | школа внутри | 15 | 5 804 / 2 716 / 960 | `hall.json`, 321 КБ | [сценка](../assets/library/hall/preview_scene.jpg) · [LOD](../assets/library/hall/preview_lods.jpg) | `content/incoming/library-hall.md` |
| `Gym` | школа внутри | 14 | 5 758 / 2 806 / 1 102 | `gym.json`, 346 КБ | [сценка](../assets/library/gym/preview_scene.jpg) · [LOD](../assets/library/gym/preview_lods.jpg) | `content/incoming/library-gym.md` |
| `Server` | школа внутри | 14 | 4 326 / 2 218 / 970 | `server.json`, 303 КБ | [сценка](../assets/library/server/preview_scene.jpg) · [LOD](../assets/library/server/preview_lods.jpg) | `content/incoming/library-server.md` |
| `Rooms` | школа внутри | 24 (4 комнаты × 6 частей) | 1 692 (без уровней) | `rooms.json`, 111 КБ | [сценка](../assets/library/rooms/preview_scene.jpg) | `content/incoming/library-rooms.md` |
| `Yard` | школа снаружи | 22 | 16944 / 8180 / 3148 | `yard.json`, 929 КБ | [сценка](../assets/library/yard/preview_scene.jpg) · [LOD](../assets/library/yard/preview_lods.jpg) | `content/incoming/library-yard.md` |
| `Flora` | деревья и растения | 21 | 13 812 / 5 416 / 2 972 | `flora.json`, 750 КБ | [сценка](../assets/library/flora/preview_scene.jpg) · [LOD](../assets/library/flora/preview_lods.jpg) | `content/incoming/library-flora.md` |
| `Track` | картинг | 14 | 7 796 / 3 764 / 1 344 | `track.json`, 432 КБ | [сценка](../assets/library/track/preview_scene.jpg) · [LOD](../assets/library/track/preview_lods.jpg) | `content/incoming/library-track.md` |
| `Bridges` | паркур / обби | 10 | 10 856 / 5 084 / 1 496 | `bridges.json`, 564 КБ | [сценка](../assets/library/bridges/preview_scene.jpg) · [LOD](../assets/library/bridges/preview_lods.jpg) | `content/incoming/library-bridges.md` |
| `Kids` | боссы и персонажи | 36 (6 персонажей × 6 частей) | 15 416 / 7 604 / 2 820 | `kids.json`, 753 КБ | [сценка](../assets/library/kids/preview_scene.jpg) · [LOD](../assets/library/kids/preview_lods.jpg) | `content/incoming/library-kids.md` |
| `Bots` | боссы и персонажи | 42 (6 роботов × 6 частей + 6 аксессуаров) | 18664 / 9224 / 3596 | `bots.json`, 919 КБ | [сценка](../assets/library/bots/preview_scene.jpg) · [LOD](../assets/library/bots/preview_lods.jpg) | `content/incoming/library-bots.md` |
| `ObbyKids` | боссы и персонажи | 36 (6 персонажей × 6 частей) | 18 700 / 7 692 / 1 496 | `obbykids.json`, 790 КБ | [сценка](../assets/library/obbykids/preview_scene.jpg) · [LOD](../assets/library/obbykids/preview_lods.jpg) | `content/incoming/library-obbykids.md` |
| `Fest` | праздничные | 20 | 15 472 / 7 656 / 2 780 | `fest.json`, 790 КБ | [сценка](../assets/library/fest/preview_scene.jpg) · [LOD](../assets/library/fest/preview_lods.jpg) | `content/incoming/library-fest.md` |
| `NordicIsle` | острова · Зима | 29 | 20608 / 10184 / 3612 | `nordicisle.json`, 1029 КБ | [сценка](../assets/library/nordicisle/preview_scene.jpg) · [LOD](../assets/library/nordicisle/preview_lods.jpg) | `content/incoming/library-nordicisle.md` |
| `SakuraIsle` | острова · Сакура | 28 | 18 928 / 8 676 / 3 152 | `sakuraisle.json`, 946 КБ | [сценка](../assets/library/sakuraisle/preview_scene.jpg) · [LOD](../assets/library/sakuraisle/preview_lods.jpg) | `content/incoming/library-sakuraisle.md` |
| `DesertIsle` | острова · Пустыня | 28 | 17 976 / 8 956 / 3 192 | `desertisle.json`, 936 КБ | [сценка](../assets/library/desertisle/preview_scene.jpg) · [LOD](../assets/library/desertisle/preview_lods.jpg) | `content/incoming/library-desertisle.md` |
| `AncientIsle` | острова · Античный | 28 | 21 436 / 10 056 / 3 712 | `ancientisle.json`, 1063 КБ | [сценка](../assets/library/ancientisle/preview_scene.jpg) · [LOD](../assets/library/ancientisle/preview_lods.jpg) | `content/incoming/library-ancientisle.md` |
| `Zoo` | животные | 70 (10 животных × 7 частей) | 16 316 / 7 736 / 2 976 | `zoo.json`, 797 КБ | [сценка](../assets/library/zoo/preview_scene.jpg) · [LOD](../assets/library/zoo/preview_lods.jpg) | `content/incoming/library-zoo.md` |
| `KartPark` | картинг | 29 | 22 756 / 10 640 / 3 292 | `kartpark.json`, 1145 КБ | [сценка](../assets/library/kartpark/preview_scene.jpg) · [LOD](../assets/library/kartpark/preview_lods.jpg) | `content/incoming/library-kartpark.md` |
| `Deathrun` | паркур / обби | 46 | 15 040 / 7 372 / 2 760 | `deathrun.json`, 855 КБ | [сценка](../assets/library/deathrun/preview_scene.jpg) · [LOD](../assets/library/deathrun/preview_lods.jpg) | `content/incoming/library-deathrun.md` |

- **Стиль** — «пухлый» мультяшный лоу-поли: толстые округлые формы, крупные скосы, шары на столбиках, сочные цвета.
- **Исходники** — `assets/src/<набор>_props.py` и общий каркас `assets/src/iqkit.py` (атлас, детали, уровни детализации, превью). Экспорт — существующим `tools/iqa_export.py`; команды есть в каждом отчёте.
- **Острова:** у каждого из четырёх наборов 15 основных моделей, 5 вторых вариантов (`_B`) и 8 дополнительных для расстановки.
- **НПС и сайд-квесты:** роботы `Bots` в стиле Біта и двенадцать новых поручений для них — `sq_extra.js`, описание `content/incoming/side-quests.md`.
- **Единый стиль всей игры:** рецепт света, неба и материала, таблица замен по локациям и порядок работ — `docs/plan-style.md`; стенд на three.js с переключением «аркада / как в игре» — `assets/library/style/demo.html`.
- **Картинг в «аркадном» стиле:** из чего складывается вид, как собрать трассу и откуда ещё брать модели (локальные наборы Kenney, CC0-источники, что брать нельзя) — `docs/plan-kart-style.md`.
- **«Смертельная дорожка»:** кроме моделей есть данные для игры — `assets/library/deathrun/deathrun_course.json` (ловушки, шаблоны участков, правила сборки) и описание `docs/plan-deathrun.md`.
- **Проверка стыков:** `tools/library/check_joints.py` ищет зазоры между частями тела у животных и персонажей.
- **Собранные локации школы:** `assets/library/locations/` — файлы расстановки и черновые рендеры восьми локаций (`tools/library/build_locations.py`).
- **Что осталось из пробелов:** выражения лица и подкраска персонажей (карточка A сделана упрощённо), дверные и оконные проёмы в стенах комнат, расстановка набора KayKit из `iqa_obby.js`.

<!-- TABLES:BEGIN -->
| Категория | Моделей | Стоят в игре | Треугольников LOD0 / LOD1 / LOD2 |
|---|---|---|---|
| Деревья и растения | 26 | 22 | 55334 / 20932 / 3123 |
| Школа снаружи (центральный остров) | 15 | 15 | 72624 / 29978 / 5855 |
| Школа внутри (классы, клуб) | 15 | 15 | 3816 / 3816 / 3816 |
| Декорации островов | 126 | 91 | 247497 / 105203 / 38170 |
| Картинг | 11 | 10 | 11356 / 5082 / 1836 |
| Паркур / обби | 93 | 8 | 42949 / 2476 / 1468 |
| Боссы и персонажи | 39 | 39 | 83852 / 40477 / 15325 |
| Животные | 17 | 17 | 29648 / 17260 / 11208 |
| Праздничные | 42 | 38 | 40599 / 9764 / 7052 |
| Прочее (мини-игры) | 4 | 2 | 192 / 0 / 0 |
| **Всего** | **388** | **257** | |

### Деревья и растения

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `A_Cypress` | IQA + lod0/1 | Античный | 5185 / 2073 / 307 | 1.91 × 3.7 × 1.87 | ✔ index.html:5570 | assets/src/ancient_props.py |
| `A_OliveTree` | IQA + lod0/1 | Античный | 7076 / 2830 / 372 | 3.05 × 2.68 × 1.4 | ✔ index.html:5570 | assets/src/ancient_props.py |
| `FirTree` | IQA + lod0/1 | Зима | 4746 / 1898 / 316 | 1.95 × 3.18 × 1.95 | ✔ index.html:5567 | assets/src/nordic_props.py |
| `K_TreeSnowA` | IQA | Зима | 378 / — / — | 1.19 × 1.92 × 1.19 | ✔ index.html:5568 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_TreeSnowB` | IQA | Зима | 374 / — / — | 1.25 × 1.97 × 1.25 | ✔ index.html:5568 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_TreeSnowC` | IQA | Зима | 234 / — / — | 1.19 × 1.92 × 1.19 | ✔ index.html:5568 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `FR_Bush_1_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 72 / — / — | 0.27 × 0.23 × 0.23 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Bush_2_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 44 / — / — | 0.53 × 0.53 × 0.53 | ✔ mg_kart.js:107 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Bush_3_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 208 / — / — | 1.03 × 0.49 × 1.03 | ✔ index.html:11760 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Bush_4_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 44 / — / — | 0.58 × 0.43 × 0.58 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Grass_1_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 44 / — / — | 0.34 × 0.56 × 0.15 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Grass_2_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 44 / — / — | 0.15 × 0.92 × 0.25 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Tree_1_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 530 / — / — | 3.18 × 4.16 × 3.25 | ✔ mg_kart.js:105 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Tree_2_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 336 / — / — | 2.6 × 4.67 × 2 | ✔ mg_kart.js:105 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Tree_3_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 978 / — / — | 3.09 × 3.51 × 3.09 | ✔ mg_kart.js:105 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Tree_4_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 404 / — / — | 2.01 × 5.27 × 2 | ✔ mg_kart.js:105 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Tree_Bare_1_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 324 / — / — | 1.13 × 2.86 × 1.03 | ✔ mg_kart.js:105 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Tree_Bare_2_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 404 / — / — | 1.2 × 3.84 × 0.6 | ✔ index.html:11759 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `D_Cactus` | IQA + lod0/1 | Пустыня | 3092 / 1235 / 226 | 2.13 × 2.44 × 1.89 | ✔ index.html:5564 | assets/src/desert_props.py |
| `D_DatePalm` | IQA + lod0/1 | Пустыня | 3882 / 1552 / 168 | 2.65 × 3.08 × 2.7 | ✔ index.html:5564 | assets/src/desert_props.py |
| `BambooGrove` | IQA + lod0/1 | Сакура | 7208 / 2882 / 244 | 3.77 × 2.95 × 2.68 | ✔ index.html:5592 | assets/src/japanese_props.py |
| `CherryTree` | IQA + lod0/1 | Сакура | 5014 / 2027 / 346 | 2.9 × 3.14 × 2.3 | ✔ index.html:5569 | assets/src/japanese_props.py |
| `PineTree` | IQA + lod0/1 | Сакура | 7523 / 3009 / 392 | 3.42 × 3.42 × 1.63 | ✔ index.html:5569 | assets/src/japanese_props.py |
| `K_TreeDecorated` | IQA | Центр, новогодний двор | 810 / — / — | 1.25 × 2.29 × 1.25 | ✔ index.html:9274 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `S_AppleTree` | IQA + lod0/1 | Центр | 3522 / 1714 / 396 | 2.22 × 2.82 × 1.96 | ✔ index.html:5563 | assets/src/school_props.py |
| `S_AutumnTree` | IQA + lod0/1 | Центр | 2858 / 1712 / 356 | 2.36 × 3.04 × 2.25 | ✔ index.html:5563 | assets/src/school_props.py |

### Школа снаружи (центральный остров)

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `S_BasketballHoop` | IQA + lod0/1 | Центр | 3388 / 1462 / 316 | 1.78 × 3.35 × 1.67 | ✔ index.html:8339 | assets/src/school_props.py |
| `S_Bench` | IQA + lod0/1 | Центр | 3532 / 1410 / 256 | 1.78 × 1.32 × 0.88 | ✔ index.html:8229 | assets/src/school_props.py |
| `S_Building` | IQA + lod0/1 | Центр | 10624 / 4249 / 622 | 11.2 × 8.35 × 8.05 | ✔ index.html:5613 | assets/src/school_buildings.py |
| `S_Bus` | IQA + lod0/1 | Центр | 3536 / 1414 / 222 | 4.14 × 2.05 × 1.74 | ✔ index.html:5613 | assets/src/school_props.py |
| `S_CandyStall` | IQA + lod0/1 | Центр | 6400 / 2560 / 394 | 4.06 × 2.67 × 1.63 | ✔ index.html:5613 | assets/src/school_props.py |
| `S_Fountain` | IQA + lod0/1 | Центр | 3002 / 1742 / 524 | 4.1 × 2.93 × 4.1 | ✔ index.html:5613 | assets/src/school_props.py |
| `S_Fountain_W` | IQA | Центр | 1248 / — / — | 4.1 × 2.93 × 4.1 | ✔ (id собирается в коде) index.html:6500 | assets/src/school_props.py |
| `S_HotAirBalloon` | IQA + lod0/1 | Центр | 8388 / 3354 / 522 | 4.94 × 6.95 × 4.94 | ✔ index.html:5618 | assets/src/school_props.py |
| `S_Lighthouse` | IQA + lod0/1 | Центр | 3608 / 2164 / 807 | 5.97 × 9.34 × 5.8 | ✔ index.html:5613 | assets/src/school_buildings.py |
| `S_MerryGoRound` | IQA + lod0/1 | Центр | 5868 / 2346 / 364 | 3.02 × 1.29 × 3.02 | ✔ index.html:5618 | assets/src/school_props.py |
| `S_Podium` | IQA + lod0/1 | Центр | 3800 / 1520 / 304 | 2.76 × 1.79 × 0.92 | ✔ index.html:5618 | assets/src/school_props.py |
| `S_PopcornCart` | IQA + lod0/1 | Центр | 4920 / 1968 / 302 | 2.49 × 2.34 × 1.35 | ✔ index.html:5613 | assets/src/school_props.py |
| `S_RobotStatue` | IQA + lod0/1 | Центр | 5146 / 2125 / 456 | 1.8 × 2.8 × 1.52 | ✔ index.html:5613 | assets/src/school_props.py |
| `S_Slide` | IQA + lod0/1 | Центр | 3904 / 1560 / 396 | 4.89 × 3.9 × 2.92 | ✔ index.html:5613 | assets/src/school_props.py |
| `S_StreetLamp` | IQA + lod0/1 | Центр | 5260 / 2104 / 370 | 1.25 × 2.58 × 1.25 | ✔ index.html:8258 | assets/src/school_props.py |

### Школа внутри (классы, клуб)

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `Assembler` | iqa_club.js | тайкун «Комп'ютерний клуб» | 228 / 228 / 228 | 1.9 × 2.78 × 1.7 | ✔ index.html:5747 | нет в репозитории (Game asset) |
| `Carpet` | iqa_club.js | тайкун «Комп'ютерний клуб» | 144 / 144 / 144 | 12 × 0.04 × 8 | ✔ index.html:5729 | нет в репозитории (Game asset) |
| `CashDesk` | iqa_club.js | тайкун «Комп'ютерний клуб» | 132 / 132 / 132 | 2.5 × 1.67 × 0.9 | ✔ index.html:5745 | нет в репозитории (Game asset) |
| `Chair` | iqa_club.js | тайкун «Комп'ютерний клуб» | 516 / 516 / 516 | 0.71 × 1.54 × 0.75 | ✔ index.html:5718 | нет в репозитории (Game asset) |
| `Conveyor` | iqa_club.js | тайкун «Комп'ютерний клуб» | 168 / 168 / 168 | 2 × 0.95 × 1.02 | ✔ index.html:5746 | нет в репозитории (Game asset) |
| `Desk` | iqa_club.js | тайкун «Комп'ютерний клуб» | 60 / 60 / 60 | 1.7 × 0.76 × 0.86 | ✔ index.html:5718 | нет в репозитории (Game asset) |
| `NeonSign` | iqa_club.js | тайкун «Комп'ютерний клуб» | 204 / 204 / 204 | 6.4 × 1.8 × 0.16 | ✔ index.html:5725 | нет в репозитории (Game asset) |
| `PC_Gamer` | iqa_club.js | тайкун «Комп'ютерний клуб» | 300 / 300 / 300 | 1.91 × 0.67 × 0.69 | ✔ index.html:5683 | нет в репозитории (Game asset) |
| `PC_Normal` | iqa_club.js | тайкун «Комп'ютерний клуб» | 144 / 144 / 144 | 1.17 × 0.63 × 0.65 | ✔ index.html:5683 | нет в репозитории (Game asset) |
| `PC_Old` | iqa_club.js | тайкун «Комп'ютерний клуб» | 120 / 120 / 120 | 0.98 × 0.56 × 0.73 | ✔ index.html:5683 | нет в репозитории (Game asset) |
| `PCBox` | iqa_club.js | тайкун «Комп'ютерний клуб» | 48 / 48 / 48 | 0.52 × 0.41 × 0.54 | ✔ index.html:5749 | нет в репозитории (Game asset) |
| `ServerRack` | iqa_club.js | тайкун «Комп'ютерний клуб» | 696 / 696 / 696 | 0.94 × 2.25 × 1.06 | ✔ index.html:5731 | нет в репозитории (Game asset) |
| `Speaker` | iqa_club.js | тайкун «Комп'ютерний клуб» | 264 / 264 / 264 | 0.62 × 1.6 × 0.55 | ✔ index.html:5730 | нет в репозитории (Game asset) |
| `Vending` | iqa_club.js | тайкун «Комп'ютерний клуб» | 516 / 516 / 516 | 1.24 × 2.1 × 0.95 | ✔ index.html:5728 | нет в репозитории (Game asset) |
| `Warehouse` | iqa_club.js | тайкун «Комп'ютерний клуб» | 276 / 276 / 276 | 2 × 2.2 × 1 | ✔ index.html:5747 | нет в репозитории (Game asset) |

### Декорации островов

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `A_Amphorae` | IQA + lod0/1 | Античный | 5360 / 2144 / 400 | 2.22 × 1.33 × 1.7 | ✔ index.html:5592 | assets/src/ancient_props.py |
| `A_Arch` | IQA + lod0/1 | Античный | 1628 / 914 / 220 | 2.96 × 3.42 × 0.8 | ✔ index.html:5613 | assets/src/ancient_props.py |
| `A_Balustrade` | IQA + lod0/1 | Античный | 6148 / 2458 / 596 | 3.68 × 1.65 × 0.66 | ✔ index.html:6707 | assets/src/ancient_props.py |
| `A_Bench` | IQA + lod0/1 | Античный | 840 / 504 / 212 | 2.5 × 0.66 × 0.86 | ✔ index.html:5592 | assets/src/ancient_props.py |
| `A_Brazier` | IQA + lod0/1 | Античный | 3994 / 1750 / 386 | 1.85 × 2.4 × 1.3 | ✔ index.html:5592 | assets/src/ancient_props.py |
| `A_Fountain` | IQA + lod0/1 | Античный | 2304 / 1282 / 284 | 3.9 × 2.64 × 3.9 | ✔ index.html:5618 | assets/src/ancient_props.py |
| `A_Fountain_W` | IQA | Античный | 558 / — / — | 3.9 × 2.64 × 3.9 | ✔ (id собирается в коде) index.html:6500 | assets/src/ancient_props.py |
| `A_MarketStall` | IQA + lod0/1 | Античный | 4338 / 2316 / 504 | 3.77 × 2.65 × 2.02 | ✔ index.html:6626 | assets/src/ancient_props.py |
| `A_Ruins` | IQA + lod0/1 | Античный | 2687 / 1365 / 289 | 3.71 × 1.94 × 2.56 | ✔ index.html:5592 | assets/src/ancient_props.py |
| `A_Temple` | IQA + lod0/1 | Античный | 9062 / 3623 / 770 | 5.64 × 5.24 × 7.34 | ✔ index.html:5613 | assets/src/ancient_temple.py |
| `A_Tholos` | IQA + lod0/1 | Античный | 9910 / 4380 / 1222 | 6.7 × 5.67 × 6.7 | ✔ index.html:5613 | assets/src/ancient_tholos.py |
| `Gate_Ancient` | iqa_bosses.js | Античный | 552 / 552 / 552 | 8.1 × 8.06 × 1.4 | ✔ (id собирается в коде) index.html:9097 | нет в репозитории (Game asset) |
| `Lookout_Ancient` | iqa_world.js | Античный | 1560 / 1560 / 1560 | 6.66 × 12.78 × 6.68 | ✔ (id собирается в коде) index.html:9017 | нет в репозитории (Game asset) |
| `Rock_Ancient_1` | iqa_world.js | Античный | 428 / 428 / 428 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_Ancient_2` | iqa_world.js | Античный | 428 / 428 / 428 | 2.08 × 1 × 2.13 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_Ancient_3` | iqa_world.js | Античный | 428 / 428 / 428 | 2.1 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Beach` | iqa_world.js | все острова | 1124 / 876 / 748 | 5.53 × 2.92 × 5 | ✔ index.html:8618 | нет в репозитории (Game asset) |
| `Boat` | iqa_world.js | все острова | 244 / 244 / 244 | 2.92 × 0.82 × 3.8 | ✔ index.html:8582 | нет в репозитории (Game asset) |
| `Kiosk` | iqa_world.js | все острова | 710 / 710 / 710 | 2.8 × 3.48 × 1.78 | ✔ index.html:9292 | нет в репозитории (Game asset) |
| `Signpost` | iqa_world.js | все острова | 256 / 256 / 256 | 1 × 4.8 × 1 | ✔ index.html:8950 | нет в репозитории (Game asset) |
| `Fence` | IQA + lod0/1 | Зима | 3676 / 1522 / 346 | 4.06 × 1.62 × 0.95 | ✔ index.html:6707 | assets/src/nordic_props.py |
| `Firewood` | IQA + lod0/1 | Зима | 1994 / 1196 / 314 | 3.21 × 1.36 × 1.92 | ✔ index.html:5592 | assets/src/nordic_props.py |
| `Gate` | IQA + lod0/1 | Зима | 3486 / 2090 / 574 | 5.87 × 3.44 × 1.61 | ✔ index.html:5613 | assets/src/nordic_props.py |
| `Rocks` | IQA + lod0/1 | Зима | 3420 / 1440 / 240 | 2.83 × 1.94 × 2.13 | ✔ index.html:5592 | assets/src/nordic_props.py |
| `SledGifts` | IQA + lod0/1 | Зима | 4092 / 1636 / 324 | 0.98 × 1.34 × 2.06 | ✔ index.html:5592 | assets/src/nordic_props.py |
| `Snowman` | IQA + lod0/1 | Зима | 2909 / 1745 / 400 | 1.96 × 2.5 × 2.02 | ✔ index.html:5592 | assets/src/nordic_props.py |
| `Snowy_AlpineHouse` | IQA + lod0/1 | Зима | 7585 / 3891 / 941 | 6 × 5.01 × 5.04 | ✔ index.html:5613 | assets/src/nordic_house.py |
| `Well` | IQA + lod0/1 | Зима | 5538 / 2215 / 484 | 3.04 × 2.3 × 2.81 | ✔ index.html:5592 | assets/src/nordic_props.py |
| `Gate_Nordic` | iqa_bosses.js | Зима | 732 / 732 / 732 | 8.2 × 7.56 × 1.64 | ✔ (id собирается в коде) index.html:9097 | нет в репозитории (Game asset) |
| `GlitchTower` | iqa_bosses.js | Зима | 668 / 668 / 668 | 6.6 × 12.03 × 6.6 | ✔ index.html:9047 | нет в репозитории (Game asset) |
| `Lookout_Nordic` | iqa_world.js | Зима | 1240 / 1240 / 1240 | 6.64 × 12.44 × 6.66 | ✔ (id собирается в коде) index.html:9017 | нет в репозитории (Game asset) |
| `Rock_Nordic_1` | iqa_world.js | Зима | 428 / 428 / 428 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_Nordic_2` | iqa_world.js | Зима | 428 / 428 / 428 | 2.07 × 1 × 2.05 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_Nordic_3` | iqa_world.js | Зима | 428 / 428 / 428 | 2.09 × 1 × 2.08 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `FR_Rock_1_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 48 / — / — | 0.58 × 0.54 × 0.61 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Rock_1_C_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 48 / — / — | 0.52 × 0.54 × 0.6 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Rock_2_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 12 / — / — | 0.22 × 0.22 × 0.22 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Rock_2_D_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 108 / — / — | 1.71 × 1.74 × 1.71 | ✔ index.html:11761 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Rock_3_A_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 84 / — / — | 0.96 × 0.86 × 0.81 | ✔ index.html:11762 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `FR_Rock_3_F_Color1` | iqa_forest.js | картинг и мапы, 5 тем палитры | 84 / — / — | 1.09 × 1.18 × 1.19 | ✔ index.html:11759 | tools/build_obby_pack.py (GLB KayKit Forest вне репозитория) |
| `K_Lantern` | IQA | мапы (glass / zones / words) | 172 / — / — | 0.53 × 1.74 × 0.45 | ✔ index.html:5613 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_RockTallA` | IQA | мапы (glass / zones / words) | 136 / — / — | 0.98 × 1 × 0.68 | ✔ index.html:11757 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_RockTallB` | IQA | мапы (glass / zones / words) | 172 / — / — | 0.76 × 0.88 × 0.77 | ✔ index.html:11757 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_RockTallC` | IQA | мапы (glass / zones / words) | 37 / — / — | 0.46 × 0.78 × 0.44 | ✔ index.html:11757 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `D_AdobeHouse` | IQA + lod0/1 | Пустыня | 5117 / 3047 / 755 | 7.34 × 3.57 × 7.93 | ✔ index.html:5613 | assets/src/desert_adobe_house.py |
| `D_Barrels` | IQA + lod0/1 | Пустыня | 3574 / 1428 / 248 | 3.43 × 1.49 × 2.73 | ✔ index.html:5592 | assets/src/desert_props.py |
| `D_BazaarStall` | IQA + lod0/1 | Пустыня | 5062 / 2024 / 416 | 4.87 × 2.9 × 3.61 | ✔ index.html:6630 | assets/src/desert_props.py |
| `D_Campfire` | IQA + lod0/1 | Пустыня | 4191 / 2025 / 380 | 3.13 × 1.26 × 3.22 | ✔ index.html:5592 | assets/src/desert_props.py |
| `D_Cargo` | IQA + lod0/1 | Пустыня | 5792 / 2316 / 384 | 4.2 × 1.21 × 2.85 | ✔ index.html:6630 | assets/src/desert_props.py |
| `D_DomeHut` | IQA + lod0/1 | Пустыня | 4190 / 1676 / 462 | 4.34 × 4.43 × 5.25 | ✔ index.html:5613 | assets/src/desert_dome_hut.py |
| `D_Gate` | IQA + lod0/1 | Пустыня | 5802 / 2320 / 562 | 7.68 × 3.8 × 1.97 | ✔ index.html:5613 | assets/src/desert_props.py |
| `D_Rocks` | IQA + lod0/1 | Пустыня | 4230 / 1692 / 274 | 3.63 × 1.48 × 2.68 | ✔ index.html:5592 | assets/src/desert_props.py |
| `D_RopeFence` | IQA + lod0/1 | Пустыня | 3486 / 2082 / 376 | 4.17 × 1.55 × 1.11 | ✔ index.html:6707 | assets/src/desert_props.py |
| `D_Well` | IQA + lod0/1 | Пустыня | 1708 / 1022 / 274 | 3.62 × 1.85 × 2.99 | ✔ index.html:6637 | assets/src/desert_props.py |
| `Gate_Desert` | iqa_bosses.js | Пустыня | 596 / 596 / 596 | 6.9 × 7.42 × 1.9 | ✔ (id собирается в коде) index.html:9097 | нет в репозитории (Game asset) |
| `TrojanHorse` | iqa_bosses.js | Пустыня | 752 / 752 / 752 | 8.94 × 8.6 × 4.74 | ✔ index.html:9053 | нет в репозитории (Game asset) |
| `Lookout_Desert` | iqa_world.js | Пустыня | 1132 / 1132 / 1132 | 6.64 × 10.97 × 6.66 | ✔ (id собирается в коде) index.html:9017 | нет в репозитории (Game asset) |
| `Rock_Desert_1` | iqa_world.js | Пустыня | 268 / 268 / 268 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_Desert_2` | iqa_world.js | Пустыня | 268 / 268 / 268 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_Desert_3` | iqa_world.js | Пустыня | 268 / 268 / 268 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `BambooFence` | IQA + lod0/1 | Сакура | 10234 / 4093 / 576 | 5.2 × 2.69 × 1.05 | ✔ index.html:8825 | assets/src/japanese_props.py |
| `Bridge` | IQA + lod0/1 | Сакура | 3420 / 2052 / 588 | 4.69 × 1.92 × 1.9 | ✔ index.html:5618 | assets/src/japanese_props.py |
| `Fountain` | IQA + lod0/1 | Сакура | 4020 / 1701 / 150 | 3.39 × 1.75 × 2.55 | ✔ index.html:5618 | assets/src/japanese_props.py |
| `Fountain_W` | IQA | Сакура | 194 / — / — | 3.39 × 1.75 × 2.55 | ✔ (id собирается в коде) index.html:6500 | assets/src/japanese_props.py |
| `Pagoda` | IQA + lod0/1 | Сакура | 34284 / 4499 / 1418 | 6.37 × 7.54 × 6.74 | ✔ index.html:5613 | assets/src/japanese_pagoda.py |
| `PlainBambooFence` | IQA | Сакура | 652 / — / — | 5.24 × 2.23 × 0.42 | ✔ index.html:6707 | assets/src/japanese_fence_plain.py |
| `SakeBarrels` | IQA + lod0/1 | Сакура | 7472 / 2988 / 384 | 1.95 × 1.74 × 1.95 | ✔ index.html:5592 | assets/src/japanese_props.py |
| `StoneLantern` | IQA + lod0/1 | Сакура | 2248 / 1348 / 314 | 1.6 × 2.46 × 1.6 | ✔ index.html:5592 | assets/src/japanese_props.py |
| `TaikoDrum` | IQA + lod0/1 | Сакура | 3812 / 1524 / 244 | 1.17 × 1.74 × 1.04 | ✔ index.html:5592 | assets/src/japanese_props.py |
| `TeaHouse` | IQA + lod0/1 | Сакура | 22191 / 4499 / 1177 | 6.7 × 4.59 × 6.36 | ✔ index.html:5613 | assets/src/japanese_tea_house.py |
| `Torii` | IQA + lod0/1 | Сакура | 2370 / 1422 / 448 | 4.4 × 3.82 × 1.08 | ✔ index.html:5613 | assets/src/japanese_props.py |
| `Gate_Japanese` | iqa_bosses.js | Сакура | 716 / 716 / 716 | 9.31 × 7.6 × 1.17 | ✔ (id собирается в коде) index.html:9097 | нет в репозитории (Game asset) |
| `SpamMailbox` | iqa_bosses.js | Сакура | 732 / 732 / 732 | 7.61 × 6.66 × 8.29 | ✔ index.html:9052 | нет в репозитории (Game asset) |
| `Lookout_Japanese` | iqa_world.js | Сакура | 1504 / 1504 / 1504 | 6.73 × 13.12 × 6.72 | ✔ (id собирается в коде) index.html:9017 | нет в репозитории (Game asset) |
| `Rock_Japanese_1` | iqa_world.js | Сакура | 348 / 348 / 348 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_Japanese_2` | iqa_world.js | Сакура | 348 / 348 / 348 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_Japanese_3` | iqa_world.js | Сакура | 348 / 348 / 348 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Deathrun_ArrowSign` | iqa_deathrun.js | Центр, новогодний двор | 156 / 80 / 40 | 1 × 2.25 × 0.48 | ✔ mg_deathrun.js:216 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Barrier` | iqa_deathrun.js | Центр, новогодний двор | 324 / 132 / 36 | 3 × 1 × 0.4 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Bouncer` | iqa_deathrun.js | Центр, новогодний двор | 368 / 180 / 72 | 2.14 × 0.7 × 2.2 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Cannon` | iqa_deathrun.js | Центр, новогодний двор | 384 / 204 / 116 | 1.6 × 1.66 × 2.28 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Cannon_Ball` | iqa_deathrun.js | Центр, новогодний двор | 232 / 136 / 64 | 0.8 × 0.8 × 0.8 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Check_Flag` | iqa_deathrun.js | Центр, новогодний двор | 24 / 24 / 12 | 0.9 × 0.6 × 0.05 | ✔ mg_deathrun.js:208 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Coin` | iqa_deathrun.js | Центр, новогодний двор | 96 / 64 / 28 | 0.68 × 0.7 × 0.12 | ✔ mg_deathrun.js:207 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Conveyor` | iqa_deathrun.js | Центр, новогодний двор | 288 / 144 / 64 | 2.3 × 0.62 × 4.2 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Fan_Base` | iqa_deathrun.js | Центр, новогодний двор | 480 / 240 / 112 | 0.8 × 2.67 × 2.43 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Fan_Blades` | iqa_deathrun.js | Центр, новогодний двор | 208 / 108 / 80 | 0.3 × 1.57 × 1.73 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_FireJet_Base` | iqa_deathrun.js | Центр, новогодний двор | 172 / 92 / 48 | 1 × 0.32 × 1 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_FireJet_Flame` | iqa_deathrun.js | Центр, новогодний двор | 120 / 76 / 32 | 0.65 × 2.41 × 0.65 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Gantry` | iqa_deathrun.js | Центр, новогодний двор | 784 / 328 / 100 | 4.8 × 5.4 × 0.7 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Hammer_Arm` | iqa_deathrun.js | Центр, новогодний двор | 204 / 132 / 72 | 2 × 4.36 × 1.32 | ✔ (id собирается в коде) index.html:7293 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_IcePatch` | iqa_deathrun.js | Центр, новогодний двор | 108 / — / — | 2 × 0.06 × 4 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Laser_Beam` | iqa_deathrun.js | Центр, новогодний двор | 20 / — / — | 3.1 × 0.1 × 0.12 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Laser_Posts` | iqa_deathrun.js | Центр, новогодний двор | 1208 / 512 / 88 | 3.9 × 2.66 × 0.5 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Lava` | iqa_deathrun.js | Центр, новогодний двор | 204 / 120 / 12 | 4 × 0.35 × 4 | ✔ mg_deathrun.js:224 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Platform_Check` | iqa_deathrun.js | Центр, новогодний двор | 496 / 248 / 76 | 4 × 3.78 × 4 | ✔ mg_deathrun.js:208 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Platform_Crumble` | iqa_deathrun.js | Центр, новогодний двор | 168 / 104 / 12 | 2 × 0.55 × 2 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Platform_Finish` | iqa_deathrun.js | Центр, новогодний двор | 1200 / 552 / 176 | 6 × 4.7 × 6 | ✔ mg_deathrun.js:235 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Platform_Long` | iqa_deathrun.js | Центр, новогодний двор | 324 / 132 / 24 | 2 × 0.6 × 6 | ✔ mg_deathrun.js:218 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Platform_Round` | iqa_deathrun.js | Центр, новогодний двор | 120 / 88 / 56 | 3 × 0.6 × 3 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Platform_Small` | iqa_deathrun.js | Центр, новогодний двор | 324 / 132 / 24 | 2 × 0.6 × 2 | ✔ mg_deathrun.js:213 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Platform_Start` | iqa_deathrun.js | Центр, новогодний двор | 848 / 360 / 108 | 6 × 4.7 × 6 | ✔ mg_deathrun.js:211 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Platform_Wide` | iqa_deathrun.js | Центр, новогодний двор | 324 / 132 / 24 | 4 × 0.6 × 4 | ✔ mg_deathrun.js:223 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Press_Head` | iqa_deathrun.js | Центр, новогодний двор | 244 / 108 / 40 | 2.9 × 3.7 × 2.3 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Pusher_Piston` | iqa_deathrun.js | Центр, новогодний двор | 244 / 108 / 40 | 3.37 × 1.24 × 1.24 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Pusher_Wall` | iqa_deathrun.js | Центр, новогодний двор | 216 / 88 / 24 | 1.27 × 2.2 × 2 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Rail` | iqa_deathrun.js | Центр, новогодний двор | 100 / 80 / 48 | 3 × 0.91 × 0.1 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Roller` | iqa_deathrun.js | Центр, новогодний двор | 332 / 180 / 60 | 3 × 1.49 × 1.48 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Saw_Blade` | iqa_deathrun.js | Центр, новогодний двор | 240 / 160 / 120 | 1.77 × 1.77 × 0.14 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Saw_Rail` | iqa_deathrun.js | Центр, новогодний двор | 324 / 132 / 36 | 3.8 × 0.3 × 0.6 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Spikes_Base` | iqa_deathrun.js | Центр, новогодний двор | 216 / 88 / 12 | 2.1 × 0.1 × 2.1 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Spikes_Tips` | iqa_deathrun.js | Центр, новогодний двор | 252 / 180 / 48 | 1.6 × 0.7 × 1.6 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Spinner_Bar` | iqa_deathrun.js | Центр, новогодний двор | 416 / 208 / 88 | 5.17 × 0.6 × 0.6 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Spinner_Bar_Cross` | iqa_deathrun.js | Центр, новогодний двор | 832 / 416 / 176 | 5.17 × 0.6 × 5.17 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Spinner_Base` | iqa_deathrun.js | Центр, новогодний двор | 280 / 164 / 100 | 4.92 × 1.46 × 5 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Star` | iqa_deathrun.js | Центр, новогодний двор | 124 / 96 / 80 | 0.92 × 0.87 × 0.23 | ✔ mg_deathrun.js:207 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Tilt_Base` | iqa_deathrun.js | Центр, новогодний двор | 172 / 96 / 60 | 1.2 × 1.42 × 1.2 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Tilt_Top` | iqa_deathrun.js | Центр, новогодний двор | 216 / 88 / 12 | 4 × 0.34 × 3 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Trapdoor_Frame` | iqa_deathrun.js | Центр, новогодний двор | 432 / 176 / 48 | 2.4 × 0.24 × 2.4 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Trapdoor_Leaf` | iqa_deathrun.js | Центр, новогодний двор | 108 / 44 / 12 | 1 × 0.12 × 2 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_WarningSign` | iqa_deathrun.js | Центр, новогодний двор | 156 / 80 / 40 | 1 × 2.25 × 0.48 | ✔ mg_deathrun.js:212 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_Weight` | iqa_deathrun.js | Центр, новогодний двор | 264 / 124 / 36 | 1.66 × 2.1 × 1.66 | ✖ не используется | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Deathrun_WreckBall_Arm` | iqa_deathrun.js | Центр, новогодний двор | 688 / 308 / 76 | 1.64 × 4.42 × 1.64 | ✔ (id собирается в коде) index.html:7293 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Rock_School_1` | iqa_world.js | Центр | 348 / 348 / 348 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_School_2` | iqa_world.js | Центр | 348 / 348 / 348 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |
| `Rock_School_3` | iqa_world.js | Центр | 348 / 348 / 348 | 2.07 × 1 × 2.04 | ✔ (id собирается в коде) index.html:6692 | нет в репозитории (Game asset) |

### Картинг

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `Kart_AnswerArch` | iqa_kart.js | мини-игра «Картинг» | 708 / 324 / 132 | 3.33 × 4.64 × 0.67 | ✖ не используется | assets/incoming/Kart/kart_models.py |
| `Kart_AnswerGate` | iqa_kart.js | мини-игра «Картинг» | 1224 / 496 / 144 | 13.22 × 5.5 × 1.26 | ✔ mg_kart.js:139 | assets/incoming/Kart/kart_models.py |
| `Kart_BoostPad` | iqa_kart.js | мини-игра «Картинг» | 432 / 168 / 48 | 2.23 × 0.12 × 3.37 | ✔ mg_kart.js:125 | assets/incoming/Kart/kart_models.py |
| `Kart_BotHelmet` | iqa_kart.js | мини-игра «Картинг» | 712 / 384 / 240 | 0.76 × 0.77 × 0.88 | ✔ mg_kart.js:76 | assets/incoming/Kart/kart_models.py |
| `Kart_Chassis` | iqa_kart.js | мини-игра «Картинг» | 2468 / 1244 / 448 | 1.72 × 1.05 × 2.88 | ✔ mg_kart.js:54 | assets/incoming/Kart/kart_models.py |
| `Kart_Cone` | iqa_kart.js | мини-игра «Картинг» | 280 / 128 / 32 | 0.54 × 0.78 × 0.54 | ✔ mg_kart.js:125 | assets/incoming/Kart/kart_models.py |
| `Kart_HazardPad` | iqa_kart.js | мини-игра «Картинг» | 652 / 270 / 60 | 2.48 × 0.14 × 2.36 | ✔ mg_kart.js:125 | assets/incoming/Kart/kart_models.py |
| `Kart_StartGate` | iqa_kart.js | мини-игра «Картинг» | 2040 / 968 / 360 | 14.95 × 6.66 × 1.34 | ✔ mg_kart.js:116 | assets/incoming/Kart/kart_models.py |
| `Kart_SteeringWheel` | iqa_kart.js | мини-игра «Картинг» | 568 / 248 / 168 | 0.53 × 0.46 × 0.34 | ✔ mg_kart.js:54 | assets/incoming/Kart/kart_models.py |
| `Kart_TireBarrier` | iqa_kart.js | мини-игра «Картинг» | 960 / 384 / 128 | 1.16 × 0.68 × 1.16 | ✔ mg_kart.js:94 | assets/incoming/Kart/kart_models.py |
| `Kart_Wheel` | iqa_kart.js | мини-игра «Картинг» | 1312 / 468 / 76 | 0.34 × 0.68 × 0.68 | ✔ mg_kart.js:54 | assets/incoming/Kart/kart_models.py |

### Паркур / обби

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `CheckpointBase` | iqa_world.js | все острова | 480 / 480 / 480 | 2.44 × 0.57 × 2.5 | ✔ index.html:8014 | нет в репозитории (Game asset) |
| `Chest` | iqa_world.js | все острова | 148 / 148 / 148 | 1.48 × 0.82 × 0.97 | ✔ index.html:9264 | нет в репозитории (Game asset) |
| `ChestLid` | iqa_world.js | все острова | 348 / 348 / 240 | 1.32 × 0.54 × 1.01 | ✔ index.html:9266 | нет в репозитории (Game asset) |
| `OB_arch_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 936 / — / — | 3.75 × 3.7 × 0.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_arch_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 936 / — / — | 3.75 × 3.7 × 0.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_arch_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 936 / — / — | 3.75 × 3.7 × 0.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_arch_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 936 / — / — | 3.75 × 3.7 × 0.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_barrier_2x1x2_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 212 / — / — | 2 × 2 × 1 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_button_base_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 192 / — / — | 1.75 × 0.32 × 1.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_button_base_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 192 / — / — | 1.75 × 0.32 × 1.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_button_base_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 192 / — / — | 1.75 × 0.32 × 1.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_button_base_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 192 / — / — | 1.75 × 0.32 × 1.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_cannon_base_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 2372 / 1500 / 600 | 3 × 3.5 × 2.61 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_cannon_bullet` | iqa_obby.js | паркур / обби, 5 тем палитры | 640 / — / — | 0.98 × 0.98 × 1.53 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_chest_large_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 1972 / — / — | 1.85 × 1.1 × 1.49 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_chest_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 1108 / — / — | 1.2 × 1.1 × 1.19 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_conveyor_2x4x1_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 1076 / — / — | 2.2 × 1 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_conveyor_4x4x1_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 1076 / — / — | 4.2 × 1 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_diamond_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 96 / — / — | 1.08 × 0.85 × 1.03 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_flag_A_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 502 / — / — | 0.6 × 2.06 × 1.62 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_flag_A_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 502 / — / — | 0.6 × 2.06 × 1.62 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_flag_A_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 502 / — / — | 0.6 × 2.06 × 1.62 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_flag_A_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 502 / — / — | 0.6 × 2.06 × 1.62 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_floor_spikes_2x2x1` | iqa_obby.js | паркур / обби, 5 тем палитры | 80 / — / — | 2 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_floor_spikes_4x4x1` | iqa_obby.js | паркур / обби, 5 тем палитры | 240 / — / — | 4 × 1 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_floor_spikes_trap_2x2x1_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 406 / — / — | 2 × 1.5 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_floor_wood_2x2` | iqa_obby.js | паркур / обби, 5 тем палитры | 344 / — / — | 2 × 0.5 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_floor_wood_4x4` | iqa_obby.js | паркур / обби, 5 тем палитры | 344 / — / — | 4 × 0.5 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_hammer_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 620 / — / — | 4 × 7.5 × 3 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_hammerblock` | iqa_obby.js | паркур / обби, 5 тем палитры | 720 / — / — | 4 × 3 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_heart_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 242 / — / — | 1.08 × 0.85 × 0.53 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_hoop_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 768 / — / — | 3.4 × 4.7 × 0.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_hoop_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 768 / — / — | 3.4 × 4.7 × 0.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_hoop_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 768 / — / — | 3.4 × 4.7 × 0.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_hoop_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 768 / — / — | 3.4 × 4.7 × 0.75 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_pillar_1x1x4` | iqa_obby.js | паркур / обби, 5 тем палитры | 248 / — / — | 0.8 × 4 × 0.8 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_pillar_2x2x4` | iqa_obby.js | паркур / обби, 5 тем палитры | 296 / — / — | 1.6 × 4 × 1.6 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_2x2x1_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 2 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_2x2x1_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 2 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_2x2x1_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 2 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_2x2x1_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 2 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_4x2x1_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_4x2x1_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_4x2x1_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_4x2x1_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_4x4x1_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 1 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_4x4x1_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 1 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_4x4x1_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 1 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_4x4x1_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 1 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_6x6x1_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 6 × 1 × 6 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_6x6x1_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 6 × 1 × 6 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_6x6x1_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 6 × 1 × 6 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_6x6x1_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 6 × 1 × 6 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_slope_4x2x2_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 2 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_slope_4x2x2_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 2 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_slope_4x2x2_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 2 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_platform_slope_4x2x2_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 84 / — / — | 4 × 2 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_railing_straight_single_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 72 / — / — | 2 × 1.2 × 0.4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_safetynet_4x2x1_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 648 / — / — | 4 × 1 × 2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_saw_trap_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 1412 / — / — | 6.8 × 2 × 6.8 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_sawblade` | iqa_obby.js | паркур / обби, 5 тем палитры | 1416 / — / — | 6.8 × 0.9 × 6.8 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_signage_arrows_left` | iqa_obby.js | паркур / обби, 5 тем палитры | 1156 / — / — | 5.4 × 1.5 × 0.68 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_signage_arrows_right` | iqa_obby.js | паркур / обби, 5 тем палитры | 1156 / — / — | 5.4 × 1.5 × 0.68 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_signage_finish` | iqa_obby.js | паркур / обби, 5 тем палитры | 652 / — / — | 5.4 × 4.5 × 0.5 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_signage_finish_wide` | iqa_obby.js | паркур / обби, 5 тем палитры | 812 / — / — | 9.4 × 4.5 × 0.5 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_spikeball` | iqa_obby.js | паркур / обби, 5 тем палитры | 320 / — / — | 2.59 × 2.75 × 2.72 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_spikeblock_omni_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 516 / — / — | 4 × 4 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_spikeroller_horizontal` | iqa_obby.js | паркур / обби, 5 тем палитры | 680 / — / — | 4 × 4 × 4 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_spring` | iqa_obby.js | паркур / обби, 5 тем палитры | 1000 / — / — | 1 × 2.2 × 1 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_spring_pad_blue` | iqa_obby.js | паркур / обби, 5 тем палитры | 712 / — / — | 1.5 × 1 × 1.5 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_spring_pad_green` | iqa_obby.js | паркур / обби, 5 тем палитры | 712 / — / — | 1.5 × 1 × 1.5 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_spring_pad_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 712 / — / — | 1.5 × 1 × 1.5 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_spring_pad_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 712 / — / — | 1.5 × 1 × 1.5 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_star_yellow` | iqa_obby.js | паркур / обби, 5 тем палитры | 60 / — / — | 1.17 × 1.11 × 0.45 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_swiper_double_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 1582 / — / — | 5.5 × 1.5 × 1 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OB_swiper_long_red` | iqa_obby.js | паркур / обби, 5 тем палитры | 1302 / — / — | 1 × 1.5 × 4.88 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_barrel` | iqa_obby.js | паркур / обби, 5 тем палитры | 148 / — / — | 0.78 × 0.71 × 0.78 | ✔ index.html:8019 | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_coin_gold` | iqa_obby.js | паркур / обби, 5 тем палитры | 124 / — / — | 0.6 × 0.6 × 0.26 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_crate` | iqa_obby.js | паркур / обби, 5 тем палитры | 156 / — / — | 0.75 × 0.75 × 0.75 | ✔ index.html:8019 | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_door_large_open` | iqa_obby.js | паркур / обби, 5 тем палитры | 176 / — / — | 1.5 × 1.5 × 0.45 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_door_rotate` | iqa_obby.js | паркур / обби, 5 тем палитры | 401 / — / — | 0.9 × 1.5 × 0.42 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_fence_straight` | iqa_obby.js | паркур / обби, 5 тем палитры | 48 / — / — | 1.5 × 0.6 × 0.21 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_jewel` | iqa_obby.js | паркур / обби, 5 тем палитры | 12 / — / — | 0.5 × 0.56 × 0.43 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_key` | iqa_obby.js | паркур / обби, 5 тем палитры | 148 / — / — | 0.57 × 0.33 × 0.1 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_ladder` | iqa_obby.js | паркур / обби, 5 тем палитры | 56 / — / — | 0.75 × 1.5 × 0.15 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_lock` | iqa_obby.js | паркур / обби, 5 тем палитры | 100 / — / — | 0.51 × 0.6 × 0.28 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_rocks` | iqa_obby.js | паркур / обби, 5 тем палитры | 100 / — / — | 0.98 × 0.6 × 0.99 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_sign` | iqa_obby.js | паркур / обби, 5 тем палитры | 76 / — / — | 0.73 × 0.9 × 0.2 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `OBK_tree` | iqa_obby.js | паркур / обби, 5 тем палитры | 408 / — / — | 1.63 × 2.9 × 1.66 | ✖ не используется | tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория) |
| `props/Checkpoint` | iqa_animals.js | паркур мап | 220 / — / — | 2.35 × 2.85 × 1.8 | ✖ не используется | нет в репозитории (Game asset) |
| `props/ClimbCrate` | iqa_animals.js | паркур мап | 240 / — / — | 4 × 3.33 × 3.16 | ✔ (id собирается в коде) index.html:7526 | нет в репозитории (Game asset) |
| `props/SlideGate` | iqa_animals.js | паркур мап | 228 / — / — | 5.02 × 4.5 × 1.12 | ✔ (id собирается в коде) index.html:7519 | нет в репозитории (Game asset) |
| `props/Trampoline` | iqa_animals.js | паркур мап | 336 / — / — | 2.6 × 0.58 × 2.6 | ✔ (id собирается в коде) index.html:11784 | нет в репозитории (Game asset) |

### Боссы и персонажи

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `BIT` | iqa_bit.js | Біт и его шапки | 5798 / 2470 / 592 | 1.32 × 1.29 × 0.93 | ✔ (id собирается в коде) index.html:6442 | нет в репозитории (Game asset) |
| `hats/AstronautHelmet` | iqa_bit.js | Біт и его шапки | 3926 / 1570 / 260 | 1.54 × 1.38 × 1.29 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `hats/Beanie` | iqa_bit.js | Біт и его шапки | 2862 / 1144 / 264 | 1.3 × 1.15 × 1.33 | ✔ index.html:6457 | нет в репозитории (Game asset) |
| `hats/BowTie` | iqa_bit.js | Біт и его шапки | 1060 / 572 / 108 | 0.59 × 0.45 × 0.15 | ✔ index.html:6457 | нет в репозитории (Game asset) |
| `hats/ChefHat` | iqa_bit.js | Біт и его шапки | 2880 / 1264 / 332 | 1.29 × 1.06 × 1.3 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `hats/CowboyHat` | iqa_bit.js | Біт и его шапки | 2536 / 1014 / 146 | 1.92 × 0.7 × 1.56 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `hats/Crown` | iqa_bit.js | Біт и его шапки | 6336 / 2533 / 238 | 1.26 × 0.92 × 1.31 | ✔ index.html:6457 | нет в репозитории (Game asset) |
| `hats/CyberVisor` | iqa_bit.js | Біт и его шапки | 1252 / 520 / 136 | 1.23 × 0.37 × 1.05 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `hats/HardHat` | iqa_bit.js | Біт и его шапки | 2992 / 1196 / 174 | 1.21 × 0.76 × 1.45 | ✔ index.html:6457 | нет в репозитории (Game asset) |
| `hats/Headphones` | iqa_bit.js | Біт и его шапки | 3276 / 1310 / 216 | 1.46 × 1.24 × 0.49 | ✔ index.html:6457 | нет в репозитории (Game asset) |
| `hats/NerdGlasses` | iqa_bit.js | Біт и его шапки | 2604 / 1040 / 156 | 1.33 × 0.57 × 1.06 | ✔ index.html:6457 | нет в репозитории (Game asset) |
| `hats/PartyHat` | iqa_bit.js | Біт и его шапки | 1982 / 792 / 174 | 1.08 × 1.27 × 1.07 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `hats/PirateHat` | iqa_bit.js | Біт и его шапки | 3748 / 1498 / 204 | 1.39 × 0.96 × 1.43 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `hats/PropellerCap` | iqa_bit.js | Біт и его шапки | 1908 / 763 / 186 | 1 × 0.94 × 1.29 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `hats/RedCap` | iqa_bit.js | Біт и его шапки | 1766 / 706 / 148 | 1.03 × 0.7 × 1.29 | ✔ index.html:6457 | нет в репозитории (Game asset) |
| `hats/SantaHat` | iqa_bit.js | Біт и его шапки | 2284 / 912 / 188 | 1.4 × 1.03 × 1.26 | ✔ index.html:6457 | нет в репозитории (Game asset) |
| `hats/Sunglasses` | iqa_bit.js | Біт и его шапки | 2336 / 934 / 112 | 1.33 × 0.49 × 1.01 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `hats/Ushanka` | iqa_bit.js | Біт и его шапки | 3730 / 1492 / 182 | 1.3 × 1.38 × 1.31 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `hats/VikingHelmet` | iqa_bit.js | Біт и его шапки | 4090 / 1900 / 396 | 2.04 × 1.12 × 1.18 | ✔ index.html:6458 | нет в репозитории (Game asset) |
| `Glitch` | iqa_bosses.js | бой с боссом | 720 / 720 / 720 | 10 × 8.5 × 5.2 | ✔ index.html:5791 | нет в репозитории (Game asset) |
| `Glitch_Arm` | iqa_bosses.js | бой с боссом | 108 / 108 / 108 | 1.5 × 5.77 × 1.5 | ✔ (id собирается в коде) index.html:7293 | нет в репозитории (Game asset) |
| `Spamilla` | iqa_bosses.js | бой с боссом | 1096 / 1096 / 1096 | 16.92 × 8.05 × 3.38 | ✔ index.html:5791 | нет в репозитории (Game asset) |
| `Spamilla_Arm` | iqa_bosses.js | бой с боссом | 212 / 212 / 212 | 1.96 × 5.95 × 1.5 | ✔ (id собирается в коде) index.html:7293 | нет в репозитории (Game asset) |
| `Trojan` | iqa_bosses.js | бой с боссом | 872 / 872 / 872 | 4.68 × 9.75 × 10.18 | ✔ index.html:5791 | нет в репозитории (Game asset) |
| `Trojan_Arm` | iqa_bosses.js | бой с боссом | 260 / 260 / 260 | 1.7 × 6.78 × 1.7 | ✔ (id собирается в коде) index.html:7293 | нет в репозитории (Game asset) |
| `VirusX` | iqa_bosses.js | бой с боссом | 1348 / 1348 / 1268 | 11.57 × 9.34 × 9.83 | ✔ index.html:5791 | нет в репозитории (Game asset) |
| `VirusX_Arm` | iqa_bosses.js | бой с боссом | 168 / 168 / 168 | 1.5 × 6.5 × 1.3 | ✔ (id собирается в коде) index.html:7293 | нет в репозитории (Game asset) |
| `hats/BearHat` | iqa_outfits.js | костюмы Біта (магазин) | 556 / 309 / 164 | 1.44 × 0.75 × 1.1 | ✔ index.html:6475 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `hats/EngineerGoggles` | iqa_outfits.js | костюмы Біта (магазин) | 189 / 105 / 55 | 1.46 × 0.34 × 1.05 | ✔ index.html:6475 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `hats/KnightHelmet` | iqa_outfits.js | костюмы Біта (магазин) | 373 / 207 / 110 | 1.44 × 0.78 × 1.12 | ✔ index.html:6475 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `hats/MageHat` | iqa_outfits.js | костюмы Біта (магазин) | 212 / 118 / 63 | 2 × 1.08 × 1.59 | ✔ index.html:6475 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `hats/RogueMask` | iqa_outfits.js | костюмы Біта (магазин) | 164 / 91 / 48 | 1.46 × 0.36 × 1.08 | ✔ index.html:6475 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `outfits/barbarian` | iqa_outfits.js | костюмы Біта (магазин) | 2734 / 1520 / 810 | 0.75 × 1.35 × 0.63 | ✔ (id собирается в коде) index.html:6465 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `outfits/druid` | iqa_outfits.js | костюмы Біта (магазин) | 3240 / 1800 / 958 | 0.75 × 1.29 × 0.85 | ✔ (id собирается в коде) index.html:6465 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `outfits/engineer` | iqa_outfits.js | костюмы Біта (магазин) | 3138 / 1742 / 924 | 0.77 × 1.23 × 0.88 | ✔ (id собирается в коде) index.html:6465 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `outfits/knight` | iqa_outfits.js | костюмы Біта (магазин) | 2086 / 1159 / 616 | 0.82 × 1.29 × 0.67 | ✔ (id собирается в коде) index.html:6465 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `outfits/mage` | iqa_outfits.js | костюмы Біта (магазин) | 2213 / 1232 / 652 | 0.82 × 1.28 × 0.67 | ✔ (id собирается в коде) index.html:6465 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `outfits/ranger` | iqa_outfits.js | костюмы Біта (магазин) | 3937 / 2190 / 1164 | 0.85 × 1.32 × 0.75 | ✔ (id собирается в коде) index.html:6465 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |
| `outfits/rogue` | iqa_outfits.js | костюмы Біта (магазин) | 2860 / 1590 / 845 | 0.82 × 1.3 × 0.67 | ✔ (id собирается в коде) index.html:6465 | tools/build_outfits_pack.py (KayKit Adventurers вне репозитория) |

### Животные

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `Dove` | iqa_animals.js | Античный | 1088 / 716 / 520 | 0.22 × 0.4 × 0.46 | ✔ index.html:5929 | нет в репозитории (Game asset) |
| `Goat` | iqa_animals.js | Античный | 2432 / 1384 / 884 | 0.61 × 2.07 × 1.47 | ✔ index.html:5929 | нет в репозитории (Game asset) |
| `Owl` | iqa_animals.js | Античный | 1752 / 968 / 616 | 0.4 × 1.03 × 0.45 | ✔ index.html:5905 | нет в репозитории (Game asset) |
| `ArcticFox` | iqa_animals.js | Зима | 1800 / 1140 / 776 | 0.51 × 1.44 × 1.32 | ✔ index.html:5914 | нет в репозитории (Game asset) |
| `Penguin` | iqa_animals.js | Зима | 2032 / 960 / 536 | 0.6 × 1.6 × 0.62 | ✔ index.html:5900 | нет в репозитории (Game asset) |
| `Reindeer` | iqa_animals.js | Зима | 3120 / 1744 / 1064 | 2.02 × 3.6 × 2.28 | ✔ index.html:5914 | нет в репозитории (Game asset) |
| `Camel` | iqa_animals.js | Пустыня | 2616 / 1408 / 860 | 0.86 × 4.56 × 2.6 | ✔ index.html:5913 | нет в репозитории (Game asset) |
| `Fennec` | iqa_animals.js | Пустыня | 1800 / 1140 / 776 | 0.49 × 1.07 × 0.97 | ✔ index.html:5914 | нет в репозитории (Game asset) |
| `Lizard` | iqa_animals.js | Пустыня | 1560 / 980 / 672 | 0.29 × 0.46 × 1.43 | ✔ index.html:5915 | нет в репозитории (Game asset) |
| `Crane` | iqa_animals.js | Сакура | 1152 / 752 / 540 | 0.4 × 2.38 × 1.22 | ✔ index.html:5900 | нет в репозитории (Game asset) |
| `Fox` | iqa_animals.js | Сакура | 2088 / 1240 / 812 | 0.51 × 1.44 × 1.32 | ✔ index.html:5914 | нет в репозитории (Game asset) |
| `Koi1` | iqa_animals.js | Сакура | 768 / 472 / 312 | 0.33 × 0.34 × 0.58 | ✔ index.html:5927 | нет в репозитории (Game asset) |
| `Koi2` | iqa_animals.js | Сакура | 768 / 472 / 312 | 0.33 × 0.34 × 0.58 | ✔ index.html:5927 | нет в репозитории (Game asset) |
| `Koi3` | iqa_animals.js | Сакура | 768 / 472 / 312 | 0.33 × 0.34 × 0.58 | ✔ index.html:5927 | нет в репозитории (Game asset) |
| `Cat` | iqa_animals.js | Центр | 2088 / 1240 / 812 | 0.48 × 1.25 × 1.06 | ✔ index.html:5914 | нет в репозитории (Game asset) |
| `Dog` | iqa_animals.js | Центр | 2600 / 1384 / 844 | 0.67 × 1.68 × 1.31 | ✔ index.html:5924 | нет в репозитории (Game asset) |
| `Pigeon` | iqa_animals.js | Центр | 1216 / 788 / 560 | 0.23 × 0.41 × 0.46 | ✔ index.html:5924 | нет в репозитории (Game asset) |

### Праздничные

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `XM_candycane_small` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 240 / — / — | 0.32 × 0.58 × 0.12 | ✖ не используется | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_christmas_tree` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 4157 / — / — | 2.42 × 4.03 × 2.33 | ✔ mg_train.js:91 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_hot_chocolate_decorated` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 714 / — / — | 0.68 × 0.58 × 0.5 | ✖ не используется | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_lantern_decorated` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 1451 / — / — | 0.99 × 3.99 × 0.91 | ✔ mg_train.js:70 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_present_A_blue` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 678 / — / — | 0.56 × 0.66 × 0.56 | ✔ (id собирается в коде) mg_train.js:55 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_present_A_green` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 678 / — / — | 0.56 × 0.66 × 0.56 | ✔ (id собирается в коде) mg_train.js:55 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_present_A_red` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 678 / — / — | 0.56 × 0.66 × 0.56 | ✔ (id собирается в коде) mg_train.js:55 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_present_A_yellow` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 678 / — / — | 0.56 × 0.66 × 0.56 | ✔ (id собирается в коде) mg_train.js:55 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_present_B_blue` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 678 / — / — | 0.52 × 1.06 × 0.5 | ✔ (id собирается в коде) mg_train.js:56 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_present_B_green` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 678 / — / — | 0.52 × 1.06 × 0.5 | ✔ (id собирается в коде) mg_train.js:56 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_present_B_red` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 678 / — / — | 0.52 × 1.06 × 0.5 | ✔ (id собирается в коде) mg_train.js:56 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_present_B_yellow` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 678 / — / — | 0.52 × 1.06 × 0.5 | ✔ (id собирается в коде) mg_train.js:56 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_snowball` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 80 / — / — | 0.29 × 0.3 × 0.3 | ✔ (id собирается в коде) mg_snow.js:19 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_snowball_cannon` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 1354 / — / — | 0.6 × 0.71 × 0.95 | ✔ (id собирается в коде) mg_snow.js:13 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_snowball_pile` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 1600 / — / — | 1.19 × 0.9 × 1.05 | ✔ (id собирается в коде) mg_snow.js:12 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_snowman_A` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 1654 / — / — | 2.17 × 2.05 × 1.37 | ✔ mg_train.js:82 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_snowman_B` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 1500 / — / — | 2.17 × 2.7 × 1.37 | ✖ не используется | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_tracks_straight` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 84 / — / — | 0.5 × 0.05 × 1 | ✔ mg_train.js:12 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_train_locomotive` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 1912 / — / — | 0.43 × 0.65 × 0.86 | ✔ (id собирается в коде) mg_train.js:97 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_train_tender_presents_A` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 1412 / — / — | 0.45 × 0.71 × 0.64 | ✔ (id собирается в коде) mg_train.js:98 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_train_wagon` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 1596 / — / — | 0.43 × 0.55 × 0.98 | ✔ (id собирается в коде) mg_train.js:99 | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `XM_wreath` | iqa_xmas.js | мини-игры «Поїзд» и «Сніжки» | 2454 / — / — | 1.31 × 1.34 × 0.5 | ✖ не используется | assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория) |
| `K_CandyCane` | IQA | Центр, новогодний двор | 84 / — / — | 0.3 × 0.45 × 0.1 | ✔ index.html:9287 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_CandyCaneG` | IQA | Центр, новогодний двор | 84 / — / — | 0.3 × 0.45 × 0.1 | ✔ index.html:9287 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_Nutcracker` | IQA | Центр, новогодний двор | 812 / — / — | 0.55 × 1.08 × 0.35 | ✔ index.html:9287 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_PresentA` | IQA | Центр, новогодний двор | 238 / — / — | 0.45 × 0.57 × 0.45 | ✔ index.html:9275 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_PresentB` | IQA | Центр, новогодний двор | 238 / — / — | 0.55 × 0.47 × 0.55 | ✔ index.html:9275 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_PresentC` | IQA | Центр, новогодний двор | 238 / — / — | 0.65 × 0.42 × 0.45 | ✔ index.html:9275 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_Reindeer` | IQA | Центр, новогодний двор | 870 / — / — | 0.63 × 1.12 × 1.07 | ✔ index.html:9288 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_Sled` | IQA | Центр, новогодний двор | 236 / — / — | 0.63 × 0.38 × 1 | ✔ index.html:9288 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `K_SnowmanHat` | IQA | Центр, новогодний двор | 555 / — / — | 1.08 × 1.36 × 0.69 | ✔ index.html:9289 | tools/kenney_import.py (GLB Kenney, E:\3D\3D) |
| `Arch` | iqa_newyear.js | Центр, новогодний двор | 2764 / 2540 / 1804 | 6.99 × 8.02 × 0.96 | ✔ index.html:5663 | нет в репозитории (Game asset) |
| `Garland` | iqa_newyear.js | Центр, новогодний двор | 788 / 788 / 544 | 4.33 × 3.32 × 0.64 | ✔ index.html:5660 | нет в репозитории (Game asset) |
| `Gift1` | iqa_newyear.js | Центр, новогодний двор | 200 / 200 / 200 | 0.82 × 1 × 0.82 | ✔ index.html:5657 | нет в репозитории (Game asset) |
| `Gift2` | iqa_newyear.js | Центр, новогодний двор | 200 / 200 / 200 | 1.36 × 0.63 × 0.82 | ✔ index.html:5657 | нет в репозитории (Game asset) |
| `Gift3` | iqa_newyear.js | Центр, новогодний двор | 284 / 252 / 236 | 0.86 × 1.11 × 0.86 | ✔ index.html:5657 | нет в репозитории (Game asset) |
| `IceBit` | iqa_newyear.js | Центр, новогодний двор | 216 / 216 / 216 | 1.61 × 3.16 × 1.06 | ✔ index.html:5650 | нет в репозитории (Game asset) |
| `IceCrystals` | iqa_newyear.js | Центр, новогодний двор | 512 / 388 / 324 | 2.4 × 2.52 × 1.97 | ✔ index.html:5650 | нет в репозитории (Game asset) |
| `IceStar` | iqa_newyear.js | Центр, новогодний двор | 372 / 372 / 372 | 2.48 × 3.02 × 0.86 | ✔ index.html:5650 | нет в репозитории (Game asset) |
| `Mykolai` | iqa_newyear.js | Центр, новогодний двор | 1928 / 1256 / 912 | 2.35 × 3.62 × 2 | ✔ index.html:5662 | нет в репозитории (Game asset) |
| `SledHill` | iqa_newyear.js | Центр, новогодний двор | 1652 / 1156 / 900 | 15.42 × 5.6 × 5.37 | ✔ index.html:6056 | нет в репозитории (Game asset) |
| `Tree` | iqa_newyear.js | Центр, новогодний двор | 2696 / 2396 / 1344 | 6.91 × 10.12 × 7.09 | ✔ index.html:5654 | нет в репозитории (Game asset) |

### Прочее (мини-игры)

| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |
|---|---|---|---|---|---|---|
| `snow-tile` | iqa_td_field.js | «Захисти сервер 3D» | 48 / — / — | — | ✖ не используется | Kenney Tower Defense Kit (E:\3D\3D) |
| `snow-tile-dirt` | iqa_td_field.js | «Захисти сервер 3D» | 48 / — / — | — | ✖ не используется | Kenney Tower Defense Kit (E:\3D\3D) |
| `tile` | iqa_td_field.js | «Захисти сервер 3D» | 48 / — / — | — | ✔ index.html:1850 | Kenney Tower Defense Kit (E:\3D\3D) |
| `tile-dirt` | iqa_td_field.js | «Захисти сервер 3D» | 48 / — / — | — | ✔ mg_td.js:123 | Kenney Tower Defense Kit (E:\3D\3D) |
<!-- TABLES:END -->
