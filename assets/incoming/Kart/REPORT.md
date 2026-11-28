# K-KART-M — Звіт і виробничий бриф набору `Kart`

Дата: 29.11.2026 · Агент: **Antigravity (Gemini, Windows ПК)** · Гілка: `hd` · Blender **4.5.10 LTS**

## 1. Виробничий бриф (BRIEF)

- **Набір:** `Kart` (`COL_Kart`), 11 стилізованих low-poly моделей × 3 явні рівні деталізації (`LOD0 / LOD1 / LOD2`, усього 33 меші `SM_Kart_*`).
- **Матеріал і атлас:** єдиний матеріал `MAT_Kart_Atlas` (Principled BSDF: лише `Base Color` ← `T_Kart_BC` 2048×2048 і `Emission Color` ← `T_Kart_E` 2048×2048, `Emission Strength = 2.2`, без альфи, без кольорів вершин, без зовнішніх файлів).
- **Смуга підфарбовування (Tint Band):** горизонтальна нейтральна смуга у верхній частині атласу на всю ширину `U ∈ [0.0; 1.0]`, **`V ∈ [0.875; 1.000]`** (`y = 0..256 px` у растрі). Використовується для динамічного перефарбовування кузова картинга, арок відповідей `LANE_C` і шоломів ботів.
- **Готові кольорові теми в `iqa_kart.js`:** `T_Kart_BC` (нейтральна tint), `kart_red` (`#E63329`), `kart_blue` (`#216BDB`), `kart_yellow` (`#FCC21A`) + зменшені копії `texS` (512 px) для слабких ПК.
- **Розмір пакета [`iqa_kart.js`](../../../iqa_kart.js):** **922 КБ** (ліміт ≤ 1 536 КБ ✓).
- **Сумісність із `mg_kart.js` (`hd-kart`) та `iqa_bit.js`:**
  - кокпіт спроєктовано під реального HD-Біта у позі водія (`pos = (0, 0.28, -0.45)`, `leg.rotX = -1.45`, `arm.rotX = -1.05`, 0 перетинів);
  - ширина стартових і відповідних воріт `12.6 м` (просвіт `≥ 10.8 м` під ширину траси `TW = 10 м`, кліренс по висоті `≥ 4.6 м`).

## 2. Таблиця перевірки (§5 ТЗ)

| name | tris | W(x) | D(y) | H(z) | minZ | boundary | mats |
|---|---:|---:|---:|---:|---:|---:|---|
| `SM_Kart_AnswerArch_LOD0` | 708 | 3.33 | 0.67 | 4.64 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_AnswerArch_LOD1` | 324 | 3.33 | 0.67 | 4.64 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_AnswerArch_LOD2` | 132 | 3.34 | 0.68 | 4.64 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_AnswerGate_LOD0` | 1224 | 13.22 | 1.26 | 5.50 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_AnswerGate_LOD1` | 496 | 13.23 | 1.27 | 5.50 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_AnswerGate_LOD2` | 144 | 13.24 | 1.28 | 5.50 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_BoostPad_LOD0` | 432 | 2.23 | 3.37 | 0.12 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_BoostPad_LOD1` | 168 | 2.24 | 3.37 | 0.12 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_BoostPad_LOD2` | 48 | 2.24 | 3.40 | 0.11 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_BotHelmet_LOD0` | 712 | 0.76 | 0.88 | 0.77 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_BotHelmet_LOD1` | 384 | 0.76 | 0.88 | 0.77 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_BotHelmet_LOD2` | 240 | 0.74 | 0.88 | 0.77 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_Chassis_LOD0` | 2468 | 1.72 | 2.88 | 1.05 | 0.14* | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_Chassis_LOD1` | 1244 | 1.72 | 2.88 | 1.05 | 0.14* | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_Chassis_LOD2` | 448 | 1.72 | 2.89 | 1.05 | 0.14* | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_Cone_LOD0` | 280 | 0.54 | 0.54 | 0.78 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_Cone_LOD1` | 128 | 0.55 | 0.55 | 0.78 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_Cone_LOD2` | 32 | 0.56 | 0.56 | 0.76 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_HazardPad_LOD0` | 652 | 2.48 | 2.36 | 0.14 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_HazardPad_LOD1` | 270 | 2.40 | 2.33 | 0.14 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_HazardPad_LOD2` | 60 | 2.24 | 2.30 | 0.09 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_StartGate_LOD0` | 2040 | 14.95 | 1.34 | 6.66 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_StartGate_LOD1` | 968 | 14.95 | 1.35 | 6.66 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_StartGate_LOD2` | 360 | 13.26 | 1.36 | 6.10 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_SteeringWheel_LOD0` | 568 | 0.53 | 0.34 | 0.46 | -0.224* | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_SteeringWheel_LOD1` | 248 | 0.53 | 0.35 | 0.47 | -0.221* | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_SteeringWheel_LOD2` | 168 | 0.53 | 0.34 | 0.46 | -0.218* | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_TireBarrier_LOD0` | 960 | 1.16 | 1.16 | 0.68 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_TireBarrier_LOD1` | 384 | 1.16 | 1.16 | 0.68 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_TireBarrier_LOD2` | 128 | 1.16 | 1.16 | 0.68 | 0.0 | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_Wheel_LOD0` | 1312 | 0.34 | 0.68 | 0.68 | -0.34* | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_Wheel_LOD1` | 468 | 0.34 | 0.68 | 0.66 | -0.331* | 0 | `MAT_Kart_Atlas` |
| `SM_Kart_Wheel_LOD2` | 76 | 0.34 | 0.68 | 0.68 | -0.34* | 0 | `MAT_Kart_Atlas` |

*\*Примітки щодо `minZ`:*
- `SM_Kart_Chassis` має дорожній просвіт `0.14 м`, щоб підвіска сиділа на рівні осей коліс (`Z = 0.34 м`, радіус `0.34 м`, низ шин на `Z = 0.000 м`).
- `SM_Kart_Wheel` і `SM_Kart_SteeringWheel` — рухомі деталі з origin у центрі осі обертання (§2.7 ТЗ).

## 3. Рухомі частини, точки кріплення й світіння

| Модель | Рухомі осі / кріплення (у координатах гри `+Y` вгору, `+Z` уперед) | Підфарбовування (`V [0.875; 1.0]`) | Світіння (Emission) |
|---|---|---|---|
| `Kart_Chassis` | Корінь `(0, 0, 0)` | Обтічник, бічні понтони, спойлер | Передні фари (тепло-білі), стоп-сигнал (червоний), турбо-кільця вихлопів і спідометр (бірюзові) |
| `Kart_Wheel` | `FL (-0.85, 0.34, 0.78)`, `FR (0.85, 0.34, 0.78)`, `RL (-0.85, 0.34, -0.80)`, `RR (0.85, 0.34, -0.80)`; обертання — **X**, поворот передніх — **Y** | — | — |
| `Kart_SteeringWheel` | `(0.0, 0.94, 0.04)`, нахил 34°; обертання навколо осі кермової колонки | — | Центральний логотип Біта (бірюзовий) |
| `Kart_BotHelmet` | `(0.0, 0.96, -0.45)` | Оболонка шолома | Блік на візорі (бірюзовий) |
| `Kart_StartGate` | Статична, просвіт 10.8 × 4.75 м | — | 3 стартові ліхтарі (червоний/жовтий/зелений) + маячки на вежах |
| `Kart_AnswerGate` | Статична, просвіт 10.8 × 4.6 м | — | LED-смуги на стійках і балці + 4 плафони смуг |
| `Kart_AnswerArch` | Статична, 1 смуга (3.3 × 4.6 м) | Рама арки і рамка таблички А–Г | Внутрішня бірюзова LED-смуга |
| `Kart_BoostPad` | Статична, 2.2 × 3.4 м | — | 3 шеврони турбо (бірюзові + золотий) і бічні кромки |
| `Kart_HazardPad` | Статична, 2.5 × 2.4 м | — | Фіолетові вірусні глітч-пікселі (`#A855F7`) |
| `Kart_TireBarrier` | Статична, 1.16 × 0.68 м | — | — |
| `Kart_Cone` | Статична, 0.54 × 0.78 м | — | — |

## 4. Файли здачі

- Скрипт моделей: [`assets/incoming/Kart/kart_models.py`](kart_models.py)
- Скрипт збірки, QA і рендеру: [`assets/incoming/Kart/build_kart_pack.py`](build_kart_pack.py)
- Ігровий пакет: [`iqa_kart.js`](../../../iqa_kart.js) (`window.KART_SRC`, 922 КБ)
- Cycles-превʼю (32 сэмпли, 1024 px):
  - [`preview_Kart_Hero.png`](preview_Kart_Hero.png) — геройський карт із Бітом + 2 боти (червоний, синій, жовтий), турбо й пляма заносу
  - [`preview_Kart_BitFit.png`](preview_Kart_BitFit.png) — крупний ракурс 3/4 посадки реального HD-Біта за кермом
  - [`preview_Gates_Props.png`](preview_Gates_Props.png) — стартова арка, ворота-відповіді, 4 кольорові арки, шини й конуси
  - [`preview_lods.png`](preview_lods.png) — порівняння `LOD0 / LOD1 / LOD2` поруч
