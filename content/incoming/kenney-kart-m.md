# Звіт K-KART-M — 3D-моделі картингу «Гонка знань» (`iqa_kart.js`)

Дата: 29.11.2026 · Агент: **Antigravity (Gemini, Windows ПК)** · Гілка: `hd` · Скрипти: [`assets/incoming/Kart/kart_models.py`](../../assets/incoming/Kart/kart_models.py), [`assets/incoming/Kart/build_kart_pack.py`](../../assets/incoming/Kart/build_kart_pack.py)

## 1. Підсумок

- **Пакет:** [`iqa_kart.js`](../../iqa_kart.js) (`window.KART_SRC`), розмір **922 КБ** (ліміт ≤ 1 536 КБ ✓).
- **Склад:** **11 процедурних моделей** у 3 явних рівнях LOD (`LOD0 / LOD1 / LOD2`, 33 меші `SM_Kart_*`), єдиний матеріал `MAT_Kart_Atlas`, процедурний 2048-атлас Base Color + Emission (`0` зовнішніх файлів), **4 готові колірні текстури** (`T_Kart_BC` нейтральна tint + `kart_red`, `kart_blue`, `kart_yellow`) та `texS` (512 px) для слабких ПК.
- **Перевірено на реальному Біті (`iqa_bit.js`) і геометрії `mg_kart.js` (`hd-kart`):** кокпіт, крісло, кермо та 4 колеса (`±0.85`, `R = 0.34 м`) збігаються з координатами `mg_kart.js`, без перетинів; ширина воріт `12.6 м` (просвіт `10.8 м` > `TW = 10 м`).
- **QA (§5 ТЗ):** `0` відкритих ребер на всіх 33 мешах, точний `minZ = 0` на всіх статичних обʼєктах, усі трикутники в бюджеті §3.

## 2. Таблиця моделей

| ID в `KART_SRC.m` | Призначення | LOD0 / LOD1 / LOD2 (трик.) | Особливості |
|---|---|---:|---|
| `Kart_Chassis` | Корпус картинга | 2 468 / 1 244 / 448 | Tint band (`V [0.875; 1.0]`), фари, стопи, турбо-вихлоп, спойлер |
| `Kart_Wheel` | Колесо (`R = 0.34 м`) | 1 312 / 468 / 76 | Origin у центрі осі; обертання X, поворот Y |
| `Kart_SteeringWheel` | Кермо | 568 / 248 / 168 | Origin у маточині, нахил 34°, світиться кнопка Біта |
| `Kart_BotHelmet` | Шолом водія-бота | 712 / 384 / 240 | Tint band під 3 кольори ботів, темний візор із бліком |
| `Kart_StartGate` | Стартова / фінішна арка | 2 040 / 968 / 360 | Клітчастий міст, 3 стартові ліхтарі R/Y/G, прапорці |
| `Kart_AnswerGate` | Ворота-відповіді (10 м) | 1 224 / 496 / 144 | Світлодіодна рама + 4 плафони смуг А–Г |
| `Kart_AnswerArch` | Арка 1 смуги (картинг / оббі) | 708 / 324 / 132 | Tint band під `LANE_C`, LED-рамка, табличка А–Г |
| `Kart_BoostPad` | Майданчик турбо | 432 / 168 / 48 | 3 світні шеврони турбо (бірюза + золото) |
| `Kart_HazardPad` | Пляма заносу (вірус-глітч) | 652 / 270 / 60 | Глянцева фіолетова калюжа з бульбашками й глітч-пікселями |
| `Kart_TireBarrier` | Огорожа з шин | 960 / 384 / 128 | Здвоєні шини (чорна + червоно-біла) |
| `Kart_Cone` | Гоночний конус | 280 / 128 / 32 | Оранжевий із двома світловідбивними смугами |

## 3. Деталі й превʼю

- Повний звіт і бриф: [`assets/incoming/Kart/REPORT.md`](../../assets/incoming/Kart/REPORT.md)
- Рендери Cycles (32 сэмпли, 1024 px): [`preview_Kart_Hero.png`](../../assets/incoming/Kart/preview_Kart_Hero.png), [`preview_Kart_BitFit.png`](../../assets/incoming/Kart/preview_Kart_BitFit.png), [`preview_Gates_Props.png`](../../assets/incoming/Kart/preview_Gates_Props.png), [`preview_lods.png`](../../assets/incoming/Kart/preview_lods.png)
