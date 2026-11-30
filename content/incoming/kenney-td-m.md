# Звіт K-TD-M — 3D-моделі баштової оборони «Захисти сервер 3D» (`iqa_td.js`)

Дата: 29.11.2026 · Агент: **Antigravity (Gemini, Windows ПК)** · Гілка: `hd` · Скрипти: [`assets/incoming/TD/td_models.py`](../../assets/incoming/TD/td_models.py), [`assets/incoming/TD/build_td_pack.py`](../../assets/incoming/TD/build_td_pack.py)

## Підсумок

- **Пакет:** [`iqa_td.js`](../../iqa_td.js) (`window.TD_SRC`), розмір **1 354 КБ** (ліміт ≤ 1 536 КБ ✓).
- **Склад (20 моделей × 3 LOD = 60 мешів `SM_TD_*`, 1 матеріал `MAT_TD_Atlas`, 2048-атлас Base Color + Emission):**
  - **«Сервер школи» (`TDCore`)** — `TD_ServerCore` (стійка зі світними LED-лезами, Wi-Fi-антенами й щитом) + `TD_Pad` (восьмигранний майданчик під `CELL = 1.35 м`).
  - **3 антивірусні башти × 3 рівні (`TDTowers`)** — `TD_Firewall_L1/L2/L3` («Фаєрвол», помаранчевий щит), `TD_Scanner_L1/L2/L3` («Сканер», блакитний радар/лазер), `TD_Patch_L1/L2/L3` («Оновлення», фіолетово-смарагдова ракетниця на 2 / 4 / 6 ракет).
  - **4 вороги-віруси + 5 рухомих частин (`TDVirus`)** — `TD_VirusGlitch` (+ `Legs`), `TD_VirusSpam` (+ `WingL`, `WingR`), `TD_VirusTrojan` (+ `Wheel`), `TD_VirusX` (+ `Ring`).
- **QA (§5 ТЗ):** `0` відкритих ребер на всіх 60 мешах, точний `minZ = 0` на всіх базових моделях, повна таблиця й метадані кріплень у [`assets/incoming/TD/REPORT.md`](../../assets/incoming/TD/REPORT.md).
- **Cycles-превʼю (32 сэмпли, 1024 px):** [`preview_TD_Towers_Core.png`](../../assets/incoming/TD/preview_TD_Towers_Core.png), [`preview_TD_Viruses.png`](../../assets/incoming/TD/preview_TD_Viruses.png), [`preview_lods.png`](../../assets/incoming/TD/preview_lods.png).
