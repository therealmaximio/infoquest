/* ІнфоКвест HD · новорічна міні-гра «Новорічний потяг» (K-NY). Модуль window.MG_TRAIN, моделі — iqa_xmas.js (KayKit Holiday) через mg_xmas_common.js.
   Святковий потяг везе Біта зимовою залізницею через 8 (2–4 клас) або 10 розвилок.
   На кожній розвилці стрілка переводиться на колію з відповіддю А–Г (← → / A D / 1–4 / клік); пробіл або ↑ — прискорення, коли вибір готовий.
   Правильна колія веде на станцію з подарунками відповідного кольору (+монета, +XP, прискорення), хибна — у сніговий об'їзд. */
(function () {
  const SEG = 52, GAP = 4.6, TS = 4.0;
  const SW_Z = 18, ST_Z = 28, ST_END = 38, MG_END = 48;
  const GIFT_COL = ["blue", "yellow", "red", "green"];
  const sm = t => { const u = Math.max(0, Math.min(1, t)); return u * u * (3 - 2 * u); };
  const dsm = t => { const u = Math.max(0, Math.min(1, t)); return 6 * u * (1 - u); };

  function putTrack(x, z, ry) { iqaPut("XM_tracks_straight", x, 0, z, ry || 0, TS); }

  function build() {
    const k = W.k, yg = k <= 4, rounds = yg ? 8 : 10, totalZ = rounds * SEG + 18;
    W.bank = mapBank(k); W.speed = 0; W.jumpV = 0;
    themeApply("winter"); XMAS.ready(); const rng = seeded("train-" + k);
    /* снігова рівнина на всю довжину маршруту */
    box3(0, -.5, totalZ / 2, 160, 1, totalZ + 120, null, "solid");
    const gm = new THREE.Mesh(new THREE.PlaneGeometry(240, totalZ + 180).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ color: lin("#F4F9FF") }));
    gm.position.set(0, -.01, totalZ / 2); gm.receiveShadow = true; W.scene.add(gm);

    /* снігопад, що рухається за потягом */
    W.flakes = (() => {
      const N = W.tier < 0 ? 0 : W.tier ? 240 : 110; if (!N) return null;
      const pos = new Float32Array(N * 3), gg = new THREE.BufferGeometry(), q = []; gg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      for (let i = 0; i < N; i++) q.push([(rng() - .5) * 56, (rng() - .5) * 56, .8 + rng() * .8, rng() * 12]);
      const pts = new THREE.Points(gg, new THREE.PointsMaterial({ map: W.dotTex, color: 0xFFFFFF, size: .35, transparent: true, depthWrite: false })); pts.frustumCulled = false; W.scene.add(pts);
      return (now, cx, cz) => { for (let i = 0; i < N; i++) { const o = q[i], t = (now * o[2] + o[3]) % 12; pos[i * 3] = cx + o[0] + Math.sin(now + o[3]) * .6; pos[i * 3 + 1] = 11 - t; pos[i * 3 + 2] = cz + o[1]; } gg.attributes.position.needsUpdate = true; };
    })();

    /* стартові рейки до першої розвилки */
    for (let z = -12; z < 0; z += TS) putTrack(0, z, 0);

    /* формуємо всі розвилки наперед (кожна має рівно n колій під кількість варіантів відповіді) */
    const juncs = [];
    for (let r = 0; r < rounds; r++) {
      const z0 = r * SEG, Q = itemSet(takeItem(null, r % 3 === 2)), n = Q.labels.length;
      const bx = Array.from({ length: n }, (_, i) => ((n - 1) / 2 - i) * GAP);
      /* пряма під'їзна колія */
      for (let u = 0; u < SW_Z; u += TS) putTrack(0, z0 + u + TS / 2, 0);
      /* колії розгалуження + станції + сходження */
      const hits = [], rings = [], labs = [];
      for (let i = 0; i < n; i++) {
        const tx = bx[i], col = GIFT_COL[i % 4];
        /* крива розгалуження (3 відрізки) */
        for (let s = 0; s < 3; s++) { const t = (s + .5) / 3, x = tx * sm(t), ang = Math.atan2(tx * dsm(t) / (ST_Z - SW_Z), 1); putTrack(x, z0 + SW_Z + t * (ST_Z - SW_Z), ang); }
        /* пряма станційна колія */
        for (let u = ST_Z; u < ST_END; u += TS) putTrack(tx, z0 + u + TS / 2, 0);
        /* крива сходження назад на головну колію */
        for (let s = 0; s < 3; s++) { const t = (s + .5) / 3, x = tx * (1 - sm(t)), ang = Math.atan2(-tx * dsm(t) / (MG_END - ST_END), 1); putTrack(x, z0 + ST_END + t * (MG_END - ST_END), ang); }
        /* станція-платформа з кольоровими подарунками, табличкою літери й кільцем */
        const sz = z0 + 32.5, side = tx >= 0 ? 1 : -1;
        box3(tx, .04, sz, 2.7, .08, 6.2, LANE_C[i % 4], "deco", { fx: "b", cast: false });
        iqaPut("XM_present_A_" + col, tx + side * 1.45, 0, sz - 1.2, .3 * i, 1.35);
        iqaPut("XM_present_B_" + col, tx + side * 1.5, 0, sz + 1.1, -.4 * i, 1.2);
        const lab = new THREE.Mesh(new THREE.PlaneGeometry(1.75, 1.75), new THREE.MeshBasicMaterial({ map: letterTex(LETTERS[i], LANE_C[i % 4]), transparent: true, depthWrite: false, side: THREE.DoubleSide }));
        lab.position.set(tx, 3.1, sz); lab.rotation.y = Math.PI; W.scene.add(lab); labs.push(lab);
        const ring = new THREE.Mesh(new THREE.RingGeometry(1.3, 1.65, 28).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: lin(LANE_C[i % 4]), transparent: true, opacity: .75, depthWrite: false }));
        ring.position.set(tx, .09, z0 + SW_Z + 5.5); W.scene.add(ring); rings.push(ring);
        /* невидимий блок-мішень для кліку по колії */
        const hb = new THREE.Mesh(new THREE.BoxGeometry(3.2, 4.2, 16), new THREE.MeshBasicMaterial({ visible: false }));
        hb.position.set(tx, 2, z0 + 30); hb.userData = { r, i }; W.scene.add(hb); hits.push(hb);
      }
      /* пряма ділянка після сходження */
      putTrack(0, z0 + MG_END + 2, 0);
      /* ліхтарі обабіч розвилки */
      if (W.tier >= 0) {
        const edge = ((n - 1) / 2) * GAP + 3.2;
        iqaPut("XM_lantern_decorated", -edge, 0, z0 + SW_Z, .3, 1.1);
        iqaPut("XM_lantern_decorated", edge, 0, z0 + SW_Z, -.3, 1.1);
      }
      juncs.push({ r, z0, Q, n, bx, sel: 0, chosen: 0, locked: false, asked: false, scored: false, hits, rings, labs });
    }

    /* фінішна колія й головна святкова станція */
    const finZ = rounds * SEG + 14;
    for (let z = rounds * SEG; z < finZ + 8; z += TS) putTrack(0, z + TS / 2, 0);
    nyPut("Arch", 0, 0, finZ - 4, 0, 1.35);
    nyPut("Tree", 0, 0, finZ + 11, 0, 1.6);
    nyPut("Mykolai", -6.5, 0, finZ + 3, .45, 1.1);
    iqaPut("XM_snowman_A", 6.2, 0, finZ + 2, -.5 + Math.PI, 1.0);
    GIFT_COL.forEach((c, i) => iqaPut("XM_present_A_" + c, -3.5 + i * 2.3, 0, finZ + 6.5, i * .7, 1.4));
    sprite3(signTex("НОВОРІЧНИЙ ПОТЯГ", `${k} клас · станція подарунків`, "#E03131"), 6.6, 5.2, finZ + 3, 4.4, 2.2);

    /* святкові ялинки вздовж маршруту (автоматично зливаються чанками й відсікаються туманом) */
    const treeStep = W.tier < 0 ? 36 : W.tier === 0 ? 22 : 13;
    for (let z = -6; z < finZ + 20; z += treeStep) {
      [-1, 1].forEach(side => {
        const x = side * (13 + rng() * 16), s = 1.1 + rng() * .8;
        iqaPut("XM_christmas_tree", x, 0, z + (rng() - .5) * 6, rng() * 6.28, s);
      });
    }
    iqaFlush();

    /* потяг: паровоз + тендер з подарунками + вагон (окремі рухомі меші) */
    const loco = XMAS.mesh("train_locomotive", 0, 0, 0, 0, TS);
    const tender = XMAS.mesh("train_tender_presents_A", 0, 0, -3.4, 0, TS);
    const wagon = XMAS.mesh("train_wagon", 0, 0, -6.9, 0, TS);
    /* підсвічена стрілка на поточній розвилці */
    const guide = new THREE.Mesh(new THREE.BoxGeometry(.9, .14, 9.5), new THREE.MeshBasicMaterial({ color: lin("#FFD43B"), transparent: true, opacity: .88, depthWrite: false }));
    guide.position.set(0, .14, -99); W.scene.add(guide);

    const P = W.p; P.pos.set(0, 0, 2); P.face = 0; W.cp = P.pos.clone(); W.yaw = 0; W.pitch = .38; W.dist = 15.5; W.killY = -30;
    W.tr = { juncs, loco, tender, wagon, guide, s: -2, v: 0, cur: 0, rounds, finZ, ph: "wait", t: 1.0, boost: 0, slow: 0, rush: false, hideQ: 0, keyL: 0, keyR: 0, smokeT: 0, auto: null, yg };

    W.mtick = tick; W.manim = anim;
    W.msub = () => `Станція ${Math.min(W.tr.cur + 1, rounds)} з ${rounds} · подарунків ${W.right}`;
    W.mstats = () => [["Подарунків", `${W.right} з ${rounds}`, "#20C997"], ["Об'їздів", `${W.wrong}`, "var(--bad)"]];

    /* керування: ← → перемикають стрілку миттєво (без втрати коротких натискань), пробіл / ↑ / E — прискорення, 1–4 — прямий вибір */
    const onKey = e => {
      const T = W && W.tr; if (!T || W.paused || W.done || W.dlg || /input|textarea|select/i.test(e.target.tagName)) return;
      const J = T.juncs[T.cur];
      if (e.code === "Space" || e.code === "KeyE" || e.key === "Enter") {
        e.preventDefault(); e.stopImmediatePropagation(); W.started = true;
        if (T.ph === "wait") T.t = 0; else { T.rush = true; beep("pop"); }
      } else if (!e.repeat && (e.code === "ArrowLeft" || e.code === "KeyA")) {
        W.started = true; if (J && !J.locked) { J.sel = Math.max(0, J.sel - 1); beep("tick"); }
      } else if (!e.repeat && (e.code === "ArrowRight" || e.code === "KeyD")) {
        W.started = true; if (J && !J.locked) { J.sel = Math.min(J.n - 1, J.sel + 1); beep("tick"); }
      } else if (/^Digit[1-4]$/.test(e.code)) {
        const idx = +e.code[5] - 1;
        if (J && !J.locked && idx < J.n) { e.preventDefault(); e.stopImmediatePropagation(); W.started = true; J.sel = idx; beep("tick"); }
      }
    };
    window.addEventListener("keydown", onKey); W.off.push(() => window.removeEventListener("keydown", onKey));
    const jb = document.getElementById("jumpb");
    if (jb) { const onJ = e => { const T = W && W.tr; if (!T) return; e.preventDefault(); e.stopImmediatePropagation(); W.started = true; if (T.ph === "wait") T.t = 0; else T.rush = true; };
      jb.addEventListener("pointerdown", onJ); W.off.push(() => jb.removeEventListener("pointerdown", onJ)); }
    const cv = W.renderer.domElement, click = e => {
      const T = W.tr; if (!T) return;
      if (T.ph === "wait") { W.started = true; T.t = 0; return; }
      const J = T.juncs[T.cur]; if (!J || J.locked) return;
      const r = cv.getBoundingClientRect(), v = new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), rc = new THREE.Raycaster(); rc.setFromCamera(v, W.camera);
      const hit = rc.intersectObjects(J.hits, false)[0];
      if (hit) { const idx = hit.object.userData.i; if (J.sel === idx) T.rush = true; else { J.sel = idx; beep("tick"); } }
    };
    cv.addEventListener("click", click); W.off.push(() => cv.removeEventListener("click", click));
  }

  /* точна позиція й напрямок на колії для будь-якого вагона на відстані s */
  function pathPos(s) {
    const T = W.tr; if (s < 0 || s >= T.rounds * SEG) return { x: 0, z: s, h: 0 };
    const r = Math.floor(s / SEG), J = T.juncs[r], u = s - r * SEG, tx = J.bx[J.locked ? J.chosen : J.sel] || 0;
    if (u < SW_Z) return { x: 0, z: s, h: 0 };
    if (u < ST_Z) { const t = (u - SW_Z) / (ST_Z - SW_Z); return { x: tx * sm(t), z: s, h: Math.atan2(tx * dsm(t) / (ST_Z - SW_Z), 1) }; }
    if (u < ST_END) return { x: tx, z: s, h: 0 };
    if (u < MG_END) { const t = (u - ST_END) / (MG_END - ST_END); return { x: tx * (1 - sm(t)), z: s, h: Math.atan2(-tx * dsm(t) / (MG_END - ST_END), 1) }; }
    return { x: 0, z: s, h: 0 };
  }

  function ask(J) {
    J.asked = true; W.qItem = J.Q;
    qPanel(`Станція ${J.r + 1} з ${W.tr.rounds} · ← → — переведи стрілку, пробіл — повний вперед`, J.Q, "");
    beep("pop"); hud3D();
  }

  function score(J) {
    J.scored = true; const ok = J.chosen === J.Q.cor, tx = J.bx[J.chosen], sz = J.z0 + 32.5;
    J.rings.forEach((rg, i) => rg.material.color.copy(lin(i === J.Q.cor ? "#40C057" : "#868E96")));
    if (ok) {
      W.right++; addXP(3); W.coinsN++; W.tr.boost = 1.8; beep("combo");
      msg3D(rnd(["Станція подарунків! +подарунок", "Точно за маршрутом!", "Чудово! Подарунок у вагоні!"]), "ok");
      confetti3(tx, 2.5, sz, ["#FFD43B", "#FF6B6B", "#4DABF7", "#20C997"], 26); W.av.cheer = .9;
    } else {
      W.wrong++; missAdd(J.Q); W.tr.slow = 1.5; beep("bad");
      msg3D("Об'їзд! Правильна колія — " + LETTERS[J.Q.cor], "bad");
      W.av.hitT = .55; W.shake = .22; flash3D("fall");
    }
    const qp = document.getElementById("w3q");
    if (qp && !qp.hidden) qp.insertAdjacentHTML("beforeend", `<p class="zans">Правильна відповідь — <span style="background:${LANE_C[J.Q.cor]}">${LETTERS[J.Q.cor]}</span> ${esc(J.Q.labels[J.Q.cor])}</p>`);
    W.qItem = null; W.tr.hideQ = 1.5; hud3D();
  }

  function tick() {
    const T = W.tr, dt = 1 / 60, qp = document.getElementById("w3q"); if (W.done) return;
    if (T.ph === "wait") {
      if (qp.hidden) { qp.innerHTML = `<small>Новорічний потяг · ${T.rounds} станцій</small><b>Переводь стрілку на колію з правильною відповіддю: ← → або клік по колії, пробіл — прискорення!</b>`; qp.hidden = false; }
      if (W.started || T.auto) { T.t -= dt; if (T.t <= 0) { qp.hidden = true; T.ph = "go"; } }
      return;
    }
    /* поточна розвилка */
    const r = Math.min(T.rounds - 1, Math.max(0, Math.floor(Math.max(0, T.s) / SEG)));
    if (r !== T.cur) { T.cur = r; T.rush = false; }
    const J = T.juncs[T.cur], u = T.s - J.z0;
    if (!J.asked && T.s >= J.z0 - 3) ask(J);

    /* керування стрілкою (джойстик та автопілот; клавіатура — миттєво в onKey) */
    if (!J.locked && u < SW_Z) {
      const k = W.keys, jx = W.joy.x, L = jx < -.5, R = jx > .5;
      if (T.auto) { const want = T.auto(T, J); if (J.sel !== want) J.sel = want; T.rush = true; }
      else {
        if (L && !T.keyL) { J.sel = Math.max(0, J.sel - 1); beep("tick"); }
        if (R && !T.keyR) { J.sel = Math.min(J.n - 1, J.sel + 1); beep("tick"); }
        T.keyL = L; T.keyR = R;
        if (k.f || W.joy.y > .5) T.rush = true;
      }
    }
    /* фіксація стрілки при вході на розвилку */
    if (!J.locked && u >= SW_Z) { J.locked = true; J.chosen = J.sel; T.rush = false; }
    /* оцінка на станції */
    if (J.locked && !J.scored && u >= 32) score(J);

    /* швидкість: спокійно під час читання питання, швидко після вибору / на станції */
    let targetV = u < SW_Z ? (T.rush ? 9.5 : (T.yg ? 1.8 : 2.3)) : 8.2;
    if (T.s >= T.rounds * SEG) targetV = 8.5;
    if (T.boost > 0) { T.boost -= dt; targetV = 11.0; }
    if (T.slow > 0) { T.slow -= dt; targetV = 4.6; }
    T.v += (targetV - T.v) * Math.min(1, dt * 6);
    T.s += T.v * dt;

    if (T.hideQ > 0) { T.hideQ -= dt; if (T.hideQ <= 0 && !W.qItem) { qp.hidden = true; T.hideQ = 0; } }

    const p0 = pathPos(T.s);
    W.p.pos.set(p0.x * .6, 0, p0.z + 4); W.p.vx = W.p.vz = 0; W.p.face = p0.h; W.cp.set(p0.x, 0, p0.z);

    if (T.s >= T.finZ) {
      qp.hidden = true; burst3D(0, 2.5, T.finZ + 2, ["#FFD43B", "#FF6B6B", "#4DABF7", "#20C997"]);
      msg3D(W.right === T.rounds ? "Усі подарунки доставлено!" : `Потяг прибув! Подарунків: ${W.right} з ${T.rounds}`, "ok");
      obbyFinish();
    }
  }

  function anim(dt, now) {
    const T = W.tr; if (!T) return;
    /* позиції трьох вагонів потяга по точній траєкторії */
    const p0 = pathPos(T.s), p1 = pathPos(T.s - 3.3), p2 = pathPos(T.s - 6.8);
    T.loco.position.set(p0.x, 0, p0.z); T.loco.rotation.y = p0.h + Math.PI;
    T.tender.position.set(p1.x, 0, p1.z); T.tender.rotation.y = p1.h + Math.PI;
    T.wagon.position.set(p2.x, 0, p2.z); T.wagon.rotation.y = p2.h + Math.PI;
    /* Біт їде на даху вагона потяга й весело похитується */
    const av = W.av;
    av.g.position.set(p1.x, 2.35 + Math.sin(now * 9) * .04, p1.z); av.g.rotation.y = p1.h; av.g.scale.setScalar(.82);
    /* пара з труби паровоза */
    T.smokeT -= dt;
    if (T.smokeT <= 0 && T.v > .5 && W.tier >= 0) { T.smokeT = T.v > 6 ? .12 : .24; dust3(p0.x + Math.sin(p0.h) * .6, 2.7, p0.z + Math.cos(p0.h) * .6, 1, .9); }
    /* підсвітка вибраної стрілки й анімація табличок поточної розвилки */
    const J = T.juncs[T.cur];
    if (J && T.s < T.rounds * SEG) {
      const idx = J.locked ? J.chosen : J.sel, tx = J.bx[idx] || 0;
      T.guide.visible = true;
      T.guide.position.set(tx * .5, .14, J.z0 + SW_Z + 5);
      T.guide.rotation.y = Math.atan2(tx, ST_Z - SW_Z);
      T.guide.material.color.copy(lin(LANE_C[idx % 4]));
      T.guide.material.opacity = .6 + Math.sin(now * 8) * .25;
      J.rings.forEach((rg, i) => { const on = i === idx; rg.scale.setScalar(on ? 1.18 + Math.sin(now * 8) * .08 : .82); rg.material.opacity = on ? 1 : .45; });
      J.labs.forEach((lb, i) => { lb.position.y = 3.1 + (i === idx ? Math.sin(now * 5) * .16 : 0); });
    } else { T.guide.visible = false; }
    if (W.flakes) W.flakes(now, p0.x, p0.z + 12);
  }

  /* автопілот для тестів: переводить стрілку на правильну (good) чи хибну колію */
  function autopilot(good) { return (T, J) => good ? J.Q.cor : (J.Q.cor + 1) % J.n; }
  window.MG_TRAIN = { build, tick, anim, autopilot };
})();
