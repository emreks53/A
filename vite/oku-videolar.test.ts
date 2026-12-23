import { existsSync, mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { ara } from '../src/kenz/ara';
import { sadelestir, sorguKelimeleri } from '../src/kenz/kelime';
import { etiketYazisi, kartGorseli, KONULAR, menbaYazisi, paylasimAdresi, surumAdresi, surumYolu, sureYazisi, tipografik } from '../src/oku/ortak';
import { akisOku, bulunamadiSayfasi, eksikler, metinlerOku, mp4Suresi, paylasimSayfasi } from './oku-videolar';

const kok = resolve(__dirname, '..');

function kutu(tur: string, ...icerik: Buffer[]): Buffer {
  const govde = Buffer.concat(icerik);
  const b = Buffer.alloc(8);
  b.writeUInt32BE(8 + govde.length, 0);
  b.write(tur, 4, 'latin1');
  return Buffer.concat([b, govde]);
}

/** Yalnız süre bilgisi taşıyan küçük bir MP4 (ftyp + moov/mvhd). surum 1: 64 bitlik alanlar. */
function kucukMp4(saniye: number, surum: 0 | 1 = 0, moovSonda = false): Buffer {
  const olcek = 1000;
  let mvhd: Buffer;
  if (surum === 0) {
    mvhd = Buffer.alloc(100);
    mvhd.writeUInt32BE(olcek, 12);
    mvhd.writeUInt32BE(saniye * olcek, 16);
  } else {
    mvhd = Buffer.alloc(112);
    mvhd.writeUInt8(1, 0);
    mvhd.writeUInt32BE(olcek, 20);
    mvhd.writeBigUInt64BE(BigInt(saniye * olcek), 24);
  }
  const ftyp = kutu('ftyp', Buffer.from('isom\0\0\x02\0isomiso2', 'latin1'));
  const moov = kutu('moov', kutu('mvhd', mvhd));
  const mdat = kutu('mdat', Buffer.alloc(64));
  return moovSonda ? Buffer.concat([ftyp, mdat, moov]) : Buffer.concat([ftyp, moov, mdat]);
}

function gecici(json: unknown, dosyalar: string[] = []): { json: string; pub: string } {
  const d = mkdtempSync(join(tmpdir(), 'oku-'));
  const pub = join(d, 'public');
  for (const f of dosyalar) {
    mkdirSync(join(pub, f, '..'), { recursive: true });
    writeFileSync(join(pub, f), f.endsWith('.mp4') ? kucukMp4(75) : '');
  }
  writeFileSync(join(d, 'videolar.json'), typeof json === 'string' ? json : JSON.stringify(json));
  return { json: join(d, 'videolar.json'), pub };
}

const ornek = (ek: Record<string, unknown> = {}) => ({
  id: 'bir',
  baslik: "On Dokuzuncu Söz'den",
  kitap: 'Sözler',
  bolum: 'On Dokuzuncu Söz',
  etiketler: ["Resulullah'a iman", 'Tefekkür mesleği'],
  video: 'v/bir.mp4',
  kapak: 'v/bir.jpg',
  onizleme: 'v/bir-o.jpg',
  ...ek,
});
/** Uçtan uca denemelerin iki videosu (scripts/fixtures/videolar.json) duruyor mu */
const DENEME_VIDEOLARI = ['fenler-haliki-tanittirir', 'ihlas'].every((id) => existsSync(join(kok, `public/videolar/${id}.mp4`)));
/** İlk yayınlanan 26 video: aramanın denemeleri yalnız bunlarla yapılır, sonradan video eklenince (yayın da) bozulmaz */
const ILK_VIDEOLAR = new Set(
  (
    'ihlas fenler-haliki-tanittirir namaz-ve-nefis namaz-hayat-suyu dunya-misafirhanesi rizik-ve-kulluk nimet-ve-sukur hastaya-teselli ' +
    'gul-ve-beka insanin-cihazati iman-ve-marifetullah salih-ahbaba-muhabbet enbiya-ve-evliyaya-muhabbet bugunun-kiymeti insan-bir-yolcudur ' +
    'marifet-ve-muhabbetullah hayata-hizmet hastaligin-ikazi kimsesiz-hastaya dar-i-hizmet darul-hikmet hususi-dunyamiz kisa-omur-cok-vazife ' +
    'kalp-ebede-penceredir dunyayi-kalben-terk hakiki-lezzet-imanda'
  ).split(' '),
);
const videolar = akisOku(join(kok, 'content/oku/videolar.json'), join(kok, 'public')).videolar.filter((v) => ILK_VIDEOLAR.has(v.id));
const metinler = metinlerOku(join(kok, 'content/oku/metinler.json'), new Set(videolar.map((v) => v.id)));
/** Biri yayından kaldırılırsa aramanın denemeleri atlanır (sonuçları o 26 videoya göredir) */
const ILKI_EKSIK = videolar.length < ILK_VIDEOLAR.size;
const liste = (videolar: unknown[], ek: Record<string, unknown> = {}) => ({ site: 'https://ornek.com/', videolar, ...ek });
const DOSYALAR = ['v/bir.mp4', 'v/bir.jpg', 'v/bir-o.jpg'];

describe('mp4Suresi', () => {
  it('moov baştaysa da sondaysa da, 32 ve 64 bitlik başlıkta da süreyi okur', () => {
    const d = mkdtempSync(join(tmpdir(), 'mp4-'));
    const yaz = (ad: string, b: Buffer) => (writeFileSync(join(d, ad), b), join(d, ad));
    expect(mp4Suresi(yaz('a.mp4', kucukMp4(134)))).toBe(134);
    expect(mp4Suresi(yaz('b.mp4', kucukMp4(126, 1)))).toBe(126);
    expect(mp4Suresi(yaz('c.mp4', kucukMp4(9, 0, true)))).toBe(9);
    expect(mp4Suresi(yaz('d.mp4', Buffer.from('mp4 değil')))).toBeNull();
    // süresi yazılmamış (parçalı, empty_moov) MP4: kartta 0:00 görünmesin, derleme dursun
    expect(mp4Suresi(yaz('e.mp4', kucukMp4(0)))).toBeNull();
  });
});

describe('akisOku', () => {
  it('uygulamanın video listesi okunur (içeriği burada yazılı değildir: video silinince ya da bir bilgisi düzelince yayın durmasın)', () => {
    const akis = akisOku(join(kok, 'content/oku/videolar.json'), join(kok, 'public'));
    expect(akis.site).toBe('https://emreks53.github.io/A/');
    expect(akis.videolar.length).toBeGreaterThan(0);
  });

  it.skipIf(!DENEME_VIDEOLARI)('uçtan uca denemelerin listesi: süre video dosyasından; ekranda ve paylaşımda yazılanlar', () => {
    const akis = akisOku(join(kok, 'scripts/fixtures/videolar.json'), join(kok, 'public'));
    expect(akis.videolar.map((v) => [v.id, v.baslik, v.kitap, v.bolum, sureYazisi(v.sure), menbaYazisi(v), etiketYazisi(v.etiketler)])).toEqual([
      ['fenler-haliki-tanittirir', "On Birinci Şuâ'dan", 'Şuâlar', 'On Birinci Şuâ', '2:05', 'Şuâlar, On Birinci Şuâ, Altıncı Mesele, 203. sayfa', "#Allah'ın isimleri ve Allah'ı tanıma · #Tefekkür mesleği · #Allah'a ve birliğine iman"],
      ['ihlas', "On Yedinci Lem'a'dan", "Lem'alar", "On Yedinci Lem'a", '1:59', "Lem'alar, On Yedinci Lem'a, 154. sayfa", '#İhlas · #Şefkat'],
    ]);
  });

  it('geçerli bir listeyi kabul eder; süreyi dosyadan okur', () => {
    const { json, pub } = gecici(liste([ornek({ kisim: 'Birinci Makam', sayfa: 201 })]), DOSYALAR);
    expect(akisOku(json, pub)).toEqual({ site: 'https://ornek.com/', videolar: [{ ...ornek(), kisim: 'Birinci Makam', sayfa: 201, sure: 75 }] });
  });

  it('hatalı listede anlaşılır hata verir', () => {
    const dene = (json: unknown, dosyalar = DOSYALAR) => {
      const g = gecici(json, dosyalar);
      return () => akisOku(g.json, g.pub);
    };
    expect(dene('{bozuk')).toThrow(/geçerli JSON/);
    expect(dene(liste([ornek()], { site: 'http://ornek.com/' }))).toThrow(/"site"/);
    expect(dene(liste([ornek()], { site: 'https://ornek.com' }))).toThrow(/"site"/);
    expect(dene(liste([]))).toThrow(/"videolar"/);
    expect(dene(liste([ornek({ id: 'Büyük Harf' })]))).toThrow(/\.id/);
    expect(dene(liste([ornek(), ornek()]))).toThrow(/iki kez kullanılmış/);
    expect(dene(liste([ornek({ baslik: ' ' })]))).toThrow(/\.baslik/);
    expect(dene(liste([ornek({ kitap: 'Bilinmeyen Kitap' })]))).toThrow(/\.kitap Risale-i Nur Külliyatı/);
    expect(dene(liste([ornek({ bolum: undefined })]))).toThrow(/\.bolum/);
    expect(dene(liste([ornek({ kisim: 3 })]))).toThrow(/\.kisim/);
    expect(dene(liste([ornek({ sayfa: 0 })]))).toThrow(/\.sayfa/);
    expect(dene(liste([ornek({ sayfa: '12' })]))).toThrow(/\.sayfa/);
    // konular: listeden bir ile üç konu, listedeki gibi yazılmış
    expect(dene(liste([ornek({ etiketler: ['Dua'] })]))).not.toThrow();
    expect(dene(liste([ornek({ etiketler: [] })]))).toThrow(/bir ile üç konu/);
    expect(dene(liste([ornek({ etiketler: ['İhlas', 'Namaz', 'Dua', 'Zikirler'] })]))).toThrow(/bir ile üç konu/);
    expect(dene(liste([ornek({ etiketler: 'İhlas' })]))).toThrow(/bir ile üç konu/);
    expect(dene(liste([ornek({ etiketler: ['#İhlas'] })]))).toThrow(/"#İhlas" konu listesinde yok/);
    expect(dene(liste([ornek({ etiketler: ['ihlas'] })]))).toThrow(/"ihlas" konu listesinde yok/);
    expect(dene(liste([ornek({ etiketler: ['Muhabbet', 'Dua'] })]))).toThrow(/"Muhabbet" konu listesinde yok/);
    expect(dene(liste([ornek({ etiketler: ['İhlas', 'İhlas'] })]))).toThrow(/farklı olmalı/);
    expect(dene(liste([ornek()]), ['v/bir.mp4', 'v/bir.jpg'])).toThrow(/public\/v\/bir-o\.jpg bulunamadı/);
    expect(dene(liste([ornek({ video: '../dis.mp4' })]))).toThrow(/\.video/);
    expect(dene(liste([ornek({ video: 'v/bir.jpg' })]))).toThrow(/geçerli bir MP4 değil/);
    expect(dene(liste([ornek({ kunye: [1] })]))).toThrow(/kunye/);
    // paylaşım sayfasındaki adreslerde ve çevrimdışı önbellekte sorun çıkaracak dosya adları
    expect(dene(liste([ornek({ onizleme: 'v/bir önizleme.jpg' })]))).toThrow(/yalnız küçük harf/);
    expect(dene(liste([ornek({ kapak: 'v/Bir.jpg' })]))).toThrow(/yalnız küçük harf/);
  });
});

describe('Kenz kartının küçük görseli', () => {
  it('videonun yanındaki -kart.webp; dosyası yoksa kart önizlemeyi kullanır', () => {
    expect(kartGorseli('videolar/ihlas.mp4')).toBe('videolar/ihlas-kart.webp');
    expect(kartGorseli('v/a.b/bir.mp4')).toBe('v/a.b/bir-kart.webp');
    const var_ = gecici(liste([ornek()]), [...DOSYALAR, 'v/bir-kart.webp']);
    expect(akisOku(var_.json, var_.pub).videolar[0].kart).toBe('v/bir-kart.webp');
    const yok = gecici(liste([ornek()]), DOSYALAR);
    expect(akisOku(yok.json, yok.pub).videolar[0]).not.toHaveProperty('kart');
  });

  it('küçük görseli ya da metni olmayan video derlemeyi durdurmaz, söylenir', () => {
    const g = gecici(liste([ornek(), ornek({ id: 'iki', video: 'v/iki.mp4' })]), [...DOSYALAR, 'v/iki.mp4', 'v/iki-kart.webp']);
    const satir = [{ t: 0, metin: 'Ey nefis!' }];
    const { videolar: iki } = akisOku(g.json, g.pub);
    expect(eksikler(iki, { bir: satir, iki: satir })).toEqual(['bir: v/bir-kart.webp yok; Kenz kartı büyük önizleme görselini indirir']);
    expect(eksikler([iki[1]], {})).toEqual([expect.stringMatching(/^iki: content\/oku\/metinler\.json içinde metni yok/)]);
  });
});

describe('küçük çözünürlükler', () => {
  it('yolları ve adresleri', () => {
    expect(surumYolu('videolar/ihlas.mp4', 480)).toBe('videolar/480/ihlas.mp4');
    expect(surumYolu('v/a/b.mp4', 360)).toBe('v/a/360/b.mp4');
    const v = { video: 'v/bir.mp4', surumler: [{ boy: 480 as const, video: 'v/480/bir.mp4' }] };
    expect(surumAdresi(v, 480)).toBe('v/480/bir.mp4');
    // olmayan sürümde ve asıl çözünürlükte asıl video
    expect(surumAdresi(v, 360)).toBe('v/bir.mp4');
    expect(surumAdresi(v, 720)).toBe('v/bir.mp4');
  });

  it('public/<dizin>/480 ve 360 altındaki sürümleri bulur, eksik olanı atlar', () => {
    const iki = gecici(liste([ornek()]), [...DOSYALAR, 'v/480/bir.mp4', 'v/360/bir.mp4']);
    expect(akisOku(iki.json, iki.pub).videolar[0].surumler).toEqual([
      { boy: 480, video: 'v/480/bir.mp4' },
      { boy: 360, video: 'v/360/bir.mp4' },
    ]);
    const bir = gecici(liste([ornek()]), [...DOSYALAR, 'v/360/bir.mp4']);
    expect(akisOku(bir.json, bir.pub).videolar[0].surumler).toEqual([{ boy: 360, video: 'v/360/bir.mp4' }]);
  });

  it('asıl videoyla aynı uzunlukta olmayan ya da bozuk sürüm hata verir', () => {
    const g = gecici(liste([ornek()]), [...DOSYALAR, 'v/480/bir.mp4']);
    writeFileSync(join(g.pub, 'v/480/bir.mp4'), kucukMp4(70));
    expect(() => akisOku(g.json, g.pub)).toThrow(/480\/bir\.mp4 bozuk ya da asıl videoyla aynı uzunlukta değil/);
    writeFileSync(join(g.pub, 'v/480/bir.mp4'), 'bozuk');
    expect(() => akisOku(g.json, g.pub)).toThrow(/aynı uzunlukta değil/);
  });
});

describe('metinlerOku', () => {
  const yaz = (icerik: unknown) => {
    const d = mkdtempSync(join(tmpdir(), 'metin-'));
    writeFileSync(join(d, 'metinler.json'), typeof icerik === 'string' ? icerik : JSON.stringify(icerik));
    return join(d, 'metinler.json');
  };

  it('gerçek metinler: her satır videonun süresi içinde başlar; Arapça satırlar işaretli', () => {
    const { videolar: hepsi } = akisOku(join(kok, 'content/oku/videolar.json'), join(kok, 'public'));
    const m = metinlerOku(join(kok, 'content/oku/metinler.json'), new Set(hepsi.map((v) => v.id)));
    for (const v of hepsi.filter((x) => m[x.id])) {
      const satirlar = m[v.id];
      expect(satirlar.some((b) => !b.arapca), v.id).toBe(true);
      expect(satirlar[satirlar.length - 1].t, v.id).toBeLessThan(v.sure);
      // Arapça işaretli satırda Arap harfi var, ötekilerde yok
      for (const b of satirlar) expect(/[\u0600-\u06ff]/.test(b.metin), `${v.id} ${b.t}`).toBe(Boolean(b.arapca));
    }
  });

  it('dosya yoksa boş; listede olmayan videonun metni atılır; boşluklar kırpılır', () => {
    expect(metinlerOku(join(tmpdir(), 'yok-boyle-bir-dosya.json'), new Set(['bir']))).toEqual({});
    const j = yaz({ bir: [{ t: 0, metin: ' Ey nefis! ' }, { t: 2, metin: 'بِسْمِ اللّٰهِ', arapca: true }, { t: 3, metin: 'Son', arapca: false }], iki: [{ t: 0, metin: 'x' }] });
    expect(metinlerOku(j, new Set(['bir']))).toEqual({ bir: [{ t: 0, metin: 'Ey nefis!' }, { t: 2, metin: 'بِسْمِ اللّٰهِ', arapca: true }, { t: 3, metin: 'Son' }] });
  });

  it('hatalı dosyada anlaşılır hata verir', () => {
    const dene = (icerik: unknown) => () => metinlerOku(yaz(icerik), new Set(['bir']));
    expect(dene('{bozuk')).toThrow(/geçerli JSON/);
    expect(dene([])).toThrow(/bir nesne olmalı/);
    expect(dene({ bir: [] })).toThrow(/"bir" boş olmayan/);
    expect(dene({ bir: [{ t: -1, metin: 'a' }] })).toThrow(/\.t sıfır ya da pozitif/);
    expect(dene({ bir: [{ t: 2, metin: 'a' }, { t: 1, metin: 'b' }] })).toThrow(/zaman sırasıyla/);
    expect(dene({ bir: [{ t: 0, metin: ' ' }] })).toThrow(/\.metin gerekli/);
    expect(dene({ bir: [{ t: 0, metin: 'a', arapca: 'evet' }] })).toThrow(/\.arapca/);
  });
});

describe.skipIf(ILKI_EKSIK)('Kenz araması (gerçek videolar ve metinler)', () => {
  const ilk = (q: string, n = 1) => ara(q, videolar, metinler).slice(0, n).map((s) => s.video.id);

  // Sıradan bir kullanıcının yazacağı soru ve konular: ilk sonuç bunlardan biri olmalı
  it.each([
    ['namaz kılmak zor geliyor', 'namaz-ve-nefis namaz-hayat-suyu'],
    ['hastayım ne yapmalıyım', 'hastaya-teselli hastaligin-ikazi kimsesiz-hastaya dar-i-hizmet'],
    ['yalnızım', 'kimsesiz-hastaya'],
    ['anne sevgisi', 'ihlas'],
    ['karşılıksız sevgi', 'ihlas'],
    ['geçim sıkıntısı', 'rizik-ve-kulluk'],
    ['iş bulamıyorum', 'rizik-ve-kulluk'],
    ['bilim Allah’ı gösterir mi', 'fenler-haliki-tanittirir'],
    ['öğretmenler', 'fenler-haliki-tanittirir'],
    ['eczane örneği', 'fenler-haliki-tanittirir'],
    ['ahirette sevdiklerimizle buluşmak', 'salih-ahbaba-muhabbet'],
    ['dostlarla cennette', 'salih-ahbaba-muhabbet'],
    ['peygamber sevgisi', 'enbiya-ve-evliyaya-muhabbet'],
    ['hayatın gayesi', 'nimet-ve-sukur iman-ve-marifetullah'],
    ['mutluluk', 'marifet-ve-muhabbetullah hakiki-lezzet-imanda'],
    ['gençlik', 'hakiki-lezzet-imanda insan-bir-yolcudur'],
    ['duyularımız', 'insanin-cihazati'],
    ['ayrılık acısı', 'namaz-hayat-suyu gul-ve-beka hastaligin-ikazi'],
    ['kibir', 'hastaligin-ikazi'],
    ['24 saat', 'insan-bir-yolcudur'],
    ['ölüm korkusu', 'hastaligin-ikazi dunyayi-kalben-terk dunya-misafirhanesi'],
    ['dünya fani', 'hususi-dunyamiz dunyayi-kalben-terk marifet-ve-muhabbetullah kisa-omur-cok-vazife'],
    // metinden akılda kalan söz (şapkasız, tiresiz, yarım)
    ['insan bir yolcudur', 'insan-bir-yolcudur'],
    ['her gün ekmek yersin', 'namaz-hayat-suyu'],
    ['sana her sey var', 'kimsesiz-hastaya'],
    ['usanç veriyor mu', 'namaz-hayat-suyu'],
    ['bir üzüm tanesi', 'hakiki-lezzet-imanda'],
    // bölüm adı ve numarası, yazım hatası, yarım kelime
    ['30. lema', 'nimet-ve-sukur'],
    ['yirminci mektup', 'marifet-ve-muhabbetullah'],
    ['hastalk', 'hastaligin-ikazi hastaya-teselli kimsesiz-hastaya'],
    ['tembl', 'namaz-ve-nefis'],
    // ekli, çekimli ve birinci kişiyle yazılan
    ['annemi özlüyorum', 'ihlas kimsesiz-hastaya'],
    ['yaşlanmaktan korkuyorum', 'insan-bir-yolcudur hastaligin-ikazi'],
    ['sevdiğimi kaybettim', 'gul-ve-beka'],
    ['namaza üşeniyorum', 'namaz-ve-nefis namaz-hayat-suyu'],
    ['aşkın tarifi', 'enbiya-ve-evliyaya-muhabbet hususi-dunyamiz'],
    ['işim yok', 'rizik-ve-kulluk'],
    ['mahşer günü', 'insan-bir-yolcudur dunya-misafirhanesi enbiya-ve-evliyaya-muhabbet'],
    ['yarını düşünmek', 'bugunun-kiymeti namaz-ve-nefis'],
    ['dünya sevgisi', 'hususi-dunyamiz dunyayi-kalben-terk'],
    ['imanı kurtarmak', 'iman-ve-marifetullah'],
    ['esmaül hüsna faziletleri', 'hususi-dunyamiz fenler-haliki-tanittirir'],
    ['hastalandım', 'hastaya-teselli hastaligin-ikazi'],
    ['namazdan yoruldum', 'namaz-hayat-suyu'],
    ['yanlızım', 'kimsesiz-hastaya'],
    ['neden yaşıyorum', 'nimet-ve-sukur'],
    ['müsibet neden gelir', 'hastaya-teselli'],
  ])('%s', (q, uygun) => {
    expect(uygun.split(' ')).toContain(ilk(q)[0]);
  });

  it('videosu olmayan konuda ilgisiz video gelmez', () => {
    for (const q of ['abdest', 'abdest almak', 'oruç tutmak', 'umreye gitmek', 'rüya tabiri', 'kadir gecesi', 'haset', 'gıybet', '1. söz', 'on dokuzuncu mektup', 'hac', 'futbol', 'ne', 'zz']) {
      expect(ilk(q, 9), q).toEqual([]);
    }
    // doğru yazılmış kelime benzer yazılan başka bir konuya çevrilmez; genel söz tek başına getirmez
    for (const q of ['imkansız', 'hayret', 'insafın var mı', 'hazret', 'himmeti', 'vahiy', 'konser', 'burun', 'duaya nasıl başlanır', 'büyük günahlar', 'kadının görevi', 'kadının yeri', 'kul hakkı', 'kış', 'huşu', 'yorgan']) {
      expect(ilk(q, 9), q).toEqual([]);
    }
  });

  it('soruyla en ilgili video önce gelir', () => {
    expect(ilk('ihlas')).toEqual(['ihlas']);
    expect(ilk('şükür')).toEqual(['nimet-ve-sukur']);
    expect(ilk('kalp ebede pencere')).toEqual(['kalp-ebede-penceredir']);
    expect(ilk('dünya misafirhane', 2).sort()).toEqual(['dunya-misafirhanesi', 'kisa-omur-cok-vazife']);
    expect(ilk("Allah'ı tanımak")).toEqual(['fenler-haliki-tanittirir']);
    expect(ilk('hastalık', 3).sort()).toEqual(['hastaligin-ikazi', 'hastaya-teselli', 'kimsesiz-hastaya']);
    expect(ilk('namazın faydası', 4).every((id) => videolar.find((v) => v.id === id)!.etiketler.includes('Namaz'))).toBe(true);
  });

  it('her sonucun metinden kesiti var; kesit sorunun kelimelerini vurgular ve kısadır', () => {
    for (const q of ['ölüm', 'cennet', 'ömür kısa', 'muhabbet']) {
      const s = ara(q, videolar, metinler);
      expect(s.length, q).toBeGreaterThan(0);
      for (const x of s) {
        expect(x.kesit, `${q} ${x.video.id}`).not.toBeNull();
        expect(x.kesit!.map((p) => p.metin).join('').split(/\s+/).length).toBeLessThanOrEqual(28);
      }
      expect(s[0].kesit!.some((p) => p.vurgu), q).toBe(true);
    }
  });

  it('inceleme örnekleri: "zaman" bulunur, kısa fiil kökü ilgisiz kelimeyi bulmaz, cümle ortasındaki kesit "…" ile başlar', () => {
    expect(ara('zaman', videolar, metinler).length).toBeGreaterThanOrEqual(3);
    expect(ilk('ne zaman', 3)).toContain('namaz-ve-nefis');
    expect(ara('parmak', videolar, metinler)).toEqual([]);
    const vurgular = (q: string) => ara(q, videolar, metinler).flatMap((s) => s.kesit?.filter((p) => p.vurgu).map((p) => p.metin) ?? []);
    expect(vurgular('bilmek').some((w) => /^billah/i.test(w))).toBe(false);
    expect(vurgular('sevmek').some((w) => /^sevap/i.test(w))).toBe(false);
    expect(ilk('girmek')).toEqual(['enbiya-ve-evliyaya-muhabbet']);
    expect(vurgular('vermek')).toContain('vermiyor');
    expect(vurgular('katmak').some((w) => /^kad/i.test(w))).toBe(false);
    expect(vurgular('sapmak').some((w) => /^sab/i.test(w))).toBe(false);
    expect(vurgular('gayret')).toEqual(['gayret']);
    for (const q of ['valide', 'ruhu', 'şefkat', 'ölüm', 'hastalık', 'şükür']) {
      for (const x of ara(q, videolar, metinler)) {
        const yazi = x.kesit?.map((p) => p.metin).join('') ?? '';
        // küçük harfle (cümle ortasından) başlayan kesit "…" ile başlar
        expect(/^\p{Ll}/u.test(yazi), `${q} ${x.video.id}: ${yazi}`).toBe(false);
      }
    }
  });
});

describe.skipIf(ILKI_EKSIK)('Kenz araması: bütün metin kelimeleri', () => {
  it('metninde aranan kelimenin kendisi geçen her sonucun kesitinde vurgu var; kesit en çok 28 kelime', () => {
    const kelimeleri = new Map(
      videolar.map((v) => [v.id, new Set((metinler[v.id] ?? []).filter((b) => !b.arapca).flatMap((b) => sadelestir(b.metin).match(/[\p{L}\p{N}]+/gu) ?? []))]),
    );
    const sorgular = [...new Set([...kelimeleri.values()].flatMap((k) => [...k]))].filter((w) => w.length >= 3 && sorguKelimeleri(w).length === 1);
    expect(sorgular.length).toBeGreaterThan(1000);
    const eksik: string[] = [];
    for (const q of sorgular) {
      for (const x of ara(q, videolar, metinler)) {
        const kesit = x.kesit ?? [];
        expect(kesit.map((p) => p.metin).join('').split(/\s+/).length).toBeLessThanOrEqual(28);
        if (kelimeleri.get(x.video.id)!.has(q) && !kesit.some((p) => p.vurgu)) eksik.push(`${q} → ${x.video.id}`);
      }
    }
    expect(eksik).toEqual([]);
  }, 60_000);
});

describe('KONULAR', () => {
  it('kullanıcının listesindeki 37 konu, her biri bir kez', () => {
    expect(KONULAR).toHaveLength(37);
    expect(new Set(KONULAR).size).toBe(KONULAR.length);
    expect(KONULAR.every((k) => k === k.trim() && !k.startsWith('#') && !k.includes('’'))).toBe(true);
  });
});

describe('sureYazisi', () => {
  it('dakika:saniye', () => {
    expect(sureYazisi(134)).toBe('2:14');
    expect(sureYazisi(125.7)).toBe('2:06');
    expect(sureYazisi(9)).toBe('0:09');
  });
});

describe('etiketYazisi / menbaYazisi', () => {
  it('etiketleri ve kaynağı yazar', () => {
    expect(etiketYazisi(['İhlas', 'Hamd ve şükür', "Kur'an'a iman"])).toBe("#İhlas · #Hamd ve şükür · #Kur'an'a iman");
    expect(etiketYazisi(['Dua'])).toBe('#Dua');
    expect(menbaYazisi({ kitap: 'Sözler', bolum: 'On Dokuzuncu Söz' })).toBe('Sözler, On Dokuzuncu Söz');
    expect(menbaYazisi({ kitap: 'Şuâlar', bolum: 'On Birinci Şuâ', kisim: 'Altıncı Mesele', sayfa: 203 })).toBe('Şuâlar, On Birinci Şuâ, Altıncı Mesele, 203. sayfa');
  });
});

describe('tipografik', () => {
  it('ekranda düz kesme işareti yerine tipografik olanı', () => {
    expect(tipografik("Ahlâk Mu'cizesi")).toBe('Ahlâk Mu’cizesi');
    expect(tipografik("Lem'alar, 64. sayfa")).toBe('Lem’alar, 64. sayfa');
    expect(tipografik('Sözler')).toBe('Sözler');
  });
});

describe('paylaşım sayfası', () => {
  const v = { ...ornek({ baslik: 'Ahlâk "Mu\'cizesi" <b>', sayfa: 230 }), id: 'ahlak', sure: 126 } as Parameters<typeof paylasimSayfasi>[1];
  const html = paylasimSayfasi('https://ornek.com/A/', v);

  it('önizleme etiketleri tam adreslerle', () => {
    expect(paylasimAdresi('https://ornek.com/A/', 'ahlak')).toBe('https://ornek.com/A/v/ahlak/');
    expect(html).toContain('<link rel="canonical" href="https://ornek.com/A/v/ahlak/" />');
    expect(html).toContain('<meta property="og:image" content="https://ornek.com/A/v/bir-o.jpg" />');
    expect(html).toContain('<meta property="og:video" content="https://ornek.com/A/v/bir.mp4" />');
    expect(html).toContain('Menba: Sözler, On Dokuzuncu Söz, 230. sayfa · #Resulullah’a iman · #Tefekkür mesleği');
  });

  it('başlıktaki özel karakterler kaçırılır', () => {
    expect(html).toContain('<title>Ahlâk &quot;Mu’cizesi&quot; &lt;b&gt; · Nur-u Hakikat</title>');
    expect(html).not.toContain('<b>');
  });

  it('uygulamadaki videoya göreli adresle yönlendirir', () => {
    expect(html).toContain('location.replace("../../#/oku/ahlak");');
    // (betik çalışmayan tarayıcıda)
    expect(html).toContain('<noscript><meta http-equiv="refresh" content="0; url=../../#/oku/ahlak" /></noscript>');
  });
});

describe('404 sayfası', () => {
  it('her derinlikte açılır: adresleri sitenin kökünden başlar', () => {
    const adresler = [...bulunamadiSayfasi('https://ornek.com/A/').matchAll(/(?:href|src)="([^"]+)"/g)].map((m) => m[1]);
    expect(adresler).toEqual(['/A/icons/favicon.ico', '/A/icons/icon-192.png', '/A/']);
    expect(bulunamadiSayfasi('https://ornek.com/')).toContain('<a href="/">Ana ekranı aç</a>');
  });
});
