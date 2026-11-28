const test = require("node:test");
const assert = require("node:assert/strict");
const { init, answer, buy, launch, advance, position, road } = require("../mg_td.js");

function runWave(s) {
  launch(s);
  for (let tick = 0; tick < 60 * 45 && s.phase === "wave"; tick++) advance(s,1/60);
  assert.notEqual(s.phase,"wave");
}

test("Питання дає енергію один раз, помилка не дає енергії", () => {
  for (const correct of [true,false]) {
    const s = init(3);
    assert.equal(buy(s,0,"scanner"),false);
    assert.equal(answer(s,correct),true);
    assert.equal(answer(s,true),false);
    assert.equal(s.energy,correct ? 7 : 3);
  }
});

test("Будівництво та два покращення оплачуються лише між хвилями", () => {
  const s = init(6);
  answer(s,true);
  assert.ok(buy(s,0,"patch"));
  assert.equal(buy(s,1,"patch"),false);
  assert.equal(buy(s,0,"wall"),false);
  assert.ok(buy(s,0,"patch"));
  assert.equal(s.energy,0);
  s.energy = 4;
  assert.ok(buy(s,0,"patch"));
  assert.equal(s.slots[0].level,3);
  assert.equal(buy(s,0,"patch"),false);
  launch(s);
  s.energy = 20;
  assert.equal(buy(s,1,"scanner"),false);
});

test("Віруси проходять суміжними клітинками від входу до сервера", () => {
  road.forEach(([x,z],i) => {
    assert.ok(x>=0 && x<12 && z>=0 && z<8);
    assert.deepEqual(position(i),[x,z]);
    if (i) assert.equal(Math.abs(x-road[i-1][0])+Math.abs(z-road[i-1][1]),1);
  });
});

test("Без башт кожен пропущений вірус знімає одне очко, нуль завершує гру", () => {
  const s = init(3);
  answer(s,false);
  runWave(s);
  assert.equal(s.health,4);
  answer(s,false);
  runWave(s);
  assert.equal(s.phase,"lost");
  assert.equal(s.health,0);
  assert.equal(s.cleared,1);
});

for (const [grade,waves] of [[2,6],[4,6],[5,10],[9,10]]) {
  test(grade+" клас: оборона витримує "+waves+" хвиль", () => {
    const s = init(grade);
    const plan = ["scanner","wall","patch","scanner"];
    for (let wave=1; wave<=waves; wave++) {
      assert.equal(s.wave,wave);
      answer(s,true);
      plan.forEach((type,i) => { if (!s.slots[i]) buy(s,i,type); });
      plan.forEach((type,i) => buy(s,i,type));
      runWave(s);
      assert.ok(s.time>=30 && s.time<=40);
    }
    assert.equal(s.cleared,waves);
    assert.equal(s.phase,"won");
    assert.ok(s.health>0);
  });
}
