// ІнфоКвест: моделі островів із бібліотеки для гри — iqa_isles.js (window.IQA_ISLES = { NordicIsle, SakuraIsle, DesertIsle, AncientIsle, Yard, Hall }).
// Запуск із кореня репозиторію: node tools/library/pack_isles.js. Беруться лише моделі, названі в index.html (рядки "<Набір>Isle_<Модель>").
const fs=require('fs');
const html=fs.readFileSync('index.html','utf8'),used=new Set([...html.matchAll(/"((?:(?:Nordic|Sakura|Desert|Ancient)Isle|Yard|Track)_[A-Za-z_]+|Hall_Bench|KartPark_BonusCapsule)"/g)].map(m=>m[1]));
if(!used.size) throw new Error('у index.html немає моделей островів');
const out={};let n=0;
for(const key of ['NordicIsle','SakuraIsle','DesertIsle','AncientIsle','Yard','Hall','Track','KartPark']){
  const f=key.toLowerCase(),J=JSON.parse(fs.readFileSync(`assets/library/${f}/${f}.json`,'utf8')),m={};
  for(const id of Object.keys(J.m)) if(used.has(id)){m[id]=J.m[id];used.delete(id);n++;}
  out[key]={tex:J.tex,texS:J.texS,m};
}
if(used.size) throw new Error('немає моделей у бібліотеці: '+[...used].join(', '));
fs.writeFileSync('iqa_isles.js','window.IQA_ISLES='+JSON.stringify(out)+';\n');
console.log('iqa_isles.js: '+n+' моделей, '+Math.round(fs.statSync('iqa_isles.js').size/1024)+' КБ');
