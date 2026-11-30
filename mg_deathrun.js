/* ІнфоКвест HD · «Смертельна доріжка» — пробний модуль паркуру з пастками й розвилкою (docs/plan-deathrun.md).
   Самодостатній: потребує лише THREE, пакет iqa_deathrun.js (window.DEATHRUN_SRC) і дані mg_deathrun_data.js (window.MG_DATA_DEATHRUN).
   У грі — режим мапи «deathrun» (buildDeath/deathTick в index.html); стенд — assets/library/deathrun/demo.html. Реєструється як window.MG_DEATHRUN.
   Усередині: декодер моделей формату IQA, спільний «двигун» пасток за motion.type, колізії з коробок _COL,
   гравець із фізикою гри (швидкість 6,2 м/с, стрибок 10,2, тяжіння 20), чекпойнти й одна пробна траса з розвилкою.
   Спрощення стенда: гравець стоїть лише на верхах платформ (стін і стовпів не відчуває); зони ураження — це габарити
   рухомої частини, а не форми з поля hit; хитка плита нахиляється, але колізія в неї пласка. */
(function () {
  const TOP = 0.6, PR = 0.38, tau = Math.PI * 2;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  /* ---- декодер: квантовані позиції int16, нормалі int8, uv float32, індекси uint16/uint32 ---- */
  function bytes(b64) { const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u.buffer; }
  function geo(THREE, A) {
    const q = new Int16Array(bytes(A.pos)), n8 = new Int8Array(bytes(A.nrm)), B = A.box, n = A.verts;
    const pos = new Float32Array(n * 3), nrm = new Float32Array(n * 3);
    for (let i = 0; i < n * 3; i++) { const k = i % 3; pos[i] = B[k] + (q[i] + 32767) / 65534 * (B[k + 3] - B[k]); nrm[i] = n8[i] / 127; }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("normal", new THREE.BufferAttribute(nrm, 3));
    g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(bytes(A.uv)), 2));
    g.setIndex(new THREE.BufferAttribute(A.i32 ? new Uint32Array(bytes(A.idx)) : new Uint16Array(bytes(A.idx)), 1));
    g.computeBoundingBox();
    return g;
  }

  function create(THREE, scene, opts) {
    opts = opts || {};
    const SRC = typeof window.DEATHRUN_SRC === "string" ? JSON.parse(window.DEATHRUN_SRC) : window.DEATHRUN_SRC;
    const DATA = window.MG_DATA_DEATHRUN, tier = DATA.tiers[opts.tier || "normal"], K = tier.speedK, lod = opts.lod || 0;
    const OB = {}; DATA.obstacles.forEach(o => { OB[o.id] = o; });
    const texs = {}, tex = name => { if (!texs[name]) { const t = new THREE.TextureLoader().load(SRC.tex[name]); t.encoding = THREE.sRGBEncoding; t.anisotropy = 4; texs[name] = t; } return texs[name]; };
    let mat = null;
    const geos = {};
    function model(id) {                                     /* меш моделі з пакета; рівень деталізації lod */
      const A = SRC.m[id]; if (!A) throw new Error("немає моделі " + id);
      const key = id + lod;
      if (!geos[key]) geos[key] = geo(THREE, lod && A.lod && A.lod[lod] ? A.lod[lod] : A);
      if (!mat) { const q = A.mats[0]; mat = new THREE.MeshLambertMaterial({ map: tex(q.map) }); if (q.emis) { mat.emissiveMap = tex(q.emis); mat.emissive = new THREE.Color(0xffffff); mat.emissiveIntensity = q.emisK || 1; } }
      const m = new THREE.Mesh(geos[key], mat); m.castShadow = true; m.receiveShadow = true; return m;
    }

    const root = new THREE.Group(); scene.add(root);
    const solids = [], traps = [], coins = [], balls = [];
    const G = { root, solids, traps, coins, time: 0, deaths: 0, coinsN: 0, stars: 0, finished: false, cp: new THREE.Vector3(0, TOP, -12), cpN: 0, msg: "" };

    /* ---- розстановка: платформа з коробками _COL; ry — лише кратні 90° ---- */
    function place(id, x, z, o) {
      o = o || {}; const y = o.y || 0, ry = o.ry || 0, g = new THREE.Group();
      g.position.set(x, y, z); g.rotation.y = ry; g.add(model(id)); root.add(g);
      cols(id, x, y, z, ry, o.solid);
      return g;
    }
    function cols(id, x, y, z, ry, extra) {                  /* коробки _COL моделі -> верхи, на яких можна стояти */
      const s = Math.abs(Math.sin(ry)) > 0.7, c = Math.cos(ry), sn = Math.sin(ry), out = [];
      (SRC.m[id].col || []).forEach(b => {
        const cx = b[0] * c + b[2] * sn, cz = -b[0] * sn + b[2] * c, w = s ? b[5] : b[3], d = s ? b[3] : b[5];
        const q = Object.assign({ x0: x + cx - w / 2, x1: x + cx + w / 2, z0: z + cz - d / 2, z1: z + cz + d / 2, top: y + b[1] + b[4] / 2, on: true }, extra || {});
        solids.push(q); out.push(q);
      });
      return out;
    }
    function solid(x, z, w, d, top, extra) { const s = Object.assign({ x0: x - w / 2, x1: x + w / 2, z0: z - d / 2, z1: z + d / 2, top, on: true }, extra || {}); solids.push(s); return s; }

    /* ---- пастка: нерухома основа + рухомі частини з даних ---- */
    function trap(id, x, z, o) {
      o = o || {}; const def = OB[id], y = o.y != null ? o.y : def.on === "top" ? TOP : 0, g = new THREE.Group();
      g.position.set(x, y, z); g.rotation.y = o.ry || 0; root.add(g);
      if (def.base && !o.noBase) g.add(model(def.base));
      const T = { id, def, g, parts: [], phase: o.phase || 0, state: {}, opts: o };
      if (def.base && !o.noBase) { const q = cols(def.base, x, y, z, o.ry || 0, { trap: T }); if (q.length) T.floor = q[0]; }
      (def.parts || []).forEach((p, i) => {
        const h = new THREE.Group(); h.position.set(p.mount[0], p.mount[1], p.mount[2]); if (p.rotY) h.rotation.y = p.rotY * Math.PI / 180;
        const m = model(o.alt && p.alt ? p.alt : p.model), mv = new THREE.Group(); mv.add(m); h.add(mv); g.add(h);
        const mo = o.motion ? [].concat(o.motion) : [].concat(p.motion);
        T.parts.push({ mesh: m, mv, motions: mo, deadly: true, i });
      });
      traps.push(T); return T;
    }

    /* ---- цикл «чекай → попередь → вперед → тримай → назад»: повертає [положення 0..1, чи небезпечно, чи попереджає] ---- */
    function cycle(m, t, ph) {
      const tel = m.telegraph || 0, up = m.up != null ? m.up : m.fall, hold = m.hold != null ? m.hold : m.rest, down = m.down != null ? m.down : m.rise, wait = m.wait || 0;
      const total = (wait + tel + up + hold + down) / K; let u = ((t + ph * total) % total) * K;
      if (u < wait) return [0, false, false]; u -= wait;
      if (u < tel) return [0, false, true]; u -= tel;
      if (u < up) return [u / up, true, false]; u -= up;
      if (u < hold) return [1, true, false]; u -= hold;
      return [1 - u / down, false, false];
    }
    const AX = { X: "x", Y: "y", Z: "z" };

    function animate(T, t, dt, P) {
      const ph = T.phase;
      T.parts.forEach(pt => {
        pt.deadly = true; pt.mv.position.set(0, 0, 0); pt.mv.rotation.set(0, 0, 0); pt.mv.scale.set(1, 1, 1); pt.mesh.visible = true;
        pt.motions.forEach(m => {
          const a = AX[m.axis] || "y", per = (m.period || 1) / K;
          if (m.type === "spin") pt.mv.rotation[a] = tau * (t / per + ph) * (T.opts.dir || 1);
          else if (m.type === "swing") pt.mv.rotation[a] = m.amplitude * Math.PI / 180 * Math.sin(tau * (t / per + ph));
          else if (m.type === "slide") { const f = ((t / per + ph) % 1 + 1) % 1, e = m.ease === "linear" ? f : .5 - .5 * Math.cos(tau * f); pt.mv.position[a] = m.from + (m.to - m.from) * e; }
          else if (m.type === "extend" || m.type === "drop") {
            const from = m.type === "drop" ? 0 : m.from, to = m.type === "drop" ? -m.height : m.to, c = cycle(m, t, ph);
            let v = from + (to - from) * c[0];
            if (c[2]) v += (m.peek ? Math.sign(to - from) * m.peek : 0) + (m.shake ? Math.sin(t * 60) * m.shake : 0);
            pt.mv.position[a] = v; pt.deadly = c[1];
            if (m.type === "drop" && T.shadow) T.shadow.visible = c[2] || c[1];
          }
          else if (m.type === "blink") { const tot = (m.on + m.off) / K, u = ((t + ph * tot) % tot) * K, on = u >= m.off, tel = !on && u > m.off - (m.telegraph || 0); pt.mesh.visible = on || (tel && Math.sin(t * 40) > 0); pt.deadly = on; }
          else if (m.type === "pulse") { const tot = (m.on + m.off) / K, u = ((t + ph * tot) % tot) * K, on = u >= m.off, tel = !on && u > m.off - (m.telegraph || 0); const s = on ? 1 : tel ? m.telegraphScale || .15 : 0.001; pt.mv.scale.set(on ? 1 : .6, s, on ? 1 : .6); pt.deadly = on; pt.mesh.visible = s > .01; }
          else if (m.type === "hinge") {                     /* люк: відчиняється за delay після кроку */
            const st = T.state; let k = 0;
            if (st.t0 != null) { const u = t - st.t0; k = u < m.delay ? 0 : u < m.delay + m.open ? (u - m.delay) / m.open : u < m.delay + m.open + m.stay ? 1 : u < m.delay + m.open + m.stay + m.close ? 1 - (u - m.delay - m.open - m.stay) / m.close : (st.t0 = null, 0); }
            pt.mv.rotation[a] = m.angle * Math.PI / 180 * k; pt.deadly = false; if (T.floor) T.floor.on = k < .2;
          }
          else if (m.type === "tilt") {                      /* хитка плита: нахиляється в бік гравця, що стоїть на ній */
            const st = T.state, on = P.ground === T.floor, tx = on ? clamp((P.pos.z - T.g.position.z) / 1.5, -1, 1) : 0, tz = on ? clamp(-(P.pos.x - T.g.position.x) / 2, -1, 1) : 0, mx = m.maxAngle * Math.PI / 180;
            st.rx = (st.rx || 0) + (tx * mx - (st.rx || 0)) * Math.min(1, dt * m.spring); st.rz = (st.rz || 0) + (tz * mx - (st.rz || 0)) * Math.min(1, dt * m.spring);
            pt.mv.rotation.x = st.rx; pt.mv.rotation.z = st.rz; pt.deadly = false;
            if (on) { P.vel.z += Math.sin(st.rx) * 14 * dt; P.vel.x -= Math.sin(st.rz) * 14 * dt; }
          }
          else if (m.type === "projectile") { pt.mesh.visible = false; pt.deadly = false; }
        });
      });
      const dm = T.def.motion;                                /* пастки без рухомих частин */
      if (dm && dm.type === "crumble") {
        const st = T.state, s = T.floor;
        if (st.t0 != null) { const u = t - st.t0; if (u < dm.delay) T.g.position.x = T.x0 + Math.sin(t * 70) * dm.shake; else if (u < dm.delay + dm.respawn) { T.g.position.x = T.x0; T.g.position.y = -(u - dm.delay) * dm.fall; s.on = false; } else { T.g.position.y = 0; s.on = true; st.t0 = null; } }
      }
    }

    /* ---- ядра гармати ---- */
    function shoot(T, t) {
      const m = T.parts[0].motions[0], n = Math.floor((t + T.phase * m.interval / K) / (m.interval / K));
      if (T.state.n === n) return; T.state.n = n;
      const b = model(T.def.parts[0].model), p = new THREE.Vector3(m && 0, 0, 0); T.parts[0].mv.parent.getWorldPosition(p);
      const dir = new THREE.Vector3(m.dir[0], m.dir[1], m.dir[2]).applyQuaternion(T.g.quaternion);
      b.position.copy(p); root.add(b); balls.push({ m: b, v: dir.multiplyScalar(m.speed * K), life: m.life, T });
    }

    /* ---- гравець ---- */
    const P = { pos: new THREE.Vector3(), vel: new THREE.Vector3(), ground: null, input: { x: 0, z: 0, jump: false }, speed: opts.speed || 6.2, jumpV: 10.2, grav: 20, dead: 0, yaw: 0 };
    G.player = P;
    const body = new THREE.Group();
    { const mb = new THREE.MeshLambertMaterial({ color: 0x3f5ea8 }), mh = new THREE.MeshLambertMaterial({ color: 0x6f8fe0 });
      const b = new THREE.Mesh(new THREE.BoxGeometry(.6, .8, .5), mb); b.position.y = .6; const h = new THREE.Mesh(new THREE.BoxGeometry(.8, .6, .6), mh); h.position.y = 1.3;
      const e = new THREE.Mesh(new THREE.BoxGeometry(.5, .2, .05), new THREE.MeshBasicMaterial({ color: 0x66f0ff })); e.position.set(0, 1.32, .31); body.add(b, h, e); body.traverse(o => { o.castShadow = true; }); root.add(body); }
    G.body = body;
    function respawn(kill) { if (kill) G.deaths++; P.pos.copy(G.cp); P.vel.set(0, 0, 0); P.ground = null; G.t0 = G.time; traps.forEach(T => { T.state = {}; if (T.floor) T.floor.on = true; if (T.x0 != null) { T.g.position.x = T.x0; T.g.position.y = 0; } }); balls.forEach(b => root.remove(b.m)); balls.length = 0; }

    const tmp = new THREE.Vector3(), inv = new THREE.Matrix4(), box = new THREE.Box3();
    function touches(mesh) {                                  /* гравець (дві кулі) проти габаритів меша в його власних осях */
      inv.copy(mesh.matrixWorld).invert();
      for (const h of [.42, 1.1]) { tmp.set(P.pos.x, P.pos.y + h, P.pos.z).applyMatrix4(inv); if (mesh.geometry.boundingBox.distanceToPoint(tmp) < PR) return true; }
      return false;
    }
    function hurt(T, from) {
      const e = T.def.effect;
      if (e === "kill") { G.msg = T.def.title; respawn(true); }
      else if (e === "push") { tmp.set(P.pos.x - from.x, 0, P.pos.z - from.z); if (tmp.lengthSq() < .01) tmp.set(1, 0, 0); tmp.normalize().multiplyScalar(T.def.pushSpeed); P.vel.x = tmp.x; P.vel.z = tmp.z; P.vel.y = 5; P.ground = null; P.stun = .35; }
    }

    function step(dt) {
      if (G.finished) return;
      G.time += dt; const t = G.time - (G.t0 || 0);
      traps.forEach(T => animate(T, t, dt, P));
      root.updateMatrixWorld(true);
      if (G.freeze) return;                                   /* для перевірок: пастки рухаються, гравець стоїть */
      /* рух */
      const I = P.input, acc = P.stun > 0 ? 0 : 1; P.stun = Math.max(0, (P.stun || 0) - dt);
      let ix = I.x, iz = I.z; const il = Math.hypot(ix, iz); if (il > 1) { ix /= il; iz /= il; }
      const wantX = ix * P.speed, wantZ = iz * P.speed, k = Math.min(1, dt * (P.ground ? 14 : 8)) * acc;
      P.vel.x += (wantX + (P.carry ? P.carry.x : 0) - P.vel.x) * k; P.vel.z += (wantZ + (P.carry ? P.carry.z : 0) - P.vel.z) * k;
      if (il > .1) P.yaw = Math.atan2(ix, iz);
      if (I.jump && P.ground) { P.vel.y = P.jumpV; P.ground = null; }
      P.vel.y -= P.grav * dt;
      const y0 = P.pos.y; P.pos.addScaledVector(P.vel, dt);
      /* земля: приземлення на верх коробки */
      P.ground = null; P.carry = null;
      for (const s of solids) {
        if (!s.on || P.pos.x < s.x0 - .2 || P.pos.x > s.x1 + .2 || P.pos.z < s.z0 - .2 || P.pos.z > s.z1 + .2) continue;
        if (P.vel.y <= 0 && y0 >= s.top - .25 && P.pos.y <= s.top) { P.pos.y = s.top; P.vel.y = 0; P.ground = s; break; }
      }
      const s = P.ground;
      if (s) {
        if (s.launch) { P.vel.y = s.launch; P.ground = null; }
        if (s.carry) P.carry = s.carry;
        if (s.kill) { G.msg = "Лава"; respawn(true); return; }
        if (s.trap && s.trap.state.t0 == null && /crumble|hinge/.test(((s.trap.def.motion || (s.trap.parts[0] && s.trap.parts[0].motions[0])) || {}).type || "")) s.trap.state.t0 = t;
        if (s.cp && s.cp > G.cpN) { G.cpN = s.cp; G.cp.set((s.x0 + s.x1) / 2, s.top, (s.z0 + s.z1) / 2); G.msg = "Чекпойнт"; if (s.flag) s.flag.up = true; }
        if (s.finish) { G.finished = true; G.msg = "Фініш!"; }
      }
      if (P.pos.y < -8) { G.msg = "Падіння"; respawn(true); return; }
      /* пастки */
      for (const T of traps) {
        if (T.def.effect === "wind") { const z = T.def.zone.size, d = tmp.set(P.pos.x, P.pos.y, P.pos.z).sub(T.g.position).applyAxisAngle(new THREE.Vector3(0, 1, 0), -T.g.rotation.y); if (d.x > 0 && d.x < z[0] && Math.abs(d.z) < z[2] / 2 && d.y < z[1] + .6) { const f = new THREE.Vector3(T.def.force, 0, 0).applyAxisAngle(new THREE.Vector3(0, 1, 0), T.g.rotation.y); P.vel.x += f.x * dt * 2.2; P.vel.z += f.z * dt * 2.2; } continue; }
        if (T.id === "cannon") shoot(T, t);
        for (const pt of T.parts) if (pt.deadly && pt.mesh.visible && touches(pt.mesh)) { pt.mesh.getWorldPosition(box.min); hurt(T, box.min); if (T.def.effect === "kill") return; }
      }
      for (let i = balls.length - 1; i >= 0; i--) { const b = balls[i]; b.m.position.addScaledVector(b.v, dt); b.life -= dt; b.m.updateMatrixWorld(); if (touches(b.m)) hurt(b.T, b.m.position); if (b.life <= 0) { root.remove(b.m); balls.splice(i, 1); } }
      coins.forEach(c => { if (!c.got) { c.m.rotation.y += dt * 3; if (c.m.position.distanceTo(tmp.set(P.pos.x, P.pos.y + .8, P.pos.z)) < 1.0) { c.got = true; c.m.visible = false; if (c.star) G.stars++; else G.coinsN++; } } });
      solids.forEach(s2 => { if (s2.flag && s2.flag.up) s2.flag.m.position.y = Math.min(2.2, s2.flag.m.position.y + dt * 3); });
      body.position.copy(P.pos); body.rotation.y = P.yaw;
    }

    /* ---- пробна траса з розвилкою (осі гри: X вправо, Z вперед) ---- */
    function coin(x, y, z, star) { const m = model(star ? "Deathrun_Star" : "Deathrun_Coin"); m.position.set(x, y, z); root.add(m); coins.push({ m, star }); }
    function check(x, z, n) { const g = place("Deathrun_Platform_Check", x, z), f = model("Deathrun_Check_Flag"); f.position.set(-1.5, TOP + .1, 1.5); g.add(f); const s = solids[solids.length - 1]; s.cp = n; s.flag = { m: f, up: false }; }
    function sign(id, x, z, ry) { const m = model(id); m.position.set(x, TOP, z); m.rotation.y = ry || 0; root.add(m); }
    function build() {
      place("Deathrun_Platform_Start", 0, -12);
      sign("Deathrun_WarningSign", -2.2, -10);
      place("Deathrun_Platform_Small", .6, -7.4); place("Deathrun_Platform_Small", -.6, -4.5); place("Deathrun_Platform_Small", .4, -1.6);   /* 1) стрибки з пилою */
      trap("saw", -.6, -4.5, { motion: [{ type: "slide", axis: "X", from: -1.5, to: 1.5, period: 2.8 }, { type: "spin", axis: "Z", period: .5 }], noBase: false });
      trap("spinner", 0, 3.6, { alt: tier === DATA.tiers.hard });                                                                              /* 2) арена — вузол розвилки */
      sign("Deathrun_ArrowSign", 1.8, 5.4, -.7); sign("Deathrun_ArrowSign", -1.8, 5.4, .7);
      /* 3a) праворуч (+X): довгий спокійний шлях — конвеєр, монети, вітер */
      place("Deathrun_Platform_Long", 6.5, 9.0); coin(6.5, TOP + 1.2, 9.0);
      trap("conveyor", 6.5, 15.6).floor.carry = new THREE.Vector3(0, 0, 3 * K); coin(6.5, TOP + 1.2, 15.6);
      place("Deathrun_Platform_Long", 6.5, 22.2); coin(6.5, TOP + 1.2, 22.2);
      trap("fan", 9.3, 22.2, { ry: Math.PI, y: TOP - .6 });
      /* 3b) ліворуч (−X): короткий ризикований — молот, крихкі плити над лавою, шипи й прес, зірка */
      place("Deathrun_Platform_Wide", -6, 9.4); trap("hammer", -6, 9.4);
      place("Deathrun_Lava", -6.2, 14.6); solid(-6.2, 14.6, 4, 4, .2, { kill: true });
      [[-6, 13.2], [-6.6, 15.8]].forEach(([x, z]) => { trap("crumble", x, z).x0 = x; });
      place("Deathrun_Platform_Wide", -6, 19.4); trap("spikes", -5, 19.0, { phase: .5 }); trap("press", -6, 20.6);
      coin(-6, TOP + 1.4, 21.0, true);
      { const T = trap("trapdoor", -3.4, 24.2); T.floor = solid(-3.4, 24.2, 2, 2, TOP, { trap: T }); }                                          /* люк на шляху до злиття */
      check(0, 27.0, 1);                                                                                                                       /* 4) шляхи сходяться */
      { const T = trap("tilt", 0, 32.6); T.floor = solid(0, 32.6, 4, 3, 1.42, { trap: T }); }                                                 /* 5) фінальний відтинок */
      place("Deathrun_Platform_Wide", 0, 37.4); trap("laser", 0, 36.4); trap("firejet", 1.0, 38.4, { phase: .4 });                 /* лазер і вогонь */
      place("Deathrun_Platform_Long", 0, 43.6); trap("roller", 0, 43.6, { motion: [{ type: "slide", axis: "Z", from: 2.6, to: -2.6, period: 3.2, ease: "linear" }, { type: "spin", axis: "X", period: 1 }] });
      place("Deathrun_Platform_Wide", 0, 49.6); trap("pusher", -1.6, 48.6, { phase: .2 });                                              /* поршень і тягар: між ними є вільна смуга */
      { const T = trap("weight", .9, 50.6); const sh = new THREE.Mesh(new THREE.CircleGeometry(1, 16), new THREE.MeshBasicMaterial({ color: 0, transparent: true, opacity: .35 })); sh.rotation.x = -Math.PI / 2; sh.position.set(.9, TOP + .02, 50.6); root.add(sh); T.shadow = sh; }
      place("Deathrun_Platform_Finish", 0, 55.6); solids[solids.length - 1].finish = true;
      trap("cannon", -.6, 53.6);
      respawn(false);
    }
    build();
    /* для перевірок: які пастки зачепили б гравця в точці (x, y, z) просто зараз */
    G.probe = (x, y, z) => { const keep = P.pos.clone(); P.pos.set(x, y, z); const out = []; traps.forEach(T => T.parts.forEach(pt => { if (pt.deadly && pt.mesh.visible && touches(pt.mesh)) out.push(T.id); })); P.pos.copy(keep); return out; };
    G.step = step; G.respawn = respawn; G.tier = tier;
    G.dispose = () => { scene.remove(root); Object.values(geos).forEach(g => g.dispose()); Object.values(texs).forEach(t2 => t2.dispose()); if (mat) mat.dispose(); };
    return G;
  }

  window.MG_DEATHRUN = { create, version: 1 };
})();
