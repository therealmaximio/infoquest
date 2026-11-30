// ІнфоКвест: таблиця моделей набору з пакета assets/library/<набір>/<набір>.json -> markdown у stdout
// Запуск: node tools/library/set_report.js classroom
const d = require(require('path').resolve(__dirname, '../../assets/library', process.argv[2], process.argv[2] + '.json'));
const hq = (d.hq || {}).m || {};
console.log('| id у грі | Трик. LOD0 / 1 / 2 | Розмір Ш×В×Г, м | Колізії |\n|---|---|---|---|');
let sum = [0, 0, 0];
for (const [id, m] of Object.entries(d.m)) {
  const L = hq[id] ? [hq[id].tris, m.tris, (m.lod || {})[2] && m.lod[2].tris] : [m.tris, (m.lod || {})[1] && m.lod[1].tris, (m.lod || {})[2] && m.lod[2].tris];
  const b = (hq[id] || m).box;
  L.forEach((t, k) => sum[k] += t || L[0]);                  // модель без LOD рахується на всіх рівнях
  console.log(`| \`${id}\` | ${L.map(t => t || '—').join(' / ')} | ${[0, 1, 2].map(k => (b[k + 3] - b[k]).toFixed(2)).join(' × ')} | ${m.col ? m.col.length + ' кор.' : '—'} |`);
}
console.log(`| **Усього: ${Object.keys(d.m).length}** | **${sum.join(' / ')}** | | |`);
