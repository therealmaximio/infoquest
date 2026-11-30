# M-H — Набір 3D-моделей `Coast` (`iqa_coast.js`)

Готовий пакет 3D-моделей узбережжя та тематичних інтерактивних точок островів за карточкою **H** (`docs/tz-modeli.md` §8).

- **Бандл:** `iqa_coast.js` (`1 131.3 КБ`, `window.IQA_COAST`, **22 моделі × LOD0/1/2** + `_Detail` + `_COL`)
- **Вихідний Blender-скрипт:** `assets/incoming/Coast/coast_models.py` (відтворюваний, `SEED = 20261129`, єдиний атлас `2048×2048` `T_Coast_BC` + `T_Coast_E`)
- **Скрипт збірки та QA:** `assets/incoming/Coast/build_coast_pack.py`
- **Полоса подкраски (tint band):** `V [0.875; 1.0]` (`Coast_Sailboat`, `Coast_BeachUmbrella`, `Coast_Flag`)
- **Колізії `_COL`:** `Coast_Pier` (`1` коробка палуби), `Coast_SledHill` (`9` коробок схилу й майданчика)
- **Деталь `_Detail`:** `Coast_Aquarium` (зграя тропічних рибок на LOD0/LOD1, автоматично зникає на LOD2)
- **Детальна таблиця моделей, осей обертання та чек-лист:** `assets/incoming/Coast/REPORT.md`
- **Превʼю (Cycles):** `assets/incoming/Coast/preview_Coast_Boats_Beach.png`, `preview_Coast_Interactive.png`, `preview_Coast_Islands.png`, `preview_Coast_LODs.png`
