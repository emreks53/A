#!/usr/bin/env python3
"""Kenz Serif: Sedan Regular'ın 'a' ve 'e' harflerini sıfırdan, daha geniş iç boşluklarla yeniden çizer.

Kullanım:
    python3 ciz.py --varyant b --cikti cizim-b.ttf   # filmde kullanılan çizim: Sedan'ın eğik kâsesini koruyan
    python3 ciz.py --cikti cizim.ttf                 # diğer seçenek: yuvarlak kâse, yatay çizgi
    python3 birlestir.py ../Sedan-Regular.ttf cizim-b.ttf ../KenzSerif-Regular.ttf   # filmde kullanılan font

Yöntem: harfler, bir yazı tasarımcısının kâğıtta yapacağı gibi düğümler (konum + teğet yönü) olarak
tanımlanır; düğümler arasındaki eğriler Hobby (METAFONT) kuralıyla kübik Bézier'e, oradan cu2qu ile
TrueType kuadratik eğrilerine çevrilir. Ölçüler Sedan'dan alınmıştır (gövde 82-85, kıl çizgi 30-38,
yuvarlak kalınlık 71-86, taşma -13 / 450; eğik eksen: kalınlık sol altta ve sağ üstte).

Sedan'dan aynen kalanlar: diğer bütün glifler, cmap, GSUB, GPOS kerning, dikey ölçüler.
Değişenler: a, e (yeni çizim; ilerleme genişlikleri ve yan boşluklar aynı); æ, œ (aynı yeni biçimlerle yeniden
kuruldu); bütün fonttan TrueType ipuçları (hinting) silindi; ad tablosu (Kenz Serif).
"""
from __future__ import annotations

import argparse
import cmath
import math
import os

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

BURASI = os.path.dirname(os.path.abspath(__file__))
KAYNAK = os.path.join(BURASI, "..", "Sedan-Regular.ttf")
EK_TELIF = " Letters a and e redrawn with larger counters."


# ----------------------------------------------------------------------------------------------------------------------
# Çizim dili: düğümler ve Hobby eğrileri
# ----------------------------------------------------------------------------------------------------------------------
class Dugum:
    """Bir düğüm: konum, geliş yönü ve çıkış yönü (derece; 0 = doğu, 90 = kuzey). Yön None ise o taraf düz çizgidir."""

    def __init__(self, x, y, gelis=None, cikis=None, tg=1.0, tc=1.0):
        self.x, self.y, self.gelis, self.cikis, self.tg, self.tc = float(x), float(y), gelis, cikis, tg, tc

    @property
    def z(self):
        return complex(self.x, self.y)

    def kay(self, dx, dy=0.0):
        return Dugum(self.x + dx, self.y + dy, self.gelis, self.cikis, self.tg, self.tc)


class Ham:
    """Sedan'dan aynen alınan TrueType noktaları: [(x, y, eğri_üstünde_mi), ...]. Bir önceki düğümden başlar,
    son noktası (eğri üstünde) bir sonraki düğümle aynı yerde olmalıdır."""

    def __init__(self, noktalar):
        self.noktalar = noktalar
        assert noktalar[-1][2], "Ham dizisi eğri üstü bir noktayla bitmeli"


def D(x, y, yon, t=1.0, tg=None, tc=None):
    """Yumuşak düğüm: eğri bu noktadan 'yon' doğrultusunda geçer. t: gerilim (büyük = daha düz, küçük = daha dolgun)."""
    return Dugum(x, y, yon, yon, tg if tg is not None else t, tc if tc is not None else t)


def K(x, y, gelis=None, cikis=None, tg=1.0, tc=1.0):
    """Köşe düğümü: geliş ve çıkış yönleri ayrı; None olan taraf düz çizgiyle bağlanır."""
    return Dugum(x, y, gelis, cikis, tg, tc)


def kaydir(kontur, dx):
    return [d.kay(dx) if isinstance(d, Dugum) else Ham([(x + dx, y, on) for x, y, on in d.noktalar]) for d in kontur]


def hobby(z0: complex, a0: float, z1: complex, a1: float, t0=1.0, t1=1.0):
    """Hobby kuralı: z0'dan a0 yönünde çıkıp z1'e a1 yönünde varan kübik eğrinin denetim noktaları."""
    kiris = z1 - z0
    theta = math.radians(a0) - cmath.phase(kiris)
    phi = cmath.phase(kiris) - math.radians(a1)
    theta = (theta + math.pi) % (2 * math.pi) - math.pi
    phi = (phi + math.pi) % (2 * math.pi) - math.pi
    st, ct, sp, cp = math.sin(theta), math.cos(theta), math.sin(phi), math.cos(phi)
    alfa = math.sqrt(2) * (st - sp / 16) * (sp - st / 16) * (ct - cp)
    c = (3 - math.sqrt(5)) / 2
    rho = (2 + alfa) / (1 + (1 - c) * ct + c * cp)
    sigma = (2 - alfa) / (1 + (1 - c) * cp + c * ct)
    u = z0 + cmath.exp(1j * theta) * kiris * rho / (3 * t0)
    v = z1 - cmath.exp(-1j * phi) * kiris * sigma / (3 * t1)
    return u, v


def kontur_ciz(ogeler, pen):
    """Kapalı konturu kaleme çizer (düğümler arası kübik; Ham bölümleri kuadratik olarak aynen)."""
    assert isinstance(ogeler[0], Dugum)
    n = len(ogeler)
    pen.moveTo((ogeler[0].x, ogeler[0].y))
    i = 0
    while i < n:
        p = ogeler[i]
        q = ogeler[(i + 1) % n]
        if isinstance(q, Ham):
            offs = []
            for x, y, on in q.noktalar:
                if on:
                    if offs:
                        pen.qCurveTo(*offs, (x, y))
                    else:
                        pen.lineTo((x, y))
                    offs = []
                else:
                    offs.append((x, y))
            sonraki = ogeler[(i + 2) % n]
            assert isinstance(sonraki, Dugum) and (sonraki.x, sonraki.y) == tuple(q.noktalar[-1][:2]), "Ham bitişi düğümle çakışmalı"
            i += 2
            continue
        son = (i + 1 == n)
        if p.cikis is None or q.gelis is None:
            if not son:
                pen.lineTo((q.x, q.y))
        else:
            u, v = hobby(p.z, p.cikis, q.z, q.gelis, p.tc, q.tg)
            pen.curveTo((u.real, u.imag), (v.real, v.imag), (q.x, q.y))
        i += 1
    pen.closePath()


def glif_uret(konturlar, hata=0.5):
    """Düğüm listelerinden TrueType glifi üretir (kuadratik, tam sayı koordinatlı)."""
    tt = TTGlyphPen(None)
    qp = Cu2QuPen(tt, max_err=hata, reverse_direction=False)
    for k in konturlar:
        kontur_ciz(k, qp)
    return tt.glyph()


# ----------------------------------------------------------------------------------------------------------------------
# Sedan'dan noktası noktasına korunan bölümler (kur() bunların kaynak fontla örtüştüğünü doğrular)
# ----------------------------------------------------------------------------------------------------------------------
F_, T_ = False, True
# a: gövdenin sağ kenarı + kuyruk + alt çentik; (375,324)'ten (296,100)'e
SEDAN_A_GOVDE_KUYRUK = [(375, 294, F_), (370, 219, F_), (365, 148, F_), (365, 123, T_), (365, 84, F_), (389, 56, F_),
                        (409, 56, T_), (432, 56, F_), (447, 77, F_), (454, 77, T_), (464, 77, F_), (464, 67, T_),
                        (464, 51, F_), (437, 14, F_), (395, -11, F_), (371, -11, T_), (331, -11, F_), (295, 53, F_),
                        (296, 100, T_)]
# a: kemerin dış sağ yarısı; (220,450)'den (375,324)'e
SEDAN_A_KEMER = [(291, 450, F_), (375, 393, F_), (375, 324, T_)]
# e: dış çizginin sol yarısı; alt taşmadan (247,-13) sol uçtan geçerek üst taşmaya (267,449)
SEDAN_E_SOL = [(187, -13, F_), (93, 50, F_), (39, 150, F_), (39, 205, T_), (39, 262, F_), (80, 353, F_), (147, 416, F_),
               (227, 449, F_), (267, 449, T_)]
# e: kuyruğun dış kenarı; uçtan alt taşmaya (ilk denetim noktası uç 7 birim indiği için yeniden konur)
SEDAN_E_KUYRUK = [(409, 66, F_), (368, 20, F_), (298, -13, F_), (247, -13, T_)]
# æ: a'nın kemeri üst çentiğe; üst çentikten e'nin tepesine; e'nin altından alt çentiğe
SEDAN_AE_KEMER = [(276, 450, F_), (352, 414, F_), (365, 370, T_)]
SEDAN_AE_E_UST = [(402, 408, F_), (492, 449, F_), (536, 449, T_)]
SEDAN_AE_E_ALT = [(467, -13, F_), (385, 30, F_), (329, 102, F_), (316, 145, T_)]
# œ: o yarısı (alt çentikten üst çentiğe), üst çentikten e'nin tepesine, e'nin altından alt çentiğe
SEDAN_OE_O = [(455, 51, F_), (339, -13, F_), (274, -13, T_), (209, -13, F_), (100, 51, F_), (34, 158, F_), (34, 224, T_),
              (34, 272, F_), (74, 354, F_), (142, 416, F_), (228, 450, F_), (274, 450, T_), (321, 450, F_), (407, 415, F_),
              (472, 355, F_), (487, 319, T_)]
SEDAN_OE_E_UST = [(510, 361, F_), (575, 419, F_), (652, 449, F_), (689, 449, T_)]
SEDAN_OE_E_ALT = [(607, -13, F_), (507, 56, F_), (486, 109, T_)]
SEDAN_KORUNAN = {"a": [SEDAN_A_GOVDE_KUYRUK, SEDAN_A_KEMER], "e": [SEDAN_E_SOL, SEDAN_E_KUYRUK],
                 "ae": [SEDAN_AE_KEMER, SEDAN_AE_E_UST, SEDAN_AE_E_ALT], "oe": [SEDAN_OE_O, SEDAN_OE_E_UST, SEDAN_OE_E_ALT]}


# ----------------------------------------------------------------------------------------------------------------------
# Harfler — varyant "a": önerilen tasarım
# ----------------------------------------------------------------------------------------------------------------------
def e_parcalari(v: str = "a"):
    """'e'nin yeni çizilen bölümleri (œ ve æ de aynı parçalardan kurulur).

    Çizgi x-yüksekliğinin ortasına indirildi (alt kenar 202-206, üst kenar 233-241; Sedan'da 242-250 / 273-292),
    göz 411'e kadar yükseliyor (üst kalınlık 54 -> 37), gözün sağ duvarı 88'den 73'e inceldi. Dış çizginin sol yarısı (alt taşma - sol uç -
    üst taşma) Sedan'ın e'sinden noktası noktasına alınır: eğik eksen (sol altta kalın, sol üstte ince) aynen korunur.
    """
    if v == "b":
        return e_parcalari_b()
    sag = [                                           # üst taşmadan alt taşmaya: sağ duvar, çizgi, alt iç boşluk, kuyruk
        D(267, 449, 0, tc=0.96),                      # üst taşma
        D(421, 290, 270, tg=0.94),                    # sağ uç nokta (Sedan'da 280: göz uzadığı için 10 birim yukarıda)
        D(416, 235, 264, tc=1.3),                     # çizgiye inerken hafif içe dönüş
        K(388, 206, gelis=181, cikis=None),           # çizginin alt kenarı, sağ uç (yuvarlatılmış köşe, Sedan'daki gibi)
        K(95, 202, gelis=None, cikis=270),            # çizgi alt kenarı - sol iç köşe (çizgi sağa doğru 4 birim yükselir)
        D(277, 60, 0, tg=1.08),                       # alt iç boşluğun tabanı (alt kalınlık 73; c'de 72)
        D(403, 108, 40, tc=1.2),                      # kuyruk yükseliyor
        D(418, 116, 0),                               # uç: üst
        D(428, 105, 270),                             # uç: sağ (küçük yuvarlak uç, c'deki gibi; Sedan'dan 7 birim aşağıda)
        Ham([(428, 99, F_)] + SEDAN_E_KUYRUK),        # kuyruğun dış kenarı: Sedan'ın denetim noktalarıyla alt taşmaya
        K(247, -13),                                  # alt taşma
    ]
    goz = [
        D(248, 411, 180, tc=1.3),                     # göz tepesi (üst ve sol üst kalınlık 35-38; o'nun kıl çizgisi 36)
        K(94, 233, gelis=270, cikis=None, tg=0.9),    # sol alt köşe (sol duvar 50; çizginin üst kenarı başlıyor)
        K(318, 241, gelis=None, cikis=2, tc=1.2),     # çizgi sağa doğru 31'den 35'e kalınlaşır, sonra küçük köşe yuvarlağı
        D(350, 270, 90, tg=1.2),                      # gözün sağ iç kenarı
    ]
    return sag, goz


def harf_e(v: str = "a"):
    sag, goz = e_parcalari(v)
    return [sag + [Ham(SEDAN_E_SOL)], goz], 466


def a_parcalari(v: str = "a"):
    """'a'nın yeni çizilen bölümleri: kâsenin dış çizgisi, baş (kemerin içi + damla), kâsenin iç boşluğu.

    Kâse (alt göz) x-yüksekliğinin %64'üne yükseldi (iç tepe 281; Sedan'da 224), genişledi (170; Sedan'da 153)
    ve yuvarlaklaştı; üst çizgisi gövdeden kıl çizgi (30) olarak çıkar. Baş kısaldı: damla 294'ten 339'a çekildi ki
    başla kâse arasındaki açıklık film boyunda kapanmasın. Gövdenin sağ kenarı, kuyruk, alt çentik ve kemerin dış
    sağ yarısı Sedan'dan noktası noktasına alınır; ilerleme genişliği (471) ve iki yan boşluk (43 / 7) aynıdır.
    """
    if v == "b":
        return a_parcalari_b()
    kase_dis = [
        K(293, 100, gelis=None, cikis=250),           # çentik (kâse tarafı)
        D(150, -13, 180),                             # kâse alt taşma
        D(43, 106, 90),                               # kâse sol uç (kalınlık 80; sol boşluk Sedan'daki gibi 43)
        D(127, 250, 37),                              # omuz (elipse yakın)
        K(293, 311, gelis=7, cikis=None),             # kâsenin üst çizgisi gövdeye bağlanır
    ]
    bas = [
        K(293, 332, gelis=None, cikis=90),            # gövdenin sol kenarı, kemerin iç başlangıcı
        D(210, 417, 180),                             # kemerin iç tepesi (kemer kalınlığı 33)
        K(126, 365, gelis=260, cikis=None),           # damlanın iç kenarı (kısa dik kenar, Sedan'daki gibi)
        K(125, 353, gelis=None, cikis=268),
        D(103, 339, 180),                             # damlanın altı
        D(60, 379, 90),                               # damlanın / başın sol ucu
        K(220, 450, gelis=0, cikis=None),             # kemerin dış tepesi (Sedan'daki yerinde: aksanlar kıpırdamaz)
    ]
    kase_ic = [
        D(195, 41, 0),                                # kâse iç taban (alt kalınlık 54)
        D(290, 188, 86),                              # gövdeye yaslanan iç kenar
        K(293, 281, gelis=90, cikis=188, tc=0.8),     # iç üst köşe; buradan sol uca tek, dolgun bir eğri
        D(123, 112, 270, tg=0.8),                     # iç sol uç
    ]
    return kase_dis, bas, kase_ic


def harf_a(v: str = "a"):
    kase_dis, bas, kase_ic = a_parcalari(v)
    dis = [K(375, 324), Ham(SEDAN_A_GOVDE_KUYRUK), K(296, 100)] + kase_dis + bas + [Ham(SEDAN_A_KEMER)]
    return [dis, kase_ic], 471


def harf_ae(v: str = "a"):
    """æ: Sedan'daki kuruluşla aynı (a'nın başı ve kâsesi + 269 kaydırılmış e, üstte ve altta birer çentik)."""
    ke = 269
    kase_dis, bas, kase_ic = a_parcalari(v)
    sag, goz = e_parcalari(v)
    dis = (
        [K(368, 370), Ham(SEDAN_AE_E_UST)]            # üst çentik (e tarafı) -> e'nin tepesi
        + kaydir(sag, ke)
        + [Ham(SEDAN_AE_E_ALT), K(316, 145),          # e'nin altı -> alt çentik (e tarafı)
           K(313, 145, gelis=None, cikis=252)]        # alt çentik (kâse tarafı)
        + kase_dis[1:] + bas
        + [Ham(SEDAN_AE_KEMER), K(365, 370)]          # a'nın kemeri -> üst çentik (a tarafı)
    )
    return [dis, kaydir(goz, ke), kase_ic], 735


def harf_oe(v: str = "a"):
    """œ: Sedan'ın o yarısı aynen, e yarısı yeni e (422 kaydırılmış); çentikler Sedan'daki yerlerinde.
    (o'nun iç boşluğu ayrı kontur olarak Sedan'dan kopyalanır: kur() içinde.)"""
    ke = 422
    sag, goz = e_parcalari(v)
    dis = (
        [K(490, 319), Ham(SEDAN_OE_E_UST)]            # üst çentik (e tarafı) -> e'nin tepesi
        + kaydir(sag, ke)
        + [Ham(SEDAN_OE_E_ALT), K(486, 109),          # e'nin altı -> alt çentik (e tarafı)
           K(483, 109), Ham(SEDAN_OE_O), K(487, 319)]     # o yarısı: alt çentikten üst çentiğe
    )
    return [dis, kaydir(goz, ke)], 888


# ----------------------------------------------------------------------------------------------------------------------
# Varyant "b": Sedan'ın el hareketine daha yakın (eğik, damla biçimli kâse; yükselen çizgi) — kazanç daha küçük
# ----------------------------------------------------------------------------------------------------------------------
def e_parcalari_b():
    """Seçenek: Sedan'ın eğik çizgisi korunur (alt kenar 2°, üst kenar 5° yükselir), ama çizgi aşağı iner."""
    sag = [
        D(267, 449, 0, tc=0.96),                      # üst taşma
        D(421, 296, 270, tg=0.94),                    # sağ uç nokta
        D(417, 247, 265, tc=1.3),
        K(390, 217, gelis=183, cikis=None),           # çizginin alt kenarı, sağ uç
        K(95, 205, gelis=None, cikis=270),            # çizgi alt kenarı - sol iç köşe
        D(277, 62, 0, tg=1.08),                       # alt iç boşluğun tabanı
        D(403, 110, 40, tc=1.2),
        D(418, 118, 0),
        D(428, 107, 270),
        Ham([(428, 101, F_)] + SEDAN_E_KUYRUK),
        K(247, -13),
    ]
    goz = [
        D(248, 411, 180, tc=1.3),                     # göz tepesi
        K(95, 235, gelis=268, cikis=None, tg=0.9),    # sol alt köşe
        K(316, 254, gelis=None, cikis=6, tc=1.2),     # çizgi sağa doğru 30'dan 40'a kalınlaşır
        D(349, 283, 90, tg=1.2),                      # gözün sağ iç kenarı
    ]
    return sag, goz


def a_parcalari_b():
    """Seçenek: Sedan'ın eğik, damla biçimli kâsesi korunur ama büyütülür (iç tepe 277); baş Sedan'a daha yakın kalır."""
    kase_dis = [
        K(293, 100, gelis=None, cikis=250),           # çentik (kâse tarafı)
        D(140, -13, 180),                             # kâse alt taşma
        D(43, 96, 90),                                # kâse sol uç
        K(293, 306, gelis=18, cikis=None),            # üst çizgi gövdeye eğik bağlanır (Sedan'da 17°)
    ]
    bas = [
        K(293, 321, gelis=None, cikis=90),
        D(208, 417, 180),                             # kemerin iç tepesi (Sedan'daki yerinde)
        K(123, 352, gelis=262, cikis=None),           # damlanın iç kenarı
        K(122, 338, gelis=None, cikis=268),
        D(98, 322, 180),                              # damlanın altı (Sedan'da 294)
        D(50, 365, 90),                               # damlanın sol ucu
        K(220, 450, gelis=0, cikis=None),             # kemerin dış tepesi
    ]
    kase_ic = [
        D(186, 41, 0),
        D(289, 170, 86),
        K(293, 277, gelis=90, cikis=199, tc=0.88),    # iç üst köşe: eğik çıkış (Sedan'da 200°)
        D(124, 100, 270, tg=0.85),                    # iç sol uç (kalınlık 81)
    ]
    return kase_dis, bas, kase_ic


HARFLER = {"a": harf_a, "e": harf_e}
EK_HARFLER = {"ae": harf_ae, "oe": harf_oe}


# ----------------------------------------------------------------------------------------------------------------------
# Yazı tipini kur
# ----------------------------------------------------------------------------------------------------------------------
def hinting_sil(f: TTFont):
    """Bütün TrueType ipuçlarını siler (film 4x çizip indirdiği için gerekmez; eski ipuçları yeni ana hattı bozardı)."""
    for t in ("fpgm", "prep", "cvt "):
        if t in f:
            del f[t]
    glyf = f["glyf"]
    for ad in f.getGlyphOrder():
        glyf[ad].removeHinting()
    mp = f["maxp"]
    mp.maxZones, mp.maxTwilightPoints, mp.maxStorage = 1, 0, 0
    mp.maxFunctionDefs, mp.maxInstructionDefs, mp.maxStackElements, mp.maxSizeOfInstructions = 0, 0, 0, 0
    if "gasp" in f:
        f["gasp"].gaspRange = {0xFFFF: 0x000A}        # ipucu yok: ızgaraya oturtma yok, yalnızca gri tonlu yumuşatma


def adlandir(f: TTFont, ek_surum: str):
    ad = f["name"]
    eski_telif = ad.getDebugName(0)
    surum = "%.3f" % f["head"].fontRevision
    yeni = {
        0: eski_telif if eski_telif.endswith(EK_TELIF) else eski_telif + EK_TELIF,
        1: "Kenz Serif",
        2: "Regular",
        3: f"{surum};NONE;KenzSerif-Regular",
        4: "Kenz Serif Regular",
        5: f"Version {surum}; {ek_surum}",
        6: "KenzSerif-Regular",
    }
    for kayit in list(ad.names):
        if kayit.nameID in yeni:
            ad.setName(yeni[kayit.nameID], kayit.nameID, kayit.platformID, kayit.platEncID, kayit.langID)
        elif kayit.nameID in (16, 17, 18, 21, 22):
            ad.removeNames(nameID=kayit.nameID)


def sedan_dogrula(f: TTFont):
    """Korunan bölümlerin sabitleri kaynak fonttaki noktalarla aynı mı (başka bir kaynak verilirse erken dur)."""
    glyf = f["glyf"]
    for ad, diziler in SEDAN_KORUNAN.items():
        koor, uclar, bayrak = glyf[ad].getCoordinates(glyf)
        n = uclar[0] + 1                               # dış kontur ilk konturdur
        dis = [(koor[i][0], koor[i][1], bool(bayrak[i] & 1)) for i in range(n)]
        cift = dis + dis
        for dizi in diziler:
            m = len(dizi)
            if not any(cift[i:i + m] == dizi for i in range(n)):
                raise SystemExit(f"Kaynak font beklenen Sedan-Regular değil: '{ad}' glifinde korunan bölüm bulunamadı")


def bilesikleri_esitle(f: TTFont):
    """a/e bileşiklerinin (â, é ...) sınır kutusunu ve hmtx kaydını taban harfe göre yeniler (ölçüler değişmediği için
    değerler Sedan'dakiyle aynı çıkar; bileşenler ve aksan konumları olduğu gibi kalır)."""
    glyf, hmtx = f["glyf"], f["hmtx"]
    for ad in f.getGlyphOrder():
        g = glyf[ad]
        if g.isComposite() and g.components[0].glyphName in ("a", "e"):
            g.recalcBounds(glyf)
            hmtx[ad] = (hmtx[g.components[0].glyphName][0], g.xMin)


def kur(kaynak: str, cikti: str, varyant: str = "a", ae_oe: bool = True):
    f = TTFont(kaynak)
    f.recalcTimestamp = False                         # aynı girdiden bayt bayt aynı çıktı
    sedan_dogrula(f)
    glyf, hmtx = f["glyf"], f["hmtx"]
    harfler = dict(HARFLER)
    if ae_oe:
        harfler.update(EK_HARFLER)
    yeni = {}
    for ad, fn in harfler.items():
        konturlar, ilerleme = fn(varyant)
        tt = TTGlyphPen(None)
        qp = Cu2QuPen(tt, max_err=0.5, reverse_direction=False)
        for k in konturlar:
            kontur_ciz(k, qp)
        if ad == "oe":                                # o'nun iç boşluğu: Sedan'ın œ glifindeki ikinci kontur, aynen
            koor, uclar, bayrak = glyf["oe"].getCoordinates(glyf)
            nk = [(koor[i][0], koor[i][1], bool(bayrak[i] & 1)) for i in range(uclar[0] + 1, uclar[1] + 1)]
            assert nk[0][2]
            kontur_ciz([K(nk[0][0], nk[0][1]), Ham(nk[1:] + [nk[0]])], qp)
        yeni[ad] = (tt.glyph(), ilerleme)
    for ad, (g, ilerleme) in yeni.items():
        g.recalcBounds(glyf)
        glyf[ad] = g
        hmtx[ad] = (ilerleme, g.xMin)
    bilesikleri_esitle(f)
    hinting_sil(f)
    etiket = "a, e redrawn (cizim%s); unhinted" % ("" if varyant == "a" else "-" + varyant)
    adlandir(f, etiket)
    f.save(cikti)
    return cikti


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kaynak", default=KAYNAK)
    ap.add_argument("--cikti", default=None)
    ap.add_argument("--varyant", default="a", choices=["a", "b"])
    ap.add_argument("--ae-oe-dokunma", action="store_true", help="æ ve œ gliflerini Sedan'daki hâliyle bırak")
    a = ap.parse_args()
    cikti = a.cikti or os.path.join(BURASI, "KenzSerif-cizim.ttf" if a.varyant == "a" else f"KenzSerif-cizim-{a.varyant}.ttf")
    print(kur(a.kaynak, cikti, a.varyant, not a.ae_oe_dokunma))


if __name__ == "__main__":
    main()
