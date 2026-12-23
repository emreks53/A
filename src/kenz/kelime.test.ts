import { describe, expect, it } from 'vitest';
import {
  coz,
  eslesme,
  gecenAd,
  konuKelimesi,
  sadelestir,
  sorguKelimeleri,
  tamamla,
  yalnizBolumAdi,
  yanSoz,
  yazilanlar,
  yazilislar,
  yazimiDuzelt,
} from './kelime';

/** Aranan kelime metindeki kelimeyi bulur mu (ikisi de katlanmış) */
const bulur = (aranan: string, w: string) => eslesme(coz(aranan), w) > 0;
/** Türkçe harfleriyle yazılan kelime metindeki kelimeyi bulur mu */
const yazincaBulur = (yazilan: string, w: string) => eslesme(coz(sadelestir(yazilan), yazilan), w) > 0;

describe('yazılan sorunun kelimeleri', () => {
  it('ölmek fiilinin biçimleri "ölüm" sayılır; "olmak" ve "ölçü" sayılmaz', () => {
    expect(sorguKelimeleri('Ölünce ne olacak')).toEqual(['olum']);
    expect(sorguKelimeleri('öldükten sonra')).toEqual(['olum']);
    expect(sorguKelimeleri('olunca')).toEqual([]);
    expect(sorguKelimeleri('ölçü')).toEqual(['olcu']);
  });

  it('"mahşer günü"nde "günü", "ölümsüz"de "ölüm" aranmaz; "dünya sevgisi" dünyayı kalben terk etmeyi de arar', () => {
    expect(sorguKelimeleri('mahşer günü')).toEqual(['mahser']);
    expect(sorguKelimeleri('ahiret gününe iman')).toEqual(['ahiret', 'iman']);
    for (const [q, k] of [['bugünün kıymeti', 'bugunun'], ['her gününü bil', 'gununu'], ['günü yaşamak', 'gunu']]) expect(sorguKelimeleri(q), q).toContain(k);
    expect(sorguKelimeleri('ölümsüzlük')).toEqual(['sonsuz']);
    expect(sorguKelimeleri('dünya sevgisi')).toEqual(['dunya', 'kalben', 'sevgisi']);
  });

  it('Türkçe harfleriyle yazıldığı hâli de bilinir; büyük I i sayılır', () => {
    expect([...yazilislar('Açısı Kur’an’ın hâli')]).toEqual([['acisi', 'açısı'], ['kuranin', 'kuranın'], ['hali', 'hali']]);
    expect(yazilislar('Iman').get('iman')).toBe('iman');
  });

  it('bölüm numarası rakamla, noktasız, ekli ya da bitişik yazılabilir', () => {
    for (const q of ['21. söz', '21.söz', '21 söz', "21'inci söz", '21 inci söz', 'yirmibirinci söz', 'Yirmi Birinci Söz']) expect(yazilanlar(q).slice(0, 3), q).toEqual(['yirmi', 'birinci', 'soz']);
    expect(yazilanlar('30. lema')).toEqual(['otuzuncu', 'lema']);
    expect(yazilanlar('3. deva')).toEqual(['ucuncu', 'deva']);
    // yalnız bölüm adından önceki sayı
    expect(yazilanlar('5 vakit namaz')).toEqual(['5', 'vakit', 'namaz']);
  });

  it('bölüm adı: yalnız o mu yazıldı, hangisi geçiyor ("yirmi beşinci söz"de Beşinci Söz geçmez)', () => {
    expect(yalnizBolumAdi(yazilanlar('25. lema'))).toBe(true);
    expect(yalnizBolumAdi(yazilanlar('üçüncü devası'))).toBe(true);
    expect(yalnizBolumAdi(yazilanlar('üçüncü söz namaz'))).toBe(false);
    expect(gecenAd(yazilanlar('yirmi beşinci sözden'), 'Beşinci Söz')).toBe(0);
    expect(gecenAd(yazilanlar('yirmi beşinci sözden'), 'Yirmi Beşinci Söz')).toBeGreaterThan(0);
  });
});

describe('kelimelerin eşleşmesi', () => {
  it('ekler iki yönde: metinde ekli geçen, soruda ekli yazılan', () => {
    for (const [a, w] of [
      ['namaz', 'namazin'],
      ['namazimi', 'namaz'],
      ['hastaligim', 'hastalik'],
      ['hastayim', 'hasta'],
      ['korkuyorum', 'korkusundan'],
      ['sukur', 'sukrunu'],
      ['omrum', 'omur'],
      ['kalp', 'kalbin'],
      ['sirri', 'sir'],
    ])
      expect(bulur(a, w), `${a} → ${w}`).toBe(true);
  });

  it('kısa kelime başka kelimenin başında, yokluk eki alan kelimede aranmaz', () => {
    for (const [a, w] of [
      ['gaye', 'gayet'],
      ['fen', 'fena'],
      ['bes', 'beseriyet'],
      ['saat', 'saadet'],
      ['fayda', 'faydasiz'],
      ['pencere', 'pence'],
      ['deva', 'devam'],
      ['ilac', 'devamli'],
      ['kadinin', 'kadim'],
    ])
      expect(bulur(a, w), `${a} → ${w}`).toBe(false);
  });

  it('ek atarken bilinen kelimede durulur; kısa köke yalnız kendi ekiyle inilir', () => {
    for (const [a, w] of [
      ['aşkın', 'muhabbet'],
      ['acılar', 'elemleri'],
      ['ruhlar', 'ruhunu'],
      ['günler', 'gun'],
      ['annemi', 'validelerin'],
      ['kalbimi', 'kalpleri'],
      ['çocuğum', 'evlatlarina'],
      ['gönlümü', 'kalbin'],
      ['işim', 'maiset'],
    ])
      expect(yazincaBulur(a, w), `${a} → ${w}`).toBe(true);
    for (const [a, w] of [
      ['şeytanın', 'seyde'],
      ['saadete', 'saatini'],
      ['talebeler', 'talep'],
      ['yarını', 'yarim'],
      ['kültür', 'abdi'],
      ['kullanım', 'abdi'],
      ['fena', 'bilim'],
      ['güneş', 'gunun'],
      // Türkçe harfi başka olan kelime başka kelimedir
      ['açı', 'elemleri'],
      ['bakım', 'baki'],
      ['işim', 'isimleri'],
      ['isim', 'maiset'],
      ['kül', 'abdi'],
    ])
      expect(yazincaBulur(a, w), `${a} → ${w}`).toBe(false);
    // harfsiz yazılan da bulunur
    expect(yazincaBulur('acilar', 'elemleri')).toBe(true);
    expect(yazincaBulur('cocugum', 'evlatlarina')).toBe(true);
  });

  it('günlük söz Risale-i Nur\'daki karşılığıyla aranır; "=" satırında kendisi aranmaz', () => {
    for (const [a, w] of [
      ['mutluluk', 'saadetine'],
      ['para', 'maiset'],
      ['kardeslik', 'uhuvvet'],
      ['yaslilik', 'ihtiyarliktan'],
      ['seviyorum', 'muhabbet'],
      ['evren', 'kainatin'],
      ['kibirli', 'gururu'],
      ['kul', 'abdi'],
    ])
      expect(bulur(a, w), `${a} → ${w}`).toBe(true);
    expect(bulur('yalniz', 'yalniz')).toBe(false);
    expect(bulur('yalniz', 'kimsesizlikte')).toBe(true);
    expect(bulur('mutlu', 'mutlak')).toBe(false);
  });

  it('günlük söz fiilse hangi eki alırsa alsın karşılığıyla aranır', () => {
    for (const [a, w] of [
      ['kaybetmek', 'firaki'],
      ['kaybettiğim', 'firaki'],
      ['kaybedince', 'firaki'],
      ['özlüyorum', 'firaki'],
      ['yaşlanmaktan', 'ihtiyarliktan'],
      ['inanmaya', 'imandadir'],
      ['dirileceğiz', 'hasre'],
      ['üşenmek', 'tembellik'],
      ['üzülme', 'teselli'],
    ])
      expect(yazincaBulur(a, w), `${a} → ${w}`).toBe(true);
  });

  it('yan söz: tek başına konu anlatmayan fiil ve genel söz', () => {
    for (const k of ['almak', 'gitmek', 'verilmiyor', 'tabiri', 'gecesi', 'gorevi', 'buyuk']) expect(yanSoz(coz(k)), k).toBe(true);
    for (const k of ['namaz', 'sevmek', 'seviyorum', 'iman', 'hastalik', 'gunun']) expect(yanSoz(coz(k)), k).toBe(false);
  });

  it('konu listesindeki kelime (videosu olmasa da)', () => {
    expect(konuKelimesi(coz('kadere'))).toBe(true);
    expect(konuKelimesi(coz('abdest'))).toBe(false);
  });
});

describe('yarım ve yanlış yazılan kelime', () => {
  it('yarım kelime bilinen bir kelimenin başıysa o kelimeler; değilse beşinci harften sonra metindekiler', () => {
    const nam = tamamla('nam')!;
    expect(eslesme(nam, 'namazin')).toBeGreaterThan(0);
    expect(eslesme(nam, 'namina')).toBe(0);
    expect(eslesme(tamamla('eczan')!, 'eczanesinde')).toBeGreaterThan(0);
    // "hac" "hacet"i, "deli" "delil"i bulmaz
    expect(tamamla('hac')).toBeUndefined();
    expect(tamamla('deli')).toBeUndefined();
    // "kul" "kulluk"un başıdır, "kül" değildir
    expect(tamamla('kul')).toBeDefined();
    expect(tamamla('kul', 'kül')).toBeUndefined();
  });

  it('tek harf yanlışı bilinen kelimeye düzeltilir (eksik, fazla, yanlış, yer değiştirmiş); doğru yazılmış kelimeye dokunulmaz', () => {
    expect(yazimiDuzelt('hastalk')).toBe('hastalik');
    expect(yazimiDuzelt('muhhabbet')).toBe('muhabbet');
    expect(yazimiDuzelt('nanaz')).toBe('namaz');
    expect(yazimiDuzelt('nmaaz')).toBe('namaz');
    expect(yazimiDuzelt('tesekur')).toBe('tesekkur');
    expect(yazimiDuzelt('yanliz')).toBe('yalniz');
    for (const k of ['kabir', 'kadar', 'yalan', 'gelin', 'hayal', 'vefa', 'himmet']) expect(yazimiDuzelt(k), k).toBeUndefined();
    // (ekli ya da yalın: gövdesi yeter)
    for (const k of ['duaya', 'imamın', 'imkansız', 'kurbana', 'hayret', 'hazret', 'vahiy', 'konser', 'haftalık', 'insafın', 'davut', 'bilişsel', 'kanserli'])
      expect(yazimiDuzelt(sadelestir(k)), k).toBeUndefined();
  });
});
