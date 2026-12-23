// Kenz ekranı: Risale-i Nur'dan videolar, geçtiği kitap ve bölüme göre. Başlığın altında arama çubuğu: soru ya da
// konu yazılınca kütüphanenin yerinde ilgili videolar listelenir (başlık, önizleme, konular ve videonun metninden
// soruyla en alakalı kısa kesit; ara.ts). Videoların metinleri ayrı parçadır; Kenz ilk açılınca arkadan yüklenir.
import { videolar } from 'virtual:oku-videolar';
import type { Metinler } from '../oku/ortak';
import { ara } from './ara';
import { kart, kutuphaneCiz } from './kutuphane';

/** Nur-u Hakikat düğümü: kullanıcının logosu, index.html'deki #dugum simgesinden aynen (başlıkta ve sonda; rengi CSS'ten) */
const DUGUM_SVG = '<svg class="dugum" aria-hidden="true"><use href="#dugum"/></svg>';

const ARA_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="m15.5 15.5 5 5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>';
const SIL_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m7 7 10 10M17 7 7 17" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>';

function el<K extends keyof HTMLElementTagNameMap>(etiket: K, sinif?: string, metin?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(etiket);
  if (sinif) e.className = sinif;
  if (metin !== undefined) e.textContent = metin;
  return e;
}

let metinler: Metinler | null = null;
let yukleniyor: Promise<Metinler> | null = null;

/** Videoların metinleri (bir kez indirilir; inemezse metinsiz aranır, sonra yeniden denenir) */
function metinleriYukle(): Promise<Metinler> {
  yukleniyor ??= import('virtual:oku-metinler').then(
    (m) => (metinler = m.metinler),
    () => {
      yukleniyor = null;
      return {};
    },
  );
  return yukleniyor;
}

/** Arama çubuğu, sonuç sayısı ve sonuç listesi; sorgu varken kütüphane gizlenir */
function aramaKur(kutuphane: HTMLElement): { form: HTMLFormElement; sayi: HTMLElement; sonuclar: HTMLElement } {
  const form = el('form', 'kenz__ara');
  form.setAttribute('role', 'search');
  const etiket = el('label', 'visually-hidden', 'Videolarda ara');
  etiket.htmlFor = 'kenz-ara';
  const kutu = el('input', 'kenz__ara-kutu');
  kutu.type = 'search';
  kutu.id = 'kenz-ara';
  kutu.placeholder = 'Soru ya da konu yazın';
  kutu.autocomplete = 'off';
  kutu.spellcheck = false;
  kutu.enterKeyHint = 'search';
  kutu.setAttribute('aria-controls', 'kenz-sonuclar');
  const simge = el('span', 'kenz__ara-simge');
  simge.innerHTML = ARA_SVG;
  const sil = el('button', 'kenz__ara-sil');
  sil.type = 'button';
  sil.hidden = true;
  sil.setAttribute('aria-label', 'Aramayı temizle');
  sil.innerHTML = SIL_SVG;
  form.append(etiket, simge, kutu, sil);

  // Sonuç sayısı ekran okuyucuya söylenir: canlı bölge gizlenen listenin dışında, hep sayfadadır (gizliyken
  // doldurulup birlikte açılsaydı ilk aramada çoğu ekran okuyucu hiçbir şey söylemezdi); boşken yer kaplamaz.
  const sayi = el('p', 'kenz__sonuc-sayi');
  sayi.setAttribute('role', 'status');
  const sonuclar = el('section', 'kenz__sonuclar');
  sonuclar.id = 'kenz-sonuclar';
  sonuclar.hidden = true;
  sonuclar.setAttribute('aria-label', 'Arama sonuçları');
  const liste = el('ul', 'kenz__sonuc-listesi');
  sonuclar.append(liste);

  let son = '';
  const goster = () => {
    const sorgu = kutu.value;
    sil.hidden = !sorgu;
    const bos = !sorgu.trim();
    kutuphane.hidden = !bos;
    sonuclar.hidden = bos;
    if (bos) {
      son = '';
      liste.replaceChildren();
      sayi.textContent = '';
      return;
    }
    const anahtar = `${sorgu}\u0000${metinler ? 1 : 0}`;
    if (anahtar === son) return;
    son = anahtar;
    const bulunan = ara(sorgu, videolar, metinler ?? {});
    sayi.textContent = bulunan.length ? `${bulunan.length} video` : 'Bu soruyla ilgili video bulunamadı.';
    liste.replaceChildren(
      ...bulunan.map((s) => {
        const li = el('li');
        li.append(kart(s.video, { kesit: s.kesit, hemen: true }));
        return li;
      }),
    );
  };
  let bekleyen = 0;
  kutu.addEventListener('input', () => {
    clearTimeout(bekleyen);
    if (!metinler) void metinleriYukle().then(goster);
    bekleyen = window.setTimeout(goster, 120);
  });
  kutu.addEventListener('focus', () => void metinleriYukle(), { once: true });
  kutu.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && kutu.value) {
      e.preventDefault();
      kutu.value = '';
      goster();
    }
  });
  // Ara (Enter): klavye kapanır, sonuçlar görünür kalır
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    clearTimeout(bekleyen);
    goster();
    kutu.blur();
  });
  sil.addEventListener('click', () => {
    kutu.value = '';
    goster();
    kutu.focus();
  });
  return { form, sayi, sonuclar };
}

export interface Kenz {
  /** Yazılmış bir arama ya da aşağı kaydırılmış kütüphane var mı (sayfa yenilenirse yeri kaybolur) */
  yarimKaldi(): boolean;
}

export function kenzBaslat(gorunum: HTMLElement): Kenz {
  const kaydirma = gorunum.querySelector<HTMLElement>('.kenz')!;
  const bas = document.createElement('header');
  bas.className = 'kenz__bas';
  const baslik = document.createElement('h1');
  baslik.className = 'kenz__baslik';
  baslik.id = 'kenz-baslik';
  baslik.tabIndex = -1;
  baslik.innerHTML = DUGUM_SVG;
  const ad = document.createElement('span');
  ad.textContent = 'Kenz';
  baslik.append(ad);
  const kutuphane = kutuphaneCiz();
  const { form, sayi, sonuclar } = aramaKur(kutuphane);
  bas.append(baslik, form);
  const son = document.createElement('div');
  son.className = 'kenz__son';
  son.setAttribute('aria-hidden', 'true');
  son.innerHTML = DUGUM_SVG;
  // Altta menünün arkası ve yanları, üstte durum çubuğunun altı düz zemin rengidir; orada görünmeyen kartlar
  // dokunuş ve fare almasın diye o bantlara saydam kalkanlar konur. Kaydırma alanının içinde yapışkan
  // oldukları için kaydırma oradan da başlar; yer kaplamazlar.
  const kalkan = (yer: string) => {
    const k = document.createElement('div');
    k.className = `kenz__kalkan kenz__kalkan--${yer}`;
    k.setAttribute('aria-hidden', 'true');
    return k;
  };
  // (kalkanlar kaydırma alanının iç boşluğuna göre değil kenarına göre dursun diye iç boşluk ayrı kaptadır)
  const ic = document.createElement('div');
  ic.className = 'kenz__ic';
  ic.append(bas, sayi, sonuclar, kutuphane, son);
  kaydirma.append(kalkan('ust'), ic, kalkan('alt'));

  // Kart önizlemeleri Kenz ilk görününce yüklenir (açılışta ana ekrandayken indirilmez); sonra loading="lazy"
  // yalnız ekrana yaklaşanları indirir.
  const onizlemeleriYukle = () => {
    for (const img of kaydirma.querySelectorAll<HTMLImageElement>('img[data-src]')) {
      img.src = img.dataset.src!;
      img.removeAttribute('data-src');
    }
  };
  // Aramanın metinleri de o zaman, kartların ardından (açık kalan uygulamada sonradan yeni sürüm yayınlansa da eldedir)
  const ilkGorunus = () => {
    onizlemeleriYukle();
    window.setTimeout(() => void metinleriYukle(), 1200);
  };
  if (!gorunum.hidden) ilkGorunus();
  else {
    const izle = new MutationObserver(() => {
      if (gorunum.hidden) return;
      izle.disconnect();
      ilkGorunus();
    });
    izle.observe(gorunum, { attributes: true, attributeFilter: ['hidden'] });
  }
  return { yarimKaldi: () => kaydirma.scrollTop > 0 || form.querySelector('input')!.value.trim() !== '' };
}
