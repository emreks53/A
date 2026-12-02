#!/usr/bin/env python3
"""Kenz tanıtım filmi – kare kare render.

Kullanım:
  python3 render.py kurgu.json cikti.mp4 [--boyut 1280x720] [--is 4] [--aralik 0:10] [--kare 123 kare.png]

Her kare şu sırayla kurulur:
  stok klip karesi -> itme (zoom) -> renk/ton (gorunum.grade) -> motto yazısı -> krem kart / logo
  -> film dokusu (gorunum.texture: gren, titreme, kapı oynaması) -> kararma
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import cv2
import numpy as np

import yazi

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)

try:
    import gorunum
except Exception as e:  # görünüm modülü yoksa nötr geç
    print("UYARI: gorunum modülü yüklenemedi, nötr görünüm kullanılıyor:", e, file=sys.stderr)

    class gorunum:  # type: ignore
        @staticmethod
        def grade(img, shot_seed=0, strength=1.0):
            return img

        @staticmethod
        def texture(img, frame_index, seed=0, strength=1.0, on_card=False):
            return img


def yumusat(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def yavasla(x: float, us: float = 3.0) -> float:
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** us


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
        self.yazi_ayar = self.k["yazi"]
        self.font = self._yol(self.yazi_ayar["font"])
        self.tohum = self.k.get("tohum", 7)
        self._motto_kat: dict[int, dict] = {}
        self._kart_hazir = False

    # ------------------------------------------------------------------ yollar
    def _yol(self, p: str) -> str:
        if os.path.isabs(p):
            return p
        for kok in (self.kok, self.calisma):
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
    @lru_cache(maxsize=6)
    def cekim_kareleri(self, i: int) -> list[np.ndarray]:
        c = self.cekimler[i]
        sure = (c["t1"] - c["t0"]) * c.get("hiz", 1.0) + 3.0 / self.fps
        yol = self.klip_yolu(c["klip"])
        vf = []
        if c.get("hiz", 1.0) != 1.0:
            vf.append(f"setpts=PTS/{c['hiz']}")
        vf.append(f"fps={self.fps}")
        # kaynak çözünürlüğü: çıktıdan büyükse küçült (hız), küçükse dokunma (tek seferde büyütülecek)
        vf.append(f"scale='min(iw,{int(self.W * 1.3)})':-2:flags=lanczos")
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{c['giris']:.3f}", "-i", yol, "-t", f"{sure:.3f}", "-an",
               "-vf", ",".join(vf), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                             "-of", "csv=p=0", yol], capture_output=True, text=True).stdout.strip().split(",")
        sw, sh = int(pr[0]), int(pr[1])
        if sw > int(self.W * 1.3):
            sh = int(round(sh * (self.W * 1.3) / sw / 2)) * 2
            sw = int(self.W * 1.3)
        ham = subprocess.run(cmd, capture_output=True).stdout
        boy = sw * sh * 3
        adet = len(ham) // boy
        if adet == 0:
            raise RuntimeError(f"klip çözülemedi: {yol} giris={c['giris']}")
        return [np.frombuffer(ham, np.uint8, boy, i * boy).reshape(sh, sw, 3) for i in range(adet)]

    def cekim_karesi(self, i: int, t: float) -> np.ndarray:
        """i. çekimin t anındaki (film zamanı) karesi: itme + renk uygulanmış, float32."""
        c = self.cekimler[i]
        kareler = self.cekim_kareleri(i)
        yerel = max(0.0, t - c["t0"])
        ki = min(len(kareler) - 1, int(round(yerel * self.fps)))
        src = kareler[ki]
        if c.get("ayna"):
            src = src[:, ::-1]
        sh, sw = src.shape[:2]
        p = yerel / max(1e-6, c["t1"] - c["t0"])
        z0, z1 = c.get("zoom", [1.0, 1.08])
        z = z0 + (z1 - z0) * p
        taban = max(self.W / sw, self.H / sh)
        s = taban * z
        cx = c.get("cx", 0.5) * sw + c.get("kay_x", 0.0) * sw * p
        cy = c.get("cy", 0.5) * sh + c.get("kay_y", 0.0) * sh * p
        # görüş alanı kaynak dışına taşmasın
        yar_w, yar_h = self.W / (2 * s), self.H / (2 * s)
        cx = min(max(cx, yar_w), sw - yar_w)
        cy = min(max(cy, yar_h), sh - yar_h)
        aci = c.get("don", 0.0) * p  # derece
        M = cv2.getRotationMatrix2D((cx, cy), aci, s)
        M[0, 2] += self.W / 2 - cx
        M[1, 2] += self.H / 2 - cy
        out = cv2.warpAffine(np.ascontiguousarray(src), M, (self.W, self.H), flags=cv2.INTER_CUBIC,
                             borderMode=cv2.BORDER_REFLECT_101)
        img = out.astype(np.float32) / 255.0
        img = gorunum.grade(img, shot_seed=c.get("tohum", i), strength=c.get("guc", 1.0))
        if "pozlama" in c:
            img = img * c["pozlama"]
        return img

    def cekim_bul(self, t: float) -> int | None:
        for i, c in enumerate(self.cekimler):
            if c["t0"] <= t < c["t1"]:
                return i
        if self.cekimler and t >= self.cekimler[-1]["t1"]:
            return len(self.cekimler) - 1
        return None

    # ------------------------------------------------------------------ mottolar
    def motto_katmani(self, i: int) -> dict:
        if i not in self._motto_kat:
            m = self.mottolar[i]
            a = self.yazi_ayar
            olcek = self.H / 1080.0
            kat = yazi.yazi_katmani(m["satirlar"], self.font, a["punto_1080"] * olcek * m.get("olcek", 1.0), (self.W, self.H),
                                    merkez=tuple(m.get("merkez", a.get("merkez", [0.5, 0.5]))),
                                    harf_araligi_em=a.get("harf_araligi_em", 0.02),
                                    satir_araligi=a.get("satir_araligi", 1.34), agirlik=a.get("agirlik"))
            tam = yazi.yerlestir(self.H, self.W, kat)
            self._motto_kat[i] = {
                "yazi": yazi.bulanik(tam, a.get("yumusaklik_1080", 0.8) * olcek),
                "golge": np.clip(yazi.bulanik(tam, a.get("golge_sigma_1080", 16) * olcek) * a.get("golge_kazanc", 2.4), 0, 1),
                "isilti": yazi.bulanik(tam, a.get("isilti_sigma_1080", 5) * olcek),
            }
            if len(self._motto_kat) > 3:
                self._motto_kat.pop(next(iter(self._motto_kat)))
        return self._motto_kat[i]

    def motto_bindir(self, kare: np.ndarray, t: float, carpan: float = 1.0) -> np.ndarray:
        a = self.yazi_ayar
        gir, cik = a.get("giris_kare", 3) / self.fps, a.get("cikis_kare", 2) / self.fps
        renk = np.asarray(a.get("renk", [0.985, 0.965, 0.925]), np.float32)
        for i, m in enumerate(self.mottolar):
            if not (m["t0"] <= t < m["t1"]):
                continue
            op = min(1.0, (t - m["t0"] + 1.0 / self.fps) / gir) * min(1.0, (m["t1"] - t) / cik) * carpan
            op = yumusat(op)
            if op <= 0.003:
                continue
            kat = self.motto_katmani(i)
            g = kat["golge"] * (a.get("golge", 0.32) * op)
            kare = kare * (1.0 - g[..., None])
            kare = kare + (kat["isilti"] * (a.get("isilti", 0.06) * op))[..., None] * renk
            al = (kat["yazi"] * (a.get("opaklik", 0.96) * op))[..., None]
            kare = kare * (1.0 - al) + renk * al
        return kare

    # ------------------------------------------------------------------ kart ve logo
    def kart_hazirla(self):
        if self._kart_hazir:
            return
        K, L = self.kart, self.logo
        W, H = self.W, self.H
        olcek = H / 1080.0
        self.kagit = kagit(W, H, K.get("renk", [0.925, 0.905, 0.845]), self.tohum, K.get("leke", 1.0), K.get("vinyet", 1.0))
        self.lacivert = np.asarray(K.get("yazi_rengi", [0.035, 0.035, 0.42]), np.float32)
        kat = yazi.yazi_katmani(K["satirlar"], self.font, K["punto_1080"] * olcek, (W, H),
                                merkez=tuple(K.get("merkez", [0.5, 0.5])),
                                harf_araligi_em=K.get("harf_araligi_em", 0.012),
                                satir_araligi=K.get("satir_araligi", 1.36), agirlik=K.get("agirlik"))
        self.kart_kat = kat
        self.kart_tam = yazi.yerlestir(H, W, kat)
        # kelime maskeleri (satır, kelime) sırasıyla
        self.kart_kelime = []
        for si, s in enumerate(kat.satirlar):
            for ki in range(len(s.kelimeler)):
                self.kart_kelime.append(yazi.yerlestir(H, W, kat, kat.alfa * kat.kelime_maskesi(si, ki)))
        # logo
        from PIL import Image
        yer = json.load(open(self._yol(L["yerlesim"]), encoding="utf-8"))
        tam = np.asarray(Image.open(self._yol(L["dosya"])).convert("RGBA"), np.float32)[..., 3] / 255.0
        kaynak = tam.shape[0]
        hedef = int(round(L.get("yukseklik", 0.60) * H))
        s = hedef / kaynak
        kucuk = cv2.resize(tam, (hedef, hedef), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        self.logo_s = s
        self.logo_x = int(round(W * L.get("merkez", [0.5, 0.5])[0] - hedef / 2))
        self.logo_y = int(round(H * L.get("merkez", [0.5, 0.5])[1] - hedef / 2))
        self.logo_alfa = kucuk

        def kutu(b):
            return [int(math.floor(b["x"] * s)) - 2, int(math.floor(b["y"] * s)) - 2,
                    int(math.ceil((b["x"] + b["w"]) * s)) + 2, int(math.ceil((b["y"] + b["h"]) * s)) + 2]

        self.logo_isaret = kutu(yer["mark"])
        self.logo_harfler = [kutu(yer["letters"][h]) for h in "KENZ"]
        mc = yer.get("mark_center") or {"x": yer["mark"]["x"] + yer["mark"]["w"] / 2, "y": yer["mark"]["y"] + yer["mark"]["h"] / 2}
        self.logo_merkez = (mc["x"] * s, mc["y"] * s)
        yy, xx = np.mgrid[0:hedef, 0:hedef].astype(np.float32)
        dx, dy = xx - self.logo_merkez[0], yy - self.logo_merkez[1]
        self.logo_aci = (np.arctan2(dx, -dy) / (2 * np.pi)) % 1.0  # 0 = tepe, saat yönünde artar
        self.logo_yaricap = np.sqrt(dx * dx + dy * dy)
        self.logo_ic_r = (yer.get("inner_circle_radius") or yer["mark"]["w"] * 0.33) * s
        self.logo_dis_r = (yer.get("hex_radius") or yer["mark"]["w"] * 0.58) * s
        self._kart_hazir = True

    def kart_alfa(self, t: float) -> float:
        K = self.kart
        return yumusat((t - K["t0"]) / max(1e-6, K["erime"]))

    def kart_karesi(self, t: float) -> np.ndarray:
        self.kart_hazirla()
        K, L = self.kart, self.logo
        kare = self.kagit.copy()
        # --- kart yazısı
        cik = 1.0 - yumusat((t - K["yazi_cikis"]) / K.get("yazi_cikis_sure", 0.45))
        if cik > 0.003:
            maske = np.zeros((self.H, self.W), np.float32)
            for km, tk in zip(self.kart_kelime, K["kelime_zamanlari"]):
                a = yumusat((t - tk) / K.get("kelime_giris", 0.16))
                if a > 0.003:
                    maske += km * a
            kare = yazi.koyu_yazi_bindir(kare, np.clip(maske, 0, 1) * cik * K.get("opaklik", 0.94), self.lacivert,
                                         K.get("yumusaklik_1080", 0.7) * self.H / 1080.0)
        # --- logo
        if t >= L["t0"] - 1e-6:
            alfa = self.logo_maskesi(t)
            x0, y0 = self.logo_x, self.logo_y
            h, w = alfa.shape
            sx0, sy0 = max(0, -x0), max(0, -y0)
            dx0, dy0 = max(0, x0), max(0, y0)
            ww, hh = min(w - sx0, self.W - dx0), min(h - sy0, self.H - dy0)
            a = yazi.bulanik(alfa[sy0:sy0 + hh, sx0:sx0 + ww], L.get("yumusaklik_1080", 0.6) * self.H / 1080.0)[..., None] * L.get("opaklik", 0.95)
            bolge = kare[dy0:dy0 + hh, dx0:dx0 + ww]
            kare[dy0:dy0 + hh, dx0:dx0 + ww] = bolge * (1 - a) + self.lacivert * a
        return kare

    def logo_maskesi(self, t: float) -> np.ndarray:
        """Logonun t anındaki alfası: işaret (iris gibi açılır, dönerek oturur) + harfler tek tek."""
        L = self.logo
        out = np.zeros_like(self.logo_alfa)
        # işaret
        x0, y0, x1, y1 = self.logo_isaret
        p = (t - L["t0"]) / L.get("isaret_sure", 1.4)
        if p > 0:
            pe = yavasla(p, 3.2)
            isaret = np.zeros_like(self.logo_alfa)
            isaret[y0:y1, x0:x1] = self.logo_alfa[y0:y1, x0:x1]
            aci = (1 - pe) * L.get("donus", -120.0)
            if abs(aci) > 0.02:
                M = cv2.getRotationMatrix2D(self.logo_merkez, aci, 1.0)
                isaret = cv2.warpAffine(isaret, M, isaret.shape[::-1], flags=cv2.INTER_LINEAR)
            # içten dışa açılma: iç çemberden başlayıp altıgene doğru büyüyen yarıçap + açısal süpürme
            r_p = yavasla(p / 0.75, 2.2)
            yumusak_r = self.logo_dis_r * 0.16
            r_sinir = self.logo_ic_r * 0.55 + (self.logo_dis_r * 1.25 - self.logo_ic_r * 0.55) * r_p
            m_r = np.clip((r_sinir - self.logo_yaricap) / yumusak_r + 0.5, 0, 1)
            a_p = yavasla(p / 0.6, 2.0)
            m_a = np.clip((a_p * 1.12 - self.logo_aci) / 0.12, 0, 1)
            # iç çember açısal süpürmeyle çizilir, yaylar ve altıgen yarıçapla açılır
            ic = np.clip((self.logo_ic_r * 1.12 - self.logo_yaricap) / (self.logo_ic_r * 0.08), 0, 1)
            m = m_r * (ic * m_a + (1 - ic))
            out += isaret * m * yumusat(p / 0.25)
        # harfler
        for (hx0, hy0, hx1, hy1), th in zip(self.logo_harfler, L["harf_zamanlari"]):
            q = (t - th) / L.get("harf_giris", 0.28)
            if q <= 0:
                continue
            qe = yavasla(q, 2.6)
            kay = int(round((1 - qe) * L.get("harf_kayma", 0.012) * self.H))
            parca = self.logo_alfa[hy0:hy1, hx0:hx1] * yumusat(q)
            ys0 = hy0 + kay
            hh = min(parca.shape[0], out.shape[0] - ys0)
            if hh > 0:
                out[ys0:ys0 + hh, hx0:hx1] = np.maximum(out[ys0:ys0 + hh, hx0:hx1], parca[:hh])
        return np.clip(out, 0, 1)

    # ------------------------------------------------------------------ kare
    def kare(self, f: int) -> np.ndarray:
        t = f / self.fps
        K = self.kart
        ka = self.kart_alfa(t)
        on_kart = ka >= 0.999
        if on_kart:
            img = self.kart_karesi(t)
        else:
            i = self.cekim_bul(t)
            if i is None:
                img = np.zeros((self.H, self.W, 3), np.float32)
            else:
                img = self.cekim_karesi(i, min(t, self.cekimler[i]["t1"] - 1e-4))
                # çekimler arası erime (isteğe bağlı)
                c = self.cekimler[i]
                er = c.get("erime", 0.0)
                if er > 0 and i > 0 and t - c["t0"] < er:
                    onceki = self.cekim_karesi(i - 1, t)
                    w = yumusat((t - c["t0"]) / er)
                    img = onceki * (1 - w) + img * w
            img = self.motto_bindir(img, t, carpan=1.0 - ka)
            if ka > 0.001:
                img = img * (1 - ka) + self.kart_karesi(t) * ka
        tohum = self.tohum
        if on_kart:
            img = gorunum.texture(img, f, seed=tohum, on_card=True)
        elif ka > 0.001:
            a = gorunum.texture(img, f, seed=tohum, on_card=False)
            b = gorunum.texture(img, f, seed=tohum, on_card=True)
            img = a * (1 - ka) + b * ka
        else:
            img = gorunum.texture(img, f, seed=tohum, on_card=False)
        # açılış / kapanış kararması
        ac = self.k.get("acilis", {})
        if ac and t < ac.get("t1", 0):
            img = img * yumusat((t - ac.get("t0", 0)) / max(1e-6, ac["t1"] - ac.get("t0", 0)))
        kp = self.k.get("kapanis", {})
        if kp and t > kp["t0"]:
            img = img * (1 - yumusat((t - kp["t0"]) / max(1e-6, kp["t1"] - kp["t0"])))
        return np.clip(img, 0, 1)


def kagit(W: int, H: int, renk, tohum: int = 7, leke: float = 1.0, vinyet: float = 1.0) -> np.ndarray:
    """Krem kâğıt dokusu: yumuşak lekeler, ince lif, köşelerde hafif kararma."""
    rng = np.random.default_rng(tohum * 101 + 5)

    def gurultu(olcek: int) -> np.ndarray:
        n = rng.standard_normal((H // olcek + 3, W // olcek + 3)).astype(np.float32)
        return cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)

    k = H / 720.0
    lekeler = 0.55 * gurultu(int(170 * k)) + 0.30 * gurultu(int(70 * k)) + 0.15 * gurultu(int(26 * k))
    lif = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=5.0 * k, sigmaY=0.7 * k)
    lif += cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=0.8 * k, sigmaY=4.0 * k) * 0.6
    ince = rng.standard_normal((H, W)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    vin = 1.0 - 0.055 * vinyet * np.clip(r2, 0, 2) ** 1.25
    lum = (1.0 + 0.016 * leke * lekeler + 0.010 * lif + 0.004 * ince) * vin
    img = np.asarray(renk, np.float32)[None, None, :] * lum[..., None]
    # lekelerde çok hafif sıcak/soğuk kayma
    img[..., 2] *= 1.0 - 0.006 * leke * lekeler
    return np.clip(img, 0, 1).astype(np.float32)


# ---------------------------------------------------------------------- render

def _parca(args):
    kurgu, boyut, a, b, yol = args
    film = Film(kurgu, boyut)
    W, H = film.W, film.H
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(film.fps), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "13", "-pix_fmt", "yuv420p", "-g", "48",
           "-x264-params", "keyint=48:min-keyint=1:scenecut=40", "-movflags", "+faststart", yol]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(a, b):
        kare = film.kare(f)
        p.stdin.write((kare * 255.0 + 0.5).astype(np.uint8).tobytes())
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
    ap.add_argument("--sessiz", action="store_true")
    a = ap.parse_args()
    boyut = tuple(int(x) for x in a.boyut.split("x")) if a.boyut else None
    film = Film(a.kurgu, boyut)
    if a.kare is not None:
        kare = film.kare(int(round(a.kare * film.fps)))
        cv2.imwrite(a.cikti, (kare[..., ::-1] * 255 + 0.5).astype(np.uint8))
        return
    f0, f1 = 0, film.n
    if a.aralik:
        s0, s1 = a.aralik.split(":")
        f0, f1 = int(round(float(s0) * film.fps)), min(film.n, int(round(float(s1) * film.fps)))
    isci = max(1, a.isci)
    adim = math.ceil((f1 - f0) / isci)
    gecici = os.path.splitext(a.cikti)[0]
    isler = [(a.kurgu, boyut, f0 + i * adim, min(f1, f0 + (i + 1) * adim), f"{gecici}.parca{i}.mp4") for i in range(isci)
             if f0 + i * adim < f1]
    with ProcessPoolExecutor(max_workers=isci) as ex:
        parcalar = list(ex.map(_parca, isler))
    liste = gecici + ".liste.txt"
    with open(liste, "w") as fh:
        for p in parcalar:
            fh.write(f"file '{os.path.abspath(p)}'\n")
    sessiz = gecici + ".sessiz.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", sessiz], check=True)
    M = film.k.get("muzik")
    if M and not a.aralik:
        muzik = film._yol(M["dosya"])
        sure = film.sure
        af = [f"atrim=start={M.get('bas', 0.0)}", "asetpts=PTS-STARTPTS"]
        if M.get("gecikme", 0) > 0:
            af.append(f"adelay={int(M['gecikme'] * 1000)}:all=1")
        if M.get("acilis", 0) > 0:
            af.append(f"afade=t=in:st={M.get('gecikme', 0)}:d={M['acilis']}")
        af.append(f"afade=t=out:st={sure - M.get('kapanis', 1.5)}:d={M.get('kapanis', 1.5)}")
        af.append(f"loudnorm=I={M.get('lufs', -15)}:TP=-1.5:LRA=11")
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
    if not a.sessiz:
        print("yazıldı:", a.cikti)


if __name__ == "__main__":
    main()
