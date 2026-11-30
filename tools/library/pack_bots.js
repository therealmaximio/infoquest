// ІнфоКвест: пакет NPC-роботів для гри — iqa_bots.js (window.BOTS_SRC) з assets/library/bots/bots.json.
// Запуск із кореня репозиторію: node tools/library/pack_bots.js. Голови (_Head) у гру не йдуть: у NPC рідна голова Біта.
const fs=require('fs');const J=JSON.parse(fs.readFileSync('assets/library/bots/bots.json','utf8'));
for(const k of Object.keys(J.m)) if(/_Head$/.test(k)) delete J.m[k];
const KD=JSON.parse(fs.readFileSync('assets/library/kids/kids.json','utf8'));Object.assign(J.tex,KD.tex);   // люди (набір Kids) — з головами, атлас свій
const need=['Body','ArmL','ArmR','LegL','LegR','Hat'],names=[...new Set(Object.keys(J.m).map(k=>k.split('_')[1]))];
Object.assign(J.m,KD.m);
for(const n of names) for(const p of need) if(!J.m['Bots_'+n+'_'+p]) throw new Error('немає Bots_'+n+'_'+p);
fs.writeFileSync('iqa_bots.js','window.BOTS_SRC='+JSON.stringify(JSON.stringify({tex:J.tex,m:J.m}))+';\n'+fs.readFileSync('sq_extra.js','utf8'));   // доручення в тому самому файлі: збірки Windows і Android беруть лише iqa_*.js і mg_*.js
console.log('iqa_bots.js: '+names.length+' роботів, '+Object.keys(J.m).length+' моделей, '+Math.round(fs.statSync('iqa_bots.js').size/1024)+' КБ');
