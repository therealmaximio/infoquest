# K-ICONS — 24 SVG-іконки тем інформатики

- **Задача:** `K-ICONS` (`docs/plan-kenney.md` §6.2)
- **Виконавець:** Antigravity (Windows ПК)
- **Дата:** 29.11
- **Формат:** `viewBox="0 0 48 48"`, `width="48" height="48"`, чистий SVG без `<text>`, оптимізовано під світлу (`#FFFFFF`) і темну (`#1B2340`) теми (двошарові контрастні лінії `#1E293B` + світлі/золоті ядра для тонких деталей, чітка читабельність у `48px` та `24px`).

## Що створено

| Файл | Призначення | Розмір |
|---|---|---|
| `content/incoming/icons/*.svg` | 24 окремі SVG-файли тем інформатики | 23.2 КБ разом (548–1753 Б) |
| `content/incoming/icons/icons_bundle.js` | Готовий JS-бандл `window.IQ_TOPIC_ICONS` для інтеграції в `index.html` (`K-INT`) | 25.2 КБ |
| `content/incoming/icons/preview.html` | Інтерактивна сторінка перевірки (світла + темна теми, `48px` і `24px`) | — |
| `content/incoming/icons/generate_icons.py` | Відтворюваний Python-генератор усіх 24 SVG, бандлу та превʼю | — |

## Перелік усіх 24 іконок

| № | Ключ (`IQ_TOPIC_ICONS`) | Файл | Тема (укр.) | Розмір |
|---:|---|---|---|---:|
| 1 | `cpu` | `cpu.svg` | Процесор | 1070 Б |
| 2 | `memory` | `memory.svg` | Памʼять | 1134 Б |
| 3 | `file` | `file.svg` | Файл | 548 Б |
| 4 | `folder` | `folder.svg` | Папка | 578 Б |
| 5 | `network` | `network.svg` | Мережа | 913 Б |
| 6 | `wifi` | `wifi.svg` | Wi-Fi | 973 Б |
| 7 | `password` | `password.svg` | Пароль | 700 Б |
| 8 | `virus` | `virus.svg` | Вірус | 1753 Б |
| 9 | `algorithm` | `algorithm.svg` | Алгоритм | 915 Б |
| 10 | `loop` | `loop.svg` | Цикл | 896 Б |
| 11 | `condition` | `condition.svg` | Умова | 1183 Б |
| 12 | `variable` | `variable.svg` | Змінна | 926 Б |
| 13 | `table` | `table.svg` | Таблиця | 677 Б |
| 14 | `presentation` | `presentation.svg` | Презентація | 1190 Б |
| 15 | `text` | `text.svg` | Текст | 746 Б |
| 16 | `drawing` | `drawing.svg` | Малюнок | 1111 Б |
| 17 | `mail` | `mail.svg` | Пошта | 838 Б |
| 18 | `browser` | `browser.svg` | Браузер | 1048 Б |
| 19 | `cloud` | `cloud.svg` | Хмара | 556 Б |
| 20 | `printer` | `printer.svg` | Принтер | 860 Б |
| 21 | `keyboard` | `keyboard.svg` | Клавіатура | 1483 Б |
| 22 | `mouse` | `mouse.svg` | Миша | 1071 Б |
| 23 | `monitor` | `monitor.svg` | Монітор | 900 Б |
| 24 | `server` | `server.svg` | Сервер | 1181 Б |

## Як підключити у `K-INT`

1. Підключити `content/incoming/icons/icons_bundle.js` (або скопіювати у корінь як `iqa_icons.js` на етапі інтеграції):
   ```html
   <script src="content/incoming/icons/icons_bundle.js"></script>
   ```
2. Вставляти іконку теми в картку питання / меню тем / прогрес без мережевих запитів (працює і в `file://`, і в Android APK):
   ```js
   const iconHtml = (window.IQ_TOPIC_ICONS && window.IQ_TOPIC_ICONS[topicKey]) || '';
   // Приклад: вставити у слот 32×32 або 24×24 (SVG масштабується через CSS width/height)
   slotEl.innerHTML = iconHtml;
   ```
3. За потреби можна також підключати окремі файли як `<img src="content/incoming/icons/cpu.svg" width="32" height="32" alt="">`.

## Перевірка

- Усі 24 SVG пройшли XML-валідацію, `0` тегів `<text>`, коректний `viewBox="0 0 48 48"`.
- Візуально перевірено в браузері на сторінці `content/incoming/icons/preview.html`: `0` помилок у консолі, усі 96 рендерів (24 × 2 розміри `48px`/`24px` × 2 теми) чіткі й контрастні як на світлому (`#FFFFFF`), так і на темному (`#1B2340`) фоні.
- `index.html`, `tests/` та існуючі файли `tools/` не змінювались — конфліктів з `K-INT` немає.
