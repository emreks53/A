# yazi.py — kelime manaları ve künye: kutusuz, iki katmanlı yumuşak gölgeli fildişi italik
import os, json, math, numpy as np, skia
from motor import Sprite, smooth, klamp, W, H

KLAS = os.path.dirname(os.path.abspath(__file__))
_TIP = os.path.join(KLAS, 'fonts', 'CormorantGaramond-600Italic.ttf'); assert os.path.exists(_TIP), f'yazı tipi yok: {_TIP}'      # dosya olmazsa Skia sessizce başka bir yazı tipine düşer
TF = skia.Typeface.MakeFromFile(_TIP); assert TF is not None and 'Cormorant' in TF.getFamilyName(), 'yazı tipi açılamadı'
FILDISI = (248, 241, 224)
BOY = 80
Y_ORTA = 1210          # mana bloğunun alt satır orta hizası (karenin %63'ü)
MAKS_EN = 700
YUKARI_EM = 0.16

# yazı tipinin varsayılan rakamları eski stil ('118' küçük ekranda 'ıı8' gibi okunuyor): OpenType 'lnum' karşılıkları (tam boy rakam) kullanılır
TAM_RAKAM = {197: 207, 198: 208, 199: 209, 200: 210, 201: 211, 202: 212, 203: 213, 204: 214, 205: 215, 206: 216}

def _glifler(font, w):
    return [TAM_RAKAM.get(g, g) for g in font.textToGlyphs(w)]

def _gen(font, w):
    return sum(font.getWidths(_glifler(font, w))) if any(c.isdigit() for c in w) else font.measureText(w)

def _yaz(cv, w, x, y, font, paint):
    if not any(c.isdigit() for c in w):
        cv.drawString(w, x, y, font, paint); return
    gl = _glifler(font, w); xs = [0.0]
    for g in font.getWidths(gl)[:-1]: xs.append(xs[-1] + g)
    b = skia.TextBlobBuilder(); b.allocRunPosH(font, gl, xs, 0)
    cv.drawTextBlob(b.make(), x, y, paint)

def _kelimeler_genislik(font, kelimeler):
    bos = font.measureText(' ')
    return sum(_gen(font, w) for w in kelimeler) + bos * (len(kelimeler) - 1)

def satirla(font, metin):
    k = metin.split()
    if _kelimeler_genislik(font, k) <= MAKS_EN or len(k) == 1:
        return [k]
    en_iyi = None
    for i in range(1, len(k)):
        a, b = k[:i], k[i:]
        wa, wb = _kelimeler_genislik(font, a), _kelimeler_genislik(font, b)
        if max(wa, wb) > MAKS_EN: continue
        sk = abs(wa - wb)
        if en_iyi is None or sk < en_iyi[0]: en_iyi = (sk, [a, b])
    return en_iyi[1] if en_iyi else [k[:len(k) // 2], k[len(k) // 2:]]

def metin_resmi(metin, yukari=(), boy=BOY, satir_aralik=1.12, renk=FILDISI):
    """mananın tamamını (gölgeleriyle) ayrı bir RGBA resme çizer. Dönüş: Sprite (pivot = alt satır orta-taban)"""
    font = skia.Font(TF, boy); font.setSubpixel(True); font.setEdging(skia.Font.Edging.kSubpixelAntiAlias)
    satirlar = satirla(font, metin)
    pad = 70
    lh = boy * satir_aralik
    Wr = int(MAKS_EN + 2 * pad + 200); Hr = int(len(satirlar) * lh + 2 * pad + boy * 0.5)
    S = skia.Surface(Wr, Hr); cv = S.getCanvas(); cv.clear(skia.ColorTRANSPARENT)
    taban_son = Hr - pad - boy * 0.28          # alt satırın taban çizgisi
    bos = font.measureText(' ')
    def ciz(paint):
        for si, sat in enumerate(satirlar):
            y = taban_son - (len(satirlar) - 1 - si) * lh
            gen = _kelimeler_genislik(font, sat)
            x = Wr / 2 - gen / 2
            for w in sat:
                yy = y - (boy * YUKARI_EM if w in yukari else 0)
                _yaz(cv, w, x, yy, font, paint)
                x += _gen(font, w) + bos
    # geniş gölge (15–20 px bulanık, ~%65), sıkı gölge (2–3 px, ~%80)
    genis = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(255 * 0.68)),
                       ImageFilter=skia.ImageFilters.Blur(8.5, 8.5))
    siki = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(255 * 0.80)),
                      ImageFilter=skia.ImageFilters.Blur(1.25, 1.25))
    on = skia.Paint(AntiAlias=True, Color=skia.Color(*renk))
    ciz(genis); ciz(siki); ciz(on)
    arr = S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    # pivot: alt satır taban çizgisinin ortası → ekranda (540, Y_TABAN)
    return Sprite(arr, 1.0, 0, 0, (Wr / 2, taban_son)), len(satirlar)

Y_TABAN = Y_ORTA + int(BOY * 0.30)     # alt satırın taban çizgisi (x-yüksekliği ortası ≈ 1210)

class Manalar:
    def __init__(self, yol=os.path.join(KLAS, 'manalar.json')):
        self.liste = json.load(open(yol, encoding='utf-8'))
        self.res = []
        for m in self.liste:
            sp, n = metin_resmi(m['mana'], set(m.get('yukari', [])))
            self.res.append(sp)
    def alfa(self, m, t):
        if t < m['bel_bas'] or t >= m['cek_son']: return 0.0
        if t < m['bel_son']: return smooth((t - m['bel_bas']) / (m['bel_son'] - m['bel_bas']))
        if t >= m['cek_bas']: return 1 - smooth((t - m['cek_bas']) / (m['cek_son'] - m['cek_bas']))
        return 1.0
    def ciz(self, cv, t):
        for m, sp in zip(self.liste, self.res):
            a = self.alfa(m, t)
            if a <= 0: continue
            dy = 6 * (1 - smooth((t - m['bel_bas']) / max(0.05, m['bel_son'] - m['bel_bas'])))
            p = skia.Paint(AntiAlias=True); p.setAlphaf(a)
            cv.drawImage(sp.img, W / 2 - sp.pivot[0], Y_TABAN - sp.pivot[1] + dy,
                         skia.SamplingOptions(skia.FilterMode.kLinear), p)
    def aktif(self, t):
        return [m for m in self.liste if self.alfa(m, t) > 0]
