/* Мармурова траса «Склади алгоритм». Після завантаження модуля — MG_MARBLE.build(W). */
(function () {
  "use strict";

  function challenges(lessonList) {
    const result = [], seen = new Set();
    for (const lesson of lessonList) {
      for (const seq of lesson.o || []) {
        if (!Array.isArray(seq) || !seq.every(step => typeof step === "string" && step.trim())) continue;
        const hasPrompt = seq[0]?.startsWith("§");
        const steps = hasPrompt ? seq.slice(1) : seq.slice();
        if (steps.length < 4 || steps.length > 6 || new Set(steps).size !== steps.length) continue;
        const key = JSON.stringify(steps);
        if (seen.has(key)) continue;
        seen.add(key);
        result.push({ title: hasPrompt ? seq[0].slice(1) : lesson.t, steps });
      }
    }
    return result;
  }

  function shuffledOrder(count, shuffleFn) {
    const order = shuffleFn(Array.from({ length: count }, (_, i) => i));
    if (order.every((id, pos) => id === pos)) order.push(order.shift());
    return order;
  }

  function move(order, from, to) {
    if (![from, to].every(i => Number.isInteger(i) && i >= 0 && i < order.length)) return;
    order.splice(to, 0, order.splice(from, 1)[0]);
  }

  function connected(order) {
    const gap = order.findIndex((id, pos) => id !== pos);
    return gap === -1 ? order.length : gap;
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { challenges, shuffledOrder, move, connected };
    return;
  }

  const LENGTH = 1.65, DROP = .27, TOP = 2.65, RADIUS = .25;
  const colors = ["#39ABA3", "#FFBC60", "#658AD2", "#D990AB", "#8EBE7B", "#AD8EC8"];
  let game, MFD = null;
  function mData() { if (MFD === null) { try { MFD = window.GOLF_SRC ? JSON.parse(window.GOLF_SRC) : false; } catch (e) { MFD = false; } } return MFD || null; }
  function mGeo(id) {
    const D = mData(); if (!D || !D.m || !D.m[id]) return null;
    const M = D.m[id], lv = W.tier >= 2 ? 0 : W.tier === 1 ? 1 : 2;
    return iqaDec((lv > 0 && M.lod && M.lod[String(lv)]) ? M.lod[String(lv)] : M);
  }
  function mMat() {
    const key = "golf|" + (W.tier <= 0 ? "s" : "h");
    if (W.mats[key]) return W.mats[key];
    const D = mData(), m = M3("#FFFFFF", { name: key });
    const small = W.tier <= 0 && D && D.texS;
    const bcU = small ? D.texS.T_Golf_BC : (D && D.tex && D.tex.T_Golf_BC);
    const emU = small ? D.texS.T_Golf_E : (D && D.tex && D.tex.T_Golf_E);
    if (bcU) { const t = new THREE.TextureLoader().load(bcU); t.encoding = THREE.sRGBEncoding; m.map = t; }
    if (emU && m.emissive) { const t = new THREE.TextureLoader().load(emU); t.encoding = THREE.sRGBEncoding; m.emissiveMap = t; m.emissive.setRGB(1, 1, 1); }
    return W.mats[key] = m;
  }

  function part(parent, geo, color, x, y, z) {
    const m = new THREE.Mesh(geo, M3(color, null, "b"));
    m.position.set(x, y, z);
    parent.add(m);
    return m;
  }

  // Кожен наступний жолоб починається на висоті кінця попереднього.
  function segment(parent, id) {
    const g = new THREE.Group();
    parent.add(g);
    const floor = part(g, new THREE.BoxGeometry(LENGTH, .14, .92), "#EADDBC", 0, -.07, 0);
    floor.rotation.z = -Math.atan2(DROP, LENGTH);
    for (const z of [-.49, .49]) {
      const rail = part(g, new THREE.BoxGeometry(LENGTH, .23, .13), colors[id], 0, .07, z);
      rail.rotation.z = floor.rotation.z;
    }
    const height = TOP - (id + .5) * DROP;
    part(g, new THREE.BoxGeometry(.23, height, .42), "#516C79", 0, -height / 2, 0);
    return g;
  }

  function at(progress) {
    return (progress - game.order.length / 2) * LENGTH;
  }

  function placeBall(progress) {
    // Перед першим жолобом кулька стоїть на стартовій підставці.
    game.ball.position.set(at(progress), TOP - Math.max(0, progress) * DROP + RADIUS, 0);
    game.ball.rotation.z = -(progress + .5) * LENGTH / RADIUS;
  }

  function layout() {
    const n = game.order.length;
    game.parts.forEach((piece, id) => {
      const slot = game.order.indexOf(id);
      piece.visible = slot !== -1;
      piece.position.set(at(slot + .5), TOP - (id + .5) * DROP, 0);
    });
    game.start.position.set(at(-.28), TOP - .1, 0);
    game.cup.position.set(at(n + .18), TOP - n * DROP - .05, 0);
    placeBall(-.42);
  }

  function draw(message) {
    const { panel, task, order, chosen } = game;
    panel.querySelector("strong").textContent = task.title;
    panel.querySelector("small").textContent = "Траса " + (game.round + 1) + " з " + game.tasks.length;
    panel.querySelector("[role=status]").textContent = message;
    const list = panel.querySelector("ol");
    list.replaceChildren();
    order.forEach((id, pos) => {
      const item = document.createElement("li");
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.slot = pos;
      button.draggable = true;
      button.disabled = !!game.run;
      button.setAttribute("aria-pressed", String(chosen === pos));
      button.textContent = (pos + 1) + ". " + task.steps[id];
      button.style.cssText = "font:inherit;text-align:left;border-radius:8px;padding:5px 8px;width:100%;height:100%;border:0;border-left:6px solid " + colors[id];
      if (chosen === pos) button.style.background = "#ffe39a";
      item.style.cssText = "display:block;padding:0;background:none";
      item.append(button);
      list.append(item);
    });
    panel.querySelector("[data-launch]").disabled = !!game.run;
  }

  const instruction = "Перетягни крок на потрібне місце або натисни крок і місце.";
  function nextRound() {
    game.task = game.tasks[game.round];
    game.order = shuffledOrder(game.task.steps.length, shuffle);
    game.chosen = null;
    layout();
    draw(instruction);
  }

  function active() {
    return game && !game.run && !game.world.done && !game.world.paused;
  }
  function reorder(from, to) {
    move(game.order, from, to);
    game.chosen = null;
    layout();
    draw(instruction);
    game.panel.querySelector('[data-slot="' + to + '"]').focus({ preventScroll: true });
  }
  function makePanel(host) {
    const panel = document.createElement("section");
    panel.className = "w3q";
    panel.style.cssText = "top:auto;bottom:6px;z-index:3;pointer-events:auto;max-height:42%;overflow:auto";
    panel.innerHTML = '<small></small><strong style="display:block"></strong><div role="status"></div><ol style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(145px,100%),1fr));gap:4px;list-style:none;padding:0;margin:5px 0"></ol><button class="btn small" type="button" data-launch>Запустити кульку</button>';
    let dragged = null;
    panel.ondragstart = e => {
      const b = e.target.closest("[data-slot]");
      if (!active() || !b) return;
      dragged = Number(b.dataset.slot);
      e.dataTransfer.setData("text/plain", String(dragged));
      e.dataTransfer.effectAllowed = "move";
    };
    panel.ondragover = e => { if (dragged !== null && e.target.closest("[data-slot]")) e.preventDefault(); };
    panel.ondrop = e => {
      const target = e.target.closest("[data-slot]");
      if (!active() || dragged === null || !target) return;
      e.preventDefault();
      reorder(dragged, Number(target.dataset.slot));
      dragged = null;
    };
    panel.ondragend = () => { dragged = null; };
    panel.onkeydown = e => { if (e.key === "Enter" || e.key === " ") e.stopPropagation(); };
    panel.onclick = e => {
      if (!active()) return;
      if (e.target.closest("[data-launch]")) {
        game.world.started = true;
        game.chosen = null;
        game.attempts++;
        const prefix = connected(game.order);
        game.run = { progress: -.42, end: prefix === game.order.length ? prefix + .18 : prefix - .08, prefix };
        draw("Кулька рушила!");
        beep("pop");
        return;
      }
      const b = e.target.closest("[data-slot]");
      if (!b) return;
      const pos = Number(b.dataset.slot);
      if (game.chosen !== null) return reorder(game.chosen, pos);
      game.chosen = pos;
      draw("Тепер обери місце для цього кроку.");
      panel.querySelector('[data-slot="' + pos + '"]').focus({ preventScroll: true });
    };
    host.append(panel);
    return panel;
  }

  function build(world = W) {
    let tasks = challenges([...((window.MG_DATA_MARBLE || {})[world.k] || []), ...lessons(world.k)]);
    if (!tasks.length) tasks = challenges([{ t: "Порядок дій", o: ORD_FB }]);
    const track = new THREE.Group();
    world.scene.add(track);
    box3(0, -.25, 0, 16, .5, 8, "#4CB872");
    if (typeof decorInst === "function") {
      [[-7.2,-3.2],[7.2,-3.1],[-6.8,3.2],[6.9,3.1]].forEach(([tx,tz],i) => decorInst(i % 2 ? "StylizedTree_LushB" : "StylizedTree_Lush", tx, 0, tz, i * 1.5, .72));
      if (typeof decorFlush === "function") decorFlush();
    }
    const parts = Array.from({ length: 6 }, (_, id) => segment(track, id));
    const ball = new THREE.Group();
    track.add(ball);
    const bGeo = mGeo("Golf_BitBall"), sGeo = mGeo("Golf_MarbleStart"), cGeo = mGeo("Golf_MarbleCup"), gm = (bGeo || sGeo || cGeo) ? mMat() : null;
    if (bGeo) { const bm = new THREE.Mesh(bGeo, gm); bm.scale.setScalar(1.12); bm.castShadow = true; ball.add(bm); }
    else {
      part(ball, new THREE.SphereGeometry(RADIUS, 16, 12), "#57DDD2", 0, 0, 0);
      for (const x of [-.082, .082]) part(ball, new THREE.SphereGeometry(.033, 8, 6), "#182E42", x, .035, .226);
    }
    let start, cup;
    if (sGeo) { start = new THREE.Mesh(sGeo, gm); start.castShadow = true; track.add(start); }
    else start = part(track, new THREE.BoxGeometry(.56 * LENGTH, .2, 1.04), "#405E71", 0, 0, 0);
    if (cGeo) { cup = new THREE.Mesh(cGeo, gm); cup.castShadow = true; track.add(cup); }
    else {
      cup = part(track, new THREE.CylinderGeometry(.55, .39, .16, 20), "#EDB64F", 0, 0, 0);
      const rim = part(cup, new THREE.TorusGeometry(.46, .06, 8, 20), "#FFCF64", 0, .09, 0);
      rim.rotation.x = Math.PI / 2;
    }
    world.p.pos.set(0, 0, 1.6);
    world.cp = world.p.pos.clone();
    world.speed = world.jumpV = 0;
    world.yaw = Math.PI;
    world.pitch = .45;
    world.dist = Math.max(10, 12 * innerHeight / innerWidth);
    const panel = makePanel(document.getElementById("w3d"));
    for (const id of ["joy", "jumpb", "crb"]) {
      const control = document.getElementById(id);
      if (control) control.style.display = "none";
    }
    document.getElementById("w3help").textContent = instruction;
    game = { world, panel, parts, ball, start, cup, tasks: shuffle(tasks).slice(0, 3), round: 0, run: null, attempts: 0 };
    world.off.push(() => { panel.remove(); if (game?.world === world) game = null; });
    // Рушій фіксованого кроку передає mtick попередню Z-координату, а не dt.
    world.mtick = () => tick(1 / 60);
    world.manim = anim;
    world.mstats = stats;
    world.msub = () => "Траса " + (game.round + 1) + " з " + game.tasks.length;
    nextRound();
    hud3D();
  }

  function tick(dt) {
    const run = game?.run;
    if (!run || game.world.paused || game.world.done) return;
    run.progress += dt * 2;
    if (run.progress < run.end + .8) return;
    const world = game.world;
    game.run = null;
    if (run.prefix < game.order.length) {
      world.wrong++;
      beep("bad");
      draw("Розрив біля кроку " + (run.prefix + 1) + ". Перевір, яка дія має бути тут.");
    } else {
      world.right++;
      world.coinsN++;
      if (game.round + 1 === game.tasks.length) {
        game.panel.hidden = true;
        obbyFinish();
      } else {
        game.round++;
        nextRound();
        msg3D("Кулька у фінішній чаші! +1 монета", "ok");
      }
    }
    hud3D();
  }
  function anim() {
    if (game?.run) placeBall(Math.min(game.run.progress, game.run.end));
  }
  function stats() {
    return [["Траси", game.world.right + " з " + game.tasks.length, "#398467"], ["Запуски", game.attempts, "#B07A28"]];
  }

  window.MG_MARBLE = { build, tick, anim, stats };
})();
