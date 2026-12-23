const { chromium } = require('playwright'); const fs = require('fs'); const b = f => 'data:font/woff2;base64,' + fs.readFileSync(__dirname + '/node_modules/@fontsource/' + f).toString('base64');
(async () => {
  const br = await chromium.launch(); const p = await br.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 2 });
  const css = `@font-face{font-family:Amiri;font-weight:700;src:url(${b('amiri/files/amiri-arabic-700-normal.woff2')})}@font-face{font-family:Ruqaa;font-weight:700;src:url(${b('aref-ruqaa/files/aref-ruqaa-arabic-700-normal.woff2')})}
  @font-face{font-family:CG;font-weight:600;src:url(${b('cormorant-garamond/files/cormorant-garamond-latin-600-normal.woff2')})}@font-face{font-family:CG;font-weight:600;src:url(${b('cormorant-garamond/files/cormorant-garamond-latin-ext-600-normal.woff2')});unicode-range:U+0100-02AF,U+1E00-1EFF}
  body{margin:0;background:transparent}div{white-space:nowrap;padding:40px;display:inline-block}`;
  const items = [['kuran_amiri', 'القرآن الكريم', "font:700 220px/1.6 Amiri;direction:rtl;color:#fff"], ['kuran_amiri2', 'القرآن<br>الكريم', "font:700 220px/1.35 Amiri;direction:rtl;color:#fff;text-align:center"], ['lemalar', "Lem'alar", "font:600 200px/1.4 CG;color:#C9A15A;letter-spacing:2px"], ['sozler', 'Sözler', "font:600 200px/1.4 CG;color:#C9A15A"], ['mektubat', 'Mektubat', "font:600 200px/1.4 CG;color:#C9A15A"], ['sualar', 'Şuâlar', "font:600 200px/1.4 CG;color:#C9A15A"]];
  for (const [n, t, st] of items) { await p.setContent(`<style>${css}</style><div id=x style="${st}">${t}</div>`); await p.evaluate(() => document.fonts.ready); await (await p.$('#x')).screenshot({ path: n + '.png', omitBackground: true }); }
  await p.setContent(`<style>${css} body{background:#144173}</style>` + items.map(([n, t, st], i) => `<div style="${st.replace(/220px|200px/, '90px')};background:${i > 1 ? '#D68661' : '#144173'};margin:6px">${t}</div>`).join('')); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: 'onizleme.png' });
  await br.close();
})();
