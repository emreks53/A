// Olay/zaman denetimi: node tools/lint.js
// - Her sahnenin events listesi (sahne-yerel değil, MUTLAK saniye) kelime manası pencerelerine düşmemeli.
// - İki bağımsız ana olay arası >= 1.0 sn (aynı grup içindeki kademeli adımlar 'grp' alanıyla işaretlenir).
// - Dakikadaki olay sayısı raporlanır (hedef 25–30).
'use strict';
const fs = require('fs'), path = require('path');
const { SCENES } = require('../timeline');
const M = JSON.parse(fs.readFileSync(path.join(__dirname, '../../manalar.json'), 'utf8'));
const WIN = M.map(m => [m.giris - 0.4, m.giris + 0.8, m.mana]);
let all = [], bad = 0;
for (const s of SCENES) {
  const f = path.join(__dirname, '..', s.file);
  if (!fs.existsSync(f)) { console.log(`${s.id}: dosya yok`); continue; }
  const mod = require(f);
  const ev = (mod.events || []).map(e => Object.assign({ sid: s.id }, e));
  if (!ev.some(e => e.k === 'cut') && s.id !== 'S17') console.log(`${s.id}: UYARI 'cut' olayı yok (t=${s.t0})`);
  for (const e of ev) {
    if (e.t < s.t0 - 1e-6 || e.t >= s.t1) { console.log(`${s.id}: HATA olay sahne dışında t=${e.t}`); bad++; }
    for (const [a, b, mana] of WIN) if (e.t > a && e.t < b && !e.cont) { console.log(`${s.id}: HATA olay ${e.t} (${e.k}) "${mana}" penceresinde [${a.toFixed(2)}, ${b.toFixed(2)}]`); bad++; }
  }
  all.push(...ev);
}
all.sort((a, b) => a.t - b.t);
const main = all.filter(e => !e.grpStep);
for (let i = 1; i < main.length; i++) if (main[i].t - main[i - 1].t < 1.0 - 1e-6) { console.log(`HATA aralık < 1 sn: ${main[i - 1].sid}@${main[i - 1].t} (${main[i - 1].k}) -> ${main[i].sid}@${main[i].t} (${main[i].k})`); bad++; }
const narr = main.filter(e => e.t < 112.6);
console.log(`ana olay: ${narr.length} / 112.6 sn = ${(narr.length / 112.6 * 60).toFixed(1)} /dk  (hedef 25–30)`);
console.log(bad ? `${bad} sorun` : 'temiz');
