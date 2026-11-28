"""Перевірка вікторин ІнфоКвесту: шукає питання, де правильну відповідь можна вгадати без знань.

Запуск:  python tools/check_quiz.py            — підсумок по класах
         python tools/check_quiz.py звіт.csv   — ще й список проблемних питань (Excel, роздільник «;»)
Код виходу 1, якщо є проблеми (зручно для перевірки перед збіркою).
"""
import csv, json, sys
from collections import Counter
from pathlib import Path

LONG = 1.3                     # правильна довша за найдовшу хибну в 1,3 раза — помітна підказка
MIN_DIFF = 5                   # …і хоча б на 5 символів: «15» проти «8» підказкою не є
FILLER = {"Ніяк", "Нічого"}    # «порожні» хибні відповіді, які діти відкидають одразу


def issues(q):
    """q = [питання, правильна, хибна, ...] → список проблем цього питання."""
    right, wrong = q[1], q[2:]
    out = []
    longest = max(len(w) for w in wrong)
    if len(right) >= LONG * longest and len(right) - longest >= MIN_DIFF:
        out.append("правильна найдовша")
    if FILLER & set(wrong):
        out.append("порожня хибна: " + ", ".join(sorted(FILLER & set(wrong))))
    if len(set(q[1:])) < len(q[1:]):
        out.append("однакові варіанти")
    return out


assert issues(["?", "Тестування на різних прикладах", "Вгадування", "Нічого", "Видалення"]) == ["правильна найдовша", "порожня хибна: Нічого"]
assert issues(["?", "Байт", "Біт", "Кілобайт", "Мегабайт"]) == []
assert issues(["?", "15", "8", "5", "3"]) == []


def load(path):
    for line in open(path, encoding="utf8"):
        if line.startswith("const DATA = "):
            return json.loads(line[line.index("{"):].rstrip().rstrip(";"))
    sys.exit("У файлі немає рядка «const DATA = …»")


def main():
    sys.stdout.reconfigure(encoding="utf-8")   # консоль Windows інакше показує кракозябри
    data = load(Path(__file__).resolve().parent.parent / "index.html")
    rows, total, bad = [], Counter(), Counter()
    for k, cls in data.items():
        for les in cls["lessons"]:
            for q in les.get("q", []):
                total[k] += 1
                found = issues(q)
                if found:
                    bad[k] += 1
                    rows.append([k, les["n"], les["t"], q[0], q[1], " | ".join(q[2:]), "; ".join(found)])
    for k in total:
        print(f"{k} клас: {bad[k]:4} з {total[k]:4} питань з підказкою ({bad[k] * 100 // total[k]}%)")
    print(f"Разом: {sum(bad.values())} з {sum(total.values())}")
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["Клас", "Урок", "Тема", "Питання", "Правильна", "Хибні", "Проблема"])
            w.writerows(rows)
        print("Список:", sys.argv[1])
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main())
