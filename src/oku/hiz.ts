// Oku akışında oynatma ayarları: Neşret'in altındaki üç noktaya dokununca açılan sayfa. Üst üste iki satır: "Hız"
// ve altında "Çözünürlük" (her birinin yanında seçili değer); satıra dokununca o ayarın seçenekleri açılır (sol
// üstteki "Ayarlar" geri götürür), seçilince sayfa kapanır. Videoların küçük çözünürlükleri yoksa (telefon
// uygulaması, geliştirme) üç nokta doğrudan hız seçeneklerini açar.
// Seçilen hız akıştaki bütün videolara uygulanır (kaydırınca gelen video da aynı hızla oynar); uygulama yeniden
// açılınca Normal'e döner. Çözünürlük de bütün videolara uygulanır ve cihazda saklanır (akis.ts).

/** Seçilebilen hızlar, yavaştan hızlıya; 1 Normal'dir */
export const HIZLAR = [0.5, 0.75, 1, 1.25, 1.5] as const;

/** 1 → "Normal", 1.25 → "1,25×" (Türkçe ondalık virgülü) */
export function hizYazisi(hiz: number): string {
  return hiz === 1 ? 'Normal' : `${String(hiz).replace('.', ',')}×`;
}

/** 480 → "480p" */
export function cozunurlukYazisi(boy: number): string {
  return `${boy}p`;
}

export type Ayar = 'hiz' | 'cozunurluk';

const SECILI_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5.5 12.5l4.2 4.2 8.8-9.4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';

const ILERI_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9.5 6 6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';

const GERI_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m14.5 6-6 6 6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';

function el<K extends keyof HTMLElementTagNameMap>(etiket: K, sinif?: string, metin?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(etiket);
  if (sinif) e.className = sinif;
  if (metin !== undefined) e.textContent = metin;
  return e;
}

/** Sol üstte "‹ Ayarlar": iki satırlı sayfaya döner (sayfanın kendisine göre konumlu; gövdeyle kaymaz) */
function geriDugmesi(geri: () => void): HTMLButtonElement {
  const d = el('button', 'ayar__geri');
  d.type = 'button';
  d.innerHTML = GERI_SVG;
  d.append(el('span', undefined, 'Ayarlar'));
  d.addEventListener('click', geri);
  return d;
}

/** Alt alta seçenekler, seçili olanın yanında ince bir onay işareti (hız ve çözünürlük için ortak) */
function secenekler<T extends number>(
  ad: string,
  veriAdi: 'hiz' | 'cozunurluk',
  degerler: readonly T[],
  yazi: (d: T) => string,
  secili: number,
  sec: (d: T, dokunusla: boolean) => void,
  geri?: () => void,
): HTMLElement {
  const kap = el('div', 'secim');
  if (geri) kap.append(geriDugmesi(geri));
  const liste = el('div', 'hiz');
  liste.dataset.ayar = veriAdi;
  liste.setAttribute('role', 'group');
  liste.setAttribute('aria-label', ad);
  for (const deger of degerler) {
    const d = el('button', 'hiz__secenek');
    d.type = 'button';
    d.dataset[veriAdi] = String(deger);
    d.setAttribute('aria-pressed', String(deger === secili));
    const isaret = el('span', 'hiz__isaret');
    isaret.innerHTML = SECILI_SVG;
    d.append(el('span', 'hiz__ad', yazi(deger)), isaret);
    // (klavyeyle Enter / boşluk tıklamasında e.detail 0'dır)
    d.addEventListener('click', (e) => sec(deger, e.detail !== 0));
    liste.append(d);
  }
  kap.append(liste);
  return kap;
}

/** Hız seçenekleri: alt alta beş hız */
export function hizIcerik(secili: number, sec: (hiz: number, dokunusla: boolean) => void, geri?: () => void): HTMLElement {
  return secenekler('Oynatma hızı', 'hiz', HIZLAR, hizYazisi, secili, sec, geri);
}

/** Çözünürlük seçenekleri: büyükten küçüğe (720p videonun aslı; 4K ve 1080p yok) */
export function cozunurlukIcerik(degerler: readonly number[], secili: number, sec: (boy: number, dokunusla: boolean) => void, geri?: () => void): HTMLElement {
  return secenekler('Çözünürlük', 'cozunurluk', degerler, cozunurlukYazisi, secili, sec, geri);
}

/** Üç noktanın sayfası: "Hız" ve altında "Çözünürlük" satırı (yanlarında seçili değer ve ›) */
export function ayarIcerik(degerler: Record<Ayar, string>, ac: (ayar: Ayar, dokunusla: boolean) => void): HTMLElement {
  const liste = el('div', 'ayar');
  for (const [ayar, ad] of [
    ['hiz', 'Hız'],
    ['cozunurluk', 'Çözünürlük'],
  ] as const) {
    const d = el('button', 'ayar__satir');
    d.type = 'button';
    d.dataset.ayar = ayar;
    d.setAttribute('aria-label', `${ad}: ${degerler[ayar]}`);
    const ok = el('span', 'ayar__ok');
    ok.innerHTML = ILERI_SVG;
    d.append(el('span', 'ayar__ad', ad), el('span', 'ayar__deger', degerler[ayar]), ok);
    for (const c of Array.from(d.children)) c.setAttribute('aria-hidden', 'true');
    d.addEventListener('click', (e) => ac(ayar, e.detail !== 0));
    liste.append(d);
  }
  return liste;
}
