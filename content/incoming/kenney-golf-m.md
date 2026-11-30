# Звіт K-GOLF-M — 3D-моделі мінігольфу й мармурової траси (`iqa_golf.js`)

Дата: 29.11.2026 · Агент: **Antigravity (Gemini, Windows ПК)** · Гілка: `hd` · Скрипти: [`assets/incoming/Golf/golf_models.py`](../../assets/incoming/Golf/golf_models.py), [`assets/incoming/Golf/build_golf_pack.py`](../../assets/incoming/Golf/build_golf_pack.py)

## Підсумок

- **Пакет:** [`iqa_golf.js`](../../iqa_golf.js) (`window.GOLF_SRC`), розмір **439 КБ** (ліміт ≤ 1 536 КБ ✓).
- **Склад (12 моделей × 3 LOD = 36 мешів `SM_Golf_*`, 1 матеріал `MAT_Golf_Atlas`, 2048-атлас Base Color + Emission):**
  - **Для `mg_golf.js` (`CELL = 1.45 м`):** мʼяч із світним обличчям Біта (`Golf_BitBall`), стрілка напрямку (`Golf_AimArrow`), ключка Біта-гольфіста (`Golf_Putter`), лунка (`Golf_HoleCup`), 3 нумеровані прапорці (`Golf_Flag_1/2/3`), бортик-стіна (`Golf_Wall`), млин-перешкода з тунелем (`Golf_Windmill` + рухомі лопаті `Golf_Windmill_Blades`).
  - **Для `mg_marble.js`:** той самий мʼяч-Біт (`Golf_BitBall`), стартова підставка (`Golf_MarbleStart`) і фінішна золота кубкова чаша (`Golf_MarbleCup`).
- **QA (§5 ТЗ):** `0` відкритих ребер на всіх 36 мешах, точний `minZ = 0` на всіх статичних обʼєктах. Повна таблиця — [`assets/incoming/Golf/REPORT.md`](../../assets/incoming/Golf/REPORT.md).
- **Cycles-превʼю:** [`preview_Golf_Hero.png`](../../assets/incoming/Golf/preview_Golf_Hero.png), [`preview_Golf_lods.png`](../../assets/incoming/Golf/preview_Golf_lods.png).
