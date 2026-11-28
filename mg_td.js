/* Захисти сервер 3D. Завантажити iqa_td_field.js та mg_td.js, потім MG_TD.build(W). */
(function () {
  "use strict";
  const route = [[0,2],[4,2],[4,5],[8,5],[8,2],[11,2]];
  const pads = [[3,3],[5,4],[7,4],[9,3]];
  const towers = {
    scanner: { name: "Сканер", cost: 3, range: 3.25, damage: 2.2, period: .65, color: "#3898C5" },
    wall: { name: "Фаєрвол", cost: 3, range: 2.65, damage: 1.9, period: .55, color: "#F28E46" },
    patch: { name: "Оновлення", cost: 4, range: 3.4, damage: 4, period: 1.4, color: "#9B78D3" }
  };
  const road = [route[0]];
  for (const [x,z] of route.slice(1)) {
    let [a,b] = road[road.length - 1];
    while (a !== x || b !== z) {
      a += Math.sign(x-a);
      b += Math.sign(z-b);
      road.push([a,b]);
    }
  }
  const end = road.length - 1;
  function position(s) {
    const i = Math.min(end - 1, Math.floor(s)), t = Math.min(s - i, 1);
    return [road[i][0] + t * (road[i+1][0] - road[i][0]), road[i][1] + t * (road[i+1][1] - road[i][1])];
  }
  function init(k) {
    return { phase: "question", wave: 1, waves: k <= 4 ? 6 : 10, health: 10, energy: 3,
      slots: pads.map(() => null), enemies: [], cleared: 0, kills: 0, shots: [] };
  }
  function answer(s, correct) {
    if (s.phase !== "question") return false;
    if (correct) s.energy += 4;
    s.phase = "build";
    return true;
  }
  function buy(s, slot, type) {
    const tower = s.slots[slot], def = towers[type];
    if (s.phase !== "build" || !pads[slot] || !def || (tower && (tower.type !== type || tower.level >= 3))) return false;
    const cost = tower ? tower.level + 2 : def.cost;
    if (s.energy < cost) return false;
    s.energy -= cost;
    if (tower) tower.level++;
    else s.slots[slot] = { type, level: 1, cooldown: 0 };
    return true;
  }
  function launch(s) {
    if (s.phase !== "build") return;
    s.phase = "wave";
    s.time = 0;
    s.spawned = 0;
    s.count = 5 + s.wave;
  }
  function distance(a,b) { return Math.hypot(a[0]-b[0], a[1]-b[1]); }
  function fire(s, tower, slot) {
    const def = towers[tower.type];
    let target = null;
    for (const enemy of s.enemies) {
      if (enemy.hp > 0 && distance(enemy.pos, pads[slot]) <= def.range && (!target || enemy.s > target.s)) target = enemy;
    }
    if (!target) return;
    const damage = def.damage * (1 + .72 * (tower.level - 1));
    target.hp -= damage;
    if (tower.type === "wall") target.slow = 1.4;
    if (tower.type === "patch") {
      for (const enemy of s.enemies) if (enemy !== target && distance(enemy.pos,target.pos) <= 1.65) enemy.hp -= damage;
    }
    tower.cooldown = def.period;
    s.shots.push({ slot, pos: target.pos });
  }
  function advance(s,dt) {
    s.shots.length = 0;
    if (s.phase !== "wave") return;
    s.time += dt;
    // Останній вірус виходить на 30-й секунді, потім до 9 секунд на шлях.
    if (s.spawned < s.count && s.time >= s.spawned * 30 / (s.count - 1)) {
      const kind = (s.wave + s.spawned) % 4;
      s.enemies.push({ id: s.spawned++, kind, hp: 4 + 1.3 * s.wave + kind, s: 0,
        speed: 2.4 + kind * .12, pos: road[0], slow: 0 });
    }
    s.slots.forEach((tower,i) => {
      if (!tower) return;
      tower.cooldown -= dt;
      if (tower.cooldown <= 0) fire(s,tower,i);
    });
    s.enemies = s.enemies.filter(enemy => {
      if (enemy.hp <= 0) { s.kills++; return false; }
      enemy.s += dt * enemy.speed * (enemy.slow > 0 ? .57 : 1);
      enemy.slow = Math.max(0,enemy.slow - dt);
      enemy.pos = position(enemy.s);
      if (enemy.s >= end) { s.health--; return false; }
      return true;
    });
    if (s.health <= 0) { s.health = 0; s.phase = "lost"; }
    else if (s.spawned === s.count && !s.enemies.length) {
      s.cleared++;
      if (s.wave === s.waves) s.phase = "won";
      else { s.wave++; s.phase = "question"; }
    }
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { init, answer, buy, launch, advance, position, road };
    return;
  }

  const CELL = 1.35;
  const X = x => (x - 5.5) * CELL, Z = z => (z - 3.5) * CELL;
  let game;
  function mesh(parent, geo, color, x, y, z) {
    const obj = new THREE.Mesh(geo,M3(color,null,"b"));
    obj.position.set(x,y,z);
    parent.add(obj);
    return obj;
  }
  function board(world) {
    const assets = window.TD_FIELD;
    const atlas = new THREE.TextureLoader().load(assets.atlas);
    atlas.encoding = THREE.sRGBEncoding;
    atlas.magFilter = THREE.NearestFilter;
    const mat = new THREE.MeshLambertMaterial({ map: atlas });
    const paths = new Set(road.map(p => p.join(",")));
    const cells = [[],[]];
    for (let z=0; z<8; z++) for (let x=0; x<12; x++) cells[Number(paths.has([x,z].join(",")))].push([x,z]);
    cells.forEach((list,i) => {
      const key = (world.map === "winter" ? "snow-" : "") + (i ? "tile-dirt" : "tile");
      const data = assets[key], geo = new THREE.BufferGeometry();
      geo.setAttribute("position",new THREE.Float32BufferAttribute(data.pos,3));
      geo.setAttribute("normal",new THREE.Float32BufferAttribute(data.norm,3));
      geo.setAttribute("uv",new THREE.Float32BufferAttribute(data.uv,2));
      const tiles = new THREE.InstancedMesh(geo,mat,list.length);
      const stamp = new THREE.Object3D();
      stamp.scale.setScalar(CELL);
      list.forEach(([x,z],j) => {
        stamp.position.set(X(x),-.20,Z(z));
        stamp.updateMatrix();
        tiles.setMatrixAt(j,stamp.matrix);
      });
      world.scene.add(tiles);
    });
    box3(0,-.33,0,12*CELL,.65,8*CELL,null);
    const core = mesh(world.scene,new THREE.BoxGeometry(1,1.65,.9),"#26465B",X(11),.88,Z(2));
    for(let i=0;i<3;i++) mesh(core,new THREE.BoxGeometry(.72,.10,.04),"#7EE8C0",0,i*.34-.35,.47);
    return pads.map(([x,z],i) => {
      const g = new THREE.Group();
      g.position.set(X(x),.12,Z(z));
      world.scene.add(g);
      mesh(g,new THREE.CylinderGeometry(.53,.64,.23,8),"#435A6D",0,.10,0);
      sprite3(letterTex(String(i+1),"#39546D"),X(x),1.65,Z(z),.66,.66);
      const beam = mesh(world.scene,new THREE.CylinderGeometry(.04,.04,1,6),"#FFDB76",0,0,0);
      beam.visible = false;
      return { g, beam, flash: 0 };
    });
  }
  function upgradeVisual(slot) {
    const { type, level } = game.s.slots[slot], pad = game.visuals[slot];
    if (level === 1) {
      const geo = type === "wall" ? new THREE.BoxGeometry(.85,.64,.48) :
        type === "scanner" ? new THREE.ConeGeometry(.4,.73,6) : new THREE.OctahedronGeometry(.46);
      mesh(pad.g,geo,towers[type].color,0,.57,0);
    } else mesh(pad.g,new THREE.TorusGeometry(.41,.055,6,12),"#FFE89B",0,.30+level*.13,0).rotation.x = Math.PI/2;
  }
  function virus(kind) {
    const g = new THREE.Group();
    const geo = [() => new THREE.IcosahedronGeometry(.36), () => new THREE.BoxGeometry(.74,.45,.24),
      () => new THREE.BoxGeometry(.54,.54,.54), () => new THREE.OctahedronGeometry(.46)][kind]();
    mesh(g,geo,["#82C951","#FFB75C","#D06766","#B488D7"][kind],0,0,0);
    for (const x of [-.14,.14]) mesh(g,new THREE.BoxGeometry(.10,.09,.09),"#253247",x,.04,kind === 1 ? .14 : .27);
    game.world.scene.add(g);
    return g;
  }
  function effects(dt) {
    const { s, visuals, units } = game;
    for (const unit of units) if (unit) unit.visible = false;
    const used = [0,0,0,0];
    for (const enemy of s.enemies) {
      const i = enemy.kind + 4 * used[enemy.kind]++;
      const unit = units[i] || (units[i] = virus(enemy.kind));
      unit.visible = true;
      unit.position.set(X(enemy.pos[0]),.52,Z(enemy.pos[1]));
    }
    visuals.forEach(p => {
      p.flash -= dt;
      p.beam.visible = p.flash > 0;
    });
    for (const shot of s.shots) {
      const p = visuals[shot.slot], from = p.g.position.clone(), to = new THREE.Vector3(X(shot.pos[0]),.52,Z(shot.pos[1]));
      from.y += .8;
      const dir = to.clone().sub(from);
      p.beam.position.copy(from).lerp(to,.5);
      p.beam.scale.y = dir.length();
      p.beam.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),dir.normalize());
      p.beam.visible = true;
      p.flash = .15;
    }
  }
  function stats() {
    const s = game.s;
    return [["Хвилі",s.cleared+" з "+s.waves,"#398467"],["Міцність сервера",s.health+" / 10","#287CA3"]];
  }
  function hud() {
    const s = game.s;
    return "Хвиля "+s.wave+" з "+s.waves+" · Сервер "+s.health+"/10 · Енергія "+s.energy;
  }
  function button(label, action, disabled = false) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "btn small";
    b.textContent = label;
    b.disabled = disabled;
    b.onclick = () => { if (!game.world.paused && !game.world.done) action(); };
    game.panel.append(b);
    return b;
  }
  function textLine(text) {
    const node = document.createElement("div");
    node.style.cssText = "flex-basis:100%";
    node.textContent = text;
    game.panel.append(node);
  }
  function question() {
    const q = itemSet(takeItem(null,true));
    game.world.qItem = q;
    game.panel.replaceChildren();
    textLine("Відповідай, щоб отримати 4 енергії для башт.");
    textLine(q.it.x[0]);
    q.labels.forEach((label,i) => button(label,() => {
      const correct = i === q.cor;
      if (!answer(game.s,correct)) return;
      game.world.started = true;
      if (correct) { game.world.right++; beep("ok"); }
      else { game.world.wrong++; missAdd(q); beep("bad"); }
      game.feedback = correct ? "Правильно! +4 енергії." : "Правильна відповідь — "+q.labels[q.cor]+". "+(whyOf(q.it.t,q.it.x,game.world.k) || "");
      game.world.qItem = null;
      stock();
      hud3D();
    }));
  }
  function stock() {
    const { s, slot, panel } = game;
    panel.replaceChildren();
    textLine(game.feedback + " Обери майданчик і башту.");
    pads.forEach((_,i) => {
      const t = s.slots[i];
      const b = button((i+1)+". "+(t ? towers[t.type].name+" "+t.level : "Вільно"),() => { game.slot = i; stock(); });
      b.setAttribute("aria-pressed", String(slot === i));
      if (slot === i) b.style.outline = "3px solid #FFCF57";
    });
    const tower = s.slots[slot];
    textLine("Майданчик "+(slot+1)+" · Енергія "+s.energy);
    function purchase(type) {
      if (!buy(s,slot,type)) return;
      upgradeVisual(slot);
      game.feedback = "Готово.";
      stock();
      hud3D();
    }
    if (tower) {
      const cost = tower.level+2;
      button(tower.level===3 ? "Найвищий рівень" : "Підсилити · "+cost,() => purchase(tower.type),tower.level>=3 || s.energy<cost);
    } else for (const [type,def] of Object.entries(towers)) {
      const b = button(def.name+" · "+def.cost,() => purchase(type),s.energy<def.cost);
      b.title = { scanner:"Швидкий промінь",wall:"Сповільнює вірус",patch:"Влучає також у сусідні віруси" }[type];
    }
    button("Почати хвилю",() => {
      launch(s);
      panel.hidden = true;
      hud3D();
    });
  }
  function build(world = W) {
    const visuals = board(world);
    world.bank = mgBank(world.k, "td");
    world.p.pos.set(0,0,1.9);
    world.cp = world.p.pos.clone();
    world.speed = world.jumpV = 0;
    world.pitch = .95;
    world.yaw = Math.PI;
    world.dist = Math.max(13,17 * innerHeight / innerWidth);
    const panel = document.createElement("section");
    panel.className = "w3q td-controls";
    panel.style.cssText = "top:auto;bottom:6px;max-height:39%;overflow:auto;pointer-events:auto;z-index:3";
    const style = document.createElement("style");
    style.textContent = ".td-controls:not([hidden]){display:flex;flex-wrap:wrap;gap:6px;align-items:center}";
    document.getElementById("w3d").append(style,panel);
    panel.onkeydown = e => { if (e.key==="Enter" || e.key===" ") e.stopPropagation(); };
    document.getElementById("w3help").textContent = "Відповідай, будуй башти за енергію та захищай шкільний сервер.";
    for (const id of ["joy","jumpb","crb"]) {
      const el = document.getElementById(id);
      if (el) el.style.display = "none";
    }
    game = { world, visuals, units: [], panel, s:init(world.k), slot:0 };
    world.off.push(() => { panel.remove(); style.remove(); if (game?.world === world) game = null; });
    world.mtick = () => tick(1/60);
    world.manim = anim;
    world.msub = hud;
    world.mstats = stats;
    question();
    hud3D();
  }
  function tick(dt) {
    if (!game || game.s.phase !== "wave" || game.world.paused || game.world.done) return;
    const { s, world } = game, health = s.health;
    advance(s,dt);
    effects(dt);
    if (health !== s.health) { beep("bad"); hud3D(); }
    if (s.phase === "wave") return;
    for (const pad of game.visuals) { pad.flash = 0; pad.beam.visible = false; }
    if (s.phase === "lost") return modeFail("Сервер потребує відновлення");
    world.coinsN++;
    if (s.phase === "won") return obbyFinish();
    game.panel.hidden = false;
    question();
    hud3D();
  }
  function anim(dt) {
    if (!game || game.world.paused) return;
    for (const unit of game.units) if (unit?.visible) unit.rotation.y += dt * 1.6;
  }
  window.MG_TD = { build, tick, anim, stats };
})();
