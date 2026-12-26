// Puts practice_content.js and the lesson-page vocabulary into practice/index.html.   node _build/build_practice.js
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..'), app = path.join(root, 'practice', 'index.html');
const C = require('./practice_content.js');
let src = fs.readFileSync(app, 'utf8');

// append-only check: published items must keep their position
const old = n => { const m = src.match(new RegExp('const ' + n + ' = (\\[[\\s\\S]*?\\n\\]);')); return m ? new Function('return ' + m[1])() : []; };
const sig = { BUILD: x => x.s, CHOICE: x => x.s, SOUND: x => x.p.join('/') };
for (const n in sig) old(n).forEach((x, i) => { if (!C[n][i] || sig[n](C[n][i]) !== sig[n](x)) throw Error(`${n}[${i}] moved or changed: "${sig[n](x)}". Add new items at the end.`); });

// content checks
C.BUILD.forEach(b => { (b.alt || []).forEach(a => { const k = s => s.toLowerCase().replace(/[.?!,]/g, '').split(' ').sort().join(' '); if (k(a) !== k(b.s)) throw Error('alt uses other words: ' + a); }); });
C.CHOICE.forEach(c => { if (!c.s.includes('___') || !c.s.includes(c.clue) || c.o.length !== 2 || c.o.includes(c.a) || !c.o.every(o => c.why[o])) throw Error('check choice: ' + c.s); });

// words from the lesson pages
const pages = fs.readdirSync(root).filter(f => /^lesson-\d\d\.html$/.test(f)).map(f => [+f.slice(7, 9), f]);
const latest = +fs.readFileSync(path.join(root, 'index.html'), 'utf8').match(/lessonNumber"?: "Lesson (\d+)/)[1];
pages.push([latest, 'index.html']);
const vocab = {};
for (const [n, f] of pages) {
  const s = fs.readFileSync(path.join(root, f), 'utf8'), i = s.indexOf('const VOCAB_DB = ') + 17;
  const j = s.slice(i).search(/\};\s*\n/) + i + 1;
  vocab[n] = Object.values(new Function('return ' + s.slice(i, j))());
}
const wm = src.match(/\/\*WORDS\*\/([\s\S]*?)\/\*END\*\//), words = JSON.parse(wm[1]), seen = new Set(words.map(w => w[0].toLowerCase()));
const had = words.length, plain = h => String(h).replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&#39;|&rsquo;/g, "'").trim();
for (const n of Object.keys(C.WORDS_PICK).map(Number).sort((a, b) => b - a)) for (const w of C.WORDS_PICK[n]) {
  const v = (vocab[n] || []).find(x => x.word === w);
  if (!v) { console.log(`NOT FOUND in lesson ${n}: ${w}`); continue; }
  if (seen.has(w.toLowerCase())) continue;
  seen.add(w.toLowerCase());
  const ko = plain(v.l1).replace(/^🇰🇷\s*/, '');
  if (!/[가-힣]/.test(ko)) throw Error('no Korean: ' + w + ' ' + ko);
  words.push([w, v.pos, plain(v.def), '', ko, v.cat, n]);
}
const list = a => '[\n' + a.map(x => '  ' + JSON.stringify(x)).join(',\n') + '\n]';
const L = C.LESSON;
const data = `/*DATA*/
const BUILD = ${list(C.BUILD)};
const CHOICE = ${list(C.CHOICE)};
const SOUND = ${list(C.SOUND)};
const WORDS_RAW = /*WORDS*/${JSON.stringify(words)}/*END*/;
const WRITE_PROMPTS = ${list(C.WRITE_PROMPTS)};
const LESSON = { n: ${L.n}, title: '${L.title}', desc: ${JSON.stringify(L.desc)} };
/*ENDDATA*/`.replace(/<\//g, '<\\/');
src = src.replace(/\/\*DATA\*\/[\s\S]*?\/\*ENDDATA\*\//, () => data);
fs.writeFileSync(app, src);
console.log(`${C.BUILD.length} sentences, ${C.CHOICE.length} choices, ${C.SOUND.length} sound pairs, ${words.length} words (${words.length - had} new), ${C.BUILD.filter(b => b.e).length} expressions`);
