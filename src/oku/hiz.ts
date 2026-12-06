// Oku akışında oynatma hızı: Neşret'in altındaki üç noktaya dokununca açılan "Hız" sayfası.
// Seçilen hız akıştaki bütün videolara uygulanır (kaydırınca gelen video da aynı hızla oynar); uygulama yeniden
// açılınca Normal'e döner.

/** Seçilebilen hızlar, yavaştan hızlıya; 1 Normal'dir */
export const HIZLAR = [0.5, 0.75, 1, 1.25, 1.5] as const;

/** 1 → "Normal", 1.25 → "1,25×" (Türkçe ondalık virgülü) */
export function hizYazisi(hiz: number): string {
  return hiz === 1 ? 'Normal' : `${String(hiz).replace('.', ',')}×`;
}

const SECILI_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5.5 12.5l4.2 4.2 8.8-9.4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';

/** Hız sayfasının içeriği: alt alta beş seçenek, seçili olanın yanında ince bir onay işareti. */
export function hizIcerik(secili: number, sec: (hiz: number, dokunusla: boolean) => void): HTMLElement {
  const liste = document.createElement('div');
  liste.className = 'hiz';
  liste.setAttribute('role', 'group');
  liste.setAttribute('aria-label', 'Oynatma hızı');
  for (const h of HIZLAR) {
    const d = document.createElement('button');
    d.type = 'button';
    d.className = 'hiz__secenek';
    d.dataset.hiz = String(h);
    d.setAttribute('aria-pressed', String(h === secili));
    const ad = document.createElement('span');
    ad.className = 'hiz__ad';
    ad.textContent = hizYazisi(h);
    const isaret = document.createElement('span');
    isaret.className = 'hiz__isaret';
    isaret.innerHTML = SECILI_SVG;
    d.append(ad, isaret);
    // (klavyeyle Enter / boşluk tıklamasında e.detail 0'dır)
    d.addEventListener('click', (e) => sec(h, e.detail !== 0));
    liste.append(d);
  }
  return liste;
}
