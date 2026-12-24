// Kur'an kapağı yazısı: "القرآن / الكريم" (Amiri Bold; ZWJ: "يم" bitişik kalıbı yerine diş + م açık yazılır; ر ile ي arasında çok küçük boşluk: noktalar ر'ye değmez)
const { chromium } = require('playwright'); const fs = require('fs');
const f = 'data:font/woff2;base64,' + fs.readFileSync(__dirname + '/node_modules/@fontsource/amiri/files/amiri-arabic-700-normal.woff2').toString('base64');
(async () => {
  const br = await chromium.launch(); const p = await br.newPage({ viewport: { width: 1600, height: 1800 }, deviceScaleFactor: 2 });
  await p.setContent(`<style>@font-face{font-family:Amiri;font-weight:700;src:url(${f})}body{margin:0;background:transparent}#x{display:inline-block;padding:80px 80px 420px;direction:rtl;text-align:center;color:#fff;font:700 380px/1.02 Amiri;white-space:nowrap}.b{margin-right:86px}</style><div id=x>القرآن<br><span>الكر</span><span class=b>ي\u200Dم</span></div>`);
  await p.evaluate(() => document.fonts.ready); await (await p.$('#x')).screenshot({ path: 'kuran_son.png', omitBackground: true }); await br.close();
})();
