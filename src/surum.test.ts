import { describe, expect, it } from 'vitest';
import { DENETIM_ARASI, surumIzleyici, YENILEME_ARASI } from './surum';

/** Sahte ortam: zaman, görünürlük ve meşguliyet denemede elle değişir */
function kur() {
  const d = { simdi: 10_000_000, gizli: false, mesgul: false, yenileme: 0, denetim: 0, son: 0 };
  const i = surumIzleyici({
    mesgul: () => d.mesgul,
    gizli: () => d.gizli,
    yenile: () => d.yenileme++,
    simdi: () => d.simdi,
    sonYenileme: { oku: () => d.son, yaz: (z) => (d.son = z) },
    denetle: () => d.denetim++,
  });
  const gizle = () => ((d.gizli = true), i.gorunurlukDegisti());
  const goster = () => ((d.gizli = false), i.gorunurlukDegisti());
  return { d, i, gizle, goster };
}

describe('yeni sürüm', () => {
  it('yeni açılmış, dokunulmamış sayfada hemen gelir', () => {
    const { d, i } = kur();
    i.hazir();
    expect(d.yenileme).toBe(1);
  });

  it('dokunulduysa ekrandayken yenilenmez, arka plana geçince yenilenir', () => {
    const { d, i, gizle } = kur();
    i.dokunuldu();
    i.hazir();
    expect(d.yenileme).toBe(0);
    gizle();
    expect(d.yenileme).toBe(1);
  });

  it('video, kitap, açık sayfa ya da yazılmış arama varken hiç yenilenmez; iş bitince arka planda yenilenir', () => {
    const { d, i, gizle, goster } = kur();
    d.mesgul = true;
    i.hazir();
    gizle();
    goster();
    expect(d.yenileme).toBe(0);
    d.mesgul = false;
    i.dokunuldu();
    gizle();
    expect(d.yenileme).toBe(1);
  });

  it('yeni sürüm yokken hiçbir şey yenilenmez', () => {
    const { d, gizle, goster } = kur();
    gizle();
    goster();
    expect(d.yenileme).toBe(0);
  });

  it('sunucular bir eski bir yeni sürüm verse de üst üste yenilenmez', () => {
    const { d, i } = kur();
    i.hazir();
    i.hazir();
    expect(d.yenileme).toBe(1);
    d.simdi += YENILEME_ARASI;
    i.hazir();
    expect(d.yenileme).toBe(2);
  });

  it('uzun süre sonra geri gelince yeni sürüme bakar, sık geçişlerde bakmaz', () => {
    const { d, gizle, goster } = kur();
    gizle();
    goster();
    expect(d.denetim).toBe(0);
    d.simdi += DENETIM_ARASI;
    gizle();
    expect(d.denetim).toBe(0);
    goster();
    goster();
    expect(d.denetim).toBe(1);
  });
});
