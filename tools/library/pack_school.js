// ІнфоКвест: меблі школи з бібліотеки для гри — iqa_school.js (window.IQA_SCHOOL = { Hall, Gym, Classroom }).
// Запуск із кореня репозиторію: node tools/library/pack_school.js. Беруться лише моделі, якими index.html (INT_SWAP) підміняє пакет Interior.
const fs=require('fs');
const html=fs.readFileSync('index.html','utf8'),a=html.indexOf('const INT_SWAP = {'),src=a<0?'':html.slice(a,html.indexOf('};',a));
const used=new Set([...src.matchAll(/"((?:Hall|Gym|Classroom)_[A-Za-z_]+)"/g)].map(m=>m[1]));
if(!used.size) throw new Error('у index.html не знайдено INT_SWAP');
const out={};let n=0;
for(const [key,file] of [['Hall','hall'],['Gym','gym'],['Classroom','classroom']]){
  const J=JSON.parse(fs.readFileSync(`assets/library/${file}/${file}.json`,'utf8')),m={};
  for(const id of Object.keys(J.m)) if(used.has(id)){m[id]=J.m[id];used.delete(id);n++;}
  out[key]={tex:J.tex,texS:J.texS,m};
}
if(used.size) throw new Error('немає моделей у бібліотеці: '+[...used].join(', '));
fs.writeFileSync('iqa_school.js','window.IQA_SCHOOL='+JSON.stringify(out)+';\n');
console.log('iqa_school.js: '+n+' моделей, '+Math.round(fs.statSync('iqa_school.js').size/1024)+' КБ');
