# Звіт K-OUTFIT — Костюми та шапки для Біта з KayKit Adventurers (`iqa_outfits.js`)

Дата: 28.11.2026 · Агент: **Antigravity (Gemini)** · Гілка: `hd` · Скрипт збірки: [`tools/build_outfits_pack.py`](../../tools/build_outfits_pack.py)

## 1. Підсумок

- **Пакет:** [`iqa_outfits.js`](../../iqa_outfits.js) (`window.OUTFITS_SRC`), розмір **1 378 КБ** (ліміт ≤ 1 536 КБ ✓).
- **Склад:** **7 повних костюмів** (`body` + плащ/колчан/рюкзак, `legL`, `legR`, `armL`, `armR`), **5 нових шапок/аксесуарів на голову**, **7 текстур WebP** (`256px` у `tex`, `128px` у `texS`), **3 рівні LOD (0 / 1 / 2)** у стандартному форматі `iqaDec()` як у `iqa_bit.js`.
- **Голова й обличчя Біта не змінюються, колізії перевірені автоматично:** кожну шапку підігнано непропорційно під широку TV-голову Біта (`1,32 × 0,86 × 0,925 м`) і перевірено через точне BVH-дерево реальної HD-голови (`remaining_inside = 0` для всіх 5 шапок, зазор `≥ 0,038 м`, з обрізкою нижнього коміра шолома лицаря). Повні головні убори (`KnightHelmet`, `MageHat`, `BearHat`) мають прапорець `hideAnt: true`, а `RogueMask` і `EngineerGoggles` сидять нижче кореня антени (`hideAnt: false`). Руки KayKit переведено з T-пози у природну позу Біта (опущені донизу під кутом 64°), тому всі 17 анімацій із `K-ANIM` (`iqa_anim.js`) працюють без правок.

## 2. Таблиця костюмів і шапок

| ID костюма | Назва (укр.) | Джерело (CC0) | Додатково на спині | Шапка (`hats`) | LOD0 / LOD1 / LOD2 (трик.) |
|---|---|---|---|---|---:|
| `knight` | Лицар | `Knight.glb` (FREE) | Червоний плащ | `KnightHelmet` (Шолом лицаря) | 2 542 / 1 412 / 751 |
| `mage` | Маг | `Mage.glb` (FREE) | Фіолетовий плащ | `MageHat` (Капелюх мага) | 2 425 / 1 350 / 714 |
| `barbarian` | Варвар | `Barbarian.glb` (FREE) | Хутряний пояс | `BearHat` (Ведмежа шапка) | 3 290 / 1 829 / 974 |
| `rogue` | Розбійник | `Rogue_Hooded.glb` (FREE) | Зелений плащ | `RogueMask` (Маска розбійника) | 3 023 / 1 680 / 893 |
| `ranger` | Слідопит | `Ranger.glb` (FREE) | Синій плащ + колчан | — | 3 937 / 2 190 / 1 164 |
| `druid` | Друїд | `Druid.fbx` (EXTRA) | Рюкзак із зіллями | — | 3 240 / 1 800 / 958 |
| `engineer` | Інженер | `Engineer.fbx` (EXTRA) | Рюкзак техніка | `EngineerGoggles` (Окуляри інженера) | 3 326 / 1 847 / 980 |

## 3. Інтеграція (для інтегратора `K-INT`)

Структура `JSON.parse(window.OUTFITS_SRC)`:
- `tex[id]` / `texS[id]` — WebP-атлас персонажа (256 / 128 px).
- `outfits[id]` — `{ n, tex, hat, parts: { body, legL, legR, armL, armR } }`, де кожна частина — масив `[LOD0, LOD1, LOD2]` для `iqaDec()`.
- `hats[hatId]` — `{ n, tex, hideAnt, lod: [LOD0, LOD1, LOD2] }`, координати вже у локальному просторі `head` Біта (підключається так само, як `bitHat()`; при `hideAnt: true` ховати антену як у `sk.ant === 0`).

## 4. Превʼю (на реальній HD-голові Біта — 3 ракурси, 0 перетинів)

- Вид спереду: [`assets/kenney/preview/outfits_bit_front.png`](../../assets/kenney/preview/outfits_bit_front.png)
- Вид 3/4 збоку: [`assets/kenney/preview/outfits_bit_side.png`](../../assets/kenney/preview/outfits_bit_side.png)
- Вид ззаду (плащі, колчан, рюкзаки): [`assets/kenney/preview/outfits_bit_back.png`](../../assets/kenney/preview/outfits_bit_back.png)
