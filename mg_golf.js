/* Мінігольф «Запрограмуй удар». Інтеграція: MG_GOLF.build(W) у buildMode(). */
(function () {
  "use strict";
  // S — старт праворуч, O — лунка, # — стіна, ~ — вода.
  const courses = [
    { name: "Перший удар", hint: "М’яч дивиться праворуч. Порахуй клітинки до прапорця.",
      rows: ["S..O", "~~~~"] },
    { name: "За рогом", hint: "Зупинися перед стіною й поверни праворуч.",
      rows: ["S..#", "~~.#", "~~O#"] },
    { name: "Біля ставка", hint: "Дійди до стіни. Команда «Якщо стіна» повертає праворуч, коли шлях закритий.",
      rows: ["S...#", "~~~.#", "~~~.#", "~~~O#"] }
  ];
  const labels = {
    one: "Вперед 1", two: "Вперед 2", three: "Вперед 3", right: "Праворуч",
    left: "Ліворуч", repeat: "Повторити попередню", wall: "Якщо стіна → праворуч"
  };
  const headings = [[1, 0], [0, 1], [-1, 0], [0, -1]];
  const stride = { one: 1, two: 2, three: 3 };
  // Лунки з content/incoming (K-TEXT): f1…f6 — вперед N, b1…b6 — назад N (м’яч не розвертається),
  // rep2…rep9 — попередню команду виконати всього N разів («повторити N { … }»), dir 3 — старт обличчям на північ.
  for (let n = 1; n <= 6; n++) { stride["f" + n] = n; stride["b" + n] = -n; }
  for (let n = 1; n <= 6; n++) { labels["f" + n] = "Вперед " + n; labels["b" + n] = "Назад " + n; }
  for (let n = 2; n <= 4; n++) labels["rep" + n] = "Повторити ×" + n;
  function start(rows, dir = 0) {
    const y = rows.findIndex(row => row.includes("S"));
    return { x: rows[y].indexOf("S"), y, dir };
  }
  function simulate(rows, commands, startDir = 0) {
    let { x, y, dir } = start(rows, startDir);
    const path = [{ x, y, dir }];
    let previous;
    const run = cmd => {
      const [hx, hy] = headings[dir], back = stride[cmd] < 0, dx = back ? -hx : hx, dy = back ? -hy : hy;
      const ahead = () => rows[y + dy]?.[x + dx] || "#";
      if (cmd === "left" || cmd === "right" || cmd === "wall") {
        if (cmd !== "wall" || ahead() === "#") dir = (dir + (cmd === "left" ? 3 : 1)) % 4;
        path.push({ x, y, dir });
        return null;
      }
      for (let step = 0; step < Math.abs(stride[cmd]); step++) {
        const tile = ahead();
        if (tile === "#") return "wall";
        x += dx;
        y += dy;
        path.push({ x, y, dir });
        if (tile === "O" || tile === "~") return tile === "O" ? "goal" : "water";
      }
      return null;
    };
    for (const entry of commands) {
      const times = entry === "repeat" ? 1 : /^rep\d$/.test(entry) ? +entry.slice(3) - 1 : 1;
      const cmd = entry === "repeat" || /^rep\d$/.test(entry) ? previous : entry;
      if (!cmd) continue;
      previous = cmd;
      for (let i = 0; i < times; i++) { const result = run(cmd); if (result) return { path, result }; }
    }
    return { path, result: "short" };
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { courses, simulate, labels };
    return;
  }

  const CELL = 1.45, STEP = 0.36, LIMIT = 12;
  const LEGACY = ["one", "two", "three", "right", "left", "repeat", "wall"];
  let game, GFD = null;
  function gData() { if (GFD === null) { try { GFD = window.GOLF_SRC ? JSON.parse(window.GOLF_SRC) : false; } catch (e) { GFD = false; } } return GFD || null; }
  function gGeo(id) {
    const D = gData(); if (!D || !D.m || !D.m[id]) return null;
    const M = D.m[id], lv = W.tier >= 2 ? 0 : W.tier === 1 ? 1 : 2;
    return iqaDec((lv > 0 && M.lod && M.lod[String(lv)]) ? M.lod[String(lv)] : M);
  }
  function gTex(name) {
    const D = gData(); if (!D || !name) return null;
    D._t = D._t || {}; const small = W.tier <= 0 && D.texS && D.texS[name], key = name + (small ? "_s" : "");
    if (D._t[key]) return D._t[key];
    const url = small ? D.texS[name] : (D.tex && D.tex[name]); if (!url) return null;
    const t = new THREE.TextureLoader().load(url); t.encoding = THREE.sRGBEncoding; t.anisotropy = 4;
    return D._t[key] = t;
  }
  function gMat() {
    const key = "golf|" + (W.tier <= 0 ? "s" : "h");
    if (W.mats[key]) return W.mats[key];
    const m = M3("#FFFFFF", { name: key });
    const bc = gTex("T_Golf_BC"), em = gTex("T_Golf_E");
    if (bc) m.map = bc;
    if (em && m.emissive) { m.emissiveMap = em; m.emissive.setRGB(1, 1, 1); }
    return W.mats[key] = m;
  }
  // Кнопки лунки: старі пробні лунки — LEGACY; лунки K-TEXT — за їхнім списком команд (кроки до max(4, найбільший у розв’язку)).
  function buttonsFor(hole) {
    if (!hole.cmds) return LEGACY;
    const most = p => Math.max(0, ...(hole.best || []).filter(c => c[0] === p && /^[fb]\d$/.test(c)).map(c => +c[1]));
    const out = [], c = hole.cmds;
    if (c.includes("fwd1")) out.push("f1"); else for (let n = 1; n <= Math.max(4, most("f")); n++) out.push("f" + n);
    if (c.includes("back")) for (let n = 1; n <= Math.max(2, most("b")); n++) out.push("b" + n);
    out.push("left"); if (c.includes("right")) out.push("right"); if (c.includes("wall")) out.push("wall");
    if (c.includes("rep")) out.push("rep2", "rep3", "rep4");
    return out;
  }
  const hole = () => game.list[game.index];
  function xyz(hole, x, y) {
    return [(x - (hole.rows[0].length - 1) / 2) * CELL, (y - (hole.rows.length - 1) / 2) * CELL];
  }
  function mesh(group, geometry, color, x, y, z) {
    const object = new THREE.Mesh(geometry, M3(color, null, "b"));
    object.position.set(x, y, z);
    group.add(object);
    return object;
  }
  function makeCourse(hole, hi) {
    const group = new THREE.Group();
    const wallGeo = gGeo("Golf_Wall"), cupGeo = gGeo("Golf_HoleCup");
    const flagGeo = gGeo("Golf_Flag_" + ((hi % 3) + 1)), gm = (wallGeo || cupGeo || flagGeo) ? gMat() : null;
    for (const [row, line] of hole.rows.entries()) {
      for (const [col, tile] of Array.from(line).entries()) {
        const [x, z] = xyz(hole, col, row);
        const color = tile === "~" ? "#22B8CF" : (row + col) % 2 ? "#47C965" : "#5CE073";
        mesh(group, new THREE.BoxGeometry(CELL - .02, .18, CELL - .02), color, x, .09, z);
        if (tile === "#") {
          if (wallGeo) { const wm = new THREE.Mesh(wallGeo, gm); wm.position.set(x, .18, z); wm.castShadow = true; wm.receiveShadow = true; group.add(wm); }
          else mesh(group, new THREE.BoxGeometry(CELL, .65, CELL), "#B28D6D", x, .505, z);
        }
        if (tile === "O") {
          if (cupGeo) { const cm = new THREE.Mesh(cupGeo, gm); cm.position.set(x, .18, z); group.add(cm); }
          else mesh(group, new THREE.CylinderGeometry(.36, .36, .02, 20), "#234435", x, .19, z);
          if (flagGeo) { const fm = new THREE.Mesh(flagGeo, gm); fm.position.set(x + .32, .18, z); fm.castShadow = true; fm.userData.flag = true; group.add(fm); }
          else {
            mesh(group, new THREE.CylinderGeometry(.036, .036, 1.2, 8), "#FFF3CE", x + .32, .79, z);
            mesh(group, new THREE.BoxGeometry(.50, .29, .04), "#ED644D", x + .55, 1.23, z);
          }
        }
      }
    }
    return group;
  }
  function place(point) {
    const [x, z] = xyz(hole(), point.x, point.y);
    game.marker.position.set(x, .40, z);
    game.marker.rotation.y = -point.dir * Math.PI / 2;
  }
  function stats() {
    return [["Лунки", game.world.right + " з " + game.list.length, "#29754D"],
      ["Удари", game.shots, "#98671A"]];
  }
  function updatePanel() {
    const { panel, program, index, shot } = game;
    panel.querySelector("small").textContent = "Лунка " + (index + 1) + " з " + game.list.length + " · " + hole().name;
    panel.querySelector("[data-note]").textContent = game.note;
    panel.querySelector("output").textContent = program.map(cmd => labels[cmd]).join(" · ") || "Додай команди для удару.";
    const allowed = new Set(buttonsFor(hole()));
    for (const button of panel.querySelectorAll("button")) {
      const id = button.value;
      button.hidden = id in labels && !allowed.has(id);
      button.disabled = !!shot || (id === "undo" || id === "hit" || id === "repeat" || /^rep\d$/.test(id)) && !program.length ||
        id in labels && program.length >= LIMIT;
    }
  }
  function loadHole() {
    game.groups.forEach((group, i) => { group.visible = i === game.index; });
    game.program = [];
    game.note = hole().hint;
    place(start(hole().rows, hole().dir));
    updatePanel();
  }
  function input(event) {
    const button = event.target.closest("button");
    if (!button || button.disabled || game.shot || game.world.done || game.world.paused) return;
    const id = button.value;
    if (id === "hit") {
      game.world.started = true;
      game.shots++;
      game.shot = simulate(hole().rows, game.program, hole().dir);
      game.elapsed = 0;
      game.note = "Стеж за м’ячем!";
      place(game.shot.path[0]);
      beep("pop");
    } else if (id === "undo") game.program.pop();
    else if (id in labels && game.program.length < LIMIT) game.program.push(id);
    updatePanel();
  }
  function build(world = W) {
    const own = window.MG_DATA_GOLF && MG_DATA_GOLF[world.k];
    const list = own && own.length ? own.filter(h => !h.extra) : courses;
    const groups = list.map(makeCourse);
    world.scene.add(...groups);
    box3(0, -.26, 0, 14, .5, 12, "#42A858");
    /* Scenic spinning HD Windmill + stylized low-poly trees around the minigolf island */
    let blades = null;
    const wmGeo = gGeo("Golf_Windmill"), blGeo = gGeo("Golf_Windmill_Blades");
    if (wmGeo) {
      const gm = gMat(), wm = new THREE.Mesh(wmGeo, gm);
      wm.position.set(-5.2, 0, -4.4); wm.rotation.y = .45; wm.castShadow = true; wm.receiveShadow = true;
      if (blGeo) { blades = new THREE.Mesh(blGeo, gm); blades.position.set(0, 1.50, .66); blades.castShadow = true; wm.add(blades); }
      world.scene.add(wm);
    }
    if (typeof decorInst === "function") {
      const trIds = world.map === "winter" ? ["StylizedTree_PineSnow", "StylizedTree_PineSnowB"] : ["StylizedTree_Lush", "StylizedTree_LushB"];
      [[5.6,-4.6],[6.0,3.8],[-5.8,3.6],[0.4,-5.4]].forEach(([tx,tz],i) => decorInst(trIds[i % trIds.length], tx, 0, tz, i * 1.7, .75));
      if (typeof decorFlush === "function") decorFlush();
    }
    const marker = new THREE.Group(), ballGeo = gGeo("Golf_BitBall"), arrGeo = gGeo("Golf_AimArrow");
    let ballMesh = null;
    if (ballGeo) {
      ballMesh = new THREE.Mesh(ballGeo, gMat()); ballMesh.castShadow = true; marker.add(ballMesh);
    } else mesh(marker, new THREE.SphereGeometry(.21, 18, 12), "#FFF9DF", 0, 0, 0);
    if (arrGeo) {
      const arrow = new THREE.Mesh(arrGeo, gMat()); arrow.position.set(.44, -.12, 0); arrow.rotation.y = Math.PI / 2; marker.add(arrow);
    } else {
      const arrow = mesh(marker, new THREE.ConeGeometry(.13, .32, 4), "#F08A2C", .35, 0, 0);
      arrow.rotation.z = -Math.PI / 2;
    }
    world.scene.add(marker);
    world.speed = world.jumpV = 0;
    world.p.pos.set(0, 0, 3.65);
    world.cp = world.p.pos.clone();
    world.yaw = Math.PI;
    world.pitch = 1.05;
    world.dist = Math.max(10, 8 * innerHeight / innerWidth);
    const panel = document.createElement("section");
    panel.className = "w3q";
    panel.style.cssText = "top:auto;bottom:8px;max-height:39%;overflow:auto;pointer-events:auto;z-index:3";
    panel.innerHTML = '<small></small><div data-note aria-live="polite"></div><output style="display:block;margin:4px 0;color:#ffe399"></output><div style="display:flex;gap:4px;flex-wrap:wrap"></div>';
    const controls = panel.lastElementChild;
    for (const [id, label] of Object.entries({ ...labels, undo: "Скасувати команду", hit: "Удар" })) {
      const button = document.createElement("button");
      button.type = "button";
      button.value = id;
      button.textContent = label;
      button.style.cssText = "border-radius:10px;padding:6px 11px;font:inherit;font-weight:800;cursor:pointer;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.1);color:#fff";
      if (id === "hit") button.style.cssText = "border-radius:10px;padding:6px 14px;font:inherit;font-weight:900;cursor:pointer;border:0;background:linear-gradient(180deg,#3BE892,#1FC772);color:#052615";
      controls.append(button);
    }
    const host = document.getElementById("w3d");
    host.append(panel);
    for (const id of ["joy", "crb", "jumpb"]) {
      const control = document.getElementById(id);
      if (control) control.style.display = "none";
    }
    document.getElementById("w3help").textContent = "Склади програму, натисни «Удар» і перевір шлях м’яча.";
    panel.onkeydown = e => { if (e.key === "Enter" || e.key === " ") e.stopPropagation(); };
    panel.onclick = input;
    game = { world, list, groups, panel, marker, ballMesh, blades, index: 0, shots: 0, shot: null };
    world.off.push(() => { panel.remove(); if (game?.world === world) game = null; });
    world.mtick = () => tick(1 / 60); // obbyTick передає попередню координату Z.
    world.manim = anim;
    world.mstats = stats;
    world.msub = () => "Лунка " + (game.index + 1) + " з " + game.list.length + " · ударів " + game.shots;
    loadHole();
  }
  function anim(dt, now) {
    if (!game) return;
    if (game.blades) game.blades.rotation.z -= (dt || 1 / 60) * 1.4;
    if (!game.shot) return;
    const { path } = game.shot;
    const t = Math.min(game.elapsed / STEP, path.length - 1);
    const i = Math.floor(t), a = path[i], b = path[Math.min(i + 1, path.length - 1)];
    place({ x: a.x + (b.x - a.x) * (t - i), y: a.y + (b.y - a.y) * (t - i), dir: a.dir });
    if (game.ballMesh) game.ballMesh.rotation.z -= (dt || 1 / 60) * 8;
  }
  function tick(dt) {
    if (!game?.shot || game.world.paused || game.world.done) return;
    game.elapsed += dt;
    if (game.elapsed < STEP * game.shot.path.length) return;
    const { result, path } = game.shot;
    place(path[path.length - 1]);
    game.shot = null;
    const world = game.world;
    if (result === "goal") {
      world.right++;
      world.coinsN++;
      beep("ok");
      if (game.index + 1 === game.list.length) {
        game.panel.hidden = true;
        obbyFinish();
      } else {
        game.index++;
        loadHole();
        msg3D("У лунці! +1 монета", "ok");
      }
    } else {
      world.wrong++;
      beep("bad");
      game.note = ({ wall: "Попереду стіна.", water: "М’яч у воді.", short: "Команди закінчилися до лунки." })[result] +
        " Виправ програму. Наступний удар — зі старту.";
      updatePanel();
    }
    hud3D();
  }
  window.MG_GOLF = { build, tick, anim, stats };
})();
