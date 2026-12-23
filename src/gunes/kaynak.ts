// "Hakikatin Kaynağı Ne?" levhasına dokununca açılan sayfa: Risale-i Nur'dan kısa kesitler. Hakikatlerin güneşi ve
// kaynağı Kur'an'dır; Risale-i Nur onun tefsiri, manası, tereşşuhatıdır. Her kesitin altında eseri ve bölümü; eserin
// adı, RNK Neşriyat'ın okuma sitesindeki (rnk.tr) adresi biliniyorsa oraya bağlanır (sitede yeni sekmede, telefon
// uygulamasında tarayıcıda açılır). Kesitler: kaynak-kesitleri.ts.
import { Capacitor } from '@capacitor/core';
import { baglanti } from 'virtual:kitaplar';
import { altSayfaAc } from '../oku/alt-sayfa';
import { tipografik } from '../oku/ortak';
import { yakinlasmayiKapat } from '../yakinlasma';
import { KAYNAK_BOLUMLERI } from './kaynak-kesitleri';
import { type Baglanti, disAdres } from './ortak';

export interface KaynakKesiti {
  /** Risale-i Nur'dan kelimesi kelimesine (atlanan yerde "…") */
  metin: string;
  /** kitaplar.json'daki eser adı (bağlantısı oradan) */
  eser: string;
  bolum: string;
  /** Basılı sayfa (bağlantının sitesinin baskısında; biliniyorsa) */
  sayfa?: number;
}

export interface KaynakBolumu {
  baslik: string;
  kesitler: KaynakKesiti[];
}

const DIS_SVG =
  '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3.5H3.5v9h9V10M9 3h4v4M13 3 7.5 8.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';

function el<K extends keyof HTMLElementTagNameMap>(etiket: K, sinif?: string, metin?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(etiket);
  if (sinif) e.className = sinif;
  if (metin !== undefined) e.textContent = metin;
  return e;
}

/** "Sözler · Yirmi Beşinci Söz" (sayfası biliniyorsa "· 410. sayfa") */
export function kesitKunyesi(k: Pick<KaynakKesiti, 'eser' | 'bolum' | 'sayfa'>): string {
  return tipografik([k.eser, k.bolum, k.sayfa ? `${k.sayfa}. sayfa` : undefined].filter(Boolean).join(' · '));
}

/** Metnin parçaları: tek sıradakiler tamlamanın ilk kelimesidir ("kitab-ı", "Risale-i"); ek satır başında tek kalmaz */
export function tamlamalar(metin: string): string[] {
  return metin.split(/(\S+-y?[ıiuü](?!\p{L})\S*)/u);
}

export function kaynakIcerik(bolumler: KaynakBolumu[] = KAYNAK_BOLUMLERI, b: Baglanti | null = baglanti): HTMLElement {
  const kok = el('div', 'kaynak');
  kok.lang = 'tr';
  for (const bolumVerisi of bolumler) {
    const bolum = el('section', 'kaynak__bolum');
    bolum.append(el('h3', 'kaynak__baslik', tipografik(bolumVerisi.baslik)));
    for (const k of bolumVerisi.kesitler) {
      const sekil = el('figure', 'kaynak__kesit');
      const alinti = el('blockquote', 'kaynak__metin');
      tamlamalar(tipografik(k.metin)).forEach((p, i) => alinti.append(i % 2 ? el('span', 'kaynak__tamlama', p) : p));
      const alt = el('figcaption', 'kaynak__kunye');
      const kunye = kesitKunyesi(k);
      const adres = disAdres(b, k.eser, k.sayfa);
      if (adres && b) {
        // (sayfası bilinmiyorsa eser baştan açılır: bağlantı yalnız eserin adıdır)
        const a = el('a', undefined, k.sayfa ? kunye : tipografik(k.eser));
        a.href = adres;
        if (!Capacitor.isNativePlatform()) {
          a.target = '_blank';
          a.rel = 'noopener';
        }
        a.setAttribute('aria-label', `${a.textContent}; ${b.ad} sitesinde açılır`);
        const ok = el('span', 'kaynak__dis');
        ok.innerHTML = DIS_SVG;
        a.append(ok);
        alt.append(a);
        if (!k.sayfa) alt.append(` · ${tipografik(k.bolum)}`);
      } else {
        alt.textContent = kunye;
      }
      sekil.append(alinti, alt);
      bolum.append(sekil);
    }
    kok.append(bolum);
  }
  return kok;
}

/** Levhaya dokununca: alttan açılan, ekranı neredeyse kaplayan sayfa. Uzun okuma metnidir: Güneş'te kapalı olan
 *  yakınlaşma sayfa açıkken açılır, yazı iki parmakla büyütülebilir. */
export function kaynakSayfasiAc(): void {
  yakinlasmayiKapat(false);
  altSayfaAc({
    baslik: 'Hakikatin Kaynağı',
    icerik: kaynakIcerik(),
    modal: true,
    sinif: 'alt-sayfa--kaynak',
    // (başka ekrana geçilirken kapandıysa main.ts o ekrana göre yeniden ayarlar)
    kapaninca: () => yakinlasmayiKapat(true),
  });
}
