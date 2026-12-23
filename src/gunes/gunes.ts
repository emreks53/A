// Güneş: Risale-i Nur Külliyatı'nın kütüphanesi, kullanıcının görseli. Açık gül rengi zeminde üstte, çevresinden
// beyaz nur yayan lacivert kabartma Kur'an-ı Kerim (yalnız süstür, dokunulmaz); altında rafta yan yana dik duran 14
// kırmızı deri cilt, RNK Neşriyat kütüphanesindeki sırayla (soldan sağa: Sözler … Muhâkemat); altında Said Nursî'nin
// sözü ve "Hakikatin Kaynağı Ne?" levhası (dokununca Risale-i Nur'dan kesitler açılır: kaynak.ts). Kur'an ve raf
// görselden kesildi (assets/gunes), sırtlardaki eski (bozuk) yazılar silindi: adlar ve "Said Nursî" sırtlara canlı
// yazıyla dizilir (EB Garamond 600, mercan, hafif kabartma). Her cilt görselin kendi dilimini taşır; dokununca
// yerinden oynamaz.
// PDF'i eklenmiş kitap okuyucuda açılır; PDF'i olmayan kitap, listede dış adresi varsa o sitede (RNK Neşriyat'ın
// okuma sitesi rnk.tr; sitede yeni sekmede, telefon uygulamasında tarayıcıda) açılır; ikisi de yoksa cilt soluktur,
// "yakında" kuşağı taşır. En son okunan kitap için altta "Kaldığın yer"; o cilt raftan biraz çekik durur, kurdelesi
// sarkar.
import { Capacitor } from '@capacitor/core';
import { baglanti, kitaplar } from 'virtual:kitaplar';
import kuranAdresi from '../assets/gunes/kuran.webp';
import { KULLIYAT, SIRT, type SirtYazisi, tipografik } from '../oku/ortak';
import { kaynakSayfasiAc } from './kaynak';
import { basiliSayfa, bolumBul, disAdres, kitapKimligi, type Kitap } from './ortak';
import { sonOkunan } from './yer';

const KITAP_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6.4C10.2 4.9 7.6 4.2 3.5 4.3v13.6c4.1-.1 6.7.6 8.5 2.1 1.8-1.5 4.4-2.2 8.5-2.1V4.3c-4.1-.1-6.7.6-8.5 2.1Zm0 0V20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/></svg>';

/** Rafın görseli (assets/gunes/raf.webp): 908 x 506 px. Ciltlerin kenarları (görsel pikseli, aralarındaki koyu
    çizgiler; ilki Sözler'in sol, sonuncusu Muhâkemat'ın sağ kenarı): i. cilt KENAR[i] … KENAR[i + 1], KULLIYAT
    sırasıyla. Her cilt komşusuna değen bir dilimdir; ilk ve son dilim görselin kenarına kadar uzar (gölgesiyle).
    Sırt adları ve "Said Nursî" sırtın görünen yüzünde ortalanır (görseldeki basılı yazılar gibi): yüz, soldaki
    komşunun düşürdüğü gölgeden (GOLGE) sonra başlar, sağdaki çizgide biter. */
export const RAF_EN = 908;
const KENAR = [13, 107, 179, 248, 330, 381, 434, 497, 545, 617, 664, 741, 796, 845, 897];
const GOLGE = 5;

/** Said Nursî'nin sözü, görseldeki satırlarıyla: ilk iki satır düz italik, son üçü kalın italik */
const SOZ_DUZ = ['Said Nursî: Risale-i Nur’da şahıs yok,', 'şahs-ı manevî var. Ben bir hiçim;'];
const SOZ_KALIN = ['Risale-i Nur, Kur’an’ın malıdır,', 'Kur’an’dan süzülmüştür.', 'Şeref ve hüsün Kur’an’ındır.'];
const LEVHA = ['Hakikatin Kaynağı Ne?', 'Risale-i Nur’un Ayna Tuttuğu Güneş?'];

function el<K extends keyof HTMLElementTagNameMap>(etiket: K, sinif?: string, metin?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(etiket);
  if (sinif) e.className = sinif;
  if (metin !== undefined) e.textContent = metin;
  return e;
}

/** Satırları alt alta dizer (<br> ile) */
function satirlarla(e: HTMLElement, satirlar: string[]): HTMLElement {
  satirlar.forEach((s, i) => {
    if (i) e.append(el('br'));
    e.append(s);
  });
  return e;
}

export interface GunesSecenek {
  /** Kitaba dokunuldu: açılış geçişini oynatıp adrese kendisi gidecekse true döner */
  acilis?(a: { kitap: Kitap; kaynak: HTMLElement; adres: string }): boolean;
}

export interface Gunes {
  /** Ekran açılırken: "kaldığın yer" yeniden okunur */
  yenile(): void;
}

/** Sırt adını bir ya da iki satır dizer; yazı boyu ölçüleri (--em, --hm, --dy: gunes.css) dizilişe göre */
function satirDiz(li: HTMLElement, s: SirtYazisi, tek: boolean): void {
  const yazi = li.querySelector<HTMLElement>('.cilt__ad > span');
  if (!yazi) return;
  const iki = s.satirlar.length > 1 && !(tek && s.tek);
  yazi.className = iki ? 'iki' : '';
  yazi.replaceChildren();
  if (iki) satirlarla(yazi, s.satirlar);
  else yazi.append(s.satirlar.join(' '));
  li.style.setProperty('--em', String(iki || !s.tek ? s.em : s.tek.em));
  li.style.setProperty('--hm', String(iki || !s.tek ? s.hm : s.tek.hm));
  if (iki && s.dy) li.style.setProperty('--dy', String(s.dy));
  else li.style.removeProperty('--dy');
}

/** İki satırlı adlar (Kastamonu Lâhikası, İman ve Küfür Muvâzeneleri): hangi dizilişte daha büyük yazılıyorsa o.
    Yazı boyu CSS'te sırtın enine ve ad alanının boyuna göre hesaplanır (yerleşim gerekmez, yalnız hesaplanan stil). */
function satirSec(li: HTMLElement, s: SirtYazisi): void {
  const yazi = li.querySelector<HTMLElement>('.cilt__ad > span');
  if (!yazi || !s.tek) return;
  satirDiz(li, s, true);
  const tekBoy = parseFloat(getComputedStyle(yazi).fontSize);
  satirDiz(li, s, false);
  const ikiBoy = parseFloat(getComputedStyle(yazi).fontSize);
  if (tekBoy >= ikiBoy - 0.05) satirDiz(li, s, true);
}

function ciltKur(ad: (typeof KULLIYAT)[number], i: number, kitap: Kitap | undefined, dis: string | undefined, resim: boolean): HTMLLIElement {
  const li = el('li');
  // dilim (görseldeki yeri ve eni) ve cildin kendisi (dilimin içindeki yeri ve eni): görsel pikseli; ölçek gunes.css'te
  const x0 = i === 0 ? 0 : KENAR[i];
  const x1 = i === KULLIYAT.length - 1 ? RAF_EN : KENAR[i + 1];
  li.style.setProperty('--x', String(x0));
  li.style.setProperty('--w', String(x1 - x0));
  const y0 = KENAR[i] + (i ? GOLGE : 1);
  li.style.setProperty('--yx', String(y0 - x0));
  li.style.setProperty('--yw', String(KENAR[i + 1] - y0));
  const acilir = !resim && (kitap || dis);
  const cilt = el(acilir ? 'a' : 'span', `cilt${kitap ? '' : dis ? ' cilt--dis' : ' cilt--yakinda'}`);
  cilt.dataset.kitap = kitapKimligi(ad);
  // sırt yazısı: ad (üst alan) ve "Said Nursî" (alt alan); ekran okuyucu bağlantının adını duyar
  const sirt = el('span', 'cilt__sirt');
  sirt.setAttribute('aria-hidden', 'true');
  const adKutu = el('span', 'cilt__ad');
  adKutu.append(el('span'));
  const yazar = el('span', 'cilt__yazar');
  yazar.append(el('span', undefined, 'Said Nursî'));
  sirt.append(adKutu, yazar);
  if (resim) {
    // yalnız görüntü (Menba): Güneş'tekinin aynısı, bağlantısız; raf bütünüyle ekran okuyucudan gizli
    cilt.append(sirt);
    if (!kitap && !dis) cilt.append(el('span', 'cilt__kusak', 'yakında'));
  } else if (kitap) {
    const a = cilt as HTMLAnchorElement;
    a.href = `#/gunes/${kitap.kimlik}`;
    a.setAttribute('aria-label', tipografik(ad));
    cilt.append(sirt);
  } else if (dis) {
    // kitap yayınevinin okuma sitesinde: sitede yeni sekmede; telefon uygulamasında (Capacitor) dış adres tarayıcıda açılır
    const a = cilt as HTMLAnchorElement;
    a.href = dis;
    if (!Capacitor.isNativePlatform()) {
      a.target = '_blank';
      a.rel = 'noopener';
    }
    a.setAttribute('aria-label', `${tipografik(ad)}, ${baglanti?.ad} sitesinde açılır`);
    cilt.append(sirt);
  } else {
    // ekran okuyucu tam adı ve durumu duyar; görünen sırt ve kuşak gizli
    const kusak = el('span', 'cilt__kusak', 'yakında');
    kusak.setAttribute('aria-hidden', 'true');
    cilt.append(el('span', 'visually-hidden', `${tipografik(ad)}, yakında`), sirt, kusak);
  }
  li.append(cilt);
  satirDiz(li, SIRT[ad], false);
  return li;
}

/** Kur'an-ı Kerim ve nuru (süs): kitabın çevresinde beyaz hâle ve dışa yayılan aydınlık. Güneş'te ve Menba'da
    aynısı (gunes.css; ölçek --g kapsayandan). sonra: ekranı yerleşime girince iner (Güneş açılışta gizlidir) */
export function kuranKur(sonra = false): HTMLElement {
  const kuran = el('div', 'gunes__kuran');
  const mushaf = el('img', 'gunes__mushaf');
  if (sonra) mushaf.loading = 'lazy';
  mushaf.src = kuranAdresi;
  mushaf.alt = '';
  mushaf.width = 415;
  mushaf.height = 559;
  // Rafla aynı karede çizilsin (async'te Safari önce rafı gösterir, Kur'an bir an sonra belirirdi)
  mushaf.decoding = 'sync';
  mushaf.draggable = false;
  kuran.append(el('span', 'gunes__nur'), mushaf);
  return kuran;
}

export interface Raf {
  raf: HTMLUListElement;
  /** kitap kimliği → cilt */
  ciltler: Map<string, HTMLElement>;
  /** Uzun adların dizilişi ölçeğe göre seçilir (hesaplanan stil gerekir: raf sayfada olmalı) */
  satirlariSec(): void;
}

/** Rafta yan yana 14 cilt (KULLIYAT sırası). resim: yalnız görüntü (Menba): ciltler Güneş'tekinin aynısı ama
    bağlantı değil, raf ekran okuyucudan gizli. */
export function rafKur(resim: boolean): Raf {
  const raf = el('ul', 'raf');
  if (resim) raf.setAttribute('aria-hidden', 'true');
  const ciltler = new Map<string, HTMLElement>();
  const ikiSatirlilar: [HTMLElement, SirtYazisi][] = [];
  KULLIYAT.forEach((ad, i) => {
    const li = ciltKur(ad, i, kitaplar.find((k) => k.kitap === ad), disAdres(baglanti, ad), resim);
    ciltler.set(kitapKimligi(ad), li.firstElementChild as HTMLElement);
    if (SIRT[ad].tek) ikiSatirlilar.push([li, SIRT[ad]]);
    raf.append(li);
  });
  return { raf, ciltler, satirlariSec: () => ikiSatirlilar.forEach(([li, sy]) => satirSec(li, sy)) };
}

export function gunesBaslat(gorunum: HTMLElement, s: GunesSecenek = {}): Gunes {
  const kitaplik = el('div', 'gunes');
  const ic = el('div', 'gunes__ic');

  // Kur'an-ı Kerim ve nuru (süs: dokunulmaz, odaklanmaz)
  const sahne = el('div', 'gunes__sahne');
  sahne.setAttribute('aria-hidden', 'true');
  sahne.append(kuranKur(true));

  // Külliyat: rafta yan yana 14 cilt
  const kulliyat = el('div', 'gunes__kulliyat');
  const baslik = el('h1', 'gunes__etiket visually-hidden', 'Risale-i Nur Külliyatı');
  baslik.id = 'gunes-baslik';
  baslik.lang = 'tr';
  baslik.tabIndex = -1;
  const { raf, ciltler, satirlariSec } = rafKur(false);
  raf.setAttribute('aria-labelledby', baslik.id);
  kulliyat.append(baslik, raf);

  // Said Nursî'nin sözü ve levha (görseldeki gibi)
  const soz = el('blockquote', 'gunes__soz');
  soz.lang = 'tr';
  const sozP = el('p');
  satirlarla(sozP, SOZ_DUZ).append(el('br'), satirlarla(el('strong'), SOZ_KALIN));
  soz.append(sozP);
  // levhaya dokununca Risale-i Nur'dan kesitlerin sayfası açılır (kaynak.ts)
  const levha = el('button', 'gunes__levha');
  levha.type = 'button';
  levha.lang = 'tr';
  levha.setAttribute('aria-haspopup', 'dialog');
  for (const satir of LEVHA) levha.append(el('span', undefined, satir));
  levha.addEventListener('click', kaynakSayfasiAc);

  ic.append(sahne, kulliyat, soz, levha);
  kitaplik.append(ic);
  gorunum.replaceChildren(kitaplik);

  // "Kaldığın yer" kartı tek bir öğedir, yerinde güncellenir (kitap kapanınca odak ona döner)
  const devam = el('a', 'gunes__devam');
  devam.hidden = true;
  ic.append(devam);
  let kurdeleli: HTMLElement | null = null;

  // uzun adların dizilişi ekranın boyuna ve kartın açık olup olmamasına göre (ölçek değişir)
  let bekleyen = 0;
  addEventListener('resize', () => {
    cancelAnimationFrame(bekleyen);
    bekleyen = requestAnimationFrame(satirlariSec);
  });

  function yenile(): void {
    const son = sonOkunan(kitaplar);
    const k = son && kitaplar.find((x) => x.kimlik === son.kimlik);
    const yer = son?.yer;
    devam.hidden = !yer;
    // kart açıkken ölçek kartın yüksekliği kadar küçülür (gunes.css)
    kitaplik.toggleAttribute('data-devam', !devam.hidden);
    satirlariSec();
    if (kurdeleli) {
      kurdeleli.classList.remove('cilt--kaldigin');
      kurdeleli.querySelector('.cilt__kurdele')?.remove();
      const ad = kitaplar.find((x) => x.kimlik === kurdeleli!.dataset.kitap)?.kitap;
      if (ad) kurdeleli.setAttribute('aria-label', tipografik(ad));
      kurdeleli = null;
    }
    if (!k || !yer) return;
    const basili = basiliSayfa(k, yer.sayfa);
    const bolum = bolumBul(k, yer.sayfa);
    const yerYazisi = [bolum ? tipografik(bolum.baslik) : '', basili ? `${basili}. sayfa` : ''].filter(Boolean);

    // cilt raftan biraz çekilir, kurdelesi altından sarkar
    const cilt = ciltler.get(k.kimlik);
    if (cilt) {
      cilt.classList.add('cilt--kaldigin');
      const kurdele = el('span', 'cilt__kurdele');
      kurdele.setAttribute('aria-hidden', 'true');
      cilt.append(kurdele);
      cilt.setAttribute('aria-label', `${tipografik(k.kitap)}, kaldığın yer${basili ? ` ${basili}. sayfa` : ''}`);
      kurdeleli = cilt;
    }

    const a = devam;
    a.href = `#/gunes/${k.kimlik}${basili ? `/${basili}` : ''}`;
    a.dataset.kitap = k.kimlik;
    const oran = k.sayfaSayisi ? Math.min(1, yer.sayfa / k.sayfaSayisi) : 0;
    a.setAttribute(
      'aria-label',
      `Kaldığın yerden devam et: ${tipografik(k.kitap)}${yerYazisi.length ? `, ${yerYazisi.join(', ')}` : ''}${oran ? `, yüzde ${Math.round(oran * 100)} okundu` : ''}`,
    );
    const kapak = el('span', 'gunes__devam-kapak');
    kapak.append(el('i'));
    const metin = el('span', 'gunes__devam-metin');
    const ust = el('span', 'gunes__devam-ust', 'Kaldığın yer');
    ust.lang = 'tr';
    const yerS = el('span', 'gunes__devam-yer');
    if (bolum) yerS.append(tipografik(bolum.baslik));
    if (bolum && basili) yerS.append(' · ');
    if (basili) yerS.append(el('b', undefined, `${basili}. sayfa`));
    metin.append(ust, el('span', 'gunes__devam-ad', tipografik(k.kitap)), yerS);
    const dugme = el('span', 'gunes__devam-dugme');
    dugme.innerHTML = KITAP_SVG;
    for (const c of [kapak, metin, dugme]) c.setAttribute('aria-hidden', 'true');
    a.replaceChildren(kapak, metin, dugme);
    if (oran) {
      const ilerleme = el('span', 'gunes__devam-ilerleme');
      ilerleme.style.setProperty('--o', oran.toFixed(3));
      ilerleme.setAttribute('aria-hidden', 'true');
      a.append(ilerleme);
    }
  }

  // Kitaba dokununca: (hareket azaltılmamışsa) cilt raftan çekilip açılır, sonra okuyucu
  kitaplik.addEventListener('click', (e) => {
    if (e.defaultPrevented || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    const a = (e.target as Element).closest<HTMLAnchorElement>('a.cilt, a.gunes__devam');
    const k = a && kitaplar.find((x) => x.kimlik === a.dataset.kitap);
    if (!a || !k || !s.acilis) return;
    const kaynak = a.classList.contains('gunes__devam') ? (ciltler.get(k.kimlik) ?? a) : a;
    if (s.acilis({ kitap: k, kaynak, adres: a.getAttribute('href')! })) e.preventDefault();
  });

  yenile();
  return { yenile };
}
