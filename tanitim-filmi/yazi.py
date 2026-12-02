"""Yazı katmanları: mottoları ve kapanış kartı satırlarını alfa maskesi olarak üretir.

Harfler tek tek yerleştirilir (kerning + harf aralığı), 4x üst örnekleme ile çizilir ve
hedef çözünürlüğe indirgenir. Türkçe için "fi" bağlaması kapatılır (i / ı ayrımı korunur).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OZELLIKLER = ["-liga", "-clig", "kern"]
SS = 4  # üst örnekleme katsayısı


@lru_cache(maxsize=32)
def _font(yol: str, boyut_px: int, agirlik: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(yol, boyut_px, layout_engine=ImageFont.Layout.RAQM)
    if agirlik is not None:
        try:
            f.set_variation_by_axes([agirlik])
        except Exception:
            pass
    return f


def _uzunluk(f, s: str) -> float:
    return f.getlength(s, features=OZELLIKLER, language="tr")


@dataclass
class Satir:
    metin: str
    x0: float  # hedef çözünürlükte, katman içi sol kenar
    y_taban: float
    genislik: float
    kelimeler: list[tuple[str, float, float]] = field(default_factory=list)  # (kelime, x_bas, x_son)


@dataclass
class YaziKatmani:
    alfa: np.ndarray  # float32 [0,1], (h, w)
    x: int  # çerçevedeki sol üst köşe
    y: int
    satirlar: list[Satir]
    punto: float

    def kelime_maskesi(self, satir_i: int, kelime_i: int, yumusak: float = 6.0) -> np.ndarray:
        """Tek bir kelimeyi açığa çıkaran sütun maskesi (katmanla aynı boyutta)."""
        h, w = self.alfa.shape
        s = self.satirlar[satir_i]
        _, xb, xs = s.kelimeler[kelime_i]
        xx = np.arange(w, dtype=np.float32)
        m = np.clip((xx - (xb - yumusak)) / yumusak, 0, 1) * np.clip(((xs + yumusak) - xx) / yumusak, 0, 1)
        satir_y = np.zeros(h, dtype=np.float32)
        ust = int(max(0, s.y_taban - self.punto * 1.05))
        alt = int(min(h, s.y_taban + self.punto * 0.45))
        satir_y[ust:alt] = 1.0
        return satir_y[:, None] * m[None, :]


def yazi_katmani(
    satirlar: list[str],
    font_yolu: str,
    punto: float,
    cerceve: tuple[int, int],
    merkez: tuple[float, float] = (0.5, 0.5),
    harf_araligi_em: float = 0.02,
    satir_araligi: float = 1.34,
    agirlik: int | None = None,
    hizala: str = "orta",
    tam_genislik: bool = False,
) -> YaziKatmani:
    """Satırları ortalanmış tek bir alfa katmanı olarak çizer.

    punto: hedef çözünürlükteki font boyutu (px). cerceve: (W, H). merkez: bloğun merkezi (0-1).
    """
    W, H = cerceve
    f = _font(font_yolu, int(round(punto * SS)), agirlik)
    ar = harf_araligi_em * punto * SS
    yukselis, inis = f.getmetrics()

    yerlesim = []  # satır başına [(harf, x)], genişlik
    for metin in satirlar:
        xs, x = [], 0.0
        for i, ch in enumerate(metin):
            xs.append(x)
            ileri = _uzunluk(f, ch)
            if i + 1 < len(metin):
                cift = _uzunluk(f, ch + metin[i + 1])
                kern = cift - ileri - _uzunluk(f, metin[i + 1])
                x += ileri + kern + ar
            else:
                x += ileri
        yerlesim.append((xs, x))

    max_gen = max(g for _, g in yerlesim)
    satir_y = satir_araligi * punto * SS
    pay = int(punto * SS * 0.6)
    kat_w = int(np.ceil(max_gen)) + 2 * pay
    if tam_genislik:
        # katman çerçeve genişliğinde olur; satırlar alt-piksel hassasiyetiyle tam ortalanır
        # (harf aralığı kare kare değişirken yazının titrememesi için)
        kat_w = W * SS
    kat_h = int(np.ceil(satir_y * (len(satirlar) - 1) + yukselis + inis)) + 2 * pay
    img = Image.new("L", (kat_w, kat_h), 0)
    d = ImageDraw.Draw(img)
    bilgi: list[Satir] = []
    for li, (metin, (xs, gen)) in enumerate(zip(satirlar, yerlesim)):
        if tam_genislik:
            sol = (kat_w - gen) / 2 + (merkez[0] - 0.5) * W * SS
        elif hizala == "orta":
            sol = pay + (max_gen - gen) / 2
        else:
            sol = pay
        taban = pay + yukselis + li * satir_y
        for ch, x in zip(metin, xs):
            if ch == " ":
                continue
            d.text((sol + x, taban), ch, font=f, fill=255, anchor="ls", features=OZELLIKLER, language="tr")
        # kelime sınırları
        kelimeler, i = [], 0
        for kelime in metin.split(" "):
            if kelime:
                xb = sol + xs[i]
                son_i = i + len(kelime) - 1
                xs_son = sol + xs[son_i] + _uzunluk(f, metin[son_i])
                kelimeler.append((kelime, xb / SS, xs_son / SS))
            i += len(kelime) + 1
        bilgi.append(Satir(metin, sol / SS, taban / SS, gen / SS, kelimeler))

    kucuk = img.resize((max(1, kat_w // SS), max(1, kat_h // SS)), Image.LANCZOS)
    alfa = np.asarray(kucuk, dtype=np.float32) / 255.0
    h, w = alfa.shape
    # optik merkez: blok, x-yüksekliği bandına göre ortalanır (taban çizgileri esas alınır)
    ilk_taban, son_taban = bilgi[0].y_taban, bilgi[-1].y_taban
    xh = punto * 0.46
    blok_orta_y = (ilk_taban - xh + son_taban) / 2
    x = 0 if tam_genislik else int(round(W * merkez[0] - w / 2))
    y = int(round(H * merkez[1] - blok_orta_y))
    return YaziKatmani(alfa, x, y, bilgi, punto)


def yerlestir(tuval_h: int, tuval_w: int, katman: YaziKatmani, alfa: np.ndarray | None = None) -> np.ndarray:
    """Katman alfasını tam çerçeve boyutunda bir maskeye yerleştirir."""
    a = katman.alfa if alfa is None else alfa
    tam = np.zeros((tuval_h, tuval_w), dtype=np.float32)
    h, w = a.shape
    x0, y0 = katman.x, katman.y
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    ww = min(w - sx0, tuval_w - dx0)
    hh = min(h - sy0, tuval_h - dy0)
    if ww > 0 and hh > 0:
        tam[dy0:dy0 + hh, dx0:dx0 + ww] = a[sy0:sy0 + hh, sx0:sx0 + ww]
    return tam


def bulanik(a: np.ndarray, sigma: float) -> np.ndarray:
    if sigma <= 0.05:
        return a
    return cv2.GaussianBlur(a, (0, 0), sigmaX=sigma, sigmaY=sigma, borderType=cv2.BORDER_REPLICATE)


def beyaz_yazi_bindir(
    kare: np.ndarray,
    maske: np.ndarray,
    opaklik: float,
    renk=(0.985, 0.965, 0.925),
    yumusaklik: float = 0.55,
    golge: float = 0.30,
    golge_sigma: float = 9.0,
    isilti: float = 0.10,
    isilti_sigma: float = 3.0,
) -> np.ndarray:
    """Montaj karesine beyaz motto yazısını bindirir: yumuşak koyu hale + hafif ışıltı + yazı."""
    if opaklik <= 0.001:
        return kare
    m = bulanik(maske, yumusaklik)
    out = kare
    if golge > 0:
        g = np.clip(bulanik(maske, golge_sigma) * 2.2, 0, 1) * (golge * opaklik)
        out = out * (1.0 - g[..., None])
    if isilti > 0:
        i = bulanik(maske, isilti_sigma) * (isilti * opaklik)
        out = out + i[..., None] * np.asarray(renk, dtype=np.float32)
    a = (m * opaklik)[..., None]
    out = out * (1.0 - a) + np.asarray(renk, dtype=np.float32) * a
    return out.astype(np.float32)


def koyu_yazi_bindir(kare: np.ndarray, maske: np.ndarray, renk, yumusaklik: float = 0.35) -> np.ndarray:
    """Krem kartın üzerine lacivert yazı (maske zaten opaklık ile çarpılmış olmalı)."""
    a = bulanik(maske, yumusaklik)[..., None]
    return (kare * (1.0 - a) + np.asarray(renk, dtype=np.float32) * a).astype(np.float32)


if __name__ == "__main__":
    import sys

    font = sys.argv[1]
    W, H = 1280, 720
    arka = np.zeros((H, W, 3), np.float32) + np.linspace(0.15, 0.75, W, dtype=np.float32)[None, :, None]
    k = yazi_katmani(["bilginin “insanda olması”ndan", "değerli ne var"], font, 34, (W, H))
    kare = beyaz_yazi_bindir(arka, yerlestir(H, W, k), 1.0)
    k2 = yazi_katmani(["öğrenmeyi öğrenmek için; öğrenmek", "güç şişe çığ ığdır fi fl"], font, 34, (W, H), merkez=(0.5, 0.8))
    kare = beyaz_yazi_bindir(kare, yerlestir(H, W, k2), 1.0)
    cv2.imwrite(sys.argv[2], (np.clip(kare, 0, 1)[..., ::-1] * 255).astype(np.uint8))
    print(k.alfa.shape, k.x, k.y, [(s.metin, round(s.genislik)) for s in k.satirlar], k.satirlar[0].kelimeler)
