// Yeni sürüm: site güncellenince service worker yeni dosyaları arka planda indirir ve hemen etkinleşir; ekranda
// görünmesi için sayfanın bir kez yenilenmesi gerekir. Yenileme kimsenin işini bölmez:
//  - uygulama yeni açıldıysa (ya da arka plandan yeni dönüldüyse) ve daha dokunulmadıysa hemen,
//  - dokunulduysa uygulama arka plana geçince yapılır.
// Video, kitap, açık bir sayfa ya da Kenz'de yarım kalmış bir arama varken (mesgul) beklenir; uygulama bir sonraki
// açılışta zaten yeni sürümle gelir.

export interface SurumOrtami {
  /** Yenilemek kullanıcının işini böler mi */
  mesgul(): boolean;
  /** Uygulama arka planda mı */
  gizli(): boolean;
  yenile(): void;
  simdi(): number;
  /** Kendiliğinden son yenilemenin zamanı (ms): yayın sırasında sunucular bir eski bir yeni sürüm verirse sayfa
      üst üste yenilenmesin diye saklanır */
  sonYenileme: { oku(): number; yaz(zaman: number): void };
  /** Sunucuda yeni sürüm var mı bak */
  denetle(): void;
}

export interface SurumIzleyici {
  /** Yeni sürüm etkinleşti */
  hazir(): void;
  /** Kullanıcı dokundu, yazdı ya da kaydırdı */
  dokunuldu(): void;
  /** Uygulama arka plana geçti ya da geri geldi */
  gorunurlukDegisti(): void;
}

/** Kendiliğinden iki yenileme arasında en az bu kadar beklenir */
export const YENILEME_ARASI = 60_000;
/** Uzun süre açık kalan uygulama geri gelince yeni sürüme en çok bu sıklıkta bakar (tarayıcı yalnız açılışta bakar) */
export const DENETIM_ARASI = 30 * 60_000;

export function surumIzleyici(o: SurumOrtami): SurumIzleyici {
  let yeniVar = false;
  let elDegdi = false;
  let sonDenetim = o.simdi();

  const dene = () => {
    if (!yeniVar || o.mesgul() || (elDegdi && !o.gizli())) return;
    const simdi = o.simdi();
    if (simdi - o.sonYenileme.oku() < YENILEME_ARASI) return;
    o.sonYenileme.yaz(simdi);
    o.yenile();
  };

  return {
    hazir() {
      yeniVar = true;
      dene();
    },
    dokunuldu() {
      elDegdi = true;
    },
    gorunurlukDegisti() {
      if (!o.gizli()) {
        elDegdi = false;
        if (o.simdi() - sonDenetim >= DENETIM_ARASI) {
          sonDenetim = o.simdi();
          o.denetle();
        }
      }
      dene();
    },
  };
}

const YENILEME_ANAHTARI = 'nuruhakikat.yenilendi';
const sonYenileme: SurumOrtami['sonYenileme'] = {
  oku() {
    try {
      return Number(sessionStorage.getItem(YENILEME_ANAHTARI)) || 0;
    } catch {
      return 0;
    }
  },
  yaz(zaman) {
    try {
      sessionStorage.setItem(YENILEME_ANAHTARI, String(zaman));
    } catch {
      // (depolama kapalıysa sınır tutulamaz; yenileme yine çalışır)
    }
  },
};

/** Sayfa, sitenin (service worker varsa onun sakladığı) son sürümünden mi: o sürümün index.html'i de bu sayfanın
 *  betiğini ve stilini mi açıyor */
async function sayfaGuncel(): Promise<boolean> {
  const sunulan = await (await fetch('./', { cache: 'no-cache' })).text();
  const dosyalar = document.querySelectorAll('script[type="module"][src], link[rel="stylesheet"][href]');
  return Array.from(dosyalar).every((d) => sunulan.includes((d.getAttribute('src') ?? d.getAttribute('href'))!));
}

/** Yeni sürüm bu kadar sürede inmezse beklenmez */
const BEKLEME_SINIRI = 20_000;

/** Adresteki video bu sürümde yok: ya yeni eklendi (paylaşılan bağlantıya dokunuldu, uygulama ise telefonda saklanan
 *  eski sürümüyle açıldı) ya da kaldırıldı. Yeni sürüm varsa inip etkinleşmesini bekler; sayfa yenilenince başka bir
 *  sürüm gelecekse true (yenilemek çağırana kalır). */
export async function yeniSurumuBekle(): Promise<boolean> {
  if (Date.now() - sonYenileme.oku() < YENILEME_ARASI) return false;
  const kayit = await navigator.serviceWorker?.getRegistration();
  await kayit?.update();
  const inen = kayit?.installing ?? kayit?.waiting;
  if (inen) {
    await new Promise<void>((bitti) => {
      setTimeout(bitti, BEKLEME_SINIRI);
      inen.addEventListener('statechange', () => (inen.state === 'activated' || inen.state === 'redundant') && bitti());
    });
  }
  if (await sayfaGuncel()) return false;
  sonYenileme.yaz(Date.now());
  return true;
}

/** Service worker'ı kurar ve yeni sürümü yukarıdaki kurallarla ekrana getirir */
export async function surumIzle(mesgul: () => boolean): Promise<void> {
  let kayit: ServiceWorkerRegistration | undefined;
  const izleyici = surumIzleyici({
    mesgul,
    gizli: () => document.visibilityState === 'hidden',
    yenile: () => location.reload(),
    simdi: () => Date.now(),
    sonYenileme,
    denetle: () => void kayit?.update().catch(() => undefined),
  });
  for (const olay of ['pointerdown', 'keydown', 'wheel'] as const) {
    window.addEventListener(olay, () => izleyici.dokunuldu(), { capture: true, passive: true });
  }
  document.addEventListener('visibilitychange', () => izleyici.gorunurlukDegisti());
  // Yeni sürüm inerken açılan (ya da yenilenen) sayfa kurulumun başını kaçırır, kütüphane ona haber vermez: etkinleşen
  // sürümün sayfayı devralması da haberdir. Sayfa daha açılırken devraldıysa o haber de gelmez, sürüme bir kez bakılır.
  // (İlk ziyarette sayfanın sürümü zaten yenidir.)
  const sw = navigator.serviceWorker;
  if (sw.controller) {
    sw.addEventListener('controllerchange', () => {
      // Etkinleşmesi bitmeden (Chrome'da bir saniye) istenen yenileme bekletilir; o arada bir ekran açan geri atılırdı
      const yeni = sw.controller;
      if (yeni?.state === 'activating') yeni.addEventListener('statechange', () => izleyici.hazir(), { once: true });
      else izleyici.hazir();
    });
    void sayfaGuncel().then((guncel) => guncel || izleyici.hazir(), () => undefined);
  }
  const { registerSW } = await import('virtual:pwa-register');
  registerSW({
    immediate: true,
    onNeedReload: () => izleyici.hazir(),
    onRegisteredSW: (_adres, k) => (kayit = k),
  });
}
