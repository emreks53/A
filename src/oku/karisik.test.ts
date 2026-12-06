import { describe, expect, it } from 'vitest';
import { HIZLAR, hizYazisi } from './hiz';
import { karisik } from './ortak';

/** Tekrarlanabilir sözde rastgele sayılar (mulberry32) */
function tohumlu(tohum: number): () => number {
  let a = tohum >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

describe('karisik (Oku akışının sırası)', () => {
  it('her öğe bir kez: listenin bir permütasyonu; liste değişmez', () => {
    const liste = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i'];
    const kopya = [...liste];
    const r = tohumlu(7);
    for (let n = 0; n < 50; n++) {
      const s = karisik(liste, r);
      expect(s).toHaveLength(liste.length);
      expect([...s].sort()).toEqual(liste);
    }
    expect(liste).toEqual(kopya);
  });

  it('boş ve tek öğeli liste', () => {
    expect(karisik([])).toEqual([]);
    expect(karisik(['a'])).toEqual(['a']);
  });

  it('rastgele hep 1e yakınsa sıra değişmez, hep 0 ise bilinen sıra', () => {
    expect(karisik([1, 2, 3, 4], () => 0.999999)).toEqual([1, 2, 3, 4]);
    // i = 3: 4 ↔ 1 → [4,2,3,1]; i = 2: 3 ↔ 4 → [3,2,4,1]; i = 1: 2 ↔ 3 → [2,3,4,1]
    expect(karisik([1, 2, 3, 4], () => 0)).toEqual([2, 3, 4, 1]);
  });

  it('sözleşme dışı 1 döndüren kaynakta da dizinin dışına çıkmaz', () => {
    expect(karisik([1, 2, 3], () => 1)).toEqual([1, 2, 3]);
  });

  it('bütün sıralar aşağı yukarı eşit sıklıkta (yanlı karıştırma yok)', () => {
    const r = tohumlu(42);
    const sayac = new Map<string, number>();
    const N = 60000;
    for (let n = 0; n < N; n++) {
      const k = karisik(['a', 'b', 'c'], r).join('');
      sayac.set(k, (sayac.get(k) ?? 0) + 1);
    }
    expect(sayac.size).toBe(6);
    for (const adet of sayac.values()) expect(Math.abs(adet - N / 6)).toBeLessThan((N / 6) * 0.05);
  });

  it('ilk video da her videodan eşit sıklıkta seçilir', () => {
    const r = tohumlu(3);
    const liste = Array.from({ length: 9 }, (_, i) => i);
    const ilk = new Array(9).fill(0);
    const N = 45000;
    for (let n = 0; n < N; n++) ilk[karisik(liste, r)[0]]++;
    for (const adet of ilk) expect(Math.abs(adet - N / 9)).toBeLessThan((N / 9) * 0.06);
  });
});

describe('oynatma hızı', () => {
  it('seçenekler yavaştan hızlıya; Normal ortada', () => {
    expect([...HIZLAR]).toEqual([0.5, 0.75, 1, 1.25, 1.5]);
  });

  it('Türkçe ondalık virgülüyle yazılır', () => {
    expect(HIZLAR.map(hizYazisi)).toEqual(['0,5×', '0,75×', 'Normal', '1,25×', '1,5×']);
  });
});
