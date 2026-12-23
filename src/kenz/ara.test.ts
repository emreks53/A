import { describe, expect, it } from 'vitest';
import type { Video } from '../oku/ortak';
import { ara, type Metinler } from './ara';
import { sadelestir, sorguKelimeleri } from './kelime';

const video = (id: string, baslik: string, etiketler: string[], kitap = 'Sözler', bolum = 'Yirmi Birinci Söz'): Video => ({
  id,
  baslik,
  kitap,
  bolum,
  etiketler,
  sure: 60,
  video: `videolar/${id}.mp4`,
  kapak: `videolar/${id}-kapak.jpg`,
  onizleme: `videolar/${id}-onizleme.jpg`,
});

const VIDEOLAR = [
  video('namaz', "Yirmi Birinci Söz'den", ['Namaz ve ibadet']),
  video('sukur', "Otuzuncu Lem'a'dan", ['Hamd ve şükür'], "Lem'alar", "Otuzuncu Lem'a"),
  video('kalp', "Habbe'den", ['Kalp ve Kalbî hayat'], 'Mesnevî-i Nûriye', 'Habbe'),
];

const METINLER: Metinler = {
  namaz: [
    { t: 0, metin: 'بِسْمِ اللّٰهِ', arapca: true },
    { t: 2.5, metin: 'Ey nefis! Namazın ne kadar kıymettar bir iş olduğunu anlamak istersen şu hikâyeye bak.' },
    { t: 9, metin: 'Namaz, kalbin ve ruhun gıdasıdır; beş vakit namaz hayat suyudur.' },
  ],
  sukur: [
    { t: 0, metin: 'Rızık, şükür ile artar.' },
    { t: 4, metin: 'Nimetin şükrünü eda etmek, nimetin içinde Mün’imi görmektir.' },
  ],
  kalp: [{ t: 1, metin: 'Demek kalp ebedü’l-âbâda müteveccihen açılmış bir penceredir; kalbin istediği bakidir.' }],
};

describe('sadeleştirme ve sorgu', () => {
  it('Türkçe harfler, şapkalar ve kesme işareti katlanır', () => {
    expect(sadelestir('Kur’an’ın Şükrü İLİM ışık Âhiret')).toBe('kuranin sukru ilim isik ahiret');
  });
  it('durak kelimeleri atılır, tekrar edenler bir kez', () => {
    expect(sorguKelimeleri('Namaz neden önemli? Namaz nedir')).toEqual(['namaz', 'onemli']);
    expect(sorguKelimeleri('ne ve bu')).toEqual([]);
  });
});

describe('ara', () => {
  it('boş sorgu sonuç vermez', () => {
    expect(ara('  ', VIDEOLAR, METINLER)).toEqual([]);
  });

  it('konu, başlık ve metinde arar; konuda geçen önce gelir', () => {
    const s = ara('namaz', VIDEOLAR, METINLER);
    expect(s.map((x) => x.video.id)).toEqual(['namaz']);
    expect(s[0].saniye).toBe(2.5);
  });

  it('Türkçe harfsiz yazılan ve ekli biçimler bulunur (sukur → şükrünü, namazin → Namaz)', () => {
    expect(ara('sukur', VIDEOLAR, METINLER).map((x) => x.video.id)).toEqual(['sukur']);
    expect(ara('namazın faydası', VIDEOLAR, METINLER)[0].video.id).toBe('namaz');
    const kesit = ara('şükür', VIDEOLAR, METINLER)[0].kesit!;
    const vurgulu = kesit.filter((p) => p.vurgu).map((p) => p.metin);
    expect(vurgulu).toEqual(['şükür', 'şükrünü']);
  });

  it('sondaki yumuşama tanınır (kalp → kalbin) ve kesit Arapça satırı atlar', () => {
    const s = ara('kalp', VIDEOLAR, METINLER);
    expect(s[0].video.id).toBe('kalp');
    expect(s[0].kesit!.filter((p) => p.vurgu).map((p) => p.metin)).toEqual(['kalp', 'kalbin']);
    const n = ara('hayat suyu', VIDEOLAR, METINLER)[0];
    expect(n.video.id).toBe('namaz');
    expect(n.kesit!.map((p) => p.metin).join('')).not.toMatch(/[؀-ۿ]/);
  });

  it('kesit en alakalı yerdendir; devamı varsa "…" ile biter, vurgular (noktalamasız) sorgu kelimeleridir', () => {
    const uzun: Metinler = {
      namaz: [
        { t: 0, metin: Array.from({ length: 40 }, (_, i) => `kelime${i}`).join(' ') + '.' },
        { t: 30, metin: 'Burada namaz ve ibadet birlikte anlatılır, sonra başka şeyler gelir ve uzar gider durmadan devam eder.' },
        { t: 40, metin: Array.from({ length: 30 }, (_, i) => `son${i}`).join(' ') },
      ],
    };
    const s = ara('namaz ibadet', [VIDEOLAR[0]], uzun)[0];
    const yazi = s.kesit!.map((p) => p.metin).join('');
    expect(yazi.startsWith('Burada namaz ve ibadet')).toBe(true);
    // (bölünmez boşluk: "…" tek başına alt satıra düşmez)
    expect(yazi.endsWith('\u00a0…')).toBe(true);
    expect(s.saniye).toBe(30);
    expect(s.kesit!.filter((p) => p.vurgu).map((p) => p.metin)).toEqual(['namaz', 'ibadet']);
  });

  it('ekli soru gövdesiyle de arar; tireli birleşik kelimenin parçaları ayrı; mastar fiil kökünü bulur', () => {
    const m: Metinler = {
      namaz: [{ t: 0, metin: 'Bu dünya dârü’l-hikmettir. Ona bir pençe uzattı; Hâlık’ı tanıttırıyorlar.' }],
    };
    const v = [VIDEOLAR[0]];
    const vurgu = (q: string) => ara(q, v, m)[0]?.kesit?.filter((p) => p.vurgu).map((p) => p.metin) ?? [];
    expect(vurgu('hikmet')).toEqual(['dârü’l-hikmettir']);
    expect(vurgu('hikmeti')).toEqual(['dârü’l-hikmettir']);
    expect(vurgu('dünyada')).toEqual(['dünya']);
    expect(vurgu('tanımak')).toEqual(['tanıttırıyorlar']);
    // "re" ek değil: "pencere" "pençe"yi bulmaz
    expect(ara('pencere', v, m)).toEqual([]);
  });

  it('"ne zaman" sorusundaki "zaman" aranır', () => {
    const m: Metinler = { namaz: [{ t: 0, metin: 'Her zaman namaz kılınır.' }] };
    expect(sorguKelimeleri('ne zaman')).toEqual(['zaman']);
    expect(ara('zaman', [VIDEOLAR[0]], m).map((x) => x.video.id)).toEqual(['namaz']);
  });

  it('üç harfli fiil kökü yalnız fiil ekiyle eşleşir (bilmek → bilir, bilgi; billah, bile, sevap, arasında değil)', () => {
    const m: Metinler = {
      namaz: [{ t: 0, metin: 'Billah, bile bile sevap işler; arasında fark yok. Bilir, biliyor, bilgisi var; sevgi ve sevdi. Gidiyor, gitti. Okur, okuyor.' }],
    };
    const v = [VIDEOLAR[0]];
    const vurgu = (q: string) => ara(q, v, m)[0]?.kesit?.filter((p) => p.vurgu).map((p) => p.metin) ?? [];
    expect(vurgu('bilmek')).toEqual(['Bilir', 'biliyor', 'bilgisi']);
    expect(vurgu('sevmek')).toEqual(['sevgi', 'sevdi']);
    expect(vurgu('gitmek')).toEqual(['Gidiyor', 'gitti']);
    expect(vurgu('okumak')).toEqual(['Okur', 'okuyor']);
    expect(ara('aramak', v, m)).toEqual([]);
    expect(ara('parmak', v, { namaz: [{ t: 0, metin: 'Parlak para.' }] })).toEqual([]);
    // olumsuz, yeterlik, istek biçimleri de
    const b: Metinler = { namaz: [{ t: 0, metin: 'Bilmiyor, bilebilir, bilemez, bilemiyor, bilelim, bilsinler. Okumuyor, okusun; arasını.' }] };
    const vb = (q: string) => ara(q, v, b)[0]?.kesit?.filter((p) => p.vurgu).map((p) => p.metin) ?? [];
    expect(vb('bilmek')).toEqual(['Bilmiyor', 'bilebilir', 'bilemez', 'bilemiyor', 'bilelim', 'bilsinler']);
    expect(vb('okumak')).toEqual(['Okumuyor', 'okusun']);
    expect(ara('aramak', v, b)).toEqual([]);
    expect(ara('kalmak', v, { namaz: [{ t: 0, metin: 'Kaleme aldı.' }] })).toEqual([]);
    // yalnız yumuşayan fiiller yumuşar (git → gidiyor; sap → "sabır", kat → "kadar" değil)
    expect(ara('sapmak', v, { namaz: [{ t: 0, metin: 'Sabır ve sabrın.' }] })).toEqual([]);
    expect(ara('katmak', v, { namaz: [{ t: 0, metin: 'Akşama kadar.' }] })).toEqual([]);
  });

  it('kesit cümle ortasından başlıyorsa başta "…" var; cümle başından başlıyorsa yok', () => {
    const v = [VIDEOLAR[0]];
    const yazi = (m: Metinler, q: string) => ara(q, v, m)[0].kesit!.map((p) => p.metin).join('');
    const uzunOn = Array.from({ length: 30 }, (_, i) => `kelime${i}`).join(' ');
    // önceki altyazı satırı cümleyi bitirmiyor: kesit yeni satırdan başlasa da cümle ortasıdır
    expect(yazi({ namaz: [{ t: 0, metin: uzunOn }, { t: 9, metin: 've umum validelerde dercedilmiştir.' }] }, 'valide')).toMatch(/^… /);
    // önceki cümle bitti: "…" yok, kesit yeni cümleyle başlar
    expect(yazi({ namaz: [{ t: 0, metin: `${uzunOn}. Namaz kılınır` }] }, 'namaz')).toMatch(/^Namaz kılınır$/);
  });

  it('metnin sonundaki eşleşme cümle başına oturtulurken kesitin dışına düşmez', () => {
    const a = Array.from({ length: 30 }, (_, i) => `a${i}`).join(' ');
    const b = Array.from({ length: 9 }, (_, i) => `b${i}`).join(' ');
    const c = Array.from({ length: 15 }, (_, i) => `c${i}`).join(' ');
    const m: Metinler = { namaz: [{ t: 0, metin: `${a} bitti.` }, { t: 5, metin: `Yeni ${b},` }, { t: 9, metin: `${c} hedef son mu?` }] };
    const s = ara('hedef', [VIDEOLAR[0]], m)[0];
    expect(s.kesit!.filter((p) => p.vurgu).map((p) => p.metin)).toEqual(['hedef']);
    expect(s.kesit!.map((p) => p.metin).join('').split(/\s+/).length).toBeLessThanOrEqual(26);
  });

  it('metni olmayan video da konusu ya da başlığıyla bulunur (kesitsiz)', () => {
    const s = ara('habbe', VIDEOLAR, {});
    expect(s.map((x) => [x.video.id, x.kesit])).toEqual([['kalp', null]]);
  });

  it('çok kelimeli soruda daha çok kelimeyi karşılayan önce gelir, çok eksik olan elenir', () => {
    const s = ara('nimet şükür rızık', VIDEOLAR, METINLER);
    expect(s.map((x) => x.video.id)).toEqual(['sukur']);
  });

  it('metinde aynen geçen söz önce gelir (şapkasız, tiresiz, son kelimesi yarım yazılsa da); kesit o sözden başlar', () => {
    const m: Metinler = {
      namaz: [{ t: 0, metin: 'Nazar, dikkat ve rahmet; nazar, rahmet, nazar, rahmet.' }],
      kalp: [{ t: 0, metin: `${Array.from({ length: 40 }, (_, i) => `kelime${i}`).join(' ')}. Onun nazar-ı rahmetini sana celbeder.` }],
    };
    for (const q of ['nazar-ı rahmetini', 'nazari rahmet', 'nazarı rahmeti']) {
      const s = ara(q, VIDEOLAR, m);
      expect(s[0].video.id, q).toBe('kalp');
      expect(s[0].kesit!.filter((p) => p.vurgu).map((p) => p.metin), q).toEqual(['nazar-ı', 'rahmetini']);
    }
    // sözün içindeki bağ kelimesi de vurgulanır
    expect(ara('dikkat ve rahmet', VIDEOLAR, m)[0].kesit!.filter((p) => p.vurgu).map((p) => p.metin)).toContain('ve');
  });

  it('yalnız bölüm adı yazılınca o bölümün videoları; videosu yoksa sonuç yok', () => {
    expect(ara('21. söz', VIDEOLAR, METINLER).map((x) => x.video.id)).toEqual(['namaz']);
    expect(ara('otuzuncu lema', VIDEOLAR, METINLER).map((x) => x.video.id)).toEqual(['sukur']);
    expect(ara('1. söz', VIDEOLAR, METINLER)).toEqual([]);
  });

  it('metinde olmayan konunun yanındaki fiil ya da genel söz sonuç getirmez', () => {
    const m: Metinler = { namaz: [{ t: 0, metin: 'Lezzet almak için gelmedi; her gece gitmek ister.' }] };
    expect(ara('abdest almak', VIDEOLAR, m)).toEqual([]);
    expect(ara('kadir gecesi', VIDEOLAR, m)).toEqual([]);
    expect(ara('almak', VIDEOLAR, m).map((x) => x.video.id)).toEqual(['namaz']);
  });

  it('fiil ya da genel söz, yanında videoları ayırt eden başka kelime varken sonuç getirmez', () => {
    const m: Metinler = {
      namaz: [{ t: 0, metin: 'Namaz büyük bir iştir.' }],
      sukur: [{ t: 0, metin: 'Bunu düşünmek gerektir.' }],
      kalp: [{ t: 0, metin: 'Büyük bir penceredir.' }],
    };
    const bul = (q: string) => ara(q, VIDEOLAR, m).map((x) => x.video.id);
    expect(bul('namazı düşünmek')).toEqual(['namaz']);
    expect(bul('büyük namaz')).toEqual(['namaz']);
    // çok videoda geçen konunun yanında fiil o konuyu elemez: ikisi de getirir, ikisi birden geçen önce
    const cok: Metinler = {
      namaz: [{ t: 0, metin: 'İman bir nurdur.' }],
      sukur: [{ t: 0, metin: 'İmanı kurtarmak gerektir.' }],
      kalp: [{ t: 0, metin: 'İman bir penceredir.' }],
    };
    expect(ara('imanı kurtarmak', VIDEOLAR, cok).map((x) => x.video.id)).toEqual(['sukur', 'namaz', 'kalp']);
    // yalnız onlar yazıldıysa onlar aranır
    expect(bul('düşünmek')).toEqual(['sukur']);
    expect(bul('büyük').sort()).toEqual(['kalp', 'namaz']);
  });

  it('yalnız eserin ya da müellifinin adı yazılınca bütün videolar, metinlerinin başıyla', () => {
    const s = ara('Bediüzzaman Said Nursi', VIDEOLAR, METINLER);
    expect(s.map((x) => x.video.id)).toEqual(VIDEOLAR.map((v) => v.id));
    expect(s[1].kesit).toEqual([{ metin: 'Rızık, şükür ile artar. Nimetin şükrünü eda etmek, nimetin içinde Mün’imi görmektir.', vurgu: false }]);
    expect(ara('risale-i nur', VIDEOLAR, {}).map((x) => x.kesit)).toEqual([null, null, null]);
  });

  it('yazılmakta olan son kelime yarımken de sonuç gelir; tek harf yanlışı düzeltilir', () => {
    expect(ara('nam', VIDEOLAR, METINLER)[0].video.id).toBe('namaz');
    expect(ara('şükü', VIDEOLAR, METINLER)[0].video.id).toBe('sukur');
    expect(ara('nmaaz', VIDEOLAR, METINLER)[0].video.id).toBe('namaz');
  });
});
