// Mana okunaklılığı: her mananın KENDİ yazı kutusunda (tam genişlik değil) zemini ölçer.
//   node tools/bant.js [S07 ...]   -> sahneye göre süz; boşsa hepsi
// Her mana için görünür olduğu sürede ~0,2 sn aralıkla manasız kare çizer; kutudaki p95 parlaklığa karşı fildişi yazının karşıtlığı (WCAG) ve kutudaki yayılım.
// Hedef: karşıtlık (en kötü an) ≥ 4.6; yayılım (p95−p5 parlaklık, 0–255) ≤ 34. Manaları paralel işler.
'use strict';
const { fork } = require('child_process'), path = require('path');
const { SCENES } = require('../timeline'); const M = require('../../manalar.json');
if (process.env.BW) {
  process.argv = [process.argv[0], process.argv[1], 'none', '--nomana'];
  const C = require('../core'); const { renderFrame } = require('../render');
  const lin = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  const mc = C.createCanvas(8, 8).getContext('2d'); mc.font = '80px CGI500';
  const job = JSON.parse(process.env.BW), out = [];
  for (const i of job) {
    const m = M[i]; const L = C.manaLayout(mc, m.mana); const w = Math.max(...L.map(l => mc.measureText(l.join(' ')).width)), n = L.length;
    const last = 1210 + (n >= 3 ? 44.8 : 0), y0 = Math.round(last - (n - 1) * 89.6 - 62 - 14), y1 = Math.round(last + 24 + 14), x0 = Math.round(540 - w / 2 - 26), x1 = Math.round(540 + w / 2 + 26);
    let worst = 99, wt = 0, sp = 0, st = 0;
    const N = Math.max(3, Math.ceil((m.z - m.a) / 0.2));
    for (let k = 0; k <= N; k++) {
      const t = m.a + 0.06 + (m.z - m.a - 0.12) * k / N; if (t >= 112.6) continue;
      const f = Math.round(t * 30), cv = renderFrame(f / 30, f), d = cv.data(), Y = [], G = [];
      for (let y = y0; y < y1; y += 4) for (let x = x0; x < x1; x += 4) { const q = (y * 1080 + x) * 4; Y.push(0.2126 * lin(d[q]) + 0.7152 * lin(d[q + 1]) + 0.0722 * lin(d[q + 2])); G.push(0.3 * d[q] + 0.59 * d[q + 1] + 0.11 * d[q + 2]); }
      Y.sort((a, b) => a - b); G.sort((a, b) => a - b); const c = (0.955 + 0.05) / (Y[Math.floor(Y.length * 0.95)] + 0.05), s = G[Math.floor(G.length * 0.95)] - G[Math.floor(G.length * 0.05)];
      if (c < worst) { worst = c; wt = t; } if (s > sp) { sp = s; st = t; }
    }
    out.push({ i, worst, wt, sp, st });
  }
  if (process.send) process.send(out, () => process.exit(0)); else { console.log(JSON.stringify(out)); process.exit(0); }
} else {
  const ids = process.argv.slice(2); const sel = M.map((m, i) => i).filter(i => !ids.length || SCENES.some(s => ids.includes(s.id) && M[i].a < s.t1 && M[i].z > s.t0));
  const N = Math.min(4, sel.length); const parts = Array.from({ length: N }, () => []); sel.forEach((i, k) => parts[k % N].push(i));
  Promise.all(parts.map(p => new Promise(res => { const c = fork(__filename, [], { env: Object.assign({}, process.env, { BW: JSON.stringify(p) }), stdio: ['ignore', 'ignore', 'inherit', 'ipc'] }); let r = []; c.on('message', m => { r = m; }); c.on('exit', () => res(r)); }))).then(R => {
    const all = R.flat().sort((a, b) => a.i - b.i); let bad = 0;
    if (all.length !== sel.length) { console.error(`HATA: ${sel.length} manadan yalnız ${all.length} ölçüldü`); process.exitCode = 1; }
    for (const r of all) { const ok = r.worst >= 4.6 && r.sp <= 34; if (!ok) bad++; const sc = SCENES.find(s => M[r.i].giris >= s.t0 && M[r.i].giris < s.t1); console.log(`${ok ? '  ' : '✗ '}${String(r.i).padStart(2)} ${sc.id} karşıtlık ${r.worst.toFixed(1)} (${r.wt.toFixed(2)}) yayılım ${r.sp.toFixed(0)} (${r.st.toFixed(2)})  ${M[r.i].mana}`); }
    console.log(bad ? `${bad} mana sınırın dışında` : (all.length === sel.length ? 'hepsi okunaklı' : 'EKSİK ÖLÇÜM'));
  });
}
