#!/usr/bin/env python3
"""Kenz Serif: Sedan Regular'ın 'a' ve 'e' harfleri daha büyük iç boşlukla yeniden çizilmiş türevi.

Yeni ana hatlar (a, e ve bunları içeren ae, oe) hazır bir kaynak fonttan alınır; Sedan'ın geri kalanı
(diğer bütün harfler, aralıklar, kerning, ipuçlama) olduğu gibi kalır.

    python3 birlestir.py SEDAN.ttf CIZIM.ttf CIKTI.ttf
"""
import copy
import sys

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram

DEGISEN = ["a", "e", "ae", "oe"]
EK_CUMLE = "Letters a and e redrawn with larger counters."


def bos_program():
    p = ttProgram.Program()
    p.fromBytecode(b"")
    return p


def main():
    sedan, cizim, cikti = sys.argv[1:4]
    f = TTFont(sedan, recalcTimestamp=False)     # zaman damgası sabit: aynı girdiden bayt bayt aynı çıktı
    k = TTFont(cizim)
    glyf, kglyf = f["glyf"], k["glyf"]
    for ad in DEGISEN:
        g = copy.deepcopy(kglyf[ad])
        g.program = bos_program()               # eski TrueType yönergeleri yeni ana hatta geçersiz
        glyf[ad] = g
        f["hmtx"][ad] = k["hmtx"][ad]
    # a/e'yi bileşen olarak kullanan harflerde (â, é ...) bileşik yönergeleri de kaldır
    for ad in f.getGlyphOrder():
        g = glyf[ad]
        if g.isComposite() and any(c.glyphName in DEGISEN for c in g.components):
            if hasattr(g, "program"):
                g.program = bos_program()
    # adlandırma: türev font Sedan adını taşımaz
    for n in f["name"].names:
        s = n.toUnicode()
        if n.nameID == 0 and EK_CUMLE not in s:
            n.string = s.rstrip() + " " + EK_CUMLE
        elif n.nameID in (1, 16):
            n.string = "Kenz Serif"
        elif n.nameID in (2, 17):
            n.string = "Regular"
        elif n.nameID == 3:
            n.string = "1.000;KenzSerif-Regular"
        elif n.nameID == 4:
            n.string = "Kenz Serif Regular"
        elif n.nameID == 6:
            n.string = "KenzSerif-Regular"
    f.save(cikti)


if __name__ == "__main__":
    main()
