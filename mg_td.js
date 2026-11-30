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
  let game, TDD = null;
  function tdData() { if (TDD === null) { try { TDD = window.TD_SRC ? JSON.parse(window.TD_SRC) : false; } catch (e) { TDD = false; } } return TDD || null; }
  function tdGeo(id) {
    const D = tdData(); if (!D || !D.m || !D.m[id]) return null;
    const M = D.m[id], lv = W.tier >= 2 ? 0 : W.tier === 1 ? 1 : 2;
    return iqaDec((lv > 0 && M.lod && M.lod[String(lv)]) ? M.lod[String(lv)] : M);
  }
  function tdTex(name) {
    const D = tdData(); if (!D || !name) return null;
    D._t = D._t || {}; const small = W.tier <= 0 && D.texS && D.texS[name], key = name + (small ? "_s" : "");
    if (D._t[key]) return D._t[key];
    const url = small ? D.texS[name] : (D.tex && D.tex[name]); if (!url) return null;
    const t = new THREE.TextureLoader().load(url); t.encoding = THREE.sRGBEncoding; t.anisotropy = 4;
    return D._t[key] = t;
  }
  function tdMat() {
    const key = "td|" + (W.tier <= 0 ? "s" : "h");
    if (W.mats[key]) return W.mats[key];
    const m = M3("#FFFFFF", { name: key });
    const bc = tdTex("T_TD_BC"), em = tdTex("T_TD_E");
    if (bc) m.map = bc;
    if (em && m.emissive) { m.emissiveMap = em; m.emissive.setRGB(1, 1, 1); }
    return W.mats[key] = m;
  }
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
    /* Stylized floating island surround so decorative trees stand solidly on lush green ground */
    const islandCol = world.map === "winter" ? "#E4F5FF" : "#6BD458";
    const islRim = new THREE.Mesh(new THREE.BoxGeometry(22.4, .55, 16.4), M3(islandCol, { flat: true }));
    islRim.position.set(0, -.58, 0); islRim.receiveShadow = true; world.scene.add(islRim);
    const islCliff = new THREE.Mesh(new THREE.ConeGeometry(13.2, 6.2, 8).rotateX(Math.PI), M3(world.map === "winter" ? "#8FC3E4" : "#9E6B43", { flat: true }));
    islCliff.position.set(0, -3.9, 0); world.scene.add(islCliff);
    /* Stylized low-poly backdrop trees around the TD arena */
    if (typeof decorInst === "function") {
      const trIds = world.map === "winter" ? ["StylizedTree_PineSnow", "StylizedTree_PineSnowB"] : ["StylizedTree_Lush", "StylizedTree_LushB"];
      [[-9.5,-5.8],[-9.8,1.4],[-9.4,5.8],[9.5,-5.6],[9.8,5.6],[-4.2,-6.7],[3.6,-6.9],[-3.8,6.7],[4.4,6.6]].forEach(([tx,tz],i) => {
        decorInst(trIds[i % trIds.length], tx, -.32, tz, i * 1.4, .82 + (i % 3) * .12);
      });
      if (typeof decorFlush === "function") decorFlush();
    }
    const coreGeo = tdGeo("TD_ServerCore");
    if (coreGeo) {
      const core = new THREE.Mesh(coreGeo, tdMat());
      core.position.set(X(11), .12, Z(2)); core.castShadow = true; core.receiveShadow = true;
      world.scene.add(core);
      const gl = fxSprite(world.dotTex, "#5CE8FF", true, .55); gl.position.set(X(11), 1.8, Z(2)); gl.scale.setScalar(3.2); world.scene.add(gl);
    } else {
      const core = mesh(world.scene,new THREE.BoxGeometry(1,1.65,.9),"#26465B",X(11),.88,Z(2));
      for(let i=0;i<3;i++) mesh(core,new THREE.BoxGeometry(.72,.10,.04),"#7EE8C0",0,i*.34-.35,.47);
    }
    const padGeo = tdGeo("TD_Pad"), tmat = padGeo ? tdMat() : null;
    return pads.map(([x,z],i) => {
      const g = new THREE.Group();
      g.position.set(X(x),.12,Z(z));
      world.scene.add(g);
      if (padGeo) {
        const pm = new THREE.Mesh(padGeo, tmat); pm.receiveShadow = true; pm.castShadow = true; g.add(pm);
      } else mesh(g,new THREE.CylinderGeometry(.53,.64,.23,8),"#435A6D",0,.10,0);
      sprite3(letterTex(String(i+1),"#39546D"),X(x),2.15,Z(z),.66,.66);
      const beam = mesh(world.scene,new THREE.CylinderGeometry(.045,.045,1,6),"#62F2C6",0,0,0);
      beam.visible = false;
      return { g, turret: null, beam, flash: 0 };
    });
  }
  function upgradeVisual(slot) {
    const { type, level } = game.s.slots[slot], pad = game.visuals[slot];
    const D = tdData(), ids = D && D.meta && D.meta.towers && D.meta.towers[type];
    const geo = ids && tdGeo(ids[Math.min(level - 1, ids.length - 1)]);
    if (geo) {
      if (pad.turret) pad.g.remove(pad.turret);
      const m = new THREE.Mesh(geo, tdMat()); m.position.y = .18; m.castShadow = true; m.receiveShadow = true;
      pad.g.add(m); pad.turret = m;
      return;
    }
    if (level === 1) {
      const g0 = type === "wall" ? new THREE.BoxGeometry(.85,.64,.48) :
        type === "scanner" ? new THREE.ConeGeometry(.4,.73,6) : new THREE.OctahedronGeometry(.46);
      mesh(pad.g,g0,towers[type].color,0,.57,0);
    } else mesh(pad.g,new THREE.TorusGeometry(.41,.055,6,12),"#FFE89B",0,.30+level*.13,0).rotation.x = Math.PI/2;
  }
  function virus(kind) {
    const g = new THREE.Group(), D = tdData(), vd = D && D.meta && D.meta.viruses && D.meta.viruses[kind];
    const bGeo = vd && tdGeo(vd.id);
    if (bGeo) {
      const tmat = tdMat(), body = new THREE.Mesh(bGeo, tmat); body.castShadow = true; g.add(body);
      const parts = [];
      (vd.parts || []).forEach(p => {
        const pg = tdGeo(p.id); if (!pg) return;
        const pm = new THREE.Mesh(pg, tmat); pm.position.set(p.pos[0], p.pos[1], p.pos[2]); pm.castShadow = true;
        g.add(pm); parts.push({ m: pm, anim: p.anim });
      });
      g.userData = { hd: true, parts, ph: Math.random() * 6.28 };
      game.world.scene.add(g);
      return g;
    }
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
      const nx = X(enemy.pos[0]), nz = Z(enemy.pos[1]);
      if (unit.userData && unit.userData.hd) {
        const prev = unit.userData.prev;
        if (prev && (Math.abs(nx - prev[0]) + Math.abs(nz - prev[1])) > 1e-4) unit.rotation.y = Math.atan2(nx - prev[0], nz - prev[1]);
        unit.userData.prev = [nx, nz];
        unit.position.set(nx, .14, nz);
      } else unit.position.set(nx, .52, nz);
    }
    visuals.forEach(p => {
      p.flash -= dt;
      p.beam.visible = p.flash > 0;
    });
    for (const shot of s.shots) {
      const p = visuals[shot.slot], from = p.g.position.clone(), to = new THREE.Vector3(X(shot.pos[0]),.68,Z(shot.pos[1]));
      from.y += 1.15;
      if (p.turret) p.turret.rotation.y = Math.atan2(to.x - from.x, to.z - from.z);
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
  function anim(dt, now) {
    if (!game || game.world.paused) return;
    const t = now || performance.now() * .001;
    for (const unit of game.units) {
      if (!unit?.visible) continue;
      if (unit.userData && unit.userData.hd) {
        const ph = unit.userData.ph || 0;
        for (const p of unit.userData.parts) {
          if (p.anim === "wiggle") p.m.rotation.z = Math.sin(t * 14 + ph) * .18;
          else if (p.anim === "flapL") p.m.rotation.z = Math.sin(t * 10 + ph) * .45;
          else if (p.anim === "flapR") p.m.rotation.z = -Math.sin(t * 10 + ph) * .45;
          else if (p.anim === "spin") p.m.rotation.x += dt * 7;
          else if (p.anim === "orbit") p.m.rotation.y += dt * 2.4;
        }
      } else unit.rotation.y += dt * 1.6;
    }
  }
  window.MG_TD = { build, tick, anim, stats };
})();
