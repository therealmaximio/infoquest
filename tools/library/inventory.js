// ІнфоКвест: інвентаризація всіх 3D-моделей гри -> assets/library/inventory.json
// Запуск: node tools/library/inventory.js
// Обходить IQA в index.html та всі iqa_*.js, рахує трикутники за рівнями деталізації,
// розміри, текстури й шукає, де id моделі згадується в коді гри (index.html без даних, mg_*.js).
const fs = require('fs'), vm = require('vm'), path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const isMesh = v => v && typeof v === 'object' && v.tris !== undefined && v.pos !== undefined;
const models = {};                                   // ключ: пакет|id

function add(pack, id, lod, g, extra) {
  id = id.replace(/^(outfits\/\w+)\/\w+$/, '$1');     // костюм = одна модель із 5 частин
  const m = models[pack + '|' + id] || (models[pack + '|' + id] = { id, pack, tris: [0, 0, 0], parts: 0, tex: [], box: null, ...extra });
  m.tris[lod] += g.tris;
  if (lod === Math.min(...[0, 1, 2].filter(k => m.tris[k]))) m.parts += 0;
  for (const t of g.mats || []) if (t && t.map && !m.tex.includes(t.map)) m.tex.push(t.map);
  if (g.box && (!m.boxLod || lod <= m.boxLod.lod)) {   // габарити найдетальнішого рівня (обʼєднання частин)
    const b = m.boxLod && m.boxLod.lod === lod ? m.box : null;
    m.box = b ? [0, 1, 2].map(k => Math.min(b[k], g.box[k])).concat([3, 4, 5].map(k => Math.max(b[k], g.box[k]))) : g.box.slice();
    m.boxLod = { lod };
  }
  if (g.col) m.col = g.col.length;
}

// Обхід: меш на шляху; токени '0'/'1'/'2' — рівень, індекси масивів, 'g', 'lod', 'm', 'list' — службові
function walk(pack, v, toks, lod, dflt) {
  if (isMesh(v)) {
    const id = toks.filter(t => !/^(g|lod|m|list|parts|\d+)$/.test(t)).join('/') || dflt;
    const base = v.lv || lod || 0;
    add(pack, id, base, v);
    for (const k in v.lod || {}) add(pack, id, +k, v.lod[k]);
    return;
  }
  if (!v || typeof v !== 'object') return;
  if (Array.isArray(v)) {                             // костюми й шапки: масив [LOD0, LOD1, LOD2]
    const lods = v.length <= 3 && isMesh(v[0]) && (toks.includes('parts') || toks[toks.length - 1] === 'lod');
    v.forEach((x, i) => walk(pack, x, toks, lods ? i : lod, dflt));
    return;
  }
  for (const k in v) {
    if (/^tex[SH]?$/.test(k)) continue;
    const isLod = /^[012]$/.test(k) && (toks.includes('lod') || Object.keys(v).every(x => /^[012]$/.test(x)));
    walk(pack, v[k], toks.concat(isLod ? [] : [k]), isLod ? +k : lod, dflt);
  }
}

// 1) вбудований пакет IQA
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const a = html.indexOf('/*IQA-BEGIN*/') + 13;
const IQA = JSON.parse(html.slice(a, html.indexOf('/*IQA-END*/', a)));
walk('index.html (IQA)', IQA.m, [], 0, 'IQA');

// 2) окремі файли
for (const f of fs.readdirSync(ROOT).filter(f => /^iqa_.*\.js$/.test(f) && f !== 'iqa_anim.js')) {
  const w = {};
  vm.runInNewContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), { window: w });
  for (const k in w) {
    let v = w[k];
    if (typeof v === 'string') v = JSON.parse(v);
    if (f === 'iqa_td_field.js') {                    // сирі масиви, без LOD
      for (const id in v) if (v[id].pos) models[f + '|' + id] = { id, pack: f, tris: [v[id].pos.length / 9, 0, 0], tex: ['atlas'], box: null };
      continue;
    }
    if (f === 'iqa_lod0.js' || f === 'iqa_lod1.js') {  // рівні до моделей IQA
      const L = f === 'iqa_lod0.js' ? 0 : 1;
      for (const id in v.m) { const m = models['index.html (IQA)|' + id]; if (m) { if (!m.hi) { m.tris = [0, 0, m.tris[0]]; m.hi = []; }   // вшитий у index.html рівень — найпростіший (слабкі ПК)
        m.tris[L] = v.m[id].tris; m.hi.push(f); if (L === 0) m.box = v.m[id].box; } else add(f, id, L, v.m[id]); }
      continue;
    }
    walk(f, v, [], 0, k.replace(/_SRC$/, ''));
    for (const id in v.list || {}) models[f + '|' + id].biome = v.list[id].biome;
  }
}

// 3) де згадується в коді: index.html без гігантських рядків даних + mg_*.js
const code = { 'index.html': html.split('\n').map(l => l.length > 20000 ? '' : l) };
for (const f of fs.readdirSync(ROOT).filter(f => /^mg_.*\.js$/.test(f) && !/_data\.js$/.test(f))) code[f] = fs.readFileSync(path.join(ROOT, f), 'utf8').split('\n');
for (const m of Object.values(models)) {
  const leaf = m.id.split('/').pop();
  const re = new RegExp('[\'"`]' + leaf.replace(/[^\w-]/g, '.') + '[\'"`]');
  m.refs = [];
  const find = r => { for (const f in code) code[f].forEach((l, i) => { if (r.test(l)) m.refs.push(f + ':' + (i + 1)); }); return m.refs.length; };
  if (!find(re)) {                                    // id складається в коді з частин: "Lookout_" + тема, xmMesh("snowball"), D.props.Trampoline
    const Q = '[\'"`]', t = leaf.split('_'), tries = [];
    const kit = /^(XM|OB|OBK|FR)_/.test(leaf);         // у наборів KayKit/Kenney сам префікс набору нічого не доводить
    for (let k = t.length - 1; k >= (kit ? 2 : 1); k--) tries.push(Q + t.slice(0, k).join('_') + '_' + Q + '\\s*\\+');
    for (let k = 1; k < t.length; k++) tries.push('\\+\\s*' + Q + '_' + t.slice(k).join('_') + Q);
    if (kit) tries.unshift('mesh\\(' + Q + t.slice(1).join('_') + Q);
    else tries.push('\\.' + leaf + '\\b');
    for (const r of tries) if (r.length > 9 && find(new RegExp(r))) { m.built = true; break; }
  }
  if (!m.refs.length && /^(BIT$|outfits\/)/.test(m.id) && find(m.id === 'BIT' ? /BIT_SRC/ : /OUTFITS_SRC/)) m.built = true;   // перебираються цілим пакетом
  m.size = m.box ? [0, 1, 2].map(k => +(m.box[k + 3] - m.box[k]).toFixed(2)) : null;   // Ш×В×Г у метрах гри
  delete m.box; delete m.boxLod; delete m.parts;
}

// 4) категорія, острів/режим, вихідник
const CATS = [['trees', 'Деревья и растения'], ['school_out', 'Школа снаружи (центральный остров)'], ['school_in', 'Школа внутри (классы, клуб)'],
  ['islands', 'Декорации островов'], ['kart', 'Картинг'], ['obby', 'Паркур / обби'], ['chars', 'Боссы и персонажи'], ['animals', 'Животные'],
  ['holiday', 'Праздничные'], ['other', 'Прочее (мини-игры)']];
const ISL = { Nordic: 'Зима', Japanese: 'Сакура', Desert: 'Пустыня', Ancient: 'Античный', School: 'Центр', nordic: 'Зима', japan: 'Сакура', desert: 'Пустыня', ancient: 'Античный', school: 'Центр' };
const SRC_TEX = { T_Ancient_Props: 'ancient_props.py', T_AncientTemple: 'ancient_temple.py', T_AncientTholos: 'ancient_tholos.py', T_Desert_Props: 'desert_props.py',
  T_DesertAdobe: 'desert_adobe_house.py', T_DesertDomeHut: 'desert_dome_hut.py', T_Japanese_Props: 'japanese_props.py', T_JapanesePagoda: 'japanese_pagoda.py',
  T_JapaneseHouse: 'japanese_tea_house.py', T_Nordic_Props: 'nordic_props.py', T_SnowyHouse: 'nordic_house.py', T_School_Props: 'school_props.py', T_School_Buildings: 'school_buildings.py' };
const PACK = {   // пакет -> [категорія, режим, вихідник]
  'iqa_club.js': ['school_in', 'тайкун «Комп\'ютерний клуб»', 'нет в репозитории (Game asset)'],
  'iqa_kart.js': ['kart', 'мини-игра «Картинг»', 'assets/incoming/Kart/kart_models.py'],
  'iqa_obby.js': ['obby', 'паркур / обби, 5 тем палитры', 'tools/build_obby_pack.py (GLB KayKit/Kenney вне репозитория)'],
  'iqa_forest.js': ['trees', 'картинг и мапы, 5 тем палитры', 'tools/build_obby_pack.py (GLB KayKit Forest вне репозитория)'],
  'iqa_outfits.js': ['chars', 'костюмы Біта (магазин)', 'tools/build_outfits_pack.py (KayKit Adventurers вне репозитория)'],
  'iqa_bit.js': ['chars', 'Біт и его шапки', 'нет в репозитории (Game asset)'],
  'iqa_bosses.js': ['chars', 'бой с боссом', 'нет в репозитории (Game asset)'],
  'iqa_animals.js': ['animals', '', 'нет в репозитории (Game asset)'],
  'iqa_newyear.js': ['holiday', 'Центр, новогодний двор', 'нет в репозитории (Game asset)'],
  'iqa_xmas.js': ['holiday', 'мини-игры «Поїзд» и «Сніжки»', 'assets/src/kaykit_xmas.py + tools/xmas_pack.py (GLB KayKit вне репозитория)'],
  'iqa_world.js': ['islands', 'все острова', 'нет в репозитории (Game asset)'],
  'iqa_td_field.js': ['other', '«Захисти сервер 3D»', 'Kenney Tower Defense Kit (E:\\3D\\3D)'],
};
const TREES = /Tree|Bush|Grass|Cactus|Palm|Cypress|BambooGrove/;
for (const m of Object.values(models)) {
  const leaf = m.id.split('/').pop(), t = (m.tex[0] || '').replace(/_BaseColor$/, '');
  if (PACK[m.pack]) [m.cat, m.where, m.src] = PACK[m.pack];
  else {                                             // IQA в index.html
    m.src = SRC_TEX[t] ? 'assets/src/' + (leaf === 'PlainBambooFence' ? 'japanese_fence_plain.py' : SRC_TEX[t]) : 'tools/kenney_import.py (GLB Kenney, E:\\3D\\3D)';
    m.where = /School/.test(t) ? 'Центр' : /Nordic|Snowy/.test(t) ? 'Зима' : /Japanese/.test(t) ? 'Сакура' : /Desert/.test(t) ? 'Пустыня' : /Ancient/.test(t) ? 'Античный'
      : /^K_TreeSnow/.test(leaf) ? 'Зима' : /^K_(Lantern|RockTall)/.test(leaf) ? 'мапы (glass / zones / words)' : 'Центр, новогодний двор';
    m.cat = TREES.test(leaf) ? 'trees' : /^K_(Lantern|RockTall)/.test(leaf) ? 'islands' : /^K_/.test(leaf) ? 'holiday' : m.where === 'Центр' ? 'school_out' : 'islands';
  }
  if (m.pack === 'iqa_forest.js' && /Rock/.test(leaf)) m.cat = 'islands';
  if (m.pack === 'iqa_animals.js') { if (m.id.startsWith('props/')) { m.cat = 'obby'; m.where = 'паркур мап'; } else m.where = ISL[m.biome] || m.biome || ''; }
  if (m.pack === 'iqa_bosses.js' && /Tower|Mailbox|Horse|^Gate_/.test(leaf)) { m.cat = 'islands'; m.where = ISL[leaf.split('_')[1]] || { GlitchTower: 'Зима', SpamMailbox: 'Сакура', TrojanHorse: 'Пустыня' }[leaf]; }
  if (m.pack === 'iqa_world.js' && /^(Lookout|Rock)_/.test(leaf)) m.where = ISL[leaf.split('_')[1]];
  if (m.pack === 'iqa_world.js' && /Chest|Checkpoint/.test(leaf)) m.cat = 'obby';
}
const out = Object.values(models).sort((x, y) => (x.pack + x.id).localeCompare(y.pack + y.id));
fs.writeFileSync(path.join(ROOT, 'assets/library/inventory.json'), JSON.stringify(out, null, 1));

// 5) таблиці каталогу -> docs/katalog-modeley.md між мітками (текст навколо пишеться вручну)
const num = n => n ? String(n) : '—';
let md = '| Категория | Моделей | Стоят в игре | Треугольников LOD0 / LOD1 / LOD2 |\n|---|---|---|---|\n';
for (const [k, title] of CATS) {
  const L = out.filter(m => m.cat === k);
  md += `| ${title} | ${L.length} | ${L.filter(m => m.refs.length).length} | ${[0, 1, 2].map(i => L.reduce((s, m) => s + m.tris[i], 0)).join(' / ')} |\n`;
}
md += `| **Всего** | **${out.length}** | **${out.filter(m => m.refs.length).length}** | |\n`;
for (const [k, title] of CATS) {
  const L = out.filter(m => m.cat === k).sort((x, y) => (x.where + x.pack + x.id).localeCompare(y.where + y.pack + y.id));
  md += `\n### ${title}\n\n| id | Пакет | Остров / режим | Треуг. LOD0 / 1 / 2 | Размер Ш×В×Г, м | В игре | Исходник |\n|---|---|---|---|---|---|---|\n`;
  for (const m of L) md += `| \`${m.id}\` | ${m.pack.replace('index.html (IQA)', 'IQA').replace(m.hi ? /$/ : /^$/, ' + lod0/1')} | ${m.where} | ${m.tris.map(num).join(' / ')} | ${m.size ? m.size.join(' × ') : '—'} | ${m.refs.length ? (m.built ? '✔ (id собирается в коде) ' : '✔ ') + m.refs[0] : '✖ не используется'} | ${m.src} |\n`;
}
const doc = path.join(ROOT, 'docs/katalog-modeley.md'), A = '<!-- TABLES:BEGIN -->', B = '<!-- TABLES:END -->';
let text = fs.existsSync(doc) ? fs.readFileSync(doc, 'utf8') : `# Каталог 3D-моделей ІнфоКвеста\n\n${A}\n${B}\n`;
text = text.slice(0, text.indexOf(A) + A.length) + '\n' + md + text.slice(text.indexOf(B));
fs.writeFileSync(doc, text);
const byPack = {};
for (const m of out) { const p = byPack[m.pack] || (byPack[m.pack] = { n: 0, t: [0, 0, 0], used: 0 }); p.n++; m.tris.forEach((t, k) => p.t[k] += t); if (m.refs.length) p.used++; }
console.table(byPack);
console.log('усього моделей:', out.length);
