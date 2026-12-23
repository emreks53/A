// Kenz'de arama: yazılan soru ya da konu videoların konularında (#), başlığında, geçtiği yerde ve okunan metninde
// aranır. Türkçe harfler katlanır (ş/s, ı/i, â/a … "sukur" da "şükür"ü bulur), kesme işareti yok sayılır; ekler için
// kelime başı eşleşir ("namaz" → "namazın", "namazı" → "namaz"), düşen ünlü ("şükür" → "şükrün") ve sondaki
// yumuşama ("kalp" → "kalbi") da tanınır. Her sonuçta videonun metninden soruyla en alakalı kısa kesit verilir
// (cümle yarım kalabilir); eşleşen kelimeler vurgulanır.
import { type Bolut, type Metinler, tipografik, type Video } from '../oku/ortak';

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

/** Küçük harf, Türkçe harfler ve şapkalar katlanmış, kesme işaretsiz: "Kur’an’ın Şükrü" → "kuranin sukru" */
export function sadelestir(s: string): string {
  return s
    .toLocaleLowerCase('tr')
    .replace(/ı/g, 'i')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/['’‘`ʼ]/g, '');
}

/** Sorguda anlamı aramaya katkı vermeyen kelimeler (katlanmış) */
const DURAK = new Set(
  (
    've ile bir bu su o de da ki mi mu ne neden nicin nasil nedir niye icin gibi en cok daha her hangi kim kimin var yok ' +
    'olan olur olmak olarak ise ya yani ama fakat veya hem ben sen biz siz onlar bana beni benim bizim nelerdir midir mudur ' +
    'hakkinda konusu konu dair uzerine nerede nereden nicin acaba'
  )
    .split(' ')
    .map(sadelestir),
);

const KELIME = /[\p{L}\p{N}]+/gu;

/** Sorgunun aranacak kelimeleri (katlanmış, tekrarsız, en az iki harf, durak kelimeleri dışında; "ne zaman"daki
    "zaman" aranır) */
export function sorguKelimeleri(sorgu: string): string[] {
  const hepsi = sadelestir(sorgu).match(KELIME) ?? [];
  return [...new Set(hepsi.filter((k) => k.length >= 2 && !DURAK.has(k)))].slice(0, 12);
}

/** Ek alınca ünlüsü düşen ya da ünsüzü ikizleşen kelimeler (katlanmış): şükür → şükrü, ömür → ömrü, sır → sırrı */
const DUSEN = new Map(
  (
    'agiz:agz akil:akl alin:aln beyin:beyn boyun:boyn burun:burn gonul:gonl gogus:gogs ogul:ogl omur:omr sehir:sehr ' +
    'sukur:sukr sabir:sabr kabir:kabr fikir:fikr zikir:zikr emir:emr ilim:ilm isim:ism hukum:hukm kahir:kahr nehir:nehr ' +
    'resim:resm kisim:kism cisim:cism vakit:vakt nefis:nefs asir:asr sekil:sekl nakis:naks keyif:keyf zulum:zulm ' +
    'kadir:kadr nesil:nesl fasil:fasl rizik:rizk kayip:kayb nakil:nakl ecir:ecr medih:medh fetih:feth metin:metn ' +
    'bahis:bahs devir:devr seyir:seyr husun:husn ahit:ahd sir:sirr hak:hakk his:hiss zan:zann hac:hacc hat:hatt ' +
    'sef:seff had:hadd ret:redd zit:zidd'
  )
    .split(' ')
    .map((x) => x.split(':') as [string, string]),
);

/** Sık ekler (katlanmış): aranan kelime ekli yazılınca eki atılmış gövdesi de aranır ("namazin" → "namaz",
    "hikmeti" → "hikmet"; "pencere" → "pençe" olmaz: "re" ek değil) */
const EKLER = new Set(
  (
    'i u e a in un nin nun ni nu na ne yi yu ye ya de da te ta den dan ten tan nde nda nden ndan le la yle yla ' +
    'ler lar leri lari im um imiz umuz iniz unuz miz muz si su sini sunu ki dir dur tir tur lik luk ce ca'
  ).split(' '),
);

/** Sondaki p/t/k ünlüyle başlayan ek alınca b/d/g olur (kitap → kitabı, umut → umudu, git → gidiyor; ç/c katlanmış) */
const YUMUSAMA: Record<string, string> = { p: 'b', t: 'd', k: 'g' };

/** Üç harfli fiil kökünün ardından gelebilen ekler (katlanmış; kökün kendisi de). Ünsüzle biten kök: bil → bilir,
    biliyor, bilmiyor, bildi, bilen, bilgi, bilinir, bilip, bilse, bilsin, bilmez, bilebilir, bilemez, bilemiyor,
    bilelim …; ünlüyle biten: oku → okur, okuyor, okumuyor, okudu, okunur, okuma, okusun … Kısa kök her kelimenin
    başında aranmaz: "bilmek" "billah"ı, "sevmek" "sevap"ı, "aramak" "arasında"yı, "kalmak" "kaleme"yi bulmaz. */
const FIIL_EKI_UNSUZ =
  /^(?:$|[iu]yor|m[iu]yor|[iuea]r|m[ea]|m[iu]s|[dt][iu]|ece|aca|[ea]n|[iu][snlp]|g[iu]|s[ea]|s[iu]n(?:$|l|[iu]z)|[iu]c[iu]|[ea]bil|[ea]m[ea][zdmy]|[ea]m[iu]yor|[ea]l[iu]m)/;
const FIIL_EKI_UNLU = /^(?:$|r|yor|m[iu]yor|y[eaiu]|n[iu]|d[iu]|m[ea]|m[iu]s|s[ea]|s[iu]n(?:$|l|[iu]z))/;
/** Sonu ünlüyle başlayan ekte yumuşayan üç harfli fiiller (git → gidiyor, tat → tadar); başkaları yumuşamaz:
    "sapmak" "sabır"ı, "katmak" "kadar"ı bulmaz */
const YUMUSAYAN_FIIL = new Set(['git', 'tat', 'gut']);

interface Govde {
  /** başı bunlardan biriyle başlayan kelime ekli biçimdir */
  onek: string[];
  /** mastarın üç harfli fiil kökü: ardından fiil eki gelmeli */
  fiil: string | null;
}

/** Sorgu kelimesinin eklerle değişmiş biçimlerinin kökleri: "sukur" → sukr, "kalp" → kalb, "tanimak" → tani,
    "namazin" → namaz; "bilmek" → fiil kökü bil */
function govdeler(q: string): Govde {
  const g: Govde = { onek: [], fiil: null };
  const d = DUSEN.get(q);
  if (d) g.onek.push(d);
  // mastar: fiil kökü ("tanımak" → "tanı": tanıttırır, tanıyor); üç harfliyse yalnız fiil ekiyle
  if (/m[ae]k$/.test(q) && q.length >= 6) {
    const kok = q.slice(0, -3);
    if (kok.length >= 4) g.onek.push(kok);
    else g.fiil = kok;
  }
  // aranan ekli yazıldı: eki atılmış gövde (en az dört harf), metindeki başka ekli biçimleri de bulur
  for (const ek of EKLER) if (q.endsWith(ek) && q.length - ek.length >= 4) g.onek.push(q.slice(0, -ek.length));
  // yumuşama: kitap → kitabı, umut → umudu, renk → rengi
  const yumusak = YUMUSAMA[q[q.length - 1]];
  if (q.length >= 4 && yumusak) g.onek.push(q.slice(0, -1) + yumusak);
  return g;
}

/** Metin kelimesi üç harfli fiil kökünün bir biçimi mi (git → gitti, gidiyor) */
function fiilBicimi(kok: string, w: string): boolean {
  const ek = w.slice(kok.length);
  if (w.startsWith(kok)) return (/[aeiou]$/.test(kok) ? FIIL_EKI_UNLU : FIIL_EKI_UNSUZ).test(ek);
  if (!YUMUSAYAN_FIIL.has(kok)) return false;
  return w.startsWith(kok.slice(0, -1) + YUMUSAMA[kok[kok.length - 1]]) && /^[aeiou]/.test(ek) && FIIL_EKI_UNSUZ.test(ek);
}

/** Bir sorgu kelimesinin bir metin kelimesiyle eşleşmesi: 3 aynı, 2 ekli biçim, 0 eşleşmez */
function eslesme(q: string, gq: Govde, w: string): number {
  if (w === q) return 3;
  if (q.length >= 3 && w.startsWith(q)) return 2;
  for (const g of gq.onek) if (w.startsWith(g)) return 2;
  if (gq.fiil && fiilBicimi(gq.fiil, w)) return 2;
  return 0;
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
      const sade = sadelestir(yazi).match(KELIME) ?? [];
      liste.push({ yazi, sade, bolut: i, bas: j === 0 });
    });
  });
  metinOnbellek.set(bolutler, liste);
  return liste;
}

/** Videonun konularının ve başlık, eser, bölüm, kısım adlarının katlanmış kelimeleri (bir kez) */
const videoOnbellek = new WeakMap<Video, { etiket: string[]; ust: string[] }>();

function videoKelimeleri(v: Video): { etiket: string[]; ust: string[] } {
  let k = videoOnbellek.get(v);
  if (!k) {
    k = {
      etiket: v.etiketler.flatMap((e) => sadelestir(e).match(KELIME) ?? []),
      ust: [v.baslik, v.kitap, v.bolum, v.kisim ?? ''].flatMap((e) => sadelestir(e).match(KELIME) ?? []),
    };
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

function kesitKur(kelimeler: Kelime[], eslesmeler: Int8Array, bolutler: Bolut[]): { kesit: KesitParcasi[]; saniye: number } {
  let enIyi = 0;
  let enIyiPuan = -1;
  let enIyiFark = Infinity;
  const ayri = new Set<number>();
  // pencere puanı: içindeki ayrı sorgu kelimesi sayısı (önce) ve eşleşme sayısı; eşit puanda ilk eşleşmesi baştan
  // üçüncü kelimeye en yakın olan (kesit eşleşmeyle başlar, öncesinden biraz bağlam kalır)
  for (let bas = 0; bas < Math.max(1, kelimeler.length - PENCERE + 1); bas++) {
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
  if (son < kelimeler.length && !CUMLE_SONU.test(kelimeler[son - 1].yazi)) ekle(' …', false);
  return { kesit, saniye: bolutler[kelimeler[bas].bolut].t };
}

/** Videolarda arar; sonuçlar alakaya göre sıralı. Boş ya da yalnız durak kelimeli sorguda boş liste. */
export function ara(sorgu: string, videolar: readonly Video[], metinler: Metinler): Sonuc[] {
  const sorgular = sorguKelimeleri(sorgu);
  if (!sorgular.length) return [];
  const gov = sorgular.map(govdeler);
  const enIyiEslesme = (q: number, kelimeler: string[]) => kelimeler.reduce((m, w) => Math.max(m, eslesme(sorgular[q], gov[q], w)), 0);

  const sonuclar: Sonuc[] = [];
  for (const v of videolar) {
    const { etiket, ust } = videoKelimeleri(v);
    const bolutler = metinler[v.id] ?? [];
    const kelimeler = metinKelimeleri(bolutler);
    // her metin kelimesinin eşleştiği sorgu kelimesi (yoksa -1)
    const eslesmeler = new Int8Array(kelimeler.length).fill(-1);
    const metinSayisi = sorgular.map(() => 0);
    const metinEn = sorgular.map(() => 0);
    kelimeler.forEach((k, i) => {
      for (let q = 0; q < sorgular.length; q++) {
        const m = k.sade.reduce((en, w) => Math.max(en, eslesme(sorgular[q], gov[q], w)), 0);
        if (!m) continue;
        eslesmeler[i] = q;
        metinSayisi[q]++;
        metinEn[q] = Math.max(metinEn[q], m);
        break;
      }
    });
    let puan = 0;
    let eslesen = 0;
    for (let q = 0; q < sorgular.length; q++) {
      const p = enIyiEslesme(q, etiket) * 5 + enIyiEslesme(q, ust) * 3 + metinEn[q] * (1 + 0.5 * Math.min(4, Math.max(0, metinSayisi[q] - 1)));
      if (p > 0) eslesen++;
      puan += p;
    }
    if (!eslesen) continue;
    let kesit: KesitParcasi[] | null = null;
    let saniye: number | null = null;
    if (kelimeler.length) ({ kesit, saniye } = kesitKur(kelimeler, eslesmeler, bolutler));
    sonuclar.push({ video: v, puan, eslesen, kesit, saniye });
  }
  // en çok sorgu kelimesini karşılayanlar önce; çok kelimeli soruda en iyisinden birden çok kelimesi eksik olan elenir
  const enCok = Math.max(0, ...sonuclar.map((s) => s.eslesen));
  return sonuclar.filter((s) => s.eslesen >= Math.max(1, enCok - 1)).sort((a, b) => b.eslesen - a.eslesen || b.puan - a.puan);
}
