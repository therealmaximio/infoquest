// ІнфоКвест: пакети «смертельної доріжки» для гри з бібліотеки моделей.
// Запуск із кореня репозиторію: node tools/library/pack_deathrun.js
//   assets/library/deathrun/deathrun.json        -> iqa_deathrun.js       (window.DEATHRUN_SRC, рядок JSON — як KART_SRC)
//   assets/library/deathrun/deathrun_course.json -> mg_deathrun_data.js   (window.MG_DATA_DEATHRUN)
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../..'), L = path.join(ROOT, 'assets/library/deathrun');
const pack = fs.readFileSync(path.join(L, 'deathrun.json'), 'utf8');
if (pack.includes("'")) throw new Error("у пакеті є апостроф — рядок у лапках зламається");
fs.writeFileSync(path.join(ROOT, 'iqa_deathrun.js'), "/* ІнфоКвест HD · «смертельна доріжка» (DEATHRUN_SRC) · assets/src/deathrun_props.py, tools/library/pack_deathrun.js */\nwindow.DEATHRUN_SRC='" + pack + "';\n");
const course = JSON.parse(fs.readFileSync(path.join(L, 'deathrun_course.json'), 'utf8'));
fs.writeFileSync(path.join(ROOT, 'mg_deathrun_data.js'), "/* ІнфоКвест HD · дані «смертельної доріжки»: пастки, відтинки, правила · assets/library/deathrun/deathrun_course.json */\nwindow.MG_DATA_DEATHRUN = " + JSON.stringify(course) + ";\n");
for (const f of ['iqa_deathrun.js', 'mg_deathrun_data.js']) console.log(f, Math.round(fs.statSync(path.join(ROOT, f)).size / 1024), 'КБ');
