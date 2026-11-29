# M-D — Школа внутри: 4 локації (`Interior` — `iqa_interior.js`)

- **Задача:** `M-D` (карточка **D** із `docs/tz-modeli.md` §8)
- **Виконавець:** Antigravity (Windows ПК, Blender 4.5.10 LTS)
- **Дата:** 29.11
- **Пакет гри:** `iqa_interior.js` (**774.6 КБ** ≤ 1,5 МБ, **38 моделей** `window.IQA_INTERIOR`, **115 мешів** у сцені, `0` відкритих ребер)
- **Матеріали:**
  - `MAT_Interior_Atlas` (`2048×2048` `T_Interior_BC` + `T_Interior_E`, Emission Strength = `2.2`: монітори ПК, миготливі індикатори серверних стійок, фіолетові кристали Вірусу-X, кулер, турнікет, вікна)
  - `MAT_Interior_Screen` (окремий матеріал для 3 замінних екранів `_Screen`: дошка класу, табло спортзалу, головна консоль серверної — гра може підставляти свій Canvas прямо на нього).

## Перелік 38 моделей за 4 локаціями

### Спільна архітектура та двері (`Door` — петля на `X = 0`, обертання навколо вертикальної осі!)
- `Interior_Door_Class` (`156/92/36` трик., `1.09×2.28 м`) — звичайні двері кабінету
- `Interior_Door_Map` (`212/116/60` трик., `1.09×2.28 м`) — фіолетові двері «мапи» зі світним кристалом
- `Interior_Window` (`268/108/72` трик., `2.4×1.8 м`) — вікно з жалюзі та світним небом
- `Interior_WallClock` (`160/112/56` трик., `Ø 0.55 м`) — настінний шкільний годинник

### 1. `Hall` — Коридор (52 × 10 × 4,6 м)
- `Interior_Hall_Lockers` (`328/168/72` трик.) — ряд 4 двоколірних шафок
- `Interior_Hall_NoticeBoard` (`116/84/24` трик.) — коркова дошка з нотатками (без тексту)
- `Interior_Hall_StarStand` (`380/156/120` трик.) — стенд «Зірки класу» з кубком
- `Interior_Hall_Cooler` (`184/120/64` трик.) — кулер зі світним синім бутлем
- `Interior_Hall_Bench` (`220/60/36` трик.) — лавка коридору
- `Interior_Hall_Planter` (`588/332/108` трик.) — діжка з кімнатною рослиною
- `Interior_Hall_Extinguisher` (`224/168/120` трик.) — вогнегасник
- `Interior_Hall_TrashBin` (`88/56/56` трик.) — урна
- `Interior_Hall_Turnstile` (`256/128/128` трик.) — вхід-турнікет із зеленим LED
- `Interior_Hall_Runner` (`12/12/12` трик., `4.0×2.2 м`) — стикована килимова доріжка

### 2. `Class` — Клас інформатики (18 × 18 × 4,6 м)
- `Interior_Class_PCDesk` (`316/220/120` трик.) — парта з монітором (Emission), клавіатурою, мишею й системником
- `Interior_Class_TeacherDesk` (`172/108/84` трик.) — стіл учителя з ноутбуком і книгами
- `Interior_Class_Board` (`148/84/24` трик.) + **`Interior_Class_Board_Screen`** (`12` трик., `MAT_Interior_Screen`)
- `Interior_Class_Chair` (`160/96/96` трик.) — учнівський стілець
- `Interior_Class_Bookshelf` (`116/84/84` трик.) — шафа з кольоровими підручниками
- `Interior_Class_Printer` (`80/48/48` трик.) — лазерний принтер
- `Interior_Class_MiniRack` (`56/24/24` трик.) — мала серверна стійка класу (Emission LED)
- `Interior_Class_Decor` (`520/364/208` трик.) — глобус і кактус у горщику

### 3. `Gym` — Спортзал (24 × 16 × 7 м)
- `Interior_Gym_Hoop` (`196/132/100` трик.) — баскетбольний щит, кільце й сітка
- `Interior_Gym_WallBars` (`512/272/176` трик.) — шведська стінка з турніком
- `Interior_Gym_Mat` (`44/12/12` трик.) — гімнастичний мат
- `Interior_Gym_BallCart` (`1048/780/380` трик.) — візок-кошик із баскетбольними мʼячами
- `Interior_Gym_Goal` (`216/168/168` трик.) — ворота міні-футболу з сіткою
- `Interior_Gym_Bleachers` (`168/72/72` трик.) + **`_COL`** (`3` прохідні сходинки, 36 трик.)
- `Interior_Gym_Scoreboard` (`56/24/24` трик.) + **`Interior_Gym_Scoreboard_Screen`** (`12` трик., `MAT_Interior_Screen`)

### 4. `Server` — Серверна, фінал сюжету (14 × 10 × 4,6 м)
- `Interior_Server_Rack` (`80/48/48` трик.) — висока серверна стійка з LED-індикаторами (Emission)
- `Interior_Server_CableTray` (`48/48/48` трик., `4.0 м`) — стельовий кабельний лоток зі світними кабелями
- `Interior_Server_Console` (`156/60/60` трик.) + **`Interior_Server_Console_Screen`** (`12` трик., `MAT_Interior_Screen`)
- `Interior_Server_Vent` (`56/24/24` трик.) — промислова вентиляція
- `Interior_Server_Crystal_A` (`188/188/106` трик., `H 2.25 м`) — **фіолетові кристали вірусу** (Emission)
- `Interior_Server_Crystal_B` (`188/188/106` трик., `H 1.40 м`) — малий кластер кристалів вірусу (Emission)

## Чек-лист ТЗ §6

- [x] Усі 4 приміщення (`Hall`, `Class`, `Gym`, `Server`) + окремі рухомі двері `_Door` і 3 екрани `_Screen` із `MAT_Interior_Screen`.
- [x] `0` відкритих ребер (`boundary_errors = 0`) у всіх 115 мешах, розмір `iqa_interior.js` = `774.6 КБ` (`< 1,5 МБ`).
- [x] 4 Cycles-діорами (`preview_Interior_Hall.png`, `Class`, `Gym`, `Server`) перевірені візуально.
- [x] `index.html`, `tests/` і файли в `tools/` не змінювались.
