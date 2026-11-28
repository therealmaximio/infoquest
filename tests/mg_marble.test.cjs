const test = require("node:test");
const assert = require("node:assert/strict");
const { challenges, shuffledOrder, move, connected } = require("../mg_marble.js");

test("Банк зберігає умову та повні послідовності з 4–6 різних кроків", () => {
  const steps = ["Відкрити", "Написати", "Перевірити", "Надіслати"];
  const longer = steps.concat(["Дочекатися", "Прочитати"]);
  const items = challenges([{ t: "Пошта", o: [
    ["§Надішли лист", ...steps], steps, longer, steps.slice(1), [...longer, "Ще"],
    [null, ...steps], [...steps, ""], [...steps, steps[0]] ] }]);
  assert.deepEqual(items, [{ title: "Надішли лист", steps }, { title: "Пошта", steps: longer }]);
});

test("Старт перемішаний навіть за тотожної перестановки", () => {
  for (let n = 4; n <= 6; n++) {
    const order = shuffledOrder(n, a => a);
    assert.equal(new Set(order).size, n);
    assert.ok(connected(order) < n);
    move(order, n - 1, 0);
    assert.equal(connected(order), n);
  }
});

test("Кулька проходить лише неперервну правильну частину траси", () => {
  const order = [0, 1, 3, 2, 4];
  assert.equal(connected(order), 2);
  move(order, 3, 2);
  assert.equal(connected(order), 5);
  move(order, 0, 4);
  assert.deepEqual(order, [1, 2, 3, 4, 0]);
  assert.equal(connected(order), 0);
});

test("Скасоване або некоректне переміщення не втрачає секцій", () => {
  const order = [2, 1, 0, 3];
  for (const [a, b] of [[1, 1], [-1, 2], [3, 4], [null, 0]]) move(order, a, b);
  assert.deepEqual(order, [2, 1, 0, 3]);
});
