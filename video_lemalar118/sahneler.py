# sahneler.py — 11 animasyonlu sahne (tek zaman kaynağı: zaman.json'a yazılır)
import math, json, os, numpy as np, skia
from dunya import *
from figur import Figur, cekis

G = 1000.0
OLAY = []          # (t, tür, açıklama, ana_mi)

def olay(t, tur, ack='', ana=True):
    OLAY.append(dict(t=round(t, 3), tur=tur, ack=ack, ana=ana))

_FIG = {}
def adam():
    if 'a' not in _FIG: _FIG['a'] = Figur(seed=11)
    return _FIG['a']

def diger(i):
    renkler = ['#2F5D46', '#6B4A35', '#4A5E86', '#7A2E2A', '#3E5F5A', '#5B4F7A', '#2E4A3A']
    kus = ['#C8A24A', '#E8E0CC', '#C8463B', '#3D6DB5', '#D9C79A']
    sak = ['#3E2C22', '#5A4636', '#8A8378', '#2E2420', '#6B5A48']
    key = ('d', i % 7)
    if key not in _FIG:
        _FIG[key] = Figur(renk=renkler[i % 7], kusak=kus[i % 5], sakal=sak[i % 5], seed=40 + i, res=2.0, ayakta=False)
    return _FIG[key]

def kam_sabit(cx, cy, z):
    return lambda t: (cx, cy, z)

def authored(sahne, D, ex, ey, t):
    """t anındaki kamerayla ekranda (ex,ey)'ye düşmesi için D katmanındaki yazar koordinatı"""
    s, ox, oy = sahne.matris(D, t)
    return W / 2 + (ex - W / 2 - ox) / s, H / 2 + (ey - H / 2 - oy) / s

# ================================================================ ortak gök
GOK_V = 38.0       # gök dokusunun rüzgârla yavaş kayması (px/sn): bulut kurdeleleriyle aynı hızda
# bulut kurdeleleri: (x, y, L, kalınlık, hız[, açık]) — yerleri bulut_yerlestir.py ile seçilir (bulutlar.json)
BULUT_VARSAYILAN = {
    'kapi': (2, [(-120, 300, 300, 17, 9), (90, 170, 240, 15, 7), (1110, 470, 270, 16, 10), (1530, 210, 220, 14, 8), (60, 470, 200, 13, 11), (570, 450, 210, 13, 10), (1560, 450, 230, 14, 9)]),
    'k1': None, 'k9': None, 'k10': None, 'k11': None,
    'd2': (4, [(-90, 230, 280, 16, 10), (570, 150, 230, 15, 8), (880, 300, 260, 16, 9), (1180, 470, 200, 13, 12), (-90, 430, 210, 13, 9), (630, 550, 190, 12, 11)]),
    'd4': (6, [(-50, 280, 290, 17, 9), (520, 170, 210, 14, 8), (1000, 340, 260, 16, 10), (1500, 230, 230, 15, 9), (250, 460, 170, 12, 10), (1250, 520, 200, 12, 9)]),
    'd5': (8, [(-80, 270, 270, 16, 9), (460, 160, 240, 15, 8), (960, 250, 260, 16, 9), (1500, 210, 240, 15, 10), (2130, 250, 250, 16, 9), (2500, 200, 230, 15, 8), (150, 450, 210, 13, 10), (1170, 150, 220, 13, 9), (2310, 370, 200, 12, 11)]),
    'd7': (10, [(-300, 280, 300, 17, 9), (300, 150, 250, 15, 8), (820, 300, 270, 16, 10), (1350, 200, 240, 15, 8), (-700, 420, 220, 14, 10), (1500, 470, 220, 13, 9), (1100, 520, 200, 12, 11)]),
    'd8': (12, [(-200, 230, 310, 17, 8), (380, 130, 190, 13, 7), (860, 260, 250, 15, 9), (1300, 160, 230, 14, 8), (150, 420, 160, 12, 9), (1050, 470, 200, 12, 10)]),
}
for _k in ('k1', 'k9', 'k10', 'k11'): BULUT_VARSAYILAN[_k] = BULUT_VARSAYILAN['kapi']
BULUT_VARSAYILAN['d6'] = BULUT_VARSAYILAN['d5']      # aynı bahçe, ayrı yerleşim: 6. sahnede güvercinlerin yolu boş kalır
# ek, kısa kurdeleler (örnek görselde karede ~5 bulut): yerleri yine bulut_yerlestir.py seçer
for _k, (_sd, _l) in list(BULUT_VARSAYILAN.items()):
    BULUT_VARSAYILAN[_k] = (_sd, _l + [(0, 300, 190, 13, 10), (0, 300, 170, 12, 11), (0, 300, 210, 13, 9), (0, 300, 160, 12, 12)])
_BJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bulutlar.json')
BULUTLAR = json.load(open(_BJ, encoding='utf-8')) if os.path.exists(_BJ) else {}

def bulut_listesi(ad):
    seed, varsayilan = BULUT_VARSAYILAN[ad]
    return seed, [tuple(b) for b in BULUTLAR.get(ad, varsayilan)]

def gok_katmani(sh, t0, ad):
    seed, bulutlar = bulut_listesi(ad)
    gk = sp_gok('ana2', -760, -420, 1840, 1500, seed=seed, res=1.0)
    sh.katman(8000).ekle(Dugum(gk, x=lambda t: GOK_V * (t - t0)))
    kat = sh.katman(5000)
    bulut_dugumleri(kat, bulutlar, t0, seed=seed)

def zemin_sp(ad, x0, x1, y0, y1, yol_ust=None, res=1.25, seed=3, yama=()):
    """yama: [(x0, y0, x1, y1, dy)] yazar koordinatında; kutunun içi, dy kadar aşağıdaki komşu çayır dokusuyla yumuşak kenarlı kapatılır"""
    def f(k):
        cimen_zemin(k, x0, y0, x1, y1)
        if yol_ust is not None:
            p = yol([(x0, yol_ust[0]), (x1, yol_ust[0]), (x1, yol_ust[1]), (x0, yol_ust[1])])
            k.boya(p, 'toprak', mod='yatay', vurus_w=9, sapma=0.05, yogunluk=2.0, uzunluk=(4, 9), acik='#D8CBA4', koyu='#B9A87C', seyrek=0.1)
            k.altin(yol([(x0, yol_ust[1]), (x1, yol_ust[1])], False), w=1.0)
    def uret():
        sp = parca(f, x0, y0 - 2, x1, y1, res, (0, 0), seed)
        for (a0, b0, a1, b1, dy) in yama:
            i0, i1 = [int(round((v - sp.ox) * res)) for v in (a0, a1)]; j0, j1 = [int(round((v - sp.oy) * res)) for v in (b0, b1)]; dj = int(round(dy * res))
            yy, xx = np.mgrid[j0:j1, i0:i1]; ken = 6.0 * res
            m = np.clip(np.minimum.reduce([xx - i0, i1 - 1 - xx, (yy - j0) * 1.6, (j1 - 1 - yy) * 1.6]) / ken, 0, 1)[..., None]
            hd = sp.arr[j0:j1, i0:i1, :3].astype(np.float32); ky = sp.arr[j0 + dj:j1 + dj, i0:i1, :3].astype(np.float32)
            sp.arr[j0:j1, i0:i1, :3] = np.clip(hd * (1 - m) + ky * m + 0.5, 0, 255).astype(np.uint8)
        return sp
    return onbellek('zemin_' + ad, uret)

# ================================================================ kapı dünyası (sahne 1, 9, 10, 11)
KX = 1700.0          # kapı merkezi
ADAM_KAPI = 0.76     # kapı dünyasında adamın ölçeği (kapı açıklığı 400 px; adam ~335 px)
DUVAR_X0, DUVAR_X1 = 1150.0, 2650.0

def _kule(k, x, G_, h=430, w=96):
    p = skia.Path(); p.addRect(skia.Rect(x - w / 2, G_ - h, x + w / 2, G_))
    k.beyaz_boya(p, 'dikey', vurus_w=4, golge=(x - w / 2, x + w / 2))
    for sg in (-1, 1):
        k.altin(yol([(x + sg * w / 2, G_ - h), (x + sg * w / 2, G_)], False), w=1.3)
    kirmizi_bant(k, x - w / 2 - 6, x + w / 2 + 6, G_ - h, 14)
    mazgal_dizisi(k, x - w / 2, x + w / 2, G_ - h, 34, n=3)
    kemer_pencere(k, x, G_ - h + 120, 18, 48, cerceve='kirmizi')
    dikey_bant(k, x - w / 2 + 8, G_ - h + 30, G_ - 20, 10)
    dikey_bant(k, x + w / 2 - 18, G_ - h + 30, G_ - 20, 10)

HURMA_X = 1255      # yalnız 1. sahnede: 9–11. sahnelerin kadrajında kapının ardında kalıyor, kenardan yalnız yaprak uçları sızıyordu
def kapi_dunyasi(sh, t0, ic_ravza=False, vinyet=None, kanat_acilis=None, bulut='kapi', ic_ravza_yer=(712, 1155), agacsiz=()):
    gok_katmani(sh, t0, bulut)   # her sahnenin bulutları ayrı yerleşir (bulut_yerlestir.py)
    if ic_ravza:
        def ic_bahce(k):
            cimen_zemin(k, -420, -6, 420, 300)      # yanında selvi yok: uçları kapının mazgalları arasından ve kadraj kenarından sızıyordu
            ravza(k, 0, 0, 0.68, False, seed=21)
        rv = onbellek('kd_ravza_ic8', lambda: parca(ic_bahce, -420, -560, 420, 300, 1.6, (0, 0), 21))
        # sahne 9: vinç sonunda kapının sağ ardında görünür; başta duvarın ardında gizli
        ic_rv = authored(sh, 4900, ic_ravza_yer[0], ic_ravza_yer[1], sh.t1 - 0.01)
        sh.katman(4900).ekle(Dugum(rv, x=ic_rv[0], y=ic_rv[1]))
    # iç bahçe ağaç uçları (duvarın ardında). Yerler ekranda hesaplandı: kapının iki yanında birer ikişer ağaç; hiçbiri öbürünün
    # yaprağına binmez, kenarda yaprak ucu kalmaz. Sahne 9'da hurma yoktur; Yeşil Kubbe'nin önü açıktır.
    ic = sh.katman(1300)
    agaclar = [('selvi', 2060, 470, 3)] if ic_ravza else \
              [('hurma', HURMA_X, 372, 0), ('selvi', 1745, 474, 0), ('selvi', 1862, 428, 2)]
    for tur, x, h, sd in agaclar:
        if x in agacsiz: continue           # o sahnenin kadraj kenarında dilim gibi kalan ağaç
        sp = sp_hurma(h, sd) if tur == 'hurma' else sp_selvi(h, 64, sd)
        # dibi duvarın ardında: geniş salınım mazgalların üstünde yana kayma gibi okunur; az salınır ve ağaçlar aynı rüzgârla birlikte eğilir
        ic.ekle(Dugum(sp, x=x, y=990 if tur == 'hurma' else 1000, rot=salin(1.0 if tur == 'hurma' else 0.85, 3.6, x * 0.0005)))
    # uzak çayır ve uzak selviler (duvarın solundaki açık bahçenin ufku): uçları yürüyen adamın omuz hizasını geçmez
    uzk = sh.katman(3000)
    uzk.ekle(Dugum(uzak_bant('1', -500, 1800, 872, 1012, seed=8)))
    for i, (x, h) in enumerate([(-60, 84), (28, 104), (196, 92), (586, 100), (640, 78), (782, 96), (930, 84), (985, 106), (1190, 90)]):
        uzk.ekle(Dugum(sp_selvi(h, 20, i % 4 + 30), x=x, y=892 + (i % 3) * 5, rot=salin(1.6, 3.2, i * 0.19)))
    # dış bahçe (duvarın solu): iki selvi adamın arkasında kalır; yolunun üstünde, sarığının ardından yükselen ağaç yok
    db = sh.katman(1150)
    for i, (x, h) in enumerate([(112, 550), (272, 595)]):
        db.ekle(Dugum(sp_selvi(h, 70, i + 1), x=x, y=1000, rot=salin(1.7, 3.3, i * 0.37)))
    on_bahce = sh.katman(1000)
    CX = np.arange(-640, 1100, 235)
    for i, x in enumerate(CX):          # önce bütün çit blokları, sonra gül çalıları: hiçbir çalı sonraki bloğun altında kesilmez
        on_bahce.ekle(Dugum(sp_cit([196, 180, 188][i % 3], 62, i % 3), x=x, y=1000))
    for i, x in enumerate(CX):
        on_bahce.ekle(Dugum(sp_gul_cali(120, 80, i % 4), x=x + 208, y=1000, rot=salin(2.2, 3.4, i * 0.3)))
    # duvar + taç kapı
    def duvar_ciz(k):
        duvar(k, DUVAR_X0, DUVAR_X1, G, 330, seed=4)
        _kule(k, DUVAR_X0, G); _kule(k, DUVAR_X1, G)
        tac_kapi(k, KX, G, seed=6)
    # perdah düşük: beyaz duvarda ışık lekesi gibi okunan yumuşak parlak bölge kalmaz
    dv = onbellek('kd_duvar3', lambda: parca(duvar_ciz, DUVAR_X0 - 70, 300, DUVAR_X1 + 70, G + 6, 2.0, (0, 0), 6, perdah=0.007))
    sh.katman(1000).ekle(Dugum(dv))
    # kapı içi görünüm (sahne 11): kanatlar açılınca görünür
    if vinyet is not None:
        D_v = 1600
        acik = kapi_acikligi(KX, G)
        def klip(t, acik=acik):
            s1, o1x, o1y = sh.matris(1000, t); s2, o2x, o2y = sh.matris(D_v, t)
            m = skia.Matrix()
            # ana düzlem → ekran → vinyet katmanı
            a = s1 / s2
            m.setAll(a, 0, W / 2 * (1 - a) + (o1x - o2x) / s2, 0, a, H / 2 * (1 - a) + (o1y - o2y) / s2, 0, 0, 1)
            p = skia.Path(acik); p.transform(m); return p
        vk = sh.katman(D_v, Dugum(klip=klip))
        vinyet(vk)
    # kapı kanatları
    ks = onbellek('kd_kanat_sol2', lambda: parca(lambda k: kapi_kanadi(k, KX, G, True), KX - 124, G - KAPI_H - 8, KX + 2, G + 2, 2.0, (KX - KAPI_W / 2, G), 7))
    kg = onbellek('kd_kanat_sag2', lambda: parca(lambda k: kapi_kanadi(k, KX, G, False), KX - 2, G - KAPI_H - 8, KX + 124, G + 2, 2.0, (KX + KAPI_W / 2, G), 8))
    kat = sh.katman(1000)
    ac = kanat_acilis or (lambda t: 0.0)
    _acp = kapi_acikligi(KX, G)
    kanatlar = Dugum(klip=lambda t: _acp if ac(t) > 1e-4 else None)   # yalnız açılırken
    kanatlar.ekle(Dugum(ks, x=KX - KAPI_W / 2, y=G, sx=lambda t: 1 - 0.86 * ac(t)),
                  Dugum(kg, x=KX + KAPI_W / 2, y=G, sx=lambda t: 1 - 0.86 * ac(t)))
    kat.ekle(kanatlar)
    # zemin (yol + çimen)
    zm = zemin_sp('kapi2', -900, 3400, G - 8, 2700, yol_ust=(G - 9, G + 44), res=1.25)   # yol çimenin üst kenarından başlar: duvar dibinde yeşil çizgi kalmaz
    sh.katman(1000).ekle(Dugum(zm))
    return sh

SATIR = [(1418, 930, 24, 56), (1532, 860, 28, 62), (1666, 790, 32, 69), (1822, 720, 36, 75), (2000, 655, 40, 83)]

def kapi_cicekleri(sh, seed=7):
    cicek_tarlasi(sh, SATIR, -1000, 3400, seed=seed)

def on_cicekler(sh, t_ref, satirlar, seed=0):
    """satirlar: [(ekran_y, D, ekran_boy, ekran_ara)] — t_ref anındaki kamerayla ekranda yerleşen, mana bandının altındaki ön plan çiçekleri"""
    for j, (ey, D, boy, ara) in enumerate(satirlar):
        s = sh.matris(D, t_ref)[0]
        x0, y = authored(sh, D, -320, ey, t_ref)
        x1, _ = authored(sh, D, W + 320, ey, t_ref)
        cicek_tarlasi(sh, [(y, D, int(round(boy / (3.4 * s))), ara / s)], x0, x1, seed=seed + j)

# ================================================================ SAHNE 1 (0 – 8.2)
# güvercin yolları: (t0, t1, yol(u, i), ölçek, tohum, ters yön, gecikme) — bulut_yerlestir kuşların yolunu engel sayar
GUV1 = dict(t0=0.4, t1=4.4, yol=lambda u, i: (lerp(-160, 2700, u) - i * 44, 350 - i * 20 - 90 * u), sc=0.85, seed=3)   # kadraj dışından girer; selvi uçlarının üstünden geçer, kapı kadraja girmeden sağdan çıkar
GUV9 = dict(t0=72.5, t1=76.1, yol=lambda u, i: (lerp(2060, 900, u) + i * 100, 268 - i * 24 - 40 * u), sc=0.85, seed=9, flip=True)   # sağdaki boş gökten, Kubbe'nin aleminin üstünden sola

def sahne1():
    T0, T1 = 0.0, 8.2
    X0 = 420.5           # duruşta yüzü ile kemerin altın çizgisi arasında ~20 px mavi kalır (profil çizgiye değmez)
    def x_adam(t):
        if t <= 5.4: return X0 + 190 * t
        s = min(t - 5.4, 0.9)
        return X0 + 190 * 5.4 + 190 * (s - s * s / (2 * 0.9))
    def kam(t):
        u = yolculuk_u(t, 1.6, 5.4, 1.2, 2.0)
        cx = lerp(556, 1700, u) + 6 * yumusak_kalk(t - 5.0, 0.8)    # başta duvarın köşe kulesi tümüyle kadraj dışında (kenarda yarım kule kalmaz)
        z = 1.0 + 0.022 * t
        p = yolculuk_u(t, 6.3, 8.2, 0.7, 1.2)
        cx = lerp(cx, 1716, p); cy = lerp(950, 870, p); z = lerp(z, 1.46, p)
        return cx, cy, z
    sh = Sahne(T0, T1, kam, 'kapiya_yuruyus')
    kapi_dunyasi(sh, T0, bulut='k1')
    fg = adam()
    sh.katman(1000).ekle(fg.yuruyen(x_adam, y=G + 18, sc=ADAM_KAPI))
    # güvercinler: soldan sağa, bulutların altından
    kat = Dugum(); sh.katmanlar.insert(2, (1250, kat))      # gök ve bulutların hemen önü, kapının ardı
    guvercin_suru(kat, GUV1['t0'], GUV1['t1'], GUV1['yol'], n=3, sc=GUV1['sc'], seed=GUV1['seed'], flip=GUV1.get('flip', False), ara=GUV1.get('ara', 0.18))
    kapi_cicekleri(sh)
    olay(0.0, 'acilis', 'bahçe yolu, adam yürür', ana=False)
    olay(GUV1['t0'], 'guvercin', 'güvercinler')
    olay(1.6, 'yolculuk', 'kamera kapıya yolculuk')
    olay(6.3, 'itis', 'adam durur, kamera kilide iter')
    return sh

# ================================================================ SAHNE 2 (8.2 – 14.85) Ravza ve havuz
def sahne2():
    T0, T1 = 8.2, 14.85
    def kam(t):
        cx = lerp(500, 620, (t - T0) / 3.3); cy = 960; z = 1.16 - 0.15 * (t - T0) / 3.3
        u = yolculuk_u(t, 11.5, 14.6, 1.2, 1.9)
        return lerp(cx, 360, u), lerp(cy, 980, u), lerp(z, 1.10, u)      # bitişte Ravza'nın kaidesi sağda, dış selvi solda tümüyle kadrajda; minarenin alemi güvenli alanda (y≥290)
    sh = Sahne(T0, T1, kam, 'ravza_havuz')
    gok_katmani(sh, T0, 'd2')  # minare/alemle hiç kesişmez (cakisma.py)
    # uzak çayır ve alçak uzak selviler: bahçe duvarının ardında derinlik (Ravza'nın iki yanında)
    uzk = sh.katman(3000)
    uzk.ekle(Dugum(uzak_bant('2', -700, 1900, 884, 1012, seed=12)))
    for i, (x, h) in enumerate([(30, 74), (152, 88), (1066, 92)], 1):      # 152: minareye ve öndeki selviye değmez; bitişte sol kenarda yarım kalan ağaç yok
        uzk.ekle(Dugum(sp_selvi(h, 20, i % 4 + 30), x=x, y=902 + (i % 3) * 5, rot=salin(1.6, 3.2, i * 0.23)))
    # güvercinler (9.2; katman Ravza'dan ve havuz duvarından önce eklenir, yani onların ardında çizilir): bahçe duvarının ardından,
    # Ravza ile sağdaki selvinin arasındaki boşluktan havalanır, selviye değmeden ucunun ~90 px üstünden sağa süzülür.
    # Kubbenin ardından ya da minarenin önünden geçmezler; kuyruklar birbirine değmeyecek aralıkla gelirler.
    # Yol hafif kavislidir, gövde tırmanırken 62°'ye dek dikleşir; aralar eşit değildir (tek sıra asansör gibi durmaz).
    ucus = ucus_yolu([(866, 1090), (862, 940), (840, 805), (829, 670), (836, 530), (868, 400), (940, 300), (1070, 228), (1290, 195)])
    guvercin_suru(sh.katman(1000), 9.2, 12.0, lambda u, i: (ucus(u)[0] + (0, 10, -4)[i] * (1 - 0.6 * u), ucus(u)[1] - (0, 12, 26)[i] * u),
                  n=3, sc=0.9, seed=8, ara=(0.0, 0.42, 0.85), dik=62, uyum=0.86)
    rv = onbellek('r2_ravza2', lambda: parca(lambda k: ravza(k, 540, G, 1.0, True, seed=5), 180, 330, 900, G + 4, 1.6, (0, 0), 5))
    ana = sh.katman(1000)
    for x, h, sd in [(118, 610, 1), (925, 600, 2), (-60, 520, 3)]:      # üçüncüsü yolculukla kadraja girer; hiçbiri kenarda yarım kalmaz
        ana.ekle(Dugum(sp_selvi(h, 72, sd), x=x, y=G + 2, rot=salin(1.7, 3.5, sd * 0.3)))
    ana.ekle(Dugum(rv))
    def hv(k):
        p = yol([(-700, G - 2), (1800, G - 2), (1800, G + 40), (-700, G + 40)])
        k.beyaz_boya(p, 'yatay', vurus_w=5)
        k.altin(yol([(-700, G - 1.6), (1800, G - 1.6)], False), w=1.5)      # beyaz minare ile beyaz kenar taşını ayırır
        kirmizi_bant(k, -700, 1800, G + 26, 12, baklava=True)
        havuz(k, -700, G + 48, 1800, 1365)
        cimen_zemin(k, -700, 1365, 1800, 2500)
    hz = onbellek('r2_havuz2', lambda: parca(hv, -700, G - 4, 1800, 2500, 1.25, (0, 0), 9))
    sh.katman(1000).ekle(Dugum(hz))
    # havuzda dalga çizgileri (düşük karşıtlık, yavaş)
    r = np.random.default_rng(11)
    dalgalar = [(r.uniform(-500, 1600), r.uniform(1070, 1345), r.uniform(40, 110), r.uniform(4, 9), r.random()) for _ in range(46)]
    def dalga_ciz(cv, t, a):
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2, StrokeCap=skia.Paint.kRound_Cap)
        for (x, y, L, v, f) in dalgalar:
            ph = (t / 3.2 + f) % 1.0
            al = math.sin(math.pi * ph) ** 2
            p.setColor(skia.Color(190, 222, 230, int(70 * al * a)))
            xx = x + v * t
            q = skia.Path(); q.moveTo(xx - L / 2, y); q.quadTo(xx, y - 3, xx + L / 2, y)
            cv.drawPath(q, p)
    sh.katman(1000).ekle(Dugum(ciz=dalga_ciz))
    cicek_tarlasi(sh, [(y + 12, D, s, a) for (y, D, s, a) in SATIR], -900, 2000, seed=12)
    olay(8.2, 'kesme', 'Ravza ve havuz')
    olay(9.2, 'guvercin', 'güvercinler bahçeden havalanır')
    olay(11.5, 'yolculuk', 'kamera minareye (dellâl)')
    return sh

# ================================================================ SAHNE 3 (14.85 – 18.6) Mushaf
def sahne3():
    T0, T1 = 14.85, 18.6
    def kam(t):
        z0 = 1.0 + 0.04 * (t - T0)
        u = yolculuk_u(t, 16.2, 18.4, 0.9, 1.3)
        return 540, lerp(965, 912, u), lerp(z0, 1.25, u)      # bitişte pencerenin dış altın kemeri üst kenardan ~40 px aşağıda durur
    sh = Sahne(T0, T1, kam, 'mushaf')
    # pencereden görünen manzara (uzak)
    gk3 = sp_gok('r3_pencere2', -200, -60, 1300, 840, seed=37, res=1.0)      # tohum: pencerede asılı kumaş gibi okunan yatay koyu vuruş yok
    # kurdele göğün üstünde, gökle birlikte kayar (dururken arkasından gök akıyormuş gibi okunmaz)
    bl3 = onbellek('r3_bulut2', lambda: parca(lambda k: bulut(k, 0, 0, 126, t=11.5, seed=2), -110, -46, 110, 46, 2.0, (0, 0), 2))
    sh.katman(3400).ekle(Dugum(gk3, x=lambda t: GOK_V * (t - T0)), Dugum(bl3, x=lambda t: 482 + GOK_V * (t - T0), y=412))
    def manzara(k):
        ravza(k, 545, 740, 0.36, True, seed=3)
        acik_zemin(k, 100, 730, 980, 840)
    mz = onbellek('r3_manzara7', lambda: parca(manzara, 100, -40, 980, 840, 1.25, (0, 0), 2))
    mk = sh.katman(3000)
    mk.ekle(Dugum(mz))
    for j, (x, h) in enumerate([(250, 300), (330, 360), (760, 340), (840, 290)]):   # pencereden görünen selviler rüzgârla salınır
        mk.ekle(Dugum(sp_selvi(h, 46, int(x) % 4 + 20), x=x, y=752, rot=salin(1.6, 3.0 + 0.3 * j, 0.23 * j)))
    def duvar_ic(k):
        ic_duvar(k, -320, 1400, -320, G, 700)
        pencere_cerceve(k, 540, 640, 300, 420)
        k.sil(sivri_kemer(540, 640, 300, 420, 0.66))
    dw = onbellek('r3_duvar4', lambda: parca(duvar_ic, -320, -320, 1400, G + 4, 1.5, (0, 0), 4, perdah=0.007))      # perdah düşük: sıvada bulanık lekeler olmasın
    # pencere parmaklığı açıklık silindiği için ayrıca çizilir
    def parmaklik(k):
        ic = sivri_kemer(540, 640, 300, 420, 0.66)
        k.altin(ic, w=2.4)            # yalnız kemer çizgisi: dikey çubuk yok (bulut şeridiyle "+" kesişimi oluşturuyordu)
    pm = onbellek('r3_parmaklik3', lambda: parca(parmaklik, 380, 210, 700, 650, 2.0, (0, 0), 6))
    ana = sh.katman(1000)
    ana.ekle(Dugum(dw), Dugum(pm))
    hl = onbellek('r3_hali', lambda: parca(lambda k: hali(k, -320, 1400, G - 6, 2400, 1430), -320, G - 6, 1400, 2400, 1.25, (0, 0), 7))
    ana.ekle(Dugum(hl))
    def kursu_b(k):
        for c in (k.c, k.g):
            c.save(); c.translate(540, G + 4); c.scale(1.12, 1.12); c.translate(-540, -(G + 4))
        kursu_mushaf(k, 540, G + 4)
        k.c.restore(); k.g.restore()
    ks = onbellek('r3_kursu5', lambda: parca(kursu_b, 320, 620, 760, G + 8, 2.2, (0, 0), 8))
    ana.ekle(Dugum(ks, y=28))      # duvardan bir adım önde, halının üstünde: Mushaf'ın üstü ile kırmızı kuşak arasında çini alanı kalır
    # iki yanda çini vazo + laleler (salınır)
    def vazo(k):
        p = yumusak_yol([(-26, 0), (-34, -40), (-22, -78), (-14, -96), (-16, -112), (16, -112), (14, -96), (22, -78), (34, -40), (26, 0)], True, 0.4)
        k.beyaz_boya(p, 'dikey', vurus_w=2.4, golge=(-34, 34))
        for c in (k.c, k.g):
            c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True)     # şeritler gövdeden taşmaz
        for yy in (-50, -90):
            k.cizgi(yol([(-36, yy), (36, yy)], False), (61, 109, 181, 230), w=3)
        k.c.restore(); k.g.restore()
        for x in (-16, 0, 16):
            c = skia.Path(); c.addCircle(x, -66, 5); k.doldur(c, (61, 109, 181, 220))
            c2 = skia.Path(); c2.addCircle(x, -66, 2); k.doldur(c2, 'kirmizi')
        k.altin(p, w=1.2)
    vz = onbellek('r3_vazo2', lambda: parca(vazo, -40, -118, 40, 4, 2.5, (0, 0), 9))
    for i, vx in enumerate((180, 900)):
        for j, (dx, tur, s) in enumerate([(-10, 'lale', 18), (0, 'karanfil', 17), (11, 'lale', 18)]):
            ana.ekle(Dugum(sp_cicek(tur, s, j + i * 3), x=vx + dx, y=G - 108, rot=salin(2.8, 3.1 + j * 0.4, i * 0.3 + j * 0.2, (j - 1) * 9)))
        ana.ekle(Dugum(vz, x=vx, y=G + 2))
    olay(14.85, 'kesme', 'Mushaf, kürsü, pencere')
    olay(16.2, 'itis', 'kamera Mushaf\'a iter')
    return sh

# ================================================================ SAHNE 4 (18.6 – 22.9) güllü yolda yürüyüş
RV4 = dict(D=3000.0, x=735.0, y=820.0, s=0.60)   # uzakta, ufuktaki çayır bandının üstünde; kesmeden itibaren görünür
def kam4(t):
    u = yolculuk_u(t, 19.0, 22.9, 1.2, 1.4)
    return lerp(420, 1220, u) + 12 * (t - 18.6), 950, 1.04 + 0.022 * (t - 18.6)

def sahne4():
    T0, T1 = 18.6, 22.9
    x_adam = lambda t: 165 + 190 * (t - T0)            # sonda burnu ile minare arasında ~60 px kalır
    sh = Sahne(T0, T1, kam4, 'gullu_yol')
    gok_katmani(sh, T0, 'd4')
    uz = sh.katman(RV4['D'])
    uz.ekle(Dugum(uzak_bant('4', -700, 2000, RV4['y'] - 14, 1070, seed=6)))
    uz.ekle(Dugum(sp_ravza_uzak(), x=RV4['x'], y=RV4['y']))
    sv = sh.katman(1300)
    r = np.random.default_rng(4)
    # selvi yerleri ekranda hesaplandı: hiçbir anda Ravza'ya ya da adamın sarığına değmez, yavaş anlarda kenarda yarım kalmaz
    for i, (x, h) in enumerate([(30, 452), (1300, 446), (1482, 402)]):
        sv.ekle(Dugum(sp_selvi(h, 62, i), x=x, y=1000, rot=salin(1.7, 3.3, r.random())))
    ana = sh.katman(1000)
    for i, x in enumerate(np.arange(-400, 2700, 150)):
        ana.ekle(Dugum(sp_gul_cali(130, 86, (i % 4) + 10, n=5, s=17), x=x + r.normal(0, 10), y=G + 2, rot=salin(2.0, 3.3, r.random())))
    zm = zemin_sp('yol4', -700, 3000, G - 8, 2600, yol_ust=(G - 6, G + 44), res=1.25)
    ana.ekle(Dugum(zm))
    ana.ekle(adam().yuruyen(x_adam, y=G + 18))
    cicek_tarlasi(sh, SATIR, -800, 3300, seed=14, gul_orani=0.55)
    olay(18.6, 'kesme', 'güllü yolda yürüyüş')
    olay(19.0, 'yolculuk', 'kamera adamla kayar; uzakta Ravza')
    return sh

# ================================================================ SAHNE 5/6 dünyası: diz çökmüş adam, güller, uzakta Ravza
# Ravza uzak bir çayır bandının üstünde (D=1800): çitin ardında, ufka yakın; adamla aynı karede (iki kişilik plan).
RV5 = dict(D=1800.0, x=700.0, y=878.0, s=0.60)   # sağ uç arayüz şeridinin (sağdan 190 px) dışında
BANT5_UST = 866.0
MX5 = 290.0          # diz çökmüş adamın sırtı (yazar x)
GUL5 = [  # (t, x, s) — güller çitin önünde; kısa: başları Ravza'nın tabanının altında kalır
    (26.6, 600, 33),
    (29.1, 705, 30), (29.5, 792, 30),                          # 792: başı Ravza'nın kaidesine değmez, arada çayır kalır
    (34.47, 870, 31), (35.2, 1024, 33),                        # yolculukta, kadrajın içinde açılır (ikincisi "salavat"ta); 870: uzak selvinin gövdesi gülün tam üstüne oturmaz
    (22.9, 1095, 30), (22.9, 1194, 34),                        # yolun sonu: kadraja açık girer; aralarındaki selviye yaslanmaz
]
GUL6 = [(41.9, 525, 30)]

def kam5(t):
    T0 = 22.9
    a = yumusak_dur(t - T0, 4.9, 1.2) / 5.5                      # itme 27.8–29.0 arasında yumuşakça yavaş süzülmeye döner
    z = lerp(1.10, 1.23, a) + 0.012 * yumusak_kalk(t - 27.8, 1.2)
    cx = lerp(530, 595, a)                                       # yavaş yana süzülme (paralaks)
    cx = lerp(cx, cx + 15, smooth((t - 28.4) / 4.8))            # yola kayar; sarık arkası 33.7'ye dek kenardan ≥69 px içeride
    # yolculuk (33.7 → 36.9) yavaşlarken sürekli süzülme (18 px/sn, %3,5/sn) yumuşakça devreye girer: kamera hiç durup yeniden kalkmaz
    u = yolculuk_u(t, 33.7, 36.9, 1.2, 2.0)
    w = klamp((t - 34.9) / 2.0); e = 2.0 * (w ** 3 - w ** 4 / 2) + max(0.0, t - 36.9)      # hız rampasının integrali
    cx = lerp(cx, 868, u) + 18 * e; z = lerp(z, 1.525, u) + 0.035 * e
    return cx, 1000 - 92 / z, z

def kam6(t):
    T0 = 39.6
    a = (t - T0) / 5.6
    z = lerp(1.24, 1.42, a); cx = lerp(555, 600, a)
    v = yolculuk_u(t, 43.9, 45.2, 0.5, 0.8)      # kesmeye varmadan yavaşlayıp oturur
    cx = lerp(cx, 846, v)                        # bitişte sağdaki gül tümüyle kadrajda
    return cx, 1000 - 92 / z, z

def sp_ravza_uzak():
    return onbellek('ravza_uzak061', lambda: parca(lambda k: ravza(k, 0, 0, 0.60, True, seed=12), -200, -440, 180, 4, 1.6, (0, 0), 12))

def uzak_bant(ad, x0, x1, ust, alt, seed=5):
    def f(k):
        r = np.random.default_rng(seed)
        xs = np.linspace(x0, x1, 28)
        pts = [(x, ust + 5 * math.sin(x / 260 + 1.3) + 3 * math.sin(x / 97) + r.normal(0, 1.2)) for x in xs]
        p = yumusak_yol([(x0, alt)] + pts + [(x1, alt)], True, 0.35)
        k.boya(p, '#7EAB86', mod='yatay', vurus_w=10, sapma=0.05, yogunluk=2.0, uzunluk=(4, 9),
               koyu='#6C9B78', acik='#98BE9C', seyrek=0.06)
    return onbellek('bant2_' + ad, lambda: parca(f, x0, ust - 26, x1, alt, 1.25, (0, 0), seed))

def dunya5(sh, t0, guller, cek, gok='d5'):
    gok_katmani(sh, t0, gok)
    # uzak çayır bandı ve Ravza (çitin ardında, ufka yakın)
    uz = sh.katman(RV5['D'])
    uz.ekle(Dugum(uzak_bant('5', -900, 2700, BANT5_UST, 1130)))
    uz.ekle(Dugum(sp_ravza_uzak(), x=RV5['x'], y=RV5['y']))
    # Ravza'nın sağında, aynı uzak bantta selvi (örnek görseldeki gibi); hurma yok: tacı sağ kenarda gövdesiz kalıyor, öndeki selvinin
    # ardında ortalanıp selviden yaprak fışkırıyormuş gibi okunuyordu
    uz.ekle(Dugum(sp_selvi(330, 52, 2), x=RV5['x'] + 236, y=RV5['y'] + 4, rot=salin(1.5, 3.6, 0.4)))
    # yol sonundaki selvi: adamın planında kadraj dışında; yolculukla girer, iki gülün arasında durur
    sh.katman(1100).ekle(Dugum(sp_selvi(486, 66, 2), x=1136, y=1002, rot=salin(1.7, 3.4, 0.3)))
    ana = sh.katman(1000)
    x, i = -500.0, 0
    while x < 1960:                      # blok boyları ve araları farklı: karo dizisi gibi durmaz
        L = [172, 206, 158, 190, 224][i % 5]
        ana.ekle(Dugum(sp_cit(L, 64, i % 5 + 4), x=x, y=G + 4))
        x += L + [12, 9, 14, 10][i % 4]; i += 1
    zm = zemin_sp('cimen5', -800, 3300, G - 6, 2700, None, res=1.4)
    ana.ekle(Dugum(zm))
    # güller (çitin önünde, bandın üstünde)
    gk = sh.katman(990)
    for j, (t, x, s) in enumerate(guller):
        gul_acilisi(gk, t, x, G - 6, s=s, seed=j + 3, sapli=True)
    ana2 = sh.katman(1000)
    ana2.ekle(adam().diz_cokmus(MX5, y=G + 6, sc=1.3, cek=cek))
    cicek_tarlasi(sh, [(y + 50, D, s, a) for (y, D, s, a) in SATIR], -1000, 3500, seed=21)

def sahne5():
    T0, T1 = 22.9, 39.6
    sh = Sahne(T0, T1, kam5, 'diz_salavat')
    cek = cekis(list(np.arange(23.5, 39.6, 1.05)), 0.30)
    dunya5(sh, T0, GUL5, cek)
    cicek_tarlasi(sh, [(1362, 960, 22, 52)], -1000, 3500, seed=22)     # başları 1372 → 1543: mana bandının altında kalır
    olay(22.9, 'kesme', 'diz çökmüş adam, tesbih; uzakta Ravza')
    olay(26.0, 'ikincil', 'tesbih tanesi çekilir (döngü)', ana=False)
    olay(26.6, 'gul', 'ilk gül')
    olay(28.4, 'kayma', 'kamera yola kayar', ana=False)
    olay(29.1, 'gul', 'güller 2 adım')
    olay(30.0, 'ikincil', 'tesbih tanesi çekilir (döngü)', ana=False)
    olay(33.7, 'yolculuk', 'kamera yol boyunca Ravza\'ya; yolda iki gül açar')
    return sh

def sahne6():
    T0, T1 = 39.6, 45.2
    sh = Sahne(T0, T1, kam6, 'diz_yakin')
    cek = cekis(list(np.arange(23.5, 45.2, 1.05)), 0.30)
    dunya5(sh, T0, GUL5 + GUL6, cek, gok='d6')
    cicek_tarlasi(sh, [(1362, 960, 22, 52)], -1000, 3500, seed=22)     # sahne 5'teki sıranın aynısı: en uzaktaki sıra en küçük ve en sık
    guvercin_suru(sh.katman(1150), 40.3, 44.6, lambda u, i: (lerp(40, 1500, u) - i * 78, 490 + i * 20 - 90 * math.sin(math.pi * u)), n=3, sc=0.9, seed=5)   # kadraj dışından girer; minare aleminin ~125 px üstünden yay çizerek geçer
    olay(39.6, 'kesme', 'adama yakın plan; uzakta Ravza')
    olay(40.3, 'guvercin', 'güvercinler Ravza\'nın üstünden')
    olay(40.8, 'itis', 'kamera itişi', ana=False)
    olay(41.3, 'ikincil', 'tesbih tanesi çekilir (döngü)', ana=False)
    olay(41.9, 'gul', 'yanında gül açar')
    olay(43.9, 'kayma', 'kamera yola kayar')
    return sh

# ================================================================ SAHNE 7 (45.2 – 54.1) ümmet
def sahne7():
    T0, T1 = 45.2, 54.1
    def kam(t):
        u = yolculuk_u(t, 46.4, 54.9, 1.6, 3.6)
        z = lerp(1.0 + 0.04 * yumusak_dur(t - T0, 0.7, 1.0), 0.70, u)
        return 490 + 16 * (t - T0), 900, z
    sh = Sahne(T0, T1, kam, 'ummet')
    gok_katmani(sh, T0, 'd7')
    r = np.random.default_rng(15)
    pl = sh.katman(1300)
    for i, x in enumerate([-900, -620, -360, 1590, 1800, 2040]):      # sağdaki ilk hurma sahne bitene kadar kadraj dışında (kenarda yalnız yaprak ucu kalıyordu)
        pl.ekle(Dugum(sp_hurma(int(r.uniform(330, 390)), i % 3), x=x, y=962, rot=salin(2.2, 3.7, r.random())))
    sv = sh.katman(1080)
    for i, x in enumerate([-760, -480, 162, 932, 1560, 1840]):      # 162 ve 932: dipleri ümmetin sırasındaki boşluğa oturur
        sv.ekle(Dugum(sp_selvi(int(r.uniform(500, 580)), 70, i % 4), x=x, y=962, rot=salin(1.7, 3.4, r.random())))
    ana = sh.katman(1000)
    rv = onbellek('r7_ravza3', lambda: parca(lambda k: ravza(k, 0, 0, 0.92, True, seed=17), -310, -640, 300, 4, 1.4, (0, 0), 17))
    ana.ekle(Dugum(rv, x=540, y=962))
    zm = zemin_sp('cimen7b', -1700, 2800, 958, 3300, None, res=1.0, yama=[(610, 1826, 712, 1856, 28)])      # yama: ön sıradaki bir adamın ağzı hizasına gelen ince koyu vuruş
    ana.ekle(Dugum(zm))
    # oturan erkekler: hepsinin yüzü Ravza'ya dönük (x<540 sağa, x>540 sola bakar).
    # Ravza'nın iki yanında iki sıra küçük ümmet (D=1000 y=992, D=960 y=1004): odak bölgesinde, bandın üstünde kalır;
    # ön sıralar (D=850, 720) bandın altında, sahnenin önemsiz devamı.
    cek_genel = lambda f: (lambda t: 0.9 * t + f * 33)
    # Ravza'nın dibindeki iki sıra küçük ölçekte: diz çökmüş bir adam kaide katının yarısı kadar (dev görünmesin)
    # iki alt sıra aynı adımla (110) ve yarım adım kaydırılmış dizilir: başlar üst üste binmez.
    # x=0 ve x=990'da üst alt sırada boşluk bırakılır: güller orada, kimsenin kucağına düşmeden açar.
    # selvilerin dibinde de kimse oturmaz (gövde bir sarığın tepesinden yükseliyormuş gibi okunuyordu).
    GUL_YER7 = (0, 990)
    SELVI_YER7 = (165, 935)
    KENAR_YER7 = (-55, 1045)      # açılış kadrajının iki kenarında yarım kalan yerler boş bırakılır
    yerler = [(1000, 992, [(x, 0.20) for x in range(-660, 221, 110) if x not in GUL_YER7] +
                          [(x, 0.20) for x in range(880, 1761, 110) if x not in GUL_YER7]),
              (960, 1004, [(x, 0.22) for x in range(-605, 166, 110) if x not in SELVI_YER7 + KENAR_YER7] +
                          [(x, 0.22) for x in range(935, 1706, 110) if x not in SELVI_YER7 + KENAR_YER7]),
              # ön sıra: ilk kadrajda üç adam tam görünür, kenarda yarım kalan yok; çekiliş başlayınca öbürleri kenarlardan girer
              (850, 1668, [(148, 0.76), (478, 0.74), (808, 0.76), (1164, 0.74)]),      # çekiliş dururken kenarda yarım kalan adam yok: sıra kadrajın içinde biter
              (720, 2110, [(140, 0.86), (440, 0.88), (740, 0.86), (1040, 0.88), (1340, 0.86)])]
    n = 0
    katlar = {}
    for D, yy, lst in yerler:
        kat = katlar[D] = sh.katman(D)
        for (x, s) in lst:
            f = diger(n) if not (D == 850 and x == 148) else adam()
            dx = r.normal(0, 8)
            xx = x + (float(np.clip(dx, -6, 6)) if D > 900 else dx)   # arka alt sıralarda kayma sınırlı: yarım adım düzeni bozulmaz
            kat.ekle(f.diz_cokmus(xx, y=yy, sc=s, flip=bool(xx > 540), cek=cek_genel(r.random()), nefes_faz=r.random()))
            n += 1
    # gül açılışları (52.0, 4 adım): Ravza'nın iki yanındaki ümmetin arasında (odak bölgesi), birkaçı ön sıralarda
    adimlar = [52.0, 52.4, 52.8, 53.2]
    gyer = {960: [(-10, 0), (1000, 0), (18, 1), (972, 1)],   # arka sıralardaki boşluklarda (x=0, x=990; ekranda ~90 ve ~800)
            850: [(8, 1), (957, 2), (340, 3)],
            720: [(590, 2), (-10, 3)]}
    gboy = {960: 9, 850: 20, 720: 23}
    for D, lst in gyer.items():
        yy = dict((d, y) for d, y, _ in yerler)[D]
        for j, (x, a) in enumerate(lst):
            gul_acilisi(katlar[D], adimlar[a], x, yy - 2, s=gboy[D], seed=j + D, sapli=True)
    olay(45.2, 'kesme', 'Ravza bahçesi')
    olay(46.4, 'yolculuk', 'uzun geri çekiliş: etrafta oturan ümmet')
    olay(52.0, 'gul', 'aralarında güller 4 adım')
    return sh

# ================================================================ SAHNE 8 (54.1 – 65.9) diyar diyar
def sahne8():
    T0, T1 = 54.1, 65.9
    def kam(t):
        z0 = 1.0 + 0.036 * yumusak_dur(t - T0, 3.39, 1.0)
        u = yolculuk_u(t, 58.0, 66.7, 1.4, 3.6)
        z = lerp(z0, 0.74, u)
        return 480 + 18 * (t - T0), 965, z
    sh = Sahne(T0, T1, kam, 'diyarlar')
    gok_katmani(sh, T0, 'd8')
    def tepeler(k):
        for (x0, x1, by, h, rn) in [(-700, 500, 840, 150, 'dag2'), (300, 1800, 840, 170, 'dag'), (-400, 1300, 860, 110, 'dag3')]:
            pts = [(x0, by)] + [(x0 + (x1 - x0) * u, by - h * math.sin(math.pi * u) ** 0.8) for u in np.linspace(0.02, 0.98, 12)] + [(x1, by)]
            k.boya(yumusak_yol(pts, True, 0.4), rn, mod='yatay', vurus_w=9, sapma=0.05, yogunluk=1.8, uzunluk=(5, 10))
    tp = onbellek('r8_tepe16', lambda: parca(tepeler, -700, 600, 1800, 1000, 1.6, (0, 0), 3))
    sh.katman(3000).ekle(Dugum(tp))
    def sira(ad, x0, x1, by, s, seed, yer_alt, ravza_x=None, yesil='cimen'):
        def f(k):
            cimen_zemin(k, x0 - 60, by - 6, x1 + 60, yer_alt, renk=yesil)
            if ad == 'orta':   # üst kenar yumuşak: arkadaki sırayla arasında koyu kıl çizgisi kalmasın
                gs = skia.GradientShader.MakeLinear([skia.Point(0, by - 6), skia.Point(0, by + 16)],
                                                    [skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 0)])
                k.c.drawRect(skia.Rect(x0 - 70, by - 12, x1 + 70, by + 16), skia.Paint(Shader=gs, BlendMode=skia.BlendMode.kDstOut))
            if ravza_x is not None:
                ravza(k, ravza_x, by, 0.30, True, seed=31, hilal=1.6)
            xs = np.arange(x0, x1, 420 * s)
            for i, xx in enumerate(xs):
                if ravza_x is not None and abs(xx + 180 * s - ravza_x) < 260 * s: continue
                kasaba(k, xx, xx + 360 * s, by, s=s, seed=seed + i, cami=(i % 2 == 0), tepe_h=26,
                       kursun=('#5C7087', '#4A5D74') if ad == 'uzak' else ('kursun', 'kursun_koyu'))      # uzak kubbe arkasındaki dağın renginde kaybolmasın
        ust = by - max(220 * s + 40, 222 if ravza_x is not None else 0)      # minare ve kubbe alemi de kutunun içinde (minare 192 birim + pay)
        return onbellek('r8g_' + ad, lambda: parca(f, x0 - 60, ust, x1 + 60, yer_alt, 1.2, (0, 0), seed))
    uzak = sira('uzak', -500, 1600, 800, 0.5, 40, 1150, ravza_x=545)
    orta = sira('orta', -700, 1800, 990, 0.72, 60, 1330)
    gul_kat = {}                    # güllerin katmanı kendi sırasının hemen önünde: uzak güller orta sıranın ağaç ve minarelerinin ardında kalır
    sh.katman(2000).ekle(Dugum(uzak)); gul_kat[2000] = sh.katman(2000)
    sh.katman(1400).ekle(Dugum(orta)); gul_kat[1400] = sh.katman(1400)
    gl = onbellek('r8_gol4', lambda: parca(lambda k: gol(k, -1100, 1064, 2200, 1840), -1100, 1064, 2200, 1840, 1.0, (0, 0), 5))      # orta sıranın önünde üç sıra saplı güle yetecek çayır kalır
    sh.katman(1000).ekle(Dugum(gl))
    r = np.random.default_rng(17)
    dalgalar = [(r.uniform(-900, 2000), r.uniform(1092, 1560), r.uniform(40, 120), r.uniform(4, 9), r.random()) for _ in range(70)]
    def dalga_ciz(cv, t, a):
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2, StrokeCap=skia.Paint.kRound_Cap)
        for (x, y, L, v, f) in dalgalar:
            ph = (t / 3.4 + f) % 1.0
            p.setColor(skia.Color(190, 222, 230, int(64 * math.sin(math.pi * ph) ** 2 * a)))
            xx = x + v * t
            q = skia.Path(); q.moveTo(xx - L / 2, y); q.quadTo(xx, y - 3, xx + L / 2, y); cv.drawPath(q, p)
    sh.katman(1000).ekle(Dugum(ciz=dalga_ciz))
    yakin = sira('yakin', -918, 1982, 1690, 1.0, 80, 2800)      # sağdaki caminin minaresi ilk kareden itibaren tümüyle kadrajda
    sh.katman(800).ekle(Dugum(yakin)); gul_kat[800] = sh.katman(800)
    cicek_tarlasi(sh, [(2000, 720, 36, 94), (2222, 655, 40, 104)], -1300, 2500, seed=31)      # çekilişte bile ön sıranın başları arkadakinin saplarına değmez
    # ---- salavat gülleri: "hadsiz bir kesretle". Her sıranın evlerinin önündeki çayırda seyrek, kaydırmalı alt sıralar; hepsi saplıdır,
    # başları duvar diplerinin altında kalır. Bir kısmı kesmede zaten açıktır (önceki sahnede ümmetin güllerinin devamı);
    # ötekiler 6 adımda bütün çayıra, ikinci dalgada göl kıyısına ve yakın kıyıya yayılır. Kadraja sonradan girenler açık gelir.
    def serp(D, taban, siralar, ara, x0, x1, tohum, bas):
        """siralar: [(sap dibinin tabana uzaklığı, boy)] → [(D, x, y, boy)]; bas: başın sap dibinden yüksekliği (boy katı).
        Alt sıralar kaydırmalıdır; hiçbir baş ötekine ya da ötekinin sapına değmez (sığmayan gül yana kayar, yer yoksa konmaz)."""
        q = np.random.default_rng(tohum); out = []
        def uygun(x, y, s, g):
            m = max(s, g[3])
            return abs(x - g[1]) >= 0.95 * m and math.hypot(x - g[1], (y - bas * s) - (g[2] - bas * g[3])) >= 2.1 * m
        for j, (dy, s) in enumerate(siralar):
            for i in range(int((x1 - x0) / ara) + 1):
                bos, x, y = q.random() < 0.07, x0 + (i + j / len(siralar) + q.uniform(-0.2, 0.2)) * ara, taban + dy + q.uniform(-4, 4)
                if bos: continue                      # tarla gibi eksiksiz dizilmez
                for kay in (0, 0.1, -0.1, 0.2, -0.2, 0.3, -0.3):
                    if all(uygun(x + kay * ara, y, s, g) for g in out): out.append((D, x + kay * ara, y, s)); break
        return out
    def ekran_x(g, t): return sh.ekran(g[0], g[1], g[2], t)[0]
    def icinde(g, t, pay=24): return pay <= ekran_x(g, t) <= W - pay
    def sutunla(guller, t, n):
        """ekrandaki yerine göre n sütun; her sütun kendi içinde karışık"""
        q = np.random.default_rng(88); S_ = [[] for _ in range(n)]
        for g in guller: S_[min(n - 1, int(ekran_x(g, t) / W * n))].append(g)
        for c in S_: q.shuffle(c)
        return S_
    AC = {}                                   # gül → açılış anı (None: kesmede açık)
    orta_g = serp(1400, 990, [(33, 14), (47, 15), (61, 16)], 104, -160, 1440, 2, 1.5)
    dalga1 = serp(2000, 800, [(27, 11), (47, 12), (69, 13)], 92, -120, 1360, 1, 1.5) + [g for g in orta_g if g[3] < 16]
    kiyi = [g for g in orta_g if g[3] == 16]                                         # göl kıyısı
    yakin_g = serp(800, 1690, [(84, 22), (114, 24)], 114, -180, 1620, 4, 2.5)        # yakın kıyı
    for c, st in enumerate(sutunla([g for g in dalga1 if icinde(g, 55.8) and icinde(g, 58.0)], 57.0, 8)):
        acik = {next((g for g in st if g[0] == D), None) for D in (2000, 1400)}       # kesmede her sütunda bir uzak, bir orta gül açıktır
        for k, g in enumerate(g for g in st if g not in acik): AC[g] = 55.8 + 0.4 * ((k + c) % 6)
    for g in kiyi:
        if icinde(g, 61.5) and icinde(g, 62.0): AC[g] = 61.5
    for c, st in enumerate(sutunla([g for g in yakin_g if icinde(g, 61.9) and icinde(g, 63.2)], 62.5, 5)):
        for k, g in enumerate(st): AC[g] = 61.9 + 0.4 * ((k + c) % 4)
    for g in yakin_g:
        if g not in AC and icinde(g, 63.9): AC[g] = 63.9
    yakin_g = [g for g in yakin_g if g in AC or not any(icinde(g, t, -30) for t in np.arange(54.1, 63.9, 0.2))]      # yakın kıyı ikinci dalgaya dek boştur
    q = np.random.default_rng(5)
    for n, g in enumerate(dalga1 + kiyi + yakin_g):
        ta = AC.get(g); D, x, y, s = g
        gul_acilisi(gul_kat[D], -1.0 if ta is None else ta + q.uniform(0, 0.1), x, y, s=s, seed=n, sapli=(D == 800), kisa=(D != 800))
    sh.guller = [(g, AC.get(g)) for g in dalga1 + kiyi + yakin_g]
    olay(54.1, 'kesme', 'diyar diyar şehirler ve göl')
    olay(55.8, 'gul', 'evlerin önündeki bütün çayırda güller, 6 adım')
    olay(58.0, 'yolculuk', 'geri çekiliş')
    olay(61.5, 'gul', 'güller göl kıyısına ve yakın kıyıya yayılır, 5 adım')
    olay(63.9, 'gul', 'son güller', ana=False)
    return sh

# ================================================================ SAHNE 9 (65.9 – 74.4) hazine kapısı, vinç
def sahne9():
    T0, T1 = 65.9, 74.4
    # Başta Yeşil Kubbe taç kapının kulesinin ardında gizlidir (kapı kadrajın sağ yarısında);
    # vinç sağa ve yukarı süzülürken kule sola çekilir, Ravza kulenin sağında duvarın üstünde belirir.
    # Bitiş kadrajı: kapı x 58–532, tepesi ~y 480, duvar üstü ~820; Yeşil Kubbe ~450–820, sağ ucu arayüz şeridinin dışında (~890).
    # Yükseliş yana süzülmeden 0,35 sn geç başlar: Kubbe'nin alemi kapının yanından korniş bandının altında (~24 px) belirir, banda değmez.
    def kam(t):
        a = yumusak_dur(t - T0, 4.6, 1.0)          # yavaş itme vincin altında sürerken söner; görüntü hiç donmaz
        z = 1.0 + 0.034 * a; b = yumusak_kalk(t - 73.1, 0.8)
        u = yolculuk_u(t, 70.7, 73.5, 1.2, 1.6)
        v = yolculuk_u(t, 71.05, 73.675, 1.2, 1.6)
        return lerp(1475 + 6 * a, 1925, u) + 10 * b, lerp(960, 770, v), lerp(z, 1.04, u) + 0.025 * b
    sh = Sahne(T0, T1, kam, 'hazine_vinc')
    kapi_dunyasi(sh, T0, ic_ravza=True, bulut='k9', ic_ravza_yer=(705, 865))
    guvercin_suru(sh.katman(1600), GUV9['t0'], GUV9['t1'], GUV9['yol'], n=3, sc=GUV9['sc'], seed=GUV9['seed'], flip=GUV9.get('flip', False), ara=GUV9.get('ara', 0.18))
    kapi_cicekleri(sh, seed=8)
    olay(65.9, 'kesme', 'hazine kapısı')
    olay(70.7, 'yolculuk', 'kamera duvarın üstüne yükselir, içeride Yeşil Kubbe')
    olay(GUV9['t0'], 'guvercin', 'güvercinler')
    return sh

# ================================================================ SAHNE 10 (74.4 – 78.9) anahtar
ANAHTAR_ROT = 82.7      # anahtar dişleri kilit deliğine oturur (kol -62.7°, adam x=1570.6, ölçek ADAM_KAPI)
KOL_ACI = -62.7
DONUS = 5.4             # Besmele bitince anahtar kilitte döner: el bu kadar derece iner, anahtarın ucu delikte sabit kalır
def sahne10():
    T0, T1 = 74.4, 78.9
    def kam(t):
        return 1672, 806, 1.64 + 0.05 * (t - T0)      # kapı ve kilit itiş boyunca kadrajda; kilit ortaya yakın kalır
    sh = Sahne(T0, T1, kam, 'anahtar')
    kapi_dunyasi(sh, T0, bulut='k10', agacsiz=(1745, HURMA_X))
    fg = adam()
    donus = lambda t: yolculuk_u(t, 78.33, 78.76, 0.18, 0.22)
    kol = lambda t: KOL_ACI * yolculuk_u(t, 75.45, 76.15, 0.3, 0.4) + DONUS * donus(t)
    fig = fg.yuruyen(lambda t: 1570.6, y=G + 18, sc=ADAM_KAPI, kol_ac=kol)
    # anahtar: öndeki kolun elinde (kolun son çocuğu), kol yönünde
    kol_d = fig.cocuklar[-1]
    an = sp_anahtar()
    sar = Dugum(x=kol_d.x, y=kol_d.y, rot=kol_d.rot)
    DIS = np.array([53.0, 6.0])                       # anahtarın kilit deliğindeki noktası (dişler; anahtarın kendi koordinatı)
    def don(aci):
        c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci)); return np.array([[c, -s], [s, c]])
    delik = don(KOL_ACI) @ (np.array([11.0, 158.0]) + don(ANAHTAR_ROT) @ DIS)      # omuza göre sabit nokta
    def anahtar_durus(t):
        """(açı, boy oranı): el inerken dişler delikte kalır, anahtar delik çevresinde döner"""
        v = don(-(KOL_ACI + DONUS * donus(t))) @ delik - np.array([11.0, 158.0])
        return math.degrees(math.atan2(v[1], v[0]) - math.atan2(DIS[1], DIS[0])), float(np.hypot(*v) / np.hypot(*DIS))
    sar.ekle(Dugum(an, x=11, y=158, rot=lambda t: anahtar_durus(t)[0], sx=lambda t: anahtar_durus(t)[1], t0=75.3, sc=lambda t: pop(t, 75.3, 0.15, 0.12)))
    fig.cocuklar.insert(len(fig.cocuklar) - 1, sar)
    sh.katman(1000).ekle(fig)
    kapi_cicekleri(sh, seed=9)
    on_cicekler(sh, 76.6, [(1580, 820, 112, 96), (1790, 700, 138, 124)], seed=90)
    olay(74.4, 'kesme', 'kapıda adam')
    olay(75.3, 'anahtar', 'altın anahtar belirir')
    olay(75.45, 'kol', 'anahtar kilide uzanır', ana=False)
    olay(78.33, 'donus', 'Besmele bitince anahtar kilitte döner', ana=False)
    return sh

# ================================================================ SAHNE 11 (78.9 – 83.1) kapı açılır
def sahne11():
    T0, T1 = 78.9, 83.5
    def kam(t):
        return 1738 + 4 * (t - T0), 935, 1.02 + 0.04 * (t - T0)     # kapı ortada; sol köşe kulesi ilk kareden itibaren kadraj dışında
    ac = lambda t: yolculuk_u(t, 81.0, 81.85, 0.35, 0.5)
    def vinyet(kat):
        def f(k):
            gok(k, 1480, 520, 1920, 1000)
            ravza(k, 1700, 960, 0.42, False, seed=41)     # minaresiz: açılan kanadın dibinde ince minare şeridi kalmasın
            for x in (1560, 1840):
                selvi(k, x, 965, 250, 34, seed=int(x))
            cimen_zemin(k, 1480, 955, 1920, 1160)
            # bahçe yolu: Ravza'nın kaidesinden başlar, bize doğru hafif kavisle genişler; iki kenarı ince altın
            def kenar(sg):
                q = skia.Path(); q.moveTo(1700 + sg * 30, 954); q.cubicTo(1700 + sg * 34, 978, 1700 + sg * 44, 1002, 1700 + sg * 66, 1030)
                q.lineTo(1700 + sg * 150, 1160); return q
            p = skia.Path(kenar(1)); s_ = kenar(-1)
            p.lineTo(1550, 1160); p.lineTo(1634, 1030); p.cubicTo(1656, 1002, 1666, 978, 1670, 954); p.close()
            k.boya(p, 'toprak', mod='dikey', vurus_w=5, sapma=0.05, yogunluk=2.0, uzunluk=(2, 5), acik='#D8CBA4', koyu='#B9A87C', seyrek=0.08)
            k.altin(kenar(1), w=1.1); k.altin(s_, w=1.1)
            for i, (x, y) in enumerate([(1625, 1004), (1775, 1004)]):          # kanatların dibinde yarım gül kalmaz
                gul(k, x, y, 13, sapli=True, seed=i)
        v = onbellek('r11_vinyet6', lambda: parca(f, 1480, 520, 1920, 1160, 1.6, (1480, 520), 41))
        tr = 81.3
        ex, ey = sh.ekran(1000, 1480, 520, tr)
        ax, ay = authored(sh, 1600, ex, ey, tr)
        sc = sh.matris(1000, tr)[0] / sh.matris(1600, tr)[0]
        kat.ekle(Dugum(v, x=ax, y=ay, sc=sc))
    sh = Sahne(T0, T1, kam, 'kapi_acilir')
    kapi_dunyasi(sh, T0, vinyet=vinyet, kanat_acilis=ac, bulut='k11', agacsiz=(HURMA_X,))
    fg = adam()
    # tesbih düz beyaz duvarın önünde sarkar (1448'de kapının kırmızı şeridinin üstüne düşüyor, görünmüyordu)
    sh.katman(1000).ekle(fg.ayakta_tesbihli(1393, y=G + 18, sc=ADAM_KAPI, cek=cekis(list(np.arange(79.3, 83.2, 1.05)), 0.30)))
    gk = sh.katman(960)
    for j, (t, dx, y) in enumerate([(81.4, 124, 100), (81.8, 190, 110), (82.2, 256, 102)]):      # yolun çimen kenarında, kapının iki yanında çift çift
        for yon in (-1, 1):
            a = authored(sh, 960, *sh.ekran(1000, KX + yon * dx, G + y, 81.4), 81.4)
            gul_acilisi(gk, t, a[0], a[1], s=23, seed=2 * j + (yon > 0) + 50, sapli=True)
    kapi_cicekleri(sh, seed=10)
    olay(78.9, 'kesme', 'geniş plan, tesbihli adam')
    olay(79.9, 'ikincil', 'tesbih tanesi çekilir (döngü)', ana=False)
    olay(81.0, 'kapi', 'kapı açılır: güllü bahçe ve Yeşil Kubbe')
    olay(81.4, 'gul', 'kapının önünde güller 3 adım, çift çift (kapının bağlı parçası)', ana=False)
    return sh

SAHNELER = [sahne1, sahne2, sahne3, sahne4, sahne5, sahne6, sahne7, sahne8, sahne9, sahne10, sahne11]
