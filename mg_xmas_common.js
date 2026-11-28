/* ІнфоКвест HD · спільне для новорічних міні-ігор (K-NY): моделі KayKit Holiday з iqa_xmas.js і новорічна сцена.
   Моделі додаються в IQA.m під id XM_<ім'я>; xmMesh() — окремий меш (рухомі речі), iqaPut()+iqaFlush() — нерухомий декор. */
(function () {
  function xmReady() {
    if (window.XMAS_OK) return true; if (!window.XMAS_SRC) return false;
    try { const D = JSON.parse(window.XMAS_SRC); Object.assign(IQA.tex, D.tex); Object.assign(IQA.m, D.m); window.XMAS_OK = true; } catch (e) { return false; }
    window.XMAS_SRC = null; return true;
  }
  function xmMesh(id, x, y, z, ry, s) {
    const A = IQA.m["XM_" + id]; if (!A) return null; const mat = A.mats.length > 1 ? A.mats.map(q => iqaMat(q)) : iqaMat(A.mats[0]); const m = new THREE.Mesh(iqaGeo("XM_" + id), mat); m.castShadow = true; m.receiveShadow = true;
    m.position.set(x || 0, y || 0, z || 0); m.rotation.y = ry || 0; m.scale.setScalar(s || 1); W.scene.add(m); return m;
  }
  /* зимова поляна: тема «зимова гора», сніг, ялинки HD і KayKit, ліхтарі; seed — для розстановки */
  function xmScene(R, seed) {
    themeApply("winter"); xmReady(); const rng = seeded(seed);
    box3(0, -.5, 0, 600, 1, 600, null, "solid");
    const g = new THREE.Mesh(new THREE.CircleGeometry(260, 48).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ color: lin("#F4F9FF") })); g.position.y = -.01; g.receiveShadow = true; W.scene.add(g);
    const trees = []; for (let t = 0; t < 400 && trees.length < [5, 10, 22, 36][Math.max(-1, Math.min(2, W.tier)) + 1]; t++) { const a = rng() * Math.PI * 2, r = R + 6 + rng() * 36; trees.push([Math.cos(a) * r, Math.sin(a) * r, .9 + rng() * .9, rng() * 6.28]); }
    trees.forEach(([x, z, s, ry]) => iqaPut("XM_christmas_tree", x, 0, z, ry, s * 1.6));
    W.flakes = (() => { const N = W.tier < 0 ? 0 : W.tier ? 260 : 120; if (!N) return null; const pos = new Float32Array(N * 3), gg = new THREE.BufferGeometry(), q = []; gg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      for (let i = 0; i < N; i++) q.push([(rng() - .5) * 60, (rng() - .5) * 60, .8 + rng() * .8, rng() * 12]);
      const pts = new THREE.Points(gg, new THREE.PointsMaterial({ map: W.dotTex, color: 0xFFFFFF, size: .35, transparent: true, depthWrite: false })); pts.frustumCulled = false; W.scene.add(pts);
      return (now, cx, cz) => { for (let i = 0; i < N; i++) { const o = q[i], t = (now * o[2] + o[3]) % 12; pos[i * 3] = cx + o[0] + Math.sin(now + o[3]) * .6; pos[i * 3 + 1] = 11 - t; pos[i * 3 + 2] = cz + o[1]; } gg.attributes.position.needsUpdate = true; }; })();
    return rng;
  }
  window.XMAS = { ready: xmReady, mesh: xmMesh, scene: xmScene };
})();
