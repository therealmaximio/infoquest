// ІнфоКвест: оточення траси картингу з бібліотеки — iqa_kartpark.js (window.IQA_KARTPARK = { KartPark, Track }).
// Запуск із кореня репозиторію: node tools/library/pack_kartpark.js. Беруться лише моделі, названі в mg_kart.js.
const fs=require('fs');
const used=new Set([...fs.readFileSync('mg_kart.js','utf8').matchAll(/"((?:KartPark|Track)_[A-Za-z_]+)"/g)].map(m=>m[1]));
if(!used.size) throw new Error('у mg_kart.js немає моделей бібліотеки');
const out={};let n=0;
for(const [key,f] of [['KartPark','kartpark'],['Track','track']]){
  const J=JSON.parse(fs.readFileSync(`assets/library/${f}/${f}.json`,'utf8')),m={};
  for(const id of Object.keys(J.m)) if(used.has(id)){m[id]=J.m[id];used.delete(id);n++;}
  out[key]={tex:J.tex,texS:J.texS,m};
}
if(used.size) throw new Error('немає моделей у бібліотеці: '+[...used].join(', '));
fs.writeFileSync('iqa_kartpark.js','window.IQA_KARTPARK='+JSON.stringify(out)+';\n');
console.log('iqa_kartpark.js: '+n+' моделей, '+Math.round(fs.statSync('iqa_kartpark.js').size/1024)+' КБ');
