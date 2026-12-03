#!/usr/bin/env python3
"""Kenz tanıtım filmi – kare kare render.

Kullanım:
  python3 render.py kurgu.json cikti.mp4 [--boyut 1280x720] [--is 3] [--aralik 0:10]
  python3 render.py kurgu.json kare.png --kare 12.5        (tek kare)

Her kare şu sırayla kurulur:
  stok klip karesi -> doğrusal itme (zoom) -> renk/ton (gorunum.grade) -> kesmede mikro erime
  -> motto yazısı (harf aralığı yavaşça açılır) -> krem kart / logo
  -> film dokusu (gorunum.texture: gren, titreme, toz) -> açılış/kapanış kararması

Kurgu dili, referans filmden ölçülen kurallara dayanır: her vuruşta bir görüntü, her kesmede
4 karelik yumuşak geçiş, merkezden doğrusal itme, kesmeden 2 kare sonra beliren yazı.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)

import gorunum  # noqa: E402
import yazi  # noqa: E402

KESME_ERIME = (0.55, 0.27, 0.13, 0.06)        # kesmeden sonraki karelerde eski çekimin ağırlığı
YAZI_GIRIS = (0.0, 0.02, 0.45, 0.85, 0.94, 0.97)  # motto başladıktan sonraki karelerde opaklık


ONIZLEME_FPS = 30000 / 1001     # Shutterstock önizlemelerinin kare hızı; kurgudaki "hiz" değerleri bunlarla ayarlandı


def _tam(x: float) -> int:
    """En yakın tam sayı; tam yarımda aşağı (kaynakta daha kısa aralık kullanılır)."""
    return int(math.floor(x + 0.5 - 1e-6))


def yumusat(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def yavasla(x: float, us: float = 3.0) -> float:
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** us


# Çizim RGB'si -> oynatıcıda görülen RGB. Film dosyası BT.601 katsayılarıyla kodlanır, oynatıcı BT.709 ile çözer
# (bkz. _parca); ikisinin bileşkesi bu matristir. Griler değişmez; doygun yeşiller biraz koyulaşır, kırmızılar turuncuya kayar.
_E601 = np.array([[0.299, 0.587, 0.114], [-0.168736, -0.331264, 0.5], [0.5, -0.418688, -0.081312]])
_D709 = np.array([[1.0, 0.0, 1.5748], [1.0, -0.187324, -0.468124], [1.0, 1.8556, 0.0]])
EKRAN = (_D709 @ _E601).astype(np.float32)


def ekran_rengi(img: np.ndarray) -> np.ndarray:
    """Çizilen kareyi (float RGB, 0-1) film dosyasını oynatan birinin göreceği renklere çevirir."""
    return np.clip(img @ EKRAN.T, 0, 1)


def _alfa_oku(yol: str) -> np.ndarray:
    return np.asarray(Image.open(yol).convert("RGBA"), np.float32)[..., 3] / 255.0


class Film:
    def __init__(self, kurgu_yolu: str, boyut: tuple[int, int] | None = None):
        self.k = json.load(open(kurgu_yolu, encoding="utf-8"))
        self.kok = os.path.dirname(os.path.abspath(kurgu_yolu))
        self.fps = self.k.get("fps", 24)
        self.W, self.H = boyut or tuple(self.k.get("boyut", [1280, 720]))
        self.sure = self.k["sure"]
        self.n = int(round(self.sure * self.fps))
        self.calisma = os.path.expanduser(os.environ.get("KENZ_CALISMA", self.k.get("calisma", "")))
        self.cekimler = self.k["cekimler"]
        self.mottolar = self.k["mottolar"]
        self.kart = self.k["kart"]
        self.logo = self.k["logo"]
        self.ya = self.k["yazi"]
        self.font = self._yol(self.ya["font"])
        self.tohum = self.k.get("tohum", 7)
        self._kart_hazir = False
        self._kaynama: dict[int, np.ndarray] = {}

    # ------------------------------------------------------------------ yollar
    def _yol(self, p: str) -> str:
        if os.path.isabs(p):
            return p
        for kok in (self.kok, BURASI, self.calisma):
            q = os.path.join(kok, p)
            if os.path.exists(q):
                return q
        return os.path.join(self.kok, p)

    def klip_yolu(self, klip: str) -> str:
        for aday in (
            os.path.join(self.calisma, "footage", "lisansli", f"{klip}.mp4"),
            os.path.join(self.calisma, "footage", "lisansli", f"{klip}.mov"),
            os.path.join(self.calisma, "footage", "previews", f"{klip}.mp4"),
        ):
            if os.path.exists(aday):
                return aday
        raise FileNotFoundError(f"klip bulunamadı: {klip}")

    # ------------------------------------------------------------------ klipler
    @staticmethod
    def _tarama(yol: str, giris: float, sure: float) -> str:
        """Kaynak 'taramalı' diye işaretliyse kullanılan aralık gerçekte nedir? (ffmpeg idet; işaret çoğu kez yanlıştır)
        'duz': kare kare çekilmiş; 'taramali': gerçek video taraması; 'telesine': 24 karelik film 3:2 düzeniyle 29,97'ye yayılmış."""
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{giris:.3f}", "-i", yol, "-t", f"{max(1.0, sure):.3f}",
                            "-an", "-vf", "idet", "-f", "null", "-"], capture_output=True, text=True).stderr
        m = re.findall(r"Multi frame detection: TFF:\s*(\d+) BFF:\s*(\d+) Progressive:\s*(\d+)", r)
        if not m:
            return "duz"
        tff, bff, duz = (int(x) for x in m[-1])
        if tff + bff <= duz:
            return "duz"
        t = re.findall(r"Repeated Fields: Neither:\s*(\d+) Top:\s*(\d+) Bottom:\s*(\d+)", r)
        if t:
            hic, ust, alt = (int(x) for x in t[-1])
            if ust + alt >= 0.25 * max(1, hic + ust + alt):      # 3:2 düzeninde karelerin %40'ında bir alan yinelenir
                return "telesine"
        return "taramali"

    @staticmethod
    def _tekrarsiz(yol: str, bas: float, sure: float, on: list[str]) -> tuple[list[int], int]:
        """Aralıktaki karelerden, bir öncekinin yinelemesi olmayanların sıra numaraları ve toplam kare sayısı.
        (Bazı kaynaklar 24 karelik görüntüyü 30 karelik dosyada her beşinci kareyi yineleyerek taşır: hareket takılır.)
        Karelerin yarısından çoğu yineleme görünüyorsa sahne durağandır; o zaman hiçbir kare atılmaz."""
        vf = ",".join(on + ["scale=160:90:flags=area", "format=gray"])
        ham = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{bas:.3f}", "-i", yol, "-t", f"{sure:.3f}", "-an", "-vf", vf,
                              "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        n = len(ham) // (160 * 90)
        if n < 3:
            return list(range(n)), n
        f = np.frombuffer(ham, np.uint8, n * 160 * 90).reshape(n, 90, 160).astype(np.float32)
        d = np.abs(np.diff(f, axis=0)).mean((1, 2))
        tekrar = d < 0.2 * float(np.median(d))
        if not tekrar.any() or tekrar.mean() > 0.5:
            return list(range(n)), n
        return [0] + [j + 1 for j in range(n - 1) if not tekrar[j]], n

    @lru_cache(maxsize=4)
    def cekim_kareleri(self, i: int) -> list[np.ndarray]:
        """Çekimin kareleri. Kaynak her zaman tam sayı kare adımıyla okunur (1, 2, 3 ...): 29,97 veya 25 kare/sn'lik
        klipler 24'e indirgenirken düzensiz kare atlaması olmaz; hız en yakın tam adıma yuvarlanır."""
        c = self.cekimler[i]
        yol = self.klip_yolu(c["klip"])
        pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                        "stream=width,height,avg_frame_rate,field_order,pix_fmt:format=duration", "-of", "json", yol],
                                       capture_output=True, text=True).stdout)
        klip_sure = float(pr.get("format", {}).get("duration", 0) or 0)
        pr = pr["streams"][0]
        sw, sh = int(pr["width"]), int(pr["height"])
        pay, payda = pr["avg_frame_rate"].split("/")
        kaynak_fps = float(pay) / max(1.0, float(payda))
        # Hız: kurgu, hepsi 29,97 kare/sn olan önizlemelerle ayarlandı ve orada tam kare adımına yuvarlandı (0,8x; 1,6x; 2,4x ...).
        # Lisanslı dosyaların kare hızı farklıdır (23,976 / 24 / 25 / 30): taslakta görülen gerçek hıza en yakın tam adım seçilir.
        gercek_hiz = max(1, _tam(c.get("hiz", 1.0) * ONIZLEME_FPS / self.fps)) * self.fps / ONIZLEME_FPS
        gorunen = int(round((c["t1"] - c["t0"]) * self.fps))                 # çekimin kendi kareleri
        adet_hedef = int(math.ceil((c["t1"] - c["t0"]) * self.fps)) + 7      # kesme erimesi için birkaç kare fazladan
        taslak_aralik = gorunen * gercek_hiz / self.fps                      # taslakta kaynaktan kullanılan süre (sn)
        # Kare ritmini değiştiren ön süzgeçler: tarama açma, telesine geri alma
        on: list[str] = []
        if pr.get("field_order") in ("tt", "bb", "tb", "bt"):
            tarama = self._tarama(yol, c["giris"], taslak_aralik * 1.5)
            if tarama == "telesine":      # filmin kendi 23,976 karesine dön: tam çözünürlük, yinelenen kare yok
                on = ["fieldmatch=order=auto:combmatch=full", "bwdif=mode=send_frame:parity=auto:deint=interlaced", "decimate"]
                kaynak_fps *= 0.8
            elif tarama == "taramali":    # gerçekten taramalı kaynak: kare başına bir kare
                on = ["bwdif=mode=send_frame:parity=auto:deint=all"]
        secim: list[int] | None = None
        if c.get("tekrarsiz"):
            # yinelenen kareleri olan kaynak: yalnızca yeni kareler sayılır
            a0 = max(0.0, c["giris"] - 0.5)
            pencere = (c["giris"] - a0) + adet_hedef / self.fps * gercek_hiz * 2.2 + 0.5
            tekil, n = self._tekrarsiz(yol, a0, pencere, on)
            fps_e = kaynak_fps * len(tekil) / max(1, n)
            adim = max(1, _tam(gercek_hiz * fps_e / self.fps))
            giris = max(a0, c["giris"] - (gorunen * adim / fps_e - taslak_aralik) / 2)
            u0 = next((u for u, j in enumerate(tekil) if a0 + j / kaynak_fps >= giris - 1e-6), 0)
            secim = tekil[u0::adim][:adet_hedef]
            giris, sure = a0, pencere
            sec = "select='" + "+".join(f"eq(n\\,{j})" for j in secim) + "'"
        else:
            adim = max(1, _tam(gercek_hiz * kaynak_fps / self.fps))
            # Tam adım taslaktaki hızı tutturamıyorsa (ör. 25 karelik dosyada 0,8x yerine 0,96x) fark iki uca eşit dağıtılır:
            # çekimin ortası taslaktaki anın aynısıdır.
            giris = max(0.0, c["giris"] - (gorunen * adim / kaynak_fps - taslak_aralik) / 2)
            kuyruk = 1 if i == len(self.cekimler) - 1 else len(KESME_ERIME)   # sonraki kesmenin erimesinde görünen kareler
            gerek = (gorunen + kuyruk) * adim / kaynak_fps
            if klip_sure > 0 and giris + gerek > klip_sure:                   # klibin sonunu aşma
                giris = max(0.0, klip_sure - gerek)
            sure = (adet_hedef * adim + 2) / kaynak_fps
            sec = f"select='not(mod(n\\,{adim}))'"
        ust = int(self.W * 1.5)
        # Renk: bütün kaynaklar BT.601 katsayılarıyla çözülür. Kurgu ve renk ayarı, etiketsiz olduğu için böyle çözülen
        # önizlemelerle yapıldı; "bt709" etiketli lisanslı dosyalar etiketine göre çözülürse onaylanan görüntüden sapar.
        renk = "in_color_matrix=bt601"
        if c.get("aralik") in ("tv", "pc"):       # kaynağın parlaklık aralığı etiketi yanlışsa (ör. 16-235 veri, "tam aralık" etiketi)
            renk += f":in_range={c['aralik']}"
        vf = on + [sec, f"scale='min(iw,{ust})':-2:flags=lanczos:{renk}", "format=rgb24"]
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{giris:.3f}", "-i", yol, "-t", f"{sure:.3f}", "-an",
               "-vf", ",".join(vf), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        if sw > ust:
            sh = int(sh * ust / sw / 2 + 1e-9) * 2
            sw = ust
        ham = subprocess.run(cmd, capture_output=True).stdout
        boy = sw * sh * 3
        adet = len(ham) // boy
        if adet == 0:
            raise RuntimeError(f"klip çözülemedi: {yol} giris={c['giris']}")
        return [np.frombuffer(ham, np.uint8, boy, j * boy).reshape(sh, sw, 3) for j in range(adet)]

    def _donustur(self, c: dict, src: np.ndarray, p: float) -> np.ndarray:
        """Kaynak kareyi çekimin p anındaki (0-1) itme ve kadrajıyla çerçeveye yerleştirir (uint8)."""
        if c.get("ayna"):
            src = src[:, ::-1]
        sh, sw = src.shape[:2]
        z0, z1 = c.get("zoom", [1.0, 1.4])
        z = z0 + (z1 - z0) * p                      # doğrusal ölçek: referanstaki gibi yumuşatma yok
        taban = max(self.W / sw, self.H / sh)
        s = taban * z
        pc = min(1.0, p)
        # bakış merkezi (ox, oy)'den (cx, cy)'ye kayar; verilmeyen uç diğerine eşittir
        ox, oy = c.get("ox", 0.5), c.get("oy", 0.5)
        cx = (ox + (c.get("cx", ox) - ox) * pc) * sw
        cy = (oy + (c.get("cy", oy) - oy) * pc) * sh
        yar_w, yar_h = self.W / (2 * s), self.H / (2 * s)
        cx = min(max(cx, yar_w), sw - yar_w)
        cy = min(max(cy, yar_h), sh - yar_h)
        M = cv2.getRotationMatrix2D((cx, cy), c.get("don", 0.0) * p, s)
        M[0, 2] += self.W / 2 - cx
        M[1, 2] += self.H / 2 - cy
        ic = cv2.INTER_CUBIC if s >= 1 else cv2.INTER_AREA
        return cv2.warpAffine(np.ascontiguousarray(src), M, (self.W, self.H), flags=ic, borderMode=cv2.BORDER_REFLECT_101)

    def cekim_karesi(self, i: int, t: float) -> np.ndarray:
        """i. çekimin film zamanı t'deki karesi: itme + renk uygulanmış, float32. t, çekimin bitişini aşabilir."""
        c = self.cekimler[i]
        kareler = self.cekim_kareleri(i)
        yerel = max(0.0, t - c["t0"])
        ki = min(len(kareler) - 1, int(round(yerel * self.fps)))
        p = yerel / max(1e-6, c["t1"] - c["t0"])
        img = self._donustur(c, kareler[ki], p).astype(np.float32) / 255.0
        poz = c["pozlama"] if "pozlama" in c else self.oto_pozlama(i)
        if abs(poz - 1.0) > 1e-3:
            img = np.clip(img * poz, 0, 1)
        return self.renk_inceltme(gorunum.grade(img, shot_seed=c.get("tohum", i), strength=c.get("guc", 1.0)))

    def renk_inceltme(self, img: np.ndarray) -> np.ndarray:
        """Baskı görünümüne yaklaştır: 'video mavisi'ni lacivert/petrole çek, siyahı çok hafif ve nötr kaldır."""
        R = self.k.get("renk", {})
        doy, ton, koyu, kaldir = R.get("mavi_doygunluk", 0.78), R.get("mavi_ton", 0.07), R.get("mavi_koyu", 0.05), R.get("siyah", 0.010)
        r, g, b = img[..., 0], img[..., 1], img[..., 2]
        w = np.clip((b - np.maximum(r, g)) / (b + 0.06) * 2.4, 0, 1)        # mavinin baskın olduğu yerler
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        k = (1.0 - (1.0 - doy) * w)[..., None]
        out = lum[..., None] + (img - lum[..., None]) * k
        out[..., 1] += ton * w * (out[..., 2] - out[..., 1])                 # petrole doğru
        out *= (1.0 - koyu * w)[..., None]
        if kaldir > 0:
            golge = (1.0 - np.clip(lum * 3.0, 0, 1)) ** 2
            out += golge[..., None] * np.array([kaldir * 1.15, kaldir * 1.0, kaldir * 0.55], np.float32)
        return np.clip(out, 0, 1).astype(np.float32)

    @lru_cache(maxsize=256)
    def oto_pozlama(self, i: int) -> float:
        """Çok parlak stok çekimleri referanstaki gibi 'tutulmuş' ışığa çeker.

        İki ölçü: karenin ortalama parlaklığı ve yazının oturduğu orta bandın parlaklığı. Beyaz yazı
        parlak bir yüzeyin (güneş diski, çiçek, bulut) üstüne düşüyorsa çekim biraz daha kısılır."""
        c = self.cekimler[i]
        kareler = self.cekim_kareleri(i)
        agirlik = np.array([0.2126, 0.7152, 0.0722], np.float32)
        P = self.k.get("pozlama", {})
        hedef, hedef_bant = P.get("hedef", self.k.get("pozlama_hedef", 0.60)), P.get("bant_hedef", 0.50)
        y_tum, y_bant = [], []
        for p in (0.15, 0.5, 0.85):
            ki = min(len(kareler) - 1, int(round(p * (c["t1"] - c["t0"]) * self.fps)))
            lum = (self._donustur(c, kareler[ki], p)[::2, ::2].astype(np.float32) @ agirlik) / 255.0
            h, w = lum.shape
            y_tum.append(float(lum.mean()))
            y_bant.append(float(lum[int(h * 0.43):int(h * 0.57), int(w * 0.30):int(w * 0.70)].mean()))
        # tüm kare ortalaması yalnızca çok parlak (yüksek anahtarlı) çekimleri tutar; asıl ölçü yazı bandıdır
        poz = min(1.0, max(P.get("alt", 0.75), hedef / max(float(np.mean(y_tum)), 1e-3)))
        if self.mottolar and self.mottolar[0]["t0"] - 1e-6 <= c["t0"] < self.mottolar[-1]["t1"]:
            poz = min(poz, max(P.get("bant_alt", 0.66), hedef_bant / max(max(y_bant), 1e-3)))
        return float(poz)

    def cekim_bul(self, t: float) -> int | None:
        for i, c in enumerate(self.cekimler):
            if c["t0"] - 1e-6 <= t < c["t1"] - 1e-6:
                return i
        if self.cekimler and t >= self.cekimler[-1]["t1"] - 1e-6:
            return len(self.cekimler) - 1
        return None

    def montaj_karesi(self, t: float) -> np.ndarray:
        i = self.cekim_bul(t)
        if i is None:
            return np.zeros((self.H, self.W, 3), np.float32)
        c = self.cekimler[i]
        img = self.cekim_karesi(i, t)
        j = int(round((t - c["t0"]) * self.fps))
        if i > 0 and j < len(KESME_ERIME) and c.get("yumusak", True):
            w = KESME_ERIME[j]
            img = self.cekim_karesi(i - 1, t) * w + img * (1 - w)
        return img

    # ------------------------------------------------------------------ mottolar
    def motto_bindir(self, kare: np.ndarray, t: float, carpan: float = 1.0) -> np.ndarray:
        a = self.ya
        olcek = self.H / 1080.0
        renk = np.asarray(a.get("renk", [1.0, 1.0, 1.0]), np.float32)
        for m in self.mottolar:
            if not (m["t0"] - 1e-6 <= t < m["t1"] - 1e-6):
                continue
            j = int(round((t - m["t0"]) * self.fps))
            kalan = int(round((m["t1"] - t) * self.fps))          # 1 = son kare
            giris = m.get("giris", YAZI_GIRIS)
            op = giris[j] if j < len(giris) else 1.0
            if kalan <= 1:
                op *= 0.94
            op *= carpan
            if op <= 0.003 and not m.get("satir_zamanlari"):
                continue
            p = (t - m["t0"]) / max(1e-6, m["t1"] - m["t0"])
            ar0, ar1 = a.get("harf_araligi_em", [0.03, 0.065])
            kat = yazi.yazi_katmani(m["satirlar"], self.font, a["punto_1080"] * olcek * m.get("olcek", 1.0), (self.W, self.H),
                                    merkez=tuple(m.get("merkez", a.get("merkez", [0.5, 0.5]))),
                                    harf_araligi_em=ar0 + (ar1 - ar0) * p,
                                    satir_araligi=a.get("satir_araligi", 1.36), agirlik=a.get("agirlik"), tam_genislik=True)
            alfa = kat.alfa
            if m.get("satir_zamanlari"):
                # satırlar sırayla belirir (soru-cevap, ek düşünce): her satırın kendi giriş zarfı var
                alfa = np.zeros_like(kat.alfa)
                for st, sz in zip(kat.satirlar, m["satir_zamanlari"]):
                    js = int(round((t - sz) * self.fps))
                    if js < 0:
                        continue
                    ao = giris[js] if js < len(giris) else 1.0
                    ust = int(max(0, st.y_taban - kat.punto * 1.05))
                    alt = int(min(alfa.shape[0], st.y_taban + kat.punto * 0.45))
                    alfa[ust:alt] = kat.alfa[ust:alt] * ao
                op = (0.94 if kalan <= 1 else 1.0) * carpan
            gs = a.get("golge_sigma_1080", 22) * olcek
            pay = int(gs * 3) + 2
            y0 = kat.y - pay
            h = alfa.shape[0] + 2 * pay
            serit = np.zeros((h, self.W), np.float32)
            serit[pay:pay + alfa.shape[0]] = alfa
            ys0, ys1 = max(0, y0), min(self.H, y0 + h)
            serit = serit[ys0 - y0:ys1 - y0]
            bolge = kare[ys0:ys1]
            hale = np.clip(yazi.bulanik(serit, gs) * a.get("golge_kazanc", 2.6), 0, 1)
            # yazının arkasındaki görüntü ne kadar parlaksa hale o kadar koyulaşır (beyaz üstünde beyaz kalmasın)
            lum = bolge @ np.array([0.2126, 0.7152, 0.0722], np.float32)
            arka = float((lum * hale).sum() / (hale.sum() + 1e-6))
            guc = a.get("golge", 0.14) + a.get("golge_parlak", 0.40) * yumusat((arka - 0.30) / 0.40)
            bolge = bolge * (1.0 - (hale * (guc * op))[..., None])
            al = (yazi.bulanik(serit, a.get("yumusaklik_1080", 0.75) * olcek) * (a.get("opaklik", 1.0) * op))[..., None]
            kare[ys0:ys1] = bolge * (1.0 - al) + renk * al
        return kare

    # ------------------------------------------------------------------ kart ve logo
    def kart_hazirla(self):
        if self._kart_hazir:
            return
        K, L = self.kart, self.logo
        W, H = self.W, self.H
        olcek = H / 1080.0
        self.krem = np.asarray(K.get("renk", [0.895, 0.870, 0.812]), np.float32)
        self.murekkep = np.asarray(K.get("yazi_rengi", [0.035, 0.04, 0.40]), np.float32)
        kat = yazi.yazi_katmani(K["satirlar"], self.font, K["punto_1080"] * olcek, (W, H),
                                merkez=tuple(K.get("merkez", [0.5, 0.485])),
                                harf_araligi_em=K.get("harf_araligi_em", 0.02),
                                satir_araligi=K.get("satir_araligi", 1.42), agirlik=K.get("agirlik"))
        self.kart_kelime = []
        for si, s in enumerate(kat.satirlar):
            for ki in range(len(s.kelimeler)):
                self.kart_kelime.append(yazi.yerlestir(H, W, kat, kat.alfa * kat.kelime_maskesi(si, ki)))
        # ---- logo katmanları (1254'lük kaynak tuvalinden hedef boyuta)
        vd = self._yol(L["klasor"])
        yer = json.load(open(os.path.join(vd, "layout.json"), encoding="utf-8"))
        kaynak = yer["canvas"]["w"]
        hedef = int(round(L.get("yukseklik", 0.64) * H))
        s = hedef / kaynak
        self.logo_boy = hedef
        self.logo_x = int(round(W * L.get("merkez", [0.5, 0.5])[0] - hedef / 2))
        self.logo_y = int(round(H * L.get("merkez", [0.5, 0.5])[1] - hedef / 2))

        def tuvale(dosya: str, x: float, y: float) -> np.ndarray:
            a = _alfa_oku(os.path.join(vd, dosya))
            tam = np.zeros((kaynak, kaynak), np.float32)
            tam[int(y):int(y) + a.shape[0], int(x):int(x) + a.shape[1]] = a
            return cv2.resize(tam, (hedef, hedef), interpolation=cv2.INTER_AREA)

        mk = yer["mark"]
        self.l_halka = tuvale("mark_ring.png", mk["x"], mk["y"])
        self.l_altigen = tuvale("mark_hexagon.png", mk["x"], mk["y"])
        self.l_yaylar = [(tuvale(f"mark_arc_{n}.png", mk["x"], mk["y"]), yer["mark"]["arcs"]["items"][n - 1]) for n in range(1, 7)]
        self.l_isaret = tuvale("mark.png", mk["x"], mk["y"])
        self.l_harfler = [tuvale(f"letter_{h}.png", yer["letters"][h]["x"], yer["letters"][h]["y"]) for h in "KENZ"]
        cx, cy = mk["centre"][0] * s, mk["centre"][1] * s
        yy, xx = np.mgrid[0:hedef, 0:hedef].astype(np.float32)
        self.l_aci = (np.degrees(np.arctan2(xx - cx, -(yy - cy)))) % 360.0     # 0 = saat 12, saat yönünde artar
        self._kart_hazir = True

    def kart_alfa(self, t: float) -> float:
        K = self.kart
        return min(1.0, max(0.0, (t - K["t0"] + 1.0 / self.fps) / max(1e-6, K["erime"]))) if t >= K["t0"] - 1e-6 else 0.0

    def _kaynat(self, maske: np.ndarray, f: int) -> np.ndarray:
        """Kart yazısının kenarları 3 karede bir hafifçe yeniden çizilir (baskı/el işi hissi)."""
        K = self.kart
        guc = K.get("kaynama", 0.10)
        if guc <= 0:
            return maske
        d = f // 3
        if d not in self._kaynama:
            rng = np.random.default_rng(self.tohum * 7919 + d)
            k = self.H / 720.0
            n = rng.standard_normal((self.H, self.W)).astype(np.float32)
            n = cv2.GaussianBlur(n, (0, 0), 1.1 * k)
            n /= (n.std() + 1e-6)
            self._kaynama = {d: n}
        n = self._kaynama[d]
        b = yazi.bulanik(maske, 0.55 * self.H / 720.0)
        return np.clip((b - 0.5 + guc * n * (b > 0.02)) * 2.4 + 0.5, 0, 1)

    def kart_karesi(self, t: float, f: int) -> np.ndarray:
        self.kart_hazirla()
        K, L = self.kart, self.logo
        kare = np.empty((self.H, self.W, 3), np.float32)
        kare[:] = self.krem
        if t < K["yazi_cikis"] - 1e-6:
            maske = np.zeros((self.H, self.W), np.float32)
            gir = K.get("kelime_giris_kare", 1)
            for km, tk in zip(self.kart_kelime, K["kelime_zamanlari"]):
                a = min(1.0, (int(round((t - tk) * self.fps)) + 1) / gir) if t >= tk - 1e-6 else 0.0
                if a > 0:
                    maske += km * a
            maske = self._kaynat(np.clip(maske, 0, 1), f) * K.get("opaklik", 0.96)
            a = yazi.bulanik(maske, K.get("yumusaklik_1080", 0.9) * self.H / 1080.0)[..., None]
            kare = kare * (1 - a) + self.murekkep * a
        if t >= L["t0"] - 1e-6:
            alfa = self.logo_maskesi(t)
            x0, y0, n = self.logo_x, self.logo_y, self.logo_boy
            sx0, sy0 = max(0, -x0), max(0, -y0)
            dx0, dy0 = max(0, x0), max(0, y0)
            ww, hh = min(n - sx0, self.W - dx0), min(n - sy0, self.H - dy0)
            a = yazi.bulanik(alfa[sy0:sy0 + hh, sx0:sx0 + ww], L.get("yumusaklik_1080", 0.8) * self.H / 1080.0)[..., None] * L.get("opaklik", 0.96)
            bolge = kare[dy0:dy0 + hh, dx0:dx0 + ww]
            kare[dy0:dy0 + hh, dx0:dx0 + ww] = bolge * (1 - a) + self.murekkep * a
        return kare

    def _supur(self, bas: float, bitis: float, p: float, yumusak: float = 5.0) -> np.ndarray:
        """Saat yönünde açısal süpürme maskesi: bas dereceden bitis dereceye, p ilerleme (0-1)."""
        fark = (self.l_aci - bas) % 360.0
        uc = (bitis - bas) * p
        return np.clip((uc - fark) / yumusak + 1.0, 0, 1) * (fark <= (bitis - bas) + yumusak)

    def logo_maskesi(self, t: float) -> np.ndarray:
        """İşaret çizilerek kurulur (halka -> altı yay sırayla -> altıgen), sonra K E N Z harfleri notalarla gelir."""
        L = self.logo
        D = L.get("isaret_sure", 1.0)
        p = (t - L["t0"]) / D
        out = np.zeros((self.logo_boy, self.logo_boy), np.float32)
        if p >= 1.0:
            out = np.maximum(out, self.l_isaret)
        elif p > 0:
            # halka: saat 12'den saat yönünde
            out = np.maximum(out, self.l_halka * self._supur(0.0, 360.0, yavasla(p / 0.42, 2.0), 8.0))
            # yaylar: her biri halkaya teğet olduğu yerden dışa doğru, 60'ar derece arayla ve sırayla
            for n, (alfa, bilgi) in enumerate(self.l_yaylar):
                q = (p - 0.14 - n * 0.065) / 0.40
                if q > 0:
                    bas = bilgi["tangent_to_ring_clock_deg"] - 4.0
                    bit = bilgi["hexagon_end_clock_deg"] + 6.0
                    if bit <= bas:            # saat 12'yi aşan yaylar (5. ve 6.)
                        bit += 360.0
                    out = np.maximum(out, alfa * self._supur(bas, bit, yavasla(q, 2.2), 6.0))
            # altıgen: tepe köşeden iki yana doğru simetrik
            q = (p - 0.46) / 0.50
            if q > 0:
                qe = yavasla(q, 2.0)
                uzak = np.minimum(self.l_aci, 360.0 - self.l_aci)        # tepeden açısal uzaklık 0..180
                out = np.maximum(out, self.l_altigen * np.clip((qe * 186.0 - uzak) / 6.0, 0, 1))
        gir = L.get("harf_giris_kare", 2)
        for alfa, th in zip(self.l_harfler, L["harf_zamanlari"]):
            if t >= th - 1e-6:
                a = min(1.0, (int(round((t - th) * self.fps)) + 1) / gir)
                out = np.maximum(out, alfa * a)
        return np.clip(out, 0, 1)

    # ------------------------------------------------------------------ kare
    def kare(self, f: int) -> np.ndarray:
        t = f / self.fps
        ka = self.kart_alfa(t)
        if ka >= 0.999:
            img = gorunum.texture(self.kart_karesi(t, f), f, seed=self.tohum, on_card=True)
        else:
            img = self.montaj_karesi(t)
            img = self.motto_bindir(img, t, carpan=1.0 - ka)
            if ka > 0.001:
                a = gorunum.texture(img, f, seed=self.tohum, on_card=False)
                b = gorunum.texture(self.kart_karesi(t, f), f, seed=self.tohum, on_card=True)
                img = a * (1 - ka) + b * ka
            else:
                img = gorunum.texture(img, f, seed=self.tohum, on_card=False)
        ac = self.k.get("acilis", {})
        if ac and t < ac.get("t1", 0):
            img = img * yumusat((t - ac.get("t0", 0)) / max(1e-6, ac["t1"] - ac.get("t0", 0)))
        kp = self.k.get("kapanis", {})
        if kp and t > kp["t0"]:
            # son kare tam siyah olsun: kararma bir kare önce biter
            img = img * (1 - yumusat((t - kp["t0"]) / max(1e-6, kp["t1"] - 1.0 / self.fps - kp["t0"])))
        return np.clip(img, 0, 1)


# ---------------------------------------------------------------------- render

def _parca(args):
    kurgu, boyut, a, b, yol = args
    cv2.setNumThreads(1)
    film = Film(kurgu, boyut)
    W, H = film.W, film.H
    # Renk: kareler YCbCr'ye BT.601 katsayılarıyla çevrilir (ffmpeg'in rgb24 girdisi için varsayılanı) ve akış "bt709"
    # diye etiketlenir; oynatıcılar etikete göre çözer. Onaylanan taslaklar hep böyle üretildi, görüntü oradaki gibi kalır.
    # Oynatıcının göstereceği renk için bkz. ekran_rengi(); tek kare çıktısı (--kare) onu uygular.
    tavan = 45 if W * H > 1280 * 720 else 20                # Mbit/sn; H.264 düzeyi buna göre kendiliğinden seçilir (1080p: 4.1)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(film.fps), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-maxrate", f"{tavan}M", "-bufsize", f"{tavan * 4 // 3}M",
           "-pix_fmt", "yuv420p", "-g", "48",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
           "-x264-params", "keyint=48:min-keyint=1:scenecut=40", yol]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write((film.kare(f) * 255.0 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    return yol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kurgu")
    ap.add_argument("cikti")
    ap.add_argument("--boyut", default=None)
    ap.add_argument("--is", dest="isci", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--aralik", default=None, help="saniye cinsinden bas:son (deneme için)")
    ap.add_argument("--kare", type=float, default=None, help="tek kareyi PNG olarak yaz (saniye)")
    ap.add_argument("--muzik", default=None, help="kurgudaki müzik dosyasının yerine kullanılacak dosya")
    a = ap.parse_args()
    boyut = tuple(int(x) for x in a.boyut.split("x")) if a.boyut else None
    film = Film(a.kurgu, boyut)
    if a.kare is not None:
        kare = ekran_rengi(film.kare(int(round(a.kare * film.fps))))          # filmde görüleceği renklerle
        cv2.imwrite(a.cikti, (kare[..., ::-1] * 255 + 0.5).astype(np.uint8))
        return
    f0, f1 = 0, film.n
    if a.aralik:
        s0, s1 = a.aralik.split(":")
        f0, f1 = int(round(float(s0) * film.fps)), min(film.n, int(round(float(s1) * film.fps)))
    isci = max(1, a.isci)
    adim = math.ceil((f1 - f0) / isci)
    govde = os.path.splitext(a.cikti)[0]
    isler = [(a.kurgu, boyut, f0 + i * adim, min(f1, f0 + (i + 1) * adim), f"{govde}.parca{i}.mp4") for i in range(isci)
             if f0 + i * adim < f1]
    with ProcessPoolExecutor(max_workers=isci) as ex:
        parcalar = list(ex.map(_parca, isler))
    liste = govde + ".liste.txt"
    with open(liste, "w") as fh:
        for p in parcalar:
            fh.write(f"file '{os.path.abspath(p)}'\n")
    sessiz = govde + ".sessiz.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", sessiz], check=True)
    M = film.k.get("muzik")
    if M and not a.aralik:
        muzik = a.muzik or film._yol(M["dosya"])
        sure = film.sure
        af = [f"atrim=start={M.get('bas', 0.0)}", "asetpts=PTS-STARTPTS"]
        if M.get("gecikme", 0) > 0:
            af.append(f"adelay={int(M['gecikme'] * 1000)}:all=1")
        if M.get("acilis", 0) > 0:
            af.append(f"afade=t=in:st={M.get('gecikme', 0)}:d={M['acilis']}")
        if M.get("kapanis", 0) > 0:
            af.append(f"afade=t=out:st={sure - M['kapanis']}:d={M['kapanis']}")
        if M.get("lufs") is not None:
            af.append(f"loudnorm=I={M['lufs']}:TP=-1.5:LRA=14")
        af.append("apad")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sessiz, "-i", muzik, "-filter_complex",
                        f"[1:a]{','.join(af)}[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                        "-ar", "48000", "-t", f"{sure:.3f}", "-movflags", "+faststart", a.cikti], check=True)
        os.remove(sessiz)
    else:
        os.replace(sessiz, a.cikti)
    for p in parcalar:
        os.remove(p)
    os.remove(liste)
    print("yazıldı:", a.cikti)


if __name__ == "__main__":
    main()
