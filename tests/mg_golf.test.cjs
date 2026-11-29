const { test } = require("node:test");
const assert = require("node:assert/strict");
const { courses, simulate } = require("../mg_golf.js");
const play = (i, cmds) => simulate(courses[i].rows, cmds);
test("Три лунки можна пройти з першого удару", () => {
  [["three"], ["two", "right", "one", "repeat"], ["three", "wall", "three"]].forEach((cmds, i) =>
    assert.equal(play(i, cmds).result, "goal"));
});
test("Стіна зупиняє м’яч, вода приймає його, коротка програма завершується", () => {
  assert.deepEqual(play(1, ["three"]).path.at(-1), { x: 2, y: 0, dir: 0 });
  assert.equal(play(1, ["three"]).result, "wall");
  assert.equal(play(1, ["right", "one"]).result, "water");
  assert.equal(play(0, ["one"]).result, "short");
  assert.equal(play(0, []).result, "short");
});
test("Умова пропускає поворот на вільному шляху, межа поля є стіною", () => {
  assert.equal(play(0, ["wall", "one", "repeat", "repeat"]).result, "goal");
  assert.equal(play(0, ["left", "one"]).result, "wall");
  assert.equal(play(0, ["left", "wall", "three"]).result, "goal");
});
test("Лунка завершує програму одразу, наступний удар починається зі старту", () => {
  assert.equal(play(0, ["two", "two", "right"]).path.length, 4);
  play(1, ["right", "one"]);
  assert.equal(play(1, ["two", "right", "two"]).result, "goal");
});
test("Усі 32 лунки K-TEXT (content/incoming/golf.md) проходяться авторською програмою", () => {
  require("../mg_golf_data.js");
  const D = global.MG_DATA_GOLF, { labels } = require("../mg_golf.js");
  let n = 0;
  for (const k in D) for (const h of D[k]) {
    assert.equal(simulate(h.rows, h.best, h.dir).result, "goal", k + " клас · " + h.name);
    for (const id of h.best) assert.ok(id in labels, "невідома команда " + id);
    n++;
  }
  assert.equal(n, 32);
});
test("Нові команди: назад N, повторити ×N, старт обличчям на північ", () => {
  const rows = ["#O#", "#.#", "#S#", "###"];
  assert.equal(simulate(rows, ["f2"], 3).result, "goal");
  assert.equal(simulate(rows, ["f1", "rep2"], 3).result, "goal");
  assert.equal(simulate(rows, ["right", "right", "b2"], 3).result, "goal");
  assert.equal(simulate(rows, ["b1"], 3).result, "wall");
});
