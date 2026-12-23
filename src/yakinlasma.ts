/**
 * Sayfa yakınlaşması (iki parmakla büyütme, çift dokunuşla yakınlaşma) yalnız Güneş ekranında kapalıdır; öbür
 * ekranlarda, okuyucu ve Hakikatin Kaynağı sayfası dahil, tarayıcının yakınlaşması olduğu gibi kalır. main.ts her
 * ekran değişiminde, kaynak.ts sayfa açılıp kapanırken çağırır.
 *
 * Katmanlar:
 *  1. html[data-yakinlasmaz] → touch-action: pan-x pan-y (gunes.css): kaydırma serbest, yakınlaşma kapalı. Chrome ve
 *     Android WebView ile iOS 13+'taki bütün tarayıcılar (Safari, ana ekran uygulaması, iOS Chrome, Google uygulaması:
 *     hepsi WebKit) uyar. Asıl katman budur.
 *  2. gesturestart / gesturechange'te preventDefault: yalnız WebKit'in iki parmak olayları; yedek katman.
 *  3. viewport meta'sına maximum-scale=1: Chrome / Android WebView ve ölçek sınırlarını yok saymayan WKWebView'ler
 *     yakınlaşmayı kapatır, önceden kalmış yakınlaşmayı da 1'e indirir. Safari ve iOS Chrome bu sınırları yok sayar
 *     (ignoresViewportScaleLimits); onlarda zararsızdır.
 *  4. Ekrana yakınlaşmış gelinirse (visualViewport.scale > 1: başka ekranda büyütülmüş; Safari ve iOS Chrome'da sayfa
 *     programla uzaklaştırılamaz) kilit, kullanıcı parmaklarıyla 1'e inene dek kurulmaz; yoksa sayfa büyük kalır ve
 *     uzaklaştırılamazdı.
 *
 * Oku'da yakınlaşma yoktur (kaydırma ve sürükleme tek parmakla); başka ekranda ya da Menba'da büyütülmüş sayfa Oku'ya
 * büyük gelmesin diye ölçek 1'e döner (olcegiSifirla). Safari'de dönmez: orada html[data-buyumus] iki parmakla
 * küçültmeye izin verir (oku.css).
 */
const kok = document.documentElement;
const gorunum = window.visualViewport;
const meta = document.querySelector<HTMLMetaElement>('meta[name="viewport"]');
const ilkIcerik = meta?.content ?? '';
const kilitliIcerik = `${ilkIcerik.replace(/\s*,?\s*maximum-scale\s*=[^,]*/gi, '')}, maximum-scale=1`;
let istendi = false;
let sifirlama = 0;

/** Sayfa iki parmakla büyütülmüş mü (yuvarlama payıyla); o zaman tek parmak ekranı gezdirir, bir şeyi çekmez */
export const buyutulmus = (): boolean => (gorunum?.scale ?? 1) > 1.01;

gorunum?.addEventListener('resize', () => kok.toggleAttribute('data-buyumus', buyutulmus()));

/** Büyütülmüş sayfayı 1'e indirir (viewport sınırına uyan tarayıcılarda). Chrome sınırı ancak sayfa yeniden
 *  yerleşince uygular: kapanan alt sayfa en geç 400 ms'de kalkar, sınır ondan sonra kaldırılır. */
export function olcegiSifirla(): void {
  if (!meta || istendi || !buyutulmus()) return;
  meta.content = kilitliIcerik;
  window.clearTimeout(sifirlama);
  sifirlama = window.setTimeout(() => {
    if (!istendi) meta.content = ilkIcerik;
  }, 500);
}

function guncelle(): void {
  kok.toggleAttribute('data-yakinlasmaz', istendi && !buyutulmus());
}

/** WebKit'in iki parmak olayları: kilit kuruluyken varsayılan davranış (sayfa yakınlaşması) engellenir */
function hareketiEngelle(e: Event): void {
  if (kok.hasAttribute('data-yakinlasmaz')) e.preventDefault();
}

export function yakinlasmayiKapat(kapali: boolean): void {
  if (kapali === istendi) return;
  istendi = kapali;
  if (meta) meta.content = kapali ? kilitliIcerik : ilkIcerik;
  if (kapali) {
    document.addEventListener('gesturestart', hareketiEngelle, { passive: false });
    document.addEventListener('gesturechange', hareketiEngelle, { passive: false });
    gorunum?.addEventListener('resize', guncelle);
  } else {
    document.removeEventListener('gesturestart', hareketiEngelle);
    document.removeEventListener('gesturechange', hareketiEngelle);
    gorunum?.removeEventListener('resize', guncelle);
  }
  guncelle();
}
