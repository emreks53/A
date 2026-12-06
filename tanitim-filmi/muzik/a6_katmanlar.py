"""a6_katmanlar.py  --  yorum A6'nin dort yeni katmani (bestele_a6.py kullanir; tek basina calismaz).

A5g'nin (filmdeki muzik) master ONCESI miksinin ustune, montajin kesmelerine oturan ve birbiri ardina giren dort katman:
  K1  ISILTI   12.5 s (olcu 6)   celesta (FR3: cekic gecisli); olcu 14'ten glockenspiel (bir oktav ustte). Her kesmede bir nota:
                                 logonun imza motifi (kok - besli - dokuzlu - uclu; logoda Mi4 Si4 Fa#5 Sol#5) her olcude o olcunun
                                 akoruna tasinir; 8. ve 16. olcuda son ses dortlu (temanin asili Mi'si). Olcu 23: varisa yukselen
                                 "roket" (Mi4 Si4 Mi5 | Fa#5 Si5 Re#6; yeden ses varista Mi'ye cozulur). 65 s'de logo ayni motifi calar.
  K2  TIMPANI  22.5 s (olcu 10)  akordlu timpani (kok / besli), 21.25 s'den Si2 uzerinde kresendo rulo ile girer (22.5 s'deki
                                 Do#3 vurusuna varir). Olcu basi kesmeleri; 14'ten 1. ve 3. vurus; 18'den her kesme.
                                 Bolum donuslerine (32.5 s, 42.5 s) onaltilik "hazirlik" (son vurusta dort vurus, kesmeye iner).
                                 Bas gecis notasinda basi izler; akor / bas degisiminde susturulur (pes bolgede surtunme yok).
  K3  OSTINATO 32.5 s (olcu 14)  spiccato yaylilar, onaltiliklar: tiz yaylilarin pedal sesi (Si4 / Do#5) + her kesmede bir oktav
                                 ustu (vurgu); yay isirigi. Gun dogumunda tutulan tiz yaylilar "kosmaya" baslar.
  K4  BAKIR    42.5 s (olcu 18)  trombon + korno, acik besli (kok - besli - oktav): olcu baslarinda ve yazi (motto) degisen
                                 kesmelerde marcato vurus; 41.25 s'den doruga ve 55.625 s'den son kesmeye (56.875 s) kabarma.
Kurallar (olcum dersleri ve iki inceleme turu): yeni notalar o perdede mikste zaten calan sesle AYNI YONDE eklenir (polarite
olculur); ayni oktavda tema ile ve yeni katmanlar arasinda ikili yok; pes bolgede uclu yok; sol / sag dengeli; varistan once
nefes (56.92 - 57.30 s, -8 dB) ve butun yeni katmanlar 57.42 s'de (60 ms) kapanir; olcu 18-23'te doruk, varisin anlik
seviyesini (A5g + katmanlar) en fazla ~0.4 LU gecer: 57.5 s'deki varis filmin dorugu olarak kalir."""
import os, json
import numpy as np
import scipy.signal as ss

SR, VURUS, OLCU = 48000, 30000, 120000
A6_MD5 = '08d27b7f3bdd47a45d3a34113a3a8caf'          # bestele_a6.py -> a6/muzik.wav (fluidsynth 2.3.4, numpy 2.5, scipy 1.18)
# kesmeler (kurgu.json'dan; kare = 1/24 s): 0..91. vuruslar, 1. ve 69. vurus HARIC (iki vurusluk cekimler), + iki ara kesme
KESMELER = sorted([b * VURUS for b in range(92) if b not in (1, 69)] + [1342 * 2000, 1358 * 2000])
MOTTO_VURUS = [0, 5, 7, 9, 13, 15, 18, 22, 25, 27, 30, 33, 36, 40, 44, 47, 51, 54, 58, 61, 64, 68, 70, 73, 77, 80, 83, 85, 88]
KAPAT = (57.42, 0.06)          # yeni katmanlar varistan hemen once kapanir (A5 girisi gibi)

_AD = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def nn(s):
    return 12 * (int(s[-1]) + 1) + _AD[s[:-1]]


def hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def db(v):
    return 10 ** (v / 20.0)


def ob(no, v=0.0):
    return (no - 1) * OLCU + int(round(v * VURUS))


# --- akor (olcu, vurus) ---------------------------------------------------------------------------------------------------
KOK = {'C#m': 'C#', 'A': 'A', 'E': 'E', 'E/G#': 'E', 'B': 'B', 'Bsus4': 'B'}
MINOR = {'C#m'}


def akor(A, no, v):
    a = A.AKOR[no]
    if a == 'Bsus4>B':
        return 'Bsus4' if v < 2 else 'B'
    return a


# ============================================================================================================================
# K1  ISILTI: imza motifi (kok, besli, dokuzlu, uclu) her kesmede
# ============================================================================================================================
#   olcu -> motifin kok perdesi (celesta); glockenspiel olcu 14'ten bir oktav ustte
K1_KOK = {6: 'E5', 7: 'E5', 8: 'B4', 9: 'B4', 10: 'C#5', 11: 'C#5', 12: 'A4', 13: 'A4',
          14: 'E5', 15: 'E5', 16: 'B4', 17: 'B4', 18: 'C#5', 19: 'A4', 20: 'E5', 21: 'B4', 22: 'A4'}
# olcu 23 (Bsus4 -> B): yukselen "roket". Bsus4 yarisinda yalnizca Mi / Si (temanin asili Mi'siyle birlik), B yarisinda
# Fa# - Si - Re#: yeden sese (Re#6) cikar, temanin Re#6'si ve giris arpejinin tepesiyle bulusur, varista Mi6'ya cozulur.
# Ara kesmeler (55.917 / 56.583 s) onaltilik izgarasindan 20.8 ms (yarim kare) uzakta; A5g motoru ve K3 izgarada calar:
# roketin o iki vurusu izgarada (1.5 / 2.5. vurus) -> katmanlar arasinda flam yok, goruntuye uzaklik yarim kare.
K1_SON = [(0.0, 'E4'), (1.0, 'B4'), (1.5, 'E5'), (2.0, 'F#5'), (2.5, 'B5'), (3.0, 'D#6')]
K1_SON_TEPE_DB = 3.0           # roketin son sesi temanin Re#6'siyla ayni fazda toplanir: 3 dB tepe payi
K1_ASILI = (8, 16)             # tema 4. vurusta Mi'de (A5g bu vuruslarda Re#'i bilerek calmaz): motifin son sesi dortlu (Mi)
#                  1     2     3     4     5     6     7     8     9    10    11    12    13    14    15    16    17    18    19    20    21    22    23
K1_DB = [None] * 5 + [-7.0, -6.0, -5.5, -5.0, -3.5, -3.0, -3.0, -2.5, -0.5, 0.0, 0.0, 0.5, 1.0, 1.0, 1.5, 1.5, 2.0, 2.5]
K1_GLOCK_DB = -4.0             # glockenspiel celestaya gore (olcu 14-17); dorukta -2
K1_CEL_TAU, K1_GLK_TAU = 0.55, 0.75
GLK_ALT = 79                   # glockenspiel'in en pes sesi (Sol5); altindaki roket notasinda glockenspiel calmaz


def k1_notalar(A):
    """-> [(t0 ornek, midi, rol, olcu, vurus)]  rol: 'kok', 'besli', 'dokuz', 'uclu' (+ '_ikili' olcu 18'in ilk vurusu)"""
    out = []
    for no in range(6, 23):
        k = nn(K1_KOK[no])
        uc = 3 if A.AKOR[no] in MINOR else 4
        motif = [(0, k, 'kok'), (1, k + 7, 'besli'), (2, k + 14, 'dokuz'), (3, k + 12 + uc, 'uclu')]
        if no == 18:     # 69. vurusta kesme yok: kok + besli birlikte (acik besli), sonra dokuzlu, uclu
            motif = [(0, k, 'kok'), (0, k + 7, 'besli'), (2, k + 14, 'dokuz'), (3, k + 12 + uc, 'uclu')]
        if no in K1_ASILI:
            motif[3] = (3, k + 12 + 5, 'asili')
        for (v, m, rol) in motif:
            out.append((ob(no, v), m, rol, no, v))
    for (v, s) in K1_SON:
        out.append((ob(23, 0) + int(round(v * VURUS)), nn(s), 'son', 23, v))
    return out


# ============================================================================================================================
# K2  TIMPANI
# ============================================================================================================================
TIMP = {'C#m': ('C#3', 'G#2'), 'A': ('A2', 'E2'), 'E': ('E2', 'B2'), 'E/G#': ('G#2', 'E3'), 'B': ('B2', 'F#2'), 'Bsus4': ('B2', 'F#2')}
# E/G#: Si2, basin Sol#2'sinin pes uclusu olurdu (A5g bu olcude derin besliyi bile susturur) -> Mi3 (Sol#2 ustunde altili)


def bas_at(A, t):
    """A5g bas cizgisinin (BAS1) t anindaki notasi"""
    for (no, v0, sv, ad) in A.BAS1:
        if ob(no, v0) <= t < ob(no, v0 + sv):
            return nn(ad)
    return None


def uyumsuz(m, b):
    """pes bolgede (timpani - bas) yan yana cinlamamasi gereken aralik: ikili, uclu (4 yarim sese kadar), triton, yedili"""
    return m != b and (abs(m - b) <= 4 or (m - b) % 12 in (1, 2, 6, 10, 11))


def k2_sustur(A, t0, m):
    """timpani notasinin susturulacagi an (ornek): akor degisiminde perde yeni akorun timpani sesi degilse, ya da bas uyumsuz
    bir notaya gecerse (timpanici elle susturur)"""
    adaylar = []
    for c in [ob(no) for no in range(2, 25)] + [ob(23, 2)]:
        if c > t0:
            no = c // OLCU + 1
            v = (c - (no - 1) * OLCU) / VURUS
            if no <= 23 and m % 12 not in {nn(x) % 12 for x in TIMP[akor(A, no, v)]}:
                adaylar.append(c)
    for (no, v0, sv, ad) in A.BAS1:
        c = ob(no, v0)
        if c > t0 and uyumsuz(m, nn(ad)):
            adaylar.append(c)
    return min(adaylar) if adaylar else None


def sustur(s, j0, nd):
    """s'yi j0 orneginde baslayan nd ornekluk kosinus ile susturur"""
    n = s.shape[-1]
    if j0 >= n:
        return s
    j0 = max(1, j0)
    e = np.zeros(n)
    e[:j0] = 1.0
    k = min(nd, n - j0)
    e[j0:j0 + k] = 0.5 + 0.5 * np.cos(np.pi * np.arange(k) / nd)
    return s * e
#   (vurus, 'k' kok / 'b' besli, dB)
K2_DESEN = {
    'a0':  [(0, 'k', 3.0), (2, 'b', -5.0)],                                                       # olcu 10: giris vurusu (rulonun hedefi)
    'a':   [(0, 'k', 0.0), (2, 'b', -5.0)],                                                       # olcu 11-12
    'a_h': [(0, 'k', 0.0), (2, 'b', -8.0), (3, 'k', -11.0), (3.25, 'b', -10.0), (3.5, 'k', -8.0), (3.75, 'b', -5.5)],   # 13: gun dogumuna hazirlik
    'b':   [(0, 'k', 1.5), (2, 'b', -3.0), (3, 'k', -6.0), (3.5, 'b', -7.0)],                     # olcu 14-16
    'b_h': [(0, 'k', 1.5), (2, 'b', -5.0), (3, 'k', -7.5), (3.25, 'b', -6.5), (3.5, 'k', -5.0), (3.75, 'b', -3.0)],      # 17: doruga hazirlik
    'c':   [(0, 'k', 3.0), (1, 'b', -4.5), (2, 'k', -1.5), (3, 'b', -3.5), (3.75, 'b', -7.0)],    # olcu 18-22 (her kesme)
}
K2_PLAN = {10: 'a0', 11: 'a', 12: 'a', 13: 'a_h', 14: 'b', 15: 'b', 16: 'b', 17: 'b_h', 18: 'c', 19: 'c', 20: 'c', 21: 'c', 22: 'c'}
K2_SON = [(0.0, 'k', -2.5), (1.0, 'b', -3.0), (1.5, 'k', -2.0), (2.0, 'b', -1.0), (2.5, 'k', -0.5), (3.0, 'b', 0.5)]   # roketle ayni izgara
#                  1     2     3     4     5     6     7     8     9    10    11    12    13    14    15    16    17    18    19    20    21    22    23
K2_DB = [None] * 8 + [-3.0, -3.0, -3.0, -2.5, -2.5, 0.5, 0.5, 1.0, 1.0, 0.5, 0.5, 1.0, 1.0, 1.5, 2.0]
# giris rulosu: olcu 9'un 3. vurusundan 32'liklerle Si2 (bas Si2'de), -16 dB -> -3 dB kresendo; 22.5 s'deki Do#3 vurusuna varir
K2_RULO = (9, 2.0, 4.0, 'B2', -16.0, -3.0)
K2_MOTTO_DB = 2.0               # yazi degisen kesmede vurgu
K2_TAU = 0.9


def k2_notalar(A):
    out = []
    for no, d in K2_PLAN.items():
        for (v, kb, dd) in K2_DESEN[d]:
            t0 = ob(no, v)
            if abs(v - round(v)) < 1e-6 and t0 not in KESMELER:
                continue                                 # kesmesiz vurus (69. vurus) atlanir
            a = akor(A, no, v)
            m = nn(TIMP[a][0 if kb == 'k' else 1])
            b = bas_at(A, t0)
            if b is not None and 1 <= abs(m - b) <= 4:
                m = b                                    # bas gecis notasindayken (15/3 Sol#2, 18/3 Si2) timpani basi izler
            out.append((t0, m, dd, no, v))
    no_, v0_, v1_, ad_, d0_, d1_ = K2_RULO
    nr = int(round((v1_ - v0_) * 8))
    rs = np.random.RandomState(7)
    for i in range(nr):
        v = v0_ + i / 8.0
        u = i / max(1, nr - 1)
        out.append((ob(no_, v) + int(rs.randint(-90, 91)), nn(ad_), d0_ + (d1_ - d0_) * u ** 1.5 + rs.uniform(-0.8, 0.8) - (0.7 if i % 2 else 0.0), no_, v))
    for (v, kb, dd) in K2_SON:
        a = akor(A, 23, v)
        out.append((ob(23, 0) + int(round(v * VURUS)), nn(TIMP[a][0 if kb == 'k' else 1]), dd, 23, v))
    return out


# ============================================================================================================================
# K3  OSTINATO (spiccato yaylilar)
# ============================================================================================================================
K3_PEDAL = {14: 'B4', 15: 'B4', 16: 'B4', 17: 'B4', 18: 'C#5', 19: 'C#5', 20: 'B4', 21: 'B4', 22: 'C#5', 23: 'B4'}
K3_DESEN = {14: 'UPPP', 15: 'UPPP', 16: 'UPPP', 17: 'UPPP', 18: 'UPUP', 19: 'UPUP', 20: 'UPUP', 21: 'UPUP', 22: 'UPUP', 23: 'UPUP'}
#                  1     2     3     4     5     6     7     8     9    10    11    12    13    14    15    16    17    18    19    20    21    22    23
K3_DB = [None] * 13 + [-6.0, -4.5, -3.0, -2.0, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5]
K3_VURGU_DB = 4.5               # kesmedeki (vurustaki) ust oktav notasi
K3_U_DB = 1.5                   # vurus disindaki ust oktav notalari
K3_TAU = (0.11, 0.065)          # vurgu, oteki notalar (s)


def tema_sesleri(A, no, v):
    """(olcu, vurus) aninda calan tema sesleri (butun oktavlariyla)"""
    out = []

    def tara(liste, oktavlar):
        for (n0, v0, sv, ad) in liste:
            if n0 == no and v0 <= v + 1e-9 < v0 + sv:
                out.extend(nn(ad) + 12 * o for o in oktavlar)
    if 6 <= no <= 9:
        tara(A.TEMA_PARCA, [0])
    elif 10 <= no <= 13:
        tara(A.TEMA, [0])
    elif 14 <= no <= 17:
        tara(A.TEMA, [0, 1])
    elif no >= 18:
        tara(A.TEMA_DORUK, [0, -1])
    return out


def ikili_mi(m, sesler):
    return any(abs(m - s) in (1, 2) for s in sesler)


def k1_cinlayan(n1, t0, pencere=0.6):
    """t0 aninda (son `pencere` s icinde vurulmus) cinlayan isilti notalari: celesta + (olcu 14'ten) glockenspiel"""
    out = []
    for (t, m, rol, no, v) in n1:
        if t <= t0 < t + int(pencere * SR):
            out.append(m)
            if no >= 14:
                out.append(m + 12)
    return out


def k3_notalar(A):
    out = []
    n1 = k1_notalar(A)
    for no in range(14, 24):
        L = nn(K3_PEDAL[no])
        for i in range(16):
            v = i / 4.0
            t0 = ob(no, v)
            if no == 23 and t0 >= ob(23, 3.75):
                break
            rol = K3_DESEN[no][i % 4]
            a = akor(A, no, v)
            # kacinilacak sesler: tema + o anda cinlayan isilti notalari (isiltinin dokuzlusuyla ayni anda kok vurulmasin)
            ts = tema_sesleri(A, no, v) + k1_cinlayan(n1, t0)
            kok = _AD[KOK[a]]
            pcs = {kok, (kok + 7) % 12, (kok + (3 if a in MINOR else 4)) % 12}
            if rol == 'U':
                # ust ses: pedalin oktavi; ayni oktavda ikili olursa akorun baska bir sesi (en yakin)
                m = L + 12
                if ikili_mi(m, ts):
                    aday = [x for x in range(L + 3, L + 17) if x % 12 in pcs and not ikili_mi(x, ts)]
                    aday.sort(key=lambda x: abs(x - (L + 12)))
                    m = aday[0] if aday else L
                out.append((t0, m, 'vurgu' if i % 4 == 0 else 'ust', no, v))
            else:
                m = L
                if ikili_mi(m, ts):                  # pedal temanin gecis notasina (19/3, 22/3: Si4) ayni oktavda surtunmesin
                    aday = [x for x in range(L - 5, L + 6) if x % 12 in pcs and not ikili_mi(x, ts)]
                    aday.sort(key=lambda x: (abs(x - L), -x))
                    m = aday[0] if aday else L
                out.append((t0, m, 'pedal', no, v))
    return out


# ============================================================================================================================
# K4  BAKIR (trombon + korno)
# ============================================================================================================================
BAKIR = {'C#m': ('C#3 G#3', 'C#4'), 'A': ('A2 E3', 'A3'), 'E/G#': ('G#2 E3', 'B3'), 'B': ('B2 F#3', 'B3 F#4'),
         'Bsus4': ('B2 F#3', 'B3 E4')}
#   (olcu, vurus, tur, dB): 'buyuk' = olcu basi, 'motto' = yazi degisen kesme
K4_VURUS = [(18, 0, 'buyuk', 2.0), (18, 2, 'motto', -1.0), (19, 0, 'buyuk', 0.0), (19, 1, 'motto', -1.5),
            (20, 0, 'buyuk', 0.5), (20, 1, 'motto', -1.0), (21, 0, 'buyuk', 1.0), (21, 3, 'motto', -0.5),
            (22, 0, 'buyuk', 1.0), (22, 1, 'motto', -0.5), (23, 0, 'buyuk', 1.5)]
# (baslangic olcu, vurus, bitis olcu, vurus, akor, dB).  Varisa giden kabarma bir vurus once (56.875 s'deki son kesmede) doruga
# varir: varistan onceki 0.6 s "nefes" (VARIS_NEFES) bosalir, 57.5 s'deki vurus filmin en yuksek ani olarak kalir.
K4_KABARMA = [(17, 2.0, 18, 0.0, 'B', -1.0), (23, 1.0, 23, 3.0, 'B', 1.0)]
K4_TAU = {'buyuk': 0.42, 'motto': 0.30}


def k4_notalar(A):
    out = []
    for (no, v, tur, d) in K4_VURUS:
        a = akor(A, no, v)
        trb, hrn = BAKIR[a]
        ts = tema_sesleri(A, no, v)
        for s in trb.split():
            m = nn(s)
            if tur == 'motto' and ikili_mi(m, ts):
                continue                                 # temanin gecis notasina surtunen besli dusurulur
            out.append(('trb', ob(no, v), m, tur, d))
        for s in hrn.split():
            m = nn(s)
            if ikili_mi(m, ts):
                continue
            out.append(('hrn', ob(no, v), m, tur, d))
    return out


# ============================================================================================================================
# ses bankasi (A5g'nin Calgi sinifiyla ayni yontem; akort duzeltmesi siniri ayarlanabilir)
# ============================================================================================================================
class Banka:
    def __init__(self, A, sf2, banka, prog, tur, kuyruk, mono, genislik, kirp=25.0):
        self.A, self.sf2, self.banka, self.prog, self.tur = A, sf2, banka, prog, tur
        self.kuyruk, self.mono, self.genislik, self.kirp = kuyruk, mono, genislik, kirp
        self.istek, self.nota, self.sent = {}, {}, {}

    def iste(self, midi, hiz, sure):
        k = (int(midi), int(hiz))
        self.istek[k] = max(self.istek.get(k, 0.0), float(sure))

    def hazirla(self):
        A = self.A
        ana = sorted(self.istek)
        kal = A._fs_bas(self.sf2, self.banka, self.prog, [(p, v, 2.6) for (p, v) in ana], self.kuyruk)
        sent = []
        for (p, v), x in zip(ana, kal):
            m = x.mean(axis=0)
            if self.tur == 'sus':
                c = A._sent_olc(m[int(0.5 * SR):int(2.5 * SR)], p)
            else:
                c = A._sent_olc(m[int(0.03 * SR):int(1.2 * SR)], p, harmonikler=(1,))
            sent.append(float(np.clip(c, -self.kirp, self.kirp)))
        notalar = [(p, v, round(self.istek[(p, v)] + 0.05, 2)) for (p, v) in ana]
        ham = A._fs_bas(self.sf2, self.banka, self.prog, notalar, self.kuyruk, egim=sent)
        for (p, v), x, c in zip(ana, ham, sent):
            if self.mono:
                m = x.mean(axis=0)
                x = np.vstack([m, m])
            else:
                mid = (x[0] + x[1]) / 2
                gl, gr = np.sqrt(np.mean(x[0] ** 2) + 1e-20), np.sqrt(np.mean(x[1] ** 2) + 1e-20)
                yan = (x[0] / gl - x[1] / gr) * 0.5 * np.sqrt(gl * gr)
                x = np.vstack([mid + self.genislik * yan, mid - self.genislik * yan])
            if self.tur == 'sus':
                seg = x[:, int(0.4 * SR):int(min(2.0, self.istek[(p, v)]) * SR)]
            else:
                seg = x[:, :int(0.4 * SR)]
            rms = np.sqrt(np.mean(seg ** 2) + 1e-20)
            self.nota[(p, v)] = x * (0.1 / rms)
            self.sent[(p, v)] = c

    def al(self, midi, hiz):
        return self.nota[(int(midi), int(hiz))]


def zarf(n, atak, birak):
    e = np.ones(n)
    na = max(2, min(int(atak * SR), n // 2))
    nb = max(2, min(int(birak * SR), n - na))
    e[:na] = 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    e[n - nb:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(nb) + 1) / nb)
    return e


def olcu_egri(liste, N):
    """olcu basina dB listesi (None = sessiz) -> ornek basina carpan: olcu ortalarinda verilen degerler arasi dogrusal dB;
    katman girdigi olcunun BASINDAN itibaren o olcunun degerinde (giris notasi tam seviyede), sustugu olcunun basinda kesilir."""
    x, y = [], []
    for i, v in enumerate(liste):
        onceki = liste[i - 1] if i > 0 else None
        if v is not None and onceki is None:
            x += [i * OLCU - 1, i * OLCU]
            y += [-120.0, v]
        if v is None and onceki is not None:
            x += [i * OLCU - 1, i * OLCU]
            y += [onceki, -120.0]
        x.append((i + 0.5) * OLCU)
        y.append(-120.0 if v is None else v)
    return db(np.interp(np.arange(N), x, y))


class Yerlestirici:
    """Notalari (2, N) kanala ekler; polarite, o perdede mikste o ana kadar calan sesle ayni yonde secilir."""

    def __init__(self, A, ref):
        self.A, self.ref = A, ref               # ref: mono, master oncesi (taban + o ana kadar eklenen yeni katmanlar)
        self.cevrilen = 0
        self.toplam = 0
        self.girisim = []

    def ekle(self, x, t0, sig, f0, pan=0.0, kaz=1.0, pencere=0.060):
        N = x.shape[1]
        if sig.ndim == 1:
            sig = np.vstack([sig, sig]) * 0.7071
        n = min(sig.shape[1], N - t0)
        if n <= 0:
            return
        sig = sig[:, :n] * kaz
        w = min(n, int(pencere * SR))
        mono = sig.mean(axis=0)
        fr, ar = self.A.faz_olc(self.ref, t0, f0, w)
        fy, ay = self.A.faz_olc(mono, 0, f0, w)
        self.toplam += 1
        if ar > 0.03 * ay and np.cos(fr - fy) < 0.0:
            sig = -sig
            self.cevrilen += 1
            fy = fy + np.pi
        if ar > 0.1 * ay:                     # bu notanin, o perdede zaten calanla toplami (1 = guc toplami; < 1 = goturme)
            self.girisim.append(10 * np.log10((ar ** 2 + ay ** 2 + 2 * ar * ay * np.cos(fr - fy)) / (ar ** 2 + ay ** 2)))
        th = (pan + 1) * np.pi / 4
        gl, gr = np.cos(th) * np.sqrt(2), np.sin(th) * np.sqrt(2)
        x[0, t0:t0 + n] += gl * sig[0]
        x[1, t0:t0 + n] += gr * sig[1]
        self.ref[t0:t0 + n] += 0.5 * (gl * sig[0] + gr * sig[1])


def tepe_sinirla(x, tavan):
    """A5g'nin emniyet sinirlayicisiyla ayni yapi (6 ms ileri bakis, Hann yumusatma); katmanin kendi tepeleri icin."""
    from scipy.ndimage import minimum_filter1d
    tepe = np.max(np.abs(x), axis=0)
    gerek = np.minimum(1.0, tavan / np.maximum(tepe, 1e-12))
    w = int(0.006 * SR)
    g = minimum_filter1d(gerek, size=2 * w + 1, mode='nearest')
    win = np.hanning(2 * w + 1)
    g = np.convolve(np.pad(g, w, mode='edge'), win / win.sum(), mode='valid')
    g = np.minimum(g, gerek)
    return x * g[None, :], float(20 * np.log10(g.min())), float(np.mean(g[tepe > 1e-6] < 0.989)) if np.any(tepe > 1e-6) else 0.0


def f0_olc(m, f, a=0.0, b=0.3):
    """m[a:b] icinde f'nin +-80 sent cevresindeki en guclu tepe (parabolik ara degerleme) -> Hz (bulunamazsa f)"""
    seg = m[int(a * SR):int(b * SR)]
    if len(seg) < 512:
        return f
    nf = 1 << 17
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), nf))
    fr = np.fft.rfftfreq(nf, 1.0 / SR)
    bnt = (fr > f * 2 ** (-80 / 1200.0)) & (fr < f * 2 ** (80 / 1200.0))
    if bnt.sum() < 3 or S[bnt].max() < 0.02 * S.max():
        return f
    j = int(np.argmax(np.where(bnt, S, 0.0)))
    y0, y1, y2 = np.log(S[j - 1] + 1e-20), np.log(S[j] + 1e-20), np.log(S[j + 1] + 1e-20)
    p = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
    return (j + p) * SR / nf


def perde_duzelt(sig, f_hedef, a=0.0, b=0.3):
    """Notanin duyulan bolumunde (a-b s) olculen perdeyi f_hedef'e getirir (FFT ile yeniden ornekleme; sure de ayni oranda degisir)."""
    m = sig if sig.ndim == 1 else sig.mean(axis=0)
    fo = f0_olc(m, f_hedef, a, b)
    r = f_hedef / fo
    if abs(1200 * np.log2(r)) < 1.0:
        return sig, 0.0
    n = sig.shape[-1]
    n2 = int(round(n / r))
    return ss.resample(sig, n2, axis=-1), 1200 * np.log2(r)


def atak_ani(sig, oran=0.5, ust=0.15):
    """Ornegin genlik zarfinin (2 ms RMS) ilk `ust` saniyedeki tepesinin `oran` katina ilk ulastigi an (ornek): duyulan baslangic."""
    m = sig if sig.ndim == 1 else sig.mean(axis=0)
    m = m[:int(ust * SR)]
    env = np.sqrt(np.convolve(m ** 2, np.ones(96) / 96, 'same'))
    return int(np.argmax(env >= oran * env.max()))


def alcak(sig, fc, derece=2):
    return ss.sosfilt(ss.butter(derece, fc, 'low', fs=SR, output='sos'), sig, axis=-1)


def k_duzey(A, x, a, b):
    y = A.k_agirlik(x[:, int(a * SR):int(b * SR)])
    return -0.691 + 10 * np.log10(np.mean(y ** 2) * 2 + 1e-20)


def isirik(sig, kaz_db, tau, fc):
    """nota basinda tiz bolge (fc ustu, 2. derece) kaz_db kadar acik, tau ile kapanir (A5g'nin cello 'isirigi' gibi): yayin
    tele degme ani.  Ayni isaretin yuksek geciren kopyasi eklenir; temel ve alt armonikler degismez."""
    n = sig.shape[-1]
    hp = ss.sosfilt(ss.butter(2, fc, 'high', fs=SR, output='sos'), sig, axis=-1)
    g = (db(kaz_db) - 1.0) * np.exp(-np.arange(n) / SR / tau)
    return sig + hp * g


def centik_15(s, f):
    """timpani orneginin 1.5x civarindaki kismi sesini (olculen tepe, 1.45-1.56 f; besli notada akorun 9'lusu, sonumde temelden
    gur) sifir fazli centikle bastirir."""
    m = s if s.ndim == 1 else s.mean(axis=0)
    seg = m[int(0.03 * SR):int(0.50 * SR)]
    nf = 1 << 17
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), nf))
    fr = np.fft.rfftfreq(nf, 1.0 / SR)
    b = (fr > 1.45 * f) & (fr < 1.56 * f)
    fp = fr[int(np.argmax(np.where(b, S, 0.0)))]
    bb, aa = ss.iirnotch(fp, 5.0, fs=SR)
    return ss.filtfilt(bb, aa, s, axis=-1)


def can_sifir_faz(x, f0, q, dip_db):
    """sifir fazli (ileri + geri) can egrisi EQ: notalarin polarite hizasi bozulmaz"""
    Ag = 10 ** (dip_db / 2 / 40.0)                         # ileri-geri: her geciste yarisi
    w0 = 2 * np.pi * f0 / SR
    al = np.sin(w0) / (2 * q)
    b = np.array([1 + al * Ag, -2 * np.cos(w0), 1 - al * Ag])
    a = np.array([1 + al / Ag, -2 * np.cos(w0), 1 - al / Ag])
    return ss.filtfilt(b / a[0], a / a[0], x, axis=-1)


def raf_sifir_faz(x, f0, g_db, S_=0.8):
    """sifir fazli (ileri + geri) yuksek raf (RBJ): g_db toplam (her geciste yarisi)"""
    A_ = 10 ** (g_db / 2 / 40.0)
    w0 = 2 * np.pi * f0 / SR
    al = np.sin(w0) / 2 * np.sqrt((A_ + 1 / A_) * (1 / S_ - 1) + 2)
    c = np.cos(w0)
    b = A_ * np.array([(A_ + 1) + (A_ - 1) * c + 2 * np.sqrt(A_) * al, -2 * ((A_ - 1) + (A_ + 1) * c), (A_ + 1) + (A_ - 1) * c - 2 * np.sqrt(A_) * al])
    a = np.array([(A_ + 1) - (A_ - 1) * c + 2 * np.sqrt(A_) * al, 2 * ((A_ - 1) - (A_ + 1) * c), (A_ + 1) - (A_ - 1) * c - 2 * np.sqrt(A_) * al])
    return ss.filtfilt(b / a[0], a / a[0], x, axis=-1)


K1_CEL_RAF = (4000.0, -10.0)      # FR3 celesta GU'dan ~10 dB parlak (4-14 kHz): A5g'nin bilerek yumusak tuttugu tize uysun


def anlik_k(A, x, a, b, w=0.4, h=0.025):
    """400 ms'lik anlik K-agirlikli seviye (LUFS benzeri), h adimla -> (zaman, seviye)"""
    k = A.k_agirlik(x[:, int(a * SR):int(b * SR)])
    p = (k ** 2).sum(axis=0)
    c = np.concatenate([[0.0], np.cumsum(p)])
    n = int(w * SR)
    t = np.arange(0, k.shape[1] - n, int(h * SR))
    return a + (t + n / 2) / SR, -0.691 + 10 * np.log10((c[t + n] - c[t]) / n + 1e-20)


# hedef: yeni katmanin kendi bolumundeki K-agirlikli seviyesi, ayni bolumde A5g'nin (master oncesi) seviyesine gore (dB)
HEDEF = {'k1_isilti': (35.0, 42.5, -14.5), 'k2_timpani': (42.5, 55.0, -14.0), 'k3_ostinato': (42.5, 55.0, -13.0),
         'k4_bakir': (42.5, 55.0, -13.0)}
# katmanin tepe / etkin RMS orani en cok (dB): kesmelere oturan ataklar ust uste binip ana sinirlayiciyi zorlamasin
TEPE_YUZDE = {'k1_isilti': 98.5, 'k2_timpani': 99.7, 'k3_ostinato': 99.0, 'k4_bakir': 98.5}
# (timpani 99.7: 98.0'da olcu basi vuruslari 4-7 dB kirpiliyor, vurgu hiyerarsisi siliniyordu)
# kanal EQ (sifir fazli can, (f0, Q, dB)): A5g 2-6 kHz bolgesini bilerek yumusak tutar; ostinato ve isilti o bolgeyi +3.6 dB aciyordu
KANAL_EQ = {'k3_ostinato': [(3000.0, 0.9, -4.0)], 'k1_isilti': [(4500.0, 1.0, -3.0)]}
K3_ISIRIK = (8.5, 0.022, 2500.0)     # yay isirigi: 2.5 kHz ustu +8.5 dB, 22 ms sonum (dogal GU 0:48 ataklarindaki tiz pay kadar)
K3_ATAK = 0.006
# varistan once nefes: butun yeni katmanlar 56.92 s'den (son kesmenin ataklarindan sonra) 57.30 s'ye -8 dB'e iner
VARIS_NEFES = (56.92, 57.30, -8.0)
# olcu 18-23: (A5g + yeni katmanlar) 400 ms anlik tepesi, A5g'nin varis anlik tepesinin en az VARIS_PAY LU altinda kalir;
# yalnizca asan pencerelerde katmanlar kisilir (0.6 s yumusatma; kirpma koseleri de yumusatilir: egim <= ~12 dB/s)
VARIS_PAY = -0.15
VARIS_EN_COK = -4.5                # katmanlarin en cok kisilmesi (dB)
VARIS_YUMUSAT = 0.6                # kisma egrisinin yumusatmasi (s)


def katmanlar(B):
    A = B.A
    N = A.N
    # kesme listesi kurgu ile ayni mi
    kk = sorted(int(round(t * SR)) for (t, _, _) in B.kesmeler)
    assert kk == KESMELER, 'kesme listesi kurgudan farkli'
    assert [int(round(b)) for (_, b, _) in B.mottolar] == MOTTO_VURUS
    motto_t = {ob(1, b) for b in MOTTO_VURUS}

    cel = Banka(A, A.FR3, 0, 8, 'tel', 2.0, True, 0.0)      # FR3 celesta: cekic gecisi + cubuk kismi sesleri (GU 0:8 saf sinus)
    glk = Banka(A, A.GU, 0, 9, 'tel', 2.0, True, 0.0)
    tmp = Banka(A, A.GU, 0, 47, 'tel', 2.5, True, 0.0, kirp=60.0)
    yay = Banka(A, A.GU, 0, 48, 'sus', 1.0, False, 0.8)
    trb = Banka(A, A.GU, 0, 57, 'sus', 0.6, True, 0.0)
    hrn = Banka(A, A.GU, 0, 60, 'sus', 0.6, False, 1.0)

    n1, n2, n3, n4 = k1_notalar(A), k2_notalar(A), k3_notalar(A), k4_notalar(A)
    for (t0, m, rol, no, v) in n1:
        cel.iste(m, 90, 0.6)
        if no >= 14:
            if m + 12 >= GLK_ALT:
                glk.iste(m + 12, 90, 0.6)
    for (t0, m, d, no, v) in n2:
        tmp.iste(m, 70 if d < -5.0 else 105, 0.8)
    for (t0, m, rol, no, v) in n3:
        yay.iste(m, 100, 1.8)
    for (k, t0, m, tur, d) in n4:
        (trb if k == 'trb' else hrn).iste(m, 110, 2.2)
    for (no0, v0, no1, v1, a, d) in K4_KABARMA:
        for s in BAKIR[a][0].split():
            trb.iste(nn(s), 110, 2.2)
        for s in BAKIR[a][1].split():
            hrn.iste(nn(s), 110, 2.2)
    for b in (cel, glk, tmp, yay, trb, hrn):
        b.hazirla()

    ref = np.asarray(B.taban, dtype=np.float64).mean(axis=0).copy()
    Y = Yerlestirici(A, ref)
    tt = np.arange(N) / SR
    kapat = 0.5 + 0.5 * np.cos(np.pi * np.clip((tt - KAPAT[0]) / KAPAT[1], 0, 1))
    katman = {}
    rapor = {}
    duzeltme = []

    # ---------------- K2 timpani (once pes katmanlar: ust katmanlar onlarin uzerine yerlesir) ----------------
    x = np.zeros((2, N))
    eg = olcu_egri(K2_DB, N)
    for (t0, m, d, no, v) in n2:
        s = tmp.al(m, 70 if d < -5.0 else 105)[0]
        s, c = perde_duzelt(s[:int(2.4 * SR)], hz(m), 0.02, 0.30)
        duzeltme.append(c)
        a_ = akor(A, no, v)
        if (m == nn(TIMP[a_][1]) and m != nn(TIMP[a_][0])) or (no == K2_RULO[0]):
            s = centik_15(s, hz(m))                                 # besli notasinin 1.5x kismi sesi (akorun 9'lusu) bastirilir
        n = min(len(s), int(2.2 * SR))
        s = s[:n] * zarf(n, 0.001, 0.4) * np.exp(-np.arange(n) / SR / K2_TAU)
        on = atak_ani(s, 0.5)                                       # vurusun duyulan baslangici kesmeye otursun
        ts_ = k2_sustur(A, t0, m)                                   # akor / bas degisiminde timpanici susturur (50 ms)
        if ts_ is not None:
            s = sustur(s, ts_ - int(0.025 * SR) - (t0 - on), int(0.050 * SR))
        dd = d + (K2_MOTTO_DB if t0 in motto_t else 0.0)
        Y.ekle(x, t0 - on, s, hz(m), pan=0.0, kaz=db(dd) * eg[t0], pencere=0.080)
    katman['k2_timpani'] = x

    # ---------------- K4 bakir ----------------
    x = np.zeros((2, N))
    eg = olcu_egri([None] * 16 + [0.0] * 7, N)
    for (k, t0, m, tur, d) in n4:
        s = (trb if k == 'trb' else hrn).al(m, 110)
        s, c = perde_duzelt(s[:, :int(1.4 * SR)], hz(m), 0.08, 0.60)
        duzeltme.append(c)
        # ornegin yavas atagi (yarim seviyeye 16-57 ms) kesmeyi geciktirmesin: nota, yukselisin %35'inden baslar (6 ms acilir)
        o = atak_ani(s, 0.35)
        s = s[:, o:]
        n = int(0.75 * SR)
        tau = K4_TAU[tur]
        e = zarf(n, 0.006, 0.15) * np.exp(-np.arange(n) / SR / tau)
        sig = s[:, :n] * e[None, :]
        on = int(0.012 * SR)                 # olculen duyulan baslangic ~13 ms gec idi
        pan = 0.30 if k == 'trb' else -0.30
        kd = 0.0 if k == 'trb' else -2.0
        Y.ekle(x, t0 - on, sig, hz(m), pan=pan, kaz=db(d + kd), pencere=0.100)
    for (no0, v0, no1, v1, a, d) in K4_KABARMA:
        t0, t1 = ob(no0, v0), ob(no1, v1)
        n = t1 - t0
        t = np.arange(n) / SR
        u = t / t[-1]
        egri = db(-28.0 * (1.0 - u) ** 1.6) * zarf(n, 0.05, 0.015)
        for k, notalar_ in (('trb', BAKIR[a][0]), ('hrn', BAKIR[a][1])):
            for s_ in notalar_.split():
                m = nn(s_)
                s = (trb if k == 'trb' else hrn).al(m, 110)
                o = int(0.30 * SR)
                sig, c = perde_duzelt(s[:, o:o + n + int(0.05 * SR)], hz(m), 0.2, 1.0)
                sig = sig[:, :n] * egri[None, :]
                Y.ekle(x, t0, sig, hz(m), pan=0.30 if k == 'trb' else -0.30, kaz=db(d + (0.0 if k == 'trb' else -2.0)),
                       pencere=0.25)
    katman['k4_bakir'] = x

    # ---------------- K3 ostinato ----------------
    x = np.zeros((2, N))
    eg = olcu_egri(K3_DB, N)
    sayac = 0
    dilim = {}
    for m in sorted({m for (_, m, _, _, _) in n3}):
        s = yay.al(m, 100)
        mono = s.mean(axis=0)
        aday = []
        for o in np.arange(0.30, 1.50, 0.01):
            fo = f0_olc(mono, hz(m), o, o + 0.16)
            aday.append((abs(1200 * np.log2(fo / hz(m))), o))
        aday.sort()
        sec = []
        for (c, o) in aday:
            if c > 6.0 or len(sec) >= 6:
                break
            if all(abs(o - q) >= 0.08 for q in sec):
                sec.append(o)
        if len(sec) < 3:                                    # yeterince temiz dilim yoksa en iyi uc dilim, perdesi duzeltilerek
            sec = [o for (_, o) in aday[:3]]
        dilim[m] = sorted(sec)
    for (t0, m, rol, no, v) in n3:
        s = yay.al(m, 100)
        o = int(dilim[m][sayac % len(dilim[m])] * SR)
        sayac += 1
        n = int(0.20 * SR)
        seg, c = perde_duzelt(s[:, o:o + n + int(0.02 * SR)], hz(m), 0.0, 0.16)
        duzeltme.append(c)
        seg = seg[:, :n]
        seg = seg / (np.sqrt(np.mean(seg[:, :int(0.08 * SR)] ** 2)) + 1e-12) * 0.1
        tau = K3_TAU[0] if rol == 'vurgu' else K3_TAU[1]
        e = zarf(n, K3_ATAK, 0.03) * np.exp(-np.arange(n) / SR / tau)
        d = K3_VURGU_DB if rol == 'vurgu' else (K3_U_DB if rol == 'ust' else 0.0)
        if rol == 'vurgu' and t0 in motto_t:
            d += 1.0
        sg = isirik(seg * e[None, :], *K3_ISIRIK)          # tutulan ornekten kesilen dilime yayin tele degme ani
        Y.ekle(x, t0, sg, hz(m), pan=0.0, kaz=db(d) * eg[t0], pencere=0.050)
    katman['k3_ostinato'] = x

    # ---------------- K1 isilti ----------------
    x = np.zeros((2, N))
    eg = olcu_egri(K1_DB, N)
    for (t0, m, rol, no, v) in n1:
        vurgu = (1.0 if v == 0 else 0.0) + (1.0 if t0 in motto_t else 0.0)
        if rol == 'son' and abs(v - 3.0) < 1e-6:
            vurgu -= K1_SON_TEPE_DB
        for (bank, mm, tau, kd, pan) in ((cel, m, K1_CEL_TAU, 0.0, -0.25 + 0.5 * ((m % 12) / 11.0)),
                                         (glk, m + 12, K1_GLK_TAU, K1_GLOCK_DB + (2.0 if no >= 18 else 0.0), 0.25 - 0.5 * ((m % 12) / 11.0))):
            if bank is glk and (no < 14 or mm < GLK_ALT):
                continue
            s = bank.al(mm, 90)[0]
            n = min(len(s), int(2.0 * SR))
            s = s[:n] * zarf(n, 0.001, 0.3) * np.exp(-np.arange(n) / SR / tau)
            s = alcak(s, 6500.0 if bank is glk else 9000.0)          # vurus gurultusu yumusasin (miks 8 kHz ustunde neredeyse bos)
            if bank is cel:
                s = raf_sifir_faz(s, *K1_CEL_RAF)
            on = atak_ani(s, 0.5)                                    # cekic gecisinin duyulan baslangici kesmeye otursun
            if rol == 'asili':                                       # dortlu, tema Re#'e cozulurken susar (sonraki olcu basi)
                s = sustur(s, ob(no + 1) - int(0.025 * SR) - (t0 - on), int(0.050 * SR))
            Y.ekle(x, t0 - on, s, hz(mm), pan=pan, kaz=db(vurgu + kd) * eg[t0], pencere=0.040)
    katman['k1_isilti'] = x

    # ---------------- seviye: hedefe gore (A5g'nin master oncesi seviyesine gore) ----------------
    taban = np.asarray(B.taban, dtype=np.float64)
    tn = np.arange(N) / SR
    u = np.clip((tn - VARIS_NEFES[0]) / (VARIS_NEFES[1] - VARIS_NEFES[0]), 0.0, 1.0)
    nefes = db(VARIS_NEFES[2] * (0.5 - 0.5 * np.cos(np.pi * u)))
    for ad, x in katman.items():
        for (f0, q, d) in KANAL_EQ.get(ad, []):
            x = can_sifir_faz(x, f0, q, d)
        x = x * kapat[None, :] * nefes[None, :]
        a, b, h = HEDEF[ad]
        # tavan: katmanin etkin bolgesindeki 10 ms'lik blok tepelerinin TEPE_YUZDE'lik dilimi (yalnizca en uc ataklar kirpilir)
        tp = np.max(np.abs(x), axis=0)
        nb = len(tp) // 480
        bt = tp[:nb * 480].reshape(nb, 480).max(axis=1)
        bt = bt[bt > 0.05 * bt.max()]
        x, gmin, oran = tepe_sinirla(x, np.percentile(bt, TEPE_YUZDE[ad]))
        rapor[ad + '_tepe'] = (round(gmin, 2), round(100 * oran, 2))
        g = h - (k_duzey(A, x, a, b) - k_duzey(A, taban, a, b))
        katman[ad] = x * db(g)
        rapor[ad] = round(g, 2)
    # ---------------- varis payi: olcu 18-23'te anlik tepe, varisin anlik tepesinin VARIS_PAY altinda ----------------
    _, lv = anlik_k(A, taban, 57.5, 59.0)
    hedef = lv.max() - VARIS_PAY
    toplam = sum(katman.values())
    a0, b0 = ob(18) - SR, ob(24) - int(0.08 * SR)
    gdb = np.zeros(b0 - a0)
    hw = np.hanning(int(VARIS_YUMUSAT * SR))
    hw /= hw.sum()
    for _ in range(16):
        t_, l_ = anlik_k(A, taban[:, a0:b0] + toplam[:, a0:b0] * db(gdb)[None, :], 0.0, (b0 - a0) / SR, h=0.01)
        fazla = l_ - hedef
        if fazla.max() <= 0.02:
            break
        dd = np.zeros(b0 - a0)
        for tc, fz in zip(t_, fazla):
            if fz > 0.02 and tc + a0 / SR >= ob(18) / SR - 0.2:
                i0, i1 = max(0, int((tc - 0.2) * SR)), int((tc + 0.2) * SR)
                dd[i0:i1] = np.minimum(dd[i0:i1], -(1.6 * fz + 0.1))
        gdb = np.maximum(gdb + ss.oaconvolve(dd, hw, mode='same'), VARIS_EN_COK)
        gdb = ss.oaconvolve(np.pad(gdb, len(hw), mode='edge'), hw, mode='same')[len(hw):-len(hw)]
    G = np.ones(N)
    G[a0:b0] = db(gdb)
    G[b0:] = G[b0 - 1]
    for ad in katman:
        katman[ad] = katman[ad] * G[None, :]
    rapor['varis_payi_olcu_dB'] = {no: round(float(np.mean(gdb[max(0, ob(no) - a0):ob(no + 1) - a0])), 2) for no in range(18, 24)}
    rapor['varis_payi_en_cok_dB'] = round(float(gdb.min()), 2)
    varis_egri = [(round((a0 + i) / SR, 3), round(float(gdb[i]), 2)) for i in range(0, b0 - a0, int(0.05 * SR))]
    print('katman kazanclari (dB):', rapor, '| polarite cevrilen: %d / %d' % (Y.cevrilen, Y.toplam),
          '| perde duzeltmesi (sent) ortanca %.1f, en cok %.1f' % (np.median(np.abs(duzeltme)), np.max(np.abs(duzeltme))),
          '| girisim (dB) ortanca %+.2f, en kotu %+.2f, < -3 dB: %d / %d' % (np.median(Y.girisim), np.min(Y.girisim), int(np.sum(np.array(Y.girisim) < -3)), len(Y.girisim)))
    # nota listesi (denetim icin)
    try:
        d = dict(k1=[(t / SR, m, r) for (t, m, r, _, _) in n1], k2=[(t / SR, m, dd) for (t, m, dd, _, _) in n2],
                 k3=[(t / SR, m, r) for (t, m, r, _, _) in n3], k4=[(k, t / SR, m, tr) for (k, t, m, tr, _) in n4],
                 kazanc=rapor, girisim=[float(v) for v in Y.girisim], varis_egri=varis_egri)
        json.dump(d, open(os.path.join(A.CIKTI, 'notalar.json'), 'w'))
    except Exception as e:
        print('nota listesi yazilamadi:', e)
    gon = {'k1_isilti': 0.28, 'k2_timpani': 0.12, 'k3_ostinato': 0.16, 'k4_bakir': 0.20}
    return [dict(ad=ad, x=katman[ad], gon=gon[ad]) for ad in ('k1_isilti', 'k2_timpani', 'k3_ostinato', 'k4_bakir')]
