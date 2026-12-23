# -*- coding: utf-8 -*-
"""ses.py — yumuşak ses efektleri kütüphanesi, son miks ve render'ın ses adımı (Lem'alar 271 "Gençlik").

RENDER'IN SES ADIMI (sabit komutlar; bit hızı AAC_BITRATE = 256 kb/s AAC-LC, 48 kHz stereo)
  1) python3 ses.py planlar --son        → ses_miks.wav (24 bit) + ses_miks.m4a (doğrulanmış AAC)
       --son: zaman_cizelgesi.json'daki her plan yüklenmeli (eksik plan dosyası varsa durur).
       miksle() WAV'ı yazar, kodla_dogrula() onu render'ın kodlama komutuyla AAC'ye çevirir:
         ffmpeg -y -i ses_miks.wav -c:a aac -b:a 256k -ar 48000 -ac 2 ses_miks.m4a
       ve çözülmüş izi ffmpeg ebur128 peak=true (+ 4× aşırı örneklemeli kendi ölçüm) ile ölçer. Gerçek tepe
       −1,1 dBTP'yi (kural −1, 0,1 dB ölçüm payı) aşarsa sınırlayıcı tavanını aşım kadar düşürüp son aşamayı
       yeniden miksler ve yeniden kodlar (WAV ile m4a hep birlikte). Not: AAC sınırlanmış miksin tepesini yükseltir
       (ölçülen: 128k'da +1,4 dBTP, 192k'da +0,4 dBTP, 0 dBFS üstü örneklerle) — bu yüzden bit hızı 256k'da sabittir.
  2) python3 render.py                   → video_sessiz.mp4 (görüntü)
  3) python3 ses.py muks video_sessiz.mp4 ses_miks.m4a video.mp4
         ffmpeg -y -i video_sessiz.mp4 -i ses_miks.m4a -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart video.mp4
       Ses YENİDEN KODLANMAZ (doğrulanmış akış kopyalanır). muksle() son mp4'ün sesini ayrıca ölçer ve denetler:
       AAC 48 kHz stereo, gerçek tepe ≤ −1,0 dBTP, −14 ± 0,3 LUFS, ses/görüntü süresi eşit, m4a'ya göre kayma 0 örnek.
  Ara adım: python3 ses.py kodla [wav] [m4a] [bit hızı] — var olan bir WAV'ı kodla ve doğrula (gerekirse yeniden sınırlar).

Kurallar (skill "Ses" bölümü, harfi harfine):
  * MÜZİK YOK: ezgi, akor, ritim, tonal sürekli zemin yok. Bütün efektler süzülmüş gürültüden kurulur.
  * Okuyanın sesi baskın: kayıt kesilmez, hızı değişmez; yalnız 70 Hz altı süzülür: 6. derece Butterworth yüksek
    geçiren, ileri-geri (sıfır evre; fc 65,02 Hz) → toplam −3,0 dB @ 70 Hz, −0,69 @ 80, −0,05 @ 100, −0,01 dB @ 120 Hz.
    Evre kaymasız olduğu için eşzaman kaymaz; −14 LUFS'ta kaydın gerçek tepesi yalnız +0,16 dB büyür (nedensel 4. derece
    süzgeç bu sınırlanmış kayıtta gerçek tepeyi 2,4 dB büyütüyordu).
  * Seviyeler: ses kaydı −16 LUFS; efekt yatağı ondan ≥18 LU kısık (üst sınır 18,5) ve konuşma sırasında 4,5 dB daha
    bastırılmış; son miks −14 LUFS, son mp4'te (AAC'den sonra) gerçek tepe ≤ −1 dBTP; 48 kHz stereo.
  * Efektler hoş ve yumuşak: her birine yumuşak giriş/çıkış, 7,5 kHz üstü 6. derece süzgeç (10 kHz'de −15 dB),
    derin gümbürtü yok (yüksek geçiren 80–180 Hz), ani başlangıç (tepe −20→−3 dB < 10 ms, 1 ms zarfla), çınlama, bip,
    sihir parıltısı yok.

Zamanlar SES saniyesidir; videoda ses 0,5 sn gecikir (video t = ses t + GECIKME).

YATAK KALİBRASYONU (SABİT)
  kazanc_db = 0 → efekt konuşmanın YATAK_REF_LU = 10 LU altında: olayda en yüksek anlık (400 ms) gürlüğü, ortamda
  bütünleşik gürlüğü (siddet 0,5'te; üstüne türün doğal seviyesi DOGAL_DB ve siddet eğrisi eklenir). Bir planın seviyesi
  yalnız kendi kazançlarına bağlıdır. Örnek: ortam −10 → bastırmasız konuşmanın 20 LU altı, konuşma sırasında ~24,5.
  Bütünleşik ölçüm yalnız ÜST SINIRDIR: bir planın yatağı (bastırmasız; ayrıca konuşmasız aralıkları) konuşmanın
  18,5 LU altını aşarsa yalnız o plan kısılır (raporda "sınır kısması" — plan kazançlarını o kadar düşür). Hiçbir yatak
  yükseltilmez. Yatağın anlık gürlüğü ayrıca konuşmanın 10 LU altını aşamaz. Miks raporu plan başına yatak gürlüğünü yazar.

API
  Üreteçler (hepsi deterministik; dönüş: float32 dizi (2, n), 48 kHz, kalibre seviye):
    ruzgar_esinti(sure, siddet=0.5, seed=0)    yaprak_hisirti(sure, siddet=0.5, seed=0)
    su_ortam(sure, siddet=0.5, seed=0)         yagmur_ortam(sure, siddet=0.5, seed=0)
    kanat(sure=0.8, seed=0)                     gecis(sure=3.2, seed=0, yon=0)
    kumas(sure=0.6, seed=0)                     filiz(sure=1.8, seed=0)
    tasma(sure=3.0, siddet=0.6, seed=0)         meyve_dusme(sure=0.45, seed=0)
    siddet: 0..1 sayı, (bas, son) rampası ya da süreye eşit aralıklı denetim dizisi.
  uret(tur, sure, siddet=None, seed=0, olay=True, **kw)  — tür adıyla üretim.
  miksle(olaylar, ortamlar, cikti_wav, video_sure, ..., planlar=None, kodla='256k') — son miks + AAC doğrulama;
    ölçüm raporu (dict; rapor['planlar'] plan başına yatak, rapor['aac'] kodlama) döndürür.
    olaylar  = [(t_ses, tur, kazanc_db, sure[, {ek parametre: siddet, yon, seed}]), ...]
    ortamlar = [(t0_ses, t1_ses, tur, kazanc_db, siddet[, {gir, cik}]), ...]
  kodla_dogrula(wav, m4a, bitrate='256k', yeniden=None) — AAC kodla, ölç, gerekirse tavanı düşürüp yeniden.
  muksle(video, m4a, mp4) — render'ın muks adımı + son mp4 ses denetimi.
  tonallik_olc(x), atak_olc(x) — tonallık, gürültülük, 9 kHz üstü; 1 ms zarfla giriş süresi ve sivrilik.
  ffmpeg_olc(wav) — ffmpeg ebur128 (peak=true) özet ölçümü.
Türler ve önerilen kullanım (kazanc_db sabit kalibrasyonla: 0 = konuşmanın 10 LU altı; plan üst sınırı 18,5 LU):
  su_ortam       ortam  sakin nehir; döngüsüz, ömür boyu hafif tizleşen kabarcık lekeleri. siddet 0,3–0,5 sakin,
                        0,8–1 kabaran nehir (siddet 0,9 → +2,8 dB). kazanc −10…−14 (−10: bastırmasız 20 LU altı).
  yagmur_ortam   ortam  uzak yıkanış + tek tek damlalar (ince/iri). siddet 0 sessiz → 1 sağanak; (0, x) ile başlar.
                        kazanc −10…−13.
  ruzgar_esinti  olay/ortam  tek esinti (olay, 1,5–3 sn, kazanc −2…−6) ya da döngüsüz hafif rüzgâr (ortam, −10…−14).
  yaprak_hisirti olay/ortam  esintiyle gelen yaprak hışırtısı; esintiyle aynı anda +0,05 sn, ondan 3–5 dB kısık.
  gecis          olay   kamera yolculuğu: gürlüğü motor.yolculuk hız profilini izler (tepe %37). sure = yolculuk süresi;
                        yon=±1 yatay kaymada sola/sağa; kazanc −6…−12 (yakın planda daha kısık).
  kanat          olay   küçük kuş kanat çırpışı (13,5→9 çırpış/sn, üst üste binen). 0,6–1 sn; kazanc −6…−10.
  kumas          olay   cübbe/el hareketi (1–3 jest). 0,5–1,2 sn; kazanc −8…−14.
  filiz          olay   bitki büyümesi: havadar kabarma, büyüdükçe genişleyen stereo; açılış kabarcıkları dokunun
                        içinde (atak 14–20 ms, genlik gövdeyi izler). 1,2–2,4 sn; kazanc −6…−10.
  tasma          olay   nehir taşkını: ilk %75'te yükselen su hışırtısı ve hücum, gümbürtüsüz. 2–4 sn; kazanc −4…−8.
  meyve_dusme    olay   çimene yumuşak düşüş ("puf" + ot hışırtısı, sin² atak 30–38 ms, ani başlangıç yok); yere değme
                        (tepe) sinyal başından VURUS=0,07 sn sonra (t_ses = değme − 0,07). 0,45 sn; kazanc −8…−12.
Komut satırı:
  python3 ses.py olc               → üreteç ölçüm tablosu + spektrogram paftaları (ses_spektrogram_1.png, _2.png)
  python3 ses.py test              → örnek listeyle ses_test.wav (+ gövdeler, ses_test.m4a), ffmpeg ölçümü, zaman paftası,
                                     plan başına yatak tablosu, sahte görüntüyle muks sınaması (ses_test_muks.mp4)
  python3 ses.py planlar [ç.wav] [--son] → planlar/pNN.py SES_OLAYLARI + SES_ORTAM listelerinden son miks + m4a
  python3 ses.py kodla [wav] [m4a] [bit hızı]   python3 ses.py muks [video] [m4a] [mp4]   (yukarıdaki render adımı)
"""
import os, sys, json, zlib, subprocess, re
import numpy as np
import scipy.signal as sg
import scipy.ndimage as nd

SR = 48000
GECIKME = 0.5                 # video t = ses t + 0.5
W = os.path.dirname(os.path.abspath(__file__))
SES_KAYDI = os.path.join(W, 'ses.mp3')
KELIMELER = os.path.join(W, 'kelimeler.json')

REF_LUFS = -20.0              # üretecin iç kalibrasyonu (uret(): olayda anlık tepe, ortamda bütünleşik gürlük)
KONUSMA_LUFS = -16.0
MIKS_LUFS = -14.0
YATAK_REF_LU = 10.0           # SABİT kalibrasyon: kazanc_db = 0 → efekt konuşmanın 10 LU altında (olayda en yüksek
                              #   anlık gürlük, ortamda bütünleşik gürlük; siddet 0,5). Başka planlara bağlı değildir.
YATAK_FARK_LU = 18.5          # ÜST SINIR: plan yatağı (bastırmasız) konuşmanın en az bu kadar altında (kural ≥ 18;
                              #   0,5 LU pay). Aşan plan yalnız kendi penceresinde kısılır; hiçbir yatak yükseltilmez.
BASTIRMA_DB = 4.5             # konuşma sırasında ek bastırma (kural: 4–5 dB)
TAVAN_DBTP = -1.5             # sınırlayıcının ilk tavanı; kodla_dogrula AAC'den sonra ölçüp gerekirse düşürür
HEDEF_DBTP = -1.0             # kural: son mp4'ün (AAC) gerçek tepesi ≤ −1 dBTP
TP_PAY_DB = 0.1               # kodlanmış izde kabul: gerçek tepe ≤ HEDEF_DBTP − TP_PAY_DB (ölçüm/yuvarlama payı)
AAC_BITRATE = '256k'          # render'ın ses bit hızı (AAC-LC, 48 kHz stereo); 128k/192k'da AAC tepeyi 0 dBFS'yi aşırıyor
KONUSMA_HP = (6, 65.02)       # kayıt süzgeci: 6. derece Butterworth yüksek geçiren, ileri-geri (sıfır evre) →
                              #   toplam −3,0 dB @ 70 Hz, −0,69 @ 80, −0,05 @ 100, −0,01 @ 120 Hz
CAPRAZ = 0.3                  # ortam kesmelerinde çapraz geçiş (sn)
VURUS = 0.07                  # meyve_dusme: sinyal başından yere değme anına kadar (sn)

# Türün doğal seviyesi (kazanc_db'nin üstüne eklenir): kuş kanadı "çok kısık", meyve "çok hafif".
DOGAL_DB = dict(ruzgar_esinti=0.0, yaprak_hisirti=-1.0, su_ortam=0.0, yagmur_ortam=0.0, kanat=-4.0,
                gecis=0.0, kumas=-3.0, filiz=-2.0, tasma=0.0, meyve_dusme=-4.0, tas_dusme=-2.0, suya_dusme=-4.0)


# ════════════════════════════════════════════ temel yardımcılar
def _rng(*anahtar):
    return np.random.default_rng(zlib.crc32('|'.join(str(a) for a in anahtar).encode()))


def _hp(f, fc, n=2):
    f = np.maximum(f, 1e-3); return 1.0 / np.sqrt(1.0 + (fc / f) ** (2 * n))


def _lp(f, fc, n=2):
    return 1.0 / np.sqrt(1.0 + (f / fc) ** (2 * n))


def _pembe(f, f0, us=0.5):
    """f0 altında düz, üstünde 1/f^us (us=0.5: pembe, −3 dB/oktav)."""
    return (f0 / np.maximum(f, f0)) ** us


def _tumsek(f, fc, gen):
    """Log-frekansta Gauss tümsek; gen = oktav cinsinden standart sapma (geniş: tonal değil)."""
    return np.exp(-0.5 * (np.log2(np.maximum(f, 1.0) / fc) / gen) ** 2)


def _lfo(rng, t, hiz):
    """Yumuşak rastgele eğri: ortalama 0, std 1, bant genişliği ~hiz Hz; t (sn) anlarında."""
    t = np.asarray(t, float)
    pay = 4.0 / (2 * np.pi * hiz) + 0.5                    # kenar etkisi olmasın: 4σ pay, sonra kırp
    t0, t1 = t.min() - pay, t.max() + pay
    fs = max(25.0 * hiz, 60.0)
    n = int((t1 - t0) * fs) + 8
    x = nd.gaussian_filter1d(rng.standard_normal(n), fs / (2 * np.pi * hiz), mode='wrap')
    x = (x - x.mean()) / (x.std() + 1e-12)
    return np.interp(t, t0 + np.arange(n) / fs, x)


def _can(x, tepe=0.4):
    """Asimetrik çan: 0→1 (sin²) tepe'de 1, sonra 1→0 (cos²); türevi her yerde sürekli."""
    x = np.clip(x, 0.0, 1.0)
    return np.where(x < tepe, np.sin(0.5 * np.pi * x / tepe) ** 2, np.cos(0.5 * np.pi * (x - tepe) / (1 - tepe)) ** 2)


def _yolculuk_hizi(u, hiz=0.37):
    """motor.yolculuk'un hız profili (kamera hızı → hava geçişinin gürlüğü)."""
    u = np.clip(u, 0.0, 1.0)
    return np.where(u < hiz, np.sin(0.5 * np.pi * u / hiz) ** 2, (0.5 * (1 + np.cos(np.pi * (u - hiz) / (1 - hiz)))) ** 1.15)


def _ease_io(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)


def _kenar(n, gir, cik):
    """sin² giriş ve cos² çıkış (sn)."""
    e = np.ones(n, np.float32)
    a, b = min(int(gir * SR), n // 2), min(int(cik * SR), n // 2)
    if a > 0: e[:a] = np.sin(0.5 * np.pi * (np.arange(a) + 0.5) / a) ** 2
    if b > 0: e[n - b:] *= np.cos(0.5 * np.pi * (np.arange(b) + 0.5) / b) ** 2
    return e


def _siddet_dizi(siddet, t_rel, sure, varsayilan=0.5):
    """siddet: None | sayı | (bas, son) | denetim dizisi (süreye eşit aralıklı) → t_rel anlarında 0..1."""
    t_rel = np.asarray(t_rel, float)
    if siddet is None: siddet = varsayilan
    if np.isscalar(siddet): return np.full(t_rel.shape, float(siddet))
    s = np.asarray(siddet, float)
    if isinstance(siddet, tuple) and len(siddet) == 2:
        return s[0] + (s[1] - s[0]) * _ease_io(t_rel / max(sure, 1e-6))
    return np.interp(t_rel, np.linspace(0, sure, len(s)), s)


_SOS = {}
def _sos(tip, fc, n):
    k = (tip, fc if np.isscalar(fc) else tuple(fc), n)
    if k not in _SOS: _SOS[k] = sg.butter(n, fc, tip, fs=SR, output='sos')
    return _SOS[k]


def _son_filtre(x, hp=80.0, lp=7500.0):
    """Her efektin son süzgeci: hp altı (gümbürtü yok) ve 7,5 kHz üstü (6. derece) kısılır."""
    y = sg.sosfilt(_sos('highpass', hp, 2), x, axis=-1)
    return sg.sosfilt(_sos('lowpass', lp, 6), y, axis=-1).astype(np.float32)


# ════════════════════════════════════════════ STFT gürültü sentezi
def _izgara(n, nfft):
    hop = nfft // 4
    T = int(np.ceil((n + 2 * nfft) / hop))
    t = (np.arange(T) * hop - nfft / 2) / SR          # çerçeve merkezleri (çıktı zamanı)
    f = np.fft.rfftfreq(nfft, 1 / SR)
    return t, f


def _stft_sentez(GL, n, nfft, rng, kor=0.5, GR=None):
    """Rastgele evreli STFT katsayıları × genlik (T,F) → iki kanallı gürültü. kor: kanal arası ilinti (sayı ya da (T,1))."""
    T, F = GL.shape; hop = nfft // 4
    def z():
        return ((rng.standard_normal((T, F), dtype=np.float32) + 1j * rng.standard_normal((T, F), dtype=np.float32))
                * np.float32(np.sqrt(0.5))).astype(np.complex64)
    Z1, Z2 = z(), z()
    kor = np.asarray(kor, np.float32)
    w = sg.get_window('hann', nfft).astype(np.float32)
    out = []
    for i, G in enumerate((GL, GL if GR is None else GR)):
        Z = Z1 if i == 0 else kor * Z1 + np.sqrt(1 - kor ** 2) * Z2
        y = (np.fft.irfft(Z * G.astype(np.float32), n=nfft, axis=1).astype(np.float32) * w).reshape(T, 4, hop)
        o = np.zeros((T + 3, hop), np.float32)
        for q in range(4): o[q:q + T] += y[:, q]
        out.append(o.reshape(-1)[nfft:nfft + n])
    return np.stack(out) * np.float32(nfft / 8.0)


def _alan(t, f, rng, sig_t, sig_okt, kayma_okt_sn=0.0, bpo=24, f_lo=90.0, periyot_okt=8):
    """Zaman-frekans rastgele alanı (std 1): sig_t sn, sig_okt oktav düzgünlükte; kayma_okt_sn>0 ise her leke
    ömrü boyunca tizleşir (su kabarcığı gibi). Frekans ekseni kaymada sarmalanır (periyot > görünen bant)."""
    T = len(t); dt = t[1] - t[0]; J = int(periyot_okt * bpo)
    st = max(sig_t / dt, 0.3); pay = int(4 * st) + 2      # zaman kenarında varyans şişmesin: pay ekle, sonra kırp
    N = rng.standard_normal((T + 2 * pay, J), dtype=np.float32)
    N = nd.gaussian_filter(N, (st, sig_okt * bpo), mode=('wrap', 'wrap'))[pay:pay + T]
    N /= N.std() + 1e-9
    u = np.log2(np.maximum(f, f_lo) / f_lo).astype(np.float32)
    pos = (u[None, :] - np.float32(kayma_okt_sn) * t[:, None].astype(np.float32)) * bpo
    pos = np.mod(pos, J); i0 = np.floor(pos).astype(np.int32); fr = (pos - i0).astype(np.float32); i1 = (i0 + 1) % J
    r = np.arange(T, dtype=np.int32)[:, None]
    return N[r, i0] * (1 - fr) + N[r, i1] * fr


# ════════════════════════════════════════════ tanecik (grain) dokuları
_TAMPON = {}
def _bant_tamponu(fc, bw_okt=0.9, uzunluk=3.0):
    """Sabit tohumlu, bant süzülmüş gürültü tamponu (tanecikler rastgele yerinden kesilir)."""
    k = (round(fc), bw_okt)
    if k not in _TAMPON:
        r = _rng('tampon', *k)
        lo, hi = fc * 2 ** (-bw_okt / 2), min(fc * 2 ** (bw_okt / 2), 0.45 * SR)
        x = sg.sosfilt(_sos('bandpass', (lo, hi), 2), r.standard_normal(int(uzunluk * SR) + 9600))[9600:]
        _TAMPON[k] = (x / x.std()).astype(np.float32)
    return _TAMPON[k]


def _poisson(rng, sure, t_kont, hiz_kont):
    """Zamanla değişen hızlı Poisson süreci (inceltme yöntemi)."""
    hmax = float(np.max(hiz_kont)) + 1e-9
    N = rng.poisson(hmax * sure)
    ts = np.sort(rng.uniform(0, sure, N))
    return ts[rng.uniform(0, 1, N) < np.interp(ts, t_kont, hiz_kont) / hmax]


def _tanecik_ekle(out, ts, tamponlar, bant, genlik, pan, atak, tau, sure, rng):
    """Her tanecik: tampondan kesit × (sin² atak + üstel sönüm + cos² kuyruk), sabit güçlü pan."""
    n = out.shape[1]
    for t, b, a, p, at, ta, d in zip(ts, bant, genlik, pan, atak, tau, sure):
        s0 = int(t * SR); L = min(int(d * SR), n - s0)        # önce kırp, sonra denetle (sonda kısa kalan tanecik
        if L < 16: continue                                    # kuyruk zarfından kısa olmasın)
        buf = tamponlar[b]; o = int(rng.integers(0, len(buf) - L))
        tt = np.arange(L, dtype=np.float32) / SR
        env = np.where(tt < at, np.sin(0.5 * np.pi * tt / at) ** 2, np.exp(-(tt - at) / ta)).astype(np.float32)
        k = max(L // 4, 4); env[-k:] *= np.cos(0.5 * np.pi * np.arange(k, dtype=np.float32) / k) ** 2
        g = buf[o:o + L] * env * np.float32(a)
        th = (p + 1) * np.pi / 4
        out[0, s0:s0 + L] += g * np.float32(np.cos(th)); out[1, s0:s0 + L] += g * np.float32(np.sin(th))


def _gurultu_birak(n, rng, kor=0.4):
    a = rng.standard_normal(n).astype(np.float32); b = rng.standard_normal(n).astype(np.float32)
    return np.stack([a, kor * a + np.sqrt(1 - kor ** 2) * b])


def _ruzgar_egrisi(rng, t, sure, olay):
    """Esinti eğrisi 0..1. Olay: tek esinti (çan) + hafif dalgalanma; ortam: yavaş, döngüsüz esintiler."""
    if olay:
        g = _can(t / sure, 0.4) * (0.88 + 0.12 * _lfo(rng, t, 1.2))
    else:
        g = 0.3 + 0.7 * (0.5 + 0.5 * np.tanh(0.9 * _lfo(rng, t, 0.11) + 0.45 * _lfo(rng, t, 0.33) + 0.2))  # durgunlukta da hafif hava
    return np.clip(g, 0, 1)


# ════════════════════════════════════════════ üreteçler (ham doku; seviye uret()'te)
def _g_ruzgar_esinti(sure, s, rng, olay=True):
    n = int(sure * SR); t, f = _izgara(n, 2048); F = f[None, :]
    S = _siddet_dizi(s, t, sure)[:, None]
    gL = _ruzgar_egrisi(rng, t, sure, olay)[:, None]
    gR = np.interp(t - 0.22, t, gL[:, 0])[:, None]            # esinti bir yandan öbürüne geçer
    tit = np.exp(0.10 * _lfo(rng, t, 3.0))[:, None]           # hafif çırpıntı
    def G(g):
        fc = 300.0 * 2 ** (1.3 * g + 0.4 * S)                 # esinti güçlendikçe hafifçe tizleşir (ıslık değil: geniş tümsek)
        govde = _hp(F, 150, 2) * _lp(F, 1700 + 3300 * g, 2) * (0.45 * _pembe(F, 350) + _tumsek(F, fc, 1.15))
        hava = 0.10 * g ** 2 * _hp(F, 2200, 2) * _lp(F, 5500, 3)     # yaprak uçlarında hava
        a = (0.12 + g) ** 1.4 if olay else (0.25 + g)              # ortamda esintiler daha yumuşak (±3–4 dB)
        return (a * tit * (govde + hava)).astype(np.float32)
    x = _stft_sentez(G(gL), n, 2048, rng, kor=0.35, GR=G(gR))
    return _son_filtre(x, 120, 7000)


def _g_yaprak_hisirti(sure, s, rng, olay=True):
    n = int(sure * SR); tk = np.linspace(0, sure, max(int(sure * 100), 4))
    g = _ruzgar_egrisi(rng, tk, sure, olay)
    S = _siddet_dizi(s, tk, sure)
    R0 = 520.0 * (0.6 + 0.8 * S)                               # tanecik/sn (sık ve kısık: tek tek "tık" duyulmaz)
    hiz = R0 * ((0.0 if olay else 0.03) + g ** 1.5)
    ts = _poisson(rng, sure, tk, hiz)
    merk = [1200, 1700, 2400, 3300, 4500]; agr = np.array([1.0, 1.0, 0.9, 0.7, 0.45]); agr /= agr.sum()
    tamp = [_bant_tamponu(c, 0.9) for c in merk]
    m = len(ts)
    gi = np.interp(ts, tk, g); Ri = np.interp(ts, tk, R0)
    gen = np.exp(rng.normal(0, 0.4, m)) * gi / np.sqrt(Ri / 520.0)
    out = np.zeros((2, n), np.float32)
    _tanecik_ekle(out, ts, tamp, rng.choice(len(merk), m, p=agr), gen, rng.uniform(-0.8, 0.8, m),
                  rng.uniform(0.003, 0.007, m), rng.uniform(0.003, 0.009, m), rng.uniform(0.012, 0.040, m), rng)
    # yumuşak yaprak yatağı (taneciklerin arasını yapıştırır)
    t, f = _izgara(n, 1024); F = f[None, :]
    gs = np.interp(t, tk, g)[:, None]
    G = (gs ** 1.5 * _hp(F, 900, 2) * _lp(F, 5200, 3) * _pembe(F, 1200, 0.6)).astype(np.float32)
    yat = _stft_sentez(G, n, 1024, rng, kor=0.3)
    yat *= np.float32(0.6 * np.sqrt(np.mean(out ** 2) / (np.mean(yat ** 2) + 1e-20)))
    return _son_filtre(out + yat, 300, 7000)


def _su_dokusu(t, f, S, rng, parlak=0.0, kayma=2.6):
    """Sakin nehir dokusu (T,F) genlikleri: geniş akış tümseği × kabarcık lekeleri (ömür boyu tizleşen) × yavaş dalga."""
    F = f[None, :]; Sk = S[:, None]
    yavas = _lfo(rng, t, 0.05)[:, None]
    c = 820.0 * 2 ** (0.35 * Sk + 0.22 * yavas + 0.5 * parlak)
    S0 = _hp(F, 140, 2) * _lp(F, 3400 + 2400 * Sk + 2000 * parlak, 3) * (0.45 * _pembe(F, 420, 0.6) + _tumsek(F, c, 1.45))
    sig = (0.45 + 0.45 * Sk).astype(np.float32)                 # kabarcık derinliği (doğal log)
    B = _alan(t, f, rng, 0.018, 1 / 7, kayma)
    B = 2.2 * np.tanh(B / 2.2)                                  # aşırı lekeler yumuşakça sınırlı: ara sıra "plop" yok
    Gb = np.exp(sig * B - sig ** 2)                             # güç ortalaması ~sabit
    Wv = _alan(t, f, rng, 0.35, 0.6)
    Gw = np.exp(0.35 * Wv - 0.35 ** 2)
    sev = 10 ** ((1.2 * _lfo(rng, t, 0.06) + 0.8 * _lfo(rng, t, 0.21)) / 20)[:, None]
    return (S0 * Gb * Gw * sev).astype(np.float32)


def _g_su_ortam(sure, s, rng, olay=False):
    n = int(sure * SR); t, f = _izgara(n, 1024)
    S = _siddet_dizi(s, t, sure)
    GL = _su_dokusu(t, f, S, rng); GR = _su_dokusu(t, f, S, rng)    # iki kıyı: bağımsız kabarcık alanları
    GR = 0.45 * GL + np.sqrt(1 - 0.45 ** 2) * GR
    x = _stft_sentez(GL, n, 1024, rng, kor=0.3, GR=GR)
    return _son_filtre(x, 120, 7000)


def _g_yagmur_ortam(sure, s, rng, olay=False):
    n = int(sure * SR)
    t, f = _izgara(n, 2048); F = f[None, :]
    S = _siddet_dizi(s, t, sure)[:, None]
    # uzak yağmurun yıkanışı
    G = (_hp(F, 350, 2) * _lp(F, 6500, 4) * (_tumsek(F, 2600, 1.6) + 0.25 * _pembe(F, 600, 0.3))
         * (0.55 + 0.7 * S) * 10 ** (_lfo(rng, t, 0.08)[:, None] / 20)).astype(np.float32)
    yik = _stft_sentez(G, n, 2048, rng, kor=0.25)
    # tek tek damlalar: ince damlalar + yaprağa/toprağa düşen iri damlalar
    tk = np.linspace(0, sure, max(int(sure * 50), 4)); Sk = _siddet_dizi(s, tk, sure)
    hiz = 60.0 + 1100.0 * Sk
    ts = _poisson(rng, sure, tk, hiz); m = len(ts)
    Ri = np.interp(ts, tk, hiz)
    iri = rng.uniform(0, 1, m) < 0.22
    ince_m = [1800, 2500, 3400, 4600]; iri_m = [700, 1000, 1400]
    tamp = [_bant_tamponu(c, 1.0) for c in ince_m + iri_m]
    bant = np.where(iri, 4 + rng.integers(0, 3, m), rng.integers(0, 4, m))
    gen = np.exp(np.clip(rng.normal(0, 0.62, m), -2.5, 1.15)) * np.where(iri, 0.65, 1.0)
    yakin = rng.uniform(0, 1, m) < 0.015; gen[yakin] *= 1.8
    gen /= np.sqrt(Ri / 500.0)
    atak = np.where(iri, rng.uniform(0.002, 0.003, m), rng.uniform(0.0012, 0.002, m))
    tau = np.where(iri, rng.uniform(0.006, 0.011, m), rng.uniform(0.002, 0.0042, m))
    dam = np.zeros((2, n), np.float32)
    _tanecik_ekle(dam, ts, tamp, bant, gen, rng.uniform(-0.9, 0.9, m), atak, tau, atak + 5 * tau, rng)
    # yıkanış/damla oranı: hafif yağmurda damlalar, sağanakta yıkanış öne çıkar
    pd = np.sqrt(np.mean(dam ** 2)) + 1e-12; py = np.sqrt(np.mean(yik ** 2)) + 1e-12
    x = dam / pd + 0.8 * yik / py
    return _son_filtre(x, 300, 7200)


def _g_kanat(sure, s, rng, olay=True):
    n = int(sure * SR); out = np.zeros((2, n), np.float32)
    t = 0.02; ts, per = [], []
    while t < sure - 0.10:
        u = t / sure; p = (1.0 / (13.5 - 4.5 * u)) * rng.uniform(0.9, 1.1)    # 13,5 → 9 çırpış/sn, düzensiz
        ts.append(t); per.append(p); t += p
    ts = np.array(ts); per = np.array(per); m = len(ts); u = ts / sure
    zarf = np.minimum(1.0, ts / 0.12) ** 2 * (1.0 - 0.55 * u)          # kalkış sonra süzülme
    p0, p1 = rng.uniform(-0.4, 0.4, 2)
    pan = p0 + (p1 - p0) * u
    j = 10 ** (rng.normal(0, 2.5, m) / 20)
    alt = [_bant_tamponu(c, 1.2) for c in (650, 900)]
    tuy = [_bant_tamponu(c, 1.0) for c in (2200, 3200)]
    d = 1.25 * per                                                    # çırpışlar üst üste biner: "frrr", "tak tak" değil
    _tanecik_ekle(out, ts, alt, rng.integers(0, 2, m), zarf * j, pan, 0.38 * d, 0.22 * d, d, rng)
    _tanecik_ekle(out, ts + 0.008, tuy, rng.integers(0, 2, m), 0.38 * zarf * j, pan, 0.3 * d, 0.2 * d, 0.85 * d, rng)
    # tüylerden geçen hava: olay zarfında sürekli, kısık
    tt = np.arange(n) / SR
    ez = np.interp(tt, np.concatenate([[0], ts, [sure]]), np.concatenate([[0], zarf, [0]]))
    hv = sg.sosfilt(_sos('bandpass', (1400, 4200), 2), _gurultu_birak(n + 2400, rng, 0.5), axis=-1)[:, 2400:]
    hv *= (ez * _kenar(n, 0.06, 0.12)).astype(np.float32)
    out += hv * np.float32(0.3 * np.sqrt(np.mean(out ** 2) / (np.mean(hv ** 2) + 1e-20)))
    return _son_filtre(out, 200, 6500)


def _g_gecis(sure, s, rng, olay=True, yon=0.0, tepe=0.37):
    n = int(sure * SR); t, f = _izgara(n, 2048); F = f[None, :]
    u = np.clip(t / sure, 0, 1)
    e = (_yolculuk_hizi(u, tepe) * (1 + 0.04 * _lfo(rng, t, 2.0)))[:, None]   # gürlük kamera hızını izler
    tur = np.exp(0.12 * _alan(t, f, rng, 0.06, 0.5))                         # hava türbülansı
    fc = 230.0 * 2 ** (2.2 * e)
    G = e ** 1.25 * _hp(F, 140, 2) * _lp(F, 1400 + 4300 * e, 3) * (0.35 * _pembe(F, 300) + _tumsek(F, fc, 1.25)) * tur
    p = 0.35 * float(yon) * (2 * u - 1)[:, None]
    th = (p + 1) * np.pi / 4
    kor = (0.85 - 0.5 * e).astype(np.float32)
    x = _stft_sentez((G * np.cos(th) * np.sqrt(2)).astype(np.float32), n, 2048, rng, kor=kor,
                     GR=(G * np.sin(th) * np.sqrt(2)).astype(np.float32))
    return _son_filtre(x, 110, 7000)


def _g_kumas(sure, s, rng, olay=True):
    n = int(sure * SR); t, f = _izgara(n, 1024); F = f[None, :]
    k = 1 if sure < 0.45 else (2 if sure < 1.0 else 3)
    e = np.zeros_like(t)
    bas = np.sort(rng.uniform(0, 0.35, k)) * sure / k + np.arange(k) * sure / k
    for b in bas:
        L = min(sure / k * rng.uniform(1.0, 1.35), sure - b)
        e = np.maximum(e, rng.uniform(0.75, 1.0) * _can((t - b) / L, 0.4) * ((t >= b) & (t <= b + L)))
    e = e[:, None]
    ovus = np.exp(0.5 * _alan(t, f, rng, 0.008, 0.5) - 0.125)                 # sürtünme dokusu
    G = (e * _hp(F, 350, 2) * _lp(F, 5200, 3) * (0.5 * _pembe(F, 800) + _tumsek(F, 1700, 1.2)) * ovus).astype(np.float32)
    x = _stft_sentez(G, n, 1024, rng, kor=0.75)
    # lif çıtırtısı yok denecek kadar az ve yumuşak
    tk = np.linspace(0, sure, max(int(sure * 200), 4)); ek = np.interp(tk, t, e[:, 0])
    ts = _poisson(rng, sure, tk, 40.0 * ek); m = len(ts)
    if m:
        lif = np.zeros_like(x)
        _tanecik_ekle(lif, ts, [_bant_tamponu(c, 0.8) for c in (2800, 3800)], rng.integers(0, 2, m),
                      np.interp(ts, tk, ek), rng.uniform(-0.3, 0.3, m), rng.uniform(0.0018, 0.0028, m),
                      rng.uniform(0.002, 0.004, m), rng.uniform(0.010, 0.018, m), rng)
        x = x + lif * np.float32(0.2 * np.sqrt(np.mean(x ** 2) / (np.mean(lif ** 2) + 1e-20)))
    pn = rng.uniform(-0.2, 0.2); x[0] *= np.cos((pn + 1) * np.pi / 4) * np.sqrt(2); x[1] *= np.sin((pn + 1) * np.pi / 4) * np.sqrt(2)
    return _son_filtre(x, 250, 6500)


def _g_filiz(sure, s, rng, olay=True):
    n = int(sure * SR); t, f = _izgara(n, 2048); F = f[None, :]
    u = np.clip(t / sure, 0, 1)
    e = _can(u, 0.62)[:, None]
    ilerle = _ease_io(u)[:, None]
    c = 320.0 * 2 ** (2.2 * ilerle)                                           # 320 → ~1470 Hz, yumuşak kabarma
    nefes = np.exp(0.25 * _alan(t, f, rng, 0.06, 0.4) - 0.03)
    G = (e ** 1.1 * _hp(F, 160, 2) * _lp(F, 2200 + 2500 * ilerle, 3) * (_tumsek(F, c, 1.5) + 0.25 * _pembe(F, 400))
         * nefes).astype(np.float32)
    kor = (0.9 - 0.6 * ilerle).astype(np.float32)                              # büyüdükçe genişler
    x = _stft_sentez(G, n, 2048, rng, kor=kor)
    # yaprak açılışı: dokunun içinde eriyen yumuşak kabarcıklar (tek tek çıt değil): atak 14–20 ms, uzun sönüm
    tk = np.linspace(0, sure, max(int(sure * 100), 4)); ek = np.interp(tk, t, e[:, 0])
    ts = _poisson(rng, sure, tk, 22.0 * ek); m = len(ts)
    if m:
        acil = np.zeros_like(x)
        _tanecik_ekle(acil, ts, [_bant_tamponu(c, 0.9) for c in (1600, 2300, 3200)], rng.integers(0, 3, m),
                      np.exp(rng.normal(0, 0.25, m)) * np.interp(ts, tk, ek) ** 1.1,      # genlik gövdeyi izler
                      rng.uniform(-0.6, 0.6, m), rng.uniform(0.014, 0.020, m),
                      rng.uniform(0.018, 0.032, m), rng.uniform(0.07, 0.11, m), rng)
        x = x + acil * np.float32(0.12 * np.sqrt(np.mean(x ** 2) / (np.mean(acil ** 2) + 1e-20)))
    return _son_filtre(x, 150, 6000)


def _g_tasma(sure, s, rng, olay=True):
    n = int(sure * SR); t, f = _izgara(n, 1024); F = f[None, :]
    u = np.clip(t / sure, 0, 1)
    p = _ease_io(u / 0.75)[:, None]                                           # ilk %75'te yükselir
    S = np.clip(_siddet_dizi(s, t, sure, 0.6) * 0.6 + 0.4 * p[:, 0], 0, 1)
    su = _su_dokusu(t, f, S, rng, parlak=0.6 * p, kayma=3.4)
    tur = np.exp(0.4 * _alan(t, f, rng, 0.12, 0.5) - 0.08)
    fc = 700.0 * 2 ** (0.8 * p)
    hucum = p ** 1.2 * _hp(F, 180, 2) * _lp(F, 1500 + 3500 * p, 3) * (_pembe(F, 500) + 0.8 * _tumsek(F, fc, 1.4)) * tur
    G = ((0.35 + 0.65 * p) * su / (np.sqrt(np.mean(su ** 2)) + 1e-12)
         + 0.9 * hucum / (np.sqrt(np.mean(hucum ** 2)) + 1e-12)).astype(np.float32)
    x = _stft_sentez(G, n, 1024, rng, kor=0.35)
    x *= _kenar(n, 0.18 * sure, 0.2 * sure)
    return _son_filtre(x, 180, 7000)


def _g_meyve_dusme(sure, s, rng, olay=True):
    n = int(sure * SR); out = np.zeros((2, n), np.float32)
    tt = np.arange(n) / SR
    v = int(VURUS * SR)
    pn = rng.uniform(-0.15, 0.15); th = (pn + 1) * np.pi / 4; L, R = np.cos(th), np.sin(th)
    def bant(lo, hi, k=2):
        return sg.sosfilt(_sos('bandpass', (lo, hi), k), rng.standard_normal(n + 4800))[4800:].astype(np.float32)
    def zarf(at, tau):
        x = np.clip(tt - VURUS + at, 0, None)
        return np.where(x < at, np.sin(0.5 * np.pi * x / at) ** 2, np.exp(-(x - at) / tau)).astype(np.float32)
    # havadan geçiş: vuruşa doğru yükselen, çok kısık "fss"
    on = (np.clip(tt / VURUS, 0, 1) ** 2 * (tt < VURUS + 0.015) * np.cos(0.5 * np.pi * np.clip((tt - VURUS) / 0.015, 0, 1)) ** 2)
    hava = bant(900, 3000) * on.astype(np.float32) * 0.10
    # çimene yumuşak değme: "puf" (sin² atak 34–38 ms; tepe = değme anı), derin değil — ani başlangıç yok
    puf = bant(180, 900) * zarf(0.034, 0.045) + 0.6 * bant(220, 520) * zarf(0.038, 0.060)
    # ot yaprakları: yumuşak hışırtı (atak 30 ms) + birkaç sap
    ot = 0.42 * bant(1600, 5000) * zarf(0.030, 0.065)
    x = (hava + puf + ot).astype(np.float32)
    out[0] = x * L * np.sqrt(2); out[1] = x * R * np.sqrt(2)
    # sap tanecikleri değmeden sonra hışırtının içinde: atak 12–16 ms, uzun sönüm (tek tek çıt değil)
    m = int(rng.integers(5, 9)); ts = VURUS + np.sort(rng.uniform(-0.01, 0.07, m))
    sap = np.zeros_like(out)
    _tanecik_ekle(sap, ts, [_bant_tamponu(c, 0.9) for c in (2000, 2900, 3900)], rng.integers(0, 3, m),
                  np.exp(rng.normal(0, 0.25, m)) * np.exp(-np.maximum(ts - VURUS, 0) / 0.05), pn + rng.uniform(-0.3, 0.3, m),
                  rng.uniform(0.012, 0.016, m), rng.uniform(0.012, 0.022, m), rng.uniform(0.05, 0.08, m), rng)
    out += sap * np.float32(0.18 * np.sqrt(np.mean(out ** 2) / (np.mean(sap ** 2) + 1e-20)))
    return _son_filtre(out, 160, 6500)


def _dusme_kumesi(sure, rng, ts, gur_, govde, sicra, govde_bant=(110, 420), sicra_bant=(480, 3600)):
    """Suya düşen cisimler: boğuk gövde + açılan yumuşak sıçrama. Her atak sin² ile ≥22 ms; tonal öğe yok."""
    n = int(sure * SR); out = np.zeros((2, n), np.float32); tt = np.arange(n) / SR
    def bant(lo, hi, k=2): return sg.sosfilt(_sos('bandpass', (lo, hi), k), rng.standard_normal(n + 4800))[4800:].astype(np.float32)
    def zarf(t0, at, tau): x = np.clip(tt - t0 + at, 0, None); return np.where(x < at, np.sin(0.5 * np.pi * x / at) ** 2, np.exp(-(x - at) / tau)).astype(np.float32)
    for t0, g in zip(ts, gur_):
        pn = rng.uniform(-0.25, 0.25); th = (pn + 1) * np.pi / 4; o = rng.uniform(.85, 1.2)
        x = govde * bant(govde_bant[0] * o, govde_bant[1] * o) * zarf(t0, 0.024, 0.060) + sicra * (bant(*sicra_bant) * zarf(t0 + 0.035, 0.050, 0.150) + 0.45 * bant(900, 5200) * zarf(t0 + 0.09, 0.080, 0.210)); out[0] += g * x * np.cos(th) * np.sqrt(2); out[1] += g * x * np.sin(th) * np.sqrt(2)
    return out, n
def _g_tas_dusme(sure, s, rng, olay=True):
    """Taşların yerinden kayması ve suya düşmesi: alttan kısık sürtünme, üstünde art arda boğuk düşüşler."""
    k = 9; ts = 0.16 + np.sort(np.linspace(0, 0.60 * sure, k) + rng.uniform(-0.03, 0.03, k)); g = np.linspace(1.0, 0.7, k) * np.exp(rng.normal(0, 0.14, k)); out, n = _dusme_kumesi(sure, rng, ts, g, 1.0, 0.62); tt = np.arange(n) / SR
    kay = sg.sosfilt(_sos('bandpass', (260, 1500), 2), rng.standard_normal((2, n + 4800)), axis=1)[:, 4800:].astype(np.float32); mod = np.interp(tt, np.linspace(0, sure, 26), rng.uniform(0.35, 1.0, 26)); z = np.sin(np.pi * np.clip(tt / (0.72 * sure), 0, 1)) ** 1.2
    out += kay * (0.10 * mod * z).astype(np.float32); return _son_filtre(out * _kenar(n, 0.04, 0.25 * sure).astype(np.float32), 90, 6000)
def _g_suya_dusme(sure, s, rng, olay=True):
    """Meyvelerin suya düşmesi: küçük, yumuşak su sıçramaları."""
    k = 7; ts = 0.10 + np.sort(np.linspace(0, 0.66 * sure, k) + rng.uniform(-0.05, 0.05, k)); out, n = _dusme_kumesi(sure, rng, np.clip(ts, 0.06, None), np.exp(rng.normal(-0.1, 0.25, k)), 0.55, 0.60, (190, 640), (700, 3800)); return _son_filtre(out * _kenar(n, 0.03, 0.22 * sure).astype(np.float32), 140, 6500)


URETEC = dict(ruzgar_esinti=_g_ruzgar_esinti, yaprak_hisirti=_g_yaprak_hisirti, su_ortam=_g_su_ortam,
              yagmur_ortam=_g_yagmur_ortam, kanat=_g_kanat, gecis=_g_gecis, kumas=_g_kumas, filiz=_g_filiz,
              tasma=_g_tasma, meyve_dusme=_g_meyve_dusme, tas_dusme=_g_tas_dusme, suya_dusme=_g_suya_dusme)
ORTAM_TURLERI = ('su_ortam', 'yagmur_ortam', 'ruzgar_esinti', 'yaprak_hisirti', 'tasma')


def _siddet_seviye_db(tur, S):
    """Şiddetin gürlüğe etkisi (dB; siddet 0,5 → 0 dB). Doku kendi içinde gürlükten bağımsız tutulur."""
    S = np.clip(np.asarray(S, float), 0, 1)
    if tur == 'yagmur_ortam': return 14.0 * np.log10(np.maximum(S, 1e-4) / 0.5)          # 0 → sessiz
    if tur in ('ruzgar_esinti', 'yaprak_hisirti'): return 20.0 * np.log10((S + 0.1) / 0.6)
    if tur == 'su_ortam': return 7.0 * (S - 0.5)
    if tur == 'tasma': return 16.0 * np.log10((S + 0.2) / 0.7)
    return 6.0 * (S - 0.5)


# ════════════════════════════════════════════ gürlük ölçümü
def _k_agirlik(x):
    y = sg.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585], x, axis=-1)
    return sg.lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621], y, axis=-1)


def anlik_lufs(x, pencere=0.4, adim=0.01):
    """BS.1770 anlık (0,4 sn) / kısa süreli (3 sn) gürlük eğrisi → (LUFS dizisi, merkez zamanları)."""
    x = np.atleast_2d(x)
    w = int(pencere * SR)
    if x.shape[1] < w: x = np.pad(x, ((0, 0), (0, w - x.shape[1])))
    ms = (_k_agirlik(x.astype(np.float64)) ** 2).sum(0)
    c = np.concatenate([[0.0], np.cumsum(ms)]); h = int(adim * SR)
    i = np.arange(0, len(ms) - w + 1, h)
    return -0.691 + 10 * np.log10((c[i + w] - c[i]) / w + 1e-20), (i + w / 2) / SR


_METRE = None
def butunlesik_lufs(x):
    global _METRE
    import pyloudnorm as pyln
    if _METRE is None: _METRE = pyln.Meter(SR)
    x = np.atleast_2d(x)
    if x.shape[1] < int(0.5 * SR): x = np.pad(x, ((0, 0), (0, int(0.5 * SR) - x.shape[1])))
    v = _METRE.integrated_loudness(x.T.astype(np.float64))
    return float(v) if np.isfinite(v) else -120.0


def gercek_tepe_db(x, kat=4):
    up = sg.resample_poly(np.atleast_2d(x).astype(np.float64), kat, 1, axis=-1)
    return float(20 * np.log10(np.abs(up).max() + 1e-12))


# ════════════════════════════════════════════ tür adıyla üretim (kalibre)
def uret(tur, sure, siddet=None, seed=0, olay=True, kenar=None, **kw):
    """Kalibre efekt: olayda en yüksek anlık gürlük, ortamda bütünleşik gürlük = REF_LUFS (+DOGAL_DB, +siddet eğrisi).
    kenar=(giriş, çıkış) sn: güvenlik kenarı; varsayılan olayda (0,012, 0,03) — üreteçlerin kendi zarfları zaten yumuşak —,
    ortamda (0,3, 0,3). miksle ortamları kendi 0,3 sn çapraz geçiş zarfıyla açıp kapatır."""
    if tur not in URETEC: raise ValueError(f'bilinmeyen tür: {tur} (türler: {", ".join(URETEC)})')
    sure = float(sure); n = int(sure * SR)
    rng = _rng(tur, seed, round(sure, 4))
    x = URETEC[tur](sure, siddet, rng, olay=olay, **kw).astype(np.float64)
    if olay or sure < 3.0: L = anlik_lufs(x)[0].max()
    else: L = butunlesik_lufs(x)
    x *= 10 ** ((REF_LUFS - L) / 20)
    tk = np.linspace(0, sure, max(int(sure * 100), 2))
    if siddet is not None or not olay:
        db = _siddet_seviye_db(tur, _siddet_dizi(siddet, tk, sure)) + DOGAL_DB.get(tur, 0.0)
    else:
        db = np.full(tk.shape, DOGAL_DB.get(tur, 0.0))
    x *= 10 ** (np.interp(np.arange(n) / SR, tk, db) / 20)
    if kenar is None: kenar = (0.012, 0.03) if olay else (0.3, 0.3)
    x *= _kenar(n, *kenar)                                       # güvenlik: her efektin kenarı yumuşak
    return x.astype(np.float32)


def ruzgar_esinti(sure=2.2, siddet=0.5, seed=0): return uret('ruzgar_esinti', sure, siddet, seed, olay=sure < 6)
def yaprak_hisirti(sure=1.8, siddet=0.5, seed=0): return uret('yaprak_hisirti', sure, siddet, seed, olay=sure < 6)
def su_ortam(sure=20.0, siddet=0.5, seed=0): return uret('su_ortam', sure, siddet, seed, olay=False)
def yagmur_ortam(sure=20.0, siddet=0.5, seed=0): return uret('yagmur_ortam', sure, siddet, seed, olay=False)
def kanat(sure=0.8, seed=0): return uret('kanat', sure, None, seed)
def gecis(sure=3.2, seed=0, yon=0.0): return uret('gecis', sure, None, seed, yon=yon)
def kumas(sure=0.6, seed=0): return uret('kumas', sure, None, seed)
def filiz(sure=1.8, seed=0): return uret('filiz', sure, None, seed)
def tasma(sure=3.0, siddet=0.6, seed=0): return uret('tasma', sure, siddet, seed)
def meyve_dusme(sure=0.45, seed=0): return uret('meyve_dusme', max(sure, 0.3), None, seed)


# ════════════════════════════════════════════ ses kaydı, bastırma, sınırlayıcı
def konusma_yukle(yol=SES_KAYDI):
    """mp3 → 48 kHz stereo float (soxr). Kayıt kesilmez, hızı değişmez."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', yol, '-af', 'aresample=48000:resampler=soxr:precision=28',
                          '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(np.float64)


def konusma_araliklari(yol=KELIMELER):
    K = json.load(open(yol))
    return [(float(k['s']), float(k['e'])) for k in K if 'e' in k]


def bastirma_egrisi(n, araliklar, derinlik=BASTIRMA_DB, once=0.05, sonra=0.15, rampa=0.4, bosluk=1.2,
                    gecikme=GECIKME):
    """Konuşma sırasında yatağı bastıran yumuşak eğri (doğrusal kazanç, n örnek). Ses zamanı → video zamanı.
    Etkin davranış (parametreler doğrudan bunu verir):
      * iniş: kelime başından (once + rampa) = 0,45 sn önce inmeye başlar, `once` = 0,05 sn önce tam iner;
      * kalkış: kelime bitiminden `sonra` = 0,15 sn sonra kalkmaya başlar, (sonra + rampa) = 0,55 sn sonra tam kalkar;
      * rampa: `rampa` = 0,4 sn'lik Hann (yükseltilmiş kosinüs) geçiş;
      * kelimeler arası `bosluk` = 1,2 sn'den kısa boşluklar dolu tutulur (yatak inip kalkmaz).
    Dönüş: (kazanç dizisi, birleşik konuşma bölümleri [başlangıç, bitiş] — rampa ortaları, video zamanı)."""
    kr = 1000; m = np.zeros(int(n / SR * kr) + 2)
    on, son = once + rampa / 2, sonra + rampa / 2              # maske kenarı = rampa ortası
    ar = sorted((s + gecikme - on, e + gecikme + son) for s, e in araliklar)
    bir = []
    for a, b in ar:
        if bir and a - bir[-1][1] < bosluk - on - son: bir[-1][1] = max(bir[-1][1], b)   # kelime boşluğu < bosluk
        else: bir.append([a, b])
    for a, b in bir:
        m[max(int(a * kr), 0):max(int(b * kr), 0)] = 1.0
    k = np.hanning(int(rampa * kr)); k /= k.sum()
    m = np.convolve(m, k, mode='same')
    db = -derinlik * np.clip(m, 0, 1)
    return 10 ** (np.interp(np.arange(n) / SR, np.arange(len(m)) / kr, db) / 20), bir


def _sinirla(x, tavan_db=TAVAN_DBTP, ileri=0.004, birakma_db_sn=15.0):
    """Yumuşak gerçek-tepe sınırlayıcı: 4× aşırı örneklemeli tepe, ±4 ms ileri bakış (tutma + düzgünleştirme),
    dB'de doğrusal bırakma. Tepe anında hedef kazanç garanti. Dönüş: (y, en çok kısma dB, kısma>0,5 dB oranı)."""
    tavan = 10 ** (tavan_db / 20)
    n = x.shape[1]
    up = sg.resample_poly(x, 4, 1, axis=-1)[:, :4 * n]
    p = np.abs(up).max(0).reshape(n, 4).max(1)
    p = np.maximum(p, np.abs(x).max(0))
    gr = np.maximum(0.0, 20 * np.log10(np.maximum(p, 1e-12) / tavan))
    if gr.max() <= 0: return x, 0.0, 0.0
    L = int(ileri * SR)
    h = nd.maximum_filter1d(gr, 2 * L + 1)
    k = np.arange(n) * (birakma_db_sn / SR)
    h = np.maximum(np.maximum.accumulate(h + k) - k, 0.0)
    h = nd.uniform_filter1d(h, 2 * L + 1)
    return x * 10 ** (-h / 20), float(gr.max()), float((h > 0.5).mean())


def _yatak_tavani(yatak, konusma_lufs, tavan_lu, n_iter=2):
    """Yatağın anlık gürlüğü (konuşma − tavan_lu)'yu aşarsa yavaş, yumuşak kısma (0,4 sn tutma + 0,5 sn rampa)."""
    hedef = konusma_lufs - tavan_lu; top = 0.0
    for _ in range(n_iter):
        M, tc = anlik_lufs(yatak)
        r = np.maximum(0.0, M - hedef)
        if r.max() <= 0.05: break
        r = nd.maximum_filter1d(r, 41)
        k = np.hanning(51); k /= k.sum(); r = np.convolve(r, k, mode='same') * 1.05 + 0.02 * (r > 0)
        yatak = yatak * 10 ** (-np.interp(np.arange(yatak.shape[1]) / SR, tc, r) / 20)
        top = max(top, float(r.max()))
    return yatak, top


def _wav_yaz(yol, x):
    """24 bit PCM WAV, 48 kHz stereo."""
    x = np.ascontiguousarray(np.clip(x, -1, 1).T.astype(np.float32))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', yol],
                   input=x.tobytes(), check=True)


# ════════════════════════════════════════════ ortam zarfları
def _rampa(tv, b, L, tip, yukari, bas_sinir, son_sinir):
    """b sınırında L sn rampa: tip 'ic' = sin² (aynı türün iki kesiti, toplam 1), 'dis' = sin (eş güç)."""
    a0 = b - L / 2
    if a0 < bas_sinir: a0 = bas_sinir
    if a0 + L > son_sinir: a0 = son_sinir - L
    x = np.clip((tv - a0) / L, 0, 1)
    if not yukari: x = 1 - x
    return np.sin(0.5 * np.pi * x) ** 2 if tip == 'ic' else np.sin(0.5 * np.pi * x)


def _ortam_gruplari(ortamlar):
    """Aynı türün art arda (≤0,05 sn) kesitleri tek sürekli doku olur; kazanç ve şiddet kesitte 0,3 sn'de geçer."""
    by = {}
    for i, o in enumerate(ortamlar):
        t0, t1, tur, kaz, sid = o[:5]; ek = o[5] if len(o) > 5 else {}
        by.setdefault(tur, []).append(dict(t0=float(t0), t1=float(t1), kaz=float(kaz), sid=sid, ek=ek, i=i))
    gruplar = []
    for tur, L in by.items():
        L.sort(key=lambda d: d['t0'])
        g = [L[0]]
        for d in L[1:]:
            if d['t0'] - g[-1]['t1'] <= 0.05: g.append(d)
            else: gruplar.append((tur, g)); g = [d]
        gruplar.append((tur, g))
    return gruplar


def _ortam_uret(tur, kesitler, video_sure, tohum):
    """Bir ortam grubunu (video zamanında) üretir → (başlangıç örneği, birim doku, [(ortam sırası, kesit zarfı)]).
    Sinyal = doku × Σ kesit zarfı; zarflar ayrı döner ki her kesit kendi planının üst sınır kazancını alabilsin
    (aynı türün art arda kesitleri tek, döngüsüz doku kalır; kazanç farkı kesitte 0,3 sn'de geçer)."""
    v0 = max(kesitler[0]['t0'] + GECIKME - CAPRAZ / 2, 0.0)
    v1 = min(kesitler[-1]['t1'] + GECIKME + CAPRAZ / 2, video_sure)
    if v1 - v0 < 0.2: return 0, None, []
    sure = v1 - v0; n = int(round(sure * SR))
    # şiddet denetim eğrisi (100 Hz), kesit sınırlarında 0,3 sn yumuşak
    kr = 100; tk = v0 + np.arange(int(sure * kr) + 1) / kr; S = np.full(tk.shape, 0.5)
    for d in kesitler:
        a, b = d['t0'] + GECIKME, d['t1'] + GECIKME
        m = (tk >= a - 1e-9) & (tk < b)
        if m.any(): S[m] = _siddet_dizi(d['sid'], tk[m] - a, b - a)
    S[tk < kesitler[0]['t0'] + GECIKME] = S[np.argmax(tk >= kesitler[0]['t0'] + GECIKME)]
    i_son = np.where(tk < kesitler[-1]['t1'] + GECIKME)[0]
    if len(i_son): S[tk >= kesitler[-1]['t1'] + GECIKME] = S[i_son[-1]]
    S = nd.gaussian_filter1d(S, CAPRAZ * kr / 4, mode='nearest')
    x = uret(tur, sure, S, seed=(tohum, tur, round(v0, 3)), olay=False, kenar=(0.005, 0.005)).astype(np.float64)
    x /= 10 ** (DOGAL_DB.get(tur, 0.0) / 20)        # doğal seviye aşağıda kesit kazancıyla birlikte
    n = x.shape[1]
    # kazanç zarfı
    tv = v0 + np.arange(n) / SR; zl = []
    for j, d in enumerate(kesitler):
        a, b = d['t0'] + GECIKME, d['t1'] + GECIKME
        sol = 'ic' if j > 0 else 'dis'; sag = 'ic' if j < len(kesitler) - 1 else 'dis'
        Lg = float(d['ek'].get('gir', CAPRAZ)); Lc = float(d['ek'].get('cik', CAPRAZ))
        if b >= video_sure - 0.25 and sag == 'dis': Lc = max(Lc, 1.2)       # video sonunda uzun sönüş
        w = _rampa(tv, a, Lg, sol, True, 0.0, video_sure) * _rampa(tv, b, Lc, sag, False, 0.0, video_sure)
        zl.append((d['i'], 10 ** ((d['kaz'] + DOGAL_DB.get(tur, 0.0)) / 20) * w))
    return int(round(v0 * SR)), x, zl


# ════════════════════════════════════════════ son miks
def plan_pencereleri(yol=os.path.join(W, 'zaman_cizelgesi.json')):
    """zaman_cizelgesi.json → [(plan, t0_ses, t1_ses)]."""
    return [(z['plan'], float(z['t0']), float(z['t1'])) for z in json.load(open(yol))]


def _gurluge_getir(M0, tavan_dbtp, hedef=MIKS_LUFS, tol=0.02):
    """Kazanç + sınırlayıcı: sınırlayıcı SONRASI bütünleşik gürlük hedefte (sekant yinelemesi; sınırlayıcı kazancın
    bir kısmını yediği için düz yineleme ağır sınırlamada yavaş yakınsar). Dönüş: (M, G, Lm, en çok kısma, oran)."""
    g = hedef - butunlesik_lufs(M0); onceki = None
    for _ in range(12):
        M, grmax, groran = _sinirla(M0 * 10 ** (g / 20), tavan_dbtp)
        Lm = butunlesik_lufs(M)
        if abs(Lm - hedef) < tol: break
        egim = 1.0
        if onceki is not None and abs(g - onceki[0]) > 1e-3:
            egim = float(np.clip((Lm - onceki[1]) / (g - onceki[0]), 0.15, 1.0))
        onceki = (g, Lm); g += (hedef - Lm) / egim
    return M, 10 ** (g / 20), Lm, grmax, groran


def _son_asama(M0, tavan_dbtp, cikti_wav):
    """Toplam → −14 LUFS + yumuşak gerçek-tepe sınırlayıcı (sınırlayıcı sonrası gürlük hedefte) → 24 bit WAV."""
    N = M0.shape[1]
    M, G, Lm, grmax, groran = _gurluge_getir(M0, tavan_dbtp)
    tp = gercek_tepe_db(M)
    if tp > tavan_dbtp + 0.02:                      # kenar durumu: güvenli kısma
        M *= 10 ** ((tavan_dbtp - tp) / 20); tp = gercek_tepe_db(M); Lm = butunlesik_lufs(M)
    M *= _kenar(N, 0.0, 0.02)
    _wav_yaz(cikti_wav, M)
    return dict(M=M, G=G, Lm=Lm, tp=tp, grmax=grmax, groran=groran, tavan=tavan_dbtp)


def miksle(olaylar, ortamlar, cikti_wav, video_sure, ses_yolu=SES_KAYDI, kelimeler_yolu=KELIMELER,
           yatak_ref_lu=YATAK_REF_LU, yatak_fark_lu=YATAK_FARK_LU, bastirma_db=BASTIRMA_DB, tavan_dbtp=TAVAN_DBTP,
           yatak_tavan_lu=10.0, planlar=None, kodla=AAC_BITRATE, m4a=None, tohum=271, govdeler=False, sessiz=False):
    """Son miks (+ AAC kodlama ve doğrulama).
    olaylar  = [(t_ses, tur, kazanc_db, sure[, {siddet, yon, seed}]), ...]   (t_ses: efektin başladığı an)
    ortamlar = [(t0_ses, t1_ses, tur, kazanc_db, siddet[, {gir, cik}]), ...] siddet: sayı ya da (bas, son)
    planlar  = [(ad, t0_ses, t1_ses)] (varsayılan zaman_cizelgesi.json): plan başına üst sınır ve rapor.
    Adımlar:
      1. kayıt: 6. derece sıfır evreli yüksek geçiren (−3 dB @ 70 Hz) + −16 LUFS, 0,5 sn gecikme;
      2. yatak = ortamlar + olaylar, SABİT kalibrasyonla: kazanc_db = 0 → konuşmanın yatak_ref_lu (10) LU altı.
         Bütünleşik gürlük yalnız ÜST SINIRDIR: plan penceresinde ölçülen yatak (bastırmasız; ayrıca konuşmasız
         aralıkları) konuşmanın yatak_fark_lu (18,5) LU altını aşarsa yalnız o planın kaynakları (olay: başladığı plan,
         ortam kesiti: ortasının düştüğü plan) aşım kadar kısılır — kazançlarını düşürmekle aynı; ortam kesitleri arası
         0,3 sn geçiş korunur. Bütün yatak için aynı sınır ayrıca denetlenir. Hiçbir yatak yükseltilmez; bir planın
         seviyesi başka planlara bağlı değildir;
      3. konuşma sırasında bastirma_db yumuşak bastırma; yatağın anlık gürlüğü konuşmanın yatak_tavan_lu altını aşamaz;
      4. toplam → −14 LUFS, yumuşak gerçek-tepe sınırlayıcı (tavan_dbtp) → 48 kHz stereo 24 bit WAV;
      5. kodla (bit hızı, varsayılan AAC_BITRATE) verilirse kodla_dogrula: WAV'ı render'ın komutuyla AAC'ye kodlar
         (m4a; varsayılan <cikti>.m4a), ebur128 peak=true ile ölçer; gerçek tepe > HEDEF_DBTP − TP_PAY_DB ise tavanı
         düşürüp 4. adımı yineler (WAV ve m4a birlikte yenilenir).
    govdeler=True: <cikti>_konusma.wav, <cikti>_yatak.wav (bastırılmış), <cikti>_yatak_ham.wav (bastırmasız) da yazılır.
    Dönüş: ölçüm raporu (dict); rapor['planlar'] plan başına yatak gürlükleri, rapor['aac'] kodlama doğrulaması."""
    N = int(round(video_sure * SR))
    log = (lambda *a: None) if sessiz else (lambda *a: print(*a, flush=True))
    # --- konuşma
    k = konusma_yukle(ses_yolu)
    k = sg.sosfiltfilt(_sos('highpass', KONUSMA_HP[1], KONUSMA_HP[0]), k, axis=-1)   # sıfır evre; −3 dB @ 70 Hz
    Lk0 = butunlesik_lufs(k)
    k *= 10 ** ((KONUSMA_LUFS - Lk0) / 20)
    d0 = int(round(GECIKME * SR))
    if d0 + k.shape[1] > N: raise ValueError(f'video_sure kısa: ses {k.shape[1] / SR + GECIKME:.2f} sn gerektirir')
    K = np.zeros((2, N)); K[:, d0:d0 + k.shape[1]] = k
    log(f'kayıt: {Lk0:.2f} LUFS → {KONUSMA_LUFS:.1f} LUFS (70 Hz yüksek geçiren), {k.shape[1] / SR:.2f} sn, +{GECIKME} sn gecikme')
    # --- yatak (sabit kalibrasyon); her kaynak planına ayrılır (olay: başladığı plan, ortam kesiti: ortasının planı)
    if planlar is None: planlar = plan_pencereleri()
    pen = [(max(a + GECIKME, 0.0), min(b + GECIKME, video_sure)) for _, a, b in planlar]
    def plan_no(t_ses):
        for j, (_, a, b) in enumerate(planlar):
            if t_ses < b: return j
        return len(planlar) - 1
    parca = [[] for _ in planlar]                    # plan → [(başlangıç örneği, sinyal float32)]
    for tur, kes in _ortam_gruplari(ortamlar):
        s0, x, zl = _ortam_uret(tur, kes, video_sure, tohum)
        if x is None: continue
        for i, z in zl:
            nz = np.flatnonzero(z > 1e-7)
            if not len(nz): continue
            a, b = int(nz[0]), int(nz[-1]) + 1
            e = min(N, s0 + b); a0 = s0 + a
            if e <= a0: continue
            o = ortamlar[i]
            parca[plan_no(0.5 * (float(o[0]) + float(o[1])))].append((a0, (x[:, a:a + e - a0] * z[a:a + e - a0]).astype(np.float32)))
        log(f'ortam {tur}: {len(kes)} kesit, {kes[0]["t0"]:.2f}–{kes[-1]["t1"]:.2f} sn (ses)')
    olay_t = []
    for i, o in enumerate(olaylar):
        t, tur, kaz, sure = o[:4]; ek = dict(o[4]) if len(o) > 4 else {}
        sid = ek.pop('siddet', None)
        sd = ek.pop('seed', (tohum, tur, round(float(t), 3), round(float(sure), 3), float(kaz)))   # sıradan bağımsız
        s0 = int(round((float(t) + GECIKME) * SR))
        if s0 >= N: continue
        x = uret(tur, float(sure), sid, seed=sd, olay=True, **ek).astype(np.float64) * 10 ** (float(kaz) / 20)
        if s0 < 0: x = x[:, -s0:]; s0 = 0
        e = min(N, s0 + x.shape[1])
        if e - s0 < x.shape[1]: x = x[:, :e - s0] * _kenar(e - s0, 0, 0.05)
        parca[plan_no(float(t))].append((s0, x.astype(np.float32))); olay_t.append(float(t) + GECIKME)
    log(f'olaylar: {len(olaylar)}')
    ana = _kenar(N, 0.05, 1.0) * 10 ** ((KONUSMA_LUFS - yatak_ref_lu - REF_LUFS) / 20)   # kazanc_db = 0 → konuşma − ref
    def yatak(kisma_db):
        Yx = np.zeros((2, N))
        for p, kd in zip(parca, kisma_db):
            g = 10 ** (kd / 20)
            for s0, x in p: Yx[:, s0:s0 + x.shape[1]] += g * x
        return Yx * ana
    rapor = dict(konusma_kaynak_lufs=Lk0, yatak_ref_lu=yatak_ref_lu, yatak_fark_lu=yatak_fark_lu)
    B, birlesik = bastirma_egrisi(N, konusma_araliklari(kelimeler_yolu), bastirma_db)
    acik = B > 10 ** (-0.1 / 20)                     # bastırılmamış (konuşmasız) anlar
    # --- üst sınır: plan başına (yalnız o planın kaynaklarını kısar; asla yükseltmez), sonra bütün yatak
    sinir = KONUSMA_LUFS - yatak_fark_lu
    def plan_olc(Yx, Bx=None):
        out = []
        for (a, b) in pen:
            sl = slice(int(round(a * SR)), int(round(b * SR)))
            yb = Yx[:, sl] if Bx is None else Yx[:, sl] * Bx[sl]
            ac = acik[sl]
            out.append((butunlesik_lufs(yb), butunlesik_lufs(yb[:, ac]) if ac.sum() >= 1.5 * SR else -120.0))
        return out
    kisma = np.zeros(len(pen))
    for _ in range(4):                               # komşu plandan taşan kuyruklar için birkaç tur
        Y = yatak(kisma)
        asim = np.array([max(l1, l2) - sinir for l1, l2 in plan_olc(Y)])
        if (asim <= 0.02).all(): break
        kisma = kisma - np.maximum(asim, 0) - 0.05 * (asim > 0.02)
    rapor['plan_kisma_db'] = kisma.tolist()
    genel = 0.0
    Lh = butunlesik_lufs(Y); La = butunlesik_lufs(Y[:, acik]) if acik.sum() > 3 * SR else -120.0
    if max(Lh, La) > sinir:                          # güvenlik (plan sınırlarından sonra normalde devreye girmez)
        genel = sinir - max(Lh, La) - 0.05; Y *= 10 ** (genel / 20)
    rapor['genel_kisma_db'] = genel
    Yb = Y * B
    Yb, ytk = _yatak_tavani(Yb, KONUSMA_LUFS, yatak_tavan_lu)
    # --- toplam, −14 LUFS, sınırlayıcı → WAV; AAC kodlama + doğrulama (gerekirse tavanı düşürüp yeniden)
    M0 = K + Yb
    son = {}
    def yeniden(tavan):
        son.update(_son_asama(M0, tavan, cikti_wav)); return son
    yeniden(tavan_dbtp)
    if kodla:
        m4a = m4a or os.path.splitext(cikti_wav)[0] + '.m4a'
        rapor['aac'] = kodla_dogrula(cikti_wav, m4a, kodla, yeniden=yeniden, tavan_dbtp=tavan_dbtp, sessiz=sessiz)
    M, G, Lm, tp, grmax, groran = son['M'], son['G'], son['Lm'], son['tp'], son['grmax'], son['groran']
    gdb = 20 * np.log10(G)
    Mk, _ = anlik_lufs(K * G, 3.0, 0.1); My, _ = anlik_lufs(Yb * G, 3.0, 0.1)
    Ma_y, _ = anlik_lufs(Yb * G, 0.4, 0.05)
    rapor.update(miks_lufs=Lm, miks_tepe_dbtp=tp, sinirlayici_tavan_dbtp=son['tavan'], sinirlayici_en_cok_db=grmax,
                 sinirlayici_oran=groran, miks_kazanc_db=gdb, konusma_lufs=butunlesik_lufs(K * G),
                 yatak_ham_lufs=butunlesik_lufs(Y * G), yatak_lufs=butunlesik_lufs(Yb * G), yatak_tavan_kisma_db=ytk,
                 konusma_kisa_max=float(Mk.max()), yatak_kisa_max=float(My.max()), yatak_anlik_max=float(Ma_y.max()),
                 konusma_bolumu=len(birlesik))
    rapor['yatak_aralik_lufs'] = butunlesik_lufs((Y * G)[:, acik]) if acik.sum() > SR else float('nan')
    rapor['fark_aralik_lu'] = rapor['konusma_lufs'] - rapor['yatak_aralik_lufs']
    rapor['fark_ham_lu'] = rapor['konusma_lufs'] - rapor['yatak_ham_lufs']
    rapor['fark_lu'] = rapor['konusma_lufs'] - rapor['yatak_lufs']
    # --- plan başına rapor (son miks ölçeğinde)
    Lk_son = rapor['konusma_lufs']; Lham = plan_olc(Y * G); Lbas = plan_olc(Yb * G)
    rapor['planlar'] = []
    for (ad, a0, a1), (a, b), (lh, la), (lb, _), kd in zip(planlar, pen, Lham, Lbas, kisma):
        sl = slice(int(round(a * SR)), int(round(b * SR)))
        Mx = anlik_lufs(Yb[:, sl] * G, 0.4, 0.05)[0].max() if b - a > 0.5 else -120.0
        rapor['planlar'].append(dict(plan=ad, t0=a0, t1=a1, olay=sum(a <= t < b for t in olay_t), yatak_ham_lufs=lh,
                                     yatak_aralik_lufs=la, yatak_lufs=lb, fark_ham_lu=Lk_son - lh, fark_lu=Lk_son - lb,
                                     anlik_max_lufs=float(Mx), kisma_db=float(kd)))
    if govdeler:
        kok = os.path.splitext(cikti_wav)[0]
        _wav_yaz(kok + '_konusma.wav', K * G); _wav_yaz(kok + '_yatak.wav', Yb * G); _wav_yaz(kok + '_yatak_ham.wav', Y * G)
    log(f'miks {Lm:.2f} LUFS, gerçek tepe {tp:.2f} dBTP (WAV), sınırlayıcı tavanı {son["tavan"]:.2f} dBTP, en çok {grmax:.2f} dB '
        f'(%{groran * 100:.2f} örnek >0,5 dB)')
    log(f'konuşma {rapor["konusma_lufs"]:.2f} | yatak {rapor["yatak_lufs"]:.2f} (bastırmasız {rapor["yatak_ham_lufs"]:.2f}, '
        f'aralıklarda {rapor["yatak_aralik_lufs"]:.2f}) → fark {rapor["fark_lu"]:.1f} LU ({rapor["fark_ham_lu"]:.1f} bastırmasız, '
        f'{rapor["fark_aralik_lu"]:.1f} aralıklarda); genel üst sınır kısması {genel:.2f} dB')
    log(plan_raporu(rapor))
    rapor['_konusma'] = K * G; rapor['_yatak'] = Yb * G; rapor['_bastirma'] = B; rapor['_miks'] = M
    return rapor


def plan_raporu(rapor):
    """Plan başına yatak gürlüğü tablosu (son miks ölçeği; fark = konuşma bütünleşik − yatak)."""
    f = lambda v: '    —' if v <= -100 else f'{v:6.1f}'
    s = [f'plan başına yatak (konuşma {rapor["konusma_lufs"]:.1f} LUFS; sabit kalibrasyon: kazanc 0 = konuşma −{rapor["yatak_ref_lu"]:.0f} LU; '
         f'üst sınır konuşma −{rapor["yatak_fark_lu"]:.1f} LU)',
         f'  {"plan":<8}{"ses sn":>13} {"olay":>4} {"bastırmasız":>11} {"aralıkta":>9} {"bastırılmış":>11} {"fark LU":>8} {"bast. fark":>10}'
         f' {"anlık en":>8} {"sınır kısması":>13}']
    for p in rapor['planlar']:
        s.append(f'  {p["plan"]:<8}{p["t0"]:>6.1f}–{p["t1"]:<6.1f} {p["olay"]:>4} {f(p["yatak_ham_lufs"]):>11} {f(p["yatak_aralik_lufs"]):>9}'
                 f' {f(p["yatak_lufs"]):>11} {"    —" if p["yatak_ham_lufs"] <= -100 else format(p["fark_ham_lu"], "8.1f"):>8}'
                 f' {"    —" if p["yatak_lufs"] <= -100 else format(p["fark_lu"], "10.1f"):>10} {f(p["anlik_max_lufs"]):>8}'
                 f' {p["kisma_db"]:>10.2f} dB' + ('  ← üst sınır: plan kazançlarını düşür' if p['kisma_db'] < -0.01 else ''))
    return '\n'.join(s)


# ════════════════════════════════════════════ AAC kodlama, doğrulama, muks (render'ın ses adımı)
def aac_komutu(wav, m4a, bitrate=AAC_BITRATE):
    """Render'ın ses kodlama komutu (dosyanın başında belgeli)."""
    return ['ffmpeg', '-y', '-v', 'error', '-i', wav, '-c:a', 'aac', '-b:a', bitrate, '-ar', str(SR), '-ac', '2', m4a]


def muks_komutu(video, m4a, mp4):
    """Render'ın muks komutu: video kopyalanır, doğrulanmış AAC akışı YENİDEN KODLANMADAN kopyalanır."""
    return ['ffmpeg', '-y', '-v', 'error', '-i', video, '-i', m4a, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
            '-movflags', '+faststart', mp4]


def _coz(yol):
    """Ses akışını 48 kHz stereo float'a çöz (kırpmasız: 0 dBFS üstü değerler korunur)."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', yol, '-map', '0:a:0', '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(np.float64)


def _gecikme_olc(ref, x, bas=0.5, sure=20.0, en_cok=4096):
    """x'in ref'e göre gecikmesi (örnek; çapraz ilinti, orta kanal)."""
    a = np.atleast_2d(ref).mean(0)[int(bas * SR):int((bas + sure) * SR)]
    b = np.atleast_2d(x).mean(0)[int(bas * SR):int((bas + sure) * SR)]
    n = min(len(a), len(b)); a, b = a[:n], b[:n]
    L = 1 << int(np.ceil(np.log2(2 * n)))
    r = np.fft.irfft(np.fft.rfft(b, L) * np.conj(np.fft.rfft(a, L)), L)
    r = np.concatenate([r[-en_cok:], r[:en_cok + 1]])
    return int(np.argmax(r) - en_cok)


def _wav_yeniden_sinirla(wav, tavan_dbtp):
    """yeniden verilmemişse: WAV'ı daha düşük tavanla yeniden sınırla, gürlüğü (MIKS_LUFS) koru."""
    y = _gurluge_getir(_coz(wav), tavan_dbtp)[0]
    _wav_yaz(wav, y * _kenar(y.shape[1], 0.0, 0.02))


def kodla_dogrula(wav, m4a, bitrate=AAC_BITRATE, yeniden=None, tavan_dbtp=None, hedef_dbtp=HEDEF_DBTP, pay_db=TP_PAY_DB,
                  en_cok=6, sessiz=False):
    """WAV → AAC (aac_komutu: render'ın komutu ve bit hızı) → çözülmüş izde ölç: ffmpeg ebur128 peak=true (I, LRA, gerçek
    tepe) + 4× aşırı örneklemeli kendi gerçek tepe ölçümü + 0 dBFS üstü örnek sayısı. Kabul: ikisinin büyüğü
    ≤ hedef_dbtp − pay_db (−1,1 dBTP). Aşarsa tavan aşım kadar (+0,1 dB) düşürülür ve yeniden(tavan) çağrılır (miksle'nin
    son aşaması WAV'ı yeniden yazar; verilmezse WAV'ın kendisi yeniden sınırlanır), sonra yeniden kodlanır.
    Ayrıca AAC'nin WAV'a göre gecikmesi (örnek) ölçülür: 0 olmalı (kodlayıcı başlangıç dolgusu atlanıyor)."""
    log = (lambda *a: None) if sessiz else (lambda *a: print(*a, flush=True))
    if tavan_dbtp is None: tavan_dbtp = gercek_tepe_db(_coz(wav))
    gecmis = []
    for it in range(en_cok + 1):
        subprocess.run(aac_komutu(wav, m4a, bitrate), check=True)
        o = ffmpeg_olc(m4a); x = _coz(m4a)
        tp_k = gercek_tepe_db(x); asan = int((np.abs(x) >= 1.0).sum())
        tp = max(o['TP'], tp_k)
        gecmis.append(dict(tavan=tavan_dbtp, I=o['I'], LRA=o['LRA'], TP_ffmpeg=o['TP'], TP_4x=tp_k, asan_ornek=asan))
        log(f'AAC {bitrate}: tavan {tavan_dbtp:.2f} → I {o["I"]:.1f} LUFS, gerçek tepe {o["TP"]:.1f} dBTP (ebur128) / '
            f'{tp_k:.2f} dBTP (4×), 0 dBFS üstü {asan} örnek')
        if tp <= hedef_dbtp - pay_db: break
        if it == en_cok: raise RuntimeError(f'AAC gerçek tepe {tp:.2f} dBTP > {hedef_dbtp - pay_db:.2f}: {en_cok} denemede inmedi')
        tavan_dbtp -= (tp - (hedef_dbtp - pay_db)) + 0.1
        if yeniden is not None: yeniden(tavan_dbtp)
        else: _wav_yeniden_sinirla(wav, tavan_dbtp)
    gk = _gecikme_olc(_coz(wav), x)
    sonuc = dict(m4a=m4a, bitrate=bitrate, tavan_dbtp=tavan_dbtp, deneme=len(gecmis), gecmis=gecmis, I=gecmis[-1]['I'],
                 LRA=gecmis[-1]['LRA'], TP=max(gecmis[-1]['TP_ffmpeg'], gecmis[-1]['TP_4x']), TP_ffmpeg=gecmis[-1]['TP_ffmpeg'],
                 TP_4x=gecmis[-1]['TP_4x'], asan_ornek=gecmis[-1]['asan_ornek'], gecikme_ornek=gk,
                 sure_sn=x.shape[1] / SR)
    log(f'AAC doğrulandı: {m4a} ({bitrate}, {len(gecmis)} deneme), I {sonuc["I"]:.1f} LUFS, gerçek tepe {sonuc["TP"]:.2f} dBTP '
        f'≤ {hedef_dbtp - pay_db:.1f}, WAV\'a göre gecikme {gk} örnek')
    if abs(sonuc['I'] - MIKS_LUFS) > 0.3 or gk != 0:
        raise RuntimeError(f'AAC denetimi: I {sonuc["I"]:.1f} LUFS (hedef {MIKS_LUFS}), gecikme {gk} örnek — tavan '
                           f'{tavan_dbtp:.2f} dBTP\'ta sınırlayıcı gürlüğü tutamıyor: bit hızını düşürme (render: {AAC_BITRATE})')
    return sonuc


def muksle(video, m4a, mp4, hedef_dbtp=HEDEF_DBTP, sessiz=False):
    """Render'ın son adımı: muks_komutu (ses kopyalanır) → son mp4'ün sesini ölçer ve kuralları denetler:
    AAC, 48 kHz, 2 kanal; ebur128 gerçek tepe ≤ hedef_dbtp ve kendi 4× ölçüm ≤ hedef_dbtp; bütünleşik −14 ± 0,3 LUFS;
    ses ve görüntü süreleri ±0,05 sn; m4a'ya göre gecikme 0 örnek. Kural tutmazsa RuntimeError."""
    log = (lambda *a: None) if sessiz else (lambda *a: print(*a, flush=True))
    subprocess.run(muks_komutu(video, m4a, mp4), check=True)
    def akis(sec):
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', sec, '-show_entries',
                            'stream=codec_name,sample_rate,channels,bit_rate,duration', '-of', 'json', mp4],
                           capture_output=True, text=True, check=True).stdout
        return json.loads(r)['streams'][0]
    a, v = akis('a:0'), akis('v:0')
    o = ffmpeg_olc(mp4); x = _coz(mp4); tp_k = gercek_tepe_db(x)
    gk = _gecikme_olc(_coz(m4a), x)
    s = dict(codec=a['codec_name'], sample_rate=int(a['sample_rate']), channels=int(a['channels']),
             bit_rate=int(a.get('bit_rate', 0)), ses_sure=float(a['duration']), video_sure=float(v['duration']),
             I=o['I'], LRA=o['LRA'], TP_ffmpeg=o['TP'], TP_4x=tp_k, asan_ornek=int((np.abs(x) >= 1.0).sum()), gecikme_ornek=gk)
    log(f'muks: {mp4}: {s["codec"]} {s["sample_rate"]} Hz {s["channels"]} kanal {s["bit_rate"] / 1000:.0f} kb/s | '
        f'I {s["I"]:.1f} LUFS, LRA {s["LRA"]:.1f} LU, gerçek tepe {s["TP_ffmpeg"]:.1f} dBTP (ebur128) / {tp_k:.2f} (4×), '
        f'0 dBFS üstü {s["asan_ornek"]} örnek | ses {s["ses_sure"]:.3f} sn, görüntü {s["video_sure"]:.3f} sn | gecikme {gk} örnek')
    hata = []
    if s['codec'] != 'aac' or s['sample_rate'] != SR or s['channels'] != 2: hata.append('ses akışı AAC 48 kHz stereo değil')
    if max(s['TP_ffmpeg'], tp_k) > hedef_dbtp: hata.append(f'gerçek tepe {max(s["TP_ffmpeg"], tp_k):.2f} > {hedef_dbtp} dBTP')
    if abs(s['I'] - MIKS_LUFS) > 0.3: hata.append(f'gürlük {s["I"]:.1f} LUFS (hedef {MIKS_LUFS})')
    if abs(s['ses_sure'] - s['video_sure']) > 0.05: hata.append('ses ve görüntü süreleri farklı')
    if gk != 0: hata.append(f'ses {gk} örnek kaymış')
    if hata: raise RuntimeError('muks denetimi: ' + '; '.join(hata))
    return s


# ════════════════════════════════════════════ ölçümler
def ffmpeg_olc(yol):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', yol, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    s = r[r.rfind('Summary:'):]
    g = lambda p: float(re.search(p, s).group(1)) if re.search(p, s) else float('nan')
    return dict(I=g(r'I:\s+(-?[\d.]+) LUFS'), LRA=g(r'LRA:\s+(-?[\d.]+) LU'), TP=g(r'Peak:\s+(-?[\d.]+) dBFS'))


_GREF = None
def _gurultuluk_ham(m, nfft=2048):
    hop = nfft // 2
    if len(m) < nfft + hop: m = np.pad(m, (0, nfft + hop - len(m)))
    fr = np.lib.stride_tricks.sliding_window_view(m, nfft)[::hop] * np.hanning(nfft)
    P = np.abs(np.fft.rfft(fr, axis=1)) ** 2
    f = np.fft.rfftfreq(nfft, 1 / SR); b = (f >= 300) & (f <= 7000)
    E = P[:, b].sum(1); ok = E > E.max() * 1e-3
    Pb = P[ok][:, b]
    yer = nd.median_filter(Pb, size=(1, 17), mode='nearest') + 1e-30     # tepeyi içermeyen yerel taban
    q = Pb / yer
    return np.exp(np.mean(np.log(q + 1e-30), 1)) / np.mean(q, 1)


def tonallik_olc(x, ekler=()):
    """Tonallık / yumuşaklık ölçümleri (orta kanal). ekler: aynı üretecin başka tohumlu örnekleri (spektrum ortalaması).
    sfm: 150–8000 Hz Wiener düzlüğü (renkli gürültüde 1'den küçüktür; tonallık değil, renk de etkiler)
    tepe_db: uzun süreli spektrumda ±1/6 oktav medyanın üstündeki en yüksek dar tepe (tonal tepe; < 6 dB = yok)
    gurultuluk: kare kare (43 ms) yerel medyanla beyazlatılmış spektrumun düzlüğü, beyaz gürültüye oranla
                (medyan ve %5'lik; 1 = saf gürültü; sinüs içeren kare belirgin düşer)
    hf9k_db: 9 kHz üstü enerji / toplam (dB)
    Atak ölçüleri 1 ms'lik, YUMUŞATMASIZ RMS zarfından (orta kanal; 20 ms'den kısa atakları da görür):
    giris_ms: tepenin −20 dB'sinden −3 dB'sine çıkış (−3'e ilk varıştan önceki son −20 altı kareden); hedef ≥ 10 ms
    sivrilik_db: bir 1 ms karenin ±20 ms çevresinin (±2 ms hariç) ortalama gücüne oranı, en çok (tepe −30 dB üstü
                 kareler). Çevresinden sivrilen tek çıt bunu büyütür; düzgün gürültü dokusu ~8–10 dB verir.
    onceki30_db: karenin önceki 30 ms ortalamasına oranı, en çok — girişten SONRA (−3 dB'ye varıştan itibaren):
                 doku içinde sivrilen tanecik ölçüsü (sessizlikten başlayan her girişte bu oran zaten büyük olur)."""
    global _GREF
    m = np.atleast_2d(x).mean(0).astype(np.float64)
    tum = np.concatenate([m] + [np.atleast_2d(e).mean(0) for e in ekler])
    nps = 8192 if len(tum) > 6 * SR else 2048
    f, P = sg.welch(tum, SR, nperseg=nps, noverlap=nps // 2)
    b = (f >= 150) & (f <= 8000)
    Pd = 10 * np.log10(P + 1e-30)
    sfm = float(np.exp(np.mean(np.log(P[b] + 1e-30))) / np.mean(P[b]))
    tepe = -99.0
    for i in np.where(b)[0]:
        lo, hi = np.searchsorted(f, [f[i] / 2 ** (1 / 6), f[i] * 2 ** (1 / 6)])
        tepe = max(tepe, Pd[i] - np.median(Pd[max(lo, 0):max(hi, lo + 1)]))
    if _GREF is None: _GREF = float(np.median(_gurultuluk_ham(np.random.default_rng(1).standard_normal(SR * 4))))
    gq = _gurultuluk_ham(tum) / _GREF
    hf = float(10 * np.log10(P[f >= 9000].sum() / (P.sum() + 1e-30) + 1e-30))
    return dict(sfm=sfm, tepe_db=float(tepe), gurultuluk=float(np.median(gq)), gurultuluk_p5=float(np.percentile(gq, 5)),
                hf9k_db=hf, **atak_olc(m))


def atak_olc(x):
    """1 ms yumuşatmasız RMS zarfından giris_ms, sivrilik_db, onceki30_db (tanımlar: tonallik_olc)."""
    m = np.atleast_2d(x).mean(0).astype(np.float64)
    h = SR // 1000; k = len(m) // h
    pw = np.mean(m[:k * h].reshape(k, h) ** 2, 1) + 1e-20; e = 10 * np.log10(pw); P = e.max()
    i3 = int(np.argmax(e >= P - 3)); alt = np.where(e[:i3] < P - 20)[0]
    giris = float(i3 - (alt[-1] if len(alt) else -1))
    c = np.concatenate([[0.0], np.cumsum(pw)])
    i = np.arange(22, k - 22)
    cev = (c[i + 21] - c[i + 3] + c[i - 2] - c[i - 20]) / 36.0
    ok = e[i] >= P - 30
    siv = float(np.max(e[i][ok] - 10 * np.log10(cev[ok]))) if ok.any() else 0.0
    j = np.arange(max(i3, 30), k)
    onc = 10 * np.log10((c[j] - c[j - 30]) / 30.0 + 1e-20); okj = e[j] >= P - 30
    o30 = float(np.max(e[j][okj] - onc[okj])) if okj.any() else 0.0
    return dict(giris_ms=giris, sivrilik_db=siv, onceki30_db=o30)


# ════════════════════════════════════════════ görsel denetim paftaları (cv2)
def _yazi(im, s, xy, k=0.5, renk=(235, 235, 235)):
    import cv2
    if sum(renk) > 380: cv2.putText(im, s, xy, cv2.FONT_HERSHEY_SIMPLEX, k, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(im, s, xy, cv2.FONT_HERSHEY_SIMPLEX, k, renk, 1, cv2.LINE_AA)


def spektrogram_paftasi(parcalar, yol, gen=1500, yuk=230, aralik_db=75):
    """Her parça: log-frekans spektrogram (50 Hz–16 kHz) + altında 10 ms RMS zarfı (dB)."""
    import cv2
    paneller = []
    for ad, x in parcalar:
        m = np.atleast_2d(x).mean(0)
        f, t, Z = sg.stft(m, SR, nperseg=2048, noverlap=2048 - 256)
        P = 20 * np.log10(np.abs(Z) + 1e-9)
        sat = np.geomspace(16000, 50, yuk)
        im = np.stack([np.interp(sat, f, P[:, j]) for j in range(P.shape[1])], 1)
        top = im.max(); im = np.clip((im - (top - aralik_db)) / aralik_db, 0, 1)
        im = cv2.resize((im * 255).astype(np.uint8), (gen, yuk), interpolation=cv2.INTER_AREA)
        im = cv2.applyColorMap(im, cv2.COLORMAP_MAGMA)
        for fq, lb in ((100, '100'), (1000, '1k'), (4000, '4k'), (8000, '8k'), (10000, '10k')):
            yy = int(np.interp(np.log(fq), np.log(sat[::-1]), np.arange(yuk)[::-1]))
            cv2.line(im, (0, yy), (gen, yy), (90, 90, 90) if fq != 8000 else (60, 160, 60), 1)
            _yazi(im, lb, (4, yy - 3), 0.38)
        zr = np.full((70, gen, 3), 22, np.uint8)
        h = int(0.01 * SR); k = len(m) // h
        r = 10 * np.log10(np.mean(m[:k * h].reshape(k, h) ** 2, 1) + 1e-20); r = np.clip(r - r.max() + 50, 0, 50) / 50
        xs = np.linspace(0, gen - 1, k).astype(int); ys = (66 - r * 62).astype(int)
        cv2.polylines(zr, [np.stack([xs, ys], 1).astype(np.int32)], False, (230, 230, 230), 1, cv2.LINE_AA)
        for db in (10, 25, 40): yy = int(66 - (50 - db) / 50 * 62); cv2.line(zr, (0, yy), (gen, yy), (60, 60, 60), 1)
        _yazi(im, f'{ad}  ({len(m) / SR:.2f} sn)', (40, 20), 0.55)
        _yazi(zr, 'RMS 10 ms (tepe-50..0 dB)', (40, 14), 0.38)
        paneller += [im, zr, np.full((6, gen, 3), 255, np.uint8)]
    cv2.imwrite(yol, np.vstack(paneller))


def zaman_paftasi(rapor, yol, gen=1600):
    """Konuşma / yatak kısa süreli (3 sn) ve anlık gürlük + bastırma eğrisi."""
    import cv2
    K, Y, B = rapor['_konusma'], rapor['_yatak'], rapor['_bastirma']
    H = 520; im = np.full((H, gen, 3), 250, np.uint8)
    dur = K.shape[1] / SR
    def y_of(L): return int(np.interp(L, [-70, -5], [H - 40, 20]))
    def x_of(t): return int(t / dur * (gen - 60)) + 50
    for L in range(-70, 0, 5):
        cv2.line(im, (50, y_of(L)), (gen - 10, y_of(L)), (225, 225, 225) if L % 10 else (200, 200, 200), 1)
        if L % 10 == 0: _yazi(im, f'{L}', (8, y_of(L) + 4), 0.4, (60, 60, 60))
    for t in range(0, int(dur) + 1, 10):
        cv2.line(im, (x_of(t), 20), (x_of(t), H - 40), (215, 215, 215), 1); _yazi(im, f'{t}s', (x_of(t) - 10, H - 22), 0.4, (60, 60, 60))
    for (x, pen, renk) in ((K, 0.4, (215, 170, 140)), (Y, 0.4, (140, 200, 140)), (K, 3.0, (170, 70, 20)), (Y, 3.0, (40, 140, 40))):
        L, tc = anlik_lufs(x, pen, 0.05); L = np.maximum(L, -70)
        cv2.polylines(im, [np.stack([[x_of(t) for t in tc], [y_of(v) for v in L]], 1).astype(np.int32)], False, renk,
                      2 if pen == 3.0 else 1, cv2.LINE_AA)
    bt = np.arange(0, len(B), SR // 50)
    cv2.polylines(im, [np.stack([[x_of(t / SR) for t in bt], [y_of(-60 + 20 * np.log10(B[t]) * 2) for t in bt]], 1).astype(np.int32)],
                  False, (40, 40, 200), 1, cv2.LINE_AA)
    _yazi(im, f'konusma (mavi) {rapor["konusma_lufs"]:.1f} LUFS | yatak (yesil, bastirilmis) {rapor["yatak_lufs"]:.1f} LUFS | '
              f'fark {rapor["fark_lu"]:.1f} LU | miks {rapor["miks_lufs"]:.2f} LUFS, {rapor["miks_tepe_dbtp"]:.2f} dBTP | '
              f'kirmizi: bastirma egrisi (x2, -60 taban) | ince: anlik 0.4 sn, kalin: kisa 3 sn', (55, 14), 0.42, (30, 30, 30))
    cv2.imwrite(yol, im)


# ════════════════════════════════════════════ örnek liste (plan.md / planlar/BRIEF.md'deki olaylarla)
def ornek_ortamlar():
    return [(-0.5, 9.9, 'su_ortam', -10, 0.5), (9.9, 18.0, 'su_ortam', -14, 0.4),
            (18.0, 25.8, 'ruzgar_esinti', -12, 0.3),
            (25.8, 36.7, 'yagmur_ortam', -9, (0.25, 0.5)), (27.3, 55.2, 'su_ortam', -12, 0.45),
            (36.7, 55.2, 'yagmur_ortam', -11, 0.45),
            (55.2, 83.0, 'ruzgar_esinti', -11, 0.3),
            (83.0, 89.8, 'su_ortam', -10, (0.5, 0.9)), (89.8, 104.8, 'su_ortam', -8, 0.9),
            (88.8, 104.8, 'yagmur_ortam', -8, (0.3, 0.75)), (104.8, 110.4, 'yagmur_ortam', -18, 0.35)]


def ornek_olaylar():
    return [(0.1, 'ruzgar_esinti', -2, 2.2), (0.15, 'yaprak_hisirti', -6, 1.8), (2.8, 'kanat', -8, 0.7),
            (5.5, 'gecis', -6, 3.4), (8.9, 'kumas', -10, 0.8),
            (13.6, 'ruzgar_esinti', -3, 2.4), (13.65, 'yaprak_hisirti', -6, 1.8),
            (22.3, 'ruzgar_esinti', -6, 1.8), (23.5, 'gecis', -8, 3.2),
            (31.4, 'yaprak_hisirti', -10, 1.2), (37.4, 'kumas', -10, 0.7), (40.2, 'ruzgar_esinti', -6, 1.8),
            (42.0, 'yaprak_hisirti', -6, 2.0), (45.1, 'kumas', -11, 0.6), (46.6, 'gecis', -10, 3.0, {'yon': 1}),
            (55.6, 'kumas', -14, 1.2), (60.8, 'filiz', -10, 1.6), (64.4, 'kumas', -12, 0.6),
            (67.4, 'filiz', -8, 1.4), (68.6, 'gecis', -10, 2.4), (71.7, 'kanat', -8, 0.9),
            (74.6, 'gecis', -8, 3.0), (82.0, 'kanat', -12, 0.7), (86.6, 'ruzgar_esinti', -4, 2.4),
            (87.9, 'tasma', -8, 2.0), (90.1, 'tasma', -4, 3.6), (94.03, 'meyve_dusme', -8, 0.45),
            (94.43, 'meyve_dusme', -10, 0.45), (96.7, 'tasma', -6, 2.4), (101.4, 'gecis', -12, 2.6)]


def planlardan_topla(tam=False):
    """zaman_cizelgesi.json'daki planların SES_OLAYLARI / SES_ORTAM listelerini toplar.
    Dönüş: (olaylar, ortamlar, video_sure, eksikler). Yalnız plan dosyasının KENDİSİ henüz yoksa (o modül için
    ModuleNotFoundError) plan atlanır ve `eksikler`e yazılır; başka her hata (sözdizimi, plan içindeki eksik içe
    aktarma, bilinmeyen tür, bozuk liste) miksi durdurur. tam=True (son miks): eksik plan varsa durur."""
    import importlib
    if W not in sys.path: sys.path.insert(0, W)
    Z = json.load(open(os.path.join(W, 'zaman_cizelgesi.json')))
    olay, ortam, eksik = [], [], []
    for z in Z:
        mod = 'kapanis' if z['plan'] == 'kapanis' else f"planlar.{z['plan']}"
        try:
            m = importlib.import_module(mod)
        except ModuleNotFoundError as e:
            if e.name != mod: raise RuntimeError(f"{z['plan']} yüklenemedi (planın içindeki içe aktarma): {e}") from e
            eksik.append(z['plan']); continue
        except Exception as e:
            raise RuntimeError(f"{z['plan']} yüklenemedi: {type(e).__name__}: {e}") from e
        ol, orr = list(getattr(m, 'SES_OLAYLARI', [])), list(getattr(m, 'SES_ORTAM', []))
        for o in ol:
            if len(o) < 4 or o[1] not in URETEC: raise RuntimeError(f"{z['plan']} SES_OLAYLARI bozuk: {o!r}")
            if not (z['t0'] - 0.05 <= float(o[0]) <= z['t1']): print(f"  uyarı: {z['plan']} olayı plan dışında başlıyor: {o!r}")
        for o in orr:
            if len(o) < 5 or o[2] not in URETEC: raise RuntimeError(f"{z['plan']} SES_ORTAM bozuk: {o!r}")
        olay += ol; ortam += orr
    if eksik:
        msg = f"eksik plan dosyası ({len(eksik)}/{len(Z)}): {', '.join(eksik)}"
        if tam: raise RuntimeError('SON MİKS YAPILAMAZ — ' + msg)
        print(f'!! TASLAK MİKS — {msg}; bu planların sesleri yok. Son miks: python3 ses.py planlar --son')
    return olay, ortam, Z[-1]['t1'] + GECIKME, eksik


# ════════════════════════════════════════════ komut satırı
def _olc_komutu():
    ornek = [('ruzgar_esinti', 2.2, None, True, {}), ('ruzgar_esinti', 20.0, 0.4, False, {}),
             ('yaprak_hisirti', 1.8, None, True, {}), ('su_ortam', 20.0, 0.5, False, {}),
             ('yagmur_ortam', 20.0, 0.5, False, {}), ('yagmur_ortam', 12.0, (0.0, 1.0), False, {}),
             ('kanat', 0.8, None, True, {}), ('gecis', 3.2, None, True, {'yon': 1}), ('kumas', 0.7, None, True, {}),
             ('filiz', 1.8, None, True, {}), ('tasma', 3.6, None, True, {}), ('meyve_dusme', 0.45, None, True, {})]
    print('atak (1 ms yumuşatmasız zarf; olaylarda 8 tohum): giriş = tepe −20→−3 dB süresi, en kısası (hedef ≥ 10 ms); '
          'sivrilik / önceki30 = en büyüğü (düzgün gürültü dokusu ~8–10 dB)')
    print(f'{"tür":<15}{"sn":>5} {"sfm":>6} {"tepe dB":>8} {"gürültülük":>11} {"%5":>6} {">9k dB":>8} {"giriş ms":>9} '
          f'{"sivrilik":>9} {"önceki30":>9} {"LUFS":>7}')
    parcalar = []
    for tur, sure, sid, olay, kw in ornek:
        x = uret(tur, sure, sid, seed=1, olay=olay, **kw)
        ek = [uret(tur, sure, sid, seed=s2, olay=olay, **kw) for s2 in range(2, 9)] if sure < 6 else []
        o = tonallik_olc(x, ek)
        A = [atak_olc(y) for y in [x] + ek]
        L = anlik_lufs(x)[0].max() if olay else butunlesik_lufs(x)
        ad = tur + ('' if olay else f' ortam s={sid}')
        print(f'{ad[:15]:<15}{sure:>5.1f} {o["sfm"]:>6.3f} {o["tepe_db"]:>8.2f} {o["gurultuluk"]:>11.3f} {o["gurultuluk_p5"]:>6.3f} '
              f'{o["hf9k_db"]:>8.1f} {min(a["giris_ms"] for a in A):>9.0f} {max(a["sivrilik_db"] for a in A):>9.1f} '
              f'{max(a["onceki30_db"] for a in A):>9.1f} {L:>7.1f}')
        parcalar.append((ad, x if sure <= 8 else x[:, :int(8 * SR)]))
    # tonal kıyas (ölçümün tonu yakaladığını göstermek için): 440 Hz sinüs + gürültü
    tt = np.arange(2 * SR) / SR
    ky = 0.05 * np.random.default_rng(3).standard_normal(len(tt)) + 0.05 * np.sin(2 * np.pi * 440 * tt)
    o = tonallik_olc(np.stack([ky, ky]))
    print(f'{"[kıyas: sinüs]":<15}{2.0:>5.1f} {o["sfm"]:>6.3f} {o["tepe_db"]:>8.2f} {o["gurultuluk"]:>11.3f} {o["gurultuluk_p5"]:>6.3f}'
          f'   ← ölçüm tonu yakalıyor')
    ky = np.random.default_rng(4).standard_normal(SR) * np.concatenate([np.zeros(SR // 2), np.ones(SR // 2)]) * 0.1
    o = atak_olc(np.stack([ky, ky]))
    print(f'{"[kıyas: sert]":<15}{1.0:>5.1f} {"":>6} {"":>8} {"":>11} {"":>6} {"":>8} {o["giris_ms"]:>9.0f}'
          f'{"":>20}   ← anında başlayan gürültü (ani başlangıç ölçeği)')
    ky = 0.02 * np.random.default_rng(5).standard_normal(SR)
    for t0 in (0.2, 0.45, 0.7):                       # düz zemin üstünde 2 ms atak + 4 ms sönümlü üç çıt
        tt = np.arange(int(0.03 * SR)) / SR
        ky[int(t0 * SR):int(t0 * SR) + len(tt)] += 0.2 * np.random.default_rng(6).standard_normal(len(tt)) * np.where(
            tt < 0.002, np.sin(0.5 * np.pi * tt / 0.002) ** 2, np.exp(-(tt - 0.002) / 0.004))
    o = atak_olc(np.stack([ky, ky]))
    print(f'{"[kıyas: çıt]":<15}{1.0:>5.1f} {"":>6} {"":>8} {"":>11} {"":>6} {"":>8} {"":>9} {o["sivrilik_db"]:>9.1f}'
          f' {o["onceki30_db"]:>9.1f}   ← gürültü zemininde 2 ms atak çıtlar (sivrilik ölçeği)')
    spektrogram_paftasi(parcalar[:6], os.path.join(W, 'ses_spektrogram_1.png'))
    spektrogram_paftasi(parcalar[6:], os.path.join(W, 'ses_spektrogram_2.png'))
    print('pafta:', os.path.join(W, 'ses_spektrogram_1.png'), os.path.join(W, 'ses_spektrogram_2.png'))


def _test_komutu():
    yol = os.path.join(W, 'ses_test.wav')
    r = miksle(ornek_olaylar(), ornek_ortamlar(), yol, 110.9, govdeler=True)
    print('\nffmpeg ebur128 (peak=true):')
    kok = os.path.splitext(yol)[0]
    for ad, p in (('miks', yol), ('konuşma', kok + '_konusma.wav'), ('yatak (bastırılmış)', kok + '_yatak.wav'),
                  ('yatak (bastırmasız)', kok + '_yatak_ham.wav')):
        o = ffmpeg_olc(p); r['ff_' + ad] = o
        print(f'  {ad:<22} I {o["I"]:>6.1f} LUFS   LRA {o["LRA"]:>4.1f} LU   gerçek tepe {o["TP"]:>6.1f} dBTP')
    fk = r['ff_konuşma']['I']
    print(f'  fark konuşma−yatak: {fk - r["ff_yatak (bastırılmış)"]["I"]:.1f} LU (bastırılmış), '
          f'{fk - r["ff_yatak (bastırmasız)"]["I"]:.1f} LU (bastırmasız)')
    print(f'  kısa süreli (3 sn) en yüksek: konuşma {r["konusma_kisa_max"]:.1f}, yatak {r["yatak_kisa_max"]:.1f} LUFS; '
          f'yatak anlık en yüksek {r["yatak_anlik_max"]:.1f} LUFS')
    # konuşma sırasında / aralıklarda yatak gürlüğü
    B = r['_bastirma']; Yb = r['_yatak']
    ic = B < 10 ** (-0.9 * BASTIRMA_DB / 20)
    print(f'  yatak konuşma sırasında {butunlesik_lufs(Yb[:, ic]):.1f} LUFS (bastırılmış), aralıklarda {r["yatak_aralik_lufs"]:.1f} LUFS '
          f'→ konuşmanın {r["konusma_lufs"] - butunlesik_lufs(Yb[:, ic]):.1f} / {r["fark_aralik_lu"]:.1f} LU altında '
          f'(bastırma {BASTIRMA_DB} dB; zamanın %{ic.mean() * 100:.0f}\'ı tam bastırılmış)')
    Yh = r['_yatak'] / np.maximum(B, 1e-6)
    print(f'  bastırma derinliği (konuşma sırasında, aynı yatak bastırmasız − bastırılmış): '
          f'{butunlesik_lufs(Yh[:, ic]) - butunlesik_lufs(Yb[:, ic]):.2f} dB')
    o = tonallik_olc(Yh)
    print(f'  yatağın tamamı: tonal tepe {o["tepe_db"]:.2f} dB, gürültülük {o["gurultuluk"]:.3f} (%5: {o["gurultuluk_p5"]:.3f}), '
          f'9 kHz üstü {o["hf9k_db"]:.1f} dB')
    print(f'  konuşma kaynağı kaydı: {r["konusma_kaynak_lufs"]:.2f} LUFS; miks kazancı {r["miks_kazanc_db"]:+.2f} dB; '
          f'yatak tavanı kısması {r["yatak_tavan_kisma_db"]:.2f} dB')
    # konuşma süzgeci: aktarım ve tepe büyümesi
    sos = _sos('highpass', KONUSMA_HP[1], KONUSMA_HP[0])
    im = np.zeros(4 * SR); im[2 * SR] = 1; H = np.abs(np.fft.rfft(sg.sosfiltfilt(sos, im))); fq = np.fft.rfftfreq(len(im), 1 / SR)
    k0 = konusma_yukle(); k1 = sg.sosfiltfilt(sos, k0, axis=-1)
    g0 = 10 ** ((MIKS_LUFS - butunlesik_lufs(k0)) / 20); g1 = 10 ** ((MIKS_LUFS - butunlesik_lufs(k1)) / 20)
    print(f'  konuşma süzgeci ({KONUSMA_HP[0]}. derece, sıfır evre): ' +
          ', '.join(f'{q} Hz {20 * np.log10(H[np.argmin(abs(fq - q))]):+.2f} dB' for q in (60, 70, 80, 100, 120)) +
          f'; −14 LUFS\'ta gerçek tepe {gercek_tepe_db(k0 * g0):.2f} → {gercek_tepe_db(k1 * g1):.2f} dBTP')
    zaman_paftasi(r, os.path.join(W, 'ses_test_zaman.png'))
    print('pafta:', os.path.join(W, 'ses_test_zaman.png'))
    # son mp4 sınaması: render'ın muks komutuyla sahte (küçük, düz renk) görüntü + doğrulanmış AAC
    vid = os.path.join(W, 'ses_test_goruntu.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=0x3C775A:s=108x192:r=30:d=110.9',
                    '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', vid], check=True)
    print('\nson mp4 sınaması (muks_komutu, ses kopyalanır):')
    muksle(vid, r['aac']['m4a'], os.path.join(W, 'ses_test_muks.mp4'))


if __name__ == '__main__':
    a = sys.argv[1:] or ['test']
    tam = '--son' in a; a = [x for x in a if x != '--son']
    if a[0] == 'olc': _olc_komutu()
    elif a[0] == 'test': _test_komutu()
    elif a[0] == 'planlar':
        ol, orr, vs, eksik = planlardan_topla(tam=tam)
        print(f'{len(ol)} olay, {len(orr)} ortam kesiti, video {vs:.2f} sn')
        miksle(ol, orr, a[1] if len(a) > 1 else os.path.join(W, 'ses_miks.wav'), vs)
        if eksik: print(f'!! TASLAK MİKS — eksik planlar: {", ".join(eksik)}')
    elif a[0] == 'kodla':
        w = a[1] if len(a) > 1 else os.path.join(W, 'ses_miks.wav')
        kodla_dogrula(w, a[2] if len(a) > 2 else os.path.splitext(w)[0] + '.m4a', a[3] if len(a) > 3 else AAC_BITRATE)
    elif a[0] == 'muks':
        muksle(a[1] if len(a) > 1 else os.path.join(W, 'video_sessiz.mp4'),
               a[2] if len(a) > 2 else os.path.join(W, 'ses_miks.m4a'), a[3] if len(a) > 3 else os.path.join(W, 'video.mp4'))
    else: print(__doc__)
