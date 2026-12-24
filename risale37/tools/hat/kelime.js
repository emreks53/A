// Kur'an kapağı için iki kelime: Chromium harfleri kendisi birleştirir (sağdan sola, Amiri 700). Çıktı: beyaz yazı, saydam zemin.
// ر soldaki harfe bağlanmaz; ardından gelen يم'e küçük bir ara verilir ki ي'nin noktaları ر'nin kuyruğuna değmesin.
// Çalıştırma: npm i @fontsource/amiri playwright; node kelime.js (çıktılar aynı klasöre k_*.png)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const f = 'data:font/woff2;base64,' + fs.readFileSync(__dirname + '/node_modules/@fontsource/amiri/files/amiri-arabic-700-normal.woff2').toString('base64');
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 2400, height: 1600 } });
  for (const [ad, soz] of [['kuran', 'القرآن'], ['kerim', 'الكر<span style="margin-right:0.135em">يم</span>']]) {
    await pg.setContent(`<style>@font-face{font-family:am;src:url(${f})}body{margin:0;background:transparent}div{font-family:am;color:#fff;font-size:600px;line-height:1000px;height:1000px;padding:150px 200px;display:inline-block;white-space:nowrap}</style><div id=k dir=rtl lang=ar>${soz}</div>`);
    await pg.evaluate(() => document.fonts.ready); await (await pg.$('#k')).screenshot({ path: __dirname + `/k_${ad}.png`, omitBackground: true });
    console.log(ad, await pg.evaluate(() => [...document.querySelector('#k').textContent].map(c => c.codePointAt(0).toString(16)).join(' ')), await pg.evaluate(() => document.fonts.check('600px am')));
  }
  await b.close();
})();
