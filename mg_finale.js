/* ІнфоКвест HD · фінальна катсцена 3D-режимів і діалоги в новому стилі (темний синьо-фіолетовий інтерфейс).
   MG_FINALE.show(o, next) — Біт гравця (його колір, шапка, костюм) піднімає кубок, над кубком злітають зароблені зірки,
   праворуч (на телефоні — знизу) панель результатів. «Далі» викликає next() — звичну докладну сторінку результату.
   o = { kick, title, sub, stars 0–3, rows: [[підпис, значення, колір]], rec, xp, coins }.
   Діалоги: шар поверх #w3dlg — стиль, портрет у рамці, плашка імені, текст по літерах (клік або пробіл — показати одразу). */
(function () {
  const CSS = `
#w3d.fin-on > :not(canvas):not(.fin){display:none!important}
#w3d.fin-on{background:#12122B}
.fin{position:absolute;inset:0;display:flex;justify-content:flex-end;align-items:center;padding:max(16px,env(safe-area-inset-top,0px)) max(20px,env(safe-area-inset-right,0px)) 16px 16px;pointer-events:none;color:#fff;font-family:var(--body)}
.fin-card{pointer-events:auto;width:min(420px,44vw);max-height:100%;overflow:auto;background:linear-gradient(180deg,#22224F,#16163A);border:1px solid rgba(255,255,255,.16);border-radius:16px;padding:20px;box-shadow:0 22px 60px rgba(0,0,0,.5);display:grid;gap:14px;opacity:0;transform:translateX(40px);transition:opacity .35s ease-out,transform .45s cubic-bezier(.16,1,.3,1)}
.fin.in .fin-card{opacity:1;transform:none}
.fin-chips{display:flex;gap:8px;flex-wrap:wrap}
.fin-chip{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:999px;padding:5px 12px;font-weight:900;font-size:13px;white-space:nowrap}
.fin-chip svg{width:16px;height:16px;color:#FFB03B}.fin-chip small{color:#A8A9D4;font-weight:800}
.fin-kick{color:#A8A9D4;font-size:12px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}
.fin-kick::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:#3DDC84;margin-right:8px}
.fin h2{margin:0;font-family:var(--display);font-weight:800;font-size:clamp(22px,2.6vw,30px);line-height:1.15;text-wrap:balance}
.fin-stars{display:flex;gap:10px}
.fin-stars svg{width:46px;height:46px;color:#3A3A6E;transition:color .2s,transform .4s cubic-bezier(.34,1.56,.64,1),filter .2s}
.fin-stars svg.on{color:#FFC93D;transform:scale(1.12) rotate(-6deg);filter:drop-shadow(0 0 10px rgba(255,201,61,.6))}
.fin-rows{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.fin-row{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);border-left:4px solid var(--c,#7C6CF2);border-radius:12px;padding:8px 12px}
.fin-row span{display:block;color:#A8A9D4;font-size:11px;font-weight:900;letter-spacing:.08em;text-transform:uppercase}
.fin-row b{font-family:var(--display);font-size:20px}
.fin-rec{background:rgba(255,201,61,.14);border:1px solid rgba(255,201,61,.5);color:#FFD866;border-radius:12px;padding:8px 12px;font-weight:900;text-align:center}
.fin-rew{display:flex;gap:8px;flex-wrap:wrap;color:#A8A9D4;font-size:13px;align-items:center}
.fin-rew b{color:#fff;background:rgba(124,108,242,.3);border-radius:999px;padding:3px 12px}.fin-rew b.c{background:rgba(255,176,59,.25);color:#FFD866}
.fin-act{display:flex;gap:10px;flex-wrap:wrap}
.fin-btn{flex:1;cursor:pointer;border:0;border-radius:14px;padding:13px 16px;font:900 16px var(--body);color:#fff;background:#2B2B66;box-shadow:0 5px 0 #17173C;transition:transform .07s,box-shadow .07s;margin-bottom:5px;white-space:nowrap}
.fin-btn.g{background:#3DDC84;color:#0B3B22;box-shadow:0 5px 0 #1F9D57;flex:1.5}
.fin-btn:active{transform:translateY(4px);box-shadow:0 1px 0 #17173C}.fin-btn.g:active{box-shadow:0 1px 0 #1F9D57}
.fin-hint{color:#7778A8;font-size:12px;text-align:center}
.fin-skip{position:absolute;left:50%;bottom:18px;transform:translateX(-50%);color:rgba(255,255,255,.55);font-size:13px;font-weight:800;transition:opacity .3s}
.fin.in .fin-skip{opacity:0}
@media (max-width:760px),(orientation:portrait){.fin{align-items:flex-end;justify-content:center;padding:12px}.fin-card{width:100%;max-width:560px;max-height:58%;transform:translateY(40px);padding:14px;gap:10px}.fin-stars svg{width:36px;height:36px}.fin-hint,.fin-skip{display:none}}

/* ---- діалоги 3D у новому стилі ---- */
.w3dlg{background:rgba(10,10,32,.55);--surface:#1D1D45;--sunk:#15153A;--ink:#FFFFFF;--muted:#A8A9D4;--line:rgba(255,255,255,.16);--edge:#0C0C24;--ok-soft:#14402D;--bad-soft:#4A1A2B;--gold-soft:#3A3014;--k-text:#B9B4FF;--k-soft:#2A2A66}
.w3dlg .w3card{background:linear-gradient(180deg,#22224F,#16163A);color:#fff;border:1px solid rgba(255,255,255,.16);border-radius:16px;box-shadow:0 22px 60px rgba(0,0,0,.5)}
.w3dlg .talk{align-items:stretch;gap:14px}
.w3dlg .talk > svg,.w3dlg .talk > .bot,.w3dlg .talk > .boss{width:96px;height:auto;align-self:flex-start;flex:none;background:radial-gradient(circle at 50% 35%,#3A3A86,#23235A);border:1px solid rgba(255,255,255,.18);border-radius:16px;padding:8px;box-sizing:border-box}
.w3dlg .bubble{background:none;border:0;box-shadow:none;padding:2px 0;max-width:none;flex:1;min-width:0}
.w3dlg .bubble::before{display:none}
.w3dlg .w3card .bubble > small:first-child{display:inline-block;background:#6C5CE7;color:#fff;border-radius:999px;padding:3px 12px;letter-spacing:.06em;margin-bottom:6px}
.w3dlg .w3card .bubble b{color:#fff}
.w3dlg .btn{border-radius:14px}
.w3dlg .btn.g{--c:#3DDC84;--ce:#1F9D57;color:#0B3B22}
.w3dlg .btn.ghost{background:#2B2B66;color:#fff;border:0;box-shadow:0 5px 0 #17173C}
.w3dlg .opt{border:0;border-radius:14px;color:#14143A;background:var(--oc);box-shadow:0 5px 0 var(--oe)}
.w3dlg .opt:nth-child(4n+1){--oc:#62C8FA;--oe:#2E90C6}.w3dlg .opt:nth-child(4n+2){--oc:#FFB36B;--oe:#D9822B}.w3dlg .opt:nth-child(4n+3){--oc:#B9A2FF;--oe:#8160E8}.w3dlg .opt:nth-child(4n+4){--oc:#6FE3B0;--oe:#2BA873}
.w3dlg .opt .cap{background:rgba(255,255,255,.55);border-color:transparent;color:#14143A}
.w3dlg .opt:active,.w3dlg .opt:disabled:active{box-shadow:0 5px 0 var(--oe)}
.w3dlg .opt.ok{background:#3DDC84;box-shadow:0 5px 0 #1F9D57;outline:3px solid #fff}.w3dlg .opt.bad{background:#FF7A8A;box-shadow:0 5px 0 #C23C52}
.w3dlg .opt:disabled:not(.ok):not(.bad){opacity:.45}
.w3dlg .w3ex mark{background:rgba(255,255,255,.14);color:#7CF0B0}
.w3dlg .w3card.say{align-self:end;max-width:820px;margin-bottom:max(14px,env(safe-area-inset-bottom,0px));animation:ndUp .28s cubic-bezier(.16,1,.3,1)}
.w3dlg .w3card.say .bubble b{font-family:var(--body);font-weight:800;font-size:clamp(16px,2.2vw,19px);line-height:1.4;min-height:2.8em}
.w3dlg b.nd-typing::after{content:"▍";opacity:.6;animation:ndBlink .7s steps(2) infinite}
@keyframes ndUp{from{opacity:0;transform:translateY(30px)}}@keyframes ndBlink{50%{opacity:0}}
@media (max-width:560px){.w3dlg .talk > svg,.w3dlg .talk > .bot,.w3dlg .talk > .boss{width:64px;padding:5px;border-radius:12px}}`;
  const st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
  const STAR_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 1.8l3.1 6.5 7.1.9-5.2 4.9 1.4 7-6.4-3.5-6.4 3.5 1.4-7L1.8 9.2l7.1-.9z"/></svg>';
  const COLS = ["#FFD43B", "#FF6B6B", "#4DABF7", "#3DDC84", "#B9A2FF", "#FFFFFF"];

  /* розклад катсцени, с: T.cup — кубок іде вгору, T.star + i·T.gap — виліт i-ї зірки, після останньої показуємо кнопки */
  const T = { cup: .8, up: 1.5, panel: 1.3, star: 1.9, gap: .5 };
  const starAt = i => T.star + i * T.gap, endAt = n => (n ? starAt(n - 1) + .7 : T.up + .5);
  const ease = k => { k = Math.min(1, Math.max(0, k)); return 1 - Math.pow(1 - k, 3); };

  function starGeo() {
    const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 + Math.PI / 2, r = i % 2 ? .22 : .5; s[i ? "lineTo" : "moveTo"](Math.cos(a) * r, Math.sin(a) * r); } s.closePath();
    const g = new THREE.ExtrudeGeometry(s, { depth: .16, bevelEnabled: true, bevelSize: .04, bevelThickness: .04, bevelSegments: 1 }); g.translate(0, 0, -.08); return g;
  }
  function trophy() {
    const g = new THREE.Group(), gold = M3("#FFC21A", { emissive: 0x553300, shininess: 90, specular: 0xFFE8A0 }), add = (geo, y, rx, x, rz) => { const m = new THREE.Mesh(geo, gold); m.position.set(x || 0, y, 0); m.rotation.set(rx || 0, 0, rz || 0); g.add(m); };
    add(new THREE.CylinderGeometry(.5, .62, .22, 20), .11); add(new THREE.CylinderGeometry(.14, .2, .6, 12), .5); add(new THREE.SphereGeometry(.62, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), 1.4, Math.PI);
    add(new THREE.TorusGeometry(.26, .06, 8, 14, Math.PI), 1.1, 0, -.62, Math.PI / 2); add(new THREE.TorusGeometry(.26, .06, 8, 14, Math.PI), 1.1, 0, .62, -Math.PI / 2);
    return g;
  }

  function show(o, next) {
    const w0 = W; if (!w0) return next();
    setTimeout(() => { if (W !== w0 || w0.dead) return; try { run(o, next); } catch (e) { console.error(e); cleanup(); next(); } }, 900);   /* 0,9 с — щоб побачити святкування на самому рівні */
  }
  let cleanup = () => {};
  function run(o, next) {
    const w0 = W, host = document.getElementById("w3d"), n = Math.max(0, Math.min(3, o.stars | 0)), low = W.tier < 1;
    cancelAnimationFrame(W.raf); W.paused = true; W.dlg = { done: true };   /* W.dlg глушить ігрові клавіші (E, пробіл) */
    const scene = new THREE.Scene(); scene.background = lin("#12122B"); scene.fog = new THREE.Fog(lin("#12122B"), 14, 30);
    const cam = new THREE.PerspectiveCamera(38, 1, .1, 80);
    scene.add(new THREE.HemisphereLight(lin("#C9C4FF"), lin("#2A2A66"), .75));
    const key = new THREE.DirectionalLight(lin("#FFF1D6"), .85); key.position.set(3, 7, 6); scene.add(key);
    const rim = new THREE.DirectionalLight(lin("#7C6CF2"), .7); rim.position.set(-5, 4, -6); scene.add(rim);
    const mesh = (geo, col, y, opts) => { const m = new THREE.Mesh(geo, M3(col, opts)); m.position.y = y; scene.add(m); return m; };
    mesh(new THREE.CylinderGeometry(9, 9, .1, 40), "#1B1B45", -.05);
    mesh(new THREE.CylinderGeometry(1.9, 2.1, .26, 36), "#2B2B6B", .13); mesh(new THREE.CylinderGeometry(1.55, 1.7, .26, 36), "#3A3A8C", .37);
    mesh(new THREE.CylinderGeometry(1.58, 1.58, .04, 36), "#8E7CFF", .5, { basic: true });
    const glow = fxSprite(W.dotTex, "#7C6CF2", true, .5); glow.position.set(0, 2.2, -1.5); glow.scale.setScalar(9); scene.add(glow);
    const av = makeAvatar(W.k, null, undefined, W.look); av.g.position.y = .5; scene.add(av.g);
    const P = { vx: 0, vy: 0, vz: 0, ground: true, pos: av.g.position };
    const cup = trophy(), hand = new THREE.Vector3(); cup.scale.setScalar(.42); scene.add(cup);
    const cupGlow = fxSprite(W.dotTex, "#FFD54F", true, 0); cupGlow.scale.setScalar(2.6); scene.add(cupGlow);
    const sg = starGeo(), slots = [0, 1, 2].map(i => ({ x: (i - 1) * 1.05, y: 4.6 + (i === 1 ? .28 : 0) }));
    const stars = slots.map((s, i) => { const on = i < n, m = new THREE.Mesh(sg, on ? M3("#FFD23B", { emissive: 0x7A5200, shininess: 80 }) : M3("#34346B")); m.position.set(s.x, s.y, 0); m.scale.setScalar(on ? 0 : .55); scene.add(m); return { m, on, hit: false }; });
    const parts = [], cap = [14, 40, 90, 140][W.tier + 1];
    const conf = (x, y, z, k) => { for (let i = 0; i < (low ? k / 2 : k) && parts.length < cap; i++) { const m = new THREE.Mesh(W.gbox, M3(COLS[i % COLS.length])); m.scale.set(.16, .03, .1); m.position.set(x, y, z); m.rotation.set(Math.random() * 6, Math.random() * 6, 0); scene.add(m); parts.push({ o: m, life: 2 + Math.random(), v: new THREE.Vector3((Math.random() - .5) * 6, 3 + Math.random() * 5, (Math.random() - .5) * 4), g: 7, r: (Math.random() - .5) * 12 }); } };
    const spark = (x, y, z, k) => { for (let i = 0; i < k && parts.length < cap; i++) { const s = fxSprite(W.starTex, "#FFF1B0", true, 1), sc = .3 + Math.random() * .3; s.position.set(x, y, z); s.scale.setScalar(sc); scene.add(s); parts.push({ o: s, life: .6 + Math.random() * .4, v: new THREE.Vector3((Math.random() - .5) * 4, (Math.random() - .2) * 4, (Math.random() - .5) * 2), g: 4, s0: sc }); } };

    /* ---- панель результатів ---- */
    const li = levelInfo(store.get("xp", 0)), str = streakNow(), rows = (o.rows || []).filter(r => r && r[1] !== undefined && r[1] !== null);
    const el = document.createElement("div"); el.className = "fin"; el.setAttribute("role", "dialog"); el.setAttribute("aria-label", "Результат");
    el.innerHTML = `<div class="fin-card">
      <div class="fin-chips">${str ? `<span class="fin-chip">${IC.flame || ""}${str} ${plural(str, ["день", "дні", "днів"])}</span>` : ""}<span class="fin-chip">Рівень ${li.L} <small>· ${store.get("xp", 0)} XP</small></span><span class="fin-chip">${IC.coin || ""}${wallet()}</span></div>
      ${o.kick ? `<div class="fin-kick">${esc(o.kick)}</div>` : ""}<h2>${esc(o.title || "Фініш!")}</h2>${o.sub ? `<div class="fin-kick" style="letter-spacing:.04em;text-transform:none">${esc(o.sub)}</div>` : ""}
      <div class="fin-stars" role="img" aria-label="${n} з 3 зірок">${STAR_SVG.repeat(3)}</div>
      ${rows.length ? `<div class="fin-rows">${rows.map(r => `<div class="fin-row" style="--c:${esc(r[2] || "#7C6CF2")}"><span>${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join("")}</div>` : ""}
      ${o.rec ? `<div class="fin-rec">Новий рекорд!</div>` : ""}
      ${o.xp || o.coins ? `<div class="fin-rew">Нагорода: ${o.xp ? `<b>+${o.xp} XP</b>` : ""}${o.coins ? `<b class="c">+${o.coins} ${plural(o.coins, ["монета", "монети", "монет"])}</b>` : ""}</div>` : ""}
      <div class="fin-act"><button class="fin-btn g" data-fin="next">Далі</button><button class="fin-btn" data-fin="again">Ще раз</button></div>
      <div class="fin-hint">Enter — далі · R — ще раз</div></div><div class="fin-skip">Натисни, щоб пропустити</div>`;
    host.appendChild(el); host.classList.add("fin-on");
    const svgs = el.querySelectorAll(".fin-stars svg");

    let t = 0, last = 0, gone = false, confT = 0;
    const skip = () => { t = Math.max(t, endAt(n)); };
    const fit = () => { const w = innerWidth, h = innerHeight, tall = w <= 760 || h > w; W.renderer.setSize(w, h, false); cam.aspect = w / h; cam.fov = tall ? 50 : 38; if (tall) cam.setViewOffset(w, h, 0, h * .24, w, h); else cam.setViewOffset(w, h, Math.min(430, w * .44) / 2, 0, w, h); cam.updateProjectionMatrix(); };
    const leave = again => { if (gone) return; gone = true; cleanup(); if (again) { stop3D(); open3D("obby"); } else next(); };
    const onKey = e => { if (W !== w0) return; if (e.code === "Space" || e.key === "Enter") { e.preventDefault(); if (t < endAt(n)) skip(); else if (e.key === "Enter") leave(false); } else if (e.code === "KeyR") leave(true); else if (e.key === "Escape") leave(false); };
    const onClick = e => { const b = e.target.closest("[data-fin]"); if (b) leave(b.dataset.fin === "again"); else skip(); };
    addEventListener("keydown", onKey); addEventListener("resize", fit); el.addEventListener("click", onClick); W.canvas.addEventListener("pointerdown", skip);
    cleanup = () => {
      cleanup = () => {}; removeEventListener("keydown", onKey); removeEventListener("resize", fit); w0.canvas.removeEventListener("pointerdown", skip);
      el.remove(); host.classList.remove("fin-on"); w0.dlg = null;
      scene.traverse(q => { if (q.geometry && q.geometry !== w0.gbox) q.geometry.dispose(); if (q.isSprite) q.material.dispose(); });
    };
    W.off.push(() => cleanup());

    function frame(ts) {
      if (W !== w0 || w0.dead || gone) return; W.raf = requestAnimationFrame(frame);
      if (W.tier < 0) { if (ts - (W.lastF || 0) < 31) return; W.lastF = ts; }
      const now = ts / 1000, real = now - (last || now), dt = Math.min(.05, real); last = now; t += Math.min(.4, real);   /* час сцени — справжній: на повільних кадрах вона не тягнеться */ W.uTime.value = now;
      /* Біт: спершу нахиляється по кубок, далі радіє з кубком над головою */
      av.sitK = t < T.cup ? "pickup" : undefined; av.cheer = 9; animAvatar(av, P, dt, now);
      const up = ease((t - T.cup) / (T.up - T.cup));
      /* кубок — у піднятій убік правій руці (просто вгору руки ховає широка голова); ліва радіє за кліпом */
      if (up > 0) av.armR.rotation.set(-.7 * up, 0, (1.95 + Math.sin(now * 5) * .06) * up);
      av.g.updateMatrixWorld(true); hand.set(.24, -.6, .05); av.armR.localToWorld(hand);
      cup.position.set(hand.x * up, .5 + (hand.y - .5) * up, .75 + (hand.z - .75) * up); cup.rotation.y = now * 1.2 * up;
      cupGlow.position.set(cup.position.x, cup.position.y + .55, cup.position.z - .2); cupGlow.material.opacity = .55 * up;
      if (!run.c && up >= 1) { run.c = 1; conf(-1.6, 1, 0, 26); conf(1.6, 1, 0, 26); spark(cup.position.x, cup.position.y + .9, 0, 10); }
      stars.forEach((s, i) => {
        if (!s.on) return; const k = (t - starAt(i)) / .45; if (k <= 0) return;
        if (!s.hit) { s.hit = true; beep(i === n - 1 && n === 3 ? "win" : "coin"); svgs[i].classList.add("on"); }
        const e = ease(k), sl = slots[i]; s.m.position.set(cup.position.x + (sl.x - cup.position.x) * e, cup.position.y + .9 + (sl.y - cup.position.y - .9) * e + Math.sin(now * 2 + i) * .06, 0); s.m.scale.setScalar(.95 * e * (1 + .35 * Math.sin(Math.min(1, k) * Math.PI))); s.m.rotation.y = now * 1.6 + i;
        if (!s.fx && k >= 1) { s.fx = 1; spark(sl.x, sl.y, 0, low ? 4 : 9); }
      });
      stars.forEach((s, i) => { if (!s.on) { s.m.rotation.y = Math.sin(now + i) * .3; s.m.visible = t > T.up; } });
      if (n === 3 && t > endAt(n) && (confT -= dt) <= 0) { confT = 1.4; conf((Math.random() - .5) * 4, 4.5, 0, 12); }
      for (let i = parts.length - 1; i >= 0; i--) { const p = parts[i]; p.life -= dt; if (p.life <= 0) { scene.remove(p.o); if (p.o.isSprite) p.o.material.dispose(); parts.splice(i, 1); continue; } p.v.y -= p.g * dt; p.o.position.addScaledVector(p.v, dt); if (p.o.position.y < .05) { p.o.position.y = .05; p.v.set(0, 0, 0); } if (p.r) { p.o.rotation.x += p.r * dt; p.o.rotation.z += p.r * dt; } else p.o.scale.setScalar(p.s0 * Math.min(1, p.life * 2)); }
      if (t > T.panel) el.classList.add("in");
      const c = ease(t / 1.6); cam.position.set(Math.sin(now * .25) * .35, 4.2 - c * .9, 16 - c * 4.4); cam.lookAt(0, 2.8, 0);
      W.renderer.render(scene, cam);
      if (t >= endAt(n) && !run.f) { run.f = 1; el.classList.add("in"); const b = el.querySelector("[data-fin=next]"); if (b) b.focus(); }
    }
    run.c = run.f = 0; fit(); W.raf = requestAnimationFrame(frame);
  }

  /* ================= діалоги: стиль + текст по літерах ================= */
  let typing = null;
  const typeEnd = () => { if (!typing) return; clearInterval(typing.id); typing.b.textContent = typing.full; typing.b.classList.remove("nd-typing"); typing = null; };
  const isSay = card => !!card.firstElementChild && card.firstElementChild.classList.contains("talk") && !card.querySelector(".opts,.rtiles,.dictl,.sqlist,.achrow,.games,ul,ol") && !card.classList.contains("shop3");
  function enhance(card) {
    typeEnd(); if (!isSay(card)) return; card.classList.add("say");
    const b = card.querySelector(".talk .bubble > b"); if (!b || b.children.length || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const full = b.textContent; if (full.length < 12) return;
    b.setAttribute("aria-label", full); b.textContent = ""; b.classList.add("nd-typing"); let i = 0;
    typing = { b, full, id: setInterval(() => { if (!b.isConnected) return typeEnd(); i += 2; b.textContent = full.slice(0, i); if (i >= full.length) typeEnd(); }, 28) };
  }
  new MutationObserver(() => { const d = document.getElementById("w3dlg"), card = d && !d.hidden && d.querySelector(".w3card"); if (card && !card._nd) { card._nd = 1; enhance(card); } })
    .observe(document.getElementById("app") || document.body, { childList: true, subtree: true });
  /* під час друку: пробіл, Enter або клік показують репліку цілком (і ще не закривають діалог) */
  addEventListener("keydown", e => { if (typing && (e.code === "Space" || e.key === "Enter")) { e.preventDefault(); e.stopImmediatePropagation(); typeEnd(); } }, true);
  addEventListener("click", e => { if (typing && e.target.closest && e.target.closest(".w3card") && !e.target.closest("button,a")) typeEnd(); }, true);

  function selfTest() {
    const ok = (c, m) => { if (!c) throw new Error("MG_FINALE: " + m); };
    ok(starAt(0) > T.up && starAt(2) > starAt(1), "зірки мають вилітати після підняття кубка, по одній");
    ok(endAt(0) < endAt(1) && endAt(3) === starAt(2) + .7, "кінець катсцени залежить від кількості зірок");
    const mk = h => { const c = document.createElement("div"); c.className = "w3card"; c.innerHTML = h; return c; };
    ok(isSay(mk('<div class="talk"><div class="bubble"><b>Привіт</b></div></div>')), "репліка має бути смугою внизу");
    ok(!isSay(mk('<div class="talk"></div><div class="opts"></div>')), "питання з варіантами — картка по центру");
    return "ok";
  }
  window.MG_FINALE = { show, selfTest, T };
})();
