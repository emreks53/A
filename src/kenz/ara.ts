// Kenz'de arama: yazılan soru ya da konu videoların konularında (#), başlığında, geçtiği yerde ve okunan metninde
// aranır. Kelimelerin nasıl karşılaştırıldığı (ekler, Türkçe harfler, günlük sözlerin karşılıkları, yazım hataları)
// kelime.ts'tedir. Her sonuçta videonun metninden soruyla en alakalı kısa kesit verilir (cümle yarım kalabilir);
// eşleşen kelimeler vurgulanır.
import { type Bolut, type Metinler, tipografik, type Video } from '../oku/ortak';
import {
  type Aranan,
  bil,
  coz,
  eslesme,
  gecenAd,
  kelimeler as katlanmis,
  konuKelimesi,
  sorguKelimeleri,
  tamamla,
  yalnizBolumAdi,
  yalnizEserAdi,
  yanSoz,
  yazilanlar,
  yazilislar,
  yazimiDuzelt,
} from './kelime';

export type { Bolut, Metinler };

export interface KesitParcasi {
  metin: string;
  vurgu: boolean;
}

export interface Sonuc {
  video: Video;
  puan: number;
  /** Eşleşen ayrı sorgu kelimesi sayısı */
  eslesen: number;
  /** Metinden kısa kesit (baştaki ve sondaki "…" dahil); metni yoksa null */
  kesit: KesitParcasi[] | null;
  /** Kesitin başladığı saniye */
  saniye: number | null;
}

/** Aranan kelimenin bu kelimelerle en iyi eşleşmesi */
const enIyi = (a: Aranan, kelimeler: string[]) => kelimeler.reduce((m, w) => Math.max(m, eslesme(a, w)), 0);

/** Yazılan söz metinde aynen geçiyorsa (kelime kelime; son kelimesi yarım olabilir) geçtiği ilk ve son kelimenin sırası.
    Boşluk ve tireye bakılmaz: "nazarı rahmet" "nazar-ı rahmetini"dir. */
function sozYeri(metin: Kelime[], soz: string): [number, number] | null {
  const baslar: { harf: number; kelime: number }[] = [];
  let harfler = '';
  metin.forEach((k, kelime) => {
    for (const w of k.sade) {
      baslar.push({ harf: harfler.length, kelime });
      harfler += w;
    }
  });
  // (o harfin bulunduğu kelime: ondan sonra başlayan ilk kelimenin bir öncesi)
  const kacinci = (harf: number) => {
    const sonraki = baslar.findIndex((b) => b.harf > harf);
    return baslar[(sonraki < 0 ? baslar.length : sonraki) - 1];
  };
  for (let yer = harfler.indexOf(soz); yer >= 0; yer = harfler.indexOf(soz, yer + 1)) {
    const bas = kacinci(yer);
    if (bas.harf === yer) return [bas.kelime, kacinci(yer + soz.length - 1).kelime];
  }
  return null;
}

interface Kelime {
  /** ekranda görünen (noktalamasıyla) */
  yazi: string;
  /** katlanmış parçaları (tireli birleşik kelimede her biri: "dârü’l-hikmet" → darul, hikmet) */
  sade: string[];
  bolut: number;
  /** bölütün ilk kelimesi */
  bas: boolean;
}

/** Metinlerin kelimeleri bir kez ayrılır (her tuşta yeniden değil); metin dizisi değişmez */
const metinOnbellek = new WeakMap<Bolut[], Kelime[]>();

function metinKelimeleri(bolutler: Bolut[]): Kelime[] {
  const hazir = metinOnbellek.get(bolutler);
  if (hazir) return hazir;
  const liste: Kelime[] = [];
  bolutler.forEach((b, i) => {
    if (b.arapca) return;
    const parcalar = tipografik(b.metin).split(/\s+/).filter(Boolean);
    parcalar.forEach((yazi, j) => {
      liste.push({ yazi, sade: bil(yazi), bolut: i, bas: j === 0 });
    });
  });
  metinOnbellek.set(bolutler, liste);
  return liste;
}

/** Videonun konularının, başlık ve bölüm adlarının ve eser adının katlanmış kelimeleri (bir kez) */
interface VideoKelimeleri {
  etiket: string[];
  ust: string[];
  kitap: string[];
}
const videoOnbellek = new WeakMap<Video, VideoKelimeleri>();

function videoKelimeleri(v: Video): VideoKelimeleri {
  let k = videoOnbellek.get(v);
  if (!k) {
    k = { etiket: v.etiketler.flatMap(bil), ust: [v.baslik, v.bolum, v.kisim ?? ''].flatMap(bil), kitap: bil(v.kitap) };
    videoOnbellek.set(v, k);
  }
  return k;
}

/** Kesitin kelime sayısı */
const PENCERE = 24;

/** Cümle biter (kapanan tırnak ya da ayraç ardından da) */
const CUMLE_SONU = /[.!?…]["”’»)]*$/;
/** Ardından yeni cümle ya da söz başlar */
const CUMLE_ARASI = /[.!?…:]["”’»)]*$/;

/** En alakalı kısa kesit; yer verilmişse (sözün aynen geçtiği kelime) oradan */
function kesitKur(kelimeler: Kelime[], eslesmeler: Int8Array, bolutler: Bolut[], yer?: number): { kesit: KesitParcasi[]; saniye: number } {
  const sonBas = Math.max(0, kelimeler.length - PENCERE);
  let enIyi = yer === undefined ? 0 : Math.max(0, Math.min(yer - 3, sonBas));
  let enIyiPuan = -1;
  let enIyiFark = Infinity;
  const ayri = new Set<number>();
  // pencere puanı: içindeki ayrı sorgu kelimesi sayısı (önce) ve eşleşme sayısı; eşit puanda ilk eşleşmesi baştan
  // üçüncü kelimeye en yakın olan (kesit eşleşmeyle başlar, öncesinden biraz bağlam kalır)
  for (let bas = 0; yer === undefined && bas <= sonBas; bas++) {
    ayri.clear();
    let toplam = 0;
    let ilk = -1;
    for (let i = bas; i < Math.min(kelimeler.length, bas + PENCERE); i++) {
      const e = eslesmeler[i];
      if (e < 0) continue;
      if (ilk < 0) ilk = i;
      ayri.add(e);
      toplam++;
    }
    const puan = ayri.size * 100 + toplam;
    const fark = ilk < 0 ? Infinity : Math.abs(ilk - bas - 3);
    if (puan > enIyiPuan || (puan === enIyiPuan && fark < enIyiFark)) {
      enIyiPuan = puan;
      enIyiFark = fark;
      enIyi = bas;
    }
  }
  // kesit bir cümle başından başlasın: ilk eşleşmeden önceki en yakın cümle başı pencerenin içindeyse ya da beş
  // kelime gerisindeyse oradan; yoksa (bölütler altyazı satırlarıdır, cümle ortasında da bölünür) en yakın bölüt
  // başından. Pencerenin eşleşmeleri kesitin dışına düşmez (son eşleşme kesitin içinde kalacak kadar geride değilse
  // pencerenin kendi başından).
  const cumleBasi = (k: number) => k === 0 || CUMLE_ARASI.test(kelimeler[k - 1].yazi);
  const ilk = eslesmeler.findIndex((e, i) => i >= enIyi && e >= 0);
  let sonEslesme = -1;
  for (let i = Math.min(kelimeler.length, enIyi + PENCERE) - 1; i >= enIyi && sonEslesme < 0; i--) if (eslesmeler[i] >= 0) sonEslesme = i;
  const ust = ilk >= 0 ? ilk : enIyi;
  const alt = Math.max(0, enIyi - 5, sonEslesme - PENCERE + 1);
  let bas = enIyi;
  for (const uygun of [cumleBasi, (k: number) => kelimeler[k].bas]) {
    let k = ust;
    while (k >= alt && !uygun(k)) k--;
    if (k >= alt) {
      bas = k;
      break;
    }
  }
  const son = Math.min(kelimeler.length, bas + PENCERE);
  const kesit: KesitParcasi[] = [];
  const ekle = (metin: string, vurgu: boolean) => {
    if (!metin) return;
    const onceki = kesit[kesit.length - 1];
    if (onceki && onceki.vurgu === vurgu) onceki.metin += metin;
    else kesit.push({ metin, vurgu });
  };
  // cümle ortasından başlıyorsa başta "…"
  if (!cumleBasi(bas)) ekle('… ', false);
  for (let i = bas; i < son; i++) {
    if (i > bas) ekle(' ', false);
    const { yazi } = kelimeler[i];
    if (eslesmeler[i] < 0) {
      ekle(yazi, false);
      continue;
    }
    // vurgu kelimenin kendisidir; başındaki ve sonundaki noktalama ("hasta,") dışarıda kalır
    const [, on, kelime, art] = /^([^\p{L}\p{N}]*)(.*?)([^\p{L}\p{N}]*)$/su.exec(yazi)!;
    ekle(on, false);
    ekle(kelime, true);
    ekle(art, false);
  }
  // devamı varsa (cümle bitmiyorsa) sonda "…"
  if (son < kelimeler.length && !CUMLE_SONU.test(kelimeler[son - 1].yazi)) ekle('\u00a0…', false);
  return { kesit, saniye: bolutler[kelimeler[bas].bolut].t };
}

/** Videonun sonuçta görünecek kesiti (metni yoksa null) */
const kesitVer = (metin: Kelime[], eslesmeler: Int8Array, bolutler: Bolut[], yer?: number): Pick<Sonuc, 'kesit' | 'saniye'> =>
  metin.length ? kesitKur(metin, eslesmeler, bolutler, yer) : { kesit: null, saniye: null };

/** Sorgunun aranacak kelimeleri. Hiçbir videoda geçmeyen kelime ya yarım yazılmıştır (yazılmakta olan son kelime: "nam",
    "cenn"; sonuçlar üçüncü harfte gelir) ya da tek harfi yanlıştır ("hastalk"): öyleyse ona göre aranır. */
function aranacaklar(sorgu: string, gecer: (a: Aranan) => boolean): Aranan[] {
  const sonKelime = yazilanlar(sorgu).slice(-1)[0];
  const yazilis = yazilislar(sorgu);
  return sorguKelimeleri(sorgu).map((kelime) => {
    const a = coz(kelime, yazilis.get(kelime));
    if (kelime.length < 3 || gecer(a) || konuKelimesi(a)) return a;
    const tam = kelime === sonKelime ? tamamla(kelime, yazilis.get(kelime)) : undefined;
    if (tam && gecer(tam)) return tam;
    const dogrusu = yazimiDuzelt(kelime, yazilis.get(kelime));
    return dogrusu ? coz(dogrusu) : a;
  });
}

/** Videoların bu kadarından çoğunda geçen kelime (hayat, dünya, iman, insan) ayırt etmez */
const YAYGIN = 0.45;

/** Videolarda arar; sonuçlar alakaya göre sıralı */
export function ara(sorgu: string, videolar: readonly Video[], metinler: Metinler): Sonuc[] {
  const liste = videolar.map((video) => ({ video, ...videoKelimeleri(video), metin: metinKelimeleri(metinler[video.id] ?? []) }));
  const yazilan = yazilanlar(sorgu);
  if (yalnizEserAdi(yazilan))
    return liste.map(({ video, metin }) => ({ video, puan: 0, eslesen: 0, ...kesitVer(metin, new Int8Array(metin.length).fill(-1), metinler[video.id]) }));
  const gecer = (a: Aranan) => liste.some((v) => [v.etiket, v.ust, v.kitap].some((k) => enIyi(a, k)) || v.metin.some((k) => enIyi(a, k.sade)));
  const aranan = aranacaklar(sorgu, gecer);
  // en az iki kelimelik söz ("usanç veriyor mu", "Hamd ve şükür"): aynen geçtiği metin ve konu önce gelir. Yalnız durak
  // kelimelerinden oluşan söz ("sana her şey var") en az üç kelimeyse aranır.
  const yazili = katlanmis(sorgu);
  const soz = yazili.length > 1 ? yazili.join('') : '';
  if (!aranan.length && yazili.length < 3) return [];

  const bulunan = liste
    .map((v) => {
      // her metin kelimesinin eşleştiği sorgu kelimesi (yoksa -1)
      const eslesmeler = new Int8Array(v.metin.length).fill(-1);
      const sayi = aranan.map(() => 0);
      const metinde = aranan.map(() => 0);
      v.metin.forEach((k, i) => {
        for (const [q, a] of aranan.entries()) {
          const m = enIyi(a, k.sade);
          if (!m) continue;
          eslesmeler[i] = q;
          sayi[q]++;
          metinde[q] = Math.max(metinde[q], m);
          break;
        }
      });
      // (eser adı hafif: "iman" sorusunda "İman ve Küfür Muvâzeneleri" kitabı öne geçmesin)
      const puanlar = aranan.map(
        (a, q) => enIyi(a, v.etiket) * 5 + enIyi(a, v.ust) * 3 + enIyi(a, v.kitap) + metinde[q] * (1 + 0.5 * Math.min(4, Math.max(0, sayi[q] - 1))),
      );
      const yer = soz ? sozYeri(v.metin, soz) : null;
      if (yer) for (let i = yer[0]; i <= yer[1]; i++) if (eslesmeler[i] < 0) eslesmeler[i] = aranan.length;
      const aynen = !!yer || (soz !== '' && v.video.etiketler.some((e) => katlanmis(e).join('').startsWith(soz)));
      return { ...v, eslesmeler, puanlar, aynen, yer: yer?.[0] };
    })
    .filter((v) => v.aynen || v.puanlar.some((p) => p > 0));

  // Hangi kelimeler sonuç getirir:
  // - Sorudaki bir kelime hiçbir videoda geçmiyorsa ("abdest almak", "umreye gitmek", "rüya tabiri") yanındaki fiil ya
  //   da genel söz tek başına getirmez.
  // - Çok videoda geçen kelime tek başına getirmez, soruda ayırt eden başka kelime varsa ("ölümden sonra hayat").
  //   Videosu olmayan konunun adı da ayırt edendir: "kadere iman" bütün iman videolarını dökmez.
  const kac = aranan.map((_, q) => bulunan.filter((v) => v.puanlar[q] > 0).length);
  const sayilan = aranan.map((_, q) => q).filter((q) => !kac.includes(0) || !yanSoz(aranan[q]));
  const ayirtEden = sayilan.filter((q) => (kac[q] ? kac[q] <= videolar.length * YAYGIN : konuKelimesi(aranan[q])));
  // - Fiil ya da genel söz, yanında ayırt eden başka kelime varken sayılmaz ("yarını düşünmek", "kulluk görevi"); çok
  //   videoda geçen kelimenin yanında da tek başına sayılmaz ("imanı kurtarmak" iman videolarını da getirir).
  const asil = ayirtEden.filter((q) => !yanSoz(aranan[q]));
  const olcu = asil.length ? asil : sayilan;
  const say = (puanlar: number[]) => olcu.filter((q) => puanlar[q] > 0).length;
  const enCok = Math.max(0, ...bulunan.map((v) => say(v.puanlar)));
  if (!enCok && !bulunan.some((v) => v.aynen)) return [];
  // çok kelimeli soruda en iyisinden birden çok kelimesi eksik olan elenir
  const enAz = ayirtEden.length ? Math.max(1, enCok - 1) : enCok;

  // Bölümün ya da kısmın adı yazıldıysa ("yirmi birinci söz", "25. lema", "üçüncü deva") yalnız onun videoları (en uzun
  // uyan ad); yalnız bölüm adı yazıldıysa ve videosu yoksa başka bölümün videosu gösterilmez
  const adi = (v: Video) => Math.max(gecenAd(yazilan, v.bolum), gecenAd(yazilan, v.kisim ?? ''));
  const enUzunAd = Math.max(0, ...bulunan.map((v) => adi(v.video)));
  if (!enUzunAd && yalnizBolumAdi(yazilan)) return [];

  // seyrek geçen kelime ağır basar
  const agirlik = kac.map((n) => (n ? Math.log(1 + videolar.length / n) : 0));
  return bulunan
    .filter((v) => (enUzunAd ? adi(v.video) === enUzunAd : v.aynen || say(v.puanlar) >= enAz))
    .map((v) => ({ ...v, puan: v.puanlar.reduce((t, p, q) => t + p * agirlik[q], 0), eslesen: say(v.puanlar) }))
    .sort((a, b) => Number(b.aynen) - Number(a.aynen) || b.eslesen - a.eslesen || b.puan - a.puan)
    .map(({ video, puan, eslesen, metin, eslesmeler, yer }) => ({ video, puan, eslesen, ...kesitVer(metin, eslesmeler, metinler[video.id], yer) }));
}
