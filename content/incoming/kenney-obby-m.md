# Звіт K-OBBY-M — Пакети моделей для обби (`iqa_obby.js`) і природи (`iqa_forest.js`)

Дата: 28.11.2026 · Агент: **Antigravity (Gemini)** · Гілка: `hd` · Скрипт збірки: [`tools/build_obby_pack.py`](../../tools/build_obby_pack.py)

## 1. Підсумок пакетів

| Файл | Глобальна змінна | Джерела (CC0) | Моделей | Текстур | Сума трик. | Макс. модель | Розмір | Ліміт |
|---|---|---|---:|---:|---:|---|---:|---|
| `iqa_obby.js` | `window.OBBY_SRC` | KayKit Platformer + Platformer EXTRA (FBX) + Kenney Platformer Kit (5 тем) | **86** | 7 (`kaykit_platformer`, `threads`, 5 тем Kenney) | 40 949 | `OB_cannon_base_red` (2 372) | **1 413 КБ** | ≤ 1 536 КБ ✓ |
| `iqa_forest.js` | `window.FOREST_SRC` | KayKit Forest Nature Pack (5 тем) | **18** | 5 (`kaykit_forest_<тема>`) | 3 816 | `FR_Tree_3_A_Color1` (978) | **123 КБ** | ≤ 1 536 КБ ✓ |

Усі посилання матеріалів перевірені автоматично (`missing tex refs: []`). На сцені обби на слабкому рівні графіки (`W.tier <= 0`) типова сцена з 60–90 інстансів займає ~18–35 тис. трикутників і 3–8 викликів малювання через `iqaPut` + `iqaFlush` (ліміт: ≤ 135 тис. трик. / ≤ 260 викликів).

---

## 2. Масштаб і сумісність із фізикою Біта

Фізика Біта в `index.html`: `W.speed = 6.4`, `W.jumpV = 10.2`, `W.grav = 28` → висота стрибка ≈ 1,85 м, комфортний стрибок у довжину ≈ 2,4–3,2 м, крок сходинки ≤ 0,36 м, зріст Біта ≈ 1,5 м.

- **KayKit Platformer + EXTRA (`OB_*`)**: експортовані 1:1 у метрах (`scale = 1.0`):
  - `OB_platform_2x2x1_*` = `2,0 × 1,0 × 2,0 м` — базовий блок стрибків (проміжок 1,2–2,2 м комфортний для 2–9 класу);
  - `OB_platform_4x2x1_*` / `4x4x1_*` / `6x6x1_*` = майданчики станцій і старт/фініш;
  - `OB_platform_slope_4x2x2_*` = плавний схил 2 м висоти;
  - `OB_arch_*` (`3,75 × 3,7 м`) і `OB_signage_finish` — ворота-відповіді й фініш під висоту Біта та табличок.
- **Kenney Platformer Kit (`OBK_*`)**: експортовані з `scale = 1.5`, щоб ключі (`0,57 м`), замки (`0,60 м`), двері (`1,5–2,25 м`), ящики, бочки й драбини органічно збігалися зі зростом Біта.
- **KayKit Forest (`FR_*`)**: експортовані 1:1 у метрах (`Tree_1..4` висотою 3,5–5,3 м, кущі 0,23–0,53 м, камені `Rock_1..3` 0,22–1,74 м — зручно масштабувати для картингу, обби й підскель островів).

---

## 3. Склад `iqa_obby.js` (86 моделей)

### 3.1 Модулі відповідей у 4 кольорах (`blue`, `red`, `green`, `yellow`) — 40 моделей
- Платформи: `OB_platform_2x2x1_<c>`, `OB_platform_4x2x1_<c>`, `OB_platform_4x4x1_<c>`, `OB_platform_6x6x1_<c>`, `OB_platform_slope_4x2x2_<c>` (84–148 трик.)
- Ворота, кільця, батути, кнопки, прапорці: `OB_arch_<c>`, `OB_hoop_<c>`, `OB_spring_pad_<c>`, `OB_button_base_<c>`, `OB_flag_A_<c>`

### 3.2 Нейтральні модулі, фініш і нагороди — 14 моделей
- Підлоги й колони: `OB_floor_wood_2x2`, `OB_floor_wood_4x4`, `OB_pillar_1x1x4`, `OB_pillar_2x2x4`
- Фініш і вказівники: `OB_signage_finish`, `OB_signage_finish_wide`, `OB_signage_arrows_left`, `OB_signage_arrows_right`
- Інтерактив і збір: `OB_spring`, `OB_star_yellow`, `OB_diamond_blue`, `OB_heart_red`, `OB_barrier_2x1x2_blue`, `OB_railing_straight_single_blue`

### 3.3 Пастки й скрині KayKit Platformer EXTRA — 19 моделей
- Пилки: `OB_saw_trap_red` (основа + пилка), `OB_sawblade` (окрема пилка для обертання)
- Молоти: `OB_hammer_red`, `OB_hammerblock`
- Шипи й ролики: `OB_floor_spikes_2x2x1`, `OB_floor_spikes_4x4x1`, `OB_floor_spikes_trap_2x2x1_red`, `OB_spikeball`, `OB_spikeroller_horizontal`, `OB_spikeblock_omni_red`
- Балки-збивачки: `OB_swiper_long_red`, `OB_swiper_double_red`
- Конвеєри й страховка: `OB_conveyor_2x4x1_blue`, `OB_conveyor_4x4x1_blue`, `OB_safetynet_4x2x1_green`
- Гармата й скрині: `OB_cannon_base_red`, `OB_cannon_bullet`, `OB_chest_yellow`, `OB_chest_large_yellow`

### 3.4 Ключі, двері й декор Kenney Platformer Kit (5 тем островів) — 13 моделей
- `OBK_key`, `OBK_lock`, `OBK_door_rotate`, `OBK_door_large_open`, `OBK_coin_gold`, `OBK_jewel`, `OBK_crate`, `OBK_barrel`, `OBK_ladder`, `OBK_sign`, `OBK_fence_straight`, `OBK_tree`, `OBK_rocks`
- **Перемикання теми острова без дублювання геометрії:** у `OBBY_SRC.themes` збережені всі 5 текстур (`kenney_obby_school`, `kenney_obby_winter`, `kenney_obby_sakura`, `kenney_obby_desert`, `kenney_obby_ancient`). Інтегратору достатньо підмінити ключ текстури матеріалу на `OBBY_SRC.themes[themeId]`.

---

## 4. Склад `iqa_forest.js` (18 моделей + 5 тем)

- Дерева: `FR_Tree_1_A_Color1`, `FR_Tree_2_A_Color1`, `FR_Tree_3_A_Color1`, `FR_Tree_4_A_Color1` (336–978 трик.)
- Голі дерева (зима/вулкан): `FR_Tree_Bare_1_A_Color1`, `FR_Tree_Bare_2_A_Color1` (324–404 трик.)
- Кущі: `FR_Bush_1..4_A_Color1` (44–208 трик.)
- Камені (для картингу, обби й підскель островів): `FR_Rock_1_A/C_Color1`, `FR_Rock_2_A/D_Color1`, `FR_Rock_3_A/F_Color1` (12–108 трик.)
- Трава: `FR_Grass_1_A_Color1`, `FR_Grass_2_A_Color1` (44 трик.)
- Теми в `FOREST_SRC.themes`: `kaykit_forest_school`, `winter`, `sakura`, `desert`, `ancient`.

---

## 5. Превʼю-картинки (`assets/kenney/preview/`)

- `obby_kaykit_platforms.png` — 4-кольорові платформи, схил, ворота, кільце, батут, прапорець, фініш, зірка/алмаз/серце.
- `obby_kaykit_traps.png` — усі 19 пасток і скринь KayKit EXTRA.
- `obby_theme_school.png`, `obby_theme_winter.png`, `obby_theme_sakura.png`, `obby_theme_desert.png`, `obby_theme_ancient.png` — пропи та декор Kenney у всіх 5 темах островів.
- `forest_nature.png` — повний ряд KayKit Forest Nature Pack.
