// Uygulamayı (ana ekran, Oku akışı, Kenz, Güneş ve okuyucu) gerçek tarayıcıda baştan sona dener.
// Önce dist-test/ altına deneme derlemesi yapar: kitap ve video listeleri scripts/fixtures/kitaplar.json (örnek PDF;
// Risale metni değildir) ve scripts/fixtures/videolar.json, gerisi uygulamanın kendisi. dist-test-gercek/ altına da
// content/ altındaki gerçek kitap ve video listeleriyle derler (PDF'siz: kitaplar RNK Neşriyat'ın okuma sitesinde
// açılır; telefon uygulaması gibi videoların küçük çözünürlükleri olmadan: üç nokta doğrudan hızı açar). Deneme
// videolarının 480p ve 360p sürümleri yoksa önce üretilir (scripts/cozunurluk.mjs; ffmpeg gerekir). "yayin" bölümü
// ayrıca dist-test-onceki/ altına bir videosu eksik, önceki bir sürüm derler (yeni videonun bağlantısı için).
// Denemeler birbirinden bağımsız bölümlerdedir (BOLUMLER); her bölüm kendi tarayıcısı ve sunucusuyla ayrı süreçte, en
// çok üçü aynı anda çalışır. Bir bölümün adımları sırayla yürür, ilk hatada o bölüm durur.
// Kullanım: npm run test:oku                            (Playwright + Chromium ve ffmpeg gerekir)
//           node scripts/oku-test.mjs --ekran <klasör>  (ayrıca her adımın ekran görüntüsünü kaydeder)
//           node scripts/oku-test.mjs --derleme       (deneme derlemelerini atlar; dist-test/ ve dist-test-gercek/ hazırsa)
//           node scripts/oku-test.mjs --bolum kenz    (yalnız o bölüm; derlemeler hazır olmalı)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { mkdir, readFile, stat, writeFile } from 'node:fs/promises';
import { createReadStream, existsSync, readFileSync } from 'node:fs';
import { spawn, spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { extname, join, resolve } from 'node:path';

const require = createRequire(import.meta.url);
let playwright;
try {
  playwright = require('playwright');
} catch {
  playwright = createRequire('/opt/node-tools/node_modules/')('playwright');
}

const ekranIndex = process.argv.indexOf('--ekran');
const ekranKlasoru = ekranIndex > 0 ? resolve(process.argv[ekranIndex + 1]) : null;
if (ekranKlasoru) await mkdir(ekranKlasoru, { recursive: true });

/** Bölümler, uzun sürenler başta: ana ekran ve Oku, Güneş ve okuyucu, öbür ekran boyları, yayın (açılış sırası, yeni
 *  sürüm, internetsiz açılış, kopan bağlantı), parmak hareketleri ve iPhone'un oynatma izni, Kenz */
const BOLUMLER = ['oku', 'gunes', 'cihazlar', 'yayin', 'parmak', 'kenz'];
const bolumIndex = process.argv.indexOf('--bolum');
const secilenBolum = bolumIndex > 0 ? process.argv[bolumIndex + 1] : null;
if (secilenBolum && !BOLUMLER.includes(secilenBolum)) throw new Error(`--bolum şunlardan biri olmalı: ${BOLUMLER.join(', ')}`);

const root = resolve('dist-test');
const rootGercek = resolve('dist-test-gercek');
if (!secilenBolum && !process.argv.includes('--derleme')) {
  // deneme videolarının küçük çözünürlükleri (önbellekteyse yalnız kopyalanır)
  const denemeVideolari = JSON.parse(readFileSync('scripts/fixtures/videolar.json', 'utf8')).videolar.map((v) => v.video.split('/').pop().slice(0, -4));
  const cz = spawnSync(process.execPath, ['scripts/cozunurluk.mjs', '--yalniz', denemeVideolari.join(',')], { stdio: 'inherit' });
  if (cz.status !== 0) throw new Error('deneme videolarının küçük çözünürlükleri üretilemedi (ffmpeg kurulu mu?)');
  const { build } = await import('vite');
  // deneme derlemesi: sabit kitap ve video listeleri, videolar listedeki sırayla (adımlar bunlara göre); gerçek
  // derleme: content/ altındakiler, Oku akışı uygulamadaki gibi karışık sırayla
  process.env.KITAPLAR_JSON = 'scripts/fixtures/kitaplar.json';
  process.env.VIDEOLAR_JSON = 'scripts/fixtures/videolar.json';
  process.env.OKU_SABIT_SIRA = '1';
  await build({ logLevel: 'warn', build: { outDir: root, emptyOutDir: true } });
  delete process.env.KITAPLAR_JSON;
  delete process.env.VIDEOLAR_JSON;
  delete process.env.OKU_SABIT_SIRA;
  process.env.OKU_SURUMSUZ = '1';
  await build({ logLevel: 'warn', build: { outDir: rootGercek, emptyOutDir: true } });
  delete process.env.OKU_SURUMSUZ;
}
if (!secilenBolum) {
  const kuyruk = [...BOLUMLER];
  const kalanlar = [];
  const sirayla = async () => {
    for (let ad = kuyruk.shift(); ad; ad = kuyruk.shift()) {
      const bas = Date.now();
      const surec = spawn(process.execPath, ['scripts/oku-test.mjs', '--bolum', ad, ...(ekranKlasoru ? ['--ekran', ekranKlasoru] : [])]);
      let cikti = '';
      surec.stdout.on('data', (d) => (cikti += d));
      surec.stderr.on('data', (d) => (cikti += d));
      const kod = await new Promise((r) => surec.on('close', r));
      console.log(`${cikti.trimEnd()}\n  (${Math.round((Date.now() - bas) / 1000)} sn)\n`);
      if (kod !== 0) kalanlar.push(ad);
    }
  };
  await Promise.all([sirayla(), sirayla(), sirayla()]);
  console.log(kalanlar.length ? `Geçmeyen bölümler: ${kalanlar.join(', ')}` : 'Bütün bölümler geçti');
  process.exit(kalanlar.length ? 1 : 0);
}
/** Örnek kitap PDF'leri: deneme listesindeki https://kitap.deneme/… adresleri buradan verilir (Risale metni
 *  değildir). buyuk.pdf (210 sayfa, ~1 MB) her çalıştırmada üretilir: büyük kitabın parça parça indirildiği denenir. */
const ornekPdf = await readFile(resolve('scripts/fixtures/ornek-kitap.pdf'));
const buyukPdf = await (async () => {
  if (secilenBolum !== 'cihazlar') return null;
  const b = await playwright.chromium.launch();
  try {
    const p = await b.newPage();
    await p.setContent('<!doctype html><meta charset="utf-8"><body></body>');
    // her sayfada farklı bir gürültü resmi (PDF'te ayrı nesne): dosya parça boyunun çok üstünde olsun
    await p.evaluate(() => {
      const css = document.createElement('style');
      css.textContent = '@page{size:148mm 210mm;margin:16mm}section{page-break-after:always;font:12pt serif}img{width:60mm;height:30mm;display:block;margin-top:8mm}';
      document.head.append(css);
      const t = document.createElement('canvas');
      t.width = 96;
      t.height = 48;
      const c = t.getContext('2d');
      for (let i = 1; i <= 210; i++) {
        const v = c.createImageData(96, 48);
        for (let j = 0; j < v.data.length; j++) v.data[j] = (Math.sin(i * 7919 + j * 104729) * 1e4) & 255;
        c.putImageData(v, 0, 0);
        const s = document.createElement('section');
        s.innerHTML = `<h2>Örnek sayfa ${i}</h2><p>Okuyucu denemesi (Risale-i Nur metni değildir).</p><img src="${t.toDataURL('image/png')}">`;
        document.body.append(s);
      }
    });
    return await p.pdf({ width: '148mm', height: '210mm' });
  } finally {
    await b.close();
  }
})();
/** kitap.deneme sunucusu (GitHub Pages gibi): bayt aralığı ister, CORS izni verir ama Accept-Ranges'i göstermez,
 *  ön denetim isteğine 405 döner. Gönderilen baytlar sayılır. */
const kitapSunucusu = { bayt: 0, aralik: 0 };
const kitapYolu = async (ctx, { gecikme = 0, hata = null } = {}) =>
  ctx.route('https://kitap.deneme/**', async (r) => {
    const req = r.request();
    if (gecikme) await new Promise((t) => setTimeout(t, gecikme));
    if (hata) return hata(r);
    const veri = req.url().endsWith('/buyuk.pdf') ? buyukPdf : ornekPdf;
    const cors = { 'access-control-allow-origin': '*' };
    if (req.method() === 'OPTIONS') return r.fulfill({ status: 405, headers: cors, body: '' });
    const aralik = req.headers().range?.match(/^bytes=(\d+)-(\d+)?$/);
    if (req.method() === 'GET' && aralik) {
      const bas = Number(aralik[1]);
      const son = Math.min(aralik[2] ? Number(aralik[2]) : veri.length - 1, veri.length - 1);
      kitapSunucusu.aralik++;
      kitapSunucusu.bayt += son - bas + 1;
      return r.fulfill({ status: 206, body: veri.subarray(bas, son + 1), headers: { ...cors, 'content-type': 'application/pdf', 'content-range': `bytes ${bas}-${son}/${veri.length}`, 'accept-ranges': 'bytes' } });
    }
    if (req.method() === 'GET') kitapSunucusu.bayt += veri.length;
    return r.fulfill({ status: 200, body: veri, headers: { ...cors, 'content-type': 'application/pdf', 'accept-ranges': 'bytes' } });
  });
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp', '.avif': 'image/avif', '.jpg': 'image/jpeg', '.mp4': 'video/mp4', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.json': 'application/json', '.webmanifest': 'application/manifest+json' };
// GitHub Pages'teki gibi /A/ alt yolundan (gerçek kitap listesiyle derleme /G/ yolundan), video için bayt aralığı
// (Range) desteğiyle sunar.
const kokler = { '/A/': root, '/G/': rootGercek };
/** Yayın bölümünün denemeleri: surum artınca site yeni bir sürümle yayınlanmış gibi olur (index.html'e data-surum yazılır,
 *  stilinin adresi ve service worker'daki sürümü değişir); kopuk(yol) doğruysa bağlantı kesilir; yarim: { yol, bayt, hata } dosyanın yalnız
 *  o kadar baytını verir, gerisi istenince bağlantıyı keser (tarayıcı yarım dakika yeniden dener, video bekler) ya da
 *  hata verir (video hata alır); onceki: sitenin önceki sürümünün klasörü (orada olmayan dosyalar dist-test'ten);
 *  kurulum: yeni sürüm bu söz tutulana dek kurulmayı bitirmez (index.html'i bekler); stil: stil dosyası da bunu bekler */
const yayin = { surum: 0, kopuk: () => false, yarim: null, onceki: null, kurulum: null, stil: null };
const server = createServer(async (req, res) => {
  const tam = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const kok = kokler[tam.slice(0, 3)];
  if (!kok) return res.writeHead(404).end();
  const path = tam.slice(2);
  if (yayin.kopuk(path)) return req.socket.destroy();
  if (path === '/index.html' && req.headers.referer?.endsWith('/sw.js')) await yayin.kurulum;
  if (path.endsWith('.css')) await yayin.stil;
  const yol = path.endsWith('/') ? path + 'index.html' : path;
  const oncekiDosya = kok === root && yayin.onceki ? join(yayin.onceki, yol) : null;
  const file = oncekiDosya && existsSync(oncekiDosya) ? oncekiDosya : join(kok, yol);
  try {
    const { size } = await stat(file);
    const type = types[extname(file)] ?? 'application/octet-stream';
    const aralik = req.headers.range?.match(/bytes=(\d*)-(\d*)/);
    if (aralik) {
      const bas = aralik[1] ? Number(aralik[1]) : size - Number(aralik[2]);
      const son = aralik[1] && aralik[2] ? Math.min(Number(aralik[2]), size - 1) : size - 1;
      const sinir = yayin.yarim?.yol === path ? yayin.yarim.bayt : 0;
      if (sinir && bas >= sinir) return yayin.yarim.hata ? setTimeout(() => res.writeHead(503).end(), 1500) : req.socket.destroy();
      res.writeHead(206, { 'content-type': type, 'content-range': `bytes ${bas}-${son}/${size}`, 'accept-ranges': 'bytes', 'content-length': son - bas + 1 });
      const akan = createReadStream(file, { start: bas, end: sinir ? Math.min(son, sinir - 1) : son });
      akan.pipe(res, { end: !sinir });
      if (sinir) akan.on('end', () => setTimeout(() => req.socket.destroy(), 100));
    } else {
      let govde = req.method === 'HEAD' ? null : await readFile(file);
      if (govde && yayin.surum && /^\/(index\.html)?$/.test(path))
        govde = Buffer.from(govde.toString().replace('<html ', `<html data-surum="${yayin.surum}" `).replace(/(\/index-[\w-]+\.css)"/, `$1?surum=${yayin.surum}"`));
      if (govde && yayin.surum && path === '/sw.js') govde = Buffer.from(govde.toString().replace(/(url:"index\.html",revision:")\w{4}/, `$1${String(yayin.surum).padStart(4, '0')}`));
      res.writeHead(200, { 'content-type': type, 'accept-ranges': 'bytes', 'content-length': govde ? govde.length : size });
      res.end(govde);
    }
  } catch {
    res.writeHead(404, { 'content-type': types['.html'] }).end(await readFile(join(kok, '404.html')).catch(() => ''));
  }
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const base = `http://127.0.0.1:${server.address().port}/A/`;
const baseGercek = base.replace(/\/A\/$/, '/G/');

// (parmak bölümünde tarayıcı Android'deki gibi 8 pikselden sonra kaydırmaya başlar)
const browser = await playwright.chromium.launch({
  args: ['--autoplay-policy=no-user-gesture-required', ...(secilenBolum === 'parmak' ? ['--touch-slop-distance=8'] : [])],
});
const context = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
await kitapYolu(context);
await context.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: base.replace(/\/A\/$/, '') });
const page = await context.newPage();
const hatalar = [];
page.on('pageerror', (e) => hatalar.push(String(e)));
page.on('console', (m) => m.type() === 'error' && !m.text().startsWith('Failed to load resource') && hatalar.push(m.text()));
page.on('response', (r) => r.status() >= 400 && hatalar.push(`${r.status()} ${new URL(r.url()).pathname}`));

let gecen = 0;
let sira = 0;
let simdikiBolum = null;
/** Bundan sonraki adımlar bu bölümdendir (yalnız seçilen bölümünkiler çalışır); true: bu bölüm çalışıyor */
function bolum(ad, baslik) {
  simdikiBolum = ad;
  if (ad === secilenBolum) console.log(baslik);
  return ad === secilenBolum;
}
async function adim(ad, fn) {
  if (simdikiBolum !== secilenBolum) return;
  try {
    await fn();
    gecen++;
    console.log(`  ✓ ${ad}`);
    if (ekranKlasoru) await page.screenshot({ path: join(ekranKlasoru, `${secilenBolum}-${String(++sira).padStart(2, '0')}.png`) });
  } catch (e) {
    const satir = e.stack?.match(/oku-test\.mjs:(\d+)/)?.[1];
    console.error(`  ✗ ${ad}${satir ? ` (${satir}. satır)` : ''}\n    ${e.message.split('\n').join('\n    ')}`);
    await page.screenshot({ path: `oku-test-hata-${secilenBolum}.png` }).catch(() => {});
    await browser.close();
    server.close();
    process.exit(1);
  }
}

const aktif = () => page.evaluate(() => document.querySelector('.reel[data-aktif]')?.dataset.id);
const oynuyor = (id) =>
  page.waitForFunction((i) => {
    const v = document.querySelector(`.reel[data-id="${i}"] video`);
    return v && !v.paused && v.currentTime > 0.3;
  }, id);
const duruyor = (id) => page.evaluate((i) => document.querySelector(`.reel[data-id="${i}"] video`).paused, id);

/** Gerçek dokunmatik sürükleme (CDP): x1'den x2'ye, y sabit */
async function surukle(p, x1, x2, y, adimSayisi = 8) {
  const cdp = await p.context().newCDPSession(p);
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: x1, y }] });
  for (let i = 1; i <= adimSayisi; i++) {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: x1 + ((x2 - x1) * i) / adimSayisi, y }] });
    await p.waitForTimeout(16);
  }
  return {
    birak: () => cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }),
  };
}

/** Sekmeyi arka plana almış ya da geri getirmiş gibi (Playwright'ta sekme hep görünürdür) */
const gorunurluk = (p, hal) =>
  p.evaluate((hal) => {
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => hal });
    document.dispatchEvent(new Event('visibilitychange'));
  }, hal);

const F = 'fenler-haliki-tanittirir';
const I = 'ihlas';
/** Tarayıcı çubuklarının rengi: theme-color; sayfanın zemini de aynı renktir ve ekranda sabit (fixed) kutu yoktur (yeni
 *  iPhone Safari'si çubuklarına bunlara bakarak renk verir) */
const temaRengi = async () => {
  const d = await page.evaluate(() => {
    const onalti = (renk) => '#' + renk.match(/\d+/g).slice(0, 3).map((x) => Number(x).toString(16).padStart(2, '0')).join('').toUpperCase();
    return {
      tema: document.querySelector('meta[name="theme-color"]').content.toUpperCase(),
      zemin: [document.documentElement, document.body].map((e) => onalti(getComputedStyle(e).backgroundColor)),
      sabit: Array.from(document.querySelectorAll('body *')).filter((e) => getComputedStyle(e).position === 'fixed').map((e) => e.className),
    };
  });
  assert.deepEqual(d, { tema: d.tema, zemin: [d.tema, d.tema], sabit: [] });
  return d.tema;
};
/** Ekranda görünen, yazı taşıyan en içteki öğeler */
const gorunenYazilar = (p, kok, haric = '') =>
  p.evaluate(
    ([kok, haric]) =>
      Array.from(document.querySelectorAll(`${kok} *`))
        .filter((e) => e.childElementCount === 0 && e.textContent.trim() && !(haric && e.closest(haric)))
        .filter((e) => {
          const r = e.getBoundingClientRect();
          const s = getComputedStyle(e);
          return r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < innerHeight && s.visibility !== 'hidden' && Number(s.opacity) > 0;
        })
        .map((e) => ({ yazi: e.textContent.trim(), ust: e.getBoundingClientRect().top })),
    [kok, haric],
  );
const opaklik = (secici) => page.locator(secici).evaluate((e) => Number(getComputedStyle(e).opacity));

bolum('oku', 'Ana ekran');

await adim('ana ekran: yalnız arka plan görseli (söz görselin içinde) ve alt menü; hiçbir sekme seçili değil; video indirilmez', async () => {
  await page.goto(base);
  await page.waitForSelector('.quote');
  // Oku'yu birkaç saniye sonra aç: gizli Oku hiçbir şey oynatmamalı.
  await page.waitForTimeout(3000);
  const kaynaklar = await page.evaluate(() => Array.from(document.querySelectorAll('.reel video'), (v) => v.getAttribute('src')));
  assert.deepEqual(kaynaklar, [null, null]);
  // söz arka plan görselinin içinde yazılı: ekranda HTML yazı yok, ekran okuyucu için gizli metin var
  assert.deepEqual(await gorunenYazilar(page, '#view-ana'), []);
  assert.equal(await page.locator('#view-ana .quote').textContent(), 'Güneşten daha parlak ve cennet gibi güzel hakikatler');
  // ekranın oranına en yakın görsel (390 x 844 ≈ 9:19,5)
  assert.match(await page.locator('.bg__img').evaluate((i) => i.currentSrc), /bg-9x19-/);
  assert.equal(await page.locator('#view-kenz').getAttribute('hidden'), '');
  assert.equal(await page.locator('.tab[aria-current]').count(), 0);
  const sekmeler = await page.locator('.tab').evaluateAll((l) =>
    l.map((t) => [
      t.textContent.trim(),
      getComputedStyle(t).color,
      getComputedStyle(t, '::before').content,
      t.querySelector('.tab__label').getBoundingClientRect().width,
    ]),
  );
  // Çerçevesiz menü: üç sekme de yalnız beyaz kabartma simge; yazılar ekran okuyucu için (1 px, görünmez); kapsül yok
  assert.deepEqual(sekmeler, [
    ['Oku', 'rgb(255, 255, 255)', 'none', 1],
    ['Kenz', 'rgb(255, 255, 255)', 'none', 1],
    ['Güneş', 'rgb(255, 255, 255)', 'none', 1],
  ]);
  // simgeler aria-hidden: bağlantıların erişilebilir adı gizli yazılardan gelir
  for (const ad of ['Oku', 'Kenz', 'Güneş']) {
    assert.equal(await page.getByRole('link', { name: ad, exact: true }).count(), 1, `"${ad}" bağlantısı`);
  }
  assert.equal(await page.locator('.tabbar').evaluate((m) => getComputedStyle(m).backgroundColor), 'rgba(0, 0, 0, 0)');
  assert.equal(await temaRengi(), '#5AA2EC');
});

await adim('telefon tarayıcısında (390 x 664) menü küçülmez', async () => {
  await page.setViewportSize({ width: 390, height: 664 });
  await page.waitForTimeout(100);
  const m = await page.locator('.tabbar').boundingBox();
  // (çerçevesiz: üç simge ortada bir küme, merkezler arası 100 px; her dokunma alanı 100 x 64)
  assert.ok(Math.abs(m.width - 300) < 0.5 && Math.abs(m.height - 64) < 0.5, `menü ${m.width}×${m.height}`);
  assert.ok(m.y + m.height <= 664 - 16, 'menü ekranın altına yapışık');
  await page.setViewportSize({ width: 390, height: 844 });
});

await adim('görselin içindeki söz hiçbir ekranda yanlardan kesilmez (9:16 sınırında, 9:20\'den dar ve 32:9\'dan geniş ekranda)', async () => {
  const gorsel = () =>
    page.locator('.bg__img').evaluate((i) => {
      const r = i.getBoundingClientRect();
      const oran = i.naturalWidth / i.naturalHeight;
      // object-fit: cover ile görselin ekrana düşen eni ve yanlardan kırpılan pay
      const en = Math.max(r.width, r.height * oran);
      return { src: i.currentSrc, x: r.x, w: r.width, h: r.height, kirpma: (en - r.width) / 2 / en };
    });
  const bekle = (desen) => page.waitForFunction((d) => new RegExp(d).test(document.querySelector('.bg__img').currentSrc) && document.querySelector('.bg__img').complete, desen.source);
  // 412 x 808 (oran 0,51): 9:16 yanlardan %4,7 kırpılırdı; 9:19,5 seçilir, fark alttaki denizden gider
  await page.setViewportSize({ width: 412, height: 808 });
  await bekle(/bg-9x19-/);
  let g = await gorsel();
  assert.ok(g.kirpma < 0.001, `412 x 808: yanlardan %${(g.kirpma * 100).toFixed(1)} kırpıldı`);
  // 344 x 882 (Galaxy Z Fold dış ekranı, oran 0,39): görsel tam genişlikte üstte, altında deniz rengi
  await page.setViewportSize({ width: 344, height: 882 });
  await bekle(/bg-9x20-/);
  g = await gorsel();
  assert.ok(g.x === 0 && g.w === 344 && Math.abs(g.h - 344 / 0.45) < 2, `344 x 882: ${JSON.stringify(g)}`);
  assert.ok(g.kirpma < 0.001, `344 x 882: yanlardan %${(g.kirpma * 100).toFixed(1)} kırpıldı`);
  assert.equal(await page.locator('.bg').evaluate((b) => getComputedStyle(b).backgroundColor), 'rgb(4, 38, 86)');
  // 9:16'nın yeni alt sınırında (0,536) yanlardan en çok %2,4
  await page.setViewportSize({ width: 429, height: 800 });
  await bekle(/bg-9x16-/);
  g = await gorsel();
  assert.ok(g.kirpma <= 0.025, `429 x 800: yanlardan %${(g.kirpma * 100).toFixed(1)} kırpıldı`);
  // 3840 x 950 (32:9 monitörde tam pencere, oran 4,04): görsel 32:9 enle ortada, yanlarda renk bantları
  await page.setViewportSize({ width: 3840, height: 950 });
  await bekle(/bg-21x9-/);
  g = await gorsel();
  assert.ok(Math.abs(g.w - 950 * 3.56) < 2 && Math.abs(g.x - (3840 - 950 * 3.56) / 2) < 2, `3840 x 950: ${JSON.stringify(g)}`);
  assert.match(await page.locator('.bg').evaluate((b) => getComputedStyle(b).backgroundImage), /linear-gradient/);
  await page.setViewportSize({ width: 390, height: 844 });
  await bekle(/bg-9x19-/);
});

bolum('oku', 'Oku akışı');

await adim('Oku sekmesi ilk videoyu sesli oynatır', async () => {
  await page.locator('.tab--oku').click();
  await oynuyor(F);
  assert.equal(await aktif(), F);
  assert.equal(new URL(page.url()).hash, `#/oku/${F}`);
  assert.equal(await page.locator(`.reel[data-id="${F}"] video`).evaluate((v) => v.muted), false);
  assert.equal(await temaRengi(), '#000000');
  // (Safari kapağı, video daha inmemişken play() çağrılınca kaldırır: kapak videonun zemininde de durur)
  const zemin = await page.locator(`.reel[data-id="${F}"] video`).evaluate((v) => {
    const s = getComputedStyle(v);
    return [s.backgroundImage, s.backgroundSize, s.backgroundPosition];
  });
  assert.deepEqual(zemin, [`url("${base}videolar/${F}-kapak.jpg")`, 'cover', '50% 50%']);
});

/** Oku görünümünde ekranda görünen bütün <button> öğeleri */
const gorunenDugmeler = (p) =>
  p.evaluate(() =>
    Array.from(document.querySelectorAll('#view-oku button'))
      .filter((b) => {
        const r = b.getBoundingClientRect();
        const s = getComputedStyle(b);
        // (görünmez, yalnız klavyeyle odaklanınca beliren "Oku'dan çık" 1 px'liktir; sayılmaz)
        return r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < innerHeight && s.visibility !== 'hidden' && s.display !== 'none';
      })
      .map((b) => b.textContent.trim()),
  );

await adim('Oku tam ekran: alt menü örtülür; ekranın üstünde yazı yok, altta küçük "geçtiği yer" ve soluk im var', async () => {
  await page.waitForTimeout(450);
  assert.equal(await page.locator('.tabbar').evaluate((e) => e.inert), true);
  const ortulu = await page.evaluate(() => {
    const m = document.querySelector('.tabbar').getBoundingClientRect();
    return !!document.elementFromPoint(m.left + m.width / 2, m.top + m.height / 2)?.closest('#view-oku');
  });
  assert.equal(ortulu, true, 'alt menü Oku\'nun üstünde görünüyor');
  const yazilar = await gorunenYazilar(page, '.reel[data-aktif]');
  assert.deepEqual(yazilar.map((y) => y.yazi).sort(), ['Menba', 'Neşret', 'On Birinci Şuâ · Altıncı Mesele']);
  assert.ok(yazilar.every((y) => y.ust > 844 * 0.4), `ekranın üstünde yazı var: ${JSON.stringify(yazilar)}`);
  await page.waitForFunction(() => document.querySelector('.akis__ipucu.gorunur')?.textContent === 'Çıkmak için sağa kaydırın');
  // İpucuyla birlikte ekran bir an sağa itilir, altından geldiği ana ekran görünür.
  await page.waitForFunction(() => document.getElementById('view-oku').classList.contains('durtulen'));
  assert.equal(await page.locator('#view-ana').getAttribute('data-alttan'), '');
  await page.waitForFunction(() => !document.getElementById('view-oku').classList.contains('durtulen'));
  assert.equal(await page.locator('#view-ana').getAttribute('data-alttan'), null);
  // (konumlar ekran yerine oturunca ölçülür: ipucunun dürtmesi bitti)
  const kaynak = await page.locator('.reel[data-aktif] .reel__kaynak').evaluate((e) => {
    const r = e.getBoundingClientRect();
    return { boy: getComputedStyle(e).fontSize, sol: r.left, alt: innerHeight - r.bottom };
  });
  assert.equal(kaynak.boy, '15px');
  assert.equal(kaynak.sol, 16);
  assert.ok(kaynak.alt < 30, `kaynak yazısı en altta olmalı: ${kaynak.alt}`);
  const damga = await page.locator('.reel[data-aktif] .reel__damga').evaluate((e) => {
    const r = e.getBoundingClientRect();
    return { w: r.width, op: getComputedStyle(e).opacity, sag: innerWidth - r.right, alt: innerHeight - r.bottom, src: e.getAttribute('src') };
  });
  assert.equal(damga.w, 20);
  assert.equal(damga.op, '0.45');
  assert.equal(damga.sag, 16);
  assert.ok(damga.alt < 30);
  assert.match(damga.src, /\.svg$/);
});

await adim('sağda üstten alta: Menba, Neşret ve Neşret\'in altında yazısız üç nokta', async () => {
  assert.deepEqual(await gorunenDugmeler(page), ['Menba', 'Neşret', '']);
  const kutular = await page.locator('.reel[data-aktif] .reel__dugme').evaluateAll((l) =>
    l.map((d) => {
      const r = d.getBoundingClientRect();
      return { sinif: d.className.replace('reel__dugme ', ''), ust: r.top, alt: r.bottom, orta: r.left + r.width / 2, yukseklik: r.height, ad: d.getAttribute('aria-label') };
    }),
  );
  assert.deepEqual(kutular.map((k) => k.sinif), ['reel__dugme--menba', 'reel__dugme--nesret', 'reel__dugme--diger']);
  assert.ok(kutular[0].alt <= kutular[1].ust && kutular[1].alt <= kutular[2].ust, JSON.stringify(kutular));
  // aynı sütunda, ortalı; üç nokta en az 44 px'lik dokunma alanı
  assert.ok(Math.abs(kutular[0].orta - kutular[2].orta) < 1 && Math.abs(kutular[1].orta - kutular[2].orta) < 1);
  assert.ok(kutular[2].yukseklik >= 44, `üç nokta ${kutular[2].yukseklik}`);
  // deneme derlemesinde videoların küçük çözünürlükleri var: üç nokta "Ayarlar"dır (hız ve çözünürlük)
  assert.equal(kutular[2].ad, 'Ayarlar: hız Normal, çözünürlük 720p');
});

await adim('videoya dokununca durur, yeniden dokununca sürer; ortada soluk, küçük simge kısa süre belirip söner', async () => {
  const sahne = await page.locator('.reel[data-aktif] .reel__sahne').boundingBox();
  const isaret = () =>
    page.evaluate(() => {
      const i = document.querySelector('.reel[data-aktif] .reel__isaret');
      const s = document.querySelector('.reel[data-aktif] .reel__sahne').getBoundingClientRect();
      const r = i.querySelector('svg')?.getBoundingClientRect();
      return {
        gorunur: i.classList.contains('gorunur'),
        yol: i.querySelector('path')?.getAttribute('d') ?? '',
        opaklik: Number(getComputedStyle(i).opacity),
        boy: r ? r.width : 0,
        ortaX: r ? Math.abs(r.left + r.width / 2 - (s.left + s.width / 2)) : 99,
        ortaY: r ? Math.abs(r.top + r.height / 2 - (s.top + s.height / 2)) : 99,
      };
    });
  await page.mouse.click(sahne.x + sahne.width / 2, sahne.y + sahne.height / 2);
  await page.waitForFunction(() => document.querySelector('.reel[data-aktif] video').paused);
  assert.equal(await page.locator('.reel[data-aktif]').getAttribute('data-durum'), 'durdu');
  // durdurunca ‖ (iki çubuk): tam ortada, küçük, soluk
  await page.waitForTimeout(250);
  let i = await isaret();
  assert.ok(i.gorunur && i.yol.startsWith('M7.5 5.5h3'), JSON.stringify(i));
  assert.ok(i.boy > 0 && i.boy <= 40 && i.ortaX < 1 && i.ortaY < 1, JSON.stringify(i));
  assert.ok(i.opaklik > 0.3 && i.opaklik <= 0.65, JSON.stringify(i));
  // kısa sürer: söndükten sonra durdurulmuş videonun ortasında kalıcı simge yok
  await page.waitForTimeout(700);
  assert.equal((await isaret()).opaklik, 0);
  assert.equal(await page.locator('.reel[data-aktif] .reel__durum').evaluate((e) => e.childElementCount), 0);
  // başlatınca ▶
  await page.mouse.click(sahne.x + sahne.width / 2, sahne.y + sahne.height / 2);
  await page.waitForFunction(() => !document.querySelector('.reel[data-aktif] video').paused);
  i = await isaret();
  assert.ok(i.gorunur && i.yol.startsWith('M8 5.5v13'), JSON.stringify(i));
  await page.waitForTimeout(800);
  assert.equal((await isaret()).opaklik, 0);
  // ses düğmesi ya da göstergesi yok
  assert.equal(await page.locator('.akis__sessiz').count(), 0);
});

await adim('ilerleme çizgisi Instagram\'daki gibi: kenardan kenara 2 px, parlamasız; sürüklerken kalınlaşır, zaman görünür', async () => {
  const cizgi = await page.locator('.reel[data-aktif] .reel__ilerleme').evaluate((e) => {
    const iz = getComputedStyle(e, '::before');
    const dolu = getComputedStyle(e.querySelector('.reel__ilerleme-dolu'));
    const r = e.getBoundingClientRect();
    return {
      sol: r.left,
      sag: innerWidth - r.right,
      alt: innerHeight - r.bottom,
      iz: [iz.height, iz.backgroundColor, iz.boxShadow, iz.borderRadius],
      dolu: [dolu.height, dolu.backgroundColor, dolu.boxShadow, dolu.borderRadius, dolu.filter, dolu.backgroundImage],
      uc: getComputedStyle(e.querySelector('.reel__ilerleme-uc'), '::before').opacity,
    };
  });
  assert.deepEqual(cizgi, {
    sol: 0,
    sag: 0,
    alt: 0,
    iz: ['2px', 'rgba(255, 255, 255, 0.3)', 'none', '0px'],
    dolu: ['2px', 'rgb(255, 255, 255)', 'none', '0px', 'none', 'none'],
    uc: '0',
  });
  const c = await page.locator('.reel[data-aktif] .reel__ilerleme').boundingBox();
  const cdp = await context.newCDPSession(page);
  const y = c.y + c.height / 2;
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: 100, y }] });
  for (let i = 1; i <= 6; i++) {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: 100 + i * 20, y }] });
    await page.waitForTimeout(16);
  }
  await page.waitForTimeout(300);
  const sararken = await page.locator('.reel[data-aktif]').evaluate((r) => ({
    sarma: r.hasAttribute('data-sarma'),
    iz: getComputedStyle(r.querySelector('.reel__ilerleme'), '::before').height,
    uc: getComputedStyle(r.querySelector('.reel__ilerleme-uc'), '::before').opacity,
    zaman: r.querySelector('.reel__zaman').textContent,
    cekilen: ['.reel__dugmeler', '.reel__kaynak', '.reel__damga'].map((s) => getComputedStyle(r.querySelector(s)).opacity),
  }));
  assert.equal(sararken.sarma, true);
  assert.equal(sararken.iz, '4px');
  assert.equal(sararken.uc, '1');
  assert.match(sararken.zaman, /^\d:\d\d \/ 2:05$/);
  assert.deepEqual(sararken.cekilen, ['0', '0', '0']);
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await page.waitForTimeout(400);
  assert.equal(await page.locator('.reel[data-aktif]').evaluate((r) => r.hasAttribute('data-sarma')), false);
  assert.equal(await opaklik('.reel[data-aktif] .reel__dugmeler'), 1);
  const oran = await page.locator('.reel[data-aktif] video').evaluate((v) => v.currentTime / v.duration);
  assert.ok(Math.abs(oran - 220 / 390) < 0.05, `oran ${oran}`);
});

await adim('yukarı kaydırınca sonraki video gelir ve oynar; önceki durur', async () => {
  await page.locator('.akis').evaluate((a) => a.scrollTo({ top: a.clientHeight }));
  await oynuyor(I);
  assert.equal(await aktif(), I);
  assert.equal(await duruyor(F), true);
  assert.equal(new URL(page.url()).hash, `#/oku/${I}`);
  assert.equal(await page.locator('.reel[data-aktif] .reel__kaynak').innerText(), 'On Yedinci Lem’a');
});

await adim('geri kaydırınca önceki video baştan başlar', async () => {
  await page.locator('.akis').evaluate((a) => a.scrollTo({ top: 0 }));
  await page.waitForFunction((f) => document.querySelector('.reel[data-aktif]')?.dataset.id === f, F);
  const t = await page.locator(`.reel[data-id="${F}"] video`).evaluate((v) => v.currentTime);
  assert.ok(t < 2, `currentTime ${t}`);
  await oynuyor(F);
  assert.equal(await duruyor(I), true);
});

/** Penceredeki "resize" dinleyicilerinin sayısı (CDP) */
async function boyutDinleyicileri() {
  const cdp = await context.newCDPSession(page);
  try {
    const { result } = await cdp.send('Runtime.evaluate', { expression: 'window' });
    const { listeners } = await cdp.send('DOMDebugger.getEventListeners', { objectId: result.objectId });
    return listeners.filter((l) => l.type === 'resize').length;
  } finally {
    await cdp.detach();
  }
}

await adim('Menba: Güneş\'teki resmin aynısı (nurlu Kur\'an-ı Kerim, rafta 14 cilt Külliyat; hiçbiri çekilmez, dokunulmaz); Şuâlar, On Birinci Şuâ, Altıncı Mesele, 203. sayfa; en altta kırmızı çerçeveli uyarı', async () => {
  const dinleyiciOnce = await boyutDinleyicileri();
  await page.locator('.reel[data-aktif] .reel__dugme--menba').click();
  await page.waitForSelector('.alt-sayfa.acik');
  const s = '.alt-sayfa.acik';
  assert.equal(await page.locator(s).evaluate((e) => e.classList.contains('alt-sayfa--menba')), true);
  assert.equal(await page.locator(`${s} .alt-sayfa__baslik`).innerText(), 'MENBA');
  await page.waitForTimeout(450);
  const resim = await page.locator(`${s} .menba__resim`).evaluate((e) => {
    const ciltler = Array.from(e.querySelectorAll('.raf > li'), (li) => li.getBoundingClientRect());
    return {
      rol: e.getAttribute('role'),
      ad: e.getAttribute('aria-label'),
      kuran: Array.from(e.querySelectorAll('.menba__sahne img.gunes__mushaf'), (i) => new URL(i.src).pathname.split('/').pop()),
      nur: e.querySelectorAll('.menba__sahne .gunes__nur').length,
      gizli: e.querySelector('.raf').getAttribute('aria-hidden'),
      cilt: ciltler.length,
      adlar: Array.from(e.querySelectorAll('.cilt__ad'), (a) => a.textContent.trim()).filter(Boolean).length,
      baglanti: e.querySelectorAll('a, button, [tabindex]').length,
      ustler: Array.from(new Set(ciltler.map((r) => Math.round(r.top)))),
      sol: Math.round(ciltler[0].left),
      sag: Math.round(ciltler[ciltler.length - 1].right),
      nokta: e.querySelectorAll('circle').length,
      dokunulmaz: getComputedStyle(e).pointerEvents,
      kuranAlt: e.querySelector('.menba__sahne').getBoundingClientRect().bottom,
      rafUst: e.querySelector('.raf').getBoundingClientRect().top,
    };
  });
  assert.equal(resim.rol, 'img');
  assert.match(resim.ad, /Kur’an-ı Kerim/);
  assert.match(resim.ad, /Risale-i Nur Külliyatı/);
  // Kur'an'ın görseli ve nuru Güneş'tekiyle aynı (gunes.ts kuranKur); raf ekran okuyucudan gizli, bağlantısız, 14
  // cilt, her birinde ad
  assert.equal(resim.kuran.length, 1);
  assert.match(resim.kuran[0], /^kuran[\w-]*\.webp$/);
  assert.equal(resim.nur, 1);
  assert.equal(resim.gizli, 'true');
  assert.equal(resim.cilt, 14);
  assert.equal(resim.adlar, 14);
  assert.equal(resim.baglanti, 0);
  // hiçbir cilt raftan çekik değil: hepsi aynı hizada; resim sayfanın içinde (390 px'te iki yanda 22 px)
  assert.equal(resim.ustler.length, 1, `ciltlerin üstleri: ${resim.ustler}`);
  assert.ok(resim.sol >= 21 && resim.sag <= 369, JSON.stringify(resim));
  assert.equal(resim.nokta, 0);
  assert.equal(resim.dokunulmaz, 'none');
  // Kur'an rafın üstünde
  assert.ok(resim.kuranAlt <= resim.rafUst + 1, JSON.stringify(resim));
  // en altta kırmızı, biraz kalın, kırmızı çerçeveli uyarı (Menba'nın son öğesi)
  const uyari = await page.locator(`${s} .menba__uyari`).evaluate((e) => {
    const c = getComputedStyle(e);
    return { metin: e.textContent, son: e === e.parentElement.lastElementChild, rol: e.getAttribute('role'), renk: c.color, cerceve: c.borderTopColor, kalinlik: c.borderTopWidth, agirlik: c.fontWeight, tum: ['Top', 'Right', 'Bottom', 'Left'].every((y) => c[`border${y}Style`] === 'solid') };
  });
  assert.deepEqual(uyari, {
    metin: 'Videodaki görseller hiçbir şekilde hakikatlerin manalarını temsil etmez ve edemez. Metinle hiçbir bağlantısı olmayan hayal ürünüdürler. Tefekkür penceresi açma ihtimalleri içindirler. İtibar etmeyiniz, Hakikati temsil etmezler.',
    son: true,
    rol: 'note',
    renk: 'rgb(179, 22, 30)',
    cerceve: 'rgb(179, 22, 30)',
    kalinlik: '2px',
    agirlik: '600',
    tum: true,
  });
  assert.equal(await page.locator(`${s} .menba__eser`).innerText(), 'Şuâlar');
  assert.deepEqual(await page.locator(`${s} .menba__yer li`).allTextContents(), ['On Birinci Şuâ', 'Altıncı Mesele', '203. sayfa']);
  assert.deepEqual(await page.locator(`${s} .menba__etiketler li`).allTextContents(), ['#Allah’ın isimleri ve Allah’ı tanıma', '#Tefekkür mesleği', '#Allah’a ve birliğine iman']);
  // Kaynak ve etiketler kaydırmadan görünür (sayfa açılırken aşağıdan kayar; yerine oturunca ölçülür)
  await page.waitForTimeout(450);
  const etiketler = await page.locator(`${s} .menba__etiketler`).boundingBox();
  assert.ok(etiketler.y + etiketler.height <= 844, `etiketler ekranın dışında: ${etiketler.y}`);
  assert.match(await page.locator(`${s} .menba__kunye`).innerText(), /Görüntü ve ses künyesi\s*2 kayıt/);
  assert.equal(await page.locator(`${s} .menba__kunye li`).count(), 2);
  // Menba açıkken videonun üstündeki her şey çekilir
  for (const x of ['.reel__dugmeler', '.reel__kaynak', '.reel__damga', '.reel__alt']) assert.equal(await opaklik(`.reel[data-aktif] ${x}`), 0, x);
  // Kur'an'ın nuru sayfadan geniştir ama sayfa yana kaymaz (yana sürükleyince içerik yerinde kalır)
  const govde = page.locator(`${s} .alt-sayfa__govde`);
  assert.equal(await govde.evaluate((g) => getComputedStyle(g).overflowX), 'hidden');
  const kutu = await page.locator(s).boundingBox();
  const yana = await surukle(page, 320, 80, kutu.y + 140);
  await yana.birak();
  await page.waitForTimeout(200);
  assert.equal(await govde.evaluate((g) => g.scrollLeft), 0);
  assert.equal(Math.round((await page.locator(`${s} .menba__eser`).boundingBox()).x), 24);
  // kaydırılınca çekilen başlık görünmezken dokunuş almaz (altındaki düğmeye dokunulur, gövde oradan da kayar);
  // künye açılınca sayfa ekrana sığmaz, kaydırılır
  const ust = page.locator(`${s} .alt-sayfa__ust`);
  assert.equal(await ust.evaluate((e) => getComputedStyle(e).pointerEvents), 'auto');
  await page.locator(`${s} .menba__kunye-ozet`).click();
  await govde.evaluate((g) => g.scrollTo({ top: g.scrollHeight }));
  await page.waitForFunction(() => document.querySelector('.alt-sayfa.acik').hasAttribute('data-kaydi'));
  assert.equal(await ust.evaluate((e) => getComputedStyle(e).pointerEvents), 'none');
  const ustKutu = await ust.boundingBox();
  assert.equal(await page.evaluate(([x, y]) => !!document.elementFromPoint(x, y)?.closest('.alt-sayfa__ust'), [ustKutu.x + ustKutu.width / 2, ustKutu.y + ustKutu.height / 2]), false);
  await govde.evaluate((g) => g.scrollTo({ top: 0 }));
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa'));
  // kapanınca pencereye eklenen dinleyici kalkar (kapanan sayfa bellekte kalmaz)
  assert.equal(await boyutDinleyicileri(), dinleyiciOnce);
});

await adim('Menba açıkken Tab odağı pencerenin içinde tutar', async () => {
  await page.locator('.reel[data-aktif] .reel__dugme--menba').click();
  await page.waitForSelector('.alt-sayfa.acik');
  const odaklar = [];
  for (let i = 0; i < 5; i++) {
    await page.keyboard.press('Tab');
    odaklar.push(await page.evaluate(() => (document.activeElement.closest('.alt-sayfa') ? document.activeElement.tagName : 'DIŞARI')));
  }
  assert.ok(!odaklar.includes('DIŞARI'), odaklar.join(','));
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
});

await adim('Neşret paylaşım bağlantısını verir (paylaşım menüsü yoksa kopyalar)', async () => {
  await page.evaluate(() => {
    // Masaüstü Chromium'da paylaşım menüsü yok; kopyalama yolunu sınarız
    Object.defineProperty(navigator, 'share', { value: undefined, configurable: true });
  });
  await page.locator('.reel[data-aktif] .reel__dugme--nesret').click();
  await page.waitForSelector('.akis__bildirim.gorunur');
  assert.equal(await page.locator('.akis__bildirim').innerText(), 'Bağlantı kopyalandı');
  assert.equal(await page.evaluate(() => navigator.clipboard.readText()), `https://emreks53.github.io/A/v/${F}/`);
});

await adim('paylaşım menüsü varsa bağlantı onunla gönderilir', async () => {
  await page.evaluate(() => {
    window.__paylasilan = null;
    Object.defineProperty(navigator, 'share', { value: async (d) => (window.__paylasilan = d), configurable: true });
  });
  await page.locator('.akis').evaluate((a) => a.scrollTo({ top: a.clientHeight }));
  await page.waitForFunction((i) => document.querySelector('.reel[data-aktif]')?.dataset.id === i, I);
  await page.locator('.reel[data-aktif] .reel__dugme--nesret').click();
  await page.waitForFunction(() => window.__paylasilan);
  assert.deepEqual(await page.evaluate(() => window.__paylasilan), {
    title: 'On Yedinci Lem’a’dan',
    text: 'On Yedinci Lem’a’dan',
    url: 'https://emreks53.github.io/A/v/ihlas/',
  });
});

await adim('Neşret\'e çift dokunuş tek paylaşım açar', async () => {
  await page.evaluate(() => {
    window.__paylasimSayisi = 0;
    Object.defineProperty(navigator, 'share', {
      value: () => {
        window.__paylasimSayisi++;
        return new Promise((r) => setTimeout(r, 400));
      },
      configurable: true,
    });
  });
  await page.locator('.reel[data-aktif] .reel__dugme--nesret').dblclick();
  await page.waitForTimeout(600);
  assert.equal(await page.evaluate(() => window.__paylasimSayisi), 1);
});

/** Akıştaki her videonun oynatma hızı ve üç noktanın altındaki yazı */
const hizlar = (p) =>
  p.locator('.reel').evaluateAll((l) =>
    l.map((r) => {
      const v = r.querySelector('video');
      const ad = r.querySelector('.reel__dugme--diger .reel__dugme-ad');
      return { id: r.dataset.id, hiz: v.playbackRate, varsayilan: v.defaultPlaybackRate, yazi: ad.hidden ? null : ad.textContent };
    }),
  );

/** Üç noktaya dokunup "Hız" satırını açar (seçenekler gelince, çift dokunuş süresi geçince döner) */
const hizSecenekleri = async (p) => {
  await p.locator('.reel[data-aktif] .reel__dugme--diger').click();
  await p.waitForSelector('.alt-sayfa.acik .ayar__satir');
  await p.waitForTimeout(400);
  await p.locator('.alt-sayfa.acik .ayar__satir[data-ayar="hiz"]').click();
  await p.waitForSelector('.alt-sayfa.acik .hiz__secenek');
  await p.waitForTimeout(400);
};

await adim('üç noktaya dokununca Ayarlar açılır: üstte Hız (Normal), altında Çözünürlük (720p); Hız\'a dokununca 0,5× 0,75× Normal 1,25× 1,5×, Normal seçili, sol üstte "‹ Ayarlar"; video sürer', async () => {
  await page.locator('.reel[data-aktif] .reel__dugme--diger').click();
  await page.waitForSelector('.alt-sayfa.acik');
  const s = '.alt-sayfa.acik';
  assert.equal(await page.locator(s).evaluate((e) => e.classList.contains('alt-sayfa--hiz')), true);
  assert.equal(await page.locator(`${s} .alt-sayfa__baslik`).innerText(), 'AYARLAR');
  assert.equal(await page.locator(s).getAttribute('aria-modal'), 'true');
  assert.deepEqual(await page.locator(`${s} .ayar__ad`).allInnerTexts(), ['Hız', 'Çözünürlük']);
  assert.deepEqual(await page.locator(`${s} .ayar__deger`).allInnerTexts(), ['Normal', '720p']);
  assert.deepEqual(await page.locator(`${s} .ayar__satir`).evaluateAll((l) => l.map((d) => d.getAttribute('aria-label'))), ['Hız: Normal', 'Çözünürlük: 720p']);
  await page.waitForTimeout(450);
  const satirlar = await page.locator(`${s} .ayar__satir`).evaluateAll((l) => l.map((d) => d.getBoundingClientRect()).map((r) => ({ ust: r.top, alt: r.bottom, h: r.height })));
  assert.ok(satirlar[0].alt <= satirlar[1].ust + 1 && satirlar.every((r) => r.h >= 48 && r.alt <= 844), JSON.stringify(satirlar));
  // Hız satırı: seçenekler; "‹ Ayarlar" geri götürür
  await page.locator(`${s} .ayar__satir[data-ayar="hiz"]`).click();
  await page.waitForSelector(`${s} .hiz__secenek`);
  assert.equal(await page.locator(`${s} .alt-sayfa__baslik`).innerText(), 'HIZ');
  assert.equal(await page.locator(`${s} .ayar__geri`).innerText(), 'Ayarlar');
  assert.deepEqual(await page.locator(`${s} .hiz__secenek`).allInnerTexts(), ['0,5×', '0,75×', 'Normal', '1,25×', '1,5×']);
  assert.deepEqual(await page.locator(`${s} .hiz__secenek`).evaluateAll((l) => l.map((d) => d.getAttribute('aria-pressed'))), ['false', 'false', 'true', 'false', 'false']);
  await page.waitForTimeout(400);
  await page.locator(`${s} .ayar__geri`).click();
  await page.waitForSelector(`${s} .ayar__satir`);
  assert.equal(await page.locator(`${s} .alt-sayfa__baslik`).innerText(), 'AYARLAR');
  assert.equal(await page.locator(`${s} .hiz__secenek`).count(), 0);
  await page.waitForTimeout(400);
  await page.locator(`${s} .ayar__satir[data-ayar="hiz"]`).click();
  await page.waitForSelector(`${s} .hiz__secenek`);
  // seçeneklerin her biri en az 48 px yüksek ve sayfa ekrana sığar
  await page.waitForTimeout(400);
  const kutular = await page.locator(`${s} .hiz__secenek`).evaluateAll((l) => l.map((d) => d.getBoundingClientRect()).map((r) => ({ h: r.height, sigar: r.bottom <= innerHeight })));
  assert.ok(kutular.every((k) => k.h >= 48 && k.sigar), JSON.stringify(kutular));
  // sayfa açıkken videonun üstündeki düğmeler çekilir; video durmaz
  assert.equal(await opaklik('.reel[data-aktif] .reel__dugmeler'), 0);
  assert.equal(await duruyor(I), false);
});

await adim('1,5× seçilince sayfa kapanır; bütün videolar 1,5 hızla oynar, üç noktanın altında "1,5×" yazar', async () => {
  await page.locator('.alt-sayfa.acik .hiz__secenek[data-hiz="1.5"]').click();
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  await page.waitForSelector('.akis__bildirim.gorunur');
  assert.equal(await page.locator('.akis__bildirim').innerText(), 'Hız: 1,5×');
  assert.deepEqual(await hizlar(page), [
    { id: F, hiz: 1.5, varsayilan: 1.5, yazi: '1,5×' },
    { id: I, hiz: 1.5, varsayilan: 1.5, yazi: '1,5×' },
  ]);
  assert.equal(await page.locator('.reel[data-aktif] .reel__dugme--diger').getAttribute('aria-label'), 'Ayarlar: hız 1,5×, çözünürlük 720p');
  await page.waitForTimeout(300);
  assert.equal(await opaklik('.reel[data-aktif] .reel__dugmeler'), 1);
  assert.deepEqual(await gorunenDugmeler(page), ['Menba', 'Neşret', '1,5×']);
  // hız gerçekten 1,5: bir saniyede videoda bir buçuk saniye ilerlenir
  const olc = () => page.locator('.reel[data-aktif] video').evaluate((v) => ({ t: v.currentTime, an: performance.now() }));
  const a = await olc();
  await page.waitForTimeout(1500);
  const b = await olc();
  const oran = (b.t - a.t) / ((b.an - a.an) / 1000);
  assert.ok(oran > 1.25 && oran < 1.75, `oran ${oran}`);
  // kaydırınca gelen video da aynı hızla oynar
  await page.locator('.akis').evaluate((a) => a.scrollTo({ top: 0 }));
  await page.waitForFunction((f) => document.querySelector('.reel[data-aktif]')?.dataset.id === f, F);
  await oynuyor(F);
  assert.equal(await page.locator(`.reel[data-id="${F}"] video`).evaluate((v) => v.playbackRate), 1.5);
  await page.locator('.akis').evaluate((a) => a.scrollTo({ top: a.clientHeight }));
  await page.waitForFunction((i) => document.querySelector('.reel[data-aktif]')?.dataset.id === i, I);
  await oynuyor(I);
});

await adim('klavyeyle: Enter Ayarlar\'ı açar (odak Hız satırında, değeri 1,5×), Enter seçenekleri (odak seçili hızda); Escape kapatır (Oku açık kalır), odak üç noktaya döner; Normal\'e dönülür', async () => {
  const diger = page.locator('.reel[data-aktif] .reel__dugme--diger');
  await diger.focus();
  await page.keyboard.press('Enter');
  await page.waitForSelector('.alt-sayfa.acik');
  assert.equal(await page.evaluate(() => document.activeElement?.getAttribute('aria-label')), 'Hız: 1,5×');
  await page.keyboard.press('Enter');
  await page.waitForSelector('.alt-sayfa.acik .hiz__secenek');
  assert.equal(await page.evaluate(() => document.activeElement?.dataset.hiz), '1.5');
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  assert.equal(await page.evaluate(() => document.getElementById('app').dataset.sekme), 'oku');
  assert.ok(await page.evaluate(() => document.activeElement?.classList.contains('reel__dugme--diger')));
  // hız değişmedi
  assert.equal(await page.locator('.reel[data-aktif] video').evaluate((v) => v.playbackRate), 1.5);
  await page.keyboard.press('Enter');
  await page.waitForSelector('.alt-sayfa.acik .ayar__satir');
  await page.keyboard.press('Enter');
  await page.waitForSelector('.alt-sayfa.acik .hiz__secenek');
  await page.keyboard.press('Shift+Tab');
  await page.keyboard.press('Shift+Tab');
  assert.equal(await page.evaluate(() => document.activeElement?.dataset.hiz), '1');
  await page.keyboard.press('Enter');
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  await page.waitForFunction(() => document.querySelector('.akis__bildirim').textContent === 'Hız: Normal');
  assert.deepEqual(await hizlar(page), [
    { id: F, hiz: 1, varsayilan: 1, yazi: null },
    { id: I, hiz: 1, varsayilan: 1, yazi: null },
  ]);
  assert.ok(await page.evaluate(() => document.activeElement?.classList.contains('reel__dugme--diger')));
  await page.waitForTimeout(300);
  assert.deepEqual(await gorunenDugmeler(page), ['Menba', 'Neşret', '']);
  assert.equal(await diger.getAttribute('aria-label'), 'Ayarlar: hız Normal, çözünürlük 720p');
});

await adim('Ayarlar perdeye dokununca kapanır; hata alıp yeniden yüklenen video seçili hızı korur', async () => {
  await hizSecenekleri(page);
  await page.locator('.alt-sayfa.acik .hiz__secenek[data-hiz="0.75"]').click();
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  await page.locator('.reel[data-aktif] .reel__dugme--diger').click();
  await page.waitForSelector('.alt-perde.acik');
  assert.equal(await page.evaluate(() => document.activeElement?.dataset.ayar), undefined, 'dokunuşla açılınca odak satıra geçmez');
  await page.waitForTimeout(450);
  await page.mouse.click(195, 120);
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  assert.equal(await page.locator('.reel[data-aktif] video').evaluate((v) => v.playbackRate), 0.75);
  // load() hızı defaultPlaybackRate'e döndürür: seçili hız korunur
  const yeniden = await page.locator('.reel[data-aktif] video').evaluate(async (v) => {
    v.load();
    await new Promise((r) => v.addEventListener('loadedmetadata', r, { once: true }));
    return v.playbackRate;
  });
  assert.equal(yeniden, 0.75);
  await page.locator('.reel[data-aktif] video').evaluate((v) => v.play());
  await oynuyor(I);
  // Normal'e dön (sonraki adımlar normal hızda)
  await hizSecenekleri(page);
  await page.locator('.alt-sayfa.acik .hiz__secenek[data-hiz="1"]').click();
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  assert.equal(await page.locator('.reel[data-aktif] video').evaluate((v) => v.playbackRate), 1);
  await page.waitForTimeout(300);
});

await adim('çift dokunuş: hız seçeneğine iki kez dokununca hız değişir, video durmaz; üç noktaya iki kez dokununca Ayarlar açık kalır (ikinci dokunuş satır açmaz)', async () => {
  const dokun = async (secici) => {
    const k = await page.locator(secici).boundingBox();
    await page.touchscreen.tap(k.x + k.width / 2, k.y + k.height / 2);
  };
  // (önceki adımda kapanan sayfanın perdesi kalkana dek dokunuşları tutar)
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa, .alt-perde'));
  await dokun('.reel[data-aktif] .reel__dugme--diger');
  await page.waitForSelector('.alt-sayfa.acik');
  await page.waitForTimeout(450);
  await dokun('.alt-sayfa.acik .ayar__satir[data-ayar="hiz"]');
  await page.waitForSelector('.alt-sayfa.acik .hiz__secenek');
  await page.waitForTimeout(450);
  const secenek = await page.locator('.alt-sayfa.acik .hiz__secenek[data-hiz="1.25"]').boundingBox();
  await page.touchscreen.tap(secenek.x + secenek.width / 2, secenek.y + secenek.height / 2);
  await page.waitForTimeout(120);
  await page.touchscreen.tap(secenek.x + secenek.width / 2, secenek.y + secenek.height / 2);
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa'));
  await page.waitForTimeout(300);
  assert.equal(await duruyor(I), false, 'ikinci dokunuş videoyu durdurmamalı');
  assert.equal(await page.locator('.reel[data-aktif]').getAttribute('data-durum'), '');
  assert.equal(await page.locator('.reel[data-aktif] video').evaluate((v) => v.playbackRate), 1.25);
  // sayfayı tutamağına çift dokunarak kapatmak da videoyu durdurmaz
  await dokun('.reel[data-aktif] .reel__dugme--menba');
  await page.waitForSelector('.alt-sayfa.acik');
  await page.waitForTimeout(450);
  const t = await page.locator('.alt-sayfa.acik .alt-sayfa__tutamak').boundingBox();
  await page.touchscreen.tap(t.x + t.width / 2, t.y + t.height / 2);
  await page.waitForTimeout(100);
  await page.touchscreen.tap(t.x + t.width / 2, t.y + t.height / 2);
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa, .alt-perde'));
  await page.waitForTimeout(200);
  assert.equal(await duruyor(I), false, 'tutamağa ikinci dokunuş videoyu durdurmamalı');
  // üç noktaya çift dokunuş: sayfa açılır ve açık kalır
  const d = await page.locator('.reel[data-aktif] .reel__dugme--diger').boundingBox();
  await page.touchscreen.tap(d.x + d.width / 2, d.y + d.height / 2);
  await page.waitForTimeout(120);
  await page.touchscreen.tap(d.x + d.width / 2, d.y + d.height / 2);
  await page.waitForTimeout(500);
  assert.equal(await page.locator('.alt-sayfa.acik.alt-sayfa--hiz').count(), 1);
  assert.equal(await page.locator('.alt-sayfa.acik .alt-sayfa__baslik').innerText(), 'AYARLAR');
  assert.equal(await page.locator('.alt-sayfa.acik .ayar__satir').count(), 2);
  // "‹ Ayarlar"a çift dokunuş: sayfa kısalır, ikinci dokunuş perdeye düşse de sayfa kapanmaz (Hız'dan ve Çözünürlük'ten)
  for (const ayar of ['hiz', 'cozunurluk']) {
    await dokun(`.alt-sayfa.acik .ayar__satir[data-ayar="${ayar}"]`);
    await page.waitForSelector('.alt-sayfa.acik .ayar__geri');
    await page.waitForTimeout(450);
    const g = await page.locator('.alt-sayfa.acik .ayar__geri').boundingBox();
    await page.touchscreen.tap(g.x + g.width / 2, g.y + g.height / 2);
    await page.waitForTimeout(120);
    await page.touchscreen.tap(g.x + g.width / 2, g.y + g.height / 2);
    await page.waitForTimeout(500);
    assert.equal(await page.locator('.alt-sayfa.acik.alt-sayfa--hiz').count(), 1, `${ayar}: sayfa açık kalmalı`);
    assert.equal(await page.locator('.alt-sayfa.acik .alt-sayfa__baslik').innerText(), 'AYARLAR');
    assert.equal(await page.locator('.alt-sayfa.acik .ayar__satir').count(), 2);
  }
  // Normal'e dön
  await page.locator('.alt-sayfa.acik .ayar__satir[data-ayar="hiz"]').click();
  await page.waitForSelector('.alt-sayfa.acik .hiz__secenek');
  await page.waitForTimeout(400);
  await page.locator('.alt-sayfa.acik .hiz__secenek[data-hiz="1"]').click();
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa'));
  assert.equal(await page.locator('.reel[data-aktif] video').evaluate((v) => v.playbackRate), 1);
  await oynuyor(I);
});

await adim('Çözünürlük: 720p 480p 360p (4K ve 1080p yok); 480p seçilince sayfa kapanır, video kaldığı saniyeden 480p sürümüyle sürer, seçim cihazda saklanır; 720p\'ye dönülür', async () => {
  const kaynaklar = () => page.locator('.reel video').evaluateAll((l) => l.map((v) => v.getAttribute('src')).filter(Boolean).map((a) => new URL(a, location.href).pathname.replace(/^\/A\//, '')));
  assert.deepEqual((await kaynaklar()).sort(), [`videolar/${F}.mp4`, `videolar/${I}.mp4`]);
  await page.locator('.reel[data-aktif] .reel__dugme--diger').click();
  await page.waitForSelector('.alt-sayfa.acik .ayar__satir');
  await page.waitForTimeout(400);
  await page.locator('.alt-sayfa.acik .ayar__satir[data-ayar="cozunurluk"]').click();
  await page.waitForSelector('.alt-sayfa.acik .hiz__secenek');
  const s = '.alt-sayfa.acik';
  assert.equal(await page.locator(`${s} .alt-sayfa__baslik`).innerText(), 'ÇÖZÜNÜRLÜK');
  assert.deepEqual(await page.locator(`${s} .hiz__secenek`).allInnerTexts(), ['720p', '480p', '360p']);
  assert.deepEqual(await page.locator(`${s} .hiz__secenek`).evaluateAll((l) => l.map((d) => d.getAttribute('aria-pressed'))), ['true', 'false', 'false']);
  await page.waitForTimeout(400);
  await oynuyor(I);
  // ayrılınan önceki video 5. saniyedeymiş gibi (eski hata: geri gelince oradan sürüyordu)
  const fAyrilis = await page.locator(`.reel[data-id="${F}"] video`).evaluate((v) => {
    v.currentTime = Math.min(5, v.duration - 1);
    return v.currentTime;
  });
  assert.ok(fAyrilis > 2, `${F} ayrılırken ${fAyrilis}`);
  const once = await page.locator('.reel[data-aktif] video').evaluate((v) => v.currentTime);
  await page.locator(`${s} .hiz__secenek[data-cozunurluk="480"]`).click();
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  await page.waitForFunction(() => document.querySelector('.akis__bildirim').textContent === 'Çözünürlük: 480p');
  assert.deepEqual((await kaynaklar()).sort(), [`videolar/480/${F}.mp4`, `videolar/480/${I}.mp4`]);
  await page.waitForFunction(() => {
    const v = document.querySelector('.reel[data-aktif] video');
    return v.videoHeight === 854 && !v.paused && v.readyState >= 3;
  });
  const sonra = await page.locator('.reel[data-aktif] video').evaluate((v) => v.currentTime);
  assert.ok(sonra >= once - 0.3, `kaldığı yerden sürmeli: ${once} → ${sonra}`);
  // geçişten sonra dışarıdan (medya tuşu, kulaklık) durdurma yine kullanıcının durdurması sayılır
  await page.locator('.reel[data-aktif] video').evaluate((v) => v.pause());
  await page.waitForFunction(() => document.querySelector('.reel[data-aktif]').dataset.durum === 'durdu');
  await page.locator('.reel[data-aktif] video').evaluate((v) => v.play());
  await page.waitForFunction(() => document.querySelector('.reel[data-aktif]').dataset.durum === '');
  assert.equal(await page.locator('.reel[data-aktif] .reel__dugme--diger').getAttribute('aria-label'), 'Ayarlar: hız Normal, çözünürlük 480p');
  assert.equal(await page.evaluate(() => localStorage.getItem('oku-cozunurluk')), '480');
  // yeniden açılan uygulama seçimi hatırlar
  const p2 = await context.newPage();
  try {
    await p2.goto(base + `#/oku/${I}`);
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video')?.getAttribute('src'));
    assert.match(await p2.locator('.reel[data-aktif] video').getAttribute('src'), /videolar\/480\/ihlas\.mp4$/);
  } finally {
    await p2.close();
  }
  // ayrılınan video (çözünürlük değişirken izlenmeyen) geri gelince yine baştan başlar
  await page.locator('.akis').evaluate((a) => a.scrollTo({ top: 0 }));
  await page.waitForFunction((f) => document.querySelector('.reel[data-aktif]')?.dataset.id === f, F);
  await page.waitForFunction((f) => {
    const v = document.querySelector(`.reel[data-id="${f}"] video`);
    return v.videoHeight === 854 && !v.paused && v.currentTime > 0.3;
  }, F);
  await page.waitForTimeout(300);
  const fSaniye = await page.locator(`.reel[data-id="${F}"] video`).evaluate((v) => v.currentTime);
  assert.ok(fSaniye < 2, `${F} baştan başlamalı: ${fSaniye} (ayrılırken ${fAyrilis})`);
  await page.locator('.akis').evaluate((a) => a.scrollTo({ top: a.clientHeight }));
  await page.waitForFunction((i) => document.querySelector('.reel[data-aktif]')?.dataset.id === i, I);
  await oynuyor(I);
  // 720p'ye dön
  await page.locator('.reel[data-aktif] .reel__dugme--diger').click();
  await page.waitForSelector('.alt-sayfa.acik .ayar__satir');
  assert.deepEqual(await page.locator(`${s} .ayar__deger`).allInnerTexts(), ['Normal', '480p']);
  await page.waitForTimeout(400);
  await page.locator(`${s} .ayar__satir[data-ayar="cozunurluk"]`).click();
  await page.waitForSelector(`${s} .hiz__secenek`);
  await page.waitForTimeout(400);
  await page.locator(`${s} .hiz__secenek[data-cozunurluk="720"]`).click();
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  assert.deepEqual((await kaynaklar()).sort(), [`videolar/${F}.mp4`, `videolar/${I}.mp4`]);
  await oynuyor(I);
  assert.equal(await page.evaluate(() => localStorage.getItem('oku-cozunurluk')), '720');
});

await adim('Menba: Lem’alar, On Yedinci Lem’a, 154. sayfa; künyesiz videoda künye yok; tutamak kapatır', async () => {
  await page.locator('.reel[data-aktif] .reel__dugme--menba').click();
  await page.waitForSelector('.alt-sayfa.acik');
  const s = '.alt-sayfa.acik';
  assert.equal(await page.locator(`${s} .menba__eser`).innerText(), 'Lem’alar');
  assert.deepEqual(await page.locator(`${s} .menba__yer li`).allTextContents(), ['On Yedinci Lem’a', '154. sayfa']);
  assert.deepEqual(await page.locator(`${s} .menba__etiketler li`).allTextContents(), ['#İhlas', '#Şefkat']);
  // resim videoya göre değişmez: hiçbir cilt çekilmez
  assert.equal(await page.locator(`${s} .menba__resim .raf > li`).count(), 14);
  assert.equal(await page.locator(`${s} .menba__kunye`).count(), 0);
  assert.equal(await page.locator(`${s} .menba__uyari`).count(), 1);
  await page.locator(`${s} .alt-sayfa__tutamak`).click();
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  await page.waitForTimeout(300);
  assert.equal(await opaklik('.reel[data-aktif] .reel__dugmeler'), 1);
});

await adim('ilerleme çizgisine dokununca videoda o yere gidilir', async () => {
  const c = await page.locator('.reel[data-aktif] .reel__ilerleme').boundingBox();
  await page.mouse.click(c.x + c.width / 2, c.y + c.height / 2);
  const oran = await page.locator('.reel[data-aktif] video').evaluate((v) => v.currentTime / v.duration);
  assert.ok(Math.abs(oran - 0.5) < 0.05, `oran ${oran}`);
});

await adim('Escape ile Oku\'dan çıkılır (ana ekrana dönülür), Oku\'ya dönünce aynı video sürer', async () => {
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
  assert.ok(['', '#/'].includes(new URL(page.url()).hash));
  await page.waitForTimeout(200);
  assert.equal(await duruyor(I), true);
  await page.locator('.tab--oku').click();
  await oynuyor(I);
  assert.equal(new URL(page.url()).hash, `#/oku/${I}`);
});

await adim('az sürükleyince yerine döner; sağa çekince Oku kapanır, altından ana ekran görünür', async () => {
  await page.waitForTimeout(500); // Oku sağdan kayarak açılırken (0,36 sn) değil, yerine oturunca
  const az = await surukle(page, 40, 110, 420);
  assert.equal(await page.locator('#view-ana').getAttribute('data-alttan'), '');
  await az.birak();
  await page.waitForTimeout(500);
  assert.equal(new URL(page.url()).hash, `#/oku/${I}`);
  assert.equal(await page.locator('#view-ana').getAttribute('data-alttan'), null);
  assert.equal(await duruyor(I), false, 'kısa sürükleme videoyu durdurmamalı');
  const cok = await surukle(page, 40, 320, 420);
  const kayma = await page.locator('#view-oku').evaluate((e) => new DOMMatrix(getComputedStyle(e).transform).m41);
  assert.ok(kayma > 200, `ekran parmağı izlemeli: ${kayma}`);
  await cok.birak();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
  await page.waitForTimeout(400);
  assert.equal(await duruyor(I), true);
  assert.equal(await page.locator('#view-oku').evaluate((e) => e.style.transform), '');
  await page.locator('.tab--oku').click();
  await oynuyor(I);
});

await adim('klavyeyle ↑/↓ video değişir, odak yeni videoya geçer', async () => {
  await page.locator('.reel[data-aktif] .reel__dugme--nesret').focus();
  await page.keyboard.press('ArrowUp');
  await page.waitForFunction((f) => document.querySelector('.reel[data-aktif]')?.dataset.id === f, F);
  assert.equal(await page.evaluate(() => document.activeElement.closest('.reel')?.dataset.id), F);
  assert.ok(await page.evaluate(() => document.activeElement.classList.contains('reel__dugme--nesret')));
  await page.keyboard.press('ArrowDown');
  await page.waitForFunction((i) => document.querySelector('.reel[data-aktif]')?.dataset.id === i, I);
  assert.equal(await page.evaluate(() => document.activeElement.closest('.reel')?.dataset.id), I);
});

await adim('ilerleme çizgisi odaklıyken boşluk durdurur (video değiştirmez), ←/→ ileri geri sarar', async () => {
  await page.locator('.reel[data-aktif] .reel__ilerleme').focus();
  await page.keyboard.press(' ');
  await page.waitForTimeout(300);
  assert.equal(await aktif(), I);
  assert.equal(await duruyor(I), true);
  const t0 = await page.locator('.reel[data-aktif] video').evaluate((v) => v.currentTime);
  await page.keyboard.press('ArrowRight');
  const t1 = await page.locator('.reel[data-aktif] video').evaluate((v) => v.currentTime);
  assert.ok(Math.abs(t1 - t0 - 5) < 0.6, `${t0} → ${t1}`);
  await page.keyboard.press('ArrowUp');
  assert.equal(await aktif(), I, 'kaydırıcıda ↑ video değiştirmemeli');
  await page.keyboard.press(' ');
  await oynuyor(I);
});

await adim('medya tuşuyla durdurma kullanıcının durdurması sayılır: arka plandan dönünce başlamaz, Oku yeniden açılınca kaldığı yerden oynar; medya tuşuyla oynatınca çizgi yürür', async () => {
  const video = page.locator('.reel[data-aktif] video');
  const durdur = async () => {
    await video.evaluate((v) => v.pause());
    await page.waitForFunction(() => document.querySelector('.reel[data-aktif]').dataset.durum === 'durdu');
  };
  await durdur();
  await gorunurluk(page, 'hidden');
  await gorunurluk(page, 'visible');
  await page.waitForTimeout(400);
  assert.equal(await duruyor(I), true, 'arka plandan dönünce kendiliğinden başlamaz');
  const kalan = await video.evaluate((v) => v.currentTime);
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
  await page.locator('.tab--oku').click();
  await page.waitForFunction((k) => {
    const v = document.querySelector('.reel[data-aktif] video');
    return !v.paused && v.currentTime > k;
  }, kalan);
  assert.ok((await video.evaluate((v) => v.currentTime)) < kalan + 3, 'kaldığı yerden');
  await durdur();
  await video.evaluate((v) => v.play());
  const olc = () => page.locator('.reel[data-aktif] .reel__ilerleme-dolu').evaluate((e) => e.style.transform);
  const a = await olc();
  await page.waitForTimeout(1200);
  assert.notEqual(await olc(), a);
});

await adim('paylaşım bağlantısı videoyu açar (önizleme etiketleriyle)', async () => {
  const yanit = await page.request.get(base + 'v/ihlas/');
  const html = await yanit.text();
  assert.match(html, /<meta property="og:title" content="On Yedinci Lem’a’dan" \/>/);
  assert.match(html, /og:description" content="Nur-u Hakikat’te izleyin\. Menba: Lem’alar, On Yedinci Lem’a, 154\. sayfa · #İhlas · #Şefkat"/);
  assert.match(html, /og:image" content="https:\/\/emreks53\.github\.io\/A\/videolar\/ihlas-onizleme\.jpg"/);
  await page.goto(base + 'v/ihlas/');
  await page.waitForURL(/#\/oku\/ihlas$/);
  await oynuyor(I);
  // Bağlantıyla doğrudan açılınca altında ana ekran vardır: alt menüde hiçbir sekme seçili değildir
  assert.equal(await page.locator('.tab[aria-current]').count(), 0);
  // Bağlantıyla doğrudan açılınca çıkış ana ekrana gider; odak gizli Oku'da kalmaz
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
  assert.equal(await page.evaluate(() => !!document.activeElement?.closest('#view-oku')), false);
});

await adim('kendiliğinden oynatmaya izin vermeyen tarayıcıda video durur, ortada soluk ▶ kalır; dokununca sesli başlar (ses kapatıp açma yok)', async () => {
  const b2 = await playwright.chromium.launch({ args: ['--autoplay-policy=document-user-activation-required'] });
  const p2 = await (await b2.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true })).newPage();
  try {
    await p2.goto(base + `v/${F}/`);
    await p2.waitForSelector('.reel[data-aktif][data-durum="dokun"] .reel__durum svg');
    assert.equal(await p2.locator('.reel[data-aktif] video').evaluate((v) => v.paused && !v.muted), true);
    await p2.waitForTimeout(400);
    const simge = await p2.evaluate(() => {
      const d = document.querySelector('.reel[data-aktif] .reel__durum');
      const s = document.querySelector('.reel[data-aktif] .reel__sahne').getBoundingClientRect();
      const r = d.querySelector('svg').getBoundingClientRect();
      return { boy: r.width, opaklik: Number(getComputedStyle(d).opacity), ortaX: Math.abs(r.left + r.width / 2 - (s.left + s.width / 2)), ortaY: Math.abs(r.top + r.height / 2 - (s.top + s.height / 2)) };
    });
    assert.ok(simge.boy <= 40 && simge.opaklik <= 0.65 && simge.ortaX < 1 && simge.ortaY < 1, JSON.stringify(simge));
    // ses göstergesi ya da "sesi aç" bildirimi yok; ekranda yalnız Menba, Neşret ve üç nokta
    assert.equal(await p2.locator('.akis__sessiz').count(), 0);
    assert.equal(await p2.locator('.akis__bildirim.gorunur').count(), 0);
    assert.deepEqual(await gorunenDugmeler(p2), ['Menba', 'Neşret', '']);
    const sahne = await p2.locator('.reel[data-aktif] .reel__sahne').boundingBox();
    await p2.mouse.click(sahne.x + sahne.width / 2, sahne.y + sahne.height / 2);
    await p2.waitForFunction(() => {
      const v = document.querySelector('.reel[data-aktif] video');
      return !v.muted && !v.paused;
    });
    assert.equal(await p2.locator('.reel[data-aktif]').getAttribute('data-durum'), '');
    assert.equal(await p2.locator('.reel[data-aktif] .reel__durum').evaluate((e) => e.childElementCount), 0);
  } finally {
    await b2.close();
  }
});

await adim('önceden yüklenirken hata alan video kaydırınca yeniden yüklenip oynar', async () => {
  const b3 = await playwright.chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const c3 = await b3.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  const p3 = await c3.newPage();
  try {
    let engelle = true;
    await p3.route('**/ihlas.mp4', (r) => (engelle ? r.abort() : r.continue()));
    await p3.goto(base + `#/oku/${F}`);
    await p3.waitForFunction(() => document.querySelector('.reel[data-id="ihlas"] video').error);
    engelle = false;
    await p3.locator('.akis').evaluate((a) => a.scrollTo({ top: a.clientHeight }));
    await p3.waitForFunction(() => {
      const v = document.querySelector('.reel[data-id="ihlas"] video');
      return !v.paused && v.currentTime > 0.3 && !v.error;
    });
    assert.equal(await p3.locator('.reel[data-id="ihlas"]').getAttribute('data-durum'), '');
  } finally {
    await b3.close();
  }
});

await adim('telefon tarayıcısında (390 x 664) video kenardan kenara; yanlarda bulanık bant yok', async () => {
  await page.setViewportSize({ width: 390, height: 664 });
  await page.goto(base + `#/oku/${F}`);
  await page.waitForFunction(() => document.querySelector('.reel[data-aktif]'));
  const r = await page.locator('.reel[data-aktif]').evaluate((e) => ({
    sahne: e.querySelector('.reel__sahne').getBoundingClientRect().width,
    video: getComputedStyle(e.querySelector('video')).objectFit,
    arka: getComputedStyle(e, '::before').content,
    dugme: innerHeight - e.querySelector('.reel__dugmeler').getBoundingClientRect().bottom,
  }));
  assert.ok(Math.abs(r.sahne - 390) < 0.5, `sahne ${r.sahne}`);
  assert.equal(r.video, 'cover');
  assert.equal(r.arka, 'none');
  // Düğmeler altyazı bandının (karenin %64-82'si) üstünde
  assert.ok(r.dugme >= 664 * 0.38 - 1, `düğmeler altyazının üstünde olmalı: ${r.dugme}`);
  await page.setViewportSize({ width: 390, height: 844 });
});

await adim('alçak, yatay telefon ekranında da üç düğme ekranın içinde, ses göstergesinin altında; Ayarlar\'ın iki satırı ve Hız\'ın beş seçeneği de görünür', async () => {
  for (const [w, h] of [[740, 300], [800, 280], [667, 375], [844, 390]]) {
    await page.setViewportSize({ width: w, height: h });
    await page.goto(base + `?yatay=${w}#/oku/${F}`);
    await page.waitForFunction(() => document.querySelector('.reel[data-aktif]'));
    await page.waitForTimeout(300);
    const kutular = await page.locator('.reel[data-aktif] .reel__dugme').evaluateAll((l) => l.map((d) => d.getBoundingClientRect()).map((r) => ({ ust: r.top, alt: r.bottom })));
    // ses göstergesi (görünürse) en çok 46 px'e iner
    assert.ok(kutular.every((k) => k.ust >= 46 && k.alt <= h), `${w}x${h}: ${JSON.stringify(kutular)}`);
    await page.locator('.reel[data-aktif] .reel__dugme--diger').click();
    await page.waitForSelector('.alt-sayfa.acik .ayar__satir');
    await page.waitForTimeout(450);
    const satirlar = await page.locator('.alt-sayfa.acik .ayar__satir').evaluateAll((l) => l.map((d) => Math.round(d.getBoundingClientRect().bottom)));
    assert.ok(satirlar.length === 2 && satirlar.every((b) => b <= h + 0.5), `${w}x${h} satırlar: ${satirlar}`);
    await page.locator('.alt-sayfa.acik .ayar__satir[data-ayar="hiz"]').click();
    await page.waitForSelector('.alt-sayfa.acik .hiz__secenek');
    await page.waitForTimeout(100);
    const secenekler = await page.locator('.alt-sayfa.acik .hiz__secenek').evaluateAll((l) => l.map((d) => d.getBoundingClientRect()).map((r) => Math.round(r.bottom)));
    assert.ok(secenekler.length === 5 && secenekler.every((b) => b <= h + 0.5), `${w}x${h} seçenekler: ${secenekler}`);
    await page.keyboard.press('Escape');
    await page.waitForFunction(() => !document.querySelector('.alt-sayfa'));
  }
  await page.setViewportSize({ width: 390, height: 844 });
});

await adim('bilinmeyen video adresi ilk videoyu açar, çökmez', async () => {
  await page.goto(base + '#/oku/boyle-bir-video-yok');
  await page.waitForFunction(() => document.querySelector('.reel[data-aktif]'));
  // (index.html adresteki videonun kapağını baştan ister: olmayan videonunki 404 olur, beklenir)
  const kapak = hatalar.indexOf('404 /A/videolar/boyle-bir-video-yok-kapak.jpg');
  if (kapak >= 0) hatalar.splice(kapak, 1);
});

bolum('kenz', 'Kenz');

await adim('Kenz ayrı ekran: açık ten rengi zeminde sade kütüphane; videolar kitap kitap, kitapta bölüm bölüm', async () => {
  await page.goto(base);
  await page.waitForSelector('.quote');
  await page.locator('.tab--kenz').click();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  assert.equal(new URL(page.url()).hash, '#/kenz');
  assert.equal(await page.locator('#view-ana').getAttribute('hidden'), '');
  assert.equal(await page.locator('#view-kenz').getAttribute('hidden'), null);
  assert.equal(await page.locator('#kenz-baslik').innerText(), 'Kenz');
  assert.equal(await page.locator('.tab--kenz').getAttribute('aria-current'), 'page');
  assert.equal(await temaRengi(), '#FBF6F2');
  await page.waitForTimeout(300);
  // seçili sekme kapsülsüz: koyu lacivert ve biraz kalın çizgili; öbürleri soluk lacivert
  const secim = await page.locator('.tab').evaluateAll((l) =>
    l.map((t) => [t.dataset.tab, getComputedStyle(t).color, getComputedStyle(t.querySelector('.tab__icon--dugum, .tab__deniz, .tab__icon--gunes')).strokeWidth]),
  );
  assert.deepEqual(secim, [
    ['oku', 'rgb(91, 104, 144)', '1.25px'],
    ['kenz', 'rgb(2, 32, 100)', '26px'],
    ['gunes', 'rgb(91, 104, 144)', '1.2px'],
  ]);
  // açık ten zemin, lacivert başlık
  assert.match(await page.locator('#view-kenz').evaluate((v) => getComputedStyle(v).backgroundImage), /linear-gradient/);
  assert.equal(await page.locator('.kenz__baslik').evaluate((b) => getComputedStyle(b).color), 'rgb(2, 32, 100)');
  const kitaplar = await page.locator('.kitap').evaluateAll((l) =>
    l.map((k) => ({
      ad: k.querySelector('.kitap__ad').textContent,
      sayi: k.querySelector('.kitap__sayi').textContent,
      mm: k.style.getPropertyValue('--mm'),
      bolumler: Array.from(k.querySelectorAll('.bolum'), (b) => ({
        ad: b.querySelector('.bolum__ad span').textContent,
        buyuk: getComputedStyle(b.querySelector('.bolum__ad')).textTransform,
        dil: b.querySelector('.bolum__ad').lang,
        kartlar: Array.from(b.querySelectorAll('a.kart'), (a) => [a.getAttribute('href'), a.getAttribute('aria-label')]),
        yer: Array.from(b.querySelectorAll('.kart__yer'), (y) => y.textContent),
        sure: Array.from(b.querySelectorAll('.kart__sure'), (y) => y.textContent),
        // konular: her biri kendi satırında (alt alta), kartın dışına taşmaz
        etiket: Array.from(b.querySelectorAll('.kart__etiketler'), (e) => {
          const kart = e.closest('.kart').getBoundingClientRect();
          const c = Array.from(e.children, (x) => [x.textContent, x.getBoundingClientRect()]);
          return [
            c.map(([t]) => t),
            c.every(([, r], i) => i === 0 || r.top >= c[i - 1][1].bottom - 0.5),
            c.every(([, r]) => r.right <= kart.right + 0.5),
          ];
        }),
      })),
    })),
  );
  assert.deepEqual(kitaplar, [
    {
      ad: 'Lem’alar',
      sayi: '1 video',
      mm: '27.60',
      bolumler: [
        {
          ad: 'On Yedinci Lem’a',
          buyuk: 'uppercase',
          dil: 'tr',
          kartlar: [['#/oku/ihlas', 'On Yedinci Lem’a’dan, 1:59. Lem’alar, 154. sayfa. #İhlas · #Şefkat']],
          yer: ['154.\u00a0sayfa'],
          sure: ['1:59'],
          etiket: [[['#İhlas', '#Şefkat'], true, true]],
        },
      ],
    },
    {
      ad: 'Şuâlar',
      sayi: '1 video',
      mm: '37.97',
      bolumler: [
        {
          ad: 'On Birinci Şuâ',
          buyuk: 'uppercase',
          dil: 'tr',
          kartlar: [[`#/oku/${F}`, 'On Birinci Şuâ’dan, 2:05. Şuâlar, Altıncı Mesele, 203. sayfa. #Allah’ın isimleri ve Allah’ı tanıma · #Tefekkür mesleği · #Allah’a ve birliğine iman']],
          yer: ['Altıncı Mesele · 203.\u00a0sayfa'],
          sure: ['2:05'],
          etiket: [[['#Allah’ın isimleri ve Allah’ı tanıma', '#Tefekkür mesleği', '#Allah’a ve birliğine iman'], true, true]],
        },
      ],
    },
  ]);
  // İki kitapta kitap fihristi yok (üç ve daha çok kitapta çıkar)
  assert.equal(await page.locator('.fihrist').count(), 0);
});

await adim('Kenz\'de arama çubuğu (başlığın altında; "Risale\'den okumalar, eser eser" yazısı yok): yazılan soru ya da konuyla ilgili videolar, kartta görsel, başlık, konular ve video metninden en alakalı kısa kesit (eşleşen kelimeler vurgulu); temizleyince kütüphane döner', async () => {
  const kutu = page.locator('#kenz-ara');
  assert.equal(await kutu.getAttribute('placeholder'), 'Soru ya da konu yazın');
  assert.equal(await kutu.getAttribute('type'), 'search');
  assert.equal(await page.locator('form.kenz__ara').getAttribute('role'), 'search');
  assert.equal(await page.locator('label[for="kenz-ara"]').textContent(), 'Videolarda ara');
  assert.doesNotMatch(await page.locator('#view-kenz').innerText(), /okumalar|eser eser/i);
  // iPhone'da odaklanınca yakınlaşmasın: yazı 16 px; çubuk başlığın altında, ekranın içinde
  assert.equal(await kutu.evaluate((e) => getComputedStyle(e).fontSize), '16px');
  const yer = await page.evaluate(() => ({ baslik: document.querySelector('.kenz__baslik').getBoundingClientRect(), cubuk: document.querySelector('.kenz__ara').getBoundingClientRect() }));
  assert.ok(yer.cubuk.top >= yer.baslik.bottom && yer.cubuk.left >= 15 && yer.cubuk.right <= 375 && yer.cubuk.height >= 44, JSON.stringify(yer));
  const sonuclar = () =>
    page.locator('.kenz__sonuc-listesi a.kart').evaluateAll((l) =>
      l.map((a) => ({
        href: a.getAttribute('href'),
        baslik: a.querySelector('.kart__ad')?.textContent ?? null,
        gorsel: a.querySelector('img.kart__img')?.getAttribute('src') ?? null,
        etiketler: Array.from(a.querySelectorAll('.etiket'), (e) => e.textContent),
        kesit: a.querySelector('.kart__kesit')?.textContent ?? null,
        vurgu: Array.from(a.querySelectorAll('.kart__kesit mark'), (m) => m.textContent),
        ad: a.getAttribute('aria-label'),
      })),
    );
  // sonuç sayısını söyleyen canlı bölge arama yokken de sayfada (gizli listenin dışında), boş ve yer kaplamaz
  const sayiDurumu = () =>
    page.locator('.kenz__sonuc-sayi').evaluate((e) => ({ rol: e.getAttribute('role'), gizliAtada: !!e.closest('[hidden]'), gorunum: getComputedStyle(e).display, yazi: e.textContent, boy: e.offsetHeight }));
  assert.deepEqual(await sayiDurumu(), { rol: 'status', gizliAtada: false, gorunum: 'block', yazi: '', boy: 0 });
  await kutu.fill('ihlas');
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-sayi').textContent === '1 video');
  assert.ok((await sayiDurumu()).boy > 0);
  const [ihlas] = await sonuclar();
  assert.equal(ihlas.href, '#/oku/ihlas');
  assert.ok(ihlas.baslik && /videolar\/ihlas-kart\.webp$/.test(ihlas.gorsel), JSON.stringify(ihlas));
  assert.deepEqual(ihlas.etiketler, ['#İhlas', '#Şefkat']);
  assert.ok(ihlas.vurgu.length >= 2 && ihlas.vurgu.every((m) => /^İhlas|^ihlas/.test(m)), JSON.stringify(ihlas.vurgu));
  assert.ok(ihlas.kesit.split(/\s+/).length <= 28, ihlas.kesit);
  assert.ok(ihlas.ad.includes(ihlas.kesit.trim()), 'ekran okuyucu kesiti de duyar');
  // arama sürerken kütüphane gizli, sonuçlar görünür; görsel yüklenir
  assert.equal(await page.locator('.kitap').first().isVisible(), false);
  assert.equal(await page.locator('#kenz-sonuclar').isVisible(), true);
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-listesi img.kart__img').naturalWidth > 0);
  // Türkçe harfsiz, ekli yazılan soru: "Allah'ı tanımak" → "tanıttır, … tanıttırıyorlar"
  await kutu.fill("Allah'ı tanımak");
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-listesi a.kart')?.getAttribute('href') === '#/oku/fenler-haliki-tanittirir');
  const [fen] = await sonuclar();
  assert.ok(fen.vurgu.some((m) => m.startsWith('tanıttır')), JSON.stringify(fen));
  // metinde geçen söz aynen yazılınca (şapkasız, tiresiz) kesit o sözden, bütünüyle vurgulu
  await kutu.fill('vazifei ilahiyeye karismamali');
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-listesi a.kart')?.getAttribute('href') === '#/oku/ihlas');
  assert.deepEqual((await sonuclar())[0].vurgu, ['vazife-i', 'İlahiyeye', 'karışmamalı']);
  // iki harfte kütüphane durur, bir şey söylenmez
  await kutu.fill('zz');
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-sayi').textContent === '');
  assert.equal(await page.locator('.kitap').first().isVisible(), true);
  // sonuç yok: yazma bitince bir kez söylenir; altında videosu olan konular
  await page.evaluate(() => {
    window.soylenen = [];
    const sayi = document.querySelector('.kenz__sonuc-sayi');
    new MutationObserver(() => window.soylenen.push(sayi.textContent)).observe(sayi, { childList: true, characterData: true, subtree: true });
  });
  await kutu.pressSequentially('qxabc', { delay: 200 });
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-sayi').textContent === 'Bu soruyla ilgili video bulunamadı.');
  assert.deepEqual(await page.evaluate(() => window.soylenen), ['Bu soruyla ilgili video bulunamadı.']);
  assert.equal(await page.locator('.kenz__sonuc-listesi li').count(), 0);
  assert.equal(await page.locator('.kitap').first().isVisible(), false);
  const konular = page.locator('.kenz__konular');
  assert.equal(await konular.locator('h2').innerText(), 'Videosu olan konular');
  assert.deepEqual(await konular.locator('button').allInnerTexts(), ['Allah’a ve birliğine iman', 'İhlas', 'Şefkat', 'Tefekkür mesleği', 'Allah’ın isimleri ve Allah’ı tanıma']);
  // konuya dokununca o konu aranır; klavye açılmaz (kutu odaklanmaz)
  await konular.getByRole('button', { name: 'Tefekkür mesleği' }).click();
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-listesi a.kart')?.getAttribute('href') === '#/oku/fenler-haliki-tanittirir');
  assert.equal(await kutu.inputValue(), 'Tefekkür mesleği');
  assert.equal(await page.evaluate(() => document.activeElement?.className), 'kenz__sonuc-sayi');
  assert.equal(await konular.isVisible(), false);
  // Escape siler, kütüphane döner
  await kutu.press('Escape');
  assert.equal(await kutu.inputValue(), '');
  assert.equal(await page.locator('#kenz-sonuclar').isVisible(), false);
  assert.deepEqual(await sayiDurumu(), { rol: 'status', gizliAtada: false, gorunum: 'block', yazi: '', boy: 0 });
  assert.equal(await page.locator('.kitap').first().isVisible(), true);
  // sonuca dokununca Oku o videoda açılır; geri gelince arama yerinde
  await kutu.fill('ihlas');
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-sayi').textContent === '1 video');
  await page.locator('.kenz__sonuc-listesi a.kart').click();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'oku');
  await page.waitForFunction(() => document.querySelector('.reel[data-aktif]')?.dataset.id === 'ihlas');
  await page.goBack();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  assert.equal(await kutu.inputValue(), 'ihlas');
  // çarpı aramayı temizler, odak kutuda kalır
  await page.locator('.kenz__ara-sil').click();
  assert.equal(await kutu.inputValue(), '');
  assert.equal(await page.evaluate(() => document.activeElement?.id), 'kenz-ara');
  assert.equal(await page.locator('.kenz__ara-sil').isVisible(), false);
  assert.equal(await page.locator('.kitap').first().isVisible(), true);
  await kutu.blur();
});

await adim('yazarken bir harfte sonuç çıkmazsa önceki sonuçlar sayılarıyla durur ("1 video"nun altı boş kalmaz); yazma bitince "bulunamadı" denir', async () => {
  const kutu = page.locator('#kenz-ara');
  await kutu.fill('ihlas');
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-sayi').textContent === '1 video');
  await page.evaluate(() => {
    window.bosListe = 0;
    window.bakilan = 0;
    const sayi = document.querySelector('.kenz__sonuc-sayi');
    const bak = () => {
      const kac = /^(\d+) video$/.exec(sayi.textContent);
      window.bakilan++;
      if (kac && Number(kac[1]) !== document.querySelectorAll('.kenz__sonuc-listesi li').length) window.bosListe++;
      if (!/bulunamadı/.test(sayi.textContent)) requestAnimationFrame(bak);
    };
    bak();
  });
  await kutu.pressSequentially('qx', { delay: 180 });
  assert.equal(await page.locator('#kenz-sonuclar').isVisible(), true);
  await page.waitForFunction(() => document.querySelector('.kenz__sonuc-sayi').textContent === 'Bu soruyla ilgili video bulunamadı.');
  assert.ok(await page.evaluate(() => window.bakilan > 5), 'bakılmadı');
  assert.equal(await page.evaluate(() => window.bosListe), 0, 'sayı kaldı, liste boşaldı');
  assert.equal(await page.locator('.kenz__sonuc-listesi li').count(), 0);
  // silince kütüphane döner
  await kutu.press('Escape');
  assert.equal(await page.locator('.kitap').first().isVisible(), true);
  assert.equal(await page.locator('.kenz__sonuc-listesi li').count(), 0);
  await kutu.blur();
});

await adim('videoların metni inmezse arama bunu söyler ("bulunamadı" demez), konularda arar; bağlantı gelince yeniden denenir', async () => {
  const c = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' });
  const p = await c.newPage();
  let kesik = true;
  let istek = 0;
  let birak = () => {};
  await p.route(/\/metinler\.json$/, async (r) => {
    istek++;
    if (kesik) await r.abort();
    else {
      await new Promise((d) => (birak = d));
      await r.continue();
    }
  });
  const durum = () => p.locator('.kenz__sonuc-sayi').textContent();
  await p.goto(base + '#/kenz');
  const kutu = p.locator('#kenz-ara');
  await kutu.fill('eczacı');
  await p.waitForFunction(() => document.querySelector('.kenz__sonuc-sayi').textContent.startsWith('Videoların metni indirilemedi'));
  assert.equal(await p.locator('.kenz__konular').isVisible(), true);
  // konular ve başlıklar metinsiz de aranır
  await kutu.fill('ihlas');
  await p.waitForFunction(() => document.querySelector('.kenz__sonuc-sayi').textContent === '1 video');
  // bağlantı geldi: yazınca yeniden iner; inerken "Aranıyor…", inince sonuç kendiliğinden gelir
  kesik = false;
  const once = istek;
  await kutu.fill('eczane');
  await p.waitForFunction(() => document.querySelector('.kenz__sonuc-sayi').textContent === 'Aranıyor…');
  assert.ok(istek > once, 'yeniden istenmedi');
  birak();
  await p.waitForFunction(() => document.querySelector('.kenz__sonuc-listesi a.kart')?.getAttribute('href') === '#/oku/fenler-haliki-tanittirir');
  assert.equal(await durum(), '1 video');
  await c.close();
});

await adim('menünün altındaki ve yanındaki bantta (saydam kalkan) görünmeyen karta dokunulmaz; kaydırma oradan da başlar', async () => {
  await page.setViewportSize({ width: 390, height: 560 });
  await page.waitForTimeout(200);
  const noktalar = await page.evaluate(() => {
    const m = document.querySelector('.tabbar').getBoundingClientRect();
    return [
      [195, Math.round((m.bottom + innerHeight) / 2)], // menünün altı
      // menünün solu (menüye çok yakın dokunuşu tarayıcı parmak payıyla menüye yöneltir; aralığın ortası)
      [Math.round(m.left / 2), Math.round(m.top + 30)],
    ];
  });
  // Bir kartın menünün altına girdiği kaydırma yerini bul (menünün yanındaki dar bantta kart yoktur: kartlar
  // menüden içeride başlar; oraya dokunmak da yine bir şey açmamalı)
  const yer = await page.evaluate(([[x, yy]]) => {
    const k = document.querySelector('.kenz');
    for (let y = 0; y <= k.scrollHeight - k.clientHeight; y += 4) {
      k.scrollTop = y;
      if (document.elementsFromPoint(x, yy).some((e) => e.closest('.kart'))) return y;
    }
    return -1;
  }, noktalar);
  assert.ok(yer >= 0, 'menünün altına giren kart bulunamadı; deneme anlamsız');
  await page.waitForTimeout(200);
  for (const [x, y] of noktalar) {
    await page.touchscreen.tap(x, y);
    await page.waitForTimeout(250);
    assert.equal(new URL(page.url()).hash, '#/kenz', `(${x},${y}) görünmeyen kartı açtı`);
    assert.equal(await page.evaluate(() => !!document.activeElement?.closest('.kart')), false, 'görünmeyen kart odak aldı');
  }
  // Menünün yanından başlayan dokunuşla kaydırma çalışır
  await page.locator('.kenz').evaluate((k) => (k.scrollTop = 0));
  await page.waitForTimeout(100);
  const [x, y] = noktalar[1];
  const cdp = await context.newCDPSession(page);
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] });
  for (let i = 1; i <= 8; i++) await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x, y: y - i * 30 }] });
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await page.waitForTimeout(600);
  const sonra = await page.locator('.kenz').evaluate((k) => k.scrollTop);
  assert.ok(sonra > 100, `kaydırma olmadı: 0 → ${sonra}`);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('.kenz').evaluate((k) => (k.scrollTop = k.scrollHeight));
  await page.waitForTimeout(300);
});

await adim('karta dokununca video Oku\'da açılır; sağa kaydırınca altından Kenz görünür ve aynı yere dönülür', async () => {
  const y = await page.locator('.kenz').evaluate((k) => k.scrollTop);
  await page.locator('a.kart[data-video="ihlas"]').click();
  await page.waitForURL(/#\/oku\/ihlas$/);
  // Oku sağdan gelirken altta Kenz sönmez, ardında gündüz fotoğrafı görünmez
  const gecis = await page.evaluate(() => ({
    kenz: getComputedStyle(document.getElementById('view-kenz')).opacity,
    foto: getComputedStyle(document.querySelector('.bg')).opacity,
    secili: document.querySelector('.tab[aria-current]')?.dataset.tab,
  }));
  assert.deepEqual(gecis, { kenz: '1', foto: '0', secili: 'kenz' });
  await oynuyor(I);
  await page.waitForTimeout(500);
  const cek = await surukle(page, 40, 320, 420);
  assert.equal(await page.locator('#view-kenz').getAttribute('data-alttan'), '');
  await cek.birak();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  assert.equal(new URL(page.url()).hash, '#/kenz');
  assert.equal(await page.locator('.kenz').evaluate((k) => k.scrollTop), y);
  assert.equal(await duruyor(I), true);
});

await adim('klavyeyle: kartta Enter videoyu açar, odak videoya geçer; Escape karta geri getirir; adresle başka ekrana geçilince odak gizli ekranda kalmaz', async () => {
  await page.locator(`a.kart[data-video="${F}"]`).focus();
  await page.keyboard.press('Enter');
  await page.waitForURL(new RegExp(`#/oku/${F}$`));
  await oynuyor(F);
  assert.equal(await page.evaluate(() => document.activeElement?.closest('.reel')?.dataset.id), F);
  await page.keyboard.press('Tab');
  await page.waitForTimeout(300);
  // Tab akışı başa kaydırmaz: hâlâ aynı video
  assert.equal(await aktif(), F);
  await page.keyboard.press('Escape');
  const ekran = (ad) => page.waitForFunction((x) => document.getElementById('app').dataset.sekme === x, ad);
  await ekran('kenz');
  assert.equal(await page.evaluate(() => document.activeElement?.dataset.video), F);
  await page.keyboard.press('Enter');
  await oynuyor(F);
  await page.evaluate(() => (location.hash = '#/gunes'));
  await ekran('gunes');
  assert.equal(await page.evaluate(() => document.activeElement?.closest('#view-gunes') && document.activeElement.tagName), 'H1');
  await page.goBack();
  await ekran('oku');
  await page.goBack();
  await ekran('kenz');
});

await adim('Oku\'dan geri tuşuyla dönünce Kenz bir anda yerindedir (sönükten belirmez)', async () => {
  await page.locator('a.kart[data-video="ihlas"]').click();
  await oynuyor(I);
  await page.waitForTimeout(450);
  await page.evaluate(() => history.back());
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  assert.equal(await page.locator('#view-kenz').evaluate((e) => getComputedStyle(e).opacity), '1');
  assert.equal(await page.locator('.bg').evaluate((e) => getComputedStyle(e).opacity), '0');
});

await adim('açık sekmeye yeniden dokununca ana ekrana dönülür', async () => {
  await page.locator('.tab--kenz').click();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
  assert.ok(['', '#/'].includes(new URL(page.url()).hash));
  assert.equal(await page.locator('.tab[aria-current]').count(), 0);
  assert.equal(await temaRengi(), '#5AA2EC');
});

await adim('sayfa yeniden yüklense de (uygulama güncellenince) çıkışlar geldiği ekrana döner', async () => {
  await page.goto(base);
  await page.waitForSelector('.quote');
  await page.locator('.tab--kenz').click();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  await page.locator('a.kart[data-video="ihlas"]').click();
  await oynuyor(I);
  await page.reload();
  await oynuyor(I);
  assert.equal(await page.evaluate(() => document.getElementById('app').dataset.zemin), 'kenz');
  assert.equal(await page.locator('.tab[aria-current]').getAttribute('data-tab'), 'kenz');
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  assert.equal(new URL(page.url()).hash, '#/kenz');
  // Kenz'de yeniden yükle, Kenz'e yeniden dokun: geçmişteki ana ekran kaydına dönülür (fazladan kayıt yok)
  await page.reload();
  await page.waitForSelector('.kart');
  await page.locator('.tab--kenz').click();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
  assert.equal(new URL(page.url()).hash, '');
});

await adim('İleri tuşuyla Oku\'ya dönülünce bırakılan ekran altta görünür, çıkış oraya gider', async () => {
  await page.goto(base);
  await page.waitForSelector('.quote');
  await page.locator('.tab--kenz').click();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  await page.locator('a.kart[data-video="ihlas"]').click();
  await oynuyor(I);
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  await page.locator('.tab--gunes').click();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'gunes');
  await page.goForward();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'oku');
  assert.equal(await page.evaluate(() => document.getElementById('app').dataset.zemin), 'gunes');
  assert.equal(await page.locator('.tab[aria-current]').getAttribute('data-tab'), 'gunes');
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'gunes');
  assert.equal(new URL(page.url()).hash, '#/gunes');
});

await adim('adres çubuğuna yazılan adresten geri gelince açık sekmeye dokunmak uygulamadan çıkarmaz', async () => {
  await page.goto('about:blank');
  await page.goto(base + '#/kenz');
  await page.waitForSelector('.kart');
  await page.evaluate(() => (location.hash = '#/'));
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
  await page.goBack();
  await page.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  await page.locator('.tab--kenz').click();
  await page.waitForFunction(() => document.getElementById('app')?.dataset.sekme === 'ana');
  assert.ok(page.url().startsWith(base), `uygulamadan çıkıldı: ${page.url()}`);
});

if (bolum('gunes', 'Güneş')) {
  await page.goto(base);
  await page.waitForSelector('.quote');
}

const sekme = () => page.evaluate(() => document.getElementById('app').dataset.sekme);
const sekmeOlsun = (s, p = page) => p.waitForFunction((s) => document.getElementById('app')?.dataset.sekme === s, s);
const hash = (p = page) => new URL(p.url()).hash;
const hashOlsun = (h, p = page) => p.waitForFunction((h) => location.hash === h, h);
const sayfaNo = (p = page) => p.locator('.okuyucu__sayfa-no').innerText();
/** Okuyucuda görünen sayfa(lar) çizilmiş */
const cizildi = (p = page) =>
  p.waitForFunction(() => {
    const iz = document.querySelector('.okuyucu__iz');
    const g = iz && Math.round(iz.scrollLeft / iz.clientWidth);
    const yuva = iz?.children[g];
    return yuva && Array.from(yuva.children).every((s) => s.hasAttribute('data-cizildi') && s.querySelector('canvas')?.width > 0);
  });
// RNK Neşriyat kütüphanesindeki sıra; Güneş'te rafta soldan sağa
const ESERLER = ['Sözler', 'Mektubat', 'Lem’alar', 'Şuâlar', 'Mesnevî-i Nûriye', 'İşârâtü’l-İ’câz', 'Barla Lâhikası', 'Kastamonu Lâhikası', 'Emirdağ Lâhikası', 'Sikke-i Tasdîk-i Gaybî', 'Tarihçe-i Hayat', 'Asâ-yı Mûsâ', 'İman ve Küfür Muvâzeneleri', 'Muhâkemat'];

await adim('Güneş kütüphanesi (kullanıcının görseli): üstte nur saçan Kur\'an-ı Kerim (süs, dokunulmaz), altında rafta yan yana dik duran 14 eser (soldan sağa Sözler … Muhâkemat), Said Nursî\'nin sözü ve levha; PDF\'i olan okuyucuda, olmayan RNK Neşriyat\'ın sitesinde açılır, ikisi de yoksa "yakında"; Kenz ile Güneş arası geçiş geçmişe yazılmaz', async () => {
  await page.locator('.tab--kenz').click();
  await sekmeOlsun('kenz');
  await page.locator('.tab--gunes').click();
  await sekmeOlsun('gunes');
  assert.equal(await page.locator('.tab--gunes').getAttribute('aria-current'), 'page');
  await page.evaluate(() => document.fonts.ready);
  const raf = await page.evaluate(() => {
    const r0 = document.querySelector('#view-gunes .raf').getBoundingClientRect();
    return Array.from(document.querySelectorAll('#view-gunes .cilt'), (e) => {
      const r = e.getBoundingClientRect();
      const cs = getComputedStyle(e);
      const etiket = e.getAttribute('aria-label') ?? e.querySelector('.visually-hidden').textContent;
      return {
        ad: etiket.replace(/, (yakında|RNK Neşriyat sitesinde açılır)$/, ''), etiket: e.tagName, href: e.getAttribute('href'), hedef: e.getAttribute('target'), rel: e.getAttribute('rel'), dis: e.classList.contains('cilt--dis'), yakinda: e.classList.contains('cilt--yakinda'),
        x: r.left, y: r.top, w: r.width, h: r.height, sirtEn: e.querySelector('.cilt__sirt').getBoundingClientRect().width,
        // her cilt rafın görselinin kendi dilimini gösterir: görsel rafın boyunda, cildin rafa göre yeri kadar kaydırılmış
        gorsel: cs.backgroundImage.includes('raf'), boyut: cs.backgroundSize.split(' ').map(parseFloat), kayma: parseFloat(cs.backgroundPositionX) + (r.left - r0.left), rafEn: r0.width, rafBoy: r0.height,
      };
    });
  });
  assert.deepEqual(raf.map((s) => s.ad), ESERLER);
  assert.deepEqual(raf.filter((s) => !s.yakinda && !s.dis).map((s) => [s.ad, s.href]), [['Sözler', '#/gunes/sozler'], ['Lem’alar', '#/gunes/lemalar'], ['Şuâlar', '#/gunes/sualar']]);
  // PDF'i olmayanlar yayınevinin okuma sitesinde (yeni sekmede); deneme listesinde Muhâkemat'ın adresi yok
  assert.deepEqual(
    raf.filter((s) => s.dis).map((s) => [s.ad, s.href, s.hedef, s.rel]),
    [
      ['Mektubat', 'https://rnk.tr/r?s=tr&b=mektubat', '_blank', 'noopener'],
      ['Mesnevî-i Nûriye', 'https://rnk.tr/r?s=tr&b=mesnevi', '_blank', 'noopener'],
      ['İşârâtü’l-İ’câz', 'https://rnk.tr/r?s=tr&b=isarat', '_blank', 'noopener'],
      ['Barla Lâhikası', 'https://rnk.tr/r?s=tr&b=barla', '_blank', 'noopener'],
      ['Kastamonu Lâhikası', 'https://rnk.tr/r?s=tr&b=kastamonu', '_blank', 'noopener'],
      ['Emirdağ Lâhikası', 'https://rnk.tr/r?s=tr&b=emirdag1', '_blank', 'noopener'],
      ['Sikke-i Tasdîk-i Gaybî', 'https://rnk.tr/r?s=tr&b=sikke', '_blank', 'noopener'],
      ['Tarihçe-i Hayat', 'https://rnk.tr/r?s=tr&b=tarihce', '_blank', 'noopener'],
      ['Asâ-yı Mûsâ', 'https://rnk.tr/r?s=tr&b=asamusa', '_blank', 'noopener'],
      ['İman ve Küfür Muvâzeneleri', 'https://rnk.tr/r?s=tr&b=imankufur', '_blank', 'noopener'],
    ],
  );
  assert.deepEqual(raf.filter((s) => s.yakinda).map((s) => s.ad), ['Muhâkemat']);
  // Tek raf: ciltler soldan sağa yan yana, birbirine değer (aralık yok: her dilim komşusunun üstüne tam 1 px biner,
  // kesirli konumda iPhone'da araya ince çizgi girmesin); hepsi aynı boyda ve aynı hizada. Raf tek katmandır.
  // Raf ekranın ortasında, kenar boşluklarıyla sığar (390'da 366 px)
  assert.equal(await page.$eval('#view-gunes .raf', (e) => getComputedStyle(e).willChange), 'transform');
  for (const [i, s] of raf.entries()) {
    assert.ok(Math.abs(s.y - raf[0].y) < 0.5 && Math.abs(s.h - raf[0].h) < 0.5, `${s.ad} ${s.y} ${s.h}`);
    if (i) assert.ok(Math.abs(raf[i - 1].x + raf[i - 1].w - s.x - 1) < 0.1, `${s.ad} ${raf[i - 1].ad} ile 1 px binişik değil`);
    assert.equal(s.etiket, s.yakinda ? 'SPAN' : 'A');
    assert.ok(s.gorsel && Math.abs(s.boyut[0] - s.rafEn) < 0.6 && Math.abs(s.boyut[1] - s.rafBoy) < 0.6 && Math.abs(s.kayma) < 0.6, `${s.ad} dilim ${JSON.stringify(s)}`);
  }
  assert.ok(Math.abs(raf[0].x - 12) < 1 && Math.abs(raf[13].x + raf[13].w - 378) < 1, `raf ${raf[0].x} … ${raf[13].x + raf[13].w}`);
  assert.ok(raf[0].h >= 200, `cilt boyu ${raf[0].h}`);
  // ciltlerin enleri görseldeki gibi: en kalın Sözler, en ince Sikke-i Tasdîk-i Gaybî (sırt yazısı alanı: sırtın
  // görünen yüzü)
  assert.equal(raf.reduce((a, b) => (b.sirtEn > a.sirtEn ? b : a)).ad, 'Sözler');
  assert.equal(raf.reduce((a, b) => (b.sirtEn < a.sirtEn ? b : a)).ad, 'Sikke-i Tasdîk-i Gaybî');
  // Sırt adları doğru yazılır (görseldeki bozuk yazılar yerine), yukarıdan aşağı, mercan EB Garamond; hiçbiri
  // sırtından ve süslerin arasındaki alandan taşmaz. Altta her ciltte aynı boyda "Said Nursî".
  const yazilar = await page.locator('#view-gunes .cilt__sirt').evaluateAll((l) =>
    l.map((s) => {
      const b = s.getBoundingClientRect();
      const ad = s.querySelector('.cilt__ad > span');
      const alan = s.querySelector('.cilt__ad').getBoundingClientRect();
      const yazar = s.querySelector('.cilt__yazar > span');
      const yalan = s.querySelector('.cilt__yazar').getBoundingClientRect();
      const ra = ad.getBoundingClientRect();
      const ry = yazar.getBoundingClientRect();
      const cs = getComputedStyle(ad);
      return {
        ad: ad.innerText.replace(/\s+/g, ' '), yazar: yazar.textContent, renk: cs.color, aile: cs.fontFamily.split(',')[0], yon: `${cs.writingMode} ${cs.textOrientation}`,
        tasar: ra.left < b.left - 0.5 || ra.right > b.right + 0.5 || ra.top < alan.top - 0.5 || ra.bottom > alan.bottom + 0.5 || ry.left < b.left - 0.5 || ry.right > b.right + 0.5 || ry.top < yalan.top || ry.bottom > yalan.bottom,
        boy: parseFloat(cs.fontSize), yazarBoy: parseFloat(getComputedStyle(yazar).fontSize), gizli: s.getAttribute('aria-hidden'),
        // görsel pikseliyle: yazının ve yüzün ortası, yazının kalınlığı ve yüzün eni
        g: document.querySelector('#view-gunes .raf').getBoundingClientRect().width / 908, raf: document.querySelector('#view-gunes .raf').getBoundingClientRect().left,
        orta: ra.left + ra.width / 2, yuzOrta: b.left + b.width / 2, kalinlik: ra.width, yuz: b.width,
      };
    }),
  );
  assert.deepEqual(yazilar.map((y) => y.ad), ESERLER);
  assert.deepEqual(new Set(yazilar.map((y) => `${y.yazar}|${y.renk}|${y.aile}|${y.yon}|${y.tasar}|${y.gizli}`)), new Set(['Said Nursî|rgb(243, 102, 79)|"EB Garamond"|vertical-rl sideways|false|true']));
  assert.equal(new Set(yazilar.map((y) => y.yazarBoy)).size, 1);
  assert.ok(yazilar[0].boy >= 17, `Sözler ${yazilar[0].boy}`);
  // uzun adlar da okunur boyda: Kastamonu Lâhikası tek satır, İman ve Küfür Muvâzeneleri iki satır
  assert.ok(yazilar[ESERLER.indexOf('Kastamonu Lâhikası')].boy >= 9, `Kastamonu ${yazilar[ESERLER.indexOf('Kastamonu Lâhikası')].boy}`);
  assert.equal(await page.locator('#view-gunes .cilt__ad').nth(ESERLER.indexOf('İman ve Küfür Muvâzeneleri')).locator('br').count(), 1);
  // adlar sırtın görünen yüzünde ortalanır (görseldeki basılı yazılar gibi); ince sırttaki kısa ad (Muhâkemat) yüzü
  // doldurmaz: ortası görseldeki yazınınkiyle (873,5 görsel pikseli) bir, kalınlığı yüzün %70'inden az
  for (const y of yazilar) assert.ok(Math.abs(y.orta - y.yuzOrta) / y.g < 2, `${y.ad} ortada değil: ${((y.orta - y.yuzOrta) / y.g).toFixed(2)}`);
  const muhakemat = yazilar[ESERLER.indexOf('Muhâkemat')];
  assert.ok(Math.abs((muhakemat.yuzOrta - muhakemat.raf) / muhakemat.g - 873.5) < 1 && muhakemat.kalinlik / muhakemat.yuz < 0.7, `Muhâkemat ${JSON.stringify(muhakemat)}`);
  // ekran okuyucu nerede açılacağını da duyar
  assert.equal(await page.locator('#view-gunes .cilt[data-kitap="mektubat"]').getAttribute('aria-label'), 'Mektubat, RNK Neşriyat sitesinde açılır');
  assert.equal(await page.locator('#view-gunes .cilt--yakinda .visually-hidden').first().textContent(), 'Muhâkemat, yakında');
  assert.equal(await page.locator('#view-gunes .raf').getAttribute('aria-labelledby'), 'gunes-baslik');
  assert.ok(!(await page.locator('#view-gunes').innerText()).includes('sitesinde açılır'));
  // dokununca kitap RNK'nın okuma sitesinde yeni sekmede açılır; uygulama yerinde kalır. Basılıyken cilt yerinden
  // oynamaz (raftan çekilmez)
  await context.route(/^https:\/\/rnk\.tr\//, (r) => r.fulfill({ status: 200, contentType: 'text/html', body: '<title>Risale-i Nur</title>' }));
  const mektubat = page.locator('#view-gunes .cilt[data-kitap="mektubat"]');
  const once = await mektubat.boundingBox();
  await page.mouse.move(once.x + once.width / 2, once.y + once.height / 2);
  await page.mouse.down();
  await page.waitForTimeout(250);
  const basili = await mektubat.boundingBox();
  assert.ok(Math.abs(basili.y - once.y) < 0.01 && Math.abs(basili.x - once.x) < 0.01, `basılı cilt oynadı ${JSON.stringify([once, basili])}`);
  const [sekmeRnk] = await Promise.all([context.waitForEvent('page'), page.mouse.up()]);
  await sekmeRnk.waitForLoadState();
  assert.equal(sekmeRnk.url(), 'https://rnk.tr/r?s=tr&b=mektubat');
  await sekmeRnk.close();
  assert.equal(await sekme(), 'gunes');
  assert.equal(hash(), '#/gunes');
  assert.equal(await page.locator('.acilis').count(), 0);
  // Kur'an-ı Kerim yalnız süstür: ne bağlantı ne düğme; üstüne dokunulunca bir şey olmaz. Çevresinde beyaz hâle ve
  // dışa doğru yayılıp sönen aydınlık (nur; ışın yok), ikisi de yavaşça nefes alır; rafın hemen üstünde durur
  const mushaf = page.locator('#view-gunes .gunes__sahne');
  assert.equal(await mushaf.getAttribute('aria-hidden'), 'true');
  const k = await page.evaluate(() => {
    const img = document.querySelector('#view-gunes .gunes__mushaf');
    const r = img.getBoundingClientRect();
    const nur = getComputedStyle(document.querySelector('#view-gunes .gunes__nur'));
    const hale = getComputedStyle(document.querySelector('#view-gunes .gunes__kuran'), '::before');
    return { yuklu: img.complete && img.naturalWidth === 415, x: r.left, w: r.width, h: r.height, alt: r.bottom, rafUst: document.querySelector('#view-gunes .raf').getBoundingClientRect().top, nur: nur.animationName, aydinlik: nur.backgroundImage.startsWith('radial-gradient') && !nur.backgroundImage.includes('conic'), hale: hale.boxShadow.includes('rgb(255, 255, 255)') };
  });
  assert.ok(k.yuklu && k.h >= 200 && Math.abs(k.x + k.w / 2 - 195) < 1 && Math.abs(k.alt - k.rafUst) < 4, `Kur'an ${JSON.stringify(k)}`);
  assert.ok(k.nur === 'nur-yayil' && k.aydinlik && k.hale, `nur ${JSON.stringify(k)}`);
  await page.mouse.click(k.x + k.w / 2, k.alt - k.h / 2);
  await page.waitForTimeout(300);
  assert.equal(await sekme(), 'gunes');
  assert.equal(await page.locator('#view-gunes h1').textContent(), 'Risale-i Nur Külliyatı');
  // Said Nursî'nin sözü (görseldeki satırlarıyla; son üç satır kalın) ve "Hakikatin Kaynağı Ne?" levhası (düğme)
  const soz = page.locator('#view-gunes .gunes__soz');
  assert.equal(
    (await soz.innerText()).replace(/\n/g, ' / '),
    'Said Nursî: Risale-i Nur’da şahıs yok, / şahs-ı manevî var. Ben bir hiçim; / Risale-i Nur, Kur’an’ın malıdır, / Kur’an’dan süzülmüştür. / Şeref ve hüsün Kur’an’ındır.',
  );
  assert.equal((await soz.locator('strong').innerText()).replace(/\n/g, ' '), 'Risale-i Nur, Kur’an’ın malıdır, Kur’an’dan süzülmüştür. Şeref ve hüsün Kur’an’ındır.');
  assert.deepEqual(await soz.evaluate((e) => [getComputedStyle(e).fontFamily.split(',')[0].replace(/"/g, ''), getComputedStyle(e).fontStyle, getComputedStyle(e.querySelector('strong')).fontWeight]), ['Crimson Pro', 'italic', '600']);
  const levha = page.locator('#view-gunes .gunes__levha');
  assert.deepEqual(await levha.evaluate((e) => [getComputedStyle(e).fontFamily.split(',')[0], getComputedStyle(e).fontWeight]), ['"PT Serif"', '700']);
  // yazı tipleri gerçekten yüklenir (yedek yazı tipine düşülmez)
  assert.deepEqual(
    await page.evaluate(() => [...new Set([...document.fonts].filter((f) => f.status === 'loaded' && /Crimson Pro|PT Serif/.test(f.family)).map((f) => `${f.family.replace(/"/g, '')} ${f.style} ${f.weight}`))].sort()),
    ['Crimson Pro italic 400', 'Crimson Pro italic 600', 'PT Serif normal 700'],
  );
  assert.equal((await levha.innerText()).replace(/\n/g, ' / '), 'Hakikatin Kaynağı Ne? / Risale-i Nur’un Ayna Tuttuğu Güneş?');
  assert.deepEqual(await levha.evaluate((e) => [e.tagName, e.type, e.getAttribute('aria-haspopup')]), ['BUTTON', 'button', 'dialog']);
  // Hiçbir şey okunmamışken "kaldığın yer" yok; her şey ekrana sığar (kaydırma yok), sırayla: Kur'an, raf, söz, levha
  assert.equal(await page.locator('#view-gunes .gunes__devam:not([hidden])').count(), 0);
  const sira = await page.evaluate(() => {
    const kutu = (s) => document.querySelector(`#view-gunes ${s}`).getBoundingClientRect();
    const g = document.querySelector('.gunes');
    return { raf: kutu('.raf'), soz: kutu('.gunes__soz'), levha: kutu('.gunes__levha'), menu: document.querySelector('.tabbar').getBoundingClientRect().top, kaydirma: g.scrollHeight - g.clientHeight };
  });
  assert.ok(sira.raf.bottom <= sira.soz.top && sira.soz.bottom <= sira.levha.top && sira.levha.bottom <= sira.menu - 15 && sira.kaydirma <= 0, JSON.stringify(sira));
  assert.equal(await temaRengi(), '#F7EBEC');
  await page.goBack();
  await sekmeOlsun('ana');
});

await adim('"Hakikatin Kaynağı Ne?" levhasına dokununca Risale-i Nur\'dan kesitler açılır: üç konu, 11 kesit, altlarında eser ve bölüm (RNK Neşriyat\'ın sitesine bağlantı); levha yerinden oynamaz; tutamak kapatır, odak levhaya döner', async () => {
  await page.locator('.tab--gunes').click();
  await sekmeOlsun('gunes');
  const levha = page.locator('#view-gunes .gunes__levha');
  const once = await levha.boundingBox();
  await levha.click();
  await page.waitForSelector('.alt-sayfa.acik.alt-sayfa--kaynak');
  const s = '.alt-sayfa.acik';
  assert.equal(await page.locator(s).getAttribute('aria-modal'), 'true');
  assert.equal(await page.locator(`${s} .alt-sayfa__baslik`).textContent(), 'Hakikatin Kaynağı');
  assert.deepEqual(await levha.boundingBox(), once);
  assert.deepEqual(await page.locator(`${s} .kaynak__baslik`).allTextContents(), [
    'Hakikatlerin güneşi ve kaynağı Kur’an’dır',
    'Risale-i Nur Kur’an’ın tefsiridir, manasıdır, tereşşuhatıdır',
    'Risale-i Nur Kur’an’ın malıdır',
  ]);
  const kesitler = await page.locator(`${s} .kaynak__kesit`).evaluateAll((l) =>
    l.map((f) => {
      const a = f.querySelector('.kaynak__kunye a');
      return { metin: f.querySelector('blockquote').textContent, kunye: f.querySelector('.kaynak__kunye').textContent, baglanti: a?.textContent, adres: a?.getAttribute('href'), hedef: a?.target, ad: a?.getAttribute('aria-label') };
    }),
  );
  assert.equal(kesitler.length, 11);
  assert.match(kesitler[0].metin, /alem-i İslamın güneşi/);
  assert.equal(kesitler[0].kunye, 'Mesnevî-i Nûriye · On Dördüncü Reşha');
  assert.ok(kesitler.some((k) => /Kur’ân’dan tereşşuh etmiştir/.test(k.metin)));
  assert.ok(kesitler.some((k) => /tereşşuh etmiş bir tefsiri/.test(k.metin)));
  assert.ok(kesitler.some((k) => /Risâle-i Nur Kur’ân’ın malıdır, Kur’ân’dan süzülmüştür/.test(k.metin)));
  for (const k of kesitler) {
    assert.ok(k.metin.length > 60 && !/'/.test(k.metin), k.metin);
    assert.match(k.adres, /^https:\/\/rnk\.tr\/r\?s=tr&b=[a-z0-9]+$/, k.kunye);
    assert.equal(k.hedef, '_blank');
    assert.equal(k.baglanti, k.kunye.split(' · ')[0], 'sayfası bilinmeyen kesitte bağlantı yalnız eserin adıdır');
    assert.equal(k.ad, `${k.baglanti}; RNK Neşriyat sitesinde açılır`);
  }
  const tamlamalar = await page.locator(`${s} .kaynak__tamlama`).evaluateAll((l) => l.map((t) => ({ yazi: t.textContent, satir: t.getClientRects().length })));
  assert.ok(tamlamalar.length > 20 && tamlamalar.some((t) => t.yazi === 'kitab-ı'), JSON.stringify(tamlamalar.slice(0, 5)));
  assert.deepEqual(tamlamalar.filter((t) => t.satir !== 1), [], 'tamlamanın eki satır başında tek kalmaz');
  assert.equal(kesitler.find((k) => k.kunye.startsWith('Emirdağ')).adres, 'https://rnk.tr/r?s=tr&b=emirdag1');
  // sayfa ekranın neredeyse tamamı; kesitler EB Garamond; kaydırılınca son kesit görünür
  await page.waitForTimeout(450);
  const sayfa = await page.locator(s).evaluate((e) => ({ ust: e.getBoundingClientRect().top, yazi: getComputedStyle(e.querySelector('.kaynak__metin')).fontFamily.split(',')[0] }));
  assert.ok(sayfa.ust <= 60, JSON.stringify(sayfa));
  assert.equal(sayfa.yazi, '"EB Garamond"');
  await page.locator(`${s} .kaynak__kesit`).last().scrollIntoViewIfNeeded();
  assert.equal(await page.locator(`${s} .kaynak__kesit`).last().isVisible(), true);
  await page.locator(`${s} .alt-sayfa__tutamak`).click();
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  assert.equal(await page.evaluate(() => document.activeElement?.classList.contains('gunes__levha')), true);
  // klavyeyle de açılır; Escape kapatır
  await levha.focus();
  await page.keyboard.press('Enter');
  await page.waitForSelector('.alt-sayfa.acik.alt-sayfa--kaynak');
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  await page.goBack();
  await sekmeOlsun('ana');
});

await adim('kitaba dokununca okuyucu tam ekran açılır: kapak, alt menü gizli, adres #/gunes/lemalar; PDF yalnız şimdi indirilir', async () => {
  const istekler = [];
  page.on('request', (r) => r.url().startsWith('https://kitap.deneme/') && istekler.push(r.url()));
  await page.locator('.tab--gunes').click();
  await sekmeOlsun('gunes');
  assert.deepEqual(istekler, []);
  await page.locator('#view-gunes .cilt[data-kitap="lemalar"]').click();
  // cilt raftan çekilip açılır (≈1 s), sonra okuyucu
  await page.waitForSelector('.acilis');
  // uçan sırt raftakinin kopyasıdır: katman Güneş'in dışında olsa da yazısı aynı renk, aynı boy
  const kopya = await page.evaluate(() => {
    const y = document.querySelector('.acilis__sirt .cilt__ad > span');
    const asil = document.querySelector('#view-gunes .cilt[data-kitap="lemalar"] .cilt__ad > span');
    if (!y || !asil) return null;
    const a = getComputedStyle(asil);
    const k = getComputedStyle(y);
    return { renk: k.color, ayniRenk: k.color === a.color, ayniBoy: k.fontSize === a.fontSize, ayniYazi: y.textContent === asil.textContent };
  });
  assert.deepEqual(kopya, { renk: 'rgb(243, 102, 79)', ayniRenk: true, ayniBoy: true, ayniYazi: true });
  await sekmeOlsun('kitap');
  await page.waitForFunction(() => !document.querySelector('.acilis'));
  await cizildi();
  assert.ok(istekler.length > 0);
  assert.equal(hash(), '#/gunes/lemalar');
  assert.equal(await sayfaNo(), 'Kapak / 36');
  assert.equal(await page.locator('.okuyucu__kitap').innerText(), 'Lem’alar');
  assert.equal(await page.locator('.tabbar').evaluate((t) => t.inert), true);
  assert.equal(await page.locator('#view-gunes').isHidden(), true);
  // okuyucuda Güneş'in yakınlaşma kilidi yok (okuyucunun kendi yakınlaşması var)
  assert.deepEqual(await page.evaluate(() => [document.documentElement.hasAttribute('data-yakinlasmaz'), document.querySelector('meta[name="viewport"]').content]), [false, 'width=device-width, initial-scale=1, viewport-fit=cover']);
  // Sayfa ekrana sığar, en az ekran genişliğinin %85'i
  const s = await page.locator('.okuyucu__yuva').first().locator('.okuyucu__sayfa').boundingBox();
  assert.ok(s.width >= 390 * 0.85 && s.y >= 0 && s.y + s.height <= 844, JSON.stringify(s));
  // Tuval cihaz piksel oranında çizilir (bulanık değil)
  const oran = await page.locator('.okuyucu__yuva').first().locator('canvas').evaluate((c) => c.width / c.getBoundingClientRect().width);
  assert.ok(Math.abs(oran - 2) < 0.05, `oran ${oran}`);
});

await adim('sayfa çevirme: sağ kenara dokunmak, ok tuşları ve yana kaydırma; adres sayfayla değişir, geçmişe kayıt eklenmez', async () => {
  const uzunluk = await page.evaluate(() => history.length);
  await page.mouse.click(370, 420);
  await hashOlsun('#/gunes/lemalar/1');
  assert.equal(await sayfaNo(), '1 / 36');
  await page.keyboard.press('ArrowRight');
  await hashOlsun('#/gunes/lemalar/2');
  await page.keyboard.press('ArrowLeft');
  await hashOlsun('#/gunes/lemalar/1');
  const k = await surukle(page, 320, 60, 420);
  await k.birak();
  await hashOlsun('#/gunes/lemalar/2');
  await cizildi();
  await page.mouse.click(20, 420);
  await hashOlsun('#/gunes/lemalar/1');
  assert.equal(await page.evaluate(() => history.length), uzunluk);
  // ekran okuyucu: sayfanın yazısı (görünmez) ve sayfa duyurusu
  await cizildi();
  await page.waitForFunction(() => document.querySelector('.okuyucu__yuva[data-i="1"] .okuyucu__metin')?.textContent.includes('denemek için hazırlanmış'));
  assert.equal(await page.locator('.okuyucu__yuva[data-i="1"] .okuyucu__sayfa').getAttribute('aria-label'), 'Sayfa 1');
  assert.equal(await page.locator('.okuyucu > p[aria-live]').textContent(), 'Sayfa 1 / 36');
});

await adim('dokunarak sayfa çevrilince çubuklar çekilir (gizliyken odak almaz); ortaya dokunmak gösterir ve gizler', async () => {
  // (önceki adımın son dokunuşu sayfa çevirdi)
  await page.waitForFunction(() => !document.querySelector('.okuyucu').hasAttribute('data-arayuz'));
  await page.waitForTimeout(400);
  assert.equal(await opaklik('.okuyucu__ust'), 0);
  // gizli çubuklar erişilebilir kalır: odak gelince görünür
  assert.equal(await page.locator('.okuyucu__ust').evaluate((e) => e.inert), false);
  await page.locator('.okuyucu__kapat').focus();
  await page.waitForTimeout(400);
  assert.equal(await opaklik('.okuyucu__ust'), 1);
  await page.locator('.okuyucu__iz').focus();
  await page.waitForTimeout(400);
  assert.equal(await opaklik('.okuyucu__ust'), 0);
  await page.mouse.click(195, 420);
  await page.waitForFunction(() => document.querySelector('.okuyucu').hasAttribute('data-arayuz'));
  assert.equal(await page.locator('.okuyucu__ust').evaluate((e) => e.inert), false);
  await page.mouse.click(195, 420);
  await page.waitForFunction(() => !document.querySelector('.okuyucu').hasAttribute('data-arayuz'));
  await page.mouse.click(195, 420);
  await page.waitForFunction(() => document.querySelector('.okuyucu').hasAttribute('data-arayuz'));
  // klavyeyle çevirirken çubuklar açık kalır
  await page.keyboard.press('ArrowRight');
  await hashOlsun('#/gunes/lemalar/2');
  await page.waitForTimeout(400);
  assert.equal(await page.locator('.okuyucu').getAttribute('data-arayuz'), '');
  await page.keyboard.press('ArrowLeft');
  await hashOlsun('#/gunes/lemalar/1');
});

await adim('İçindekiler: bölüme dokununca ilk sayfası açılır, bölüm adı başlıkta; bulunulan bölüm işaretli; "Sayfaya git"', async () => {
  await page.locator('.okuyucu__icindekiler-d').click();
  const s = '.alt-sayfa.acik';
  await page.waitForSelector(s);
  assert.deepEqual(await page.locator(`${s} .icindekiler__ad`).allTextContents(), ['Birinci Bölüm', 'İkinci Bölüm', 'Üçüncü Bölüm', 'Dördüncü Bölüm', 'Beşinci Bölüm', 'Altıncı Bölüm']);
  assert.equal(await page.locator(`${s} [aria-current="true"] .icindekiler__ad`).innerText(), 'Birinci Bölüm');
  await page.locator(`${s} .icindekiler__oge`, { hasText: 'Üçüncü Bölüm' }).click();
  await hashOlsun('#/gunes/lemalar/13');
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  assert.equal(await page.locator('.okuyucu__bolum').innerText(), 'Üçüncü Bölüm');
  assert.equal(await sayfaNo(), '13 / 36');
  await cizildi();
  await page.locator('.okuyucu__icindekiler-d').click();
  await page.waitForSelector(s);
  assert.equal(await page.locator(`${s} [aria-current="true"] .icindekiler__ad`).innerText(), 'Üçüncü Bölüm');
  await page.locator(`${s} .icindekiler__git-giris`).fill('20');
  await page.locator(`${s} .icindekiler__git-giris`).press('Enter');
  await hashOlsun('#/gunes/lemalar/20');
  assert.equal(await page.locator('.okuyucu__bolum').innerText(), 'Dördüncü Bölüm');
  await cizildi();
});

await adim('Görünüm: gece teması sayfayı koyulaştırır, tarayıcı çubuğu rengini alır', async () => {
  await page.locator('.okuyucu__ayar-d').click();
  const s = '.alt-sayfa.acik';
  await page.waitForSelector(s);
  assert.deepEqual(await page.locator(`${s} .gorunum-ayar__ad`).allTextContents(), ['Gündüz', 'Sepya', 'Gece']);
  assert.equal(await page.locator(`${s} [aria-checked="true"] .gorunum-ayar__ad`).innerText(), 'Gündüz');
  await page.locator(`${s} [data-tema="gece"]`).click();
  assert.equal(await page.locator('.okuyucu').getAttribute('data-tema'), 'gece');
  assert.equal(await temaRengi(), '#0A1534');
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => !document.querySelector('.alt-sayfa.acik'));
  // sayfa ters çevrilmiş renkte (beyaz kâğıt koyu görünür)
  assert.match(await page.locator('.okuyucu__yuva canvas').first().evaluate((c) => getComputedStyle(c).filter), /invert/);
  assert.equal(await sekme(), 'kitap');
});

await adim('çift dokunuş sayfayı büyütür (keskin çizilir); çift dokunuş ya da Escape küçültür, aynı sayfada kalınır', async () => {
  await page.mouse.dblclick(195, 420);
  await page.waitForFunction(() => !document.querySelector('.okuyucu__yakin').hidden);
  await page.waitForFunction(() => document.querySelector('.okuyucu__yakin canvas').width > 0);
  const b = await page.locator('.okuyucu__yakin canvas').boundingBox();
  assert.ok(b.width > 390 * 1.8, `yakın genişlik ${b.width}`);
  await page.keyboard.press('Escape');
  await page.waitForFunction(() => document.querySelector('.okuyucu__yakin').hidden);
  assert.equal(await sekme(), 'kitap');
  assert.equal(hash(), '#/gunes/lemalar/20');
});

await adim('kapatınca Güneş\'e dönülür, odak kitapta; "kaldığın yer" kartı son sayfayı gösterir ve oradan açar', async () => {
  await page.locator('.okuyucu__kapat').click();
  await sekmeOlsun('gunes');
  assert.equal(hash(), '#/gunes');
  assert.equal(await page.evaluate(() => document.activeElement?.dataset.kitap), 'lemalar');
  const kart = page.locator('#view-gunes .gunes__devam');
  await kart.waitFor();
  assert.match((await kart.innerText()).replace(/\s+/g, ' '), /KALDIĞIN YER Lem’alar Dördüncü Bölüm · 20\. sayfa/);
  await kart.click();
  await sekmeOlsun('kitap');
  await page.waitForFunction(() => !document.querySelector('.acilis'));
  await cizildi();
  assert.equal(hash(), '#/gunes/lemalar/20');
  assert.equal(await page.locator('.okuyucu').getAttribute('data-tema'), 'gece');
  // geri tuşu Güneş'e döner; odak karta (yerinde güncellenir)
  await page.goBack();
  await sekmeOlsun('gunes');
  assert.equal(await page.evaluate(() => document.activeElement?.classList.contains('gunes__devam')), true);
  // cilde dokununca kalınan yerden açılır, bir an "Kaldığın yerden" bildirimi; "Baştan aç" kapağa gider
  await page.locator('#view-gunes .cilt[data-kitap="lemalar"]').click();
  await sekmeOlsun('kitap');
  await page.waitForFunction(() => !document.querySelector('.acilis'));
  await page.waitForSelector('.okuyucu__bildirim:not([hidden])');
  assert.equal((await page.locator('.okuyucu__bildirim').innerText()).replace(/\s+/g, ' '), 'Kaldığın yerden: 20. sayfa Baştan aç');
  assert.equal(await sayfaNo(), '20 / 36');
  const b = await page.locator('.okuyucu__bildirim').boundingBox();
  assert.ok(b.x >= 16 && b.x + b.width <= 390 - 16, `bildirim taşıyor: ${JSON.stringify(b)}`);
  await page.locator('.okuyucu__bildirim-d').click();
  await hashOlsun('#/gunes/lemalar');
  assert.equal(await sayfaNo(), 'Kapak / 36');
  assert.equal(await page.locator('.okuyucu__bildirim').isHidden(), true);
  await page.goBack();
  await sekmeOlsun('gunes');
});

await adim('derin bağlantı: #/gunes/lemalar/7 o sayfada açılır, tema hatırlanır; kapatınca Güneş\'e (geçmişe kayıt eklemeden)', async () => {
  await page.goto('about:blank');
  await page.goto(base + '#/gunes/lemalar/7');
  await sekmeOlsun('kitap');
  await cizildi();
  assert.equal(await sayfaNo(), '7 / 36');
  assert.equal(await page.locator('.okuyucu__bolum').innerText(), 'İkinci Bölüm');
  assert.equal(await page.locator('.okuyucu').getAttribute('data-tema'), 'gece');
  await page.keyboard.press('Escape');
  await sekmeOlsun('gunes');
  assert.equal(hash(), '#/gunes');
  await page.goBack();
  assert.equal(page.url(), 'about:blank');
  await page.goForward();
  await sekmeOlsun('gunes');
});

await adim('PDF\'i eklenmemiş eserin ve bilinmeyen kitabın adresi Güneş kütüphanesini açar', async () => {
  for (const adres of ['#/gunes/muhakemat', '#/gunes/yok-boyle-kitap/3']) {
    await page.evaluate((a) => (location.hash = a), adres);
    await hashOlsun('#/gunes');
    assert.equal(await sekme(), 'gunes');
  }
  // "yakında" esere dokunmak bir şey açmaz
  await page.locator('#view-gunes .cilt[data-kitap="muhakemat"]').click();
  await page.waitForTimeout(300);
  assert.equal(hash(), '#/gunes');
});

await adim('Menba\'da "Kitapta oku": kitap videonun sayfasında açılır; kapatınca aynı video sürer', async () => {
  await page.goto('about:blank');
  await page.goto(base + `#/oku/${I}`);
  await oynuyor(I);
  await page.locator('.reel[data-aktif] .reel__dugme--menba').click();
  const s = '.alt-sayfa.acik';
  await page.waitForSelector(s);
  const oku = page.locator(`${s} .menba__oku`);
  assert.equal(await oku.getAttribute('href'), '#/gunes/lemalar/154');
  assert.equal(await oku.getAttribute('aria-label'), 'Kitapta oku: Lem’alar, 154. sayfa');
  const b = await oku.boundingBox();
  assert.ok(b.height >= 44, `yükseklik ${b.height}`);
  await oku.click();
  await sekmeOlsun('kitap');
  await cizildi();
  // Örnek PDF'te 154. sayfa yok: son sayfada açılır (adres de ona döner)
  await hashOlsun('#/gunes/lemalar/36');
  assert.equal(await sayfaNo(), '36 / 36');
  assert.equal(await duruyor(I), true);
  await page.keyboard.press('Escape');
  await sekmeOlsun('oku');
  assert.equal(hash(), `#/oku/${I}`);
  await oynuyor(I);
  await page.keyboard.press('Escape');
  await sekmeOlsun('ana');
});

await adim('yatay geniş ekranda iki sayfa yan yana; kapak tek', async () => {
  const c2 = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  try {
    await kitapYolu(c2);
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    await p2.goto(base + '#/gunes/sozler/1');
    await sekmeOlsun('kitap', p2);
    await cizildi(p2);
    assert.equal(await p2.locator('.okuyucu').getAttribute('data-cift'), '');
    assert.equal(await sayfaNo(p2), '1–2 / 36');
    const yuva = p2.locator('.okuyucu__yuva[data-i="1"] .okuyucu__sayfa');
    assert.equal(await yuva.count(), 2);
    const [a, b] = [await yuva.nth(0).boundingBox(), await yuva.nth(1).boundingBox()];
    assert.ok(Math.abs(a.y - b.y) < 1 && b.x >= a.x + a.width - 1, 'yan yana değil');
    await p2.keyboard.press('ArrowRight');
    await hashOlsun('#/gunes/sozler/3', p2);
    assert.equal(await sayfaNo(p2), '3–4 / 36');
    // döndürünce (tek sayfaya geçince) okunan sayfada kalınır, geri dönünce de
    await p2.setViewportSize({ width: 800, height: 1100 });
    await p2.waitForFunction(() => !document.querySelector('.okuyucu').hasAttribute('data-cift'));
    await cizildi(p2);
    assert.equal(await sayfaNo(p2), '3 / 36');
    assert.equal(hash(p2), '#/gunes/sozler/3');
    await p2.keyboard.press('ArrowRight');
    await hashOlsun('#/gunes/sozler/4', p2);
    await p2.setViewportSize({ width: 1280, height: 800 });
    await p2.waitForFunction(() => document.querySelector('.okuyucu').hasAttribute('data-cift'));
    assert.equal(await sayfaNo(p2), '3–4 / 36');
    await p2.setViewportSize({ width: 800, height: 1100 });
    await p2.waitForFunction(() => !document.querySelector('.okuyucu').hasAttribute('data-cift'));
    assert.equal(await sayfaNo(p2), '4 / 36');
    await p2.setViewportSize({ width: 1280, height: 800 });
    await p2.waitForFunction(() => document.querySelector('.okuyucu').hasAttribute('data-cift'));
    await p2.keyboard.press('Home');
    await hashOlsun('#/gunes/sozler', p2);
    assert.equal(await p2.locator('.okuyucu__yuva[data-i="0"] .okuyucu__sayfa').count(), 1);
    // Sözler'in içindekiler listesi elle yazılmamış: PDF'in kendi listesi kullanılır
    await p2.locator('.okuyucu__icindekiler-d').click();
    await p2.waitForSelector('.alt-sayfa.acik .icindekiler__oge');
    assert.ok((await p2.locator('.alt-sayfa.acik .icindekiler__oge').count()) >= 6);
  } finally {
    await c2.close();
  }
});

await adim('Güneş\'te sayfa iki parmakla yakınlaşmaz (kaydırma serbest); Hakikatin Kaynağı sayfasında ve öbür ekranlarda yakınlaşır; büyütülmüş ekrandan Güneş\'e gelince sayfa 1\'e döner', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    const cdp = await c2.newCDPSession(p2);
    await p2.goto(base + '#/gunes');
    await p2.waitForSelector('#view-gunes .raf');
    const olcek = () => p2.evaluate(() => Math.round(visualViewport.scale * 100) / 100);
    const durum = () =>
      p2.evaluate(() => [document.documentElement.hasAttribute('data-yakinlasmaz'), getComputedStyle(document.querySelector('.gunes')).touchAction, document.querySelector('meta[name="viewport"]').content.includes('maximum-scale=1')]);
    // iki gerçek dokunuş noktası açılır ya da kapanır (Input.synthesizePinchGesture başsız Chromium'da yakınlaştırmaz)
    const tutam = async (bas, son) => {
      const ev = (type, touchPoints) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints });
      await ev('touchStart', [{ x: 195 - bas, y: 420, id: 0 }, { x: 195 + bas, y: 420, id: 1 }]);
      for (let i = 1; i <= 25; i++) {
        const d = bas + ((son - bas) * i) / 25;
        await ev('touchMove', [{ x: 195 - d, y: 420, id: 0 }, { x: 195 + d, y: 420, id: 1 }]);
        await p2.waitForTimeout(16);
      }
      await ev('touchEnd', []);
      await p2.waitForTimeout(600);
    };
    assert.deepEqual(await durum(), [true, 'pan-x pan-y', true]);
    await tutam(50, 120);
    assert.equal(await olcek(), 1);
    // Güneş'ten açılan Hakikatin Kaynağı uzun okuma sayfasıdır: yazısı büyütülebilir; kapanınca Güneş yine 1'de ve kilitli
    await p2.locator('.gunes__levha').click();
    await p2.waitForSelector('.alt-sayfa--kaynak.acik');
    await p2.waitForTimeout(400);
    await tutam(50, 120);
    assert.ok((await olcek()) > 1.5, `Kaynak ${await olcek()}`);
    await p2.keyboard.press('Escape');
    await p2.waitForTimeout(500);
    assert.equal(await olcek(), 1);
    assert.deepEqual(await durum(), [true, 'pan-x pan-y', true]);
    await tutam(50, 120);
    assert.equal(await olcek(), 1);
    // Kenz'de kilit kalkar: sayfa yakınlaşır
    await p2.locator('.tab--kenz').click();
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
    assert.deepEqual((await durum()).filter((d, i) => i !== 1), [false, false]);
    await tutam(50, 120);
    assert.ok((await olcek()) > 1.5, `Kenz ${await olcek()}`);
    // büyütülmüşken Güneş'e geçilir: sayfa 1'e döner, kilit kurulur
    await p2.evaluate(() => (location.hash = '#/gunes'));
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'gunes');
    await p2.waitForTimeout(400);
    assert.equal(await olcek(), 1);
    assert.deepEqual(await durum(), [true, 'pan-x pan-y', true]);
  } finally {
    await c2.close();
  }
});

bolum('cihazlar', 'Öbür ekran boyları ve durumlar');

await adim('telefon tarayıcısında (360 x 640) raf, söz, levha ve kart menünün üstüne sığar, en ince cilt (Sikke-i Tasdîk-i Gaybî) 17 px eninde; kaldığın yerdeki cilt raftan çekik, kurdelesi sarkar; hareket azaltılmışsa nur durur, kitap geçişsiz açılır', async () => {
  const c2 = await browser.newContext({ viewport: { width: 360, height: 640 }, isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
  try {
    await kitapYolu(c2);
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    await p2.goto(base + '#/gunes');
    await p2.evaluate(() => localStorage.setItem('nuruhakikat.gunes.yer', JSON.stringify({ lemalar: { sayfa: 8, zaman: Date.now() } })));
    await p2.reload();
    await p2.waitForSelector('#view-gunes .gunes__devam');
    await p2.evaluate(() => document.fonts.ready);
    const olcu = await p2.evaluate(() => {
      const menu = document.querySelector('.tabbar').getBoundingClientRect().top;
      const ciltler = Array.from(document.querySelectorAll('#view-gunes .cilt'), (c) => c.getBoundingClientRect());
      const kart = document.querySelector('#view-gunes .gunes__devam').getBoundingClientRect();
      const sahne = document.querySelector('#view-gunes .gunes__sahne').getBoundingClientRect();
      const levha = document.querySelector('#view-gunes .gunes__levha').getBoundingClientRect();
      const kaldigin = document.querySelector('#view-gunes .cilt--kaldigin');
      const kurdele = kaldigin.querySelector('.cilt__kurdele').getBoundingClientRect();
      const ust = Math.max(...ciltler.map((r) => r.top));
      return {
        menu, enInce: Math.min(...ciltler.map((r) => r.width)), enAlt: Math.max(...ciltler.map((r) => r.bottom), levha.bottom), kartAlt: kart.bottom, kartUst: kart.top, sahneUst: sahne.top, kaydirma: document.querySelector('.gunes').scrollHeight - innerHeight,
        kaldigin: kaldigin.dataset.kitap, cekik: ust - kaldigin.getBoundingClientRect().top, kurdeleAlt: kurdele.bottom - kaldigin.getBoundingClientRect().bottom,
        nur: getComputedStyle(document.querySelector('#view-gunes .gunes__nur')).animationName,
      };
    });
    assert.ok(olcu.enInce >= 16.5, `en ince cilt ${olcu.enInce}`);
    assert.ok(olcu.enAlt < olcu.kartUst && olcu.kartAlt <= olcu.menu, JSON.stringify(olcu));
    assert.ok(olcu.sahneUst >= 0 && olcu.kaydirma <= 0, JSON.stringify(olcu));
    assert.ok(olcu.kaldigin === 'lemalar' && olcu.cekik >= 5 && olcu.kurdeleAlt >= 8, JSON.stringify(olcu));
    assert.equal(olcu.nur, 'none');
    let gecis = false;
    await p2.exposeFunction('gecisGoruldu', () => (gecis = true));
    await p2.evaluate(() => new MutationObserver(() => document.querySelector('.acilis') && window.gecisGoruldu()).observe(document.body, { childList: true }));
    await p2.locator('#view-gunes .cilt[data-kitap="lemalar"]').click();
    await sekmeOlsun('kitap', p2);
    await cizildi(p2);
    assert.equal(gecis, false);
    assert.equal(await sayfaNo(p2), '7 / 36');
  } finally {
    await c2.close();
  }
});

await adim('kısa telefonlarda (375 x 553, 360 x 560, 320 x 568 çentikli) kart, raf, söz ve levha menünün üstüne sığar; yatay telefonda Kur\'an solda (altında levha ve kart), raf sağda, kart okunur, kaydırma yok', async () => {
  for (const [w, h, ust, yan = 0] of [[375, 553, 0], [360, 560, 0], [320, 568, 20], [844, 390, 0], [740, 360, 0], [568, 320, 0], [640, 360, 0], [667, 375, 0, 47], [740, 280, 0], [568, 250, 0]]) {
    const c2 = await browser.newContext({ viewport: { width: w, height: h }, isMobile: true, hasTouch: true });
    try {
      const p2 = await c2.newPage();
      p2.on('pageerror', (e) => hatalar.push(String(e)));
      await p2.addInitScript(() => localStorage.setItem('nuruhakikat.gunes.yer', JSON.stringify({ lemalar: { sayfa: 8, zaman: Date.now() } })));
      await p2.goto(base + '#/gunes');
      await p2.waitForSelector('#view-gunes .gunes__devam:not([hidden])');
      await p2.evaluate(([u, y]) => {
        const st = document.documentElement.style;
        if (u) st.setProperty('--safe-area-inset-top', `${u}px`);
        if (y) for (const k of ['left', 'right']) st.setProperty(`--safe-area-inset-${k}`, `${y}px`);
      }, [ust, yan]);
      await p2.evaluate(() => document.fonts.ready);
      const o = await p2.evaluate(() => {
        const menu = document.querySelector('.tabbar').getBoundingClientRect().top;
        const ciltler = Array.from(document.querySelectorAll('#view-gunes .cilt'), (c) => c.getBoundingClientRect());
        const kartE = document.querySelector('#view-gunes .gunes__devam');
        const kart = kartE.getBoundingClientRect();
        const ad = document.querySelector('#view-gunes .gunes__devam-ad');
        const yer = document.querySelector('#view-gunes .gunes__devam-yer');
        const ustYazi = document.querySelector('#view-gunes .gunes__devam-ust');
        const dugme = document.querySelector('#view-gunes .gunes__devam-dugme').getBoundingClientRect();
        const r = document.querySelector('#view-gunes .gunes__mushaf').getBoundingClientRect();
        const g = document.querySelector('.gunes');
        // söz ve levha görünüyorsa onlar da menünün üstünde (yatay telefonda söz gizli)
        const yazilar = ['.gunes__soz', '.gunes__levha'].map((s) => document.querySelector(`#view-gunes ${s}`)).filter((e) => e.offsetParent).map((e) => e.getBoundingClientRect().bottom);
        return {
          menu, enAlt: Math.max(...ciltler.map((c) => c.bottom), kart.bottom, ...yazilar), kaydirma: g.scrollHeight - g.clientHeight, yatay: document.documentElement.scrollWidth - innerWidth,
          mushafSol: r.left, mushafSag: r.right, mushafBoy: r.height, yiginSol: Math.min(...ciltler.map((c) => c.left)), soz: !!document.querySelector('#view-gunes .gunes__soz').offsetParent,
          adSigar: ad.clientWidth > 0 && ad.scrollWidth <= ad.clientWidth && yer.scrollWidth <= yer.clientWidth && ustYazi.getBoundingClientRect().height < 14,
          dugmeIcinde: dugme.right <= kart.right + 0.5, kartTasmaz: kartE.scrollWidth <= kartE.clientWidth,
        };
      });
      assert.ok(o.kaydirma <= 0 && o.yatay <= 0 && o.enAlt <= o.menu - 15, `${w}x${h} ${JSON.stringify(o)}`);
      assert.ok(o.adSigar && o.dugmeIcinde && o.kartTasmaz, `${w}x${h} kart ${JSON.stringify(o)}`);
      if (w > h) assert.ok(o.mushafSol >= yan - 0.5 && o.mushafSag <= o.yiginSol && !o.soz, `${w}x${h} yatayda Mushaf solda, ekranda ${JSON.stringify(o)}`);
      else assert.ok(o.soz && o.mushafBoy >= 60, `${w}x${h} dikeyde söz ve Kur'an ${JSON.stringify(o)}`);
    } finally {
      await c2.close();
    }
  }
});

await adim('PDF indirilemezse "Kitap açılamadı" ve "Yeniden dene"; yeniden deneyince açılır', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  try {
    let durum = 'kopuk';
    // (sonra eklenen yol önce bakar: hata yoksa asıl sunucuya düşer)
    await kitapYolu(c2);
    await kitapYolu(c2, { hata: (r) => (durum === 'kopuk' ? r.abort('internetdisconnected') : durum === 'yok' ? r.fulfill({ status: 404, body: '' }) : r.fallback()) });
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    await p2.goto(base + '#/gunes/lemalar/3');
    await p2.waitForSelector('.okuyucu__yeniden');
    assert.match(await p2.locator('.okuyucu__durum').innerText(), /Kitap açılamadı/);
    assert.equal(await p2.locator('.okuyucu__durum').getAttribute('role'), 'status');
    // odak "Yeniden dene"de: Enter ile denenir
    assert.equal(await p2.evaluate(() => document.activeElement?.className), 'okuyucu__yeniden');
    durum = 'yok';
    await p2.keyboard.press('Enter');
    await p2.waitForFunction(() => document.querySelector('.okuyucu__durum')?.innerText.includes('Bu kitabın dosyası bulunamadı'));
    durum = 'var';
    await p2.locator('.okuyucu__yeniden').click();
    await cizildi(p2);
    assert.equal(await sayfaNo(p2), '3 / 36');
  } finally {
    await c2.close();
  }
});

await adim('büyük kitap parça parça iner (sunucu Accept-Ranges göstermese de); "Bu sayfanın videosu" Oku\'da açar, çıkınca aynı sayfaya dönülür', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  try {
    await kitapYolu(c2);
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    const once = { ...kitapSunucusu };
    await p2.goto(base + '#/gunes/sualar/203');
    await sekmeOlsun('kitap', p2);
    await cizildi(p2);
    assert.equal(await sayfaNo(p2), '203 / 210');
    assert.equal(await p2.locator('.okuyucu__bolum').innerText(), 'On Birinci Şuâ');
    const inen = kitapSunucusu.bayt - once.bayt;
    assert.ok(kitapSunucusu.aralik > once.aralik, 'aralık isteği yok');
    assert.ok(inen < buyukPdf.length / 2, `kitabın çoğu indi: ${inen} / ${buyukPdf.length}`);
    // bu sayfada geçen video
    const video = p2.locator('.okuyucu__video');
    await video.waitFor();
    assert.match(await video.innerText(), /^Bu sayfanın videosu\s*· \d+:\d\d$/);
    assert.match(await video.getAttribute('aria-label'), /^Bu sayfanın videosu: On Birinci Şuâ’dan, \d+:\d\d$/);
    await p2.keyboard.press('ArrowRight');
    await hashOlsun('#/gunes/sualar/204', p2);
    assert.equal(await video.isHidden(), true);
    await p2.keyboard.press('ArrowLeft');
    await hashOlsun('#/gunes/sualar/203', p2);
    await video.click();
    await sekmeOlsun('oku', p2);
    assert.equal(hash(p2), `#/oku/${F}`);
    // Oku'dan çıkınca kitaba (aynı sayfa, çizili) dönülür
    await p2.keyboard.press('Escape');
    await sekmeOlsun('kitap', p2);
    assert.equal(hash(p2), '#/gunes/sualar/203');
    assert.equal(await p2.locator('.okuyucu__yuva[data-i="202"] .okuyucu__sayfa').getAttribute('data-cizildi'), '');
    // bağlantı bir an koparken başka sayfaya gidilir: bağlantı gelince sayfa yine çizilir (parçalar yeniden istenir)
    let kopuk = true;
    await kitapYolu(c2, { hata: (r) => (kopuk ? r.abort('internetdisconnected') : r.fallback()) });
    await p2.evaluate(() => (location.hash = '#/gunes/sualar/120'));
    await hashOlsun('#/gunes/sualar/120', p2);
    await p2.waitForTimeout(2500);
    assert.equal(await p2.locator('.okuyucu__yuva[data-i="119"] .okuyucu__sayfa').getAttribute('data-cizildi'), null);
    kopuk = false;
    await cizildi(p2);
    assert.equal(await sayfaNo(p2), '120 / 210');
  } finally {
    await c2.close();
  }
});

await adim('kitap yüklenirken çıkılırsa indirme bırakılır, kalınan yer bozulmaz; başka kitap açılınca öncekinin yeri korunur', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  try {
    await kitapYolu(c2, { gecikme: 1500 });
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    await p2.goto(base + '#/gunes');
    await p2.evaluate(() => localStorage.setItem('nuruhakikat.gunes.yer', JSON.stringify({ lemalar: { sayfa: 5, zaman: 1 }, sozler: { sayfa: 21, zaman: 2 } })));
    await p2.evaluate(() => (location.hash = '#/gunes/lemalar/20'));
    await sekmeOlsun('kitap', p2);
    // yüklenirken odak okuyucuda: Escape kapatır
    await p2.waitForTimeout(300);
    assert.equal(await p2.evaluate(() => !!document.activeElement?.closest('#view-kitap')), true);
    await p2.keyboard.press('Escape');
    await sekmeOlsun('gunes', p2);
    await p2.waitForTimeout(2500);
    const yer = await p2.evaluate(() => JSON.parse(localStorage.getItem('nuruhakikat.gunes.yer')));
    assert.equal(yer.lemalar.sayfa, 5);
    assert.equal(await p2.locator('#view-kitap .okuyucu__sayfa canvas').count(), 0);
    // önce Lem'alar okunup kapatılır, sonra Sözler: Sözler'in yeri (21) korunur, oradan açılır
    await p2.evaluate(() => (location.hash = '#/gunes/lemalar/9'));
    await cizildi(p2);
    await p2.keyboard.press('Escape');
    await sekmeOlsun('gunes', p2);
    await p2.evaluate(() => (location.hash = '#/gunes/sozler'));
    await p2.waitForTimeout(600);
    assert.equal((await p2.evaluate(() => JSON.parse(localStorage.getItem('nuruhakikat.gunes.yer')))).sozler.sayfa, 21);
    await cizildi(p2);
    assert.equal(await sayfaNo(p2), '20 / 36');
    await p2.waitForSelector('.okuyucu__bildirim:not([hidden])');
  } finally {
    await c2.close();
  }
});

await adim('masaüstünde: kütüphane ortada bir sütun; ipucu Escape\'i söyler; görünmez "Oku\'dan çık" klavyeyle Kenz\'e döndürür', async () => {
  const c2 = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  try {
    const p2 = await c2.newPage();
    await p2.goto(base + '#/kenz');
    await p2.waitForSelector('.kart');
    assert.ok((await p2.locator('.kutuphane').boundingBox()).width <= 600);
    await p2.locator('.tab--oku').click();
    await p2.waitForFunction(() => document.querySelector('.akis__ipucu.gorunur')?.textContent === 'Çıkmak için Esc tuşuna basın');
    // Ekranda yine yalnız Menba, Neşret ve üç nokta
    assert.deepEqual(await gorunenDugmeler(p2), ['Menba', 'Neşret', '']);
    await p2.locator('.akis__cik').focus();
    await p2.keyboard.press('Enter');
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
  } finally {
    await c2.close();
  }
});

await adim('gerçek kitap listesiyle (PDF yok): 14 eser RNK Neşriyat\'ın okuma sitesinde (rnk.tr) açılır, 360 × 640\'ta raf, söz ve levha sığar (görseller yüklenir); Menba\'da "Kitapta oku" kitabı orada videonun sayfasında yeni sekmede açar', async () => {
  const c2 = await browser.newContext({ viewport: { width: 360, height: 640 }, isMobile: true, hasTouch: true });
  try {
    await c2.route(/^https:\/\/rnk\.tr\//, (r) => r.fulfill({ status: 200, contentType: 'text/html', body: '<title>Risale-i Nur</title>' }));
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    p2.on('response', (r) => r.status() >= 400 && hatalar.push(`${r.status()} ${r.url()}`));
    await p2.goto(baseGercek + '#/gunes');
    await p2.waitForSelector('#view-gunes .cilt');
    const raf = await p2.evaluate(() =>
      Array.from(document.querySelectorAll('#view-gunes .cilt'), (e) => [e.getAttribute('aria-label'), e.getAttribute('href'), e.getAttribute('target'), e.className]),
    );
    const KIMLIK = ['sozler', 'mektubat', 'lemalar', 'sualar', 'mesnevi', 'isarat', 'barla', 'kastamonu', 'emirdag1', 'sikke', 'tarihce', 'asamusa', 'imankufur', 'muhakemat'];
    assert.deepEqual(raf, ESERLER.map((ad, i) => [`${ad}, RNK Neşriyat sitesinde açılır`, `https://rnk.tr/r?s=tr&b=${KIMLIK[i]}`, '_blank', 'cilt cilt--dis']));
    assert.equal(await p2.locator('#view-gunes .gunes__not').count(), 0);
    assert.ok(!(await p2.locator('#view-gunes').innerText()).includes('sitesinde açılır'));
    await p2.waitForFunction(() => document.querySelector('#view-gunes .gunes__mushaf').complete);
    const olcu = await p2.evaluate(() => {
      const menu = document.querySelector('.tabbar').getBoundingClientRect().top;
      const ciltler = Array.from(document.querySelectorAll('#view-gunes .cilt'), (c) => c.getBoundingClientRect());
      const levha = document.querySelector('#view-gunes .gunes__levha').getBoundingClientRect();
      return { menu, enInce: Math.min(...ciltler.map((r) => r.width)), enAlt: Math.max(...ciltler.map((r) => r.bottom), levha.bottom), kaydirma: document.querySelector('.gunes').scrollHeight - innerHeight, mushaf: document.querySelector('#view-gunes .gunes__mushaf').naturalWidth };
    });
    assert.ok(olcu.enInce >= 16.5 && olcu.enAlt <= olcu.menu - 15 && olcu.kaydirma <= 0 && olcu.mushaf === 415, JSON.stringify(olcu));
    // Menba: Şuâlar'ın PDF'i yok; "Kitapta oku" RNK'nın okuma sitesinde videonun sayfasını (203) açar
    await p2.goto(baseGercek + `#/oku/${F}`);
    await p2.waitForSelector('.reel[data-aktif]');
    await p2.locator('.reel[data-aktif] .reel__dugme--menba').click();
    await p2.waitForSelector('.alt-sayfa.acik');
    // Oku kayarak açılır, Menba sayfası da aşağıdan kayar: ölçüm açılış bittikten sonra
    await p2.waitForFunction(() => getComputedStyle(document.querySelector('.alt-sayfa.acik')).transform === 'none');
    const oku = p2.locator('.alt-sayfa.acik .menba__oku');
    assert.equal(await oku.getAttribute('href'), 'https://rnk.tr/r?s=tr&b=sualar&p=203');
    assert.equal(await oku.getAttribute('target'), '_blank');
    assert.equal(await oku.getAttribute('rel'), 'noopener');
    assert.equal(await oku.getAttribute('aria-label'), 'Kitapta oku: Şuâlar, 203. sayfa, RNK Neşriyat sitesinde açılır');
    assert.equal(await oku.locator('.menba__oku-dis svg').count(), 1);
    const b = await oku.boundingBox();
    assert.ok(b.height >= 44 && b.x >= 0 && b.x + b.width <= 360, JSON.stringify(b));
    const [yeni] = await Promise.all([c2.waitForEvent('page'), oku.click()]);
    await yeni.waitForLoadState();
    assert.equal(yeni.url(), 'https://rnk.tr/r?s=tr&b=sualar&p=203');
    await yeni.close();
    // uygulama yerinde kalır: Oku'da, aynı video, Menba açık
    assert.equal(await p2.evaluate(() => document.getElementById('app').dataset.sekme), 'oku');
    assert.equal(new URL(p2.url()).hash, `#/oku/${F}`);
    assert.equal(await p2.locator('.alt-sayfa.acik').count(), 1);
    // telefon uygulaması gibi küçük çözünürlüksüz derleme: üç nokta doğrudan hız seçeneklerini açar
    await p2.keyboard.press('Escape');
    await p2.waitForFunction(() => !document.querySelector('.alt-sayfa'));
    const diger = p2.locator('.reel[data-aktif] .reel__dugme--diger');
    assert.equal(await diger.getAttribute('aria-label'), 'Oynatma hızı: Normal');
    await diger.click();
    await p2.waitForSelector('.alt-sayfa.acik .hiz__secenek');
    assert.equal(await p2.locator('.alt-sayfa.acik .alt-sayfa__baslik').textContent(), 'Hız');
    assert.deepEqual(await p2.locator('.alt-sayfa.acik .hiz__secenek').allInnerTexts(), ['0,5×', '0,75×', 'Normal', '1,25×', '1,5×']);
    assert.equal(await p2.locator('.alt-sayfa.acik .ayar__satir, .alt-sayfa.acik .ayar__geri').count(), 0);
    assert.match(await p2.locator(`.reel[data-id="${F}"] video`).getAttribute('src'), new RegExp(`/videolar/${F}\\.mp4$`));
    await p2.keyboard.press('Escape');
    await p2.waitForFunction(() => !document.querySelector('.alt-sayfa'));
    // Kenz araması bütün videoların metinlerinde: "şükür" → Otuzuncu Lem'a'dan (Hamd ve şükür) önce
    await p2.goto(baseGercek + '#/kenz');
    await p2.locator('#kenz-ara').fill('şükür');
    await p2.waitForFunction(() => document.querySelector('.kenz__sonuc-listesi a.kart')?.getAttribute('href') === '#/oku/nimet-ve-sukur');
    assert.ok((await p2.locator('.kenz__sonuc-listesi a.kart').count()) >= 3);
    assert.ok((await p2.locator('.kenz__sonuc-listesi a.kart').first().locator('.kart__kesit mark').allTextContents()).includes('şükür'));
  } finally {
    await c2.close();
  }
});

await adim('telefon tarayıcısında ve ana ekrana eklenmiş uygulamada Menba açılınca kırmızı uyarının tamamı kaydırmadan görünür: resim sığmayan kadar, en çok beşte bir küçülür (yatık telefonda hiç küçülmez)', async () => {
  // [en, boy, üstteki ve alttaki güvenli alan, konuları bir satır ve iki satır olan videolar]
  for (const [en, boy, ust, alt, kimlikler] of [
    [390, 664, 0, 0, ['ihlas', 'dunya-misafirhanesi']],
    [402, 716, 0, 0, ['ihlas', 'gul-ve-beka']],
    [390, 844, 47, 34, ['ihlas', 'iman-ve-marifetullah']],
    [844, 390, 0, 21, ['ihlas']],
  ]) {
    const c2 = await browser.newContext({ viewport: { width: en, height: boy }, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
    try {
      const p2 = await c2.newPage();
      p2.on('pageerror', (e) => hatalar.push(String(e)));
      await (await c2.newCDPSession(p2)).send('Emulation.setSafeAreaInsetsOverride', { insets: { top: ust, bottom: alt } });
      for (const id of kimlikler) {
        await p2.goto(baseGercek + `#/oku/${id}`);
        await p2.waitForFunction((i) => document.querySelector('.reel[data-aktif]')?.dataset.id === i, id);
        await p2.locator('.reel[data-aktif] .reel__dugme--menba').tap();
        await p2.waitForSelector('.alt-sayfa.acik');
        await p2.waitForTimeout(450);
        const o = await p2.evaluate(() => {
          const resim = document.querySelector('.menba__resim');
          const boyu = resim.querySelector('.raf').getBoundingClientRect().width;
          const uyari = document.querySelector('.menba__uyari').getBoundingClientRect();
          resim.style.removeProperty('--eksik');
          return { oran: boyu / resim.querySelector('.raf').getBoundingClientRect().width, uyariAlt: uyari.bottom, kayma: document.querySelector('.alt-sayfa__govde').scrollTop };
        });
        const yer = `${en} x ${boy}, ${id}: ${JSON.stringify(o)}`;
        if (en > boy) assert.equal(o.oran, 1, yer);
        else assert.ok(o.uyariAlt <= boy - alt - 1 && o.kayma === 0 && o.oran > 0.79, yer);
        await p2.keyboard.press('Escape');
        await p2.waitForFunction(() => !document.querySelector('.alt-sayfa'));
      }
    } finally {
      await c2.close();
    }
  }
});

await adim('gerçek video listesiyle: Oku akışı her açılışta karışık sırayla (her video bir kez), paylaşılan ya da Kenz\'de dokunulan video başta; her videonun paylaşım sayfası ve önizlemesi var; Kenz\'de kitaplar Külliyat sırasıyla, bölümler ve videolar sayfa sırasıyla, kartlarda konular alt alta', async () => {
  const { videolar: liste } = JSON.parse(await readFile(resolve('content/oku/videolar.json'), 'utf8'));
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    p2.on('response', (r) => r.status() >= 400 && hatalar.push(`${r.status()} ${r.url()}`));
    const sira = () => p2.locator('.reel').evaluateAll((l) => l.map((r) => r.dataset.id));
    const kimlikler = liste.map((v) => v.id);
    // paylaşılan bağlantıyla açılış: o video başta ve oynar, öbürleri altında karışık sırayla
    const paylasilan = liste[Math.min(3, liste.length - 1)].id;
    await p2.goto(baseGercek + `#/oku/${paylasilan}`);
    await p2.waitForFunction((i) => document.querySelector('.reel[data-aktif]')?.dataset.id === i, paylasilan);
    let s = await sira();
    assert.equal(s[0], paylasilan);
    assert.deepEqual([...s].sort(), [...kimlikler].sort());
    assert.equal(await p2.locator('.akis').evaluate((a) => a.scrollTop), 0);
    assert.deepEqual(await p2.locator('.reel').evaluateAll((l) => l.map((r) => r.getAttribute('aria-posinset'))), s.map((_, i) => String(i + 1)));
    await p2.waitForFunction(() => {
      const v = document.querySelector('.reel[data-aktif] video');
      return v && !v.paused && v.currentTime > 0.3;
    });
    // her yeni açılışta başka bir sıra (her video yine bir kez)
    const siralar = new Set();
    for (let k = 0; k < 6; k++) {
      await p2.goto(baseGercek + `?acilis=${k}#/oku`);
      await p2.waitForSelector('.reel[data-aktif]');
      s = await sira();
      assert.deepEqual([...s].sort(), [...kimlikler].sort());
      // adres yazılmadan açılınca akışın ilk videosu oynar
      assert.equal(await p2.locator('.reel[data-aktif]').getAttribute('data-id'), s[0]);
      siralar.add(s.join(' '));
    }
    if (liste.length > 2) assert.ok(siralar.size > 1, `hep aynı sıra: ${[...siralar][0]}`);
    // Kenz'den ilk kez Oku'ya geçince dokunulan video başta; ikinci kez geçince sıra korunur, akış o videoya kayar
    const son = liste[liste.length - 1].id;
    await p2.goto(baseGercek + '?acilis=kenz#/kenz');
    await p2.waitForSelector('.kart');
    await p2.locator(`a.kart[href="#/oku/${son}"]`).click();
    await p2.waitForFunction((i) => document.querySelector('.reel[data-aktif]')?.dataset.id === i, son);
    const ilkSira = await sira();
    assert.equal(ilkSira[0], son);
    if (liste.length > 1) {
      const baska = liste.find((v) => v.id !== son).id;
      await p2.keyboard.press('Escape');
      await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
      await p2.locator(`a.kart[href="#/oku/${baska}"]`).click();
      await p2.waitForFunction((i) => document.querySelector('.reel[data-aktif]')?.dataset.id === i, baska);
      assert.deepEqual(await sira(), ilkSira);
      const yer = await p2.locator('.akis').evaluate((a) => Math.round(a.scrollTop / a.clientHeight));
      assert.equal(yer, ilkSira.indexOf(baska));
    }
    for (const v of liste) {
      const sayfa = await (await fetch(`${baseGercek}v/${v.id}/`)).text();
      assert.match(sayfa, new RegExp(`og:image" content="[^"]*${v.onizleme.replace(/[.]/g, '\\.')}"`), v.id);
      assert.equal((await fetch(baseGercek + v.onizleme)).status, 200, v.onizleme);
      assert.equal((await fetch(baseGercek + v.kapak)).status, 200, v.kapak);
    }
    // Kenz: beklenen gruplar listeden (Külliyat sırası; kitapta ilk sayfaya göre bölümler, sayfaya göre videolar)
    const KULLIYAT = ['Sözler', 'Mektubat', "Lem'alar", 'Şuâlar', 'Mesnevî-i Nûriye', "İşârâtü'l-İ'câz", 'Barla Lâhikası', 'Kastamonu Lâhikası', 'Emirdağ Lâhikası', 'Sikke-i Tasdîk-i Gaybî', 'Tarihçe-i Hayat', 'Asâ-yı Mûsâ', 'İman ve Küfür Muvâzeneleri', 'Muhâkemat'];
    const tip = (x) => x.replace(/'/g, '’');
    const beklenen = [...new Set(liste.map((v) => v.kitap))]
      .sort((a, b) => KULLIYAT.indexOf(a) - KULLIYAT.indexOf(b))
      .map((kitap) => {
        const bolumler = [...new Set(liste.filter((v) => v.kitap === kitap).map((v) => v.bolum))].map((bolum) =>
          liste.filter((v) => v.kitap === kitap && v.bolum === bolum).sort((a, b) => (a.sayfa ?? Infinity) - (b.sayfa ?? Infinity)),
        );
        bolumler.sort((a, b) => (a[0].sayfa ?? Infinity) - (b[0].sayfa ?? Infinity));
        return [tip(kitap), bolumler.map((vs) => [tip(vs[0].bolum).toLocaleUpperCase('tr'), vs.map((v) => `#/oku/${v.id}`)])];
      });
    await p2.goto(baseGercek + '#/kenz');
    await p2.waitForSelector('.kart');
    const kenz = await p2.locator('.kitap').evaluateAll((l) =>
      l.map((k) => [
        k.querySelector('.kitap__ad').textContent,
        Array.from(k.querySelectorAll('.bolum'), (b) => [b.querySelector('.bolum__ad span').textContent.toLocaleUpperCase('tr'), Array.from(b.querySelectorAll('a.kart'), (a) => a.getAttribute('href'))]),
      ]),
    );
    assert.deepEqual(kenz, beklenen);
    // her kartta videonun konuları ("#" ile, listedeki sırayla): alt alta, kartın içinde (rafta da)
    const sirala = (l) => l.sort((a, b) => a[0].localeCompare(b[0]));
    const konular = await p2.locator('a.kart').evaluateAll((l) =>
      l.map((a) => {
        const kart = a.getBoundingClientRect();
        const c = Array.from(a.querySelectorAll('.etiket'), (x) => [x.textContent, x.getBoundingClientRect()]);
        return [
          a.dataset.video,
          c.map(([t]) => t),
          c.every(([, r], i) => i === 0 || r.top >= c[i - 1][1].bottom - 0.5),
          c.every(([, r]) => r.left >= kart.left - 0.5 && r.right <= kart.right + 0.5),
        ];
      }),
    );
    assert.deepEqual(sirala(konular), sirala(liste.map((v) => [v.id, v.etiketler.map((e) => `#${tip(e)}`), true, true])));
    // üç ve daha çok kitap: başta fihrist
    if (beklenen.length >= 3) assert.equal(await p2.locator('.fihrist__kitap').count(), beklenen.length);
  } finally {
    await c2.close();
  }
});

bolum('yayin', 'Yayın: açılış sırası, yeni sürüm, internetsiz açılış, kopan bağlantı');

/** Service worker sayfayı devraldı ve görsel, yazı, betik önbelleği doldu */
const internetsizHazir = (p) =>
  p.evaluate(async () => {
    const dolu = async () => navigator.serviceWorker.controller && (await (await caches.open('nuruhakikat-arka-plan')).keys()).length > 0;
    while (!(await dolu())) await new Promise((r) => setTimeout(r, 50));
  });
const surumu = (p) => p.evaluate(() => Number(document.documentElement.dataset.surum ?? 0));

await adim('paylaşılan bağlantı: ilk karede Oku zemini (ana ekran görünmez), kapak baştan istenir; ana ekranın görseli ve öbür ekranlar video birikmeden inmez, sağa çekince iner', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    const istekler = [];
    p2.on('request', (r) => istekler.push(new URL(r.url()).pathname.replace('/A/', '')));
    // betik geciksin: index.html'in kendi başına çizdiği kare görülsün
    await p2.route('**/assets/index-*.js', async (r) => (await new Promise((t) => setTimeout(t, 700)), r.continue()));
    // video ağır ağır insin: önünde birikmesin
    yayin.yarim = { yol: '/videolar/ihlas.mp4', bayt: 400_000 };
    await p2.goto(base + `#/oku/${I}`, { waitUntil: 'commit' });
    await p2.waitForFunction(() => document.styleSheets.length && document.querySelector('.tabbar'));
    const ilk = await p2.evaluate(() => ({
      zemin: getComputedStyle(document.querySelector('.app')).backgroundColor,
      menu: getComputedStyle(document.querySelector('.tabbar')).visibility,
      tema: document.querySelector('meta[name="theme-color"]').content,
      gorsel: document.querySelectorAll('.bg__img').length,
    }));
    assert.deepEqual(ilk, { zemin: 'rgb(5, 7, 13)', menu: 'hidden', tema: '#000000', gorsel: 0 });
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video')?.currentTime > 0.3);
    await p2.waitForTimeout(500);
    const kapak = istekler.indexOf('videolar/ihlas-kapak.jpg');
    assert.ok(kapak >= 0 && kapak <= 4, `kapak ${kapak}. istek: ${istekler.slice(0, 6)}`);
    const digerleri = istekler.filter((y) => /bg-|raf-|kuran-|-kart\.webp$/.test(y) && y !== 'videolar/ihlas-kart.webp');
    assert.deepEqual(digerleri, [], 'video birikmeden başka ekranların görseli istenmez');
    assert.equal(istekler.filter((y) => y.endsWith('.mp4')).length > 0 && istekler.some((y) => y.includes(F) && y.endsWith('.mp4')), false, 'sıradaki video izlenenin önüne geçmez');
    // sağa çekince altındaki ana ekran görselleriyle gelir; öbür ekranların dosyaları o indikten sonra istenir
    const cikis = istekler.length;
    let gorselIndi = 0;
    await p2.route('**/assets/bg-*', async (r) => {
      await new Promise((t) => setTimeout(t, 500));
      gorselIndi = istekler.length;
      await r.continue();
    });
    const s = await surukle(p2, 40, 320, 420);
    await p2.waitForFunction(() => document.querySelector('.bg__img')?.naturalWidth > 0);
    await s.birak();
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
    await p2.waitForFunction(() => document.querySelector('#view-gunes .gunes__mushaf')?.naturalWidth > 0);
    assert.deepEqual(istekler.slice(cikis, gorselIndi).filter((y) => /raf-|kuran-|-kart\.webp$|woff2/.test(y)), []);
  } finally {
    yayin.yarim = null;
    await c2.close();
  }
});

await adim('ana ekranla açılınca önce onun görseli iner; öbür ekranların görselleri, yazı tipleri ve internetsiz açılışın dosyaları ondan sonra', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    const istekler = [];
    c2.on('request', (r) => istekler.push(new URL(r.url()).pathname.replace('/A/', '')));
    let gorselIndi = 0;
    await p2.route('**/assets/bg-*', async (r) => {
      await new Promise((t) => setTimeout(t, 800));
      gorselIndi = istekler.length;
      await r.continue();
    });
    await p2.goto(base, { waitUntil: 'load' });
    await p2.waitForFunction(() => document.querySelector('#view-gunes .gunes__mushaf')?.naturalWidth > 0);
    await p2.waitForFunction(() => navigator.serviceWorker.controller);
    assert.deepEqual(istekler.slice(0, gorselIndi).filter((y) => /raf-|kuran-|kapak|kart|woff2|sw\.js/.test(y)), []);
  } finally {
    await c2.close();
  }
});

await adim('yeni sürüm yayınlanınca bir yenilemeyle gelir (sayfa kendini bir kez yeniler); video izlenirken gelmez, uygulama arka plana geçince gelir', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    let yukleme = 0;
    p2.on('load', () => yukleme++);
    await p2.goto(base);
    await internetsizHazir(p2);
    await p2.waitForTimeout(500);
    assert.equal(yukleme, 1, 'ilk ziyarette sayfa kendini yenilemez');
    assert.equal(await surumu(p2), 0);
    // yayın 1: kullanıcı sayfayı yeniler
    yayin.surum = 1;
    await p2.reload();
    await p2.waitForFunction(() => document.documentElement.dataset.surum === '1');
    await p2.waitForTimeout(1000);
    assert.equal(yukleme, 3, 'yenileme ve ardından yeni sürüm için bir kez daha');
    // yayın 2: kullanıcı Oku'dayken iner; video bölünmez
    await p2.evaluate(() => sessionStorage.clear());
    await p2.locator('.tab--oku').click();
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video')?.currentTime > 0.3);
    yayin.surum = 2;
    await p2.evaluate(async () => {
      const kayit = await navigator.serviceWorker.getRegistration();
      const oncekiler = kayit.active;
      await kayit.update();
      await new Promise((r) => {
        const bak = () => (kayit.active !== oncekiler && kayit.active?.state === 'activated' ? r() : setTimeout(bak, 50));
        bak();
      });
    });
    await gorunurluk(p2, 'hidden');
    await gorunurluk(p2, 'visible');
    await p2.waitForTimeout(500);
    assert.equal(await surumu(p2), 1, 'video izlenirken yenilenmez');
    assert.equal(yukleme, 3);
    // Oku'dan çıkınca da ekrandayken yenilenmez; arka plana geçince yeni sürüm gelir
    await p2.keyboard.press('Escape');
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
    await p2.waitForTimeout(300);
    assert.equal(yukleme, 3);
    await gorunurluk(p2, 'hidden').catch(() => {});
    await p2.waitForFunction(() => document.documentElement.dataset.surum === '2');
    assert.equal(yukleme, 4);
  } finally {
    yayin.surum = 0;
    await c2.close();
  }
});

await adim('yeni sürüm inerken yenilenen sayfa da, kurulumun başını kaçırdığı hâlde, inince yeni sürüme geçer', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  /** Service worker'ın yeni sürümü bu duruma gelene dek bekler */
  const kurulumda = (p, durum) =>
    p.evaluate(async (durum) => {
      const kayit = await navigator.serviceWorker.getRegistration();
      const oldu = { iniyor: () => kayit.installing, devraldi: () => !kayit.installing && !kayit.waiting && kayit.active.state === 'activated' && navigator.serviceWorker.controller === kayit.active }[durum];
      for (let i = 0; !oldu(); i++) await new Promise((r, hata) => (i < 500 ? setTimeout(r, 40) : hata(new Error(`yeni sürüm: "${durum}" olmadı`))));
    }, durum);
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    await p2.goto(base);
    await internetsizHazir(p2);
    // acilirken: yeni sürüm, sayfanın betiği daha çalışmadan (stili bekler) sayfayı devralır; haberini kimse duymaz
    for (const [surum, acilirken] of [[1, false], [2, true]]) {
      let indi, stilIndi;
      yayin.kurulum = new Promise((r) => (indi = r));
      yayin.surum = surum;
      await p2.evaluate(() => sessionStorage.clear());
      await p2.reload();
      await kurulumda(p2, 'iniyor');
      if (acilirken) yayin.stil = new Promise((r) => (stilIndi = r));
      await p2.reload({ waitUntil: 'commit' });
      if (!acilirken) await p2.waitForTimeout(700);
      assert.equal(await surumu(p2), surum - 1);
      indi();
      if (acilirken) await kurulumda(p2, 'devraldi').then(stilIndi);
      await p2.waitForFunction((s) => document.documentElement.dataset.surum === s, String(surum));
    }
  } finally {
    Object.assign(yayin, { surum: 0, kurulum: null, stil: null });
    await c2.close();
  }
});

await adim('yeni sürüm sayfayı devralırken bir ekran açan orada kalır (yenileme onu ana ekrana atmaz); yeni sürüm uygulama arka plana geçince gelir', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    await p2.goto(base);
    await internetsizHazir(p2);
    const el = await parmak(p2);
    const k = await p2.locator('.tab--kenz').boundingBox();
    yayin.surum = 1;
    await p2.reload();
    // (Chrome yeni sürümün etkinleşmesini devralmadan bir saniye sonra bitirir)
    await p2.evaluate(
      () =>
        new Promise((r, hata) => {
          navigator.serviceWorker.addEventListener('controllerchange', () => r(), { once: true });
          setTimeout(() => hata(new Error('yeni sürüm sayfayı devralmadı')), 15000);
        }),
    );
    await el.dokun(k.x + k.width / 2, k.y + k.height / 2);
    await p2.waitForTimeout(2500);
    assert.deepEqual([await p2.evaluate(() => document.getElementById('app').dataset.sekme), await surumu(p2)], ['kenz', 0]);
    await gorunurluk(p2, 'hidden').catch(() => {});
    await p2.waitForFunction(() => document.documentElement.dataset.surum === '1' && document.getElementById('app').dataset.sekme === 'kenz');
  } finally {
    yayin.surum = 0;
    await c2.close();
  }
});

await adim('uygulamanın betiği inemezse paylaşılan bağlantı ve ekran adresleri boş kalmaz: ana ekran ve menü görünür; internet dönünce ya da menüye dokununca istenen ekran açılır', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
  try {
    for (const [adres, tekrar, sekme] of [
      [`v/${I}/`, (p) => p.evaluate(() => dispatchEvent(new Event('online'))), 'oku'],
      ['#/kenz', (p) => p.locator('.tab--gunes').tap(), 'gunes'],
    ]) {
      const p2 = await c2.newPage();
      p2.on('pageerror', (e) => hatalar.push(String(e)));
      await p2.route('**/assets/index-*.js', (r) => r.abort());
      await p2.goto(base + adres);
      await p2.waitForFunction(() => document.querySelector('.bg__img')?.naturalWidth > 0);
      const hal = await p2.evaluate(() => ({
        gorsel: getComputedStyle(document.querySelector('.bg__img')).visibility,
        menu: getComputedStyle(document.querySelector('.tabbar')).visibility,
        zemin: document.getElementById('app').dataset.zemin,
        tema: document.querySelector('meta[name="theme-color"]').content,
      }));
      assert.deepEqual(hal, { gorsel: 'visible', menu: 'visible', zemin: 'ana', tema: '#5AA2EC' }, adres);
      await p2.unroute('**/assets/index-*.js');
      await tekrar(p2);
      await p2.waitForFunction((s) => document.getElementById('app')?.dataset.sekme === s, sekme);
    }
  } finally {
    await c2.close();
  }
});

/** Siteyi yalnız önceki sürümüyle (I videosu daha eklenmemişken) açmış telefon; sonra video eklenir */
const eskiSurumluTelefon = async () => {
  const onceki = resolve('dist-test-onceki');
  const liste = JSON.parse(await readFile('scripts/fixtures/videolar.json', 'utf8'));
  liste.videolar = liste.videolar.filter((v) => v.id !== I);
  const listeYolu = join(tmpdir(), 'nuruhakikat-onceki-videolar.json');
  await writeFile(listeYolu, JSON.stringify(liste));
  Object.assign(process.env, { KITAPLAR_JSON: 'scripts/fixtures/kitaplar.json', VIDEOLAR_JSON: listeYolu, OKU_SABIT_SIRA: '1' });
  // (public/ altındakiler dist-test'ten sunulur)
  await (await import('vite')).build({ logLevel: 'error', build: { outDir: onceki, emptyOutDir: true, copyPublicDir: false } });
  const c = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  c.on('page', (p) => p.on('pageerror', (e) => hatalar.push(String(e))));
  // oynayan videolar, bekleme ekranı ve sayfanın kaç kez açıldığı (yenileme dâhil)
  await c.addInitScript(() => {
    if (location.origin === 'null') return; // (sekmenin ilk, boş sayfası)
    const yaz = (ad, deger) => sessionStorage.setItem(ad, (sessionStorage.getItem(ad) ?? '') + deger + ' ');
    if (!location.pathname.includes('/v/')) yaz('acilis', location.hash || '-');
    addEventListener('playing', (e) => yaz('oynayan', e.target.closest('.reel').dataset.id), true);
    new MutationObserver(() => {
      const b = document.querySelector('.akis__bekle');
      if (b && !sessionStorage.getItem('beklenen')) yaz('beklenen', `${b.style.backgroundImage} ${b.getBoundingClientRect().height}`);
    }).observe(document, { childList: true, subtree: true });
  });
  yayin.onceki = onceki;
  try {
    const p = await c.newPage();
    await p.goto(base);
    await internetsizHazir(p);
    assert.equal(await p.locator(`.reel[data-id="${I}"]`).count(), 0, 'önceki sürümde bu video yok');
    await p.close();
  } finally {
    yayin.onceki = null;
  }
  return c;
};
const videoSuruyor = (p, id) => p.waitForFunction((i) => document.querySelector(`.reel[data-aktif][data-id="${i}"] video`)?.currentTime > 0.3, id);
const izler = (p) =>
  p.evaluate(() => {
    const al = (ad) => (sessionStorage.getItem(ad) ?? '').trim();
    return { hash: location.hash, acilis: al('acilis'), beklenen: al('beklenen'), oynayan: [...new Set(al('oynayan').split(' '))].join(), kutu: document.querySelectorAll('.akis__bekle').length };
  });

await adim('yeni eklenen videonun paylaşılan bağlantısı, eski sürümü saklı telefonda da ilk dokunuşta o videoyu açar; telefonun tanıdığı videoda saklanan sürüm bırakılmaz', async () => {
  const c2 = await eskiSurumluTelefon();
  try {
    const p2 = await c2.newPage();
    await p2.goto(base + `v/${I}/`);
    await videoSuruyor(p2, I);
    assert.deepEqual(await izler(p2), { hash: `#/oku/${I}`, acilis: `#/oku/${I}`, beklenen: '', oynayan: I, kutu: 0 });
    // uygulama yeni sürümü kurdu; bağlantı artık saklanan sürümle açılır (arkasında ?… olsa da)
    await internetsizHazir(p2);
    const p3 = await c2.newPage();
    await p3.goto(base + `v/${I}/?kaynak=deneme`);
    await videoSuruyor(p3, I);
    assert.ok(await p3.evaluate(() => performance.getEntriesByType('navigation')[0].workerStart > 0), 'saklanan sürüm bırakılmış');
    assert.ok(await p3.evaluate(() => navigator.serviceWorker.controller !== null));
  } finally {
    await c2.close();
  }
});

await adim('uygulamanın içinde de: saklanan sürümde olmayan video istenince başka video oynamaz, kapağında beklenir, yeni sürüm inince o video gelir; olmayan video söylenir ve akış açılır', async () => {
  const c2 = await eskiSurumluTelefon();
  try {
    const p2 = await c2.newPage();
    await p2.goto(base + `#/oku/${I}`);
    await videoSuruyor(p2, I);
    const adres = `#/oku/${I}`;
    assert.deepEqual(await izler(p2), { hash: adres, acilis: `${adres} ${adres}`, beklenen: `url("./videolar/${I}-kapak.jpg") 844`, oynayan: I, kutu: 0 });
    // olmayan (kaldırılmış) video: yeni sürüm yok, akış başlar ve söylenir
    const p3 = await c2.newPage();
    await p3.goto(base + '#/oku/olmayan-video');
    await p3.waitForFunction(() => document.querySelector('.akis__bildirim').classList.contains('gorunur'));
    assert.equal(await p3.locator('.akis__bildirim').textContent(), 'Bu video bulunamadı');
    await videoSuruyor(p3, F);
    const { hash, acilis, kutu } = await izler(p3);
    assert.deepEqual({ hash, acilis, kutu }, { hash: `#/oku/${F}`, acilis: '#/oku/olmayan-video', kutu: 0 });
  } finally {
    await c2.close();
  }
});

await adim('bir kez açılmış uygulama internetsiz de eksiksiz açılır: ana ekranın görseli (telefon yan çevrilse de), Kenz kartları, arama ve Güneş; kırık resim simgesi görünmez', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    await p2.goto(baseGercek);
    await internetsizHazir(p2);
    yayin.kopuk = () => true;
    await p2.reload();
    const gorsel = () => p2.locator('.bg__img').evaluate(async (i) => (await i.decode().catch(() => {}), { en: i.naturalWidth, gorunur: getComputedStyle(i).visibility }));
    let g = await gorsel();
    assert.ok(g.en > 0 && g.gorunur === 'visible', JSON.stringify(g));
    await p2.setViewportSize({ width: 844, height: 390 });
    await p2.reload();
    g = await gorsel();
    assert.ok(g.en > 0 && g.gorunur === 'visible', `yatay: ${JSON.stringify(g)}`);
    await p2.setViewportSize({ width: 390, height: 844 });
    await p2.locator('.tab--kenz').click();
    await p2.waitForSelector('a.kart');
    // bütün kartlar (ekran dışındakiler de)
    const bozuk = await p2.locator('.kart__img').evaluateAll(async (l) => {
      for (const i of l) i.loading = 'eager';
      await Promise.all(l.map((i) => i.decode().catch(() => {})));
      return l.filter((i) => !i.naturalWidth).map((i) => i.getAttribute('src'));
    });
    assert.deepEqual(bozuk, []);
    await p2.locator('#kenz-ara').fill('namaz');
    await p2.waitForSelector('.kenz__sonuc-listesi .kart__kesit');
    await p2.locator('.kenz__ara-sil').click();
    await p2.locator('.tab--gunes').click();
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'gunes');
    const eksik = await p2.locator('#view-gunes img').evaluateAll(async (l) => (await Promise.all(l.map((i) => i.decode().catch(() => {}))), l.filter((i) => !i.naturalWidth).map((i) => i.src)));
    assert.deepEqual(eksik, []);
    // yüklenemeyen bir görsel görünmez; yüklenince geri gelir
    const deneme = await p2.evaluate(async () => {
      const i = document.createElement('img');
      document.getElementById('view-gunes').append(i);
      const olay = (ad) => new Promise((r) => i.addEventListener(ad, r, { once: true }));
      let bekle = olay('error');
      i.src = 'yok-boyle-bir-gorsel.png';
      await bekle;
      const once = getComputedStyle(i).visibility;
      bekle = olay('load');
      i.src = document.querySelector('.bg__img').currentSrc;
      await bekle;
      const sonra = getComputedStyle(i).visibility;
      i.remove();
      return { once, sonra };
    });
    assert.deepEqual(deneme, { once: 'hidden', sonra: 'visible' });
  } finally {
    yayin.kopuk = () => false;
    await c2.close();
  }
});

await adim('yanlış adres ve yayından kalkmış videonun bağlantısı Türkçe sayfayı açar (site önbellekteyken de), düğmesi uygulamaya götürür; ana ekran arkasında ?… olsa da internetsiz açılır', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    const sayfa = async (adres) => {
      const y = await p2.goto(base + adres);
      assert.equal(y.status(), 404, adres);
      return p2.evaluate(async () => {
        await document.querySelector('img').decode();
        const a = document.querySelector('a');
        return { baslik: document.querySelector('h1').textContent, sekme: document.title, dugme: a.textContent, adres: a.href.replace(location.origin, ''), boy: a.offsetHeight >= 44, tasma: document.documentElement.scrollWidth > innerWidth };
      });
    };
    const bulunamadi = { baslik: 'Sayfa bulunamadı', sekme: 'Sayfa bulunamadı · Nur-u Hakikat', dugme: 'Ana ekranı aç', adres: '/A/', boy: true, tasma: false };
    const kalkmis = { baslik: 'Bu video artık yayında değil', sekme: 'Video yayında değil · Nur-u Hakikat', dugme: 'Oku’yu aç', adres: '/A/#/oku', boy: true, tasma: false };
    assert.deepEqual(await sayfa('yanlis/adres/'), bulunamadi);
    assert.deepEqual(await sayfa('v/kaldirilmis-video/'), kalkmis);
    await p2.locator('a').tap();
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video')?.currentTime > 0.2);
    await p2.goto(base);
    await internetsizHazir(p2);
    assert.deepEqual(await sayfa('yanlis/adres/'), bulunamadi);
    assert.deepEqual(await sayfa('v/kaldirilmis-video/'), kalkmis);
    yayin.kopuk = () => true;
    for (const [adres, sekme] of [['?igsh=abc', 'ana'], ['index.html', 'ana'], [`v/${I}/`, 'oku']]) {
      await p2.goto(base + adres);
      await p2.waitForFunction((s) => document.getElementById('app')?.dataset.sekme === s, sekme);
    }
  } finally {
    yayin.kopuk = () => false;
    await c2.close();
  }
});

await adim('izlerken bağlantı kopunca videonun üstünde yazar; internet gelince video kaldığı saniyeden kendiliğinden sürer (beklerken de, hata almışken de); kullanıcının durdurduğu video sürmez', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    const hal = () =>
      p2.locator('.reel[data-aktif]').evaluate((r) => {
        const v = r.querySelector('video');
        return { saniye: v.currentTime, durdu: v.paused, durum: r.dataset.durum, yazi: r.querySelector('.reel__durum').textContent, duyuru: document.querySelector('#view-oku .visually-hidden[role="status"]').textContent };
      });
    const internetGeldi = async () => {
      yayin.yarim = null;
      await p2.evaluate(() => window.dispatchEvent(new Event('online')));
    };
    const surer = async (onceki) => {
      await p2.waitForFunction((once) => {
        const v = document.querySelector('.reel[data-aktif] video');
        return !v.error && !v.paused && v.readyState >= 3 && v.currentTime > once;
      }, onceki.saniye);
      const h = await hal();
      assert.ok(h.saniye < onceki.saniye + 3, `${onceki.saniye} → ${h.saniye}`);
      assert.deepEqual([h.durum, h.yazi, h.duyuru], ['', '', '']);
    };
    // bağlantı kesildi: inen bitince video bekler
    yayin.yarim = { yol: '/videolar/ihlas.mp4', bayt: 500_000 };
    await p2.goto(base + `#/oku/${I}`);
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif]')?.dataset.durum === 'bekliyor' && document.querySelector('.reel[data-aktif] video').currentTime > 0.5);
    let kopan = await hal();
    await internetGeldi();
    await surer(kopan);
    // sunucu hata verdi: tarayıcı videoyu durdurur (kullanıcının durdurması sayılmaz)
    yayin.yarim = { yol: '/videolar/ihlas.mp4', bayt: 1_500_000, hata: true };
    await p2.goto(base + `?hata#/oku/${I}`);
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video')?.error);
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video').paused);
    kopan = await hal();
    assert.ok(kopan.saniye > 0.5, JSON.stringify(kopan));
    assert.equal(kopan.durum, 'hata');
    assert.equal(kopan.yazi, 'Video açılamadı. Yeniden denemek için dokunun.');
    assert.equal(kopan.duyuru, kopan.yazi, 'ekran okuyucu da duyar');
    await internetGeldi();
    await surer(kopan);
    // kullanıcının durdurduğu video internet gelince kendiliğinden başlamaz
    await p2.touchscreen.tap(195, 300);
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video').paused);
    await internetGeldi();
    await p2.waitForTimeout(400);
    assert.ok((await hal()).durdu, 'durdurulmuş video kendiliğinden sürmez');
  } finally {
    yayin.yarim = null;
    await c2.close();
  }
});

await adim('uzun akışta geride kalan videonun verisi bırakılır; geri dönünce yeniden yüklenip baştan oynar', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    await p2.goto(baseGercek + '#/oku');
    const oynasin = (i) =>
      p2.waitForFunction((i) => {
        const r = document.querySelectorAll('.reel')[i];
        const v = r.querySelector('video');
        return r.hasAttribute('data-aktif') && !v.paused && v.currentTime > 0.2;
      }, i);
    await oynasin(0);
    for (let i = 1; i <= 4; i++) {
      await p2.locator('.akis').evaluate((a, i) => a.scrollTo({ top: a.clientHeight * i }), i);
      await oynasin(i);
    }
    const kaynakli = () => p2.locator('.reel video').evaluateAll((l) => l.flatMap((v, i) => (v.getAttribute('src') ? [i] : [])));
    assert.deepEqual(await kaynakli(), [2, 3, 4, 5]);
    for (let i = 3; i >= 0; i--) {
      await p2.locator('.akis').evaluate((a, i) => a.scrollTo({ top: a.clientHeight * i }), i);
      await oynasin(i);
    }
    assert.ok((await p2.locator('.reel video').first().evaluate((v) => v.currentTime)) < 3, 'baştan başlar');
    assert.deepEqual(await kaynakli(), [0, 1, 2]);
  } finally {
    await c2.close();
  }
});

await adim('Android\'in geri hareketi açık sayfayı kapatır, ekrandan çıkmaz; sayfa açıkken arkası kapalıdır (inert); sekmenin adı ekrana ve videoya göre', async () => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
  try {
    const p2 = await c2.newPage();
    p2.on('pageerror', (e) => hatalar.push(String(e)));
    // geri hareketi: tarayıcının kendi CloseWatcher'ına kapanma isteği gelir
    await p2.addInitScript(() => {
      const Asil = window.CloseWatcher;
      window.gozculer = [];
      window.CloseWatcher = class extends Asil {
        constructor() {
          super();
          window.gozculer.push(this);
        }
      };
    });
    await p2.goto(base);
    assert.equal(await p2.title(), 'Nur-u Hakikat');
    await p2.locator('.tab--kenz').click();
    await p2.waitForFunction(() => document.title === 'Kenz · Nur-u Hakikat');
    await p2.locator('a.kart[data-video="ihlas"]').click();
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif]')?.dataset.id === 'ihlas');
    const ad = await p2.locator('a.kart[data-video="ihlas"] .kart__ad').textContent();
    assert.equal(await p2.title(), `${ad} · Nur-u Hakikat`);
    const kapali = () => p2.evaluate(() => ({ ekran: document.querySelector('main.views').inert, menu: document.querySelector('.tabbar').inert }));
    assert.deepEqual(await kapali(), { ekran: false, menu: true });
    await p2.locator('.reel[data-aktif] .reel__dugme--menba').click();
    await p2.waitForSelector('.alt-sayfa.acik');
    assert.deepEqual(await kapali(), { ekran: true, menu: true });
    await p2.evaluate(() => window.gozculer.at(-1).requestClose());
    await p2.waitForFunction(() => !document.querySelector('.alt-sayfa'));
    assert.deepEqual(await kapali(), { ekran: false, menu: true });
    assert.equal(await p2.evaluate(() => document.getElementById('app').dataset.sekme), 'oku');
    // odak Menba düğmesine döner
    assert.ok(await p2.evaluate(() => document.activeElement?.classList.contains('reel__dugme--menba')));
    // Güneş'teki sayfada alt menü de kapanır, sonra geri açılır
    await p2.keyboard.press('Escape');
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
    assert.equal(await p2.title(), 'Kenz · Nur-u Hakikat');
    await p2.locator('.tab--gunes').click();
    await p2.waitForFunction(() => document.title === 'Güneş · Nur-u Hakikat');
    await p2.locator('.gunes__levha').click();
    await p2.waitForSelector('.alt-sayfa.acik');
    assert.deepEqual(await kapali(), { ekran: true, menu: true });
    await p2.evaluate(() => window.gozculer.at(-1).requestClose());
    await p2.waitForFunction(() => !document.querySelector('.alt-sayfa'));
    assert.deepEqual(await kapali(), { ekran: false, menu: false });
  } finally {
    await c2.close();
  }
});

await adim('geniş ekranda Kenz: kitap düğmeleri ve kartlar sütunun kenarında kesilmez, alt satıra geçer', async () => {
  for (const [w, h] of [[820, 1180], [1280, 800], [844, 390]]) {
    const c2 = await browser.newContext({ viewport: { width: w, height: h }, serviceWorkers: 'block' });
    try {
      const p2 = await c2.newPage();
      p2.on('pageerror', (e) => hatalar.push(String(e)));
      await p2.goto(baseGercek + '#/kenz');
      await p2.waitForSelector('.fihrist__kitap');
      const d = await p2.evaluate(() => {
        const sutun = document.querySelector('.kutuphane').getBoundingClientRect();
        const tasan = Array.from(document.querySelectorAll('.fihrist__kitap, .bolum__videolar--raf .kart'), (e) => e.getBoundingClientRect()).filter((r) => r.left < sutun.left || r.right > sutun.right);
        const raf = Array.from(document.querySelectorAll('.bolum__videolar--raf')).sort((a, b) => b.children.length - a.children.length)[0];
        const ilk = raf.children[0].getBoundingClientRect();
        return { tasan: tasan.length, satirdaki: Array.from(raf.children).filter((x) => Math.abs(x.getBoundingClientRect().top - ilk.top) < 2).length, hepsi: raf.children.length };
      });
      assert.equal(d.tasan, 0, `${w}x${h}`);
      assert.equal(d.satirdaki, Math.min(4, d.hepsi), `${w}x${h}: ${JSON.stringify(d)}`);
    } finally {
      await c2.close();
    }
  }
});

bolum('parmak', "Parmak hareketleri, iPhone'un oynatma izni");

/** Gerçek dokunuşlar (CDP). firlat: hızlı çekip bırakma, hizlanan: yavaş başlayıp hızlanan parmak; olaylar telefondaki
 *  gibi zaman damgalı ve yanıt beklenmeden gider (tarayıcı bırakınca kaydırmayı sürdürür). Parmağın yeri geçen gerçek
 *  süreye göredir: bilgisayar yavaşlayınca saatler geri kalmaz (kalırsa tarayıcı bazen iki video birden atlar). */
async function parmak(p) {
  const cdp = await p.context().newCDPSession(p);
  const gonder = (type, noktalar, timestamp) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: noktalar, ...(timestamp ? { timestamp } : {}) });
  return {
    gonder,
    /** an: parmağın değdiği saniye (verilmezse şimdi) */
    async dokun(x, y, an) {
      await gonder('touchStart', [{ x, y }], an);
      await p.waitForTimeout(30);
      await gonder('touchEnd', [], an && an + 0.03);
    },
    async cek(x1, y1, x2, y2, { birak = true, adim = 10 } = {}) {
      await gonder('touchStart', [{ x: x1, y: y1 }]);
      for (let i = 1; i <= adim; i++) {
        await gonder('touchMove', [{ x: x1 + ((x2 - x1) * i) / adim, y: y1 + ((y2 - y1) * i) / adim }]);
        await p.waitForTimeout(16);
      }
      if (birak) await gonder('touchEnd', []);
    },
    async firlat(x1, y1, x2, y2, { sure = 90, hizlanan = false } = {}) {
      const bas = Date.now();
      const isler = [gonder('touchStart', [{ x: x1, y: y1 }], bas / 1000)];
      for (let gecen = 0; gecen < sure; ) {
        await p.waitForTimeout(sure / (hizlanan ? 24 : 6));
        const an = Date.now();
        gecen = Math.min(sure, an - bas);
        const yol = hizlanan ? (gecen / sure) ** 2 : gecen / sure;
        isler.push(gonder('touchMove', [{ x: x1 + (x2 - x1) * yol, y: y1 + (y2 - y1) * yol }], an / 1000));
      }
      isler.push(gonder('touchEnd', [], Date.now() / 1000));
      await Promise.all(isler);
    },
  };
}
const ANDROID_CHROME = 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36';
/** Bölümün sayfası: 390 x 664 (telefon tarayıcısı, Android Chrome), çıkış ipucu görülmüş */
const parmakSayfasi = async (secenek = {}, hazirlik) => {
  const c2 = await browser.newContext({ viewport: { width: 390, height: 664 }, isMobile: true, hasTouch: true, serviceWorkers: 'block', userAgent: ANDROID_CHROME, ...secenek });
  const p2 = await c2.newPage();
  p2.on('pageerror', (e) => hatalar.push(String(e)));
  await p2.addInitScript(() => localStorage.setItem('nuruhakikat.oku.kaydirIpucu', '1'));
  if (hazirlik) await p2.addInitScript(hazirlik);
  return { c2, p2, el: await parmak(p2) };
};
const izlenen = (p) =>
  p.evaluate(() => {
    const l = Array.from(document.querySelectorAll('.reel'));
    const r = document.querySelector('.reel[data-aktif]');
    const v = r?.querySelector('video');
    return { sira: l.indexOf(r), saniye: v?.currentTime, sure: v?.duration, durdu: v?.paused, sekme: document.getElementById('app').dataset.sekme };
  });
/** (Oku'nun açılış geçişi bitmiş, kaydırma oturmuş olsun: parmak giden ekrana ya da önceki videoya değmesin) */
const oynasin = (p, sira) =>
  p.waitForFunction((i) => {
    const akis = document.querySelector('.akis');
    const r = document.querySelectorAll('.reel')[i];
    const v = r?.querySelector('video');
    const oturdu = !document.getElementById('app').dataset.gecis && Math.abs(akis.scrollTop - i * akis.clientHeight) < 1;
    return oturdu && r?.hasAttribute('data-aktif') && !v.paused && v.currentTime > 0.2;
  }, sira);

await adim('iPhone kuralıyla (ses izni her video öğesine ayrı, dokunuş sırasında verilir) menüden girince kaydırılan her video kendiliğinden, sesli oynar', async () => {
  const { c2, p2, el } = await parmakSayfasi({}, () => {
    // WebKit: izin, dokunuş sırasında çağrılan play() ya da load() ile o öğeye verilir; izinsiz play() reddedilir
    const { play, load } = HTMLMediaElement.prototype;
    const izinli = new WeakSet();
    let dokunuyor = false;
    addEventListener('click', () => ((dokunuyor = true), setTimeout(() => (dokunuyor = false))), true);
    HTMLMediaElement.prototype.load = function () {
      if (dokunuyor) izinli.add(this);
      return load.call(this);
    };
    HTMLMediaElement.prototype.play = function () {
      if (dokunuyor) izinli.add(this);
      return izinli.has(this) ? play.call(this) : Promise.reject(new DOMException('izin yok', 'NotAllowedError'));
    };
  });
  try {
    await p2.goto(baseGercek);
    await p2.locator('.tab--oku').tap();
    await oynasin(p2, 0);
    for (let i = 1; i <= 4; i++) {
      await el.firlat(200, 520, 205, 260);
      await oynasin(p2, i);
    }
  } finally {
    await c2.close();
  }
});

await adim('menüye ve karta çift dokunmak tek dokunmak gibidir: ekran açılır açılmaz kapanmaz, video duraklamış açılmaz; sonraki dokunuşlar işler', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  try {
    await p2.goto(baseGercek);
    const sekmesi = (s) => p2.waitForFunction((s) => document.getElementById('app').dataset.sekme === s, s);
    const ortasi = (secici) =>
      p2.locator(secici).first().evaluate((e) => {
        e.scrollIntoView({ block: 'center' });
        const k = e.getBoundingClientRect();
        return [k.x + k.width / 2, k.y + k.height / 2];
      });
    // Dokunuşların arası 150 ms: parmağın değdiği an damgada yazılıdır, bu bilgisayar yavaşlasa da değişmez
    const cift = async ([x, y], kez = 2) => {
      const t0 = Date.now() / 1000;
      for (let i = 0; i < kez; i++) {
        await el.dokun(x, y, t0 + i * 0.15);
        await p2.waitForTimeout(120);
      }
      await p2.waitForTimeout(500);
    };
    /** Yavaş telefon: ilk dokunuşun işi 600 ms sürer, ikincisi ondan sonra işlenir */
    const yavaslat = () =>
      p2.evaluate(() => {
        const oyala = () => {
          const bas = performance.now();
          while (performance.now() - bas < 600);
        };
        addEventListener('click', oyala, { once: true });
      });
    for (const ad of ['kenz', 'gunes']) {
      const yer = await ortasi(`.tab--${ad}`);
      await cift(yer, ad === 'kenz' ? 3 : 2);
      assert.equal((await izlenen(p2)).sekme, ad);
      // sonra açık sekmeye dokunmak yine ana ekrana döndürür
      await el.dokun(...yer);
      await sekmesi('ana');
      await p2.waitForTimeout(450);
    }
    await cift(await ortasi('.tab--oku'));
    await oynasin(p2, 0);
    // Oku'da iki ayrı dokunuş: durdurur, sürdürür
    await el.dokun(195, 300);
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video').paused);
    await el.dokun(195, 300);
    await oynasin(p2, 0);
    await el.firlat(60, 330, 330, 335);
    await sekmesi('ana');
    await p2.locator('.tab--kenz').tap();
    await sekmesi('kenz');
    await p2.waitForTimeout(450);
    const kart = await p2.locator('a.kart').first().getAttribute('data-video');
    const kartAcildi = () =>
      p2.waitForFunction((id) => {
        const v = document.querySelector('.reel[data-aktif] video');
        return location.hash === `#/oku/${id}` && !v.paused && v.currentTime > 0.2;
      }, kart);
    await cift(await ortasi('a.kart'));
    await kartAcildi();
    await el.firlat(60, 330, 330, 335);
    await sekmesi('kenz');
    await p2.waitForTimeout(450);
    await yavaslat();
    await cift(await ortasi('a.kart'));
    await kartAcildi();
  } finally {
    await c2.close();
  }
});

await adim('ekranın en altından yukarı kaydırınca video değişir (sarılmaz); çizgi yana sürüklenince sarar, sona çekilince başa dönmez, bırakınca sürer', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  try {
    await p2.goto(baseGercek + '#/oku');
    await oynasin(p2, 0);
    await el.firlat(270, 656, 275, 400);
    await oynasin(p2, 1);
    assert.ok((await p2.locator('.reel video').first().evaluate((v) => v.currentTime)) < 5, 'geçilen video sarılmadı');
    // çizgiye dokunma: ortası
    await el.dokun(195, 656);
    await p2.waitForTimeout(200);
    let d = await izlenen(p2);
    assert.ok(Math.abs(d.saniye / d.sure - 0.5) < 0.05, JSON.stringify(d));
    // sağ kenara sürükleyip tutunca sonda bekler
    await el.cek(150, 656, 388, 654, { birak: false });
    await p2.waitForTimeout(600);
    d = await izlenen(p2);
    assert.ok(d.durdu && d.sure - d.saniye < d.sure * 0.01, `parmak sondayken: ${JSON.stringify(d)}`);
    await el.gonder('touchEnd', []);
    await p2.waitForFunction(() => !document.querySelector('.reel[data-aktif] video').paused);
    assert.equal((await izlenen(p2)).sira, 1);
  } finally {
    await c2.close();
  }
});

await adim('sağa çekip çıktıktan hemen sonraki ilk dokunuş işlenir; dokunup durdurulan video, kartı yeniden açılınca oynar', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  try {
    await p2.goto(base);
    const sekme = await p2.locator('.tab--kenz').boundingBox();
    // (yavaş başlayıp hızlanan parmakta da)
    for (const cekis of [{}, { sure: 200, hizlanan: true }, { sure: 200, hizlanan: true }, { sure: 200, hizlanan: true }]) {
      if ((await izlenen(p2)).sekme === 'kenz') {
        // (hemen ardından gelen dokunuş çift dokunuş sayılırdı)
        await p2.waitForTimeout(450);
        await p2.locator('.tab--kenz').tap();
        await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
      }
      await p2.locator('.tab--oku').tap();
      await oynasin(p2, 0);
      await el.firlat(60, 300, 290, 306, cekis);
      await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
      await p2.waitForTimeout(150);
      await el.dokun(sekme.x + sekme.width / 2, sekme.y + sekme.height / 2);
      await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz', null, { timeout: 3000 });
    }
    const kart = p2.locator('a.kart[data-video="ihlas"]');
    await kart.click();
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video')?.currentTime > 0.3);
    await p2.waitForTimeout(400);
    await el.dokun(120, 300);
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif]').dataset.durum === 'durdu');
    const { saniye } = await izlenen(p2);
    await el.cek(60, 300, 330, 306);
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
    await kart.click();
    await p2.waitForFunction((s) => document.querySelector('.reel[data-aktif] video').currentTime > s + 0.2, saniye);
    assert.equal((await izlenen(p2)).durdu, false);
  } finally {
    await c2.close();
  }
});

await adim('sağa çekip çıkarken alttaki karta erken dokunmak eski videoyu geri getirmez; hiç dokunulmadan izlenen videodan çıkıp menüden dönünce kaldığı yerden sürer', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  try {
    // (ilk dokunuş menüdeki simgeyedir: oynatma izni alınırken izlenen video baştan yüklenmez)
    await p2.goto(base + `#/oku/${I}`);
    await p2.waitForFunction(() => document.querySelector('.reel[data-aktif] video')?.currentTime > 2);
    const once = await izlenen(p2);
    await el.firlat(60, 300, 330, 306);
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
    await p2.waitForTimeout(450);
    await p2.locator('.tab--oku').tap();
    await oynasin(p2, 1);
    assert.ok((await izlenen(p2)).saniye > once.saniye, `${once.saniye} → ${(await izlenen(p2)).saniye}`);
    await el.firlat(60, 300, 330, 306);
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
    await p2.goto(baseGercek + '#/kenz');
    // ekranda görünen ilk iki kart (menünün üstünde kalan yerlerinden)
    const kartlar = await p2.evaluate(() =>
      Array.from(document.querySelectorAll('a.kart'))
        .map((k) => {
          const r = k.getBoundingClientRect();
          const [x, y] = [r.x + r.width / 2, r.y + 40];
          return { id: k.dataset.video, x, y, gorunur: document.elementFromPoint(x, y)?.closest('a.kart') === k };
        })
        .filter((k) => k.gorunur),
    );
    assert.ok(kartlar.length >= 2);
    const [ilk, oburu] = kartlar;
    for (const ara of [40, 110, 180]) {
      await el.dokun(ilk.x, ilk.y);
      await p2.waitForFunction((id) => location.hash === `#/oku/${id}` && document.querySelector('.reel[data-aktif] video').currentTime > 0.2, ilk.id);
      await p2.waitForTimeout(400);
      await el.firlat(60, 330, 350, 334);
      await p2.waitForTimeout(ara);
      await el.dokun(oburu.x, oburu.y);
      await p2.waitForTimeout(900);
      const adres = await p2.evaluate(() => location.hash);
      assert.ok(adres === '#/kenz' || adres === `#/oku/${oburu.id}`, `parmak kalktıktan ${ara} ms sonra: ${adres}`);
      if (adres !== '#/kenz') await p2.goBack();
      await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'kenz');
      await p2.waitForTimeout(450);
    }
    // ekran kayıp giderken alttaki listeyi kaydırmaya başlayan parmak ise listeyi kaydırır
    await el.dokun(ilk.x, ilk.y);
    await p2.waitForFunction((id) => location.hash === `#/oku/${id}` && document.querySelector('.reel[data-aktif] video').currentTime > 0.2, ilk.id);
    await p2.waitForTimeout(400);
    await el.firlat(60, 330, 350, 334);
    await p2.waitForTimeout(40);
    await el.cek(200, 500, 204, 200);
    await p2.waitForFunction(() => document.querySelector('.kenz').scrollTop > 150);
  } finally {
    await c2.close();
  }
});

await adim('Menba iki parmakla büyütülüp kapatılınca (tutamak, perde) ekran küçülür, yukarı kaydırmak yine video değiştirir', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  try {
    await p2.goto(baseGercek + '#/oku');
    const cdp = await c2.newCDPSession(p2);
    for (const [sira, kapat] of [[0, '.alt-sayfa__tutamak'], [1, '.alt-perde']]) {
      await oynasin(p2, sira);
      await p2.locator('.reel[data-aktif] .reel__dugme--menba').tap();
      await p2.waitForSelector('.alt-sayfa.acik');
      await p2.waitForTimeout(500);
      await cdp.send('Emulation.setPageScaleFactor', { pageScaleFactor: 1.7 });
      await p2.waitForFunction(() => visualViewport.scale > 1.6);
      await p2.locator(kapat).evaluate((e) => e.click());
      await p2.waitForFunction(() => visualViewport.scale < 1.01 && !document.querySelector('.alt-sayfa'));
      await p2.waitForTimeout(600);
      await el.firlat(150, 540, 153, 230);
    }
    await oynasin(p2, 2);
  } finally {
    await c2.close();
  }
});

await adim('iki parmakla büyütülmüş Kenz ve Menba tek parmakla her yöne gezdirilir; büyütülmüşken üst şeridi çekmek Menba’yı kapatmaz', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  try {
    /** Ortasından iki parmakla büyütür; gezdir: parmağı ekranda (dx, dy) piksel sürer, görünen yerin değişimini verir */
    const buyut = async (y) => {
      const iki = (d) => [{ x: 195 - d, y, id: 0 }, { x: 195 + d, y, id: 1 }];
      await el.gonder('touchStart', iki(28));
      for (let d = 31; d <= 76; d += 3) {
        await el.gonder('touchMove', iki(d));
        await p2.waitForTimeout(16);
      }
      await el.gonder('touchEnd', []);
      await p2.waitForFunction(() => visualViewport.scale > 1.5);
      await p2.waitForTimeout(300);
    };
    const yer = () => p2.evaluate(() => [visualViewport.offsetLeft, visualViewport.offsetTop, visualViewport.scale]);
    const gezdir = async (x, y, dx, dy) => {
      const [sol, ust, olcek] = await yer();
      await el.cek(x / olcek, y / olcek, (x + dx) / olcek, (y + dy) / olcek);
      await p2.waitForTimeout(500);
      const [sol2, ust2] = await yer();
      return [sol2 - sol, ust2 - ust].map(Math.round);
    };
    /** Yana ve aşağı yukarı: hangi kenarda olursa olsun iki yönden biri ekranı oynatır */
    const gezilir = async (ad, x, y) => {
      const yana = [(await gezdir(x, y, -120, 0))[0], (await gezdir(x, y, 120, 0))[0]];
      const dikey = [(await gezdir(x, y, 0, -120))[1], (await gezdir(x, y, 0, 120))[1]];
      assert.ok(Math.max(...yana) > 20 && Math.min(...yana) < -20, `${ad} yana: ${yana}`);
      return dikey;
    };
    await p2.goto(baseGercek + '#/kenz');
    await p2.waitForSelector('a.kart');
    await buyut(330);
    await gezilir('Kenz', 190, 330);
    // (künyesi olmayan bir video: sayfası ekrana sığar, dikey hareket içeriğini kaydırmaz)
    await p2.goto(baseGercek + `#/oku/${I}`);
    await p2.waitForFunction(() => visualViewport.scale < 1.01);
    await oynasin(p2, 0);
    await p2.locator('.reel[data-aktif] .reel__dugme--menba').tap();
    await p2.waitForSelector('.alt-sayfa.acik');
    await p2.waitForTimeout(500);
    await buyut(330);
    const dikey = await gezilir('Menba', 190, 330);
    assert.ok(Math.max(...dikey) > 20 && Math.min(...dikey) < -20, `Menba dikey: ${dikey}`);
    // üst şerit: görünen yer yukarıdayken oradan aşağı çekmek sayfayı kapatmaz
    for (let i = 0; i < 4; i++) await gezdir(190, 330, 0, 300);
    const serit = await p2.evaluate(() => {
      const k = document.querySelector('.alt-sayfa__tutamak').getBoundingClientRect();
      const v = visualViewport;
      return [(k.x + k.width / 2 - v.offsetLeft) * v.scale, (k.y + k.height / 2 - v.offsetTop) * v.scale];
    });
    await gezdir(...serit, 0, 300);
    assert.equal(await p2.locator('.alt-sayfa.acik').count(), 1);
  } finally {
    await c2.close();
  }
});

await adim('Menba üst şeridin her yerinden, kaydırılmamışken içeriğinden de aşağı çekince kapanır; az çekince yerine döner, kaydırılmışken çekince yalnız kayar', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  try {
    await p2.goto(base + `#/oku/${F}`);
    await oynasin(p2, 0);
    const ac = async () => {
      await p2.locator('.reel[data-aktif] .reel__dugme--menba').tap();
      await p2.waitForFunction(() => {
        const s = document.querySelector('.alt-sayfa.acik');
        return s && getComputedStyle(s).transform === 'none';
      });
      return p2.locator('.alt-sayfa').boundingBox();
    };
    const kapandi = () => p2.waitForFunction(() => !document.querySelector('.alt-sayfa'), null, { timeout: 3000 });
    // [yer, sayfanın solundan, tepesinden]: tutamağın yanı, köşe, resim
    for (const [yer, x, y] of [['tutamağın yanı', 120, 13], ['köşe', 40, 24], ['resim', 195, 200]]) {
      const s = await ac();
      await el.cek(s.x + x, s.y + y, s.x + x + 4, s.y + y + 200);
      await kapandi().catch(() => assert.fail(`${yer}: kapanmadı`));
    }
    const s = await ac();
    await el.cek(s.x + 195, s.y + 200, s.x + 197, s.y + 250, { adim: 30 });
    await p2.waitForTimeout(400);
    assert.equal(await p2.locator('.alt-sayfa.acik').evaluate((e) => getComputedStyle(e).transform), 'none', 'az çekince yerine döner');
    // künye açılınca sayfa ekrana sığmaz, kaydırılır
    await p2.locator('.menba__kunye-ozet').tap();
    const once = await p2.locator('.alt-sayfa__govde').evaluate((g) => ((g.scrollTop = 200), g.scrollTop));
    assert.ok(once > 100, `${once}`);
    await el.cek(s.x + 195, s.y + 250, s.x + 197, s.y + 400);
    await p2.waitForTimeout(400);
    const { kayma, acik } = await p2.evaluate(() => ({ kayma: document.querySelector('.alt-sayfa__govde')?.scrollTop, acik: !!document.querySelector('.alt-sayfa.acik') }));
    assert.ok(acik && kayma < once, `${once} → ${kayma}`);
  } finally {
    await c2.close();
  }
});

await adim('akışın sonu yok: sonuna düşen videoda (Kenz kartından açılınca) kaydırınca sıradaki gelir; ekrandaki video bu sırada kesilmez, geri kaydırınca önceki durur', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  try {
    await p2.goto(baseGercek + '#/oku');
    await oynasin(p2, 0);
    const kimlikler = () => p2.locator('.reel').evaluateAll((l) => l.map((r) => r.dataset.id));
    const once = await kimlikler();
    const sonuncu = once.at(-1);
    await el.firlat(60, 330, 330, 335);
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
    await p2.locator('.tab--kenz').tap();
    await p2.waitForTimeout(450);
    await p2.locator(`a.kart[data-video="${sonuncu}"]`).first().tap();
    await p2.waitForFunction((id) => {
      const v = document.querySelector('.reel[data-aktif] video');
      if (location.hash !== `#/oku/${id}` || v.paused || v.currentTime < 0.2) return false;
      window.kesildi = 0;
      v.addEventListener('pause', () => window.kesildi++);
      v.addEventListener('emptied', () => window.kesildi++);
      return true;
    }, sonuncu);
    // baştakiler sona taşındı: izlenen ortada; sıra aynı döngü, hiçbir video kaybolmaz
    const orta = Math.floor(once.length / 2);
    await oynasin(p2, orta);
    const sonra = await kimlikler();
    const tasinan = once.length - 1 - orta;
    assert.deepEqual(sonra, [...once.slice(tasinan), ...once.slice(0, tasinan)]);
    assert.deepEqual(await p2.locator('.reel').evaluateAll((l) => l.map((r) => Number(r.getAttribute('aria-posinset')))), sonra.map((_, i) => i + 1));
    assert.equal(await p2.evaluate(() => window.kesildi), 0, 'ekrandaki video kesilmedi');
    assert.ok(await p2.locator('.reel').nth(orta + 1).locator('video').getAttribute('poster'), 'sıradakinin kapağı hazır');
    // sıradaki ve ondan sonraki; geri kaydırınca yine o video ve önceki
    for (const i of [orta + 1, orta + 2]) {
      await el.firlat(200, 520, 205, 260);
      await oynasin(p2, i);
      assert.equal(await p2.evaluate(() => location.hash), `#/oku/${sonra[i]}`);
    }
    for (const i of [orta + 1, orta, orta - 1]) {
      await el.firlat(200, 260, 205, 520);
      await oynasin(p2, i);
      assert.equal(await p2.evaluate(() => location.hash), `#/oku/${sonra[i]}`);
    }
  } finally {
    await c2.close();
  }
});

await adim('ekranın boyu kesirli telefonda da (Android: fiziksel boy / 2,625) akışın sonu gelmez, videolar tam yerine oturur', async () => {
  const { c2, p2 } = await parmakSayfasi({ deviceScaleFactor: 2.625 });
  try {
    await p2.goto(baseGercek + '#/oku');
    await p2.addStyleTag({ content: '#app { height: 663.42px !important }' });
    await p2.waitForTimeout(300);
    const kac = await p2.locator('.reel').count();
    const gorulen = [];
    for (let i = 0; i < kac + 4; i++) {
      const once = await p2.evaluate(() => document.querySelector('.reel[data-aktif]').dataset.id);
      gorulen.push(once);
      await p2.keyboard.press('ArrowDown');
      await p2.waitForFunction((x) => document.querySelector('.reel[data-aktif]')?.dataset.id !== x, once, { timeout: 5000 });
      // (kaydırma otursun; sona yaklaşınca liste 250 ms sonra uzar)
      await p2.waitForFunction(() => {
        const [a, r] = [document.querySelector('.akis'), document.querySelector('.reel[data-aktif]')].map((x) => x.getBoundingClientRect().top);
        const oturdu = Math.abs(a - r) < 1;
        window.oturma = oturdu ? (window.oturma ?? performance.now()) : undefined;
        return oturdu && performance.now() - window.oturma > 320;
      });
      await p2.evaluate(() => (window.oturma = undefined));
    }
    assert.equal(new Set(gorulen.slice(0, kac)).size, kac, 'her video bir kez');
    assert.deepEqual(gorulen.slice(kac), gorulen.slice(0, 4), 'sonra baştan');
  } finally {
    await c2.close();
  }
});

await adim('kaydırma sürerken adresle başka videoya geçilince akış iki videonun arasında kalmaz, adres ekrandaki videonundur; Oku yine tek çekişle kapanır', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  try {
    await p2.goto(baseGercek + '#/');
    await p2.locator('.tab--oku').tap();
    await oynasin(p2, 0);
    for (const [ara, i] of [[20, 9], [60, 4], [120, 12]]) {
      const id = await p2.locator('.reel').nth(i).getAttribute('data-id');
      // (yarıya varmadan duran parmak kalkınca akış geri oturur: adres tam o sırada değişir)
      await el.cek(200, 520, 205, 280, { birak: false });
      await p2.waitForTimeout(120);
      await el.gonder('touchEnd', []);
      await p2.evaluate(([id, ara]) => setTimeout(() => (location.hash = `#/oku/${id}`), ara), [id, ara]);
      await p2.waitForTimeout(1300 + ara);
      const d = await p2.evaluate(() => {
        const r = document.querySelector('.reel[data-aktif]');
        return { adres: location.hash === `#/oku/${r.dataset.id}`, kayma: Math.round(r.getBoundingClientRect().top - document.querySelector('.akis').getBoundingClientRect().top) };
      });
      assert.deepEqual(d, { adres: true, kayma: 0 }, `${ara} ms`);
    }
    await el.firlat(60, 330, 330, 335);
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'ana');
    assert.equal(new URL(p2.url()).hash, '#/');
  } finally {
    await c2.close();
  }
});

await adim('iki parmak Oku\'dan çıkarmaz: büyütmeye çalışınca ekran yerinde kalır, çekmeye başlamışken ikinci parmak değerse yerine döner; büyütülmüş sayfayı gezdirmek de çıkarmaz', async () => {
  const { c2, p2, el } = await parmakSayfasi();
  const yeri = () => p2.evaluate(() => ({ sekme: document.getElementById('app').dataset.sekme, sol: Math.round(document.getElementById('view-oku').getBoundingClientRect().left) }));
  const parmaklar = (a, b) => (b ? [{ x: a, y: 330, id: 0 }, { x: b, y: 330, id: 1 }] : [{ x: a, y: 330, id: 0 }]);
  try {
    await p2.goto(baseGercek + '#/oku');
    await oynasin(p2, 0);
    // sağ parmak önce değer, parmaklar açılır (sağdaki sağa gider)
    await el.gonder('touchStart', parmaklar(210));
    await el.gonder('touchStart', parmaklar(210, 180));
    for (let i = 1; i <= 10; i++) {
      await el.gonder('touchMove', parmaklar(210 + i * 15, 180 - i * 15));
      await p2.waitForTimeout(16);
    }
    assert.deepEqual(await yeri(), { sekme: 'oku', sol: 0 });
    await el.gonder('touchEnd', []);
    await p2.waitForTimeout(500);
    assert.deepEqual(await yeri(), { sekme: 'oku', sol: 0 });
    // tek parmakla çekerken ikinci parmak değer
    await el.cek(60, 330, 260, 332, { birak: false });
    assert.ok((await yeri()).sol > 150);
    await el.gonder('touchStart', parmaklar(260, 120));
    await el.gonder('touchMove', parmaklar(330, 60));
    await el.gonder('touchEnd', []);
    await p2.waitForFunction(() => document.getElementById('view-oku').getBoundingClientRect().left === 0);
    await p2.waitForTimeout(400);
    assert.deepEqual(await yeri(), { sekme: 'oku', sol: 0 });
    // Safari'de başka ekranda büyütülüp gelinmiş gibi: tek parmakla sağa gezdirmek çıkarmaz
    const cdp = await c2.newCDPSession(p2);
    await cdp.send('Emulation.setPageScaleFactor', { pageScaleFactor: 2 });
    await p2.waitForFunction(() => visualViewport.scale > 1.9 && document.documentElement.hasAttribute('data-buyumus'));
    await el.cek(60, 330, 330, 332);
    await p2.waitForTimeout(500);
    assert.equal((await yeri()).sekme, 'oku');
  } finally {
    await c2.close();
  }
});

await adim('kaydırma otururken telefon döndürülünce başka videoya atlamaz', async () => {
  const { c2, p2, el } = await parmakSayfasi({ viewport: { width: 390, height: 844 } });
  try {
    await p2.goto(baseGercek + '#/oku');
    await oynasin(p2, 0);
    for (const [i, bekle] of [[1, 200], [2, 350]]) {
      await p2.setViewportSize({ width: 390, height: 844 });
      await p2.waitForTimeout(1100);
      await el.firlat(200, 600, 204, 330);
      await p2.waitForTimeout(bekle);
      await p2.setViewportSize({ width: 844, height: 390 });
      await p2.waitForTimeout(1300);
      assert.equal((await izlenen(p2)).sira, i, `${bekle} ms sonra döndürünce`);
      assert.equal(await p2.locator('.akis').evaluate((a) => Math.round(a.scrollTop / a.clientHeight)), i);
    }
  } finally {
    await c2.close();
  }
});

await adim("Kenz'de büyütülmüş sayfa Oku'ya büyük gelmez; yazısı kenara uzanan videoda uzun ekranda yazı kesilmez", async () => {
  const { c2, p2 } = await parmakSayfasi({ viewport: { width: 360, height: 800 } });
  try {
    await p2.goto(baseGercek + '#/kenz');
    await p2.waitForSelector('a.kart');
    const cdp = await c2.newCDPSession(p2);
    await cdp.send('Emulation.setPageScaleFactor', { pageScaleFactor: 1.4 });
    await p2.waitForFunction(() => visualViewport.scale > 1.3);
    await p2.locator('a.kart[data-video="hususi-dunyamiz"]').evaluate((a) => a.click());
    await p2.waitForFunction(() => document.getElementById('app').dataset.sekme === 'oku' && visualViewport.scale < 1.01);
    // karenin %6,7'sinden başlayan ayet görünür: her yandan kırpılan bundan az
    const kirpilan = (id) =>
      p2.locator(`.reel[data-id="${id}"] video`).evaluate((v) => {
        const r = v.getBoundingClientRect();
        const en = Math.max(r.width, (r.height * 9) / 16);
        return (en - r.width) / 2 / en;
      });
    assert.ok((await kirpilan('hususi-dunyamiz')) < 0.06, `${await kirpilan('hususi-dunyamiz')}`);
    assert.ok((await kirpilan('ihlas')) > 0.09, 'öbür videolar ekranı doldurur');
  } finally {
    await c2.close();
  }
});

simdikiBolum = secilenBolum;
await adim('konsolda hata yok', async () => {
  assert.deepEqual(hatalar, []);
});

console.log(`${gecen} adım geçti`);
await browser.close();
server.close();
