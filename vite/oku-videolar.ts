// Oku akışının video listesi: content/oku/videolar.json derleme anında denetlenir ve "virtual:oku-videolar"
// modülü olarak uygulamaya verilir. Her video için ayrıca paylaşım sayfası (v/<id>/index.html) üretilir:
// "Neşret" ile paylaşılan bağlantı bu sayfadır; mesajlaşma uygulamaları önizlemeyi buradan çizer, sayfa da
// ziyaretçiyi hemen uygulamadaki videoya (#/oku/<id>) yönlendirir.
import { closeSync, existsSync, openSync, readFileSync, readSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Plugin, ViteDevServer } from 'vite';
import { etiketYazisi, kartGorseli, KONULAR, KUCUK_COZUNURLUKLER, KULLIYAT, menbaYazisi, paylasimAdresi, surumYolu, tipografik, type Metinler, type Surum, type Video } from '../src/oku/ortak.ts';

export type { Video };

const SANAL = 'virtual:oku-videolar';
const COZULMUS = '\0' + SANAL;
const METIN_SANAL = 'virtual:oku-metinler';
/** Yayınlanan metin dosyası. Adı her sürümde aynıdır (içerik özeti taşımaz): yeni sürüm yayınlanınca eski dosyalar
    silinir, o sırada açık olan sayfa metinleri yine bulsun. Değiştiğini service worker içeriğinden bilir. */
const METIN_DOSYASI = 'metinler.json';
const METIN_COZULMUS = '\0' + METIN_SANAL;
const KIMLIK = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

export interface Akis {
  /** Sitenin kök adresi, "/" ile biter; paylaşım bağlantıları buna göre kurulur */
  site: string;
  videolar: Video[];
}

function hata(dosya: string, mesaj: string): never {
  throw new Error(`[oku-videolar] ${dosya}: ${mesaj}`);
}

function metin(v: unknown): v is string {
  return typeof v === 'string' && v.trim() !== '';
}

/**
 * MP4 dosyasının süresi (saniye): "moov" kutusundaki "mvhd" başlığından okunur. Hızlı başlatmalı (+faststart)
 * dosyada moov baştadır; değilse dosyanın sonuna kadar bakılır. Bulunamazsa null.
 */
export function mp4Suresi(yol: string): number | null {
  const fd = openSync(yol, 'r');
  try {
    const boyut = statSync(yol).size;
    const oku = (konum: number, uzunluk: number) => {
      const b = Buffer.alloc(uzunluk);
      readSync(fd, b, 0, uzunluk, konum);
      return b;
    };
    // Kutuları [bas, son) aralığında gezer; istenen türdeki ilk kutunun içeriğinin başını ve sonunu verir.
    const bul = (tur: string, bas: number, son: number): [number, number] | null => {
      let k = bas;
      while (k + 8 <= son) {
        const b = oku(k, 16);
        let uzunluk = b.readUInt32BE(0);
        const ad = b.toString('latin1', 4, 8);
        let baslik = 8;
        if (uzunluk === 1) {
          uzunluk = Number(b.readBigUInt64BE(8));
          baslik = 16;
        } else if (uzunluk === 0) uzunluk = son - k;
        if (uzunluk < baslik) return null;
        if (ad === tur) return [k + baslik, k + uzunluk];
        k += uzunluk;
      }
      return null;
    };
    const moov = bul('moov', 0, boyut);
    const mvhd = moov && bul('mvhd', moov[0], moov[1]);
    if (!mvhd) return null;
    const b = oku(mvhd[0], 32);
    const surum = b.readUInt8(0);
    const olcek = surum === 1 ? b.readUInt32BE(20) : b.readUInt32BE(12);
    const sure = surum === 1 ? Number(b.readBigUInt64BE(24)) : b.readUInt32BE(16);
    // Süresi yazılmamış (parçalı, ör. empty_moov) MP4'te süre 0 ya da "bilinmiyor"dur: geçerli sayılmaz.
    const bilinmiyor = sure === 0 || (surum === 0 && sure === 0xffffffff);
    return olcek > 0 && !bilinmiyor ? sure / olcek : null;
  } finally {
    closeSync(fd);
  }
}

export function akisOku(jsonYolu: string, publicDizini: string): Akis {
  let ham: unknown;
  try {
    ham = JSON.parse(readFileSync(jsonYolu, 'utf8'));
  } catch (e) {
    hata(jsonYolu, `okunamadı ya da geçerli JSON değil (${(e as Error).message})`);
  }
  const a = ham as { site?: unknown; videolar?: unknown };
  if (!metin(a.site) || !/^https:\/\/[^\s]+\/$/.test(a.site)) hata(jsonYolu, '"site" https:// ile başlayıp "/" ile biten bir adres olmalı');
  if (!Array.isArray(a.videolar) || !a.videolar.length) hata(jsonYolu, '"videolar" boş olmayan bir liste olmalı');
  const kitaplar: readonly string[] = KULLIYAT;
  const konular: readonly string[] = KONULAR;

  const kimlikler = new Set<string>();
  const videolar = a.videolar.map((x, i): Video => {
    const v = x as Record<string, unknown>;
    const yer = `videolar[${i}]`;
    if (!metin(v.id) || !KIMLIK.test(v.id)) hata(jsonYolu, `${yer}.id küçük harf, rakam ve tireden oluşmalı (ör. "ihlas")`);
    if (kimlikler.has(v.id)) hata(jsonYolu, `"${v.id}" kimliği iki kez kullanılmış`);
    kimlikler.add(v.id);
    if (!metin(v.baslik)) hata(jsonYolu, `${yer}.baslik gerekli (geçtiği yer, ör. "On Yedinci Lem'a'dan")`);
    if (!metin(v.kitap) || !kitaplar.includes(v.kitap)) hata(jsonYolu, `${yer}.kitap Risale-i Nur Külliyatı'ndan biri olmalı: ${KULLIYAT.join(', ')}`);
    if (!metin(v.bolum)) hata(jsonYolu, `${yer}.bolum gerekli (kitaptaki bölüm, ör. "On Yedinci Lem'a")`);
    if (v.kisim !== undefined && !metin(v.kisim)) hata(jsonYolu, `${yer}.kisim metin olmalı (ör. "Altıncı Mesele")`);
    if (v.sayfa !== undefined && !(Number.isInteger(v.sayfa) && (v.sayfa as number) > 0)) hata(jsonYolu, `${yer}.sayfa pozitif bir tam sayı olmalı`);
    const et = v.etiketler;
    if (!Array.isArray(et) || et.length < 1 || et.length > 3) hata(jsonYolu, `${yer}.etiketler konu listesinden bir ile üç konu olmalı (ör. ["İhlas", "Şefkat"])`);
    for (const e of et) {
      if (!metin(e) || !konular.includes(e)) hata(jsonYolu, `${yer}.etiketler: "${String(e)}" konu listesinde yok ("#" olmadan, listedeki gibi yazılmalı). Konular: ${KONULAR.join(' · ')}`);
    }
    if (new Set(et).size !== et.length) hata(jsonYolu, `${yer}.etiketler birbirinden farklı olmalı`);
    for (const alan of ['video', 'kapak', 'onizleme'] as const) {
      const yol = v[alan];
      if (!metin(yol) || yol.startsWith('/') || yol.includes('..')) hata(jsonYolu, `${yer}.${alan} public/ altına göre bir yol olmalı`);
      // (paylaşım sayfasındaki adreslerde ve çevrimdışı önbellekte sorun çıkmasın: yalnız güvenli karakterler)
      if (!/^[a-z0-9][a-z0-9._/-]*$/.test(yol)) hata(jsonYolu, `${yer}.${alan}: "${yol}" yalnız küçük harf, rakam, "-", "_", "." ve "/" içermeli`);
      if (!existsSync(resolve(publicDizini, yol))) hata(jsonYolu, `${yer}.${alan}: public/${yol} bulunamadı`);
    }
    if (v.kunye !== undefined && (!Array.isArray(v.kunye) || !v.kunye.every(metin))) hata(jsonYolu, `${yer}.kunye metinlerden oluşan bir liste olmalı`);
    if (v.yaziKenarda !== undefined && typeof v.yaziKenarda !== 'boolean') hata(jsonYolu, `${yer}.yaziKenarda true ya da false olmalı`);
    const sure = mp4Suresi(resolve(publicDizini, v.video as string));
    if (sure === null) hata(jsonYolu, `${yer}.video: public/${v.video} geçerli bir MP4 değil ya da süresi yazılmamış (ffmpeg -movflags +faststart ile yeniden yazın)`);
    // Küçük çözünürlükler (scripts/cozunurluk.mjs üretir; depoda yoktur): bulunanlar asılla aynı uzunlukta olmalı
    const surumler: Surum[] = [];
    for (const boy of KUCUK_COZUNURLUKLER) {
      const yolS = surumYolu(v.video as string, boy);
      if (!existsSync(resolve(publicDizini, yolS))) continue;
      const s = mp4Suresi(resolve(publicDizini, yolS));
      if (s === null || Math.abs(s - sure) > 1) hata(jsonYolu, `${yer}: public/${yolS} bozuk ya da asıl videoyla aynı uzunlukta değil (node scripts/cozunurluk.mjs ile yeniden üretin)`);
      surumler.push({ boy, video: yolS });
    }
    const kart = kartGorseli(v.video as string);
    return {
      id: v.id,
      baslik: v.baslik.trim(),
      kitap: v.kitap,
      bolum: v.bolum.trim(),
      ...(metin(v.kisim) ? { kisim: v.kisim.trim() } : {}),
      ...(v.sayfa !== undefined ? { sayfa: v.sayfa as number } : {}),
      etiketler: et as string[],
      sure: Math.round(sure * 10) / 10,
      video: v.video as string,
      kapak: v.kapak as string,
      onizleme: v.onizleme as string,
      ...(existsSync(resolve(publicDizini, kart)) ? { kart } : {}),
      ...(surumler.length ? { surumler } : {}),
      ...(Array.isArray(v.kunye) && v.kunye.length ? { kunye: v.kunye as string[] } : {}),
      ...(v.yaziKenarda ? { yaziKenarda: true } : {}),
    };
  });
  return { site: a.site, videolar };
}

/**
 * Videoların okunan metinleri (content/oku/metinler.json: kimlik → [{ t: saniye, metin, arapca? }]): biçimi denetlenir,
 * listede olmayan videonunki atılır (uçtan uca denemeler kısa listeyle derler).
 */
export function metinlerOku(jsonYolu: string, kimlikler: ReadonlySet<string>): Metinler {
  if (!existsSync(jsonYolu)) return {};
  let ham: unknown;
  try {
    ham = JSON.parse(readFileSync(jsonYolu, 'utf8'));
  } catch (e) {
    hata(jsonYolu, `okunamadı ya da geçerli JSON değil (${(e as Error).message})`);
  }
  if (!ham || typeof ham !== 'object' || Array.isArray(ham)) hata(jsonYolu, 'video kimliğinden satır listesine bir nesne olmalı');
  const sonuc: Metinler = {};
  for (const [id, satirlar] of Object.entries(ham as Record<string, unknown>)) {
    if (!Array.isArray(satirlar) || !satirlar.length) hata(jsonYolu, `"${id}" boş olmayan bir satır listesi olmalı`);
    let onceki = 0;
    const liste = satirlar.map((x, i) => {
      const b = x as Record<string, unknown>;
      const yer = `"${id}"[${i}]`;
      if (typeof b.t !== 'number' || !Number.isFinite(b.t) || b.t < 0) hata(jsonYolu, `${yer}.t sıfır ya da pozitif bir saniye olmalı`);
      if (b.t < onceki) hata(jsonYolu, `${yer}.t öncekinden küçük (satırlar zaman sırasıyla olmalı)`);
      onceki = b.t;
      if (!metin(b.metin)) hata(jsonYolu, `${yer}.metin gerekli`);
      if (b.arapca !== undefined && typeof b.arapca !== 'boolean') hata(jsonYolu, `${yer}.arapca true ya da false olmalı`);
      return { t: b.t, metin: b.metin.trim(), ...(b.arapca ? { arapca: true } : {}) };
    });
    if (kimlikler.has(id)) sonuc[id] = liste;
  }
  return sonuc;
}

function kacir(s: string): string {
  return s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
}

/** v/<id>/index.html: bağlantı önizlemesi (Open Graph) ve uygulamadaki videoya yönlendirme. Siteyi daha önce açmış
 *  telefonda uygulama saklanan sürümüyle açılır; o sürüm bu videoyu tanımıyorsa (yeni eklendi) bırakılır, uygulama
 *  güncel hâliyle ağdan gelir ve kendini yeniden kurar. */
export function paylasimSayfasi(site: string, v: Video): string {
  const adres = paylasimAdresi(site, v.id);
  const hedef = `../../#/oku/${v.id}`;
  const aciklama = tipografik(`Nur-u Hakikat'te izleyin. Menba: ${menbaYazisi(v)} · ${etiketYazisi(v.etiketler)}`);
  const baslik = tipografik(v.baslik);
  const m = (ozellik: string, deger: string) => `    <meta property="${ozellik}" content="${kacir(deger)}" />`;
  return `<!doctype html>
<html lang="tr">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>${kacir(baslik)} · Nur-u Hakikat</title>
    <meta name="description" content="${kacir(aciklama)}" />
    <meta name="theme-color" content="#000000" />
    <style>
      /* yönlendirme sürerken Oku'nun zemini: beyaz parlama olmasın */
      html { background: #05070d; color: #fff; font: 500 1.05rem/1.5 system-ui, sans-serif; }
      body { margin: 0; min-height: 100vh; display: grid; place-items: center; padding: 24px; box-sizing: border-box; text-align: center; }
      a { color: inherit; }
    </style>
    <link rel="canonical" href="${kacir(adres)}" />
    <link rel="icon" href="../../icons/favicon.ico" sizes="48x48" />
${[
  m('og:type', 'video.other'),
  m('og:site_name', 'Nur-u Hakikat'),
  m('og:locale', 'tr_TR'),
  m('og:title', baslik),
  m('og:description', aciklama),
  m('og:url', adres),
  m('og:image', site + v.onizleme),
  m('og:image:width', '720'),
  m('og:image:height', '1280'),
  m('og:image:alt', baslik),
  m('og:video', site + v.video),
  m('og:video:secure_url', site + v.video),
  m('og:video:type', 'video/mp4'),
  m('og:video:width', '720'),
  m('og:video:height', '1280'),
].join('\n')}
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="${kacir(baslik)}" />
    <meta name="twitter:image" content="${kacir(site + v.onizleme)}" />
    <noscript><meta http-equiv="refresh" content="0; url=${kacir(hedef)}" /></noscript>
    <script>
      let gidildi = false;
      const git = () => {
        if (!gidildi) location.replace(${JSON.stringify(hedef)});
        gidildi = true;
      };
      // Saklanan sürüm eskiyse (yenisi sırada bekliyorsa ya da bu sayfa dosyaları arasında yoksa) bırak
      const eskiSurumuBirak = async () => {
        const kayit = await navigator.serviceWorker.getRegistration();
        if (!kayit || !kayit.active) return;
        const taniyor = await caches.match(new URL('index.html', location.href), { ignoreSearch: true });
        if (kayit.waiting || !taniyor) await kayit.unregister();
      };
      eskiSurumuBirak().then(git, git);
      setTimeout(git, 1500);
    </script>
  </head>
  <body>
    <p><a href="${kacir(hedef)}">${kacir(baslik)}: Nur-u Hakikat’te izleyin</a></p>
  </body>
</html>
`;
}

/** GitHub Pages'in bulunamayan her adreste verdiği sayfa (404.html): yayından kalkmış bir videonun paylaşılmış
 *  bağlantısı ya da yanlış yazılmış adres. Her derinlikte açılabilir: adresler sitenin kökünden (/A/) başlar. */
export function bulunamadiSayfasi(site: string): string {
  const kok = kacir(new URL(site).pathname);
  return `<!doctype html>
<html lang="tr">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Sayfa bulunamadı · Nur-u Hakikat</title>
    <meta name="theme-color" content="#FBF6F2" />
    <link rel="icon" href="${kok}icons/favicon.ico" sizes="48x48" />
    <style>
      html { background: #f8f0eb; color: #3a2b27; font: 400 1.0625rem/1.5 system-ui, sans-serif; }
      body { margin: 0; min-height: 100vh; min-height: 100dvh; display: grid; place-content: center; justify-items: center; padding: 24px; box-sizing: border-box; text-align: center; }
      img { width: 72px; height: 72px; border-radius: 16px; }
      h1 { margin: 24px 0 8px; font: 700 1.5rem/1.25 Georgia, 'Times New Roman', serif; text-wrap: balance; }
      p { margin: 0; color: #6f5a54; text-wrap: balance; }
      a { margin-top: 24px; padding: 12px 24px; border-radius: 12px; background: #022064; color: #fff; font-weight: 600; text-decoration: none; }
      a:focus-visible { outline: 2px solid #022064; outline-offset: 3px; }
    </style>
  </head>
  <body>
    <img src="${kok}icons/icon-192.png" alt="" />
    <h1>Sayfa bulunamadı</h1>
    <p>Adres yanlış yazılmış ya&nbsp;da sayfa kaldırılmış olabilir.</p>
    <a href="${kok}">Ana ekranı aç</a>
    <script>
      if (location.pathname.indexOf('/v/') >= 0) {
        document.title = 'Video yayında değil · Nur-u Hakikat';
        document.querySelector('h1').textContent = 'Bu video artık yayında değil';
        document.querySelector('p').textContent = 'Diğer videoları Oku’da izleyebilirsiniz.';
        var dugme = document.querySelector('a');
        dugme.textContent = 'Oku’yu aç';
        dugme.href += '#/oku';
      }
    </script>
  </body>
</html>
`;
}

/** Yayını durdurmayan, tamamlanması iyi olan eksikler */
export function eksikler(videolar: readonly Video[], metinler: Metinler): string[] {
  return videolar.flatMap((v) => [
    ...(v.kart ? [] : [`${v.id}: ${kartGorseli(v.video)} yok; Kenz kartı büyük önizleme görselini indirir`]),
    ...(metinler[v.id] ? [] : [`${v.id}: content/oku/metinler.json içinde metni yok; arama onu yalnız konusu, adı ve geçtiği yerle bulur`]),
  ]);
}

export function okuVideolar(dosya = 'content/oku/videolar.json', metinDosyasi = 'content/oku/metinler.json'): Plugin {
  let kok = process.cwd();
  let publicDizini = resolve(kok, 'public');
  let derleme = false;
  // Uçtan uca denemeler kendi listesiyle derler (VIDEOLAR_JSON); öbür durumlarda content/ altındaki liste.
  const yol = () => resolve(kok, process.env.VIDEOLAR_JSON || dosya);
  const metinYolu = () => resolve(kok, metinDosyasi);
  return {
    name: 'oku-videolar',
    configResolved(config) {
      kok = config.root;
      publicDizini = config.publicDir || resolve(kok, 'public');
      derleme = config.command === 'build';
    },
    resolveId(id) {
      return id === SANAL ? COZULMUS : id === METIN_SANAL ? METIN_COZULMUS : undefined;
    },
    load(id) {
      if (id === METIN_COZULMUS) {
        this.addWatchFile(yol());
        this.addWatchFile(metinYolu());
        // (yalnız denetim; dosyanın kendisi ayrı yayınlanır)
        metinlerOku(metinYolu(), new Set(akisOku(yol(), publicDizini).videolar.map((v) => v.id)));
        if (!existsSync(metinYolu())) return "export const adres = 'data:application/json,{}';\n";
        if (derleme) return `export const adres = '${METIN_DOSYASI}';\n`;
        return `export { default as adres } from ${JSON.stringify(`${metinYolu()}?url`)};\n`;
      }
      if (id !== COZULMUS) return undefined;
      this.addWatchFile(yol());
      const akis = akisOku(yol(), publicDizini);
      // Uygulama videoları her açılışta karışık sırayla gösterir. Uçtan uca denemeler sabit sırayla derler
      // (OKU_SABIT_SIRA=1): adımları videoların listedeki sırasına göredir.
      const karistir = process.env.OKU_SABIT_SIRA !== '1';
      // Telefon uygulamasının derlemesi (OKU_SURUMSUZ=1) küçük çözünürlükleri kullanmaz: videolar pakettedir, üç
      // nokta doğrudan hızı açar (yerel-paket.mjs sürümleri paketten de çıkarır)
      const videolar = process.env.OKU_SURUMSUZ === '1' ? akis.videolar.map(({ surumler: _, ...v }) => v) : akis.videolar;
      return [
        `export const site = ${JSON.stringify(akis.site)};`,
        `export const videolar = ${JSON.stringify(videolar)};`,
        `export const karistir = ${karistir};`,
        '',
      ].join('\n');
    },
    generateBundle() {
      const akis = akisOku(yol(), publicDizini);
      for (const v of akis.videolar) {
        this.emitFile({ type: 'asset', fileName: `v/${v.id}/index.html`, source: paylasimSayfasi(akis.site, v) });
      }
      this.emitFile({ type: 'asset', fileName: '404.html', source: bulunamadiSayfasi(akis.site) });
      const metinler = metinlerOku(metinYolu(), new Set(akis.videolar.map((v) => v.id)));
      this.emitFile({ type: 'asset', fileName: METIN_DOSYASI, source: JSON.stringify(metinler) });
      // (GitHub'da çalışmanın sayfasında sarı uyarı olarak görünür)
      for (const eksik of eksikler(akis.videolar, metinler)) {
        if (process.env.GITHUB_ACTIONS) console.log(`::warning::${eksik}`);
        else this.warn(eksik);
      }
    },
    configureServer(server: ViteDevServer) {
      server.watcher.add([yol(), metinYolu()]);
      server.watcher.on('change', (f) => {
        if (resolve(f) !== yol() && resolve(f) !== metinYolu()) return;
        for (const m of [COZULMUS, METIN_COZULMUS]) {
          const modul = server.moduleGraph.getModuleById(m);
          if (modul) server.moduleGraph.invalidateModule(modul);
        }
        server.ws.send({ type: 'full-reload' });
      });
      // Geliştirirken paylaşım sayfaları da açılabilsin
      server.middlewares.use((req, res, next) => {
        const m = req.url?.match(/^\/v\/([a-z0-9-]+)\/?(?:index\.html)?(?:\?.*)?$/);
        if (!m) return next();
        const akis = akisOku(yol(), publicDizini);
        const v = akis.videolar.find((x) => x.id === m[1]);
        if (!v) return next();
        res.setHeader('content-type', 'text/html; charset=utf-8');
        res.end(paylasimSayfasi(akis.site, v));
      });
    },
  };
}
