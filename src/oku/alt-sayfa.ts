// Ekranın altından açılan sayfa (Menba, Ayarlar, Hakikatin Kaynağı; okuyucunun İçindekiler'i ve Sayfa görünümü).
// Üstteki tutamak kapatma düğmesidir. Sayfa aşağı çekilince de kapanır: üst şeridin her yerinden, kaydırılmamışken
// içeriğinden de (Escape, perde ve Android'in geri hareketi de kapatır).
// modal: arkası yarı saydam perdeyle kapanır; odak ve ekran okuyucu sayfada kalır.
// modal değil: arkadaki ekran dokunulabilir kalır.
import { Capacitor } from '@capacitor/core';
import { buyutulmus } from '../yakinlasma';

export interface AltSayfaSecenek {
  baslik: string;
  /** Başlık ekranda gizli kalsın mı (yalnız ekran okuyucular için) */
  baslikGizli?: boolean;
  icerik: Node;
  modal?: boolean;
  sinif?: string;
  kapaninca?: () => void;
}

export interface KapatSecenek {
  /** Sayfa bir dokunuşla kapandı (seçenek, perde, tutamak): kapanırken perde bir çift dokunuş aralığı (250 ms) dokunuşları
      tutar, ikinci dokunuş alttaki videoya geçip onu durdurmaz. Klavyeyle kapanınca gerekmez. */
  dokunusuTut?: boolean;
}

export interface AltSayfa {
  kapat(secenek?: KapatSecenek): void;
  guncelle(icerik: Node, baslik?: string): void;
  readonly eleman: HTMLElement;
}

/** Android Chrome'un geri hareketini açık sayfaya verir: geri, ekrandan çıkmadan yalnız sayfayı kapatır (CloseWatcher;
    bilmeyen tarayıcıda geri hareketi eskisi gibidir). Telefon uygulamasında geri tuşunu main.ts dinler. */
interface GeriGozcusu {
  onclose: (() => void) | null;
  destroy(): void;
}
function geriyiDinle(kapat: () => void): GeriGozcusu | null {
  const Gozcu = (window as Window & { CloseWatcher?: new () => GeriGozcusu }).CloseWatcher;
  if (!Gozcu || Capacitor.isNativePlatform()) return null;
  try {
    const g = new Gozcu();
    g.onclose = kapat;
    return g;
  } catch {
    return null;
  }
}

let acik: (AltSayfa & { sinif?: string }) | null = null;
let sayac = 0;

export function acikSayfa(): AltSayfa | null {
  return acik;
}

export function altSayfaAc(s: AltSayfaSecenek): AltSayfa {
  acik?.kapat();
  const kok = document.getElementById('app') ?? document.body;
  const onceki = document.activeElement as HTMLElement | null;
  const azalt = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const perde = s.modal ? document.createElement('div') : null;
  if (perde) perde.className = 'alt-perde';
  // Açılış ya da içerik değişimi (guncelle) anı: hemen ardından gelen dokunuş perdeyi kapatmaz
  let acilis = performance.now();

  const sayfa = document.createElement('div');
  sayfa.className = 'alt-sayfa' + (s.sinif ? ` ${s.sinif}` : '');
  sayfa.setAttribute('role', 'dialog');
  if (s.modal) sayfa.setAttribute('aria-modal', 'true');
  const baslikId = `alt-sayfa-baslik-${++sayac}`;
  sayfa.setAttribute('aria-labelledby', baslikId);
  sayfa.tabIndex = -1;

  const tutamak = document.createElement('button');
  tutamak.type = 'button';
  tutamak.className = 'alt-sayfa__tutamak';
  tutamak.setAttribute('aria-label', 'Kapat');

  const ust = document.createElement('div');
  ust.className = 'alt-sayfa__ust';
  const baslik = document.createElement('h2');
  baslik.className = 'alt-sayfa__baslik' + (s.baslikGizli ? ' visually-hidden' : '');
  baslik.id = baslikId;
  baslik.textContent = s.baslik;
  ust.append(baslik);

  const govde = document.createElement('div');
  govde.className = 'alt-sayfa__govde';
  govde.append(s.icerik);
  sayfa.append(tutamak, ust, govde);
  // gövde kaydırıldı mı (Menba'da başlık gövdenin üstüne biner; kaydırılınca çekilir: oku.css)
  govde.addEventListener('scroll', () => sayfa.toggleAttribute('data-kaydi', govde.scrollTop > 4), { passive: true });

  // Sayfa açıkken arkadaki ekran ve alt menü dokunuş, odak ve ekran okuyucu almaz (zaten kapalı olana dokunulmaz)
  const arka = s.modal ? Array.from(kok.children).filter((x): x is HTMLElement => x instanceof HTMLElement && !x.inert) : [];
  if (perde) kok.append(perde);
  kok.append(sayfa);
  for (const x of arka) x.inert = true;
  requestAnimationFrame(() => {
    perde?.classList.add('acik');
    sayfa.classList.add('acik');
  });
  sayfa.focus({ preventScroll: true });

  let kapandi = false;
  const kapat = (secenek?: KapatSecenek) => {
    if (kapandi) return;
    kapandi = true;
    document.removeEventListener('keydown', tus, true);
    gozcu?.destroy();
    for (const x of arka) x.inert = false;
    sayfa.classList.remove('acik');
    sayfa.setAttribute('aria-hidden', 'true');
    sayfa.inert = true;
    perde?.classList.remove('acik');
    // Dokunuşla kapandıysa perde 250 ms dokunuşları tutar (çift dokunuşun ikincisi videoyu durdurmaz); sonrakiler
    // yine videoya geçer.
    const tut = secenek?.dokunusuTut === true && perde !== null;
    let sayfaKalkti = false;
    let tutmaBitti = !tut;
    const perdeKaldir = () => {
      if (sayfaKalkti && tutmaBitti) perde?.remove();
    };
    if (tut) {
      perde?.classList.add('kapaniyor');
      setTimeout(() => {
        tutmaBitti = true;
        perde?.classList.remove('kapaniyor');
        perdeKaldir();
      }, 250);
    }
    const kaldir = () => {
      sayfa.remove();
      sayfaKalkti = true;
      perdeKaldir();
    };
    if (azalt) kaldir();
    else {
      // (içindeki bir düğmenin geçişi de buraya çıkar; yalnız sayfanın kendi kayışı bitince kalkar)
      sayfa.addEventListener('transitionend', (e) => e.target === sayfa && kaldir());
      setTimeout(kaldir, 400);
    }
    if (acik === nesne) acik = null;
    if (s.modal && onceki?.isConnected) onceki.focus({ preventScroll: true });
    s.kapaninca?.();
  };

  const tus = (e: KeyboardEvent) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      kapat();
    } else if (e.key === 'Tab' && s.modal) {
      // Kapalı <details> içindekiler (kendi <summary>'si dışında) ve görünmeyenler odak alamaz.
      const odaklanabilir = Array.from(
        sayfa.querySelectorAll<HTMLElement>('button, [href], input, summary, [tabindex]:not([tabindex="-1"])'),
      ).filter((x) => {
        const kapali = x.closest('details:not([open])');
        const gizli = kapali && !(x.tagName === 'SUMMARY' && x.parentElement === kapali);
        return !gizli && !x.hasAttribute('disabled') && x.getClientRects().length > 0;
      });
      if (!odaklanabilir.length) return;
      const ilk = odaklanabilir[0];
      const son = odaklanabilir[odaklanabilir.length - 1];
      if (e.shiftKey && (document.activeElement === ilk || document.activeElement === sayfa)) {
        e.preventDefault();
        son.focus();
      } else if (!e.shiftKey && document.activeElement === son) {
        e.preventDefault();
        ilk.focus();
      }
    }
  };
  document.addEventListener('keydown', tus, true);
  const gozcu = geriyiDinle(() => kapat());
  tutamak.addEventListener('click', (e) => {
    // Sürükleyip bırakmanın ardından gelen tıklama sayılmaz (sürükleme kendisi karar verir);
    // klavyeyle (Enter / boşluk, e.detail 0) her zaman kapatır.
    const yut = suruklendi && e.detail !== 0;
    suruklendi = false;
    if (!yut) kapat({ dokunusuTut: e.detail !== 0 });
  });
  perde?.addEventListener('click', (e) => {
    // Açan dokunuşun hemen ardından gelen ikinci dokunuş (çift dokunuş) sayfayı kapatmaz; içerik değişince de
    // (ör. "‹ Ayarlar" ile kısalan sayfada ikinci dokunuş artık perdeye düşer).
    if (e.timeStamp - acilis < 350) return;
    kapat({ dokunusuTut: true });
  });

  // Aşağı çekince sayfa parmağı izler; yeterince çekilince (ya da hızlı bir çekişle) kapanır, yoksa yerine döner.
  let baslangic: { y: number; t: number } | null = null;
  let fark = 0;
  let suruklendi = false;
  const cekmeBasla = (y: number, t: number) => {
    baslangic = { y, t };
    fark = 0;
    sayfa.style.transition = 'none';
  };
  const cek = (y: number) => {
    if (!baslangic) return;
    fark = Math.max(0, y - baslangic.y);
    if (fark > 6) suruklendi = true;
    sayfa.style.transform = `translateY(${fark}px)`;
  };
  const cekmeBit = (e: Event) => {
    if (!baslangic) return;
    const hizli = fark > 40 && fark / Math.max(1, e.timeStamp - baslangic.t) > 0.55;
    baslangic = null;
    sayfa.style.transition = '';
    sayfa.style.transform = '';
    if (!e.type.endsWith('cancel') && (hizli || fark > Math.min(120, sayfa.offsetHeight / 3))) kapat();
  };
  // (touchmove engellenmezse Android Chrome hızlı çekişi görünmeyen bir kaydırma sayar, bir saniye içindeki ilk
  // dokunuşu yutar)
  const kaydirmaBaslamasin = (e: TouchEvent) => baslangic && e.cancelable && e.preventDefault();

  // Üst şerit: tutamak ve başlık
  for (const tut of [tutamak, ust] as HTMLElement[]) {
    tut.addEventListener('pointerdown', (e) => {
      suruklendi = false;
      if (buyutulmus()) return;
      cekmeBasla(e.clientY, e.timeStamp);
      tut.setPointerCapture(e.pointerId);
    });
    tut.addEventListener('pointermove', (e) => cek(e.clientY));
    tut.addEventListener('pointerup', cekmeBit);
    tut.addEventListener('pointercancel', cekmeBit);
    tut.addEventListener('touchmove', kaydirmaBaslamasin, { passive: false });
  }

  // İçerik: en üstteyken aşağı çekiş kaydırma olamaz, sayfayı çeker. Yukarı ve yana hareket, büyütülmüş sayfayı
  // gezdirmek ve iki parmak tarayıcıda kalır.
  let parmak: { x: number; y: number } | null = null;
  const parmakBit = (e: TouchEvent) => {
    if (parmak) cekmeBit(e);
    parmak = null;
  };
  govde.addEventListener(
    'touchstart',
    (e) => {
      if (e.touches.length > 1) return parmakBit(e);
      const { clientX: x, clientY: y } = e.touches[0];
      parmak = govde.scrollTop <= 0 && !buyutulmus() ? { x, y } : null;
    },
    { passive: true },
  );
  govde.addEventListener(
    'touchmove',
    (e) => {
      if (!parmak) return;
      const { clientX, clientY } = e.touches[0];
      if (!baslangic) {
        const dx = Math.abs(clientX - parmak.x);
        const dy = clientY - parmak.y;
        if (Math.max(dx, Math.abs(dy)) < 4) return;
        if (dy <= dx || !e.cancelable) {
          parmak = null;
          return;
        }
        cekmeBasla(clientY, e.timeStamp);
      }
      kaydirmaBaslamasin(e);
      cek(clientY);
    },
    { passive: false },
  );
  govde.addEventListener('touchend', parmakBit);
  govde.addEventListener('touchcancel', parmakBit);

  const nesne: AltSayfa & { sinif?: string } = {
    eleman: sayfa,
    sinif: s.sinif,
    kapat,
    guncelle(icerik: Node, yeniBaslik?: string) {
      acilis = performance.now();
      govde.replaceChildren(icerik);
      govde.scrollTop = 0;
      if (yeniBaslik !== undefined) baslik.textContent = yeniBaslik;
    },
  };
  acik = nesne;
  return nesne;
}
