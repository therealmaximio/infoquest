/* ІнфоКвест HD · новорічна міні-гра «Сніжки знань» (K-NY). Модуль window.MG_SNOW, моделі — iqa_xmas.js (KayKit Holiday) через mg_xmas_common.js.
   Перед Бітом стоять сніговики з літерами відповідей А–Г. Вибір — стрілки ← → (A / D, джойстик) або клік по сніговику; кидок — пробіл / E / кнопка стрибка.
   Правильно — сніговик розсипається (+монета). Хибно — сніговик кидає сніжок у відповідь, а правильний підсвічується. Раундів: 8 (2–4 клас) або 10. */
(function () {
  const DIST = 10.5, GAP = 3.4;
  function build() {
    const k = W.k, yg = k <= 4; W.bank = mapBank(k); W.speed = 0; W.jumpV = 0;
    XMAS.scene(30, "snow-" + k);
    /* декор: ялинка HD позаду сніговиків, кучі сніжків, ліхтарі, гармата біля Біта */
    nyPut("Tree", 0, 0, DIST + 11, 0, 1.6); nyPut("Mykolai", -9.5, 0, DIST + 3, .5, 1);
    [[-6, 2], [6, 2], [-8, DIST - 2], [8, DIST - 2]].forEach(([x, z], i) => XMAS.mesh(i < 2 ? "snowball_pile" : "lantern_decorated", x, 0, z, i * 1.3, i < 2 ? 1.4 : 1.2));
    XMAS.mesh("snowball_pile", 1.3, 0, .4, .3, .9); iqaFlush();
    const men = [0, 1, 2, 3].map(i => { const g = new THREE.Group(), m = XMAS.mesh(i % 2 ? "snowman_B" : "snowman_A", 0, 0, 0, Math.PI, .9); W.scene.remove(m); g.add(m);
      const ring = new THREE.Mesh(new THREE.RingGeometry(1.05, 1.35, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: lin(LANE_C[i]), transparent: true, opacity: .9, depthWrite: false })); ring.position.y = .04; g.add(ring);
      const lab = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.3), new THREE.MeshBasicMaterial({ map: bigLetterTex(i), transparent: true, depthWrite: false, side: THREE.DoubleSide })); lab.position.y = 3.3; lab.rotation.y = Math.PI; g.add(lab);
      W.scene.add(g); return { i, g, m, ring, lab, hp: 1, x: 0, z: DIST, ph: Math.random() * 6 }; });
    const ball = XMAS.mesh("snowball", 0, -9, 0, 0, 1.2), back = XMAS.mesh("snowball", 0, -9, 0, 0, 1.4);
    const P = W.p; P.pos.set(0, 0, 0); P.face = 0; W.cp = P.pos.clone(); W.yaw = 0; W.pitch = .46; W.dist = 7.5;
    W.sn = { men, ball, back, sel: 0, round: 0, rounds: yg ? 8 : 10, ph: "wait", t: 2, T: 0, Q: null, fly: null, flyB: null, keyL: 0, keyR: 0, auto: null, yg };
    sprite3(signTex("СНІЖКИ ЗНАНЬ", `${k} клас · влуч у правильну відповідь`, "#4DABF7"), 9.5, 6.2, DIST + 3, 4, 2);
    W.mtick = tick; W.manim = anim;
    W.msub = () => `Раунд ${Math.min(W.sn.round + 1, W.sn.rounds)} з ${W.sn.rounds} · влучань ${W.right}`;
    W.mstats = () => [["Влучань", `${W.right} з ${W.sn.rounds}`, "#4DABF7"], ["Промахів", `${W.wrong}`, "var(--bad)"]];
    const cv = W.renderer.domElement, click = e => { const S = W.sn; if (!S || S.ph !== "aim") return; const r = cv.getBoundingClientRect(), v = new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), rc = new THREE.Raycaster(); rc.setFromCamera(v, W.camera);
      const hit = rc.intersectObjects(S.men.filter(m => m.g.visible && m.i < S.n).map(m => m.g), true)[0]; if (hit) { const m = S.men.find(q => { let o = hit.object; while (o) { if (o === q.g) return true; o = o.parent; } return false; }); if (m) { S.sel = m.i; throwAt(m); } } };
    cv.addEventListener("click", click); W.off.push(() => cv.removeEventListener("click", click));
  }
  function layout(n) { const S = W.sn; S.men.forEach(m => { const on = m.i < n; m.g.visible = on; m.x = (m.i - (n - 1) / 2) * GAP; m.hp = 1; m.g.scale.setScalar(1); m.g.rotation.set(0, 0, 0); m.m.material = m.m.material; }); }
  function ask() {
    const S = W.sn, Q = itemSet(takeItem(null, S.round % 3 === 2)), n = Q.labels.length; Object.assign(S, { Q, n, ph: "aim", T: S.yg ? 15 : 12, sel: Math.min(S.sel, n - 1) }); S.t = S.T; W.qItem = Q; layout(n);
    qPanel(`Раунд ${S.round + 1} з ${S.rounds} · ← → — вибери сніговика, пробіл — кинь сніжок`, Q, `<div class="ztime"><i style="width:100%"></i><b>${Math.ceil(S.T)}</b></div>`); hud3D();
  }
  function throwAt(m) {
    const S = W.sn; if (S.ph !== "aim") return; S.ph = "fly"; S.target = m; const p = W.p.pos;
    W.av.sitK = "throw"; W.av.ks && (W.av.ks.t = .25); setTimeout(() => { if (W && W.av) W.av.sitK = null; }, 650);
    S.fly = { t: 0, d: .55, a: [p.x + .4, 1.6, p.z + .5], b: [m.x, 1.6, m.z] }; beep("pop");
  }
  function hitMan() {
    const S = W.sn, m = S.target, Q = S.Q, ok = m.i === Q.cor; S.fly = null; S.ball.position.y = -9;
    sparkle3(m.x, 1.6, m.z, "#FFFFFF", 14);
    const qp = document.getElementById("w3q"), tb = qp && qp.querySelector(".ztime"); if (tb) tb.outerHTML = `<p class="zans">Правильна відповідь — <span style="background:${LANE_C[Q.cor]}">${LETTERS[Q.cor]}</span> ${esc(Q.labels[Q.cor])}</p>`;
    if (ok) { W.right++; addXP(3); W.coinsN++; beep("combo"); msg3D(rnd(["Влучив!", "Точно в ціль!", "Сніговик розсипався!"]), "ok"); m.hp = 0; confetti3(m.x, 2.2, m.z, ["#FFFFFF", "#4DABF7", "#FF6B6B", "#FFD43B"], 26); W.av.cheer = .9; S.ph = "after"; S.t = 1.6; }
    else { W.wrong++; missAdd(Q); beep("bad"); msg3D("Мимо відповіді! Сніговик відповідає сніжком", "bad"); S.men[Q.cor].ring.material.color.copy(lin("#40C057")); S.ph = "back"; S.t = .45; S.backFrom = m; }
    hud3D();
  }
  function tick() {
    const S = W.sn, dt = 1 / 60, qp = document.getElementById("w3q"); if (W.done) return;
    if (S.ph === "wait") { if (qp.hidden) { qp.innerHTML = `<small>Сніжки знань · ${S.rounds} раундів</small><b>Кидай сніжки у сніговика з правильною відповіддю! ← → — вибір, пробіл або клік — кидок.</b>`; qp.hidden = false; } if (W.started || S.auto) { S.t -= dt; if (S.t <= 0) { qp.hidden = true; ask(); } } return; }
    if (S.ph === "aim") {
      const k = W.keys, jx = W.joy.x, L = k.l || jx < -.5, R = k.r || jx > .5;
      if (S.auto) { const want = S.auto(S); if (S.sel !== want) S.sel = want; else throwAt(S.men[S.sel]); }
      else { if (L && !S.keyL) S.sel = Math.max(0, S.sel - 1); if (R && !S.keyR) S.sel = Math.min(S.n - 1, S.sel + 1); S.keyL = L; S.keyR = R;
        if (W.jumpBuf > 0 || k.e) { W.jumpBuf = 0; throwAt(S.men[S.sel]); } }
      S.t -= dt; const bar = qp.querySelector(".ztime i"), num = qp.querySelector(".ztime b"); if (bar) bar.style.width = Math.max(0, S.t / S.T * 100) + "%"; if (num) num.textContent = Math.max(0, Math.ceil(S.t));
      if (S.t <= 0 && S.ph === "aim") { S.target = S.men.find(m => m.i !== S.Q.cor && m.i < S.n) || S.men[0]; W.wrong++; missAdd(S.Q); msg3D("Час вийшов!", "bad"); S.men[S.Q.cor].ring.material.color.copy(lin("#40C057")); S.ph = "back"; S.t = .3; S.backFrom = S.target; }
    }
    else if (S.ph === "fly") { const f = S.fly; f.t += dt / f.d; const u = Math.min(1, f.t); S.ball.position.set(f.a[0] + (f.b[0] - f.a[0]) * u, f.a[1] + (f.b[1] - f.a[1]) * u + Math.sin(u * Math.PI) * 2.2, f.a[2] + (f.b[2] - f.a[2]) * u); if (u >= 1) hitMan(); }
    else if (S.ph === "back") { S.t -= dt; if (S.t <= 0 && !S.flyB) { const m = S.backFrom; S.flyB = { t: 0, d: .6, a: [m.x, 2, m.z - .6], b: [W.p.pos.x, 1.4, W.p.pos.z + .2] }; }
      if (S.flyB) { const f = S.flyB; f.t += dt / f.d; const u = Math.min(1, f.t); S.back.position.set(f.a[0] + (f.b[0] - f.a[0]) * u, f.a[1] + (f.b[1] - f.a[1]) * u + Math.sin(u * Math.PI) * 1.8, f.a[2] + (f.b[2] - f.a[2]) * u);
        if (u >= 1) { S.flyB = null; S.back.position.y = -9; sparkle3(W.p.pos.x, 1.4, W.p.pos.z, "#FFFFFF", 12); W.av.hitT = .55; W.shake = .2; flash3D("fall"); S.ph = "after"; S.t = 1.4; } } }
    else if (S.ph === "after") { S.t -= dt; if (S.t <= 0) { S.round++; S.men.forEach(m => m.ring.material.color.copy(lin(LANE_C[m.i]))); if (S.round >= S.rounds) { qp.hidden = true; return obbyFinish(); } ask(); } }
  }
  function anim(dt, now) {
    const S = W.sn; if (!S) return;
    S.men.forEach(m => { if (!m.g.visible) return; const sway = (W.k >= 6 ? Math.sin(now * .9 + m.ph) * .6 : 0); m.g.position.set(m.x + sway, 0, m.z);
      if (m.hp <= 0) { const s = Math.max(0, m.g.scale.x - dt * 2.4); m.g.scale.set(s, s, s); } else { m.g.rotation.z = Math.sin(now * 2 + m.ph) * .04; }
      const sel = S.ph === "aim" && m.i === S.sel; m.ring.scale.setScalar(sel ? 1.15 + Math.sin(now * 8) * .08 : .85); m.ring.material.opacity = sel ? 1 : .55; m.lab.position.y = 3.3 + (sel ? Math.sin(now * 5) * .12 : 0); });
    const p = W.p.pos; if (W.flakes) W.flakes(now, p.x, p.z + 6);
    W.p.face = Math.atan2((S.men[S.sel] ? S.men[S.sel].x : 0) - p.x, DIST - p.z) * .6;
  }
  /* автопілот для тестів: вибирає правильного (good) чи хибного сніговика */
  function autopilot(good) { return S => good ? S.Q.cor : (S.Q.cor + 1) % S.n; }
  window.MG_SNOW = { build, tick, anim, autopilot };
})();
