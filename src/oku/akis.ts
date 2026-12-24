// Oku sekmesi: kâinat kitabını "okumak" için dikey kısa video akışı (Reels gibi).
// Yukarı/aşağı kaydırınca bir sonraki video tam ekran gelir ve kendiliğinden oynar. Videolar her açılışta karışık
// sıradadır. Sağda üstten alta: Menba (Risale-i Nur'daki kaynak), Neşret (paylaşım bağlantısı) ve üç nokta
// (Ayarlar: hız ve çözünürlük).
import { karistir, videolar } from 'virtual:oku-videolar';
import damgaAdresi from '../assets/icons/dugum-beyaz.svg';
import { altSayfaAc, acikSayfa, type AltSayfa } from './alt-sayfa';
import { firlatmayiOnle } from './firlatma';
import { type Ayar, ayarIcerik, cozunurlukIcerik, cozunurlukYazisi, HIZLAR, hizIcerik, hizYazisi } from './hiz';
import { menbaIcerik } from './menba';
import { nesret } from './nesret';
import { ASIL_COZUNURLUK, karisik, KUCUK_COZUNURLUKLER, reelKaynagi, sureYazisi, surumAdresi, tipografik, type Video } from './ortak';
import { olcegiSifirla } from '../yakinlasma';

function el<K extends keyof HTMLElementTagNameMap>(etiket: K, sinif?: string, metin?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(etiket);
  if (sinif) e.className = sinif;
  if (metin !== undefined) e.textContent = metin;
  return e;
}

// Neşret: ortası boş, sekiz kısa ışın (neşretmek: yaymak; kullanıcının verdiği simge)
const NESRET_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 3.2v4.6M12 16.2v4.6M3.2 12h4.6M16.2 12h4.6M5.78 5.78l3.25 3.25M14.97 14.97l3.25 3.25M5.78 18.22l3.25-3.25M14.97 9.03l3.25-3.25"/></svg>';
const MENBA_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6.4C10.2 4.9 7.6 4.2 3.5 4.3v13.6c4.1-.1 6.7.6 8.5 2.1 1.8-1.5 4.4-2.2 8.5-2.1V4.3c-4.1-.1-6.7.6-8.5 2.1Zm0 0V20" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/></svg>';
// Üç nokta (yatay): ayarları açar
const DIGER_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><circle cx="5.5" cy="12" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="18.5" cy="12" r="1.6"/></svg>';
const OYNAT_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5L8 5.5Z" fill="currentColor"/></svg>';
const DURDUR_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 5.5h3v13h-3zM13.5 5.5h3v13h-3z" fill="currentColor"/></svg>';

const COZUNURLUK_ANAHTARI = 'oku-cozunurluk';

/** Cihazda saklanan çözünürlük (seçeneklerde yoksa ya da okunamazsa asıl: 720) */
function cozunurlukOku(secenekler: readonly number[]): number {
  try {
    const n = Number(localStorage.getItem(COZUNURLUK_ANAHTARI));
    if (secenekler.includes(n)) return n;
  } catch {
    // (gizli pencere, kapalı depolama)
  }
  return ASIL_COZUNURLUK;
}

function cozunurlukYaz(boy: number): void {
  try {
    localStorage.setItem(COZUNURLUK_ANAHTARI, String(boy));
  } catch {
    // (saklanamazsa bu açılışta geçerli kalır)
  }
}

/** Odak bir videodan ötekine geçerken aynı denetime taşınır */
const DENETIMLER = ['reel__video', 'reel__ilerleme', 'reel__dugme--menba', 'reel__dugme--nesret', 'reel__dugme--diger'];

interface Oge {
  v: Video;
  kok: HTMLElement;
  video: HTMLVideoElement;
  dolu: HTMLElement;
  uc: HTMLElement;
  zaman: HTMLElement;
  cubuk: HTMLElement;
  durum: HTMLElement;
  /** Durdurup başlatınca ortada kısa süre beliren soluk simge */
  isaret: HTMLElement;
  /** Üç nokta düğmesi: Normal dışındaki hız altında yazılı ("1,5×") */
  diger: HTMLButtonElement;
  digerAd: HTMLElement;
  /** Kullanıcı durdurdu (dokunarak, klavyeyle ya da kulaklık/medya tuşuyla): kendiliğinden başlamaz */
  elleDurdu: boolean;
  /** Başka videoya geçildi: geri gelince baştan başlar */
  ayrildi: boolean;
  /** Bir sonraki "pause" olayı uygulamanın kendi durdurmasından geliyor (kullanıcının durdurması sayılmaz) */
  uygulamaDurdurdu: boolean;
  /** Tarayıcı kendiliğinden oynatmaya izin vermedi: dokununca oynar */
  engellendi: boolean;
  /** Çözünürlük değişti, yeni kaynak yüklenince bu saniyeye gidilir (videodan ayrılınca silinir: baştan başlar) */
  bekleyenSaniye: number | null;
  /** Videonun geldiği son saniye (Safari, ağ hatası alan videoda currentTime'ı 0 verir) */
  sonSaniye: number;
}

export interface Akis {
  /** Oku sekmesi açıldı; video verilirse o videoya gidilir */
  goster(videoId?: string): void;
  /** İstenen video bu sürümde yok: başka video oynamaz, videonun kapağında beklenir. yeniSurum, sayfa yenilenecekse
      true (kapak durur), değilse false getirir (akış başlar, videonun bulunamadığı yazar) */
  bekle(videoId: string, yeniSurum: Promise<boolean>): void;
  /** Başka sekmeye geçildi */
  ayril(): void;
  aktifVideo(): string;
}

export interface AkisSecenek {
  /** Akışta video değişti (adres #/oku/<id>, sekmenin adı videonunki olur) */
  adresDegisti(v: Video): void;
  /** Oku'dan çık (Escape); sağa kaydırma ve telefonun geri tuşu da aynı yere gider */
  cik(): void;
  /** Çıkış ipucu gösterildi (ekran hafifçe sağa itilip altındaki sekme gösterilir) */
  ipucuGosterildi?(): void;
}

export interface AkisIpucu {
  /** Kullanıcı sağa kaydırmaya başladı: ipucu kalkar */
  ipucuGizle(): void;
}

const IPUCU_ANAHTARI = 'nuruhakikat.oku.kaydirIpucu';

export function akisBaslat(kok: HTMLElement, { adresDegisti, cik, ipucuGosterildi }: AkisSecenek): Akis & AkisIpucu {
  const akis = el('div', 'akis');
  akis.setAttribute('role', 'feed');
  akis.setAttribute('aria-label', 'Oku: videolar');
  // Oku tam ekrandır: başlık yalnız ekran okuyucular içindir.
  const baslik = el('h1', 'visually-hidden', 'Oku');
  const bildirim = el('div', 'akis__bildirim');
  bildirim.setAttribute('role', 'status');
  bildirim.setAttribute('aria-live', 'polite');
  // Videonun üstünde yazan hata ekran okuyucuya buradan söylenir
  const duyuru = el('div', 'visually-hidden');
  duyuru.setAttribute('role', 'status');
  // Çıkış düğmesi olmadığı için ilk açılışta bir kez: soldan sağa akan bir ışık izi ve kısa yazı.
  const ipucu = el('div', 'akis__ipucu');
  ipucu.setAttribute('role', 'status');
  const ipucuIz = el('span', 'akis__ipucu-iz');
  ipucuIz.setAttribute('aria-hidden', 'true');
  const ipucuYazi = el('span', 'akis__ipucu-yazi');
  ipucu.append(ipucuIz, ipucuYazi);
  // Klavye ve ekran okuyucu için çıkış: ekranda görünmez, yalnız klavyeyle odaklanınca belirir
  // (dokunmatikte çıkış sağa kaydırmak, telefonun geri tuşu; klavyede Escape).
  const cikis = el('button', 'akis__cik', 'Oku’dan çık');
  cikis.type = 'button';
  cikis.addEventListener('click', () => cik());
  kok.append(baslik, cikis, akis, bildirim, duyuru, ipucu);

  let etkin = false;
  let aktif = 0;
  let cerceve = 0;
  let ipucuZamanlayici = 0;
  /** Oynatma hızı (hız sayfasından): akıştaki bütün videolara uygulanır */
  let hiz = 1;
  /** Çözünürlük seçenekleri: asıl (720p) ve derlemede bulunan küçük sürümler; hiç küçük sürüm yoksa seçim yok */
  const kucukler = KUCUK_COZUNURLUKLER.filter((b) => videolar.some((v) => v.surumler?.some((s) => s.boy === b)));
  const cozunurluklar: number[] = kucukler.length ? [ASIL_COZUNURLUK, ...kucukler] : [];
  /** Seçili çözünürlük (cihazda saklanır); bir videonun o sürümü yoksa asıl video oynar */
  let cozunurluk = cozunurlukOku(cozunurluklar);
  /** Oku bu açılışta henüz gösterilmedi: ilk gösterimde istenen video (paylaşılan bağlantı) akışın başına alınır */
  let ilkGosterim = true;
  /** Yeni sürümü beklenen videonun kapağı (bekle) */
  let bekleyen: HTMLElement | null = null;

  // Her açılışta başka bir sıra (uçtan uca denemelerde listedeki sıra)
  const sira = karistir ? karisik(videolar) : videolar;
  const ogeler: Oge[] = sira.map((v, i) => {
    const art = el('article', 'reel');
    art.dataset.id = v.id;
    if (v.yaziKenarda) art.dataset.yaziKenarda = '';
    art.setAttribute('aria-posinset', String(i + 1));
    art.setAttribute('aria-setsize', String(sira.length));
    art.setAttribute('aria-label', tipografik(v.baslik));

    const sahne = el('div', 'reel__sahne');
    const video = el('video', 'reel__video');
    video.playsInline = true;
    video.setAttribute('webkit-playsinline', '');
    video.loop = true;
    video.preload = 'none';
    // Seçili hız: yeniden yüklenince de (load()) korunur
    video.defaultPlaybackRate = hiz;
    video.playbackRate = hiz;
    // kapak (poster) yalnız aktif videoda ve iki yanındakilerde: afisHazirla()
    video.disableRemotePlayback = true;
    // Görünür bir düğme eklemeden klavye ve ekran okuyucuyla da durdurulabilsin
    video.tabIndex = 0;
    video.setAttribute('role', 'button');

    const karartma = el('div', 'reel__karartma');
    karartma.setAttribute('aria-hidden', 'true');
    const durum = el('div', 'reel__durum');
    durum.setAttribute('aria-hidden', 'true');
    const isaret = el('div', 'reel__isaret');
    isaret.setAttribute('aria-hidden', 'true');

    // Ekranın üstünde yazı yoktur. En altta çok küçük, videonun geçtiği yer ("On Yedinci Lem’a") ve sağ altta
    // soluk Nur-u Hakikat imi; ikisi de dokunulmaz (dokunuş videoya geçer).
    const baslikEl = el('h2', 'visually-hidden', tipografik(v.baslik));
    const kaynak = el('p', 'reel__kaynak', reelKaynagi(v));
    kaynak.setAttribute('aria-hidden', 'true');
    const damga = el('img', 'reel__damga');
    damga.src = damgaAdresi;
    damga.alt = '';
    damga.setAttribute('aria-hidden', 'true');
    damga.draggable = false;

    const alt = el('div', 'reel__alt');
    const cubuk = el('div', 'reel__ilerleme');
    cubuk.setAttribute('role', 'slider');
    cubuk.setAttribute('aria-label', 'Videoda konum');
    cubuk.setAttribute('aria-valuemin', '0');
    cubuk.setAttribute('aria-valuemax', '100');
    cubuk.setAttribute('aria-valuenow', '0');
    cubuk.tabIndex = 0;
    const dolu = el('span', 'reel__ilerleme-dolu');
    // Sürüklerken görünen tutamak ve zaman ("0:42 / 2:05")
    const uc = el('span', 'reel__ilerleme-uc');
    const zaman = el('span', 'reel__zaman');
    zaman.setAttribute('aria-hidden', 'true');
    cubuk.append(dolu, uc);
    alt.append(zaman, cubuk);

    const dugmeler = el('div', 'reel__dugmeler');
    const nesretD = el('button', 'reel__dugme reel__dugme--nesret');
    nesretD.type = 'button';
    nesretD.innerHTML = NESRET_SVG;
    nesretD.append(el('span', 'reel__dugme-ad', 'Neşret'));
    nesretD.setAttribute('aria-label', `Neşret: ${tipografik(v.baslik)} bağlantısını paylaş`);
    const menbaD = el('button', 'reel__dugme reel__dugme--menba');
    menbaD.type = 'button';
    menbaD.innerHTML = MENBA_SVG;
    menbaD.append(el('span', 'reel__dugme-ad', 'Menba'));
    menbaD.setAttribute('aria-label', `Menba: ${tipografik(v.baslik)} videosunun kaynağı`);
    menbaD.setAttribute('aria-haspopup', 'dialog');
    // Neşret'in altında yazısız üç nokta; hız Normal değilse altında küçük hız yazısı ("1,5×")
    const digerD = el('button', 'reel__dugme reel__dugme--diger');
    digerD.type = 'button';
    digerD.innerHTML = DIGER_SVG;
    const digerAd = el('span', 'reel__dugme-ad');
    digerAd.hidden = true;
    digerD.append(digerAd);
    digerD.setAttribute('aria-haspopup', 'dialog');
    dugmeler.append(menbaD, nesretD, digerD);

    sahne.append(video, karartma, durum, isaret, baslikEl, kaynak, damga, alt, dugmeler);
    art.append(sahne);
    akis.append(art);

    const oge: Oge = {
      v,
      kok: art,
      video,
      dolu,
      uc,
      zaman,
      cubuk,
      durum,
      isaret,
      diger: digerD,
      digerAd,
      elleDurdu: false,
      ayrildi: false,
      uygulamaDurdurdu: false,
      bekleyenSaniye: null,
      sonSaniye: 0,
      engellendi: false,
    };
    hizDugmesiGuncelle(oge);

    nesretD.addEventListener('click', async () => {
      const sonuc = await nesret(v);
      if (sonuc === 'kopyalandi') bildir('Bağlantı kopyalandı');
      else if (sonuc === 'olmadi') bildir('Bağlantı paylaşılamadı');
    });
    menbaD.addEventListener('click', () => {
      // Sayfa açıkken videonun üstündeki yazılar ve düğmeler çekilir.
      kok.dataset.sayfa = '';
      ipucuGizle();
      const menba = menbaIcerik(v);
      altSayfaAc({
        baslik: 'Menba',
        icerik: menba.icerik,
        modal: true,
        sinif: 'alt-sayfa--menba',
        kapaninca: () => {
          delete kok.dataset.sayfa;
          menba.kaldir();
          olcegiSifirla();
        },
      });
    });
    digerD.addEventListener('click', () => ayarSayfasiAc());

    // Videoya dokunmak (ya da odaklıyken Enter): hata varsa yeniden dener, değilse durdurur / sürdürür.
    const dokun = () => {
      if (ogeler[aktif] !== oge) return;
      if (art.dataset.durum === 'hata') {
        oge.elleDurdu = false;
        void oynat(oge);
      } else durdurSurdur(oge);
    };
    sahne.addEventListener('click', (e) => {
      if ((e.target as Element).closest('button, .reel__ilerleme')) return;
      dokun();
    });
    video.addEventListener('keydown', (e) => {
      if (e.key !== 'Enter') return;
      e.preventDefault();
      dokun();
    });

    video.addEventListener('play', () => {
      oge.elleDurdu = false;
      durumGoster(oge);
    });
    video.addEventListener('pause', () => {
      // Uygulamanın kendi durdurmaları dışındaki her durdurma (kulaklık, medya tuşu, bildirim denetimleri)
      // kullanıcının durdurması sayılır; video kendiliğinden yeniden başlamaz. (Hata alan videoyu tarayıcı durdurur.)
      if (!oge.uygulamaDurdurdu && !video.error && etkin && ogeler[aktif] === oge && document.visibilityState === 'visible') oge.elleDurdu = true;
      oge.uygulamaDurdurdu = false;
      durumGoster(oge);
    });
    video.addEventListener('playing', () => {
      durumGoster(oge);
      // Dışarıdan (medya tuşuyla) başlatılan oynatmada da ilerleme çizgisi yürüsün; görünmeyen video oynamasın.
      if (ogeler[aktif] === oge && etkin) dongu();
      else durdur(oge);
    });
    video.addEventListener('waiting', () => durumGoster(oge, 'bekliyor'));
    video.addEventListener('canplaythrough', () => {
      if (ogeler[aktif] === oge && etkin) siradakiniHazirla();
    });
    video.addEventListener('loadedmetadata', () => {
      const saniye = oge.bekleyenSaniye;
      if (saniye === null) return;
      oge.bekleyenSaniye = null;
      video.currentTime = Math.min(saniye, Math.max(0, video.duration - 0.25));
    });
    video.addEventListener('error', () => {
      durumGoster(oge, 'hata');
      if (ogeler[aktif] === oge && etkin) duyuru.textContent = hataYazisi();
    });
    video.addEventListener('loadedmetadata', () => cubukGuncelle(oge));
    video.addEventListener('timeupdate', () => {
      if (video.currentTime) oge.sonSaniye = video.currentTime;
      if (video.paused) cubukGuncelle(oge);
    });

    ilerlemeSurukle(oge);
    durumGoster(oge);
    return oge;
  });

  // iPhone (Safari) sesli oynatma iznini her <video> öğesine ayrı verir: izin, dokunuş sırasında çağrılan play() ya da
  // load() ile o öğeye bir kez verilir. Uygulamadaki ilk dokunuşta (menüdeki simge, Kenz kartı, video) hepsininki
  // alınır; yoksa kaydırınca gelen her video ayrıca dokunulmasını beklerdi. (Kaynağı verilmemiş videoda load() ağ
  // kullanmaz. Ekrandaki video baştan yüklenmez: dokunulunca kendi play()'iyle izin alır. Kendiliğinden oynamış,
  // yarıda bırakılmış video da: izni vardır, kaldığı yer silinmesin.)
  document.addEventListener(
    'click',
    () => {
      for (const o of ogeler) if (ogeler[aktif] !== o || (!etkin && !o.video.currentTime)) o.video.load();
    },
    { capture: true, once: true },
  );

  function hizDugmesiGuncelle(o: Oge): void {
    o.digerAd.textContent = hiz === 1 ? '' : hizYazisi(hiz);
    o.digerAd.hidden = hiz === 1;
    o.diger.setAttribute(
      'aria-label',
      cozunurluklar.length ? `Ayarlar: hız ${hizYazisi(hiz)}, çözünürlük ${cozunurlukYazisi(cozunurluk)}` : `Oynatma hızı: ${hizYazisi(hiz)}`,
    );
  }

  function hizUygula(yeni: number): void {
    if (!HIZLAR.includes(yeni as (typeof HIZLAR)[number])) return;
    hiz = yeni;
    for (const o of ogeler) {
      o.video.defaultPlaybackRate = hiz;
      o.video.playbackRate = hiz;
      hizDugmesiGuncelle(o);
    }
  }

  /** Seçili çözünürlükteki video (o sürüm yoksa asıl video) */
  function videoAdresi(v: Video): string {
    return import.meta.env.BASE_URL + surumAdresi(v, cozunurluk);
  }

  /** Video yeniden yüklenecek: kaldığı saniyeden sürsün (art arda yüklenirken önceki daha yüklenmediyse onun beklediği
      saniyeden); ayrılınan video baştan başlar */
  function yeriniSakla(o: Oge): void {
    const saniye = o.bekleyenSaniye ?? (o.video.currentTime || o.sonSaniye);
    o.bekleyenSaniye = !o.ayrildi && saniye > 0.05 ? saniye : null;
  }

  /** Videodan ayrılındı: geri gelince baştan başlar */
  function yeriniUnut(o: Oge): void {
    o.bekleyenSaniye = null;
    o.sonSaniye = 0;
  }

  /** Çözünürlük değişince kaynağı yüklenmiş videolar yeni sürüme geçer: izlenen video kaldığı saniyeden, oynuyorsa
      oynayarak; ayrılınan videolar geri gelince yine baştan başlar */
  function cozunurlukUygula(yeni: number): void {
    if (!cozunurluklar.includes(yeni) || yeni === cozunurluk) return;
    cozunurluk = yeni;
    cozunurlukYaz(yeni);
    for (const o of ogeler) {
      hizDugmesiGuncelle(o);
      const v = o.video;
      const eski = v.getAttribute('src');
      const adres = videoAdresi(o.v);
      if (!eski || eski === adres) continue;
      const oynuyordu = !v.paused;
      yeriniSakla(o);
      // Kaynağın değişmesi videoyu "pause" olayı olmadan durdurur (önce pause() çağrılmaz: olayı düşer ve
      // uygulamaDurdurdu takılı kalırdı); oynuyorduysa yeni kaynakla yeniden oynar.
      v.src = adres;
      if (oynuyordu) void oynat(o);
    }
  }

  /** Seçenekler ya da ayar satırları açılınca bu süre içindeki dokunuş (çift dokunuşun ikincisi) seçim sayılmaz */
  let secimAcildi = 0;
  /** (klavyeyle seçimde detail 0'dır) */
  const dokunusla = (tik: MouseEvent) => tik.detail !== 0;
  const erken = (tik: MouseEvent) => dokunusla(tik) && tik.timeStamp - secimAcildi < 350;

  /** Bir ayarın seçenekleri: seçilen hemen uygulanır, sayfa kapanır */
  function secimIcerik(ayar: Ayar, sayfa: () => AltSayfa, geri?: () => void): HTMLElement {
    secimAcildi = performance.now();
    if (ayar === 'hiz') {
      return hizIcerik(
        hiz,
        (h, tik) => {
          if (erken(tik)) return;
          const degisti = h !== hiz;
          hizUygula(h);
          sayfa().kapat({ dokunusuTut: dokunusla(tik) });
          if (degisti) bildir(`Hız: ${hizYazisi(h)}`);
        },
        geri,
      );
    }
    return cozunurlukIcerik(
      cozunurluklar,
      cozunurluk,
      (c, tik) => {
        if (erken(tik)) return;
        const degisti = c !== cozunurluk;
        cozunurlukUygula(c);
        sayfa().kapat({ dokunusuTut: dokunusla(tik) });
        if (degisti) bildir(`Çözünürlük: ${cozunurlukYazisi(c)}`);
      },
      geri,
    );
  }

  /** Klavyeyle açıldıysa odak verilen öğeye gelir ve görünür kalır (dokunuşla açılınca odak çerçevesi görünmesin) */
  function klavyeOdagi(sayfa: AltSayfa, secici: string): void {
    const hedef = sayfa.eleman.querySelector<HTMLElement>(secici);
    if (!hedef || !('klavye' in document.documentElement.dataset)) {
      sayfa.eleman.focus({ preventScroll: true });
      return;
    }
    hedef.focus({ preventScroll: true });
    // Alçak ekranda sayfa kayar: odaklanan görünür kalsın (sayfa kayarak açılırken de oranlar aynıdır)
    const govde = hedef.closest<HTMLElement>('.alt-sayfa__govde');
    if (govde) {
      const g = govde.getBoundingClientRect();
      const r = hedef.getBoundingClientRect();
      if (r.bottom > g.bottom) govde.scrollTop += r.bottom - g.bottom;
      else if (r.top < g.top) govde.scrollTop -= g.top - r.top;
    }
  }

  const SECILI = '.hiz__secenek[aria-pressed="true"]';

  /** Üç nokta: altta "Hız" ve "Çözünürlük" satırları; satıra dokununca o ayarın seçenekleri. Küçük sürüm yoksa
      doğrudan hız seçenekleri. */
  function ayarSayfasiAc(): void {
    kok.dataset.sayfa = '';
    ipucuGizle();
    let sayfa: AltSayfa;
    const ana = (): HTMLElement => {
      secimAcildi = performance.now();
      return ayarIcerik({ hiz: hizYazisi(hiz), cozunurluk: cozunurlukYazisi(cozunurluk) }, (ayar, tik) => {
        if (erken(tik)) return;
        const baslik = ayar === 'hiz' ? 'Hız' : 'Çözünürlük';
        const geri = () => {
          sayfa.guncelle(ana(), 'Ayarlar');
          klavyeOdagi(sayfa, `.ayar__satir[data-ayar="${ayar}"]`);
        };
        sayfa.guncelle(secimIcerik(ayar, () => sayfa, geri), baslik);
        klavyeOdagi(sayfa, SECILI);
      });
    };
    const dogrudan = !cozunurluklar.length;
    sayfa = altSayfaAc({
      baslik: dogrudan ? 'Hız' : 'Ayarlar',
      icerik: dogrudan ? secimIcerik('hiz', () => sayfa) : ana(),
      modal: true,
      sinif: 'alt-sayfa--hiz',
      kapaninca: () => {
        delete kok.dataset.sayfa;
        olcegiSifirla();
      },
    });
    klavyeOdagi(sayfa, dogrudan ? SECILI : '.ayar__satir');
  }

  /** Oku'nun ilk gösteriminde istenen video (paylaşılan bağlantı, Kenz'deki kart) akışın başına alınır; gerisi
      karışık sırayla altından gelir. */
  function basaAl(i: number): void {
    const [o] = ogeler.splice(i, 1);
    ogeler.unshift(o);
    akis.prepend(o.kok);
    siraYaz();
  }

  function siraYaz(): void {
    for (const [j, x] of ogeler.entries()) x.kok.setAttribute('aria-posinset', String(j + 1));
  }

  /** Videonun akıştaki yeri. (Android telefonların çoğunda ekranın boyu kesirlidir: sıra × clientHeight, sıra
      ilerledikçe kayardı.) */
  const yeri = (i: number): number => ogeler[i].kok.offsetTop;

  /** Akışın sonu yoktur: sona yaklaşınca baştaki videolar sona taşınır (listenin yarısı, geri kaydırınca yine gelsin
      diye üstte kalır). Ekrandaki video DOM'da yerinden oynamaz, kesilmeden sürer. */
  function sonuUzat(): void {
    const k = aktif - Math.floor(ogeler.length / 2);
    if (k < 1 || ogeler.length - aktif > 3) return;
    ogeler.push(...ogeler.splice(0, k));
    akis.append(...ogeler.slice(-k).map((o) => o.kok));
    aktif -= k;
    akis.scrollTop = yeri(aktif);
    siraYaz();
    hazirla(aktif); // (sıradaki video değişti: kapağı ve başı insin)
  }
  // Kaydırma durulunca ve parmak ekranda değilken (süren kaydırmanın altından video çekilmesin). Kaydırma sürerken
  // adresle başka videoya geçildiyse tarayıcı iki videonun arasında kalabilir: ekrandaki video yerine oturur.
  let parmakVar = false;
  let durulma = 0;
  const duruldu = () => {
    if (!etkin || parmakVar || yerineTutuluyor) return;
    if (Math.abs(akis.scrollTop - yeri(aktif)) > 2) git(aktif);
    else sonuUzat();
  };
  const durulunca = () => {
    window.clearTimeout(durulma);
    durulma = window.setTimeout(duruldu, 250);
  };
  akis.addEventListener('scroll', durulunca, { passive: true });
  for (const olay of ['touchstart', 'touchend', 'touchcancel'] as const) {
    akis.addEventListener(
      olay,
      (e) => {
        parmakVar = e.touches.length > 0;
        durulunca();
      },
      { passive: true },
    );
  }

  function bildir(metin: string): void {
    bildirim.textContent = metin;
    bildirim.classList.add('gorunur');
    window.clearTimeout(Number(bildirim.dataset.zaman));
    bildirim.dataset.zaman = String(window.setTimeout(() => bildirim.classList.remove('gorunur'), 2200));
  }

  function hataYazisi(): string {
    return navigator.onLine === false
      ? 'İnternet bağlantısı yok. Bağlanınca video kendiliğinden sürer.'
      : 'Video açılamadı. Yeniden denemek için dokunun.';
  }

  function ipucuGoster(): void {
    // Görüldü sayılması gösterildiği anda: açılır açılmaz Menba'ya dokunan ya da çıkan kullanıcı ipucunu kaçırmaz.
    try {
      localStorage.setItem(IPUCU_ANAHTARI, '1');
    } catch {
      // depolama kapalıysa her açılışta gösterilir
    }
    // Fareyle sürükleyerek çıkılmaz; dokunmatik olmayan ekranda Escape söylenir.
    const dokunmatik = window.matchMedia('(pointer: coarse)').matches;
    ipucuYazi.textContent = dokunmatik ? 'Çıkmak için sağa kaydırın' : 'Çıkmak için Esc tuşuna basın';
    ipucu.classList.toggle('akis__ipucu--tus', !dokunmatik);
    ipucu.classList.add('gorunur');
    if (dokunmatik) ipucuGosterildi?.();
    window.clearTimeout(ipucuZamanlayici);
    ipucuZamanlayici = window.setTimeout(ipucuGizle, 4200);
  }

  function ipucuGizle(): void {
    window.clearTimeout(ipucuZamanlayici);
    if (!ipucu.classList.contains('gorunur')) {
      // zaten söndü (ya da hiç gösterilmedi): bekleyen yazı temizliği iptal edilmiş olabilir, şimdi temizle
      ipucuYazi.textContent = '';
      return;
    }
    ipucu.classList.remove('gorunur');
    // Söndükten sonra yazı da kalkar; ekran okuyucu eski bir yönergeyi bulmasın.
    ipucuZamanlayici = window.setTimeout(() => (ipucuYazi.textContent = ''), 450);
  }

  function durumGoster(o: Oge, ozel?: 'bekliyor' | 'hata'): void {
    const v = o.video;
    let hal = '';
    if (ozel === 'hata' || v.error) hal = 'hata';
    else if (ozel === 'bekliyor' && !v.paused) hal = 'bekliyor';
    else if (v.paused && o.engellendi) hal = 'dokun';
    else if (v.paused && o.elleDurdu) hal = 'durdu';
    o.kok.dataset.durum = hal;
    // Durdurulunca ortada kalıcı simge yoktur (yalnız kısa süre beliren işaret); tarayıcı kendiliğinden
    // oynatmaya izin vermediyse soluk oynat simgesi dokununcaya kadar kalır.
    if (hal === 'dokun') o.durum.innerHTML = OYNAT_SVG;
    else if (hal === 'hata') o.durum.textContent = hataYazisi();
    else o.durum.replaceChildren();
    // (ilk çizimde ogeler henüz yok, duyuru da boştur)
    if (hal !== 'hata' && duyuru.textContent && ogeler[aktif] === o) duyuru.textContent = '';
    const ne = hal === 'hata' ? 'yeniden dene' : v.paused ? 'oynat' : 'durdur';
    v.setAttribute('aria-label', `${tipografik(o.v.baslik)}: ${ne}`);
  }

  function cubukGuncelle(o: Oge): void {
    const v = o.video;
    const oran = v.duration > 0 ? v.currentTime / v.duration : 0;
    o.dolu.style.transform = `scaleX(${oran})`;
    o.uc.style.transform = `translateX(${(oran * 100).toFixed(3)}%)`;
    o.cubuk.setAttribute('aria-valuenow', String(Math.round(oran * 100)));
    const simdi = sureYazisi(Math.floor(v.currentTime));
    o.cubuk.setAttribute('aria-valuetext', simdi);
    if (o.cubuk.classList.contains('suruklenen')) {
      const toplam = el('span', 'reel__zaman-toplam', ` / ${sureYazisi(v.duration > 0 ? v.duration : o.v.sure)}`);
      o.zaman.replaceChildren(simdi, toplam);
    }
  }

  function dongu(): void {
    cancelAnimationFrame(cerceve);
    const adim = () => {
      const o = ogeler[aktif];
      if (o) cubukGuncelle(o);
      if (etkin && o && !o.video.paused) cerceve = requestAnimationFrame(adim);
    };
    cerceve = requestAnimationFrame(adim);
  }

  /** Kapak görselini aktif video ve iki yanındakiler için verir: video sayısı arttıkça açılışta bütün kapaklar
      indirilmesin; kaydırınca gelen videonun kapağı hazırdır. Safari kapağı play() çağrılınca, video daha inmemişken
      kaldırır: ilk kare gelene dek siyah kalmasın diye aynı görsel videonun arkasında zemin olarak da durur. */
  function afisHazirla(i: number): void {
    for (let j = Math.max(0, i - 1); j <= Math.min(ogeler.length - 1, i + 1); j++) {
      const { v, video } = ogeler[j];
      if (video.getAttribute('poster')) continue;
      video.poster = import.meta.env.BASE_URL + v.kapak;
      video.style.backgroundImage = `url("${video.poster}")`;
    }
  }

  /** Kaynağı yalnız aktif video ve bir sonraki için yükler (açılışta ve öteki sekmelerde ağ kullanılmaz). İkiden
      uzakta kalanlarınkini, bir de hızlı geçildiği için daha oynayacak kadar inmemiş olanlarınkini bırakır: ağ
      izlenen videoya kalır. */
  function hazirla(i: number): void {
    afisHazirla(i);
    const o = ogeler[i];
    o.video.preload = 'auto';
    if (!o.video.getAttribute('src')) o.video.src = videoAdresi(o.v);
    for (const [j, x] of ogeler.entries()) {
      if (j === i || j === i + 1) continue;
      x.video.preload = 'none';
      if (Math.abs(j - i) > 2 || x.video.readyState < HTMLMediaElement.HAVE_FUTURE_DATA) birak(x);
    }
    if (o.video.readyState === HTMLMediaElement.HAVE_ENOUGH_DATA) siradakiniHazirla();
  }

  /** Sıradaki videonun başı, izlenen video duraklamadan oynayacak kadar inince iner (canplaythrough): yavaş ağda ilk
      kareyi geciktirmez */
  function siradakiniHazirla(): void {
    const o = ogeler[aktif + 1];
    if (!o) return;
    o.video.preload = 'metadata';
    if (!o.video.getAttribute('src')) o.video.src = videoAdresi(o.v);
  }

  /** Geride kalan videonun inen verisi ve çözücüsü telefonun belleğinde kalmasın (uzun akışta iPhone sayfayı
      kapatabilir); geri gelince yeniden yüklenir, zaten baştan başlar. */
  function birak(o: Oge): void {
    if (!o.video.getAttribute('src')) return;
    o.video.removeAttribute('src');
    o.video.load();
    // (load() sıradaki "pause" olayını düşürür; işareti takılı kalmasın)
    o.uygulamaDurdurdu = false;
    yeriniUnut(o);
    cubukGuncelle(o);
    durumGoster(o);
  }

  /** Kaynağı yeniden yükler (ağ kopunca); izlenen video kaldığı saniyeden sürer */
  function yenidenYukle(o: Oge): void {
    yeriniSakla(o);
    o.video.load();
  }

  /** Kilit ekranında ve kulaklık denetimlerinde videonun adı, geçtiği yer ve görseli */
  function medyaBilgisi(v: Video): void {
    if (!('mediaSession' in navigator) || typeof MediaMetadata !== 'function') return;
    const gorsel = v.kart ? { yol: v.kart, sizes: '396x704', type: 'image/webp' } : { yol: v.onizleme, sizes: '720x1280', type: 'image/jpeg' };
    navigator.mediaSession.metadata = new MediaMetadata({
      title: tipografik(v.baslik),
      artist: tipografik([v.kitap, v.sayfa ? `${v.sayfa}. sayfa` : ''].filter(Boolean).join(' · ')),
      album: 'Nur-u Hakikat',
      artwork: [{ src: new URL(import.meta.env.BASE_URL + gorsel.yol, document.baseURI).href, sizes: gorsel.sizes, type: gorsel.type }],
    });
  }

  /** Uygulamanın kendi durdurması (sekme değişimi, kaydırma, arka plan); kullanıcının durdurması sayılmaz. */
  function durdur(o: Oge): void {
    if (o.video.paused) return;
    o.uygulamaDurdurdu = true;
    o.video.pause();
  }

  async function oynat(o: Oge): Promise<void> {
    const v = o.video;
    if (!v.getAttribute('src')) hazirla(ogeler.indexOf(o));
    // Hata almış video (önceden yüklenirken ya da izlenirken ağ gidince) yeniden yüklenir.
    if (v.error) yenidenYukle(o);
    try {
      await v.play();
      o.engellendi = false;
    } catch (e) {
      if ((e as DOMException)?.name !== 'NotAllowedError') return;
      // Tarayıcı kendiliğinden (sesli) oynatmaya izin vermedi: video durur, ortada soluk oynat simgesi
      // kalır; dokununca sesli oynar (sessiz oynatma ya da ses düğmesi yoktur).
      o.engellendi = true;
      durumGoster(o);
      return;
    }
    // Oynatma başlarken kullanıcı başka videoya ya da sekmeye geçtiyse durdur.
    if (ogeler[aktif] !== o || !etkin) durdur(o);
  }

  function durdurSurdur(o: Oge): void {
    if (o.video.paused) {
      o.elleDurdu = false;
      // (kendiliğinden oynatma engellenmişken ilk dokunuşta ortada zaten oynat simgesi var)
      if (!o.engellendi) isaretGoster(o, OYNAT_SVG);
      void oynat(o);
    } else {
      o.elleDurdu = true;
      isaretGoster(o, DURDUR_SVG);
      o.video.pause();
    }
    durumGoster(o);
  }

  /** Ortada kısa süre beliren soluk, küçük simge (durdurunca ‖, başlatınca ▶) */
  function isaretGoster(o: Oge, svg: string): void {
    const i = o.isaret;
    i.innerHTML = svg;
    i.classList.remove('gorunur');
    void i.offsetWidth; // (art arda dokunuşta canlandırma baştan başlasın)
    i.classList.add('gorunur');
  }

  function aktifYap(i: number): void {
    if (i < 0 || i >= ogeler.length) return;
    const onceki = ogeler[aktif];
    let odak: string | undefined;
    if (i !== aktif) {
      const a = document.activeElement;
      if (a instanceof HTMLElement && onceki.kok.contains(a)) odak = DENETIMLER.find((s) => a.classList.contains(s));
      durdur(onceki);
      onceki.ayrildi = true;
      yeriniUnut(onceki);
      onceki.elleDurdu = false;
      onceki.engellendi = false;
      durumGoster(onceki);
      aktif = i;
    }
    const o = ogeler[i];
    for (const x of ogeler) x.kok.toggleAttribute('data-aktif', x === o);
    // Klavyeyle video değişince odak yeni videonun aynı denetimine geçer (eski, görünmeyen videoda kalmaz).
    if (odak) o.kok.querySelector<HTMLElement>(`.${odak}`)?.focus({ preventScroll: true });
    // Sekme gizliyken (ana ekrandayken) ne video indirilir ne de adres değişir; yalnız açılınca ilk görünecek
    // videonun kapağı hazır olur (Oku kayarak açılırken siyah kare görünmesin).
    afisHazirla(i);
    if (!etkin) return;
    hazirla(i);
    adresDegisti(o.v);
    medyaBilgisi(o.v);
    if (o.ayrildi) {
      o.ayrildi = false;
      yeriniUnut(o);
      o.video.currentTime = 0;
    }
    if (!o.elleDurdu) void oynat(o);
  }

  /** Telefon döndürüldü: akış, tarayıcının yarım kalan kaydırması bitene dek aktif videoda tutuluyor */
  let yerineTutuluyor = false;

  // Ekranın en az %60'ını kaplayan video aktif olur.
  const gozcu = new IntersectionObserver(
    (girdiler) => {
      for (const g of girdiler) {
        if (yerineTutuluyor || !g.isIntersecting || g.intersectionRatio < 0.6) continue;
        const i = ogeler.findIndex((o) => o.kok === g.target);
        if (i >= 0 && (i !== aktif || !ogeler[i].kok.hasAttribute('data-aktif'))) aktifYap(i);
      }
    },
    { root: akis, threshold: [0.6] },
  );
  for (const o of ogeler) gozcu.observe(o.kok);

  function git(i: number, yumusak = true): void {
    const hedef = Math.max(0, Math.min(ogeler.length - 1, i));
    akis.scrollTo({ top: yeri(hedef), behavior: yumusak && !azaltilmisHareket() ? 'smooth' : 'auto' });
  }

  function azaltilmisHareket(): boolean {
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  // Klavye (masaüstü): ↑/↓ video değiştirir, boşluk durdurur, Escape çıkar.
  document.addEventListener('keydown', (e) => {
    if (!etkin || e.defaultPrevented || acikSayfa() || e.altKey || e.ctrlKey || e.metaKey) return;
    const hedef = e.target as Element;
    if (hedef.closest('input, textarea, [contenteditable]')) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      cik();
    } else if (e.key === 'ArrowDown' || e.key === 'PageDown') {
      e.preventDefault();
      git(aktif + 1);
    } else if (e.key === 'ArrowUp' || e.key === 'PageUp') {
      e.preventDefault();
      git(aktif - 1);
    } else if (e.key === ' ' && !hedef.closest('button, summary')) {
      // Boşluk düğmeleri çalıştırır; başka her yerde (bağlantı, ilerleme çizgisi, video) durdurur / sürdürür.
      e.preventDefault();
      durdurSurdur(ogeler[aktif]);
    }
  });

  // Uygulama arka plana geçince durur, geri gelince sürer.
  document.addEventListener('visibilitychange', () => {
    const o = ogeler[aktif];
    if (!etkin || !o) return;
    if (document.visibilityState === 'hidden') durdur(o);
    else if (!o.elleDurdu) void oynat(o);
  });

  // İnternet gelince yarıda kalan video kendiliğinden, kaldığı saniyeden sürer.
  window.addEventListener('online', () => {
    const o = ogeler[aktif];
    if (!etkin || !o || o.elleDurdu || document.visibilityState === 'hidden') return;
    const takildi = !o.video.paused && o.video.readyState < HTMLMediaElement.HAVE_FUTURE_DATA;
    if (takildi) yenidenYukle(o);
    if (takildi || o.video.error) void oynat(o);
  });

  // Ekran döndürülünce ya da boyutu değişince aktif video yerinde kalsın. Kaydırma daha yerine otururken döndürülürse
  // tarayıcı oturmayı eski yüksekliğe göre sürdürür ve akış birkaç video ileri giderdi: bir saniye yerinde tutulur.
  let en = akis.clientWidth;
  let boy = akis.clientHeight;
  new ResizeObserver(() => {
    if (akis.clientHeight === boy || !akis.clientHeight) return;
    const dondu = boy > 0 && akis.clientWidth !== en;
    en = akis.clientWidth;
    boy = akis.clientHeight;
    const yerineKoy = () => (akis.scrollTop = yeri(aktif));
    yerineKoy();
    if (!dondu || yerineTutuluyor) return;
    yerineTutuluyor = true;
    const bitis = performance.now() + 1000;
    const tut = () => {
      yerineKoy();
      if (performance.now() < bitis) requestAnimationFrame(tut);
      else yerineTutuluyor = false;
    };
    tut();
  }).observe(akis);

  /** İlerleme çizgisi: dokununca o yere gidilir, yana sürükleyince sarılır. Ekranın en altından yukarı kaydırmak da
      buradan başlar: o, tarayıcıya kalır ve video değiştirir (.reel__ilerleme { touch-action: pan-y }). */
  function ilerlemeSurukle(o: Oge): void {
    const c = o.cubuk;
    let bas: { x: number; y: number; id: number } | null = null;
    let sariliyor = false;
    /** Sararken video durur (sona varınca döngüyle başa dönmesin), bırakınca sürer */
    let suruyordu = false;
    const konumla = (x: number) => {
      const r = c.getBoundingClientRect();
      const v = o.video;
      if (!(v.duration > 0)) return;
      const oran = Math.max(0, Math.min(1, (x - r.left) / r.width));
      v.currentTime = o.sonSaniye = Math.min(oran * v.duration, v.duration - 0.1);
      cubukGuncelle(o);
    };
    const basla = (e: PointerEvent) => {
      sariliyor = true;
      suruyordu = !o.video.paused;
      durdur(o);
      c.setPointerCapture(e.pointerId);
      c.classList.add('suruklenen');
      o.kok.dataset.sarma = '';
      konumla(e.clientX);
    };
    c.addEventListener('pointerdown', (e) => {
      if (!e.isPrimary || e.button !== 0) return;
      bas = { x: e.clientX, y: e.clientY, id: e.pointerId };
      if (e.pointerType === 'mouse') basla(e);
    });
    c.addEventListener('pointermove', (e) => {
      if (!bas || e.pointerId !== bas.id) return;
      if (sariliyor) return konumla(e.clientX);
      const dx = Math.abs(e.clientX - bas.x);
      if (dx > 8 && dx > Math.abs(e.clientY - bas.y)) basla(e);
    });
    const bitir = (e: PointerEvent) => {
      if (!bas || e.pointerId !== bas.id) return;
      bas = null;
      if (!sariliyor) {
        // (dokunma; kaydırmaya dönen dokunuşta tarayıcı pointercancel gönderir)
        if (e.type === 'pointerup') konumla(e.clientX);
        return;
      }
      sariliyor = false;
      c.classList.remove('suruklenen');
      delete o.kok.dataset.sarma;
      if (suruyordu && etkin && ogeler[aktif] === o) void oynat(o);
    };
    c.addEventListener('pointerup', bitir);
    c.addEventListener('pointercancel', bitir);
    firlatmayiOnle(c, () => sariliyor, (dx, dy) => Math.abs(dx) > Math.abs(dy));
    // Kaydırıcı tuşları (ARIA): →/↑ 5 sn ileri, ←/↓ 5 sn geri, Home/End baş/son. Akışın ↑/↓ tuşlarına geçmez.
    c.addEventListener('keydown', (e) => {
      const v = o.video;
      const adimlar: Record<string, number> = { ArrowRight: 5, ArrowUp: 5, ArrowLeft: -5, ArrowDown: -5 };
      const adim = adimlar[e.key];
      if (adim === undefined && e.key !== 'Home' && e.key !== 'End') return;
      e.preventDefault();
      e.stopPropagation();
      if (ogeler[aktif] !== o || acikSayfa() || !(v.duration > 0)) return;
      v.currentTime = e.key === 'Home' ? 0 : e.key === 'End' ? Math.max(0, v.duration - 0.5) : Math.max(0, Math.min(v.duration, v.currentTime + adim));
      cubukGuncelle(o);
    });
  }

  function beklemeyiBirak(): void {
    bekleyen?.remove();
    bekleyen = null;
  }

  return {
    goster(videoId) {
      beklemeyiBirak();
      const yeniAcildi = !etkin;
      etkin = true;
      // Çıkış düğmesi olmadığı için ilk açılışta bir kez nasıl çıkılacağı gösterilir.
      try {
        if (!localStorage.getItem(IPUCU_ANAHTARI)) {
          window.clearTimeout(ipucuZamanlayici);
          ipucuZamanlayici = window.setTimeout(() => etkin && !acikSayfa() && ipucuGoster(), 1200);
        }
      } catch {
        // depolama kapalıysa ipucu gösterilmez
      }
      let i = videoId ? ogeler.findIndex((o) => o.v.id === videoId) : -1;
      if (ilkGosterim && karistir && i > 0) {
        basaAl(i);
        i = 0;
      }
      ilkGosterim = false;
      const hedef = i >= 0 ? i : aktif;
      if (hedef !== aktif || Math.abs(akis.scrollTop - yeri(hedef)) > 2) akis.scrollTop = yeri(hedef);
      // Durdurulup çıkılan video yeniden açılınca oynar (donmuş kare kalmasın); kaldığı saniyeden sürer
      if (yeniAcildi || videoId) ogeler[hedef].elleDurdu = false;
      aktifYap(hedef);
      durulunca();
      // Odak Oku'nun dışında kaldıysa (gizlenen Kenz kartında ya da sayfada) açılan videoya geçer;
      // yoksa ilk Tab akışın başındaki videoya gider, açılan video durur.
      if (!kok.contains(document.activeElement)) ogeler[hedef].video.focus({ preventScroll: true });
    },
    bekle(videoId, yeniSurum) {
      beklemeyiBirak();
      const kutu = el('div', 'reel akis__bekle');
      kutu.dataset.durum = 'bekliyor';
      kutu.setAttribute('role', 'status');
      kutu.style.backgroundImage = `url("${import.meta.env.BASE_URL}videolar/${encodeURIComponent(videoId)}-kapak.jpg")`;
      kutu.append(el('div', 'reel__durum'), el('span', 'visually-hidden', 'Video hazırlanıyor'));
      kok.append(kutu);
      bekleyen = kutu;
      void yeniSurum.then((geldi) => {
        if (geldi || bekleyen !== kutu) return;
        this.goster();
        bildir('Bu video bulunamadı');
      });
    },
    ayril() {
      beklemeyiBirak();
      etkin = false;
      ipucuGizle();
      cancelAnimationFrame(cerceve);
      for (const o of ogeler) durdur(o);
    },
    aktifVideo() {
      return ogeler[aktif].v.id;
    },
    ipucuGizle,
  };
}
