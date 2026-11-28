# Звіт K-CONV — Конвертер Kenney / KayKit у формат ІнфоКвест HD

Дата: 28.11.2026 · Агент: **Antigravity (Gemini)** · Гілка: `hd`

## 1. Що зроблено

Створено універсальний headless-конвертер [`tools/kenney_import.py`](../../tools/kenney_import.py) для **Blender 4.5 LTS** без змін у `index.html`, `tests/` та наявних скриптах `tools/`:

- **Підтримка форматів:** `.glb`, `.gltf`, `.fbx` (включно з Unity EXTRA-наборами KayKit) та `.obj`, з автоматичним пріоритетом `GLB > GLTF > FBX > OBJ` і фолбеком на `OBJ` для старих ASCII FBX (як у `Racing Kit`).
- **Осі, масштаб, опорна точка, імена:** склеювання складених моделей (`join` із збереженням трансформацій і очищенням вбудованих анімацій), центр основи у нулі (`Z = 0`), колекція `COL_<Префікс>`, імена мешів `SM_<Префікс>_<Модель>` для прямого експорту через `tools/iqa_export.py`.
- **5 палітр островів** за `docs/tz-modeli.md` §1 (`school`, `winter`, `sakura`, `desert`, `ancient`) + `original` (без перефарбування, напр. для 4 кольорів відповідей KayKit). Опція `--all-themes` генерує всі 5 тем за один запуск; `--palette-dir` зберігає готові PNG-палітри.
- **Запікання безтекстурних наборів у палітру 64×64:** автоматично виявляє плоскі матеріали без текстури (`Racing Kit`, частина `Car Kit` тощо), збирає їхні кольори у сітку 8×8 (клітинки по 8×8 пікс., без кровоточивості WebP/mipmap), переносить UV у центр клітинки й об'єднує всі плоскі матеріали в один `MAT_<Префікс>_Pal64`.
- **Дедуплікація текстур:** однакові текстури з різних папок кольорів (як `platformer_texture.png` у `blue/red/green/yellow` KayKit) зливаються в один атлас за хешем пікселів — замість 4 текстур у пакеті лишається **1**.
- **Рендер превʼю та пакування JS:** прапорець `--preview <шлях.png>` рендерить ортографічний ряд моделей; `--js <шлях.js> --var <ІМʼЯ>` пакує JSON-пакет у готовий JS-файл гри.

### Приклади запуску

```sh
# 1) Kenney GLB одразу в усіх 5 темах островів + превʼю і PNG-палітри
python3 tools/kenney_import.py --pack "Platformer Kit" \
  --models "block-grass-large,block-moving,key,lock,chest,door-rotate,coin-gold,spring,flag,saw" \
  --all-themes --tex-size 256 --palette-dir assets/kenney/palettes \
  --preview assets/kenney/preview/platformer.png --out assets/build/kenney_platformer.json

# 2) Безтекстурний набір (Racing Kit) -> автозапікання плоских кольорів у палітру 64×64
python3 tools/kenney_import.py --pack "Racing Kit" \
  --models "barrierRed,barrierWhite,fenceCurved,overheadRound,roadStraight,roadCornerSmall,grandStand,grandStandCovered" \
  --theme school --scale 10 --tex-size 128 --out assets/build/kenney_racing.json

# 3) KayKit glTF (4 кольори відповідей, дедуплікація в 1 текстуру)
python3 tools/kenney_import.py --pack "KayKit/Platformer" \
  --models "platform_2x2x1_blue,platform_2x2x1_red,platform_2x2x1_green,platform_2x2x1_yellow,spring_pad_blue,hoop_blue,arch_blue" \
  --theme original --tex-size 256 --out assets/build/kaykit_platformer.json

# 4) KayKit Unity EXTRA (FBX-пастки)
python3 tools/kenney_import.py --pack "KayKit/Platformer_EXTRA (з Unity)" \
  --models "saw_trap_green,hammer_green,spikeblock_omni_green,swiper_long_green,chest_green" \
  --theme original --tex-size 256 --out assets/build/kaykit_extra.json
```

---

## 2. Перевірка на реальних наборах (таблиця моделей, трикутники, розмір пакетів)

Усі перевірки виконано в **Blender 4.5.16 LTS** (`--factory-startup`) через `tools/iqa_export.py`. Усі пакети значно нижче ліміту 1,5 МБ.

| Набір | Формат | Теми | Моделей | Текстур | Сума трик. | Розмір JSON | Превʼю |
|---|---|---|---:|---:|---:|---:|---|
| Kenney `Platformer Kit` | `.glb` | 5 (`school`, `winter`, `sakura`, `desert`, `ancient`) | 10 | 1 | 1 827 | 62–63 КБ | `assets/kenney/preview/platformer_<тема>.png` |
| Kenney `Racing Kit` | `.obj` (фолбек з ASCII FBX) | `school` (запечено 6 плоских кольорів у 64×64) | 8 | 2 (pal64 + сітка) | 1 058 | 52 КБ | `assets/kenney/preview/racing_school.png` |
| KayKit `Forest Nature` | `.gltf` | `original` | 7 | 1 | 2 060 | 57 КБ | `assets/kenney/preview/kaykit_forest.png` |
| KayKit `Platformer Pack` | `.gltf` (4 кольори) | `original` | 7 | 1 (дедупліковано з 4) | 2 752 | 77 КБ | `assets/kenney/preview/kaykit_platformer.png` |
| KayKit `Platformer EXTRA` | `.fbx` (Unity) | `original` | 5 | 1 | 4 958 | 178 КБ | `assets/kenney/preview/kaykit_extra.png` |

### Детальна таблиця моделей (перевірочні пакети)

| ID у пакеті | Трикутників | Габарити (Ш × В × Г, м) | Джерело |
|---|---:|---|---|
| `KenneyPlatformer_block_grass_large` | 92 | 2,08 × 1,00 × 2,08 | Kenney Platformer Kit |
| `KenneyPlatformer_block_moving` | 136 | 1,00 × 0,30 × 1,00 | Kenney Platformer Kit |
| `KenneyPlatformer_chest` | 232 | 0,50 × 0,53 × 0,52 | Kenney Platformer Kit |
| `KenneyPlatformer_coin_gold` | 124 | 0,40 × 0,40 × 0,18 | Kenney Platformer Kit |
| `KenneyPlatformer_door_rotate` | 401 | 0,60 × 1,00 × 0,28 | Kenney Platformer Kit |
| `KenneyPlatformer_flag` | 110 | 0,42 × 0,90 × 0,11 | Kenney Platformer Kit |
| `KenneyPlatformer_key` | 148 | 0,38 × 0,22 × 0,07 | Kenney Platformer Kit |
| `KenneyPlatformer_lock` | 100 | 0,34 × 0,40 × 0,19 | Kenney Platformer Kit |
| `KenneyPlatformer_saw` | 128 | 0,79 × 0,79 × 0,30 | Kenney Platformer Kit |
| `KenneyPlatformer_spring` | 356 | 0,75 × 0,47 × 0,75 | Kenney Platformer Kit |
| `KenneyRacing_barrierRed` / `barrierWhite` | 28 | 2,50 × 1,31 × 1,23 | Kenney Racing Kit (`scale=10`, pal64) |
| `KenneyRacing_fenceCurved` | 352 | 10,00 × 8,20 × 3,20 | Kenney Racing Kit (`scale=10`, pal64) |
| `KenneyRacing_overheadRound` | 132 | 18,67 × 9,33 × 3,30 | Kenney Racing Kit (`scale=10`, pal64) |
| `KenneyRacing_roadStraight` / `roadCornerSmall` | 18 / 204 | 10,00 × 0,20 × 10,00 | Kenney Racing Kit (`scale=10`, pal64) |
| `KenneyRacing_grandStand` / `Covered` | 128 / 168 | 10,00 × 8,96–11,86 × 10,00 | Kenney Racing Kit (`scale=10`, pal64) |
| `KayKitForest_Tree_1/2/3_A_Color1` | 530 / 336 / 978 | 2,6–3,2 × 3,5–4,7 × 2,0–3,3 | KayKit Forest |
| `KayKitForest_Bush_1_A_Color1` | 72 | 0,27 × 0,23 × 0,23 | KayKit Forest |
| `KayKitForest_Rock_1/2/3_A_Color1` | 48 / 12 / 84 | 0,22–0,96 × 0,22–0,86 × 0,22–0,81 | KayKit Forest |
| `KayKitPlatformer_platform_2x2x1_*` (4 кол.) | 84 × 4 | 2,00 × 1,00 × 2,00 | KayKit Platformer |
| `KayKitPlatformer_spring_pad_blue` | 712 | 1,50 × 1,00 × 1,50 | KayKit Platformer |
| `KayKitPlatformer_hoop_blue` | 768 | 3,40 × 4,70 × 0,75 | KayKit Platformer |
| `KayKitPlatformer_arch_blue` | 936 | 3,75 × 3,70 × 0,75 | KayKit Platformer |
| `KayKitPlatformerEXTRAUnity_saw_trap_green` | 1 412 | 6,80 × 2,00 × 6,80 | KayKit Platformer EXTRA (FBX) |
| `KayKitPlatformerEXTRAUnity_hammer_green` | 620 | 4,00 × 7,50 × 3,00 | KayKit Platformer EXTRA (FBX) |
| `KayKitPlatformerEXTRAUnity_spikeblock_omni_green` | 516 | 4,00 × 4,00 × 4,00 | KayKit Platformer EXTRA (FBX) |
| `KayKitPlatformerEXTRAUnity_swiper_long_green` | 1 302 | 1,00 × 1,50 × 4,88 | KayKit Platformer EXTRA (FBX) |
| `KayKitPlatformerEXTRAUnity_chest_green` | 1 108 | 1,20 × 1,10 × 1,19 | KayKit Platformer EXTRA (FBX) |

## 3. Артефакти

- Конвертер: `tools/kenney_import.py`
- Згенеровані палітри 5 тем і запечена 64×64: `assets/kenney/palettes/`
- Превʼю перевірочних наборів: `assets/kenney/preview/`
- Готовий до переходу на наступну задачу черги **Antigravity**: **K-OBBY-M** (повний пакет `iqa_obby.js` + KayKit Forest).
