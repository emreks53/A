// "Menba": videonun kaynağı, açık ten rengi sayfada. Üstte Güneş'teki resmin aynısı: beyaz nur yayan Kur'an-ı Kerim
// ve altında rafta yan yana 14 cilt Risale-i Nur Külliyatı (aynı görseller, sırt adları; hiçbir cilt çekilmez,
// dokunulmaz); altında eser, bölüm, (varsa) kısım ve sayfa, lacivert "Kitapta oku" düğmesi, konuları (bir ile üç;
// çerçeveli düz yazı; dokunulmaz), (varsa) görüntü ve ses künyesi ve en altta kırmızı çerçeveli uyarı (videodaki
// görseller hakikatleri temsil etmez).
import { Capacitor } from '@capacitor/core';
import { baglanti, kitaplar } from 'virtual:kitaplar';
import { kuranKur, rafKur } from '../gunes/gunes';
import { disAdres } from '../gunes/ortak';
import { tipografik, type Video } from './ortak';

const OK_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m7 10 5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';

const KITAP_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6.6C10.2 5.3 7.6 4.8 4 5v13c3.6-.2 6.2.3 8 1.6 1.8-1.3 4.4-1.8 8-1.6V5c-3.6-.2-6.2.3-8 1.6Zm0 0v13" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>';

const DIS_SVG =
  '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3.5H3.5v9h9V10M9 3h4v4M13 3 7.5 8.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';

function el<K extends keyof HTMLElementTagNameMap>(etiket: K, sinif?: string, metin?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(etiket);
  if (sinif) e.className = sinif;
  if (metin !== undefined) e.textContent = metin;
  return e;
}

/** Videodaki görseller hakkında uyarı (kullanıcının metni; Menba'nın en altında, kırmızı çerçeveli) */
export const UYARI =
  'Videodaki görseller hiçbir şekilde hakikatlerin manalarını temsil etmez ve edemez. Metinle hiçbir bağlantısı olmayan hayal ürünüdürler. Tefekkür penceresi açma ihtimalleri içindirler. İtibar etmeyiniz, Hakikati temsil etmezler.';

/** Güneş'teki resim: nurlu Kur'an ve rafta Külliyat (gunes.ts; ölçek oku.css .menba__resim). kaldir: sayfa
    kapanınca çağrılır (pencere dinleyicisi kalkar, kapanan sayfa bellekte kalmaz). */
function resimKur(): { resim: HTMLElement; kaldir: () => void } {
  const resim = el('div', 'menba__resim');
  resim.setAttribute('role', 'img');
  resim.setAttribute('aria-label', 'Nur saçan Kur’an-ı Kerim; altında rafta Risale-i Nur Külliyatı');
  const sahne = el('div', 'menba__sahne');
  sahne.append(kuranKur());
  const kulliyat = el('div', 'gunes__kulliyat');
  const { raf, satirlariSec } = rafKur(true);
  kulliyat.append(raf);
  resim.append(sahne, kulliyat);
  // Resmin boyu (en alttaki uyarı kaydırmadan görünsün: oku.css --eksik) ve iki satırlı adların dizilişi (hesaplanan
  // yazı boyuna göre): sayfaya eklenince ve pencere boyutu değişince; sayfa kapanınca ya da hiç eklenmezse dinleyici
  // kalkar
  let bekleyen = 0;
  let deneme = 0;
  const kaldir = () => {
    cancelAnimationFrame(bekleyen);
    removeEventListener('resize', sec);
  };
  function sigdir(): void {
    resim.style.removeProperty('--eksik');
    const govde = resim.closest('.alt-sayfa__govde');
    const fazla = govde ? govde.scrollHeight - govde.clientHeight : 0;
    // (yatık telefonda uyarı nasılsa sığmaz: resim küçülmez)
    if (fazla < resim.offsetHeight / 2) resim.style.setProperty('--eksik', `${fazla}px`);
  }
  function sec(): void {
    cancelAnimationFrame(bekleyen);
    bekleyen = requestAnimationFrame(() => {
      if (resim.isConnected) {
        sigdir();
        satirlariSec();
      } else if (++deneme > 30) kaldir();
      else sec();
    });
  }
  addEventListener('resize', sec);
  sec();
  return { resim, kaldir };
}

/** Menba sayfasının içeriği; kaldir sayfa kapanınca çağrılır */
export function menbaIcerik(v: Video): { icerik: HTMLElement; kaldir: () => void } {
  const kok = el('div', 'menba');
  const { resim, kaldir } = resimKur();
  kok.append(resim);

  const kaynak = el('div', 'menba__kaynak');
  const eser = el('p', 'menba__eser');
  eser.textContent = tipografik(v.kitap);
  const yer = el('ul', 'menba__yer');
  yer.setAttribute('aria-label', 'Geçtiği yer');
  for (const [parca, sinif] of [
    [v.bolum, undefined],
    [v.kisim, undefined],
    [v.sayfa ? `${v.sayfa}. sayfa` : undefined, 'menba__sayfa'],
  ] as const) {
    if (parca) yer.append(el('li', sinif, tipografik(parca)));
  }
  kaynak.append(eser, yer);

  // Kitabın PDF'i Güneş'te varsa: kaynağı kitabın kendisinde, o sayfada açar. Yoksa ve kitabın dış adresi varsa
  // (RNK Neşriyat'ın okuma sitesi): kitabı orada, site destekliyorsa o sayfada açar (sitede yeni sekmede, telefon
  // uygulamasında tarayıcıda).
  const kitap = kitaplar.find((k) => k.kitap === v.kitap);
  const dis = kitap ? undefined : disAdres(baglanti, v.kitap, v.sayfa);
  if (kitap || dis) {
    const oku = el('a', 'menba__oku');
    const simge = el('span', 'menba__oku-simge');
    simge.innerHTML = KITAP_SVG;
    oku.append(simge, el('span', 'menba__oku-ad', 'Kitapta oku'), el('span', 'menba__oku-yer', v.sayfa ? `${v.sayfa}. sayfa` : tipografik(v.kitap)));
    const etiket = `Kitapta oku: ${tipografik(v.kitap)}${v.sayfa ? `, ${v.sayfa}. sayfa` : ''}`;
    if (kitap) {
      oku.href = `#/gunes/${kitap.kimlik}${v.sayfa ? `/${v.sayfa}` : ''}`;
      oku.setAttribute('aria-label', etiket);
    } else if (dis) {
      oku.href = dis;
      if (!Capacitor.isNativePlatform()) {
        oku.target = '_blank';
        oku.rel = 'noopener';
      }
      const ok = el('span', 'menba__oku-dis');
      ok.innerHTML = DIS_SVG;
      oku.append(ok);
      oku.setAttribute('aria-label', `${etiket}, ${baglanti?.ad} sitesinde açılır`);
    }
    kaynak.append(oku);
  }

  const etiketler = el('ul', 'menba__etiketler');
  etiketler.setAttribute('aria-label', 'Konular');
  for (const e of v.etiketler) etiketler.append(el('li', 'etiket', tipografik(`#${e}`)));
  kaynak.append(etiketler);
  kok.append(kaynak);

  if (v.kunye?.length) {
    const ayrinti = el('details', 'menba__kunye');
    const ozet = el('summary', 'menba__kunye-ozet');
    const ok = el('span', 'menba__kunye-ok');
    ok.innerHTML = OK_SVG;
    ozet.append(el('span', 'menba__kunye-ad', 'Görüntü ve ses künyesi'), el('span', 'menba__kunye-sayi', `${v.kunye.length} kayıt`), ok);
    ayrinti.append(ozet);
    const ul = el('ul');
    for (const satir of v.kunye) ul.append(el('li', undefined, tipografik(satir)));
    ayrinti.append(ul);
    if (v.kunye.some((s) => s.includes('CC BY 4.0'))) {
      const p = el('p', 'menba__lisans');
      const a = el('a', undefined, 'CC BY 4.0 lisansı');
      a.href = 'https://creativecommons.org/licenses/by/4.0/deed.tr';
      a.target = '_blank';
      a.rel = 'noopener';
      p.append(a);
      ayrinti.append(p);
    }
    kok.append(ayrinti);
  }

  const uyari = el('p', 'menba__uyari', UYARI);
  uyari.setAttribute('role', 'note');
  kok.append(uyari);
  return { icerik: kok, kaldir };
}
