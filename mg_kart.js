/* ІнфоКвест HD · міні-гра «Гонка знань» (картинг) — задачі K-KART + K-KART-M, docs/plan-kenney.md §3, §6.2.
   Модуль вантажиться лише при вході в режим (open3D → iqaScript("mg_kart.js") + kartLoad()) і реєструється як window.MG_KART.
   Використовує 3D-пакет iqa_kart.js (window.KART_SRC) із живим ігровим Бітом (W.av: моргання, антена, скіни й костюми з Шафи).
   Якщо iqa_kart.js недоступний — автоматичний фолбек на прості фігури без зміни логіки.
   Керування: газ W/↑ (або джойстик уперед), гальмо S/↓, кермо A/D або ←/→. Ворота з відповідями А–Г: правильна смуга — турбо, хибна — занос. */
(function () {
  const LAPS = 3, TW = 10, N = 480, GATES = [.2, .5, .8];
  const tau = Math.PI * 2, clampN = (v, a, b) => Math.max(a, Math.min(b, v));

  /* ---- K-KART-M: декодер моделей і текстур із iqa_kart.js (3 рівні LOD, Base Color + Emission) ---- */
  function kData() { return typeof kartData === "function" ? kartData() : null; }
  function kGeo(id, forceLv) {
    const D = kData(); if (!D || !D.m || !D.m[id]) return null;
    const M = D.m[id], lv = forceLv != null ? forceLv : (W.tier >= 2 ? 0 : W.tier === 1 ? 1 : 2);
    const src = (lv > 0 && M.lod && M.lod[String(lv)]) ? M.lod[String(lv)] : M;
    return iqaDec(src);
  }
  function kTex(name) {
    const D = kData(); if (!D || !name) return null;
    D._t = D._t || {}; const small = W.tier <= 0 && D.texS && D.texS[name], key = name + (small ? "_s" : "");
    if (D._t[key]) return D._t[key];
    const url = small ? D.texS[name] : (D.tex && D.tex[name]); if (!url) return null;
    const t = new THREE.TextureLoader().load(url); t.encoding = THREE.sRGBEncoding; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
    return D._t[key] = t;
  }
  function kMat(texKey) {
    const key = "kart|" + texKey + "|" + (W.tier <= 0 ? "s" : "h");
    if (W.mats[key]) return W.mats[key];
    const D = kData(), m = M3("#FFFFFF", { name: key });
    const bc = kTex(texKey) || kTex("T_Kart_BC"); if (bc) m.map = bc;
    const emKey = D && D.tex ? Object.keys(D.tex).find(k => k.indexOf("_E") > 0) : null;
    const em = emKey ? kTex(emKey) : null;
    if (em && m.emissive) { m.emissiveMap = em; m.emissive.setRGB(1, 1, 1); }
    return W.mats[key] = m;
  }

  /* осьова лінія замкненої траси: «кільце» з плавними вигинами */
  /* генератор траси: замкнена крива r(a) = R0 + сума гармонік із випадковими амплітудами й фазами (зоряна — тому без самоперетинів).
     Якщо вийшов надто крутий поворот, амплітуди зменшуються й форма рахується знову. Те саме зерно дає ту саму трасу. */
  function trackLine(rng) {
    const R0 = 46 + rng() * 8, kx = 1.25 + rng() * .5, kz = .9 + rng() * .15, H = [2, 3, 4, 5].map(k => [k, (rng() < .8 ? 1 : 0) * (4 + rng() * 9) / Math.sqrt(k - 1), rng() * tau]);
    let P = [], amp = Math.min(1, 20 / (H.reduce((a, h) => a + h[1], 0) || 1));
    for (let tr = 0; tr < 8; tr++, amp *= .8) {
      P = []; for (let i = 0; i < N; i++) { const a = i / N * tau, r = R0 + amp * H.reduce((q, h) => q + h[1] * Math.sin(h[0] * a + h[2]), 0); P.push([Math.cos(a) * r * kx, Math.sin(a) * r * kz]); }
      let worst = 0; for (let i = 0; i < N; i += 2) { const p = (j) => P[((i + j) % N + N) % N], ax = p(0)[0] - p(-8)[0], az = p(0)[1] - p(-8)[1], bx = p(8)[0] - p(0)[0], bz = p(8)[1] - p(0)[1]; worst = Math.max(worst, Math.abs(ax * bz - az * bx) / ((Math.hypot(ax, az) * Math.hypot(bx, bz)) || 1)); }
      if (worst < .6) break;
    }
    const T = [], L = [0]; for (let i = 0; i < N; i++) { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1; T.push([dx / l, dz / l]); if (i) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); }
    const len = L[N - 1] + Math.hypot(P[0][0] - P[N - 1][0], P[0][1] - P[N - 1][1]);
    /* праворуч від водія (камера позаду): (-tz, tx) */
    /* рельєф: плавні пагорби вздовж траси (до ~4,8 м), біля старту — рівно */
    const f1 = rng() * tau, f2 = rng() * tau, f3 = rng() * tau, Y = P.map((_, i) => { const u = i / N, a = u * tau, w = clampN(Math.min(u, 1 - u) / .06, 0, 1); return (2.2 * Math.sin(a + f1) + 1.4 * Math.sin(2 * a + f2) + .8 * Math.sin(3 * a + f3) + 4.4) * .55 * w * w * (3 - 2 * w); });
    return { P, T, R: T.map(([tx, tz]) => [-tz, tx]), L, len, Y };
  }
  /* висота траси під точкою (x, z): між сусідніми точками осі — лінійно */
  function yAt(K, x, z, from) { const i = nearest(K, x, z, from, 24), u = clampN(((x - K.P[i][0]) * K.T[i][0] + (z - K.P[i][1]) * K.T[i][1]) / (K.len / N), -1, 1), j = ((i + (u >= 0 ? 1 : -1)) % N + N) % N; return K.Y[i] + (K.Y[j] - K.Y[i]) * Math.abs(u); }
  /* узбіччя на висоті траси й схил до землі: траса на пагорбі не висить у повітрі */
  const SH = 13;
  function bank(K, sd, c1, c2, skip) {
    const pos = [], col = [], idx = [], a = new THREE.Color().set(c1).convertSRGBToLinear(), b = new THREE.Color().set(c2).convertSRGBToLinear();
    for (let i = 0; i <= N; i++) { const j = i % N, [x, z] = K.P[j], [rx, rz] = K.R[j], y = K.Y[j], o1 = sd * (TW / 2 + .9), o2 = sd * (TW / 2 + SH), o3 = sd * (TW / 2 + SH + 4 + y * 2.2);
      pos.push(x + rx * o1, y + .02, z + rz * o1, x + rx * o2, y + .02, z + rz * o2, x + rx * o3, -.02, z + rz * o3); col.push(a.r, a.g, a.b, a.r, a.g, a.b, b.r, b.g, b.b);
      if (i < N && !(skip && skip(j))) { const q = i * 3; idx.push(q, q + 3, q + 1, q + 1, q + 3, q + 4, q + 1, q + 4, q + 2, q + 2, q + 4, q + 5); } }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })); m.receiveShadow = true; W.scene.add(m); return m;
  }
  function ribbon(K, off0, off1, y, colAt, skip) {
    const pos = [], col = [], idx = [], c = new THREE.Color();
    for (let i = 0; i <= N; i++) { const j = i % N, [x, z] = K.P[j], [rx, rz] = K.R[j]; const yy = y + K.Y[j]; pos.push(x + rx * off0, yy, z + rz * off0, x + rx * off1, yy, z + rz * off1); c.set(colAt(j)).convertSRGBToLinear(); col.push(c.r, c.g, c.b, c.r, c.g, c.b);
      if (i < N && !(skip && skip(j))) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })); m.receiveShadow = true; W.scene.add(m); return m;
  }
  function kartMesh(col, themeKey) {
    const g = new THREE.Group(), cg = kGeo("Kart_Chassis"), wg = kGeo("Kart_Wheel"), sg = kGeo("Kart_SteeringWheel");
    if (cg && wg) {
      const mat = kMat(themeKey || "kart_red"), inn = new THREE.Group(); inn.rotation.y = Math.PI; g.add(inn);
      const body = new THREE.Mesh(cg, mat); body.castShadow = true; body.receiveShadow = true; inn.add(body);
      const wheels = [], fSteer = [];
      [[-.85, .34, -.78, 1], [.85, .34, -.78, 1], [-.85, .34, .80, 0], [.85, .34, .80, 0]].forEach(([x, y, z, front]) => {
        const piv = new THREE.Group(); piv.position.set(x, y, z); inn.add(piv);
        const wm = new THREE.Mesh(wg, mat); wm.castShadow = true; piv.add(wm);
        wheels.push(wm); if (front) fSteer.push(piv);
      });
      let steerW = null;
      if (sg) { steerW = new THREE.Mesh(sg, mat); steerW.position.set(0, .94, -.04); steerW.castShadow = true; inn.add(steerW); }
      g.userData = { wheels, fSteer, steerW, inn };
      W.scene.add(g); return g;
    }
    const body = new THREE.Mesh(new THREE.BoxGeometry(1.5, .45, 2.3), M3(col, null, "b")); body.position.y = .45; body.castShadow = true; g.add(body);
    const nose = new THREE.Mesh(new THREE.BoxGeometry(1.2, .3, .7), M3(mix(col, "#FFFFFF", .25), null, "b")); nose.position.set(0, .4, 1.3); g.add(nose);
    const seat = new THREE.Mesh(new THREE.BoxGeometry(.9, .55, .25), M3("#2B2F3A", null, "b")); seat.position.set(0, .85, -.7); g.add(seat);
    const wh = new THREE.CylinderGeometry(.34, .34, .3, 12).rotateZ(Math.PI / 2), wm = M3("#22252C", null, "b"); [[-.85, .78], [.85, .78], [-.85, -.8], [.85, -.8]].forEach(([x, z]) => { const w = new THREE.Mesh(wh, wm); w.position.set(x, .34, z); g.add(w); });
    W.scene.add(g); return g;
  }
  function driverMesh(col, themeKey) {
    const hg = kGeo("Kart_BotHelmet");
    if (hg) {
      const m = new THREE.Mesh(hg, kMat(themeKey || "kart_blue")); m.position.set(0, .96, -.45); m.rotation.y = Math.PI; m.castShadow = true; return m;
    }
    const h = new THREE.Mesh(new THREE.SphereGeometry(.42, 12, 10), M3(col, null, "b")); h.position.set(0, 1.35, -.45); return h;
  }

  function build() {
    const id = W.map, M = mapOf(id), k = W.k, yg = k <= 4, seed = +store.get("kartVar", 0) || 0, rng = seeded(`kart-${id}-${k}-${seed}`);   /* нове зерно — нова траса; зерно росте з кожним заїздом із двору */
    themeApply(id); W.bank = mgBank(k, "kart"); W.speed = 0; W.jumpV = 0;  /* машинкою керує цей модуль, а не ходьба */
    if (W.av) W.av.kay = false;  /* у карті Біт тримає посадку водія, зберігаючи моргання й антену */
    const K = trackLine(rng), ground = padCol(id), ppm = N / K.len;
    /* розриви траси: річка або урвище впоперек дороги, перед ним — трамплін на всю ширину. Місця — подалі від воріт, бонусів і тунелю */
    const gaps = [.262, .70, .862].filter(() => rng() < .72).map((f, j) => { const i0 = Math.round(f * N), n = Math.round(6.5 * ppm); return { i0, n, i1: (i0 + n) % N, type: id === "volcano" ? "lava" : (j + seed) % 2 ? "canyon" : "river" }; });
    if (!gaps.length) gaps.push({ i0: Math.round(.70 * N), n: Math.round(6.5 * ppm), i1: (Math.round(.70 * N) + Math.round(6.5 * ppm)) % N, type: "river" });
    const inGap = j => gaps.some(g => fwd(g.i0, j) < g.n);
    box3(0, -.5, 0, 420, 1, 420, null, "solid");
    const gm = new THREE.Mesh(new THREE.CircleGeometry(190, 48).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ color: lin(ground) })); gm.position.y = -.01; gm.receiveShadow = true; W.scene.add(gm);
    ribbon(K, -TW / 2, TW / 2, .03, j => (j < 4 ? (j % 2 ? "#FFFFFF" : "#1E2430") : "#4A4F5A"), inGap);
    [[-TW / 2 - .9, -TW / 2], [TW / 2, TW / 2 + .9]].forEach(([a, b]) => ribbon(K, a, b, .05, j => (Math.floor(j / 4) % 2 ? "#E03131" : "#FFFFFF"), inGap));
    [-1, 1].forEach(sd => bank(K, sd, mix(ground, "#FFFFFF", .12), ground, inGap));
    /* гори на обрії й пологі пагорби ближче — як на аркадних трасах: траса лежить у долині */
    { const snow = id === "winter", hot = id === "volcano", MC = snow ? ["#C9DFF0", "#A9C8E2", "#DCEBF7"] : hot ? ["#7A4B3A", "#8C5A44", "#5E3A2E"] : ["#5DAE6E", "#4C9A62", "#6FBF7C"], nM = W.tier < 0 ? 10 : 18;
      const cg = new THREE.ConeGeometry(1, 1, 7), mm = new THREE.InstancedMesh(cg, new THREE.MeshLambertMaterial({ color: 0xFFFFFF, flatShading: true }), nM), cap = new THREE.InstancedMesh(cg, new THREE.MeshLambertMaterial({ color: lin(hot ? "#FFB347" : "#FFFFFF"), flatShading: true }), nM), dq = new THREE.Object3D(), cc = new THREE.Color();
      for (let i = 0; i < nM; i++) { const a = (i + rng() * .6) / nM * tau, r = 150 + rng() * 34, h = 34 + rng() * 34, w = 20 + rng() * 16, x = Math.cos(a) * r, z = Math.sin(a) * r;
        dq.position.set(x, h / 2 - 1, z); dq.rotation.set(0, rng() * tau, 0); dq.scale.set(w, h, w); dq.updateMatrix(); mm.setMatrixAt(i, dq.matrix); mm.setColorAt(i, cc.set(MC[i % 3]).convertSRGBToLinear());
        dq.position.set(x, h - h * .14 - 1 + .05, z); dq.scale.set(w * .29, h * .28, w * .29); dq.updateMatrix(); cap.setMatrixAt(i, dq.matrix); }
      mm.material.fog = cap.material.fog = false; W.scene.add(mm, cap);
      const sg = new THREE.SphereGeometry(1, 10, 6), hm = new THREE.InstancedMesh(sg, new THREE.MeshLambertMaterial({ color: lin(mix(ground, "#FFFFFF", .08)), flatShading: true }), 9);
      for (let i = 0; i < 9; i++) { const a = rng() * tau, r = 112 + rng() * 26, w = 16 + rng() * 14; dq.position.set(Math.cos(a) * r, -1, Math.sin(a) * r); dq.rotation.set(0, 0, 0); dq.scale.set(w, 5 + rng() * 6, w * (.7 + rng() * .5)); dq.updateMatrix(); hm.setMatrixAt(i, dq.matrix); }
      hm.receiveShadow = true; W.scene.add(hm); }
    /* шини-огорожа (один інстанс-меш із K-KART-M Kart_TireBarrier або циліндри) і дерева довкола */
    const tires = []; for (let i = 0; i < N; i += 3) if (!inGap(i)) [-1, 1].forEach(s => { const [x, z] = K.P[i], [rx, rz] = K.R[i], o = s * (TW / 2 + 2.2); tires.push([x + rx * o, z + rz * o, (i / 3) % 2, K.Y[i]]); });
    const tbGeo = kGeo("Kart_TireBarrier", 2), dm = new THREE.Object3D();
    if (tbGeo) {
      const tm = new THREE.InstancedMesh(tbGeo, kMat("kart_red"), tires.length);
      tires.forEach(([x, z, , ty], i) => { dm.position.set(x, ty, z); dm.rotation.set(0, (i * 1.1) % tau, 0); dm.scale.setScalar(1); dm.updateMatrix(); tm.setMatrixAt(i, dm.matrix); });
      tm.receiveShadow = true; W.scene.add(tm);
    } else {
      const tm = new THREE.InstancedMesh(new THREE.CylinderGeometry(.55, .55, .5, 10), new THREE.MeshLambertMaterial({ color: 0xFFFFFF }), tires.length), c1 = new THREE.Color(lin("#2B2F3A")), c2 = new THREE.Color(lin("#E03131"));
      tires.forEach(([x, z, a, ty], i) => { dm.position.set(x, .25 + ty, z); dm.updateMatrix(); tm.setMatrixAt(i, dm.matrix); tm.setColorAt(i, a ? c2 : c1); }); tm.receiveShadow = true; W.scene.add(tm);
    }
    const tr = []; for (let t = 0; t < 400 && tr.length < (W.tier < 0 ? 40 : W.tier === 0 ? 70 : 110); t++) { const a = rng() * tau, r = 30 + rng() * 140, x = Math.cos(a) * r, z = Math.sin(a) * r; let near = 1e9, ni = 0; for (let i = 0; i < N; i += 4) { const dd = Math.hypot(K.P[i][0] - x, K.P[i][1] - z); if (dd < near) { near = dd; ni = i; } }
      if (near > TW / 2 + 6 && (near < TW / 2 + SH - 1 || near > TW / 2 + SH + 5 + K.Y[ni] * 2.2)) tr.push([x, z, .8 + rng() * .8, near < TW / 2 + SH ? K.Y[ni] : 0]); }   /* на узбіччі дерево стоїть на висоті траси; на схилі дерев немає */
    const styTrees = id === "winter" ? ["StylizedTree_PineSnow", "StylizedTree_PineSnowB"] : id === "volcano" ? ["StylizedTree_Palm", "StylizedTree_Cypress"] : ["StylizedTree_Lush", "StylizedTree_LushB", "StylizedTree_Sakura"];
    if (typeof decorInst === "function" && typeof decorData === "function" && decorData() && decorData().m[styTrees[0]]) {
      tr.forEach(([x, z, s, ty], i) => decorInst(styTrees[i % styTrees.length], x, ty, z, rng() * tau, s * 1.15));
      if (typeof decorFlush === "function") decorFlush();
    } else if (kitUse("forest", id)) {  /* K-OBBY-M: дерева, кущі й камені KayKit Forest у кольорах біому мапи; на зимі й вулкані — голі дерева */
      const bare = id === "winter" || id === "volcano", TR = bare ? ["FR_Tree_Bare_1_A_Color1", "FR_Tree_Bare_2_A_Color1", "FR_Tree_2_A_Color1"] : ["FR_Tree_2_A_Color1", "FR_Tree_4_A_Color1", "FR_Tree_1_A_Color1", ...(W.tier >= 1 ? ["FR_Tree_3_A_Color1"] : [])];
      tr.forEach(([x, z, s, ty], i) => iqaPut(TR[i % TR.length], x, ty, z, rng() * tau, s * 1.1));
      const SM = ["FR_Bush_3_A_Color1", "FR_Rock_3_F_Color1", "FR_Bush_2_A_Color1", "FR_Rock_2_D_Color1"];
      for (let i = 10, j = 0; i < N; i += Math.round(N / 28), j++) { const [x, z] = K.P[i], [rx, rz] = K.R[i], o = (j % 2 ? 1 : -1) * (TW / 2 + 4.5 + rng() * 3); iqaPut(SM[j % SM.length], x + rx * o, K.Y[i], z + rz * o, rng() * tau, 1.6 + rng() * .6); }
      iqaFlush();
    } else {
      const cone = new THREE.InstancedMesh(new THREE.ConeGeometry(1.4, 4, 7), new THREE.MeshLambertMaterial({ color: lin("#2F9E44") }), tr.length);
      tr.forEach(([x, z, s, ty], i) => { dm.position.set(x, 2 * s + ty, z); dm.rotation.set(0, 0, 0); dm.scale.setScalar(s); dm.updateMatrix(); cone.setMatrixAt(i, dm.matrix); }); cone.castShadow = true; W.scene.add(cone); dm.scale.setScalar(1);
    }
    /* старт: 3D-арка Kart_StartGate й табло */
    const [sx, sz] = K.P[0], [srx, srz] = K.R[0], [stx, stz] = K.T[0], sh = Math.atan2(stx, stz);
    const sgGeo = kGeo("Kart_StartGate");
    if (sgGeo) {
      const sgM = new THREE.Mesh(sgGeo, kMat("kart_red")); sgM.position.set(sx, 0, sz); sgM.rotation.y = sh; sgM.castShadow = true; W.scene.add(sgM);
    } else {
      [-1, 1].forEach(s => box3(sx + srx * s * (TW / 2 + 1), 2.6, sz + srz * s * (TW / 2 + 1), .6, 5.2, .6, M.c, "deco"));
      const beam = new THREE.Mesh(new THREE.BoxGeometry(TW + 2.6, .7, .5), M3(M.c, null, "b")); beam.position.set(sx, 5.2, sz); beam.rotation.y = sh; W.scene.add(beam);
    }
    sprite3(signTex("ГОНКА ЗНАНЬ", `${M.n} · ${k} клас`, M.c), sx + stx * -3, 8.2, sz + stz * -3, 4.4, 2.2);
    /* конуси біля старту + турбо-майданчики й плями заносу на трасі (K-KART-M) */
    const cnGeo = kGeo("Kart_Cone"), bpGeo = kGeo("Kart_BoostPad"), hpGeo = kGeo("Kart_HazardPad");
    if (cnGeo) {
      const matC = kMat("kart_red");
      [-1, 1].forEach(s => [-6, 6].forEach(off => { const q = (N + off) % N, [x, z] = K.P[q], [rx, rz] = K.R[q], cm = new THREE.Mesh(cnGeo, matC); cm.position.set(x + rx * s * (TW / 2 + .6), 0, z + rz * s * (TW / 2 + .6)); cm.castShadow = true; W.scene.add(cm); }));
    }
    if (bpGeo) {
      const matB = kMat("kart_red");
      GATES.forEach(f => { const q = (Math.round(f * N) + 14) % N, [x, z] = K.P[q], [tx, tz] = K.T[q], m = new THREE.Mesh(bpGeo, matB); m.position.set(x, .035 + K.Y[q], z); m.rotation.y = Math.atan2(-tx, -tz); W.scene.add(m); });
    }
    if (hpGeo) {
      const matH = kMat("kart_red");
      [0.35, 0.65].forEach((f, idx) => { const q = Math.round(f * N) % N, [x, z] = K.P[q], [rx, rz] = K.R[q], s = idx ? 2.6 : -2.6, m = new THREE.Mesh(hpGeo, matH); m.position.set(x + rx * s, .035 + K.Y[q], z + rz * s); W.scene.add(m); });
    }
    /* ворота-відповіді: 3D-портал Kart_AnswerGate, кольорові смуги на дорозі та літери над ними */
    const agGeo = kGeo("Kart_AnswerGate");
    const gates = GATES.map(f => { const i = Math.round(f * N) % N, [x, z] = K.P[i], [rx, rz] = K.R[i], [tx, tz] = K.T[i], h = Math.atan2(-tx, -tz);
      let bm = null;
      if (agGeo) {
        bm = new THREE.Mesh(agGeo, kMat("kart_blue")); bm.position.set(x, K.Y[i], z); bm.rotation.y = h; bm.castShadow = true; W.scene.add(bm);
      } else {
        [-1, 1].forEach(s => box3(x + rx * s * (TW / 2 + 1.1), 2.4, z + rz * s * (TW / 2 + 1.1), .5, 4.8, .5, "#ADB5BD", "deco"));
        bm = new THREE.Mesh(new THREE.BoxGeometry(TW + 2.4, .45, .45), M3("#ADB5BD", null, "b")); bm.position.set(x, 4.8, z); bm.rotation.y = h; W.scene.add(bm);
      }
      const lanes = [0, 1, 2, 3].map(j => { const st = new THREE.Mesh(new THREE.PlaneGeometry(1, 3.2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: lin(LANE_C[j]), transparent: true, opacity: .75, depthWrite: false })); st.rotation.y = h; W.scene.add(st);
        const lb = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.6), new THREE.MeshBasicMaterial({ map: bigLetterTex(j), transparent: true, depthWrite: false, side: THREE.DoubleSide })); lb.rotation.y = h; W.scene.add(lb); return { st, lb }; });
      return { i, x, z, y: K.Y[i], rx, rz, h, bm, lanes, n: 0, Q: null };
    });
    /* монети вздовж траси */
    for (let i = 30; i < N; i += 40) { const [x, z] = K.P[i], [rx, rz] = K.R[i], o = (rng() - .5) * (TW - 3); for (let j = 0; j < 3; j++) { const q = (i + j * 2) % N; coin3(K.P[q][0] + K.R[q][0] * o, 1.1 + K.Y[q], K.P[q][1] + K.R[q][1] * o); } }
    /* машинки: гравець (червоний геройський карт + живий Біт) + 3 боти (синій, жовтий, білий/тінт) */
    const pk = kartMesh(M.c, "kart_red"), BC = [["#4DABF7", "kart_blue"], ["#FCC21A", "kart_yellow"], ["#9775FA", "T_Kart_BC"]];
    const bots = BC.map(([c, tk], j) => { const g = kartMesh(c, tk); g.add(driverMesh(mix(c, "#FFFFFF", .35), tk)); return { g, s: N - 6 - j * 5, lap: -1, off: (j - 1) * 2.6, v: 0, vmax: (yg ? 12 : 16.2) * (.9 + j * .045), ph: rng() * 6 }; });
    const vmax = yg ? 12.5 : 17;
    const ex = dress(K, id, rng, gaps);
    W.kt = { K, gates, bots, pk, vmax, yg, seed, gaps, water: ex.water, ramps: ex.ramps, caps: ex.caps, sky: ex.sky, y: 0, jv: 0, air: false, h: sh, v: 0, st: 0, idx: 0, lap: 0, prevIdx: 0, turbo: 0, spin: 0, ph: "wait", cd: 0, gi: 0, asked: null, back: 0, total: 0, place: 1, bump: 0, auto: null };
    const P = W.p; P.pos.set(sx - stx * 2, 0, sz - stz * 2); P.face = sh; W.cp = P.pos.clone(); W.yaw = sh; W.pitch = .3; W.dist = 7.5;
    W.kt.idx = nearest(K, P.pos.x, P.pos.z, 0, N); if (W.kt.idx > N / 2) W.kt.lap = -1;  /* старт стоїть перед лінією: перший її перетин — це початок 1-го кола */
    W.mtick = tick; W.manim = anim;
    W.msub = () => { const T = W.kt; return `Траса №${T.seed + 1} · Коло ${clampN(T.lap + 1, 1, LAPS)} з ${LAPS} · місце ${T.place} з 4 · ${Math.round(T.v * 3.6)} км/год`; };
    W.mstats = () => [["Місце", `${W.kt.place} з 4`, M.c], ["Ворота", `${W.right} з ${LAPS * GATES.length}`, "var(--ok, #2FB457)"]];
    W.killY = -30;
  }
  /* ---- оформлення траси моделями бібліотеки (iqa_kartpark.js: набори KartPark і Track) + трампліни й бонуси.
     Немає пакета або слабка графіка — трампліни й бонуси лишаються простими фігурами, решта просто не ставиться. ---- */
  function dress(K, id, rng, gaps) {
    const lib = typeof libInst === "function", put = (set, m, x, y, z, ry, sc) => lib && libInst(set, m, x, y, z, ry, sc || 1);
    const at = (f, o) => { const i = ((Math.round(f * N) % N) + N) % N, [x, z] = K.P[i], [rx, rz] = K.R[i], [tx, tz] = K.T[i]; return { i, x: x + rx * (o || 0), y: K.Y[i], z: z + rz * (o || 0), rx, rz, tx, tz, h: Math.atan2(tx, tz) }; };
    const face = (q, s) => Math.atan2(s * q.rx, s * q.rz), side = TW / 2;   /* поворот, за якого «лице» моделі (−Z) дивиться на трасу */
    /* старт: вежа хронометражу, трибуна, глядачі, бокси, пʼєдестал */
    let q = at(.012, -(side + 6)); put("KartPark", "KartPark_TimingTower", q.x, q.y, q.z, face(q, -1));
    q = at(.03, side + 8); put("Track", "Track_Grandstand", q.x, q.y, q.z, face(q, 1), 1.3);
    [.955, .97, .985].forEach(f => { const c = at(f, -(side + 4.6)); put("KartPark", "KartPark_Crowd", c.x, c.y, c.z, face(c, -1)); });
    q = at(.06, side + 7.5); put("Track", "Track_PitGarage", q.x, q.y, q.z, face(q, 1), 1.2);
    q = at(.94, side + 9); put("KartPark", "KartPark_WinnersPodium", q.x, q.y, q.z, face(q, 1), .8);
    [-1, 1].forEach(sd => [.004, .996].forEach(f => { const c = at(f, sd * (side + 3.4)); put("Track", "Track_FlagPost", c.x, c.y, c.z, face(c, sd)); }));
    /* арки над турбо-майданчиками, тунель і брама в стилі мапи */
    GATES.forEach(f => { const c = at(f + 14 / N); put("KartPark", "KartPark_BoostArch", c.x, c.y, c.z, c.h, .86); });
    [0, 1, 2].forEach(j => { const c = at(.895 + j * 7 / N); put("KartPark", "KartPark_TunnelArch", c.x, c.y, c.z, c.h, .86); });
    q = at(.42); put("KartPark", { winter: "KartPark_IceArch", volcano: "KartPark_SandGate", island: "KartPark_LanternGate" }[id] || "KartPark_ColumnGate", q.x, q.y, q.z, q.h, .82);
    /* стрілки на зовнішньому боці найкрутіших поворотів */
    const cur = []; for (let i = 0; i < N; i++) { const a = K.T[(i + N - 8) % N], b = K.T[(i + 8) % N]; cur.push(a[0] * b[1] - a[1] * b[0]); }   /* знак — напрям повороту */
    const pk = []; for (let i = 0; i < N; i += 4) pk.push(i); pk.sort((a, b) => Math.abs(cur[b]) - Math.abs(cur[a]));
    const used = []; pk.forEach(i => { if (used.length >= 6 || Math.abs(cur[i]) < .16 || used.some(u => Math.min(fwd(u, i), fwd(i, u)) < 34)) return; used.push(i);
      const out = cur[i] > 0 ? 1 : -1, c = at(i / N, out * (side + 3.6)); put("KartPark", out > 0 ? "KartPark_ChevronWall_L" : "KartPark_ChevronWall_R", c.x, c.y, c.z, face(c, out)); });
    /* щити, прожектори й велетенські шкільні речі довкола */
    const far = (f, o) => at(f, o * (side + 6 + rng() * 5));   /* не далі узбіччя — воно на висоті траси */
    [.14, .36, .61, .86].forEach((f, j) => { const sd = j % 2 ? 1 : -1, c = far(f, sd); put("KartPark", j % 2 ? "KartPark_Billboard_A" : "KartPark_Billboard_B", c.x, c.y, c.z, face(c, sd)); });
    [.09, .27, .47, .56, .69, .77].forEach((f, j) => { const sd = j % 2 ? -1 : 1, c = at(f, sd * (side + 4.4)); put("Track", "Track_Floodlight", c.x, c.y, c.z, face(c, sd)); });
    const G = ["KartPark_GiantPencil", "KartPark_GiantBooks", "KartPark_GiantKeycap", "KartPark_GiantMouse", "KartPark_GiantChip", "KartPark_GiantCursor", "KartPark_GiantEraser", "KartPark_GiantPencil"];
    for (let j = 0; j < 14; j++) { const f = (j + .5) / 14 + (rng() - .5) * .02, sd = j % 2 ? 1 : -1, c = far(f, sd); if (Math.min(fwd(c.i, 0), fwd(0, c.i)) < 30) continue; put("KartPark", G[j % G.length], c.x, c.y, c.z, rng() * tau, 1 + rng() * .5); }
    for (let j = 0; j < 9; j++) { const a = rng() * tau, r = 40 + rng() * 110; put("KartPark", j % 2 ? "KartPark_Cloud_A" : "KartPark_Cloud_B", Math.cos(a) * r, 26 + rng() * 14, Math.sin(a) * r, rng() * tau, 2.4 + rng() * 2); }
    /* трампліни: по центру траси, розгін угору на 1,45 м за 5 м */
    const rGeo = lib && typeof libMesh === "function" ? null : new THREE.BoxGeometry(6, .3, 5.2);
    const water = [], GC = { river: ["#2F9FE8", "#8FD8FF"], canyon: ["#3A2A1E", "#6B4A2E"], lava: ["#E8590C", "#FFD43B"] };
    gaps.forEach(g => { const c = at((g.i0 + g.n / 2) / N), col = GC[g.type], len = g.n / (N / K.len);
      const w = new THREE.Mesh(new THREE.PlaneGeometry(96, len + .6).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: lin(col[0]) })); w.position.set(c.x, g.type === "canyon" ? .012 : .02, c.z); w.rotation.y = c.h + Math.PI / 2 - Math.PI / 2; w.rotation.y = Math.atan2(c.rx, c.rz) + Math.PI / 2; W.scene.add(w);
      [-1, 1].forEach(sd => { const b = new THREE.Mesh(new THREE.PlaneGeometry(96, .5).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: lin(col[1]) })); b.position.set(c.x + c.tx * sd * (len / 2 + .3), .03, c.z + c.tz * sd * (len / 2 + .3)); b.rotation.y = w.rotation.y; W.scene.add(b); });   /* світлі береги */
      if (g.type === "river") water.push(w); });
    const ramps = [.105, .585].concat(gaps.map(g => (g.i0 - 5.4 * N / K.len) / N)).map((f, ri) => { const wide = ri >= 2, c = at(f); let m = lib && typeof libMesh === "function" ? libMesh("KartPark", "KartPark_JumpRamp") : null;
      if (!m) { m = new THREE.Mesh(rGeo || new THREE.BoxGeometry(6, .3, 5.2), M3("#FFD43B", null, "b")); m.rotation.order = "YXZ"; m.rotation.x = -.29; m.position.y = .72; }
      m.position.x = c.x; m.position.z = c.z; m.position.y += c.y; m.rotation.y = c.h; if (wide) m.scale.x *= 1.72; W.scene.add(m); return { x: c.x, z: c.z, tx: c.tx, tz: c.tz, rx: c.rx, rz: c.rz, i: c.i, hw: wide ? 5.3 : 3.1, wide }; });
    /* бонуси-кристали: по три впоперек траси, дають коротке турбо */
    const caps = []; [.30, .74].forEach(f => [-3, 0, 3].forEach(o => { const c = at(f, o); let m = lib && typeof libMesh === "function" ? libMesh("KartPark", "KartPark_BonusCapsule", 1.15) : null;
      if (!m) m = new THREE.Mesh(new THREE.OctahedronGeometry(.75), M3("#3BE0FF", { emissive: 0x1694D8 }));
      m.position.set(c.x, 1.3 + c.y, c.z); W.scene.add(m); caps.push({ m, x: c.x, z: c.z, y0: 1.3 + c.y, t: 0 }); }));
    /* дирижабль кружляє над трасою */
    let sky = null; if (lib && typeof libMesh === "function") { sky = libMesh("KartPark", "KartPark_Blimp", 1.6); if (sky) { sky.castShadow = false; W.scene.add(sky); } }
    if (lib && typeof libFlush === "function") libFlush(80);
    return { ramps, caps, sky, water };
  }
  function nearest(K, x, z, from, span) { let best = from, bd = 1e12; for (let d = -span; d <= span; d++) { const i = ((from + d) % N + N) % N, dx = K.P[i][0] - x, dz = K.P[i][1] - z, q = dx * dx + dz * dz; if (q < bd) { bd = q; best = i; } } return best; }
  function lateral(K, i, x, z) { return (x - K.P[i][0]) * K.R[i][0] + (z - K.P[i][1]) * K.R[i][1]; }
  const fwd = (a, b) => ((b - a) % N + N) % N;  /* скільки точок уперед від a до b */

  function ask(g) {
    const T = W.kt, Q = itemSet(takeItem(null, (T.lap + g.i) % 3 === 2)), n = Q.labels.length; g.Q = Q; g.n = n; T.asked = g; W.qItem = Q;
    g.lanes.forEach((L, j) => { const on = j < n, w = TW / n, o = -TW / 2 + (j + .5) * w, x = g.x + g.rx * o, z = g.z + g.rz * o; L.st.visible = L.lb.visible = on; if (!on) return;
      L.st.scale.x = w - .25; L.st.position.set(x, .07 + g.y, z); L.lb.position.set(x, 3.8 + g.y, z); L.st.material.color.copy(lin(LANE_C[j])); L.st.material.opacity = .75; });
    qPanel(`Коло ${clampN(T.lap + 1, 1, LAPS)} з ${LAPS} · ворота ${T.gates.indexOf(g) + 1} з ${GATES.length} · заїдь у смугу з правильною відповіддю`, Q, "");
    beep("pop");
  }
  function pass(g, d) {
    const T = W.kt, Q = g.Q; if (!Q) return; const lane = clampN(Math.floor((d + TW / 2) / (TW / g.n)), 0, g.n - 1), ok = lane === Q.cor;
    g.lanes.forEach((L, j) => { if (j < g.n) L.st.material.color.copy(lin(j === Q.cor ? "#40C057" : "#868E96")); });
    if (ok) { W.right++; addXP(3); T.turbo = 2.6; beep("combo"); msg3D(rnd(["Турбо!", "Правильно — газуй!", "Так тримати!"]), "ok"); sparkle3(W.p.pos.x, 1.2, W.p.pos.z, "#FFE066", 12); if (W.av) W.av.cheer = 1.0; }
    else { W.wrong++; missAdd(Q); T.spin = 1.8; beep("bad"); msg3D("Занос! Правильна відповідь — " + LETTERS[Q.cor], "bad"); W.shake = .25; }
    const qp = document.getElementById("w3q"); if (qp) qp.insertAdjacentHTML("beforeend", `<p class="zans">Правильна відповідь — <span style="background:${LANE_C[Q.cor]}">${LETTERS[Q.cor]}</span> ${esc(Q.labels[Q.cor])}</p>`);
    g.Q = null; T.asked = null; W.qItem = null; T.hideQ = 1.6;
  }
  function tick() {
    const T = W.kt, K = T.K, P = W.p, pos = P.pos, dt = 1 / 60, qp = document.getElementById("w3q");
    if (W.done) return;
    if (T.ph === "wait") { if (qp.hidden) { qp.innerHTML = `<small>Гонка знань · ${LAPS} кола · 3 суперники</small><b>Газ — W або ↑, кермо — A і D (← →), гальмо — S. Проїжджай ворота смугою з правильною відповіддю: буде турбо!</b>`; qp.hidden = false; } if (W.started || T.auto) { T.ph = "count"; T.cd = 3; qp.hidden = true; msg3D("3", ""); beep("tick"); } P.pos.set(pos.x, 0, pos.z); return; }
    if (T.ph === "count") { const c0 = Math.ceil(T.cd); T.cd -= dt; const c1 = Math.ceil(T.cd); if (c1 !== c0) { if (c1 > 0) { msg3D(String(c1), ""); beep("tick"); } else { msg3D("Старт!", "ok"); beep("win"); T.ph = "race"; } } return; }
    /* керування */
    const k = W.keys, A = T.auto ? T.auto(T) : null;
    const gas = A ? A.gas : (k.f ? 1 : 0) + Math.max(0, W.joy.y), brk = A ? A.brk : (k.b ? 1 : 0) + Math.max(0, -W.joy.y), steer = A ? A.steer : (k.r ? 1 : 0) - (k.l ? 1 : 0) + W.joy.x;
    T.st = (T.st || 0) + (clampN(steer, -1, 1) - (T.st || 0)) * Math.min(1, dt * 10);
    const d0 = lateral(K, T.idx, pos.x, pos.z), off = Math.abs(d0) > TW / 2 + .2, vmax = T.vmax * (T.turbo > 0 ? 1.4 : 1) * (off ? .55 : 1) * (T.spin > 0 ? .35 : 1);
    T.v += (gas > .1 ? 13 * Math.min(1, gas) : 0) * dt - (brk > .1 ? 22 : 0) * dt - (gas <= .1 ? 4 : 0) * dt; if (T.v > vmax) T.v = Math.max(vmax, T.v - 18 * dt); T.v = clampN(T.v, brk > .1 && T.v <= 0 ? -5 : 0, 40);
    const turn = 1.9 * Math.min(1, Math.abs(T.v) / 6) * (T.v < 0 ? -1 : 1);
    T.h += clampN(steer, -1, 1) * turn * dt;
    if (Math.abs(steer) < .1 && T.v > 3) { const [tx, tz] = K.T[T.idx], want = Math.atan2(tx, tz); T.h += angDiff(want, T.h) * Math.min(1, dt * (T.yg ? 1.1 : .6)); }  /* легка підмога керма дітям */
    if (T.spin > 0) { T.spin -= dt; T.h += Math.sin(T.spin * 14) * dt * 3; }
    if (T.turbo > 0) { T.turbo -= dt; if (W.tier >= 0 && Math.random() < .5) dust3(pos.x - Math.sin(T.h) * 1.3, .2, pos.z - Math.cos(T.h) * 1.3, 1, .7); }
    pos.x += Math.sin(T.h) * T.v * dt; pos.z += Math.cos(T.h) * T.v * dt; P.vx = P.vz = 0; P.face = T.h;
    /* трамплін: заїзд піднімає карт, із краю — політ; у повітрі швидкість тримається */
    if (T.air) { T.jv -= 19 * dt; T.y += T.jv * dt; if (T.y <= 0) { T.y = 0; T.air = false; T.jv = 0; W.shake = .12; beep("pop"); if (W.tier >= 0) for (let j = 0; j < 4; j++) dust3(pos.x + (Math.random() - .5), .2, pos.z + (Math.random() - .5), 1, .8); if (T.turbo < .5) T.turbo = .5; } }
    else { let on = false; T.ramps.forEach(R => { const dx = pos.x - R.x, dz = pos.z - R.z, sa = dx * R.tx + dz * R.tz, sl = dx * R.rx + dz * R.rz; if (Math.abs(sl) < R.hw && sa > -2.6 && sa < 2.6 && T.v > 2) { on = true; T.y = (sa + 2.6) / 5.2 * 1.45; T.onRamp = R; } });
      if (!on && T.onRamp) { if (T.v > 7 || T.onRamp.wide) { if (T.onRamp.wide) { T.v = Math.max(T.v, T.vmax * .92); T.jv = Math.max(6.2, Math.min(8.5, T.v * .34)); } else T.jv = Math.min(8.5, T.v * .32); T.air = true; beep("combo"); } else T.y = 0; T.onRamp = null; } else if (!on) T.y = 0; }
    pos.y = T.y + yAt(K, pos.x, pos.z, T.idx);
    /* розрив: хто не перелетів — «плюх», і карт повертається на той берег */
    if (!T.air && T.y < .3) { const gi = nearest(K, pos.x, pos.z, T.idx, 24), g = T.gaps.find(q => fwd(q.i0, gi) > 0 && fwd(q.i0, gi) < q.n - 1); if (g && Math.abs(lateral(K, gi, pos.x, pos.z)) < TW / 2 + 1.4) { const j = (g.i1 + 5) % N; pos.x = K.P[j][0]; pos.z = K.P[j][1]; T.h = Math.atan2(K.T[j][0], K.T[j][1]); T.v = 4; T.idx = j; W.shake = .3; beep("bad"); msg3D(g.type === "river" ? "Плюх! Розганяйся перед трампліном" : g.type === "lava" ? "Гаряче! Розганяйся перед трампліном" : "Ой, урвище! Розганяйся перед трампліном", "bad"); if (W.tier >= 0) sparkle3(pos.x, 1, pos.z, g.type === "river" ? "#8FD8FF" : "#FFD43B", 10); } }
    T.caps.forEach(C => { if (C.t > 0) { C.t -= dt; if (C.t <= 0) C.m.visible = true; return; } if (T.y < 1.6 && Math.hypot(pos.x - C.x, pos.z - C.z) < 1.7) { C.t = 7; C.m.visible = false; T.turbo = Math.max(T.turbo, 1.7); addXP(1); beep("combo"); sparkle3(C.x, C.y0, C.z, "#7CF3FF", 10); msg3D("Бонус: турбо!", "ok"); } });
    /* межі траси: шини відштовхують і гальмують */
    const ni = nearest(K, pos.x, pos.z, T.idx, 24), d = lateral(K, ni, pos.x, pos.z), lim = TW / 2 + 1.5;
    if (Math.abs(d) > lim) { const s = Math.sign(d), ex = (Math.abs(d) - lim) * s; pos.x -= K.R[ni][0] * ex; pos.z -= K.R[ni][1] * ex; if (!T.air) T.v *= .86; if (T.bump <= 0) { beep("bad"); W.shake = .15; T.bump = .5; } }
    T.bump -= dt;
    /* боти: їдуть уздовж траси, трохи «гумові», щоб гонка була живою */
    T.bots.forEach(b => { const ahead = b.lap + b.s / N - (T.lap + ni / N), rub = ahead > .25 ? .86 : ahead < -.25 ? 1.1 : 1; b.v += ((b.vmax * rub) - b.v) * Math.min(1, dt * .8);
      const step = b.v * dt * N / K.len; b.s += step; if (b.s >= N) { b.s -= N; b.lap++; } const i = Math.floor(b.s) % N, i2 = (i + 1) % N, u = b.s - Math.floor(b.s), o = b.off + Math.sin(b.s / 37 + b.ph) * 1.6, L = (a, c) => a + (c - a) * u;   /* між сусідніми точками траси — плавно, без стрибків */
      b.x = L(K.P[i][0], K.P[i2][0]) + L(K.R[i][0], K.R[i2][0]) * o; b.z = L(K.P[i][1], K.P[i2][1]) + L(K.R[i][1], K.R[i2][1]) * o; b.h = Math.atan2(L(K.T[i][0], K.T[i2][0]), L(K.T[i][1], K.T[i2][1]));
      b.yb = L(K.Y[i], K.Y[i2]);
      if (b.jt > 0) { b.jt -= dt; const w = 1 - b.jt / .95; b.y = Math.max(0, 4 * 1.7 * w * (1 - w)); } else { b.y = 0; if (T.ramps.some(R => fwd(R.i, i) < 3 && (R.wide || Math.abs(o) < 3))) b.jt = .95; }
      const dx = pos.x - b.x, dz = pos.z - b.z, dd = Math.hypot(dx, dz); if (dd < 1.8 && dd > .01) { pos.x += dx / dd * (1.8 - dd) * .6; pos.z += dz / dd * (1.8 - dd) * .6; T.v *= .95; } });
    /* прогрес: точка траси, кола, зворотний хід */
    const step = fwd(T.idx, ni); if (step > 0 && step < N / 2) { if (T.idx > N * .85 && ni < N * .15) { T.lap++; if (T.lap >= LAPS) return finish(); if (T.lap > 0) msg3D(T.lap === LAPS - 1 ? "Останнє коло!" : `Коло ${T.lap + 1}!`, "ok"); beep("win"); } T.back = 0; } else if (step > N / 2) { T.back += dt; if (T.back > 1.5) { msg3D("Не туди! Розвернись", "bad"); T.back = -2; } }
    const prev = T.idx; T.idx = ni;
    /* ворота: питання, коли ворота попереду ближче ніж ~150 м; оцінка — у момент перетину */
    const gNext = T.gates.find(g => fwd(ni, g.i) > 0 && fwd(ni, g.i) < N * .45) || T.gates[0];
    if (!T.asked && gNext && !gNext.Q && fwd(ni, gNext.i) * K.len / N < 150 && (T.hideQ || 0) <= 0) ask(gNext);
    T.gates.forEach(g => { if (g.Q && fwd(prev, g.i) <= fwd(prev, ni) && fwd(prev, ni) < N / 2 && prev !== ni) pass(g, d); });
    if (T.hideQ > 0) { T.hideQ -= dt; if (T.hideQ <= 0 && !T.asked) { qp.hidden = true; T.hideQ = 0; } }
    T.total = Math.max(0, T.lap) + ni / N; T.place = 1 + T.bots.filter(b => b.lap + b.s / N > T.total).length;
    W.cp.set(pos.x, pos.y - T.y, pos.z);
  }
  function finish() { const T = W.kt; T.ph = "done"; const qp = document.getElementById("w3q"); if (qp) qp.hidden = true; burst3D(W.p.pos.x, 2, W.p.pos.z, ["#FFD43B", "#FF6B6B", "#4DABF7", "#20C997"]); msg3D(T.place === 1 ? "Перше місце!" : `Фініш! Місце ${T.place}`, "ok"); obbyFinish(); }
  function anim(dt, now) {
    const T = W.kt; if (!T) return; const P = W.p, av = W.av, st = T.st || 0;
    T.pk.position.set(P.pos.x, P.pos.y, P.pos.z); T.pk.rotation.order = "YXZ"; T.pk.rotation.y = T.h; T.pk.rotation.x += ((T.air ? -clampN(T.jv * .05, -.3, .3) : T.onRamp ? -.28 : 0) - T.pk.rotation.x) * Math.min(1, dt * 10);
    T.caps.forEach((C, j) => { C.m.rotation.y = now * 2 + j; C.m.position.y = C.y0 + Math.sin(now * 3 + j) * .15; });
    T.water.forEach((w, j) => { w.material.color.setHSL(.56 + Math.sin(now * 1.7 + j) * .012, .8, .52 + Math.sin(now * 2.3 + j * 2) * .05); });
    if (T.sky) { const a = now * .06; T.sky.position.set(Math.cos(a) * 62, 30, Math.sin(a) * 46); T.sky.rotation.y = -a; }
    /* анімація 4 коліс і керма гравця */
    const ud = T.pk.userData;
    if (ud && ud.wheels) {
      const spin = T.v * dt / .34;
      ud.wheels.forEach(w => { w.rotation.x -= spin; });
      ud.fSteer.forEach(p => { p.rotation.y = -st * .36; });
      if (ud.steerW) ud.steerW.rotation.z = st * .55;
    }
    /* живий ігровий Біт за кермом (моргання, антена, скін/костюм/шапка з Шафи) */
    av.kay = false;
    av.g.position.set(P.pos.x - Math.sin(T.h) * .45, .28 + P.pos.y, P.pos.z - Math.cos(T.h) * .45); av.g.rotation.y = T.h;
    av.legL.rotation.set(-1.45, 0, 0); av.legR.rotation.set(-1.45, 0, 0);
    av.armL.rotation.set(-1.05, 0, -.05); av.armR.rotation.set(-1.05, 0, .05);
    av.body.rotation.set(.06, 0, -st * .12); av.rig.position.y = 0; av.rig.rotation.z = 0;
    av.head.rotation.y = -st * .28;
    if (T.spin > 0) av.head.rotation.z = Math.sin(now * 20) * .22; else av.head.rotation.z = -st * .08;
    T.bots.forEach(b => { if (b.x != null) { const kb = b.g.userData.seen ? Math.min(1, dt * 16) : 1; b.g.userData.seen = 1;   /* згладжування між кроками фізики: кадрів буває більше, ніж кроків */
      b.g.position.x += (b.x - b.g.position.x) * kb; b.g.position.z += (b.z - b.g.position.z) * kb; b.g.position.y = (b.yb || 0) + (b.y || 0); b.g.rotation.y += angDiff(b.h, b.g.rotation.y) * kb;
      const bud = b.g.userData; if (bud && bud.wheels) { const bs = b.v * dt / .34; bud.wheels.forEach(w => { w.rotation.x -= bs; }); } } });
    T.gates.forEach(g => g.lanes.forEach(L => { if (L.lb.visible) L.lb.position.y = 3.8 + g.y + Math.sin(now * 3) * .08; }));
    if (!W.camDrag) W.yaw += angDiff(T.h, W.yaw) * Math.min(1, dt * 4);
  }
  /* автопілот для тестів і демо: тримає траєкторію, перед воротами їде в смугу good ? правильну : хибну */
  function autopilot(good) {
    return T => { const K = T.K, i = T.idx, look = (i + 10) % N, p = W.p.pos; let off = 0;
      const g = T.asked; if (g && g.Q && fwd(i, g.i) < 70) { const lane = good ? g.Q.cor : (g.Q.cor + 1) % g.n; off = -TW / 2 + (lane + .5) * TW / g.n; }
      const tx = K.P[look][0] + K.R[look][0] * off, tz = K.P[look][1] + K.R[look][1] * off, want = Math.atan2(tx - p.x, tz - p.z), e = angDiff(want, T.h);
      return { gas: 1, brk: 0, steer: clampN(e * 2.5, -1, 1) }; };
  }
  window.MG_KART = { build, tick, anim, autopilot, LAPS, GATES: GATES.length };
})();
