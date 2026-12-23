// Videoların küçük çözünürlükleri: public/videolar/<ad>.mp4 (asıl, 720 x 1280) → public/videolar/480/<ad>.mp4
// (480 x 854) ve public/videolar/360/<ad>.mp4 (360 x 640). Oku'daki üç noktanın "Çözünürlük" seçenekleri bunlardır
// (derlemede bulunanlar: vite/oku-videolar.ts). 1080p ve üstü yoktur: asıllar 720p'dir, site de GitHub Pages'in 1 GB
// sınırına sığmalıdır.
// Dosyalar depoya konmaz (.gitignore): sitenin derlemesinde (GitHub Actions, pages.yml) üretilir. Kodlananlar
// yalnız kaynak videonun içeriğine göre adlandırılan bir önbellekte (.cozunurluk-onbellek; Actions'ta actions/cache)
// tutulur: değişmeyen video, adı değişse de, yeniden kodlanmaz. Hiçbir videonun kullanmadığı kayıtlar önbellekten
// çıkar (yalnız hepsi işlenince). GitHub bir hafta kullanılmayan önbelleği siler: o zaman değişmeyen videoların
// sürümleri yayındaki siteden geri alınır (--siteden). Hangi dosyanın hangi videodan kodlandığı sitedeki
// videolar/surumler.json'da yazar; dosya özetiyle doğrulanır, alınamayan yeniden kodlanır.
// Kullanım: node scripts/cozunurluk.mjs [--yalniz ad1,ad2]   (ffmpeg gerekir)
//           node scripts/cozunurluk.mjs --siteden [adres]    (önbellekte olmayanları yayındaki siteden alır)
//           node scripts/cozunurluk.mjs --denetle            (kodlanması gereken sürüm sayısını yazar; ffmpeg gerekmez)
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { copyFileSync, createReadStream, createWriteStream, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { basename, join, resolve } from 'node:path';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';

/** boy: kısa kenar (dikey videoda en); crf ve tavan: görüntü kalitesi ve bit hızı sınırı; ses: AAC bit hızı */
export const SURUMLER = [
  { boy: 480, crf: 25, tavan: 900, ses: '96k' },
  { boy: 360, crf: 27, tavan: 550, ses: '64k' },
];

const kaynakDizini = resolve('public/videolar');
const onbellek = resolve('.cozunurluk-onbellek');
/** Siteyle yayınlanır: { "<ayar>/<kaynak videonun özeti>": ["480/ihlas.mp4", "<dosyanın özeti>"] } */
const listeYolu = join(kaynakDizini, 'surumler.json');

const yalnizIndex = process.argv.indexOf('--yalniz');
const yalniz = yalnizIndex > 0 ? new Set(process.argv[yalnizIndex + 1].split(',').filter(Boolean)) : null;
const denetle = process.argv.includes('--denetle');
const siteden = process.argv.indexOf('--siteden');

/** Dosyanın içeriğinin SHA-256 özetinin ilk 16 hanesi */
async function ozet(yol) {
  const h = createHash('sha256');
  for await (const parca of createReadStream(yol)) h.update(parca);
  return h.digest('hex').slice(0, 16);
}

function kodla(kaynak, hedef, { boy, crf, tavan, ses }) {
  // kısa kenar boy olur (yatay videoda yükseklik, dikeyde en); öteki kenar oranla, çift sayıya
  const olcek = `scale='if(gt(iw,ih),-2,${boy})':'if(gt(iw,ih),${boy},-2)':flags=lanczos`;
  const r = spawnSync(
    'ffmpeg',
    [
      '-nostdin', '-y', '-loglevel', 'error', '-i', kaynak,
      '-map', '0:v:0', '-map', '0:a:0?', '-map_metadata', '-1',
      '-vf', olcek, '-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'main', '-pix_fmt', 'yuv420p',
      '-crf', String(crf), '-maxrate', `${tavan}k`, '-bufsize', `${tavan * 2}k`,
      '-c:a', 'aac', '-b:a', ses, '-ac', '2',
      '-movflags', '+faststart', hedef,
    ],
    { stdio: 'inherit' },
  );
  if (r.error) throw new Error(`ffmpeg çalıştırılamadı (${r.error.message}); kurulu olmalı`);
  if (r.status !== 0) throw new Error(`ffmpeg ${basename(kaynak)} → ${boy}p başarısız (çıkış ${r.status})`);
}

const videolar = readdirSync(kaynakDizini)
  .filter((f) => f.endsWith('.mp4') && statSync(join(kaynakDizini, f)).isFile())
  .filter((f) => !yalniz || yalniz.has(f.slice(0, -4)))
  .sort();
if (yalniz && videolar.length !== yalniz.size) {
  const bulunan = new Set(videolar.map((f) => f.slice(0, -4)));
  throw new Error(`public/videolar'da bulunamadı: ${[...yalniz].filter((a) => !bulunan.has(a)).join(', ')}`);
}

/** Önbellekte her sürümün kendi dizini, kodlama ayarlarıyla adlanır: ayar değişince eski kayıtlar kullanılmaz */
const ayarAdi = (s) => `${s.boy}-crf${s.crf}-${s.tavan}k-${s.ses}`;
const ayarDizini = (s) => join(onbellek, ayarAdi(s));

// Önbellekte olmayanları yayındaki siteden al. Alınamazsa hata sayılmaz: kodlanır.
if (siteden > 0) {
  const site = process.argv[siteden + 1] ?? JSON.parse(readFileSync('content/oku/videolar.json', 'utf8')).site;
  const eksikler = [];
  for (const dosya of videolar) {
    const anahtar = await ozet(join(kaynakDizini, dosya));
    for (const s of SURUMLER) if (!existsSync(join(ayarDizini(s), `${anahtar}.mp4`))) eksikler.push({ s, anahtar });
  }
  const iste = async (yol) => {
    const y = await fetch(new URL(`videolar/${yol}`, site), { signal: AbortSignal.timeout(120_000) });
    if (!y.ok) throw new Error(`${yol}: HTTP ${y.status}`);
    return y;
  };
  let alinan = 0;
  try {
    const liste = eksikler.length ? await (await iste('surumler.json')).json() : {};
    const birini = async () => {
      for (let e = eksikler.shift(); e; e = eksikler.shift()) {
        const [yol, beklenen] = liste[`${ayarAdi(e.s)}/${e.anahtar}`] ?? [];
        if (!yol) continue;
        const kayit = join(ayarDizini(e.s), `${e.anahtar}.mp4`);
        const gecici = `${kayit}.iniyor.mp4`;
        mkdirSync(ayarDizini(e.s), { recursive: true });
        try {
          await pipeline(Readable.fromWeb((await iste(yol)).body), createWriteStream(gecici));
          if ((await ozet(gecici)) !== beklenen) throw new Error(`${yol}: içeriği listedekiyle aynı değil`);
          renameSync(gecici, kayit);
          alinan++;
        } catch (hata) {
          rmSync(gecici, { force: true });
          console.log(`alınamadı, kodlanacak: ${hata.message}`);
        }
      }
    };
    await Promise.all(Array.from({ length: 6 }, birini));
  } catch (hata) {
    console.log(`sitedeki liste okunamadı, kodlanacak: ${hata.message}`);
  }
  console.log(`${alinan} sürüm yayındaki siteden alındı`);
  process.exit(0);
}

// Yalnız denetim: kaç sürüm kodlanacak (Actions'ta ffmpeg yalnız gerekirse kurulur)
if (denetle) {
  let eksik = 0;
  for (const dosya of videolar) {
    const anahtar = await ozet(join(kaynakDizini, dosya));
    for (const s of SURUMLER) if (!existsSync(join(ayarDizini(s), `${anahtar}.mp4`))) eksik++;
  }
  console.log(eksik);
  process.exit(0);
}

if (existsSync(onbellek)) {
  const gecerli = new Set(SURUMLER.map((s) => basename(ayarDizini(s))));
  for (const f of readdirSync(onbellek)) if (!gecerli.has(f)) rmSync(join(onbellek, f), { recursive: true, force: true });
}

let kodlanan = 0;
const bas = Date.now();
/** Bu çalışmada kullanılan önbellek kayıtları (her sürüm dizininde) */
const kullanilan = new Set();
const liste = {};
for (const dosya of videolar) {
  const kaynak = join(kaynakDizini, dosya);
  const anahtar = await ozet(kaynak);
  for (const s of SURUMLER) {
    const kayit = join(ayarDizini(s), `${anahtar}.mp4`);
    kullanilan.add(kayit);
    if (!existsSync(kayit)) {
      mkdirSync(ayarDizini(s), { recursive: true });
      const gecici = `${kayit}.yaziliyor.mp4`;
      process.stdout.write(`${dosya} → ${s.boy}p… `);
      const t = Date.now();
      kodla(kaynak, gecici, s);
      renameSync(gecici, kayit);
      kodlanan++;
      console.log(`${((Date.now() - t) / 1000).toFixed(1)} sn, ${(statSync(kayit).size / 1e6).toFixed(1)} MB`);
    }
    const hedefDizin = join(kaynakDizini, String(s.boy));
    mkdirSync(hedefDizin, { recursive: true });
    copyFileSync(kayit, join(hedefDizin, dosya));
    liste[`${ayarAdi(s)}/${anahtar}`] = [`${s.boy}/${dosya}`, await ozet(kayit)];
  }
}

// Yalnız hepsi işlenince: asıl videosu kalmamış küçük sürümler ve hiçbir videonun kullanmadığı önbellek kayıtları
// (silinen, değişen ya da yeniden adlandırılan videonunkiler; yarım kalmış kodlamalar) kaldırılır
if (!yalniz) {
  writeFileSync(listeYolu, `${JSON.stringify(liste, null, 1)}\n`);
  const adlar = new Set(videolar);
  for (const s of SURUMLER) {
    const dizin = join(kaynakDizini, String(s.boy));
    for (const f of existsSync(dizin) ? readdirSync(dizin) : []) if (!adlar.has(f)) rmSync(join(dizin, f));
    const ayar = ayarDizini(s);
    for (const f of existsSync(ayar) ? readdirSync(ayar) : []) if (!kullanilan.has(join(ayar, f))) rmSync(join(ayar, f), { recursive: true, force: true });
  }
}

const toplam = SURUMLER.map((s) => {
  const dizin = join(kaynakDizini, String(s.boy));
  const bayt = existsSync(dizin) ? readdirSync(dizin).reduce((t, f) => t + statSync(join(dizin, f)).size, 0) : 0;
  return `${s.boy}p ${(bayt / 1e6).toFixed(0)} MB`;
});
console.log(`${videolar.length} video, ${kodlanan} yeni kodlama (${((Date.now() - bas) / 1000).toFixed(0)} sn); ${toplam.join(', ')}`);
