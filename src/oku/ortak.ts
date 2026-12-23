// Oku akışının veri türleri ve hem uygulamada hem derleme eklentisinde (vite/oku-videolar.ts) kullanılan yardımcılar.

/** Risale-i Nur Külliyatı, RNK Neşriyat kütüphanesindeki sırayla (Büyük Boy Eserler). Kenz'deki kitap sırası,
    Güneş'teki raf ve Menba'daki aynı resim (soldan sağa: Sözler … Muhâkemat) bu sıradadır. */
export const KULLIYAT = [
  'Sözler',
  'Mektubat',
  "Lem'alar",
  'Şuâlar',
  'Mesnevî-i Nûriye',
  "İşârâtü'l-İ'câz",
  'Barla Lâhikası',
  'Kastamonu Lâhikası',
  'Emirdağ Lâhikası',
  'Sikke-i Tasdîk-i Gaybî',
  'Tarihçe-i Hayat',
  'Asâ-yı Mûsâ',
  'İman ve Küfür Muvâzeneleri',
  'Muhâkemat',
] as const;

/** Külliyat'ın ciltleri bu renktedir (kitap açılışındaki kapak; Kenz CSS'te aynı değerdeki var(--cilt) ile). Güneş'in rafı
    kullanıcının görselindeki koyu kırmızı deridir (gunes/ortak.ts GUNES_CILT). */
export const CILT = '#D7787B';

/** Sırt ve kapak adının rengi: bezle uyan ten rengi (CSS'te var(--ten)) */
export const TEN = '#F8E2D4';

export type KulliyatEseri = (typeof KULLIYAT)[number];

/** Kalınlık / sırt boyu: kullanıcının fotoğrafından (RNK deri cilt Külliyat), perspektif düzeltilmiş.
    Göreli kalınlık "tıpatıp" bu oranlardan gelir. */
export const KALINLIK: Record<KulliyatEseri, number> = {
  Sözler: 0.1869,
  Mektubat: 0.131,
  "Lem'alar": 0.115,
  Şuâlar: 0.1582,
  'Mesnevî-i Nûriye': 0.0724,
  "İşârâtü'l-İ'câz": 0.0844,
  'Barla Lâhikası': 0.1003,
  'Kastamonu Lâhikası': 0.0751,
  'Emirdağ Lâhikası': 0.1097,
  'Sikke-i Tasdîk-i Gaybî': 0.0644,
  'Tarihçe-i Hayat': 0.1489,
  'Asâ-yı Mûsâ': 0.0878,
  'İman ve Küfür Muvâzeneleri': 0.0692,
  Muhâkemat: 0.0614,
};

/** Sırt boyu (mm): kalınlık mm = oran x 240 (yalnız gösterim birimi; ekrandaki ölçek CSS'te, iki yığında tek) */
export const SIRT_BOYU_MM = 240;

/** Kitabın kalınlığı (mm). Külliyat dışı bir ad için orta kalınlık. */
export function kalinlikMm(kitap: string): number {
  return ((KALINLIK as Record<string, number | undefined>)[kitap] ?? 0.1) * SIRT_BOYU_MM;
}

/** Sırt yazısı: satırlar ve EB Garamond 600 ölçüleri (harf aralığı .01em; Chromium'da ölçüldü).
    em: en uzun satırın eni; hm: yazının bandın yarı yüksekliğine sığması gereken yarım yüksekliği (em);
    dy: iki satırlı adın optik kaydırması (em). tek: iki satırlı adın tek satırdaki ölçüleri; Güneş hangisinde ad
    daha büyük yazılıyorsa onu seçer (dar bantta iki satır, geniş ve ince bantta tek satır). */
export interface SirtYazisi {
  satirlar: string[];
  em: number;
  hm: number;
  dy?: number;
  tek?: { em: number; hm: number };
}
export const SIRT: Record<KulliyatEseri, SirtYazisi> = {
  Sözler: { satirlar: ['Sözler'], em: 2.517, hm: 0.375 },
  Mektubat: { satirlar: ['Mektubat'], em: 4.103, hm: 0.375 },
  "Lem'alar": { satirlar: ['Lem’alar'], em: 3.539, hm: 0.375 },
  Şuâlar: { satirlar: ['Şuâlar'], em: 2.59, hm: 0.635 },
  'Mesnevî-i Nûriye': { satirlar: ['Mesnevî-i Nûriye'], em: 7.183, hm: 0.645 },
  "İşârâtü'l-İ'câz": { satirlar: ['İşârâtü’l-İ’câz'], em: 5.525, hm: 0.635 },
  'Barla Lâhikası': { satirlar: ['Barla Lâhikası'], em: 5.893, hm: 0.375 },
  // 390'da tek satırda bant enine sığmak için 14,6 px'e küçülür, iki satırda 16,5 px
  'Kastamonu Lâhikası': { satirlar: ['Kastamonu', 'Lâhikası'], em: 4.772, hm: 0.805, dy: -0.015, tek: { em: 8.494, hm: 0.375 } },
  'Emirdağ Lâhikası': { satirlar: ['Emirdağ Lâhikası'], em: 7.259, hm: 0.645 },
  'Sikke-i Tasdîk-i Gaybî': { satirlar: ['Sikke-i Tasdîk-i Gaybî'], em: 9.128, hm: 0.645 },
  'Tarihçe-i Hayat': { satirlar: ['Tarihçe-i Hayat'], em: 6.419, hm: 0.645 },
  'Asâ-yı Mûsâ': { satirlar: ['Asâ-yı Mûsâ'], em: 5.079, hm: 0.645 },
  'İman ve Küfür Muvâzeneleri': { satirlar: ['İman ve Küfür', 'Muvâzeneleri'], em: 6.107, hm: 0.9, dy: 0.07, tek: { em: 11.874, hm: 0.485 } },
  Muhâkemat: { satirlar: ['Muhâkemat'], em: 4.991, hm: 0.375 },
};

/** Satırların em boyu (EB Garamond 600, harf aralığı .01em): kapaktaki yazı boyu için */
export const SATIR_EM: Record<string, number> = {
  Sözler: 2.517,
  Mektubat: 4.103,
  'Lem’alar': 3.539,
  Şuâlar: 2.59,
  'Mesnevî-i Nûriye': 7.183,
  'İşârâtü’l-İ’câz': 5.525,
  'Barla Lâhikası': 5.893,
  'Kastamonu Lâhikası': 8.494,
  'Emirdağ Lâhikası': 7.259,
  'Sikke-i Tasdîk-i Gaybî': 9.128,
  'Tarihçe-i Hayat': 6.419,
  'Asâ-yı Mûsâ': 5.079,
  'İman ve Küfür': 6.107,
  Muvâzeneleri: 5.532,
  'İman ve Küfür Muvâzeneleri': 11.874,
  Muhâkemat: 4.991,
  İşârât: 2.357,
  Mesnevî: 3.418,
  Barla: 2.171,
  Kastamonu: 4.772,
  Lâhikası: 3.487,
  Emirdağ: 3.537,
  Sikke: 2.249,
  Tarihçe: 3.098,
  Muvâzene: 4.158,
};

/** Videoların konuları (kullanıcının listesi; liste sırasıyla). Her video bu listeden bir ile üç konu alır ve ekranda
    başına "#" konarak yazılır. Veride düz kesme işaretiyle ("Kur'an'a iman"), ekranda tipografik() ile. */
export const KONULAR = [
  "Allah'a ve birliğine iman",
  "Resulullah'a iman",
  'Ahirete iman',
  "Kur'an'a iman",
  'Meleklere iman',
  'Kadere iman',
  'İbadet',
  'Hamd ve şükür',
  'İstiğfar ve tövbe',
  'Dua',
  'İhlas',
  'Sünnet-i seniye',
  'Acz ve fakr',
  'Şefkat',
  'Tefekkür mesleği',
  'Musibette sabır',
  'Hastalık',
  'İhtiyarlık',
  'Ölüm',
  'İktisat ve kanaat',
  'Uhuvvet',
  'Gençlik',
  'Tesettür ve aile',
  'Benlik (ene)',
  'İman hizmeti',
  'Nefisle mücadele',
  "Şeytanla mücadele, şeytandan Allah'a sığınma",
  'İnsanın mahiyeti',
  'Namaz',
  'Zikirler',
  'Semavi kitaplara iman',
  'Peygamberlere iman',
  "Allah'ın isimleri ve Allah'ı tanıma",
  'Allah sevgisi, muhabbetullah',
  'Ahiret hayatı, cennet, cehennem',
  'İmanın nurları ve lezzetleri, inkârın karanlık ve elemleri',
  'Tebliğ ve hakka davet',
] as const;

export interface Video {
  id: string;
  /** Geçtiği yer: ör. "On Yedinci Lem'a'dan" */
  baslik: string;
  /** Risale-i Nur'daki kitap (KULLIYAT'tan), ör. "Lem'alar" */
  kitap: string;
  /** Kitaptaki bölüm, ör. "On Yedinci Lem'a" */
  bolum: string;
  /** Bölümün içindeki kısım (isteğe bağlı), ör. "Altıncı Mesele" */
  kisim?: string;
  /** Kitaptaki sayfa (isteğe bağlı) */
  sayfa?: number;
  /** Anlattığı konular: KONULAR'dan bir ile üç konu, "#" olmadan (ör. ["İhlas", "Şefkat"]); ekranda "#İhlas" */
  etiketler: string[];
  /** Süre (saniye); derlemede video dosyasından okunur */
  sure: number;
  /** public/ altına göre yollar */
  video: string;
  kapak: string;
  onizleme: string;
  /** Kenz kartının küçük görseli (396 x 704 WebP; önizlemenin küçüğü): derlemede dosyası bulunursa; yoksa önizleme */
  kart?: string;
  /** Videonun küçük çözünürlükleri (480p, 360p): derlemede public/videolar/<boy>/ altında bulunanlar
      (scripts/cozunurluk.mjs üretir; yoksa yalnız asıl video, 720p) */
  surumler?: Surum[];
  /** Görüntü ve ses künyesi (lisansın gerektirdiği ya da teşekkür edilen kaynaklar) */
  kunye?: string[];
  /** Videonun içindeki yazı karenin yan kenarlarına kadar uzanıyor: uzun ekranda video yanlardan daha az kırpılır */
  yaziKenarda?: boolean;
}

/** Videonun okunan metninden bir satır: saniye ve yazı (content/oku/metinler.json; Kenz'deki arama için) */
export interface Bolut {
  t: number;
  metin: string;
  /** Satır esas olarak Arapça harfli (aramada ve kesitte atlanır) */
  arapca?: boolean;
}

/** Video kimliği → okunan metni */
export type Metinler = Record<string, Bolut[]>;

/** Asıl videonun çözünürlüğü (720 x 1280: 720p) ve üretilen küçük sürümlerinki, büyükten küçüğe */
export const ASIL_COZUNURLUK = 720;
export const KUCUK_COZUNURLUKLER = [480, 360] as const;

export interface Surum {
  boy: (typeof KUCUK_COZUNURLUKLER)[number];
  /** public/ altına göre yol: "videolar/480/ihlas.mp4" */
  video: string;
}

/** Kenz kartının küçük görselinin yolu: "videolar/ihlas.mp4" → "videolar/ihlas-kart.webp" */
export function kartGorseli(video: string): string {
  return video.replace(/\.[^./]+$/, '-kart.webp');
}

/** Küçük sürümün yolu: "videolar/ihlas.mp4", 480 → "videolar/480/ihlas.mp4" */
export function surumYolu(video: string, boy: number): string {
  return video.replace(/([^/]+)$/, `${boy}/$1`);
}

/** İstenen çözünürlükteki videonun yolu; o sürüm yoksa asıl video */
export function surumAdresi(v: Pick<Video, 'video' | 'surumler'>, boy: number): string {
  return v.surumler?.find((s) => s.boy === boy)?.video ?? v.video;
}

/** "Lem'alar, On Yedinci Lem'a, 154. sayfa" (kısım varsa bölümden sonra) */
export function menbaYazisi(v: Pick<Video, 'kitap' | 'bolum' | 'kisim' | 'sayfa'>): string {
  return [v.kitap, v.bolum, v.kisim, v.sayfa ? `${v.sayfa}. sayfa` : undefined].filter(Boolean).join(', ');
}

/** Reels'in altındaki küçük yazı: "On Yedinci Lem’a", "On Birinci Şuâ · Altıncı Mesele" */
export function reelKaynagi(v: Pick<Video, 'bolum' | 'kisim'>): string {
  return tipografik(v.kisim ? `${v.bolum} · ${v.kisim}` : v.bolum);
}

/** ["İhlas", "Hamd ve şükür"] → "#İhlas · #Hamd ve şükür" (konular birkaç kelime olabildiği için aralarında nokta) */
export function etiketYazisi(etiketler: string[]): string {
  return etiketler.map((e) => `#${e}`).join(' · ');
}

/** 134 → "2:14" */
export function sureYazisi(saniye: number): string {
  const s = Math.max(0, Math.round(saniye));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

/** Neşret ile paylaşılan bağlantı: sitenin v/<id>/ sayfası (önizleme + uygulamadaki videoya yönlendirme) */
export function paylasimAdresi(site: string, id: string): string {
  return `${site}v/${id}/`;
}

/** Adreslerde ve kimliklerde kullanılan sade yazım: "İşârâtü'l-İ'câz" → "isaratu-l-i-caz" */
export function kimlikYap(s: string): string {
  return s
    .toLocaleLowerCase('tr')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/ı/g, 'i')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
}

/** Ekranda düz kesme işareti yerine tipografik olanı: "Lem'alar" → "Lem’alar" (veride düz kalır) */
export function tipografik(metin: string): string {
  return metin.replace(/'/g, '’');
}

/** Oku akışının sırası: liste karıştırılır (Fisher–Yates; her sıra eşit olasılıkla), uygulama her açılışta videoları
    başka bir sırayla gösterir. Listenin kendisi değişmez. */
export function karisik<T>(liste: readonly T[], rastgele: () => number = Math.random): T[] {
  const sonuc = [...liste];
  for (let i = sonuc.length - 1; i > 0; i--) {
    const j = Math.min(i, Math.floor(rastgele() * (i + 1)));
    [sonuc[i], sonuc[j]] = [sonuc[j], sonuc[i]];
  }
  return sonuc;
}
