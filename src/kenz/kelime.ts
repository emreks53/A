// Kenz aramasının kelime bilgisi: sorudaki kelime ile videolardaki kelime ne zaman aynı sayılır.
// - Türkçe harfler katlanır (ş/s, ı/i, â/a … "sukur" da "şükür"ü bulur), kesme işareti yok sayılır.
// - Ekler iki yönde de tanınır: metinde ekli geçen ("namaz" → "namazın"), soruda ekli yazılan ("hastalığın" →
//   "hastalık", "korkuyorum" → "korku"), düşen ünlü ("şükür" → "şükrün"), yumuşama ("kalp" → "kalbi").
// - Günlük sözler Risale-i Nur'daki karşılıklarıyla da aranır ("mutluluk" → saadet, sürur).
// - Tek harflik yazım hatası, bilinen konu kelimelerinden birine düzeltilir ("hastalk" → "hastalık").
// (Aramanın kendisi ara.ts'te.)
import { KONULAR } from '../oku/ortak';

const KELIME = /[\p{L}\p{N}]+/gu;

/** Küçük harf, Türkçe harfler ve şapkalar katlanmış, kesme işaretsiz: "Kur’an’ın Şükrü" → "kuranin sukru" */
export function sadelestir(s: string): string {
  return s
    .toLocaleLowerCase('tr')
    .replace(/ı/g, 'i')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/['’‘`ʼ]/g, '');
}

/** Katlanmış kelimeleri: "Dârü’l-hikmet, 5 vakit" → darul, hikmet, 5, vakit */
export function kelimeler(s: string): string[] {
  return sadelestir(s).match(KELIME) ?? [];
}

/** Küçük harfli kelimeleri, Türkçe harfleri durarak (şapkasız): "Açısı" → açısı */
const harfliKelimeler = (s: string): string[] =>
  s
    .normalize('NFC')
    .toLocaleLowerCase('tr')
    .replace(/[âîû]/g, (h) => sadelestir(h))
    .replace(/['’‘`ʼ]/g, '')
    .match(KELIME) ?? [];

const kume = (...satirlar: string[]) => new Set(kelimeler(satirlar.join(' ')));

/** Sorguda aramaya katkı vermeyen kelimeler: soru ve bağ kelimeleri, yardımcı fiiller ("dua etmek", "nasıl mutlu
    olurum"), kişi sözleri ve edatlar. Metinlerin her yerinde geçerler. */
const DURAK = kume(
  've ile bir bu şu o de da ki mi mu ne neden niçin nasıl nedir niye için gibi en çok daha her hangi var yok',
  'bunu bunun buna bunda bundan bunlar kim kimin kime kimi kimde kimden kimle kimdir kimler hangisi neler neyi neye nereye',
  'ise ya yani ama fakat veya hem ben sen biz siz onlar bana beni benim bizim nelerdir midir mudur miyim miyiz misin',
  'muyum muyuz musun seni sana senin senide bize bizi onu onun ona kendi kendim kendimi',
  'hakkında konusu konu dair üzerine nerede nereden acaba sonra önce kadar göre diye artık hiç hep çünkü eğer bile',
  'değil içinde içindeyim içinden anlat anlatan anlatır',
  'olan olur olmak olarak olurum oluruz oluyor oluyorum oluyoruz olmuyor olmuyorum olacak olacağım olacağız olmalı',
  'olmalıyım olmalıyız olsun olsa oldu oldum olduğu olduğum olduğumda olduğunda olunca olup',
  'etmek eder ederim ederiz ediyor ediyorum ediyoruz etti ettim edilir etmeli etmeliyim etmeliyiz et',
  'yapmak yapar yapmalı yapmalıyım yapmalıyız yapayım yapılır',
  'kılmak kılmalı kılmalıyım kılmalıyız kılınır kılmayan kılmayanın',
  'risale risalesi kitap kitabı bölüm bölümü video videosu videoları örnek örneği misal misali',
  'istiyorum istemiyorum istiyor gerek gerekir lazım zor geliyor gelen başıma hal hali şey şeyi şeyler hak hakkı',
);

const BIRLER = ['', 'birinci', 'ikinci', 'üçüncü', 'dördüncü', 'beşinci', 'altıncı', 'yedinci', 'sekizinci', 'dokuzuncu'];
const ONLAR = ['', 'on', 'yirmi', 'otuz'];
const TAM_ONLAR = ['', 'onuncu', 'yirminci', 'otuzuncu'];
/** 21 → "yirmi birinci" (Sözler, Mektuplar ve Lem'alar 33'e kadar) */
const siraSayisi = (n: number) => (n % 10 ? `${ONLAR[Math.floor(n / 10)]} ${BIRLER[n % 10]}` : TAM_ONLAR[n / 10]);

/** Sorgunun aramaya hazır hâli (harfler katlanmadan): "ölünce", "ölmek", "öldükten" → "ölüm" (ö/o katlanınca "olunan"
    ve "olur" ile karışırdı), "ölümsüz" → "sonsuz"; "mahşer günü" → "mahşer"; "dünya sevgisi" dünyayı kalben terk etmeyi
    de arar; "99 isim" → "esma"; rakamla ya da bitişik yazılan bölüm "21. söz", "3. deva", "yirmibirinci söz" → "yirmi
    birinci söz". Büyük "I" i sayılır: İngilizce klavyede "Iman" yazılmış olabilir. */
const hazirla = (sorgu: string): string =>
  sorgu
    .replace(/I/g, 'i')
    .toLocaleLowerCase('tr')
    .replace(/(^|[^\p{L}])ölümsüz\p{L}*/gu, '$1sonsuz')
    .replace(/(^|[^\p{L}])(?:öl(?!ç)\p{L}*|ol(?:mek|en|unce|dukten|dugumuzde|dugunde)(?!\p{L}))/gu, '$1ölüm')
    .replace(/(\p{L}{4,}\s+)g[üu]n[üu](?:n[üu]n?|nden?|ne)?(?!\p{L})/gu, '$1')
    .replace(/(^|\s)(d[üu]nya\p{L}*)\s+(?=sev|a[şs]k|muhabbet)/gu, '$1$2 kalben ')
    .replace(/(^|\s)(?:99|doksan\s*dokuz)\s+ism?i?m?\p{L}*/gu, '$1esma')
    .replace(/(^|\s)kul\s+(?=hakk?[ıi])/gu, '$1kul')
    .replace(/(^|\s)(on|yirmi|otuz)(?=(?:bir|iki|üç|uc|dört|dort|beş|bes|alt|yedi|sekiz|dokuz)\p{L}*nc)/gu, '$1$2 ')
    .replace(/(^|\D)([1-9]|[12]\d|3[0-3])\s*(?:\.|['’]?\s*[iıuü]?nc[iıuü])?\s*(?=(?:söz|soz|mektu[bp]|lem|[şs]u[aâ]|deva)\p{L}*)/gu, (_, once: string, n: string) => `${once}${siraSayisi(Number(n))} `);

/** Sorgunun katlanmış bütün kelimeleri */
export const yazilanlar = (sorgu: string): string[] => kelimeler(hazirla(sorgu));

/** Katlanmış kelimelerin sorguda yazıldığı hâli: "acisi" → "açısı" */
export function yazilislar(sorgu: string): Map<string, string> {
  const hazir = hazirla(sorgu);
  const katlanmis = kelimeler(hazir);
  const harfli = harfliKelimeler(hazir);
  return new Map(harfli.length === katlanmis.length ? katlanmis.map((k, i) => [k, harfli[i]]) : []);
}

/** Sorgunun aranacak kelimeleri (tekrarsız, en az iki harf, durak kelimeleri dışında; "ne zaman"daki "zaman" aranır) */
export function sorguKelimeleri(sorgu: string): string[] {
  return [...new Set(yazilanlar(sorgu).filter((k) => k.length >= 2 && !DURAK.has(k)))].slice(0, 12);
}

/** Yalnız bir bölümün adı mı yazıldı: "yirmi birinci söz", "üçüncü deva" */
const BOLUM_ADI = new RegExp(`^(?:(?:on|yirmi|otuz) )?(?:${kelimeler([...BIRLER, ...TAM_ONLAR].join(' ')).join('|')}) (?:soz|mektup|lema|sua|deva)\\p{L}*$`, 'u');
export const yalnizBolumAdi = (yazilan: string[]): boolean => BOLUM_ADI.test(yazilan.join(' '));

/** Yalnız eserin ya da müellifinin adı mı yazıldı: "Risale-i Nur", "Bediüzzaman Said Nursi", "Üstad" (bütün videolar
    odur; yalnız "nur" ise bir konudur) */
export function yalnizEserAdi(yazilan: string[]): boolean {
  const ad = /^(?:bediuzzaman|said|nursi|ustad|risale|kulliyat)/;
  return yazilan.some((k) => ad.test(k)) && yazilan.every((k) => ad.test(k) || /^(?:i|nur|hazretleri|eserleri)$/.test(k));
}

/** Yazılanın içindeki adın uzunluğu, geçmiyorsa 0. "Yirmi beşinci söz"de "Beşinci Söz" geçmez: önünde onluk varsa başka
    bölümdür. */
export function gecenAd(yazilan: string[], ad: string): number {
  const aranan = kelimeler(ad).join(' ');
  const metin = ` ${yazilan.join(' ')}`;
  const yer = aranan ? metin.indexOf(` ${aranan}`) : -1;
  return yer >= 0 && !/ (?:on|yirmi|otuz)$/.test(metin.slice(0, yer)) ? aranan.length : 0;
}

/** Ek alınca ünlüsü düşen ya da ünsüzü ikizleşen kelimeler (katlanmış): şükür → şükrü, ömür → ömrü, sır → sırrı */
const DUSEN = new Map(
  (
    'agiz:agz akil:akl alin:aln beyin:beyn boyun:boyn burun:burn gonul:gonl gogus:gogs ogul:ogl omur:omr sehir:sehr ' +
    'sukur:sukr sabir:sabr kabir:kabr fikir:fikr zikir:zikr emir:emr ilim:ilm isim:ism hukum:hukm kahir:kahr nehir:nehr huzun:huzn ' +
    'resim:resm kisim:kism cisim:cism vakit:vakt nefis:nefs asir:asr sekil:sekl nakis:naks keyif:keyf zulum:zulm ' +
    'kadir:kadr nesil:nesl fasil:fasl rizik:rizk kayip:kayb nakil:nakl ecir:ecr medih:medh fetih:feth metin:metn ' +
    'bahis:bahs devir:devr seyir:seyr husun:husn ahit:ahd hapis:haps sir:sirr hak:hakk his:hiss zan:zann hac:hacc ' +
    'hat:hatt sef:seff had:hadd ret:redd zit:zidd'
  )
    .split(' ')
    .map((x) => x.split(':') as [string, string]),
);
const DUSEN_TERSI = new Map([...DUSEN].map(([a, b]) => [b, a]));

/** Sık ekler (katlanmış): aranan kelime ekli yazılınca eki atılmış gövdesi de aranır ("namazin" → "namaz",
    "hikmeti" → "hikmet"; "pencere" → "pençe" olmaz: "re" ek değil) */
const EKLER = [
  ...kume(
    'i u e a in un nin nun ni nu na ne yi yu ye ya de da te ta den dan ten tan nde nda nden ndan le la yle yla',
    'ler lar leri lari im um imiz umuz iniz unuz miz muz si su sini sunu ki dir dur tir tur lik luk ce ca',
    // kişi ve çekim ekleri: hastayım, gençliğimi, korkuyorum, kaybettim
    'm yim yum yiz yuz imi umu imin umun imizi umuzu li lu siz suz iyor uyor iyorum uyorum iyoruz uyoruz yorum yoruz',
    'mis mus mali meli maliyim meliyim di du ti tu dik duk tik tuk dim dum tim tum',
  ),
];
/** Türetme eki yalnız en sonda atılır ("karşılıksız" "karşı" olmaz) */
const TURETME = /^(?:l[iu]k|s[iu]z|c[ea])$/;

/** Sondaki p/t/k ünlüyle başlayan ek alınca b/d/g olur (kitap → kitabı, umut → umudu, renk → rengi; ç/c katlanmış) ve
    tersi: ekli yazılan soruda "hastalığın" → "hastalık", "derdim" → "dert" */
const YUMUSAMA: Record<string, string> = { p: 'b', t: 'd', k: 'g', b: 'p', d: 't', g: 'k' };

/** Bilinen kelimelerin ve videolardaki kelimelerin Türkçe harfleriyle yazılışı (katlanmış → asıl): "aci" → "acı" */
const ASIL = new Map<string, string>();
/** Metnin katlanmış kelimeleri (kelimeler gibi); yazılışları ASIL'da saklanır */
export function bil(s: string): string[] {
  const harfli = harfliKelimeler(s);
  return kelimeler(s).map((k, i) => {
    if (!ASIL.has(k)) ASIL.set(k, harfli[i]);
    return k;
  });
}

/** Günlük söz: Risale-i Nur'daki karşılığı. "=" ile başlayan satırda yazılan kelimenin kendisi aranmaz ("yalnız" metinde
    "ancak" demektir; "acı" "âciz", "mutlu" "mutlak" ile karışır). */
const KARSILIK = new Map<string, { yalniz: boolean; karsilik: string[] }>();
for (const satir of [
  'rızık rızk geçim geçin para maaş iş işsiz kazanç borç: maişet rezzak rızık',
  '=mutlu mutluluk mutsuz mutsuzluk huzur huzursuz sevinç neşe: saadet sürur sevinç',
  '=acı üzüntü üzgün üzül hüzün keder stres kaygı depresyon bunalım bunal: elem keder teselli sıkıntı',
  'endişe panik ızdırap ıstırap melankoli intihar ağla ağlı gözyaş gözyaşı: elem keder teselli sıkıntı',
  'moral umut umutsuz umutsuzluk ümit ümitsiz ümitsizlik çaresiz çaresizlik: teselli',
  'sıkıl: sıkıntı',
  '=yalnız yalnızlık yanlız: kimsesiz gurbet',
  'kimse kimsesiz gurbet: kimsesiz gurbet',
  'anne anam baba ebeveyn: valide',
  'çocuk evlat bebek: evlat evlad yavru',
  'kardeş kardeşlik arkadaş arkadaşlık dost dostluk: uhuvvet ahbab dost arkadaş',
  'sevgi sevmek sevdik sevil sevgisiz aşk aşık: muhabbet sevgi',
  '=sevdikler: ahbab dost',
  'karşılık karşılıksız: mukabele mükafat',
  '=ayrılık ayrıl özle özlem özlüyorum özlüyoruz hasret: firak',
  'kaybet kayıp: firak',
  'yaşlı yaşlılık yaşlan: ihtiyar',
  'vefat ecel: ölüm',
  'mezar: kabir kabr',
  'ahret: ahiret uhrev',
  'kıyamet diriliş diril haşir haşr haşre mahşer hesap: haşir haşre mahşer',
  'bela felaket kötü deprem zelzele afet: musibet bela',
  'şikayet isyan: şekva',
  'şifa ilaç tedavi iyileş: deva derman hastalık',
  'hastane doktor ameliyat kanser hastalan: hasta',
  'sabırsız: sabır',
  'sağlık sağlıklı: sıhhat afiyet',
  'kulluk: ibadet ubudiyet',
  '=kul: abd',
  'riya riyakar gösteriş samimi samimiyet niyet: ihlas halis',
  'muhammed resulullah rasulullah efendimiz: peygamber enbiya',
  'merhamet: rahmet şefkat',
  'sınav: imtihan',
  'görev sorumluluk: vazife',
  'esma esmaül hüsna: esma isim isimleri',
  'cami: mescid mescit',
  'inanç inan: iman',
  'imansız imansızlık ateist ateizm: inkar küfr',
  'bilim bilimsel: fen',
  'okul üniversite öğrenci talebe ders: lise talebe fen',
  'öğretmen hoca: muallim',
  'yaratıcı yaradan tanrı: allah halik',
  'tevhid tevhit vahid vahit ehad: vahdet birliğine',
  'evren uzay: kainat',
  'sonsuz sonsuzluk beka: ebed baki sonsuz',
  'teşekkür minnet: teşekkür şükür hamd',
  'hapishane cezaevi mahkum: hapis haps',
  'amaç anlam maksat: gaye',
  'yaratıl yaratılış yarattı yaşıyoruz yaşıyorum yaşıyor geldik varız: gaye hilkat yaratıl',
  'geçici geçicilik fani fanilik: fani zeval zail',
  'zaman vakit: zaman vakit saat',
  'tembel üşen üşengeç: tembel usanç',
  'usan bıktım bıktı bıkmak bıkkın bıkkınlık: usanç usandır',
  'yorgun yorul tüken: usanç usandır teselli',
  'bugün: gün yarın',
  'kibir kibirli gurur gururlu ego egoist egoizm benlik ene enaniyet: gurur',
  'cahil cahillik cehalet: cehalet cehl',
  'gönül yürek: kalp kalb',
  'değer değerli: kıymet',
  'bitki: nebatat',
  'organ uzuv duyu: cihazat',
  'nankör nankörlük şükürsüz: küfran şükür',
  'asker: nefer',
]) {
  const [sol, sag] = satir.split(':').map(bil);
  for (const k of sol) KARSILIK.set(k, { yalniz: satir.startsWith('='), karsilik: sag });
}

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

/** Metin kelimesi üç harfli fiil kökünün bir biçimi mi (git → gitti, gidiyor) */
function fiilBicimi(kok: string, w: string): boolean {
  const ek = w.slice(kok.length);
  if (w.startsWith(kok)) return (/[aeiou]$/.test(kok) ? FIIL_EKI_UNLU : FIIL_EKI_UNSUZ).test(ek);
  if (!YUMUSAYAN_FIIL.has(kok)) return false;
  return w.startsWith(kok.slice(0, -1) + YUMUSAMA[kok[kok.length - 1]]) && /^[aeiou]/.test(ek) && FIIL_EKI_UNSUZ.test(ek);
}

/** Kısa gövdenin (en çok dört harf) ardından gelen, bilinen eklerden mi: gaye → "gayesini" evet, "gayet" hayır */
const EK_ZINCIRI =
  /^(?:l[ea]r)?(?:l[iu]k?)?(?:l[ea]r)?(?:[iu]m[iu]z|[iu]n[iu]z|[iu][mn]|s[iu]|m[iu]z|[iu]|m)?(?:n?d[ea]n?|t[ea]n?|n?[ea]|y[eaiu]|n?[iu]n|y?l[ea]|n?[iu]|c[ea])?(?:[dt][iu]r|ki)?$/;

/** Yokluk eki: "şüphe" aranırken "şüphesiz", "fayda" aranırken "faydasız" karşıt anlamdır */
const YOKLUK = /^s[iu]z/;

/** Metindeki kelime bu gövdenin ekli biçimi mi: uzun gövdede başı yeter; kısa gövdede ardından ek gelmeli ("fen" →
    "fena", "beş" → "beşeriyet", "deva" → "devam" değil). */
function govdeyle(g: string, w: string): boolean {
  if (!w.startsWith(g)) return false;
  const ek = w.slice(g.length);
  if (YOKLUK.test(ek)) return false;
  if (g.length > 4 || DUSEN_TERSI.has(g)) return true;
  return EK_ZINCIRI.test(ek) && !/^m(?![iu]z)/.test(ek) && !(g.length < 4 && /e[^aeiou]*$/.test(g) && ek.startsWith('a'));
}

/** Sorudaki bir kelime, metinde aranacak biçimleriyle */
export interface Aranan {
  kelime: string;
  /** ekleri atılmış, yumuşamış … gövdeleri: metindeki kelime bunlardan birinin ekli biçimidir */
  govdeler: string[];
  /** günlük sözün Risale-i Nur'daki karşılıkları; bunların da ekli biçimleri aranır */
  karsilik: string[];
  /** sorguda Türkçe harfleriyle yazıldığı hâli (harfleri ayırt etmiyorsa yok) */
  yazilis?: string;
  /** yazılan kelimenin kendisi aranmaz, yalnız karşılığı */
  yalnizKarsilik: boolean;
  /** mastarın dört ve daha çok harfli kökü: "tanımak" → "tanı" ("tanıttırır"; ardından her ek gelebilir) */
  kok?: string;
  /** mastarın üç harfli fiil kökü: ardından fiil eki gelmeli ("bilmek" → bil) */
  fiil?: string;
  /** yazılmakta olan son kelime: başı yeter ("eczan" → eczane) */
  yarim?: boolean;
  /** kendisi genel bir söz (GENEL) */
  genel?: boolean;
}

/** Yazılan Türkçe harf o kelimedekinden başka mı: "açı" "acı", "kış" "kısa", "huşu" "hususi" değildir (harfsiz yazılan
    "aci" olabilir) */
function harfFarki(w: string, yazilis: string, harfler = /[çğöşü]/): boolean {
  const asil = ASIL.get(w) ?? '';
  return [...asil].some((h, i) => harfler.test(yazilis[i] ?? '') && yazilis[i] !== h && sadelestir(yazilis[i]) === sadelestir(h));
}
/** Harfleri başka olduğu için bilinen kelime sayılmaz mı ("bakım" "bâki" değildir); beş harften uzunsa yanlış harfle
    yazılmış da olsa odur ("müsibet", "hüzür": o uzunlukta yalnız harfiyle ayrılan başka kelime yok) */
const celisir = (g: string, yazilis: string): boolean => Math.min(g.length, yazilis.length) < 5 && harfFarki(g, yazilis, /[çğıöşü]/);

/** Soruda ekleri atılınca inilen bilinen kelime gerçekten kökü mü. Kısa isimden sonra isim eki gelmeli ("kullanım" "kul",
    "anlamadım" "anlam" değil); üç harflide ünlüsü de uymalı ("kule" "kul", "fena" "fen" değil), "iş" aynen yazılmalı. */
function kokuMu(g: string, kelime: string, yazilis: string): boolean {
  if (celisir(g, yazilis) || (g.length < 3 && !yazilis.startsWith(ASIL.get(g)!))) return false;
  if (FIIL_GOVDESI.test(g) || (g.length > 4 && g !== 'anlam')) return true;
  const ek = kelime.slice(g.length);
  if (g.length === 3 && (/[aıou][^aıoueiöü]*$/.test(ASIL.get(g) ?? '') ? /e/ : /a/).test(ek)) return false;
  return EK_ZINCIRI.test(ek.replace(/^s[iu]z(?:l[iu]k)?/, '').replace(/y?[iu][mz]$/, ''));
}

/** Günlük sözlerden fiil olanlar: ardından her ek gelebilir ("kaybettiğim", "yaşlanmaktan", "inanmaya") */
const SOZ_FIILI =
  /^(?:yaslan|sikil|bunal|diril|inan|usen|usan|ayril|kaybe[td]|ozle|uzul|yaratil|gecin(?=m|em|iyor|di|ir)|agl[ai]|yorul|tuken|hastalan|iyiles|sevil)/;
/** Eki atılınca bilinen bir kelimeye benzeyen başka kelimeler: "olumlu" "ölüm"den, "devam" "deva"dan gelmez */
const BASKA_KELIME = /^(?:oluml|olums|devam)/;
/** Yalnız tam böyle yazılınca karşılığı aranan sözler ("nereden geldik"; "geldiğinde" değil) */
const AYNEN = kume('geldik yaşıyoruz yaşıyorum yaşıyor varız');

/** yazilis: kelimenin sorguda Türkçe harfleriyle yazıldığı hâli (yazilislar) */
export function coz(kelime: string, yazilis = ''): Aranan {
  const a: Aranan = { kelime, govdeler: [], karsilik: [], yalnizKarsilik: false };
  const govdeler = new Set<string>();
  const ekle = (g: string) => {
    if (g !== kelime && DURAK.has(g)) return;
    govdeler.add(g);
    const dusen = DUSEN.get(g) ?? DUSEN_TERSI.get(g);
    if (dusen) govdeler.add(dusen);
    // ("saat" "saadet"i bulmasın)
    const yumusak = YUMUSAMA[g[g.length - 1]];
    if (g.length >= 4 && g !== 'saat' && yumusak) govdeler.add(g.slice(0, -1) + yumusak);
  };
  ekle(kelime);
  const kok = /^(.{3,})m[ae]k$/.exec(kelime)?.[1];
  if (kok) a[kok.length >= 4 ? 'kok' : 'fiil'] = kok;
  const sozFiili = SOZ_FIILI.exec(kelime)?.[0].replace(/d$/, 't');
  if (sozFiili) govdeler.add(sozFiili);
  // "seviyorum" → sevmek
  const cekim = /^(.{3})m?[iu]yor/.exec(kelime)?.[1];
  if (cekim) for (const mastar of [`${cekim}mek`, `${cekim}mak`]) if (KARSILIK.has(mastar)) govdeler.add(mastar);
  // "sabretmek", "şükredilir": et- yardımcı fiili
  const et = /^(sabr|sukr|hamd|zikr|fikr|emr|keyf)e[td]/.exec(kelime);
  if (et) ekle(et[1]);
  // soruda ekli yazıldı: ekler üst üste atılır (en çok üç; gövde en az dört harf, "ömr", "akl" ya da "aşk" gibi bilinen
  // bir kelime). Bilinen kelimeye inince durulur, daha kısası başka kelimedir ("saadeti" → "saad", "şeytanın" → "şeyt").
  // Konu adı ise ekli olabilir ("imanın", "hayatı"): ondan yalnız bilinen köküne inilir.
  let kat = KARSILIK.has(kelime) || BASKA_KELIME.test(kelime) ? [] : [kelime];
  let bilinende = false;
  for (let i = 0; i < 3 && kat.length; i++) {
    kat = kat.flatMap((k) =>
      EKLER.filter((ek) => k.endsWith(ek) && !(i > 0 && TURETME.test(ek)) && (ek !== 'm' || /[aeiou]m$/.test(k)))
        .map((ek) => k.slice(0, -ek.length))
        .filter((g) => (BILINEN.has(g) ? kokuMu(g, kelime, yazilis) : !bilinende && (g.length >= 4 || DUSEN_TERSI.has(g)))),
    );
    const bilinenler = kat.filter((g) => BILINEN.has(g));
    (bilinenler.length ? bilinenler : kat).forEach(ekle);
    if (bilinenler.length) {
      bilinende = true;
      kat = bilinenler.filter((g) => KONU_KELIMELERI.includes(g));
    }
  }
  // en uzun gövdenin karşılığı ("sevdiklerimiz"de "sevdikler", "sevdik" değil)
  const sozu = [...govdeler]
    .filter((g) => KARSILIK.has(g) && !celisir(g, yazilis) && (g === kelime || !AYNEN.has(g)))
    .sort((x, y) => y.length - x.length)[0];
  const { yalniz = false, karsilik = [] } = KARSILIK.get(sozu) ?? {};
  a.genel = [...govdeler].some((g) => GENEL.has(g));
  a.yalnizKarsilik = yalniz;
  a.karsilik = karsilik;
  if (!yalniz) a.govdeler = [...govdeler].filter((g) => g.length >= 3);
  // harfleri ayırt eder, uzun bilinen kelimeye inilmediyse; ünlüden önce gelmeyen ç, metinde c olabilir (genç → genci)
  if (![...govdeler].some((g) => g.length >= 5 && BILINEN.has(g))) a.yazilis = yazilis.replace(/ç(?![aeıioöuü])/g, 'c');
  return a;
}

/** Aranan kelimenin kendisi metin kelimesiyle eşleşir mi (harflerine bakılmadan) */
const kendisi = (a: Aranan, w: string): boolean =>
  (w === a.kelime && !a.yalnizKarsilik) ||
  (!!a.yarim && w.startsWith(a.kelime) && !YOKLUK.test(w.slice(a.kelime.length))) ||
  (!!a.kok && w.startsWith(a.kok)) ||
  (!!a.fiil && fiilBicimi(a.fiil, w)) ||
  a.govdeler.some((g) => govdeyle(g, w));

/** Aranan kelimenin bir metin kelimesiyle eşleşmesi: 3 aynı, 2 ekli biçim ya da karşılık, 0 eşleşmez */
export function eslesme(a: Aranan, w: string): number {
  if (kendisi(a, w) && !harfFarki(w, a.yazilis ?? '')) return w === a.kelime ? 3 : 2;
  return a.karsilik.some((g) => govdeyle(g, w)) ? 2 : 0;
}

const KONU_KELIMELERI = [...new Set(KONULAR.flatMap(bil))].filter((k) => !DURAK.has(k));
/** Kullanıcının konu listesinde geçen bir kelime mi (o konuda video olmasa da) */
export const konuKelimesi = (a: Aranan): boolean => KONU_KELIMELERI.some((k) => eslesme(a, k) > 0);

/** Yazımı düzeltilebilecek kelimeler: konular, günlük sözler ve sık aranan birkaç kelime. Metinlerdeki öbür kelimeler yok
    ("kader" "kadar" olmasın). */
const YAZIM = new Set([
  ...KONU_KELIMELERI,
  ...KARSILIK.keys(),
  ...bil('muhabbet şükür sabır şefaat musibet peygamber imtihan marifetullah misafir gaflet lezzet hizmet nimet nefis dünya insan hayat şeytan'),
]);
/** Bir konuyu anlatan kelimeler: onlar, günlük sözlerin karşılıkları ve birkaç kısa kelime */
const BILINEN = new Set([...YAZIM, ...[...KARSILIK.values()].flatMap((k) => k.karsilik), ...bil('ömür kalp ruh ilim')]);
const bilinen = (a: Aranan) => a.karsilik.length > 0 || konuKelimesi(a) || a.govdeler.some((g) => BILINEN.has(g));

/** Genel sözler: yanlarındaki kelimeyle anlam kazanır ("kadir gecesi", "yasin suresi", "meleklerin görevi", "büyük günah") */
const GENEL = kume('kabul gece sure ayet kapı tabir yazılı kadir ali söz görev isim yeri endişe kaygı büyük küçük güzel iyi doğru yeni ilk son bütün');
/** Bilinmeyen kelime fiilse: "almak", "gitmek", "verilmiyor", "başlıyorum" */
const FIIL = /(?:m[ae]k|[iu]yor(?:um|uz|sun|lar|du|mu)?)$/;
/** Tek başına konu anlatmayan fiil ya da genel söz mü: "abdest almak", "umreye gitmek", "rüya tabiri" */
export const yanSoz = (a: Aranan): boolean => !!coz(a.kelime).genel || (!bilinen(a) && FIIL.test(a.kelime));

/** Yarım yazılmış kelime: bilinen bir kelimenin başıysa o kelimeler ("nam" → namaz, "has" → hasta, hastalık …); değilse,
    beşinci harften sonra metindeki kelimelerin başı ("eczan" → eczane). "Hac" "hacet"i, "deli" "delil"i, "kül" "kulluk"u
    bulmaz. */
export function tamamla(kelime: string, yazilis = ''): Aranan | undefined {
  const adaylar = [...BILINEN].filter((k) => k.length > kelime.length && k.startsWith(kelime) && !AYNEN.has(k) && !celisir(k, yazilis));
  const karsilik = [...new Set(adaylar.map((k) => coz(k)).flatMap((k) => [...k.govdeler, ...k.karsilik]))];
  if (karsilik.length) return { kelime, yalnizKarsilik: true, govdeler: [], karsilik };
  return kelime.length >= 5 ? { kelime, yalnizKarsilik: true, govdeler: [], karsilik, yazilis, yarim: true } : undefined;
}

/** Yazımı düzeltilmeyen fiil gövdeleri: "yalan" "yaşlan", "gelin" "geçin" olmasın */
const FIIL_GOVDESI =
  /^(?:yaslan|gecin|sikil|bunal|diril|inan|yarat\w*|geldik|yasiyor\w*|variz|usen|usan|ayril|kaybet|ozle|uzul|yorul|tuken|hastalan|iyiles|sevil)$/;
/** Doğru yazılmış, ama bilinen bir kelimeye tek harf uzak: "vahiy" "vahid", "imamın" "imanın" olmasın (60 bin Türkçe
    kelime taranarak derlendi; gövdesi yeter, "imkansız" "imkan"dan bilinir) */
const DUZELTILMEZ = kume(
  'abla ahmet arka aşiret balım belim benek beylik biçim biçimsel bilgi bilir bilişsel binlik biti bitik bitkin bitti',
  'bulalım burun buzun cahit cinnet çakıl davut değen dener diğer eleme eren evden evlen eylem gece geçip geçiş geçit',
  'gemici gerici gezici gören gösterip grev güruh hafta hakir hakla halat hasar hasat haset hasıl hasip haşin haşmet iftihar',
  'hayal hayır hayrat hayret hazret himmet hüsnü ibaret iflas ihdas ihlal imam imkan insaf intihal intizar iskan iştirak',
  'kaçıp kademe kalıp kapıp kargı karides karşıtlık kasıp katip kayak kaydı kayık kayın kayış kemer keser kıpır kırana',
  'kısır kıtır kıvır kıyafet kibar kolluk konser kurban mahrum mahsur maliyet meral muzlu oran ordan orhan orman öğrendi',
  'önlem örgün saçım saflık safir sağır sanır satım satır sayım seçmek sergi seriye seviye seyhan seyran sezgi sınai',
  'sinan sirayet soysuz sövmek sözsüz sukut şair şakir şema şudur takım tanır tanışma tanıtma tank tarım taşıma tavrı',
  'temel teşekkül uygun vahim vahiy vakıf vedat vefa yağlı yalı yalnış yanlı yanlış yarayan yasa yassı yaylı yoğun yorgan',
);

/** İki kelime arasında tek harf farkı var mı (eksik, fazla, yanlış ya da yer değiştirmiş) */
function tekHarf(a: string, b: string): boolean {
  if (Math.abs(a.length - b.length) > 1) return false;
  let bas = 0;
  while (bas < a.length && a[bas] === b[bas]) bas++;
  let son = 0;
  while (son < Math.min(a.length, b.length) - bas && a[a.length - 1 - son] === b[b.length - 1 - son]) son++;
  const x = a.length - bas - son;
  const y = b.length - bas - son;
  return (x <= 1 && y <= 1) || (x === 2 && y === 2 && a[bas] === b[bas + 1] && a[bas + 1] === b[bas]);
}

/** Tek harfi yanlış yazılmış kelimenin doğrusu; bilinmiyorsa undefined ("inşa" "insan" olmaz) */
export function yazimiDuzelt(kelime: string, yazilis = ''): string | undefined {
  const a = coz(kelime);
  if (kelime.length < 4 || a.karsilik.length || [kelime, ...a.govdeler].some((g) => BILINEN.has(g) || DUZELTILMEZ.has(g))) return undefined;
  return [...YAZIM].find((k) => k.length >= 5 && k[0] === kelime[0] && !FIIL_GOVDESI.test(k) && tekHarf(kelime, k) && !harfFarki(k, yazilis));
}
