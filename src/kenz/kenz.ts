// Kenz ekranı: Risale-i Nur'dan videolar, geçtiği kitap ve bölüme göre. Başlığın altında arama çubuğu: soru ya da
// konu yazılınca kütüphanenin yerinde ilgili videolar listelenir (başlık, önizleme, konular ve videonun metninden
// soruyla en alakalı kısa kesit; ara.ts); bulunmazsa videosu olan konular. Videoların metinleri ayrı dosyadır; Kenz
// ilk açılınca arkadan yüklenir.
import { adres as metinAdresi } from 'virtual:oku-metinler';
import { videolar } from 'virtual:oku-videolar';
import { KONULAR, type Metinler, tipografik } from '../oku/ortak';
import { ara, type Sonuc } from './ara';
import { sorguKelimeleri } from './kelime';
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
let inemedi = false;
let yukleniyor: Promise<void> | null = null;

/** Videoların metinleri (bir kez indirilir; inemezse yalnız konu ve başlıklarda aranır, sonra yeniden denenir) */
function metinleriYukle(): Promise<void> {
  if (!yukleniyor) {
    inemedi = false;
    yukleniyor = fetch(metinAdresi)
      .then((y) => (y.ok ? y.json() : Promise.reject(new Error(`HTTP ${y.status}`))))
      .then(
        (m: Metinler) => void (metinler = m),
        () => {
          yukleniyor = null;
          inemedi = true;
        },
      );
  }
  return yukleniyor;
}

/** "Bulunamadı" son harften bu kadar sonra yazılır (yazarken her harfte belirip kaybolmasın) */
const OLUMSUZ_BEKLEME_MS = 600;

/** Videosu olan konular: sonuç bulunmayınca gösterilir, dokununca o konu aranır */
function konularCiz(sec: (konu: string) => void): HTMLElement {
  const kutu = el('section', 'kenz__konular');
  kutu.hidden = true;
  const bas = el('h2', 'kenz__konular-bas', 'Videosu olan konular');
  bas.id = 'kenz-konular';
  kutu.setAttribute('aria-labelledby', bas.id);
  const liste = el('ul', 'kenz__konular-listesi');
  for (const konu of KONULAR) {
    if (!videolar.some((v) => v.etiketler.includes(konu))) continue;
    const dugme = el('button', 'kenz__konu', tipografik(konu));
    dugme.type = 'button';
    dugme.addEventListener('click', () => sec(konu));
    const li = el('li');
    li.append(dugme);
    liste.append(li);
  }
  kutu.append(bas, liste);
  return kutu;
}

/** Arama çubuğu, sonuç sayısı, sonuç listesi ve konular; sorgu varken kütüphane gizlenir */
function aramaKur(kutuphane: HTMLElement): { form: HTMLFormElement; sayi: HTMLElement; sonuclar: HTMLElement; konular: HTMLElement } {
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
  sayi.tabIndex = -1;
  const sonuclar = el('section', 'kenz__sonuclar');
  sonuclar.id = 'kenz-sonuclar';
  sonuclar.hidden = true;
  sonuclar.setAttribute('aria-label', 'Arama sonuçları');
  const liste = el('ul', 'kenz__sonuc-listesi');
  sonuclar.append(liste);
  // (konuya dokununca klavye açılmaz: kutu odaklanmaz, odak sonuç sayısına geçer)
  const konular = konularCiz((konu) => {
    kutu.value = konu;
    goster(true);
    sayi.focus({ preventScroll: true });
    kutu.closest('.kenz')!.scrollTop = 0;
  });

  /** Kütüphane, sonuçlar ya da konular: yalnız biri görünür */
  const goruntule = (yazi: string, hangisi: HTMLElement | null) => {
    if (sayi.textContent !== yazi) sayi.textContent = yazi;
    for (const e of [kutuphane, sonuclar, konular]) e.hidden = e !== hangisi;
  };

  let son = '';
  let bulunan: Sonuc[] = [];
  let bekleyen = 0;
  let kesin = false;
  const listele = () =>
    liste.replaceChildren(
      ...bulunan.map((s) => {
        const li = el('li');
        li.append(kart(s.video, { kesit: s.kesit, hemen: true }));
        return li;
      }),
    );
  /** Yazılanı arar. bitti: yazma bitti (Ara'ya basıldı ya da bir süre harf yazılmadı); sonuç yoksa artık söylenir. */
  const goster = (bitti: boolean) => {
    clearTimeout(bekleyen);
    kesin = bitti;
    const sorgu = kutu.value;
    sil.hidden = !sorgu;
    const anahtar = sorgu.trim() && `${sorgu}\u0000${metinler ? 1 : 0}`;
    if (anahtar !== son) {
      son = anahtar;
      bulunan = anahtar ? ara(sorgu, videolar, metinler ?? {}) : [];
      // (yazarken bir harfte sonuç çıkmazsa önceki sonuçlar sayısıyla birlikte durur; aşağıda beklenir)
      if (bulunan.length || !anahtar) listele();
    }
    if (!anahtar) goruntule('', kutuphane);
    else if (bulunan.length) goruntule(`${bulunan.length} video`, sonuclar);
    else if (bitti) {
      listele();
      if (metinler) goruntule('Bu soruyla ilgili video bulunamadı.', konular);
      else if (inemedi) goruntule('Videoların metni indirilemedi; bağlantıyı denetleyip yeniden deneyin.', konular);
      else goruntule('Aranıyor…', null);
    } else {
      // aranacak kelime daha yazılmadı ("na", "ne"): kütüphane durur; yazıldıysa biraz bekleyip söylenir
      if (sorguKelimeleri(sorgu).some((k) => k.length >= 3)) bekleyen = window.setTimeout(() => goster(true), OLUMSUZ_BEKLEME_MS);
      else goruntule('', kutuphane);
    }
  };
  const metinleriBekle = () => {
    if (!metinler) void metinleriYukle().then(() => goster(kesin));
  };
  kutu.addEventListener('input', () => {
    clearTimeout(bekleyen);
    metinleriBekle();
    bekleyen = window.setTimeout(() => goster(false), 120);
  });
  kutu.addEventListener('focus', () => void metinleriYukle(), { once: true });
  kutu.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && kutu.value) {
      e.preventDefault();
      kutu.value = '';
      goster(false);
    }
  });
  // Ara (Enter): klavye kapanır, sonuçlar görünür kalır
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    metinleriBekle();
    goster(true);
    kutu.blur();
  });
  sil.addEventListener('click', () => {
    kutu.value = '';
    goster(false);
    kutu.focus();
  });
  return { form, sayi, sonuclar, konular };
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
  const { form, sayi, sonuclar, konular } = aramaKur(kutuphane);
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
  ic.append(bas, sayi, sonuclar, konular, kutuphane, son);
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
