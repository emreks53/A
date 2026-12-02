#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bestele.py  --  "Kenz" marka filmi icin ozgun muzik (yorum A2)
===============================================================
Sicak yaylilar + yuvarlak analog synth tuslari, bes katmanli bas temeli, soylenebilir bir tema.
ORG YOK (kilise orgu, cekmeceli org, flut/principal yiginlari yok), KORO YOK, DAVUL YOK.

  * Tek dosya, deterministik (sabit tohumlar), yalnizca numpy / scipy / soundfile.
  * Hicbir ornek (sample) ya da ag kullanilmaz; butun sesler asagida sentezlenir.
  * Cikti: muzik.wav  (48 kHz, stereo, 24 bit, tam 72.500 s = 3 480 000 ornek)

Bolumler:   1) IZGARA      tempo / zaman sabitleri (yorum A ile ayni)
            2) NOTA        eser, okunabilir veri olarak (akorlar, tema, motor desenleri, bas)
            3) CALGILAR    sentez fonksiyonlari
            4) ICRA        notayi kanallara yazar
            5) MIKS        seviye otomasyonu, topluluk korosu, konser salonu (konvolusyon)
            6) MASTER      23 Hz YG, 120 Hz alti mono, -16 LUFS, tepe siniri, 24 bit yazim

Form (resim bu izgaraya kesilir; yorum A ile ayni):
  olcu 1        0.0- 2.5 s  acilis: motor + yumusak yayli pedi (hicbir zaman ciplak saf ton yok)
  olcu 2-9      2.5-22.5 s  | C#m | C#m | A | A | E | E | B | B |  samimi; olcu 6'da bas + tema parcasi
  olcu 10-17   22.5-42.5 s  ayni dongu, buyuyerek; TEMA tam olarak; olcu 14 (32.5 s) = "gun dogumu"
  olcu 18-23   42.5-57.5 s  | C#m | A | E/G# | B | A | Bsus4 -> B |  tema oktav ustte, oktavlarla
  olcu 24      57.5 s       VARIS: butun hareketli sesler durur, genis Mi major ~1.5 s tutulur, sonra salon
  60.0 / 61.25 / 62.5 s     kartta uc yumusak telli ton (Si4, Mi5, Sol#5)
  65.0-67.5 s               logo: Mi4-Si4-Mi5-Sol#5 (yukselen arpej), 67.5'te Mi major
  71.5 s                    dijital sessizlik;  72.5 s dosya sonu
"""
import os
import sys
import numpy as np
import scipy.signal as ss
from scipy.ndimage import minimum_filter1d
import soundfile as sf

# ----------------------------------------------------------------------------
# 1) IZGARA
# ----------------------------------------------------------------------------
SR = 48000
BPM = 96
VURUS = 30000            # 0.625 s  (60/96 * 48000, tam sayi -> ornek hassasiyeti)
ONALTI = 7500            # 0.15625 s
OLCU = 120000            # 2.5 s
N = int(72.5 * SR)       # 3 480 000 ornek
T_VARIS = 23 * OLCU      # 57.5 s  = olcu 24'un ilk vurusu
T_KART = [int(60.0 * SR), int(61.25 * SR), int(62.5 * SR)]
T_LOGO = [int(65.0 * SR) + i * VURUS for i in range(4)]       # 65.000 65.625 66.250 66.875
T_SON_AKOR = int(67.5 * SR)
T_SESSIZ = int(71.5 * SR)

HEDEF_LUFS = -16.0
TAVAN_DB = -2.0          # sinirlayici tavani (ornek tepe); gercek tepe < -1.5 dBFS olmali


def olcu_basi(no):
    """Olcu numarasi (1'den) -> ornek indeksi."""
    return (no - 1) * OLCU


# ----------------------------------------------------------------------------
# 2) NOTA  (eser)
# ----------------------------------------------------------------------------
# Ton: Do# minor / Mi major (4 diyez), yalnizca diyatonik sesler.
# Armoni: yalnizca UCLU akorlar (yedili, dokuzlu, on birli yok). Izin verilen tek renk: olcu 23'te
#         hazirlanip cozulen sus4 (Mi -> Re#).
# 150 Hz altinda yalnizca kok / besli / oktav; tek istisna bas-1'in kisa gecis sesleri ve olcu 20'de
# E/G# cevriminin Sol#2'si (derin katmanlar o olcude de kok Mi'de kalir).

_AD = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def nn(s):
    """'C#4' -> MIDI 61."""
    return 12 * (int(s[-1]) + 1) + _AD[s[:-1]]


def nl(s):
    return [nn(x) for x in s.split()] if s else []


# --- TEMA ---------------------------------------------------------------------
# (olcu, vurus, sure_vurus, nota).  8 olculuk, adim adim yukselen, tek bir sicramasi olan cizgi:
#   | Mi. Fa# | Sol# - | La. Si | Do# - | SOL#. Fa# | Mi Fa# Sol# | Fa#. Mi | Re# - |
# Ilk dort olcu Mi4'ten Do#5'e adim adim cikar (C#m -> A); "gun dogumu"nda (olcu 14, Mi major)
# tek sicrama: Do#5 -> Sol#5 (tam besli yukari); sonra adim adim iner ve bas motifi (Mi Fa# Sol#)
# oktav ustte yankilanir; Re# (yeden) bir sonraki olcunun Mi'sine cozulur.
TEMA = [
    (10, 0, 3, 'E4'), (10, 3, 1, 'F#4'), (11, 0, 4, 'G#4'),
    (12, 0, 3, 'A4'), (12, 3, 1, 'B4'), (13, 0, 4, 'C#5'),
    (14, 0, 3, 'G#5'), (14, 3, 1, 'F#5'), (15, 0, 2, 'E5'), (15, 2, 1, 'F#5'), (15, 3, 1, 'G#5'),
    (16, 0, 3, 'F#5'), (16, 3, 1, 'E5'), (17, 0, 4, 'D#5'),
]
# Olcu 6-9: temanin SON yarisi, bir oktav asagida ve cok hafif (once kuyrugu duyulur, sonra tamami)
TEMA_PARCA = [
    (6, 0, 3, 'G#4'), (6, 3, 1, 'F#4'), (7, 0, 4, 'E4'),
    (8, 0, 4, 'F#4'), (9, 0, 4, 'D#4'),
]
# Olcu 18-23: tema bir oktav ustte (ve oktavlarla ciftlenir). Armonik ritim ikiye katlandigi icin
# ilk yari yari degerlerle (noktali dortluk + sekizlik + ikilik), sonra genis degerlerle tirmanir:
#   | Mi Fa# Sol# | La Si Do# | Si. Do# | Re# - | Mi - | (Mi) Re# FA# |  ->  Mi  (varis)
# Mi6 olcu 22'den 23'e baglidir: A akorunun beslisi -> Bsus4'un dortlusu (hazirlanmis gecikme),
# Re#'e cozulur; son vurusta eserin en tiz notasi Fa#6, varista Mi6'ya iner.
TEMA_YINE = [
    (18, 0, 1.5, 'E5'), (18, 1.5, 0.5, 'F#5'), (18, 2, 2, 'G#5'),
    (19, 0, 1.5, 'A5'), (19, 1.5, 0.5, 'B5'), (19, 2, 2, 'C#6'),
    (20, 0, 3, 'B5'), (20, 3, 1, 'C#6'), (21, 0, 4, 'D#6'),
    (22, 0, 6, 'E6'), (23, 2, 1, 'D#6'), (23, 3, 1, 'F#6'),
]

# --- MOTOR desenleri: sayilar "yuva" indeksidir (0 = en pes ses). Her vurus 4'lu grup. -----------
DESEN = {
    'ac':        [0, 1, 2, 1,  0, 1, 3, 1,  0, 1, 2, 3,  2, 1, 2, 3],   # uclu (Mi5) ikinci vurusta girer: ciplak besli yok
    'dalga':     [0, 1, 2, 3,  2, 1, 2, 1,  0, 1, 2, 3,  2, 1, 2, 1],
    'dalga2':    [0, 1, 2, 3,  2, 1, 2, 1,  0, 1, 2, 3,  2, 3, 2, 1],
    'genis':     [0, 1, 2, 3,  4, 3, 2, 1,  0, 1, 2, 3,  4, 3, 2, 1],   # 5 yuva, iki vurusluk kemer
    'genis2':    [0, 1, 2, 3,  4, 3, 2, 3,  0, 1, 2, 3,  4, 3, 2, 1],
    'merdiven':  [0, 1, 2, 3,  1, 2, 3, 4,  2, 3, 4, 5,  3, 4, 5, 4],   # 6 yuva, her vurus bir basamak
    'kosu':      [0, 1, 2, 3,  1, 2, 3, 4,  2, 3, 4, 5,  3, 4, 5, 6],   # 7 yuva, varisa kosu
    # motor II (ust oktav): motor I'in aynasi (ters hareket)
    'ayna':      [4, 3, 2, 1,  0, 1, 2, 3,  4, 3, 2, 1,  0, 1, 2, 3],
    'ayna2':     [4, 3, 2, 1,  0, 1, 2, 1,  4, 3, 2, 1,  0, 1, 2, 3],
}

# --- Olculer --------------------------------------------------------------------
#  M   : motor I yuvalari (pesten tize)   dM : deseni    bag: akor degisiminden onceki son vurus
#        (4 onaltilik: inen AKOR sesleri; yalnizca son onaltilik bir sonraki olcunun ilk notasina adimla baglanan
#        gecis sesi olabilir:  ...Sol# Fa# | Mi,  ...La Fa# | Mi,  ...Mi Do# | Si,  ...Re# Si | Do#.
#        v1'deki Mi pentatonik inisler La major ustunde Sol#/Si (yedili/dokuzlu parlamasi) veriyordu.)
#  M2  : motor II yuvalari (olcu 14'ten)  dM2: deseni
#  ped : alcak yayli pedi, ACIK dizilim (kok - besli/oktav - besli/onlu); 330 Hz altinda uclu araligi yok,
#        akorun uclusu motorda, temada ve yuksek yaylilarda
#  ust : yuksek yaylilar (olcu 14'ten);  ikili (a, b) = olcunun iki yarisi
#  kok : derin bas katmanlarinin koku (bas-2, bas-3, bas-4, hale)
NOTA = [
    dict(no=1,  akor='C#m',  M='C#4 G#4 C#5 E5',      dM='ac',     ped='C#3 G#3 E4'),
    dict(no=2,  akor='C#m',  M='C#4 G#4 C#5 E5',      dM='dalga',  ped='C#3 G#3 E4'),
    dict(no=3,  akor='C#m',  M='C#4 G#4 C#5 E5',      dM='dalga2', ped='C#3 G#3 E4', bag='E5 C#5 G#4 F#4'),
    dict(no=4,  akor='A',    M='E4 A4 C#5 E5',        dM='dalga',  ped='A2 E3 C#4'),
    dict(no=5,  akor='A',    M='E4 A4 C#5 E5',        dM='dalga2', ped='A2 E3 C#4', bag='E5 C#5 A4 F#4'),
    dict(no=6,  akor='E',    M='E4 G#4 B4 E5',        dM='dalga',  ped='E3 B3 G#4', kok='E'),
    dict(no=7,  akor='E',    M='E4 G#4 B4 E5',        dM='dalga2', ped='E3 B3 G#4', kok='E', bag='B4 G#4 E4 C#4'),
    dict(no=8,  akor='B',    M='B3 F#4 B4 D#5',       dM='dalga',  ped='B2 F#3 D#4', kok='B'),
    dict(no=9,  akor='B',    M='B3 F#4 B4 D#5',       dM='dalga2', ped='B2 F#3 D#4', kok='B', bag='B4 F#4 D#4 B3'),
    # --- tema tam olarak; yuksek yaylilar COK hafif ve koyu girer (parlaklik olcu 14'e kadar yavasca tirmanir) ---
    dict(no=10, akor='C#m',  M='C#4 G#4 C#5 E5 G#5',  dM='genis',  ped='C#3 G#3 E4', ust='G#4 C#5 E5', kok='C#'),
    dict(no=11, akor='C#m',  M='C#4 G#4 C#5 E5 G#5',  dM='genis2', ped='C#3 G#3 E4', ust='G#4 C#5 E5', kok='C#',
         bag='E5 C#5 G#4 F#4'),
    dict(no=12, akor='A',    M='E4 A4 C#5 E5 A5',     dM='genis',  ped='A2 E3 C#4', ust='A4 C#5 E5', kok='A'),
    dict(no=13, akor='A',    M='E4 A4 C#5 E5 A5',     dM='genis2', ped='A2 E3 C#4', ust='A4 C#5 E5', kok='A',
         bag='E5 C#5 A4 F#4'),
    # --- gun dogumu: motor II + yuksek yaylilar tam + bas-4 (saf besli) + cello oktavi; tema Sol#5'e sicrar ---
    dict(no=14, akor='E',    M='E4 G#4 B4 E5 G#5',    dM='genis',  M2='B4 E5 G#5 B5 E6', dM2='ayna',
         ped='E3 B3 G#4', ust='G#4 B4 E5 B5', kok='E'),
    dict(no=15, akor='E',    M='E4 G#4 B4 E5 G#5',    dM='genis2', M2='B4 E5 G#5 B5 E6', dM2='ayna2',
         ped='E3 B3 G#4', ust='G#4 B4 E5 B5', kok='E', bag='B4 G#4 E4 C#4'),
    # olcu 16'nin ikinci yarisinda yuksek yaylilar Re#5'i birakir: temanin gecis sesi Mi5 ile yarim ses surtunmesi olmasin
    dict(no=16, akor='B',    M='B3 F#4 B4 D#5 F#5',   dM='genis',  M2='B4 D#5 F#5 B5 D#6', dM2='ayna',
         ped='B2 F#3 D#4', ust=('F#4 B4 D#5 B5', 'F#4 B4 B5'), kok='B'),
    dict(no=17, akor='B',    M='B3 F#4 B4 D#5 F#5',   dM='genis2', M2='B4 D#5 F#5 B5 D#6', dM2='ayna2',
         ped='B2 F#3 D#4', ust='F#4 B4 D#5 B5', kok='B', bag='B4 F#4 D#4 B3'),
    # --- armonik ritim 1 olcu; tema oktav ustte; bas-3 (en derin oktav) girer ---
    dict(no=18, akor='C#m',  M='C#4 G#4 C#5 E5 G#5',  dM='genis',  M2='C#5 E5 G#5 C#6 E6', dM2='ayna',
         ped='C#3 G#3 E4', ust='G#4 C#5 E5', kok='C#'),
    dict(no=19, akor='A',    M='E4 A4 C#5 E5 A5',     dM='genis2', M2='C#5 E5 A5 C#6 E6', dM2='ayna2',
         ped='A2 E3 C#4', ust='A4 C#5 E5', kok='A'),
    # --- her sey oktavlarla: motor II = motor I + oktav, merdiven desenleri ---
    dict(no=20, akor='E/G#', M='G#3 B3 E4 G#4 B4 E5', dM='merdiven', M2='G#4 B4 E5 G#5 B5 E6', dM2='merdiven',
         ped='E3 B3 G#4', ust='G#4 B4 E5', kok='E'),
    dict(no=21, akor='B',    M='F#3 B3 D#4 F#4 B4 D#5', dM='merdiven', M2='F#4 B4 D#5 F#5 B5 D#6', dM2='merdiven',
         ped='B2 F#3 D#4', ust='F#4 B4 D#5', kok='B'),
    dict(no=22, akor='A',    M='A3 C#4 E4 A4 C#5 E5', dM='merdiven', M2='A4 C#5 E5 A5 C#6 E6', dM2='merdiven',
         ped='A2 E3 C#4', ust='A4 C#5 E5', kok='A'),
    # olcu 23: 4-3 gecikmesi pedin ust sesinde de (Mi4 -> Re#4), temadaki Mi6 -> Re#6 ile birlikte
    dict(no=23, akor='Bsus4>B', M=('F#3 B3 E4 F#4 B4 E5 F#5', 'F#3 B3 D#4 F#4 B4 D#5 F#5'), dM='kosu',
         M2=('F#4 B4 E5 F#5 B5 E6 F#6', 'F#4 B4 D#5 F#5 B5 D#6 F#6'), dM2='kosu',
         ped=('B2 F#3 E4', 'B2 F#3 D#4'), ust=('B4 E5 F#5', 'B4 D#5 F#5'), kok='B'),
]
# ped seslerinin agirliklari: kok tam, besli ve onlu biraz geride (kok one cikar; 300-400 Hz'te puruz az)
PED_AGIRLIK = (1.0, 0.60, 0.70)      # olcu 1-5: ped ayni zamanda bas
PED2_AGIRLIK = (0.0, 0.50, 0.80)     # olcu 6+: kok celloda ve basta; ped yalnizca besli + onlu calar (ayni perdede iki
#                                      akortsuz grup 5-10 s'lik vurularla seviyeyi 2 dB gezdiriyordu)
# baglilar(): bu olculerin basinda tutulan sesler yeniden baslar (doku / parlaklik basamagi)
UST_KES = (14, 18, 20)

# --- BAS TEMELI (bes katman) --------------------------------------------------------
# Her akor koku R icin tek bir harmonik dizi kurulur; taban frekansi f_t = f(bas-1) / 4:
#   bas-3 = 1 x f_t  (yalnizca >= 27 Hz ise gercek ses: La0 27.5, Si0 30.9; Do#/Mi icin yalnizca bileske ton)
#   bas-2 = 2 x f_t  (Do#1 34.6, Mi1 41.2, La1 55.0, Si1 61.7 Hz)  yuvarlak, saf
#   bas-4 = 3 x f_t  (bas-2'nin tam 3:2 ustu saf besli; bas-2 ile birlikte 1 x f_t bileske tonunu verir)
#   bas-1 = 4 x f_t  (Do#2 69.3, Mi2 82.4, La2 110, Si2 123.5 Hz)  duyulan bas cizgisinin TEMELI (kilitli saf sinus)
#   hale  = YAYLI BAS: bas-1 cizgisini calan kontrbas grubu (tam harmonik dizi 1/k, ~700 Hz alcak geciren, bes
#           akortsuz kaynak, hafif vibrato; temeli yok, 125 Hz ustu) + olcu 14'ten itibaren bir oktav ustte cello
#           grubu ('cel'). Telefon hoparlorunde derinligi bu katman tasir. (v1'deki yalnizca-oktav/besli kismi
#           sesleri -- org mikstur dizilimi -- kaldirildi.)
# 125 Hz altindaki butun temeller saf oranlarda (2:1, 3:2, 4:1, 5:4) ve mutlak-zaman fazinda kilitli sinuslerdir
# -> pes bolgede vuru ya da iptal yok. Ustundeki her sey yayli toplulugudur (duragan degil).
BAS1_NOTA = {'C#': 'C#2', 'E': 'E2', 'A': 'A2', 'B': 'B2'}
# bas-1 cizgisi: (olcu, vurus, sure_vurus, nota). Gecis sesleri yalnizca bu katmanda, diyatonik ve adimla.
BAS1 = [
    # kokler; akor degisiminden once bas akorun bir baska sesine gecer (Mi -> Sol# -> | Si,  Si -> Fa# -> | Do#).
    # Bu sesler akor sesidir ve kokun harmonik dizisinden SAF olarak alinir (Sol#2 = 5 x Mi0, Fa#2 = 3 x Si0).
    # v1'deki akor disi gecis sesleri (La2 / Sol#2 / Fa#2: yedili-dokuzlu parlamalari, paralel oktav/besli) yok.
    (6, 0, 6, 'E2'), (7, 2, 2, 'G#2'),
    (8, 0, 6, 'B2'), (9, 2, 2, 'F#2'),
    (10, 0, 8, 'C#2'),
    (12, 0, 8, 'A2'),
    (14, 0, 6, 'E2'), (15, 2, 2, 'G#2'),
    (16, 0, 6, 'B2'), (17, 2, 2, 'F#2'),
    (18, 0, 4, 'C#2'),
    (19, 0, 4, 'A2'),
    # olcu 20-23: yumusak atakli dortlukler (derin katmanlar tutar); olcu 20 = E/G#
    (20, 0, 1, 'G#2'), (20, 1, 1, 'G#2'), (20, 2, 1, 'G#2'), (20, 3, 1, 'G#2'),
    (21, 0, 1, 'B2'), (21, 1, 1, 'B2'), (21, 2, 1, 'B2'), (21, 3, 1, 'B2'),
    (22, 0, 1, 'A2'), (22, 1, 1, 'A2'), (22, 2, 1, 'A2'), (22, 3, 1, 'A2'),
    (23, 0, 1, 'B2'), (23, 1, 1, 'B2'), (23, 2, 1, 'B2'), (23, 3, 1, 'B2'),
]
# katmanlarin girisi (olcu) -- derinlik yukselis boyunca ASAGI dogru buyur
KATMAN_GIRIS = {'bas1': 6, 'bas2': 10, 'bas4': 14, 'bas3': 18, 'hale': 6, 'cel': 6}
# Bas yigininin sabit fazlari (kismi ses no -> radyan): tepe/RMS oranini en aza indiren rastgele arama
# (cevrim disi, tohum 7, 30 000 deneme) sonucu; yalnizca dalga bicimini belirler, perdeyi degil.
BAS_FAZ = {1: 2.603, 2: 4.674, 3: 5.418, 4: 3.716, 5: 3.716, 8: 0.540, 12: 4.948, 16: 1.240, 20: 4.602, 24: 2.763,
           6: 1.9, 10: 0.7, 32: 3.3}

# --- Varis akoru (57.5 s): kok durumunda Mi major, genis dizilim Mi1 ... Mi6 ----------------
# 57.5 s'den sonra her sey tek bir harmonik dizinin (Mi0 = 20.6 Hz) uyeleridir: Mi = 2^n, Si = 3 x 2^n, Sol# = 5 x 2^n.
# Tutulan ve cinlayan butun seslerde Sol# saf buyuk uclu (5:4, esit duzenden -13.7 cent), Si saf besli (3:2, +2.0 cent).
SAF_E = {4: 0.0, 8: -13.69, 11: 1.96}


_AKOR_KOK = {'C#m': (1, True), 'A': (9, False), 'E': (4, False), 'E/G#': (4, False), 'B': (11, False), 'Bsus4>B': (11, False)}


def saf_akor(m, akor, uclu=True):
    """Tutulan bir sesin akor icindeki yerine gore saf akort sapmasi (cent): besli +1.96 (3:2), dortlu -1.96 (4:3),
    major akorun uclusu -13.69 (5:4; yalnizca uclu=True ise). Kok, minor uclu ve akor disi sesler esit duzende kalir.
    Amac: tutulan sesler, yayli basin SAF harmonikleriyle (3., 5.) saniyeler suren vurular yapmasin."""
    kok, minor = _AKOR_KOK[akor]
    d = (m - kok) % 12
    if d == 7:
        return 1.96
    if d == 5:
        return -1.96
    if d == 4 and not minor and uclu:
        return -13.69
    return 0.0


def saf_e(m):
    """Mi major akorunun sesi icin saf akort sapmasi (cent)."""
    return SAF_E.get(m % 12, 0.0)


VARIS = dict(
    akor='E',
    yayli='E3 B3 E4 G#4 B4 E5 G#5 B5 E6',        # tam akor: Sol#4 (0.85) ve Sol#5 (1.0) -- acik besli degil
    korno='E3 B3 E4 G#4 B4',
    tel='E4 B4 E5 G#5 B5 E6',
    isik='E3 B3 E4 G#4 B4 E5 G#5',               # "ardisik isik": tutulan akor sonerken kalan yumusak yayli akoru
    kok='E',
)
# Varis akorunda korno ve telli seslerin baslangic fazlari bu tohumdan gelir. Akor saf akortlu oldugu icin cakisan
# kismi sesler arasindaki faz iliskisi sabittir; tohum, tutma suresince seviyenin en duz kaldigi denemeden secildi
# (_varis_tohum.py: 16 tohum denendi; secilen 1: ilk 1.5 s'de anlik ses yuksekligi dususu en az (2.1 dB), tepe/RMS dusuk).
VARIS_TOHUM = int(os.environ.get('KENZ_VARIS_TOHUM', '1'))
# --- Kart (60.0 / 61.25 / 62.5 s): uc yumusak telli ton, yukselen Mi major arpeji --------------
KART_TONLARI = ['B4', 'E5', 'G#5']
# --- Logo (65.0-67.5 s): K, E, N, Z = Mi4 Si4 Mi5 Sol#5 (yukselen Mi major arpeji; Sol#5 = temanin doruk notasi);
#     67.5'te Mi major (tepede Si5). Yalnizca akor sesleri: notalar ust uste cinlarken ikili/kume olusmaz.
LOGO_NOTALARI = ['E4', 'B4', 'E5', 'G#5']
LOGO_AKORU = dict(yayli='E3 B3 E4 G#4 B4 G#5', tel='E4 B4 E5 G#5 B5', kok='E')

# --- Dinamik (dB, olcu baslarinda; aradaki degerler dogrusal) ----------------
# Her kanalin "fader" egrisi. Yukselis sinirlayiciyla degil, bu egrilerle ve giren katmanlarla yapilir.
# Bolum basamaklari (olcu 10, 14, 20) BU satirlardadir; ANA yalnizca yumusak bir duzeltmedir (asagida).
# 24. deger olcu 23'un SONUDUR (57.5 s): yaylilarda son olcu boyunca +1 dB'lik kresendo varisa tasir.
_ = None
DINAMIK = {
    #           1     2     3     4     5     6     7     8     9    10    11    12    13    14    15    16    17    18    19    20    21    22    23    24
    'motor':  [2.5,   8.2,   8.6,   9.1,   9.6,   9.6,   8.5,   8.8,   9.1,   6.3,   6.3,   6.6,   6.8,   8.5,   8.5,   9.0,   9.0,  10.0,  10.5,  13.1,  14.2,  14.0,  13.5,  13.5],
    'tel':    [_,     _,     _,     _,     _,  -6.0,  -4.0,  -2.0,  -1.0,   1.0,   1.5,   2.0,   2.5,   8.3,   8.3,   8.8,   9.3,  10.3,  10.8,  12.6,  13.7,  13.5,  13.0,  13.0],
    'motor2': [_,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,   5.3,   5.8,   6.3,   6.8,   8.3,   8.8,  10.6,  11.7,  11.5,  11.0,  11.0],
    'ped':    [-2.0,   2.7,   3.6,   4.6,   5.1,   2.5,   2.5,   2.5,   2.5,   2.0,   2.0,   2.5,   2.5,   1.8,   1.8,   2.3,   2.3,   3.8,   4.3,   5.6,   6.7,   6.5,   6.0,   7.0],
    'ust':    [_,     _,     _,     _,     _,     _,     _,     _,     _,  -8.0,  -7.0,  -6.0,  -5.0,  -1.2,  -0.7,  -0.2,   0.3,   1.8,   2.3,   3.6,   4.7,   4.5,   4.0,   5.0],
    'korno':  [_,     _,     _,     _,     _,   3.0,   4.2,   4.8,   5.2,   8.5,   8.5,   9.0,   9.5,  14.3,  13.9,  14.0,  14.0,  15.0,  15.3,  16.6,  17.7,  18.5,  17.5,  18.0],
    'tyay':   [_,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,   7.1,   7.2,   7.3,   7.3,  10.6,  11.1,  12.4,  13.5,  14.3,  13.8,  14.3],
    'bas1':   [_,     _,     _,     _,     _,  -8.5,  -5.5,  -4.5,  -3.5,  -0.5,   0.0,   0.5,   1.0,   7.3,   7.3,   7.8,   7.8,  10.3,  10.8,  15.3,  16.4,  16.2,  15.7,  15.7],
    'bas2':   [_,     _,     _,     _,     _,     _,     _,     _,     _,  -3.0,  -2.0,  -1.0,   0.0,   7.8,   7.8,   8.3,   8.3,   8.8,   9.3,  13.8,  14.9,  14.7,  14.2,  14.2],
    'bas4':   [_,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,   3.8,   4.8,   5.8,   5.8,   7.8,   8.3,  12.3,  13.4,  13.2,  12.7,  12.7],
    'bas3':   [_,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,   5.8,   6.8,  11.8,  13.4,  13.7,  13.7,  13.7],
    'hale':   [_,     _,     _,     _,     _, -10.5,  -7.0,  -5.5,  -4.5,  -2.5,  -2.0,  -1.5,  -1.0,   4.3,   4.3,   4.8,   5.3,   7.8,   8.3,  12.8,  14.4,  14.7,  14.7,  15.7],
    'cel':    [_,     _,     _,     _,     _,  -1.5,   0.5,   1.5,   2.0,   2.0,   2.5,   3.0,   3.5,   7.0,   7.0,   7.5,   8.0,   9.0,   9.5,  13.3,  14.9,  15.2,  15.2,  16.2],
    'timp':   [_,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,     _,   1.0,   0.0,   1.0],
}
# Basamak: bu olculerin basinda fader bir onceki olcu boyunca rampa yapmaz; onceki degerde kalir ve olcu cizgisinde
# 60 ms'de yeni degere gecer (yeni katman girerken eslik bir adim geri cekilir; giristen once seviye sarkmaz).
BASAMAK = {'motor': (10,), 'ped': (6, 10)}
# Ana fader: butun montaj kanallarina birlikte uygulanan YUMUSAK duzeltme (dB). Degerler olcu ORTALARINA
# baglidir (aradaki degerler dogrusal) ve hicbir zaman olcuden olcuye zikzak yapmaz: v1'de olcu baslarina bagli
# ve olcu olcu kalibre edilmis tablo, her iki olcude bir 4-5 dB'lik seviye salinimi (pompalama) uretiyordu.
#       1    2    3    4    5    6    7    8    9   10   11   12   13   14   15   16   17   18   19   20   21   22   23   24
ANA = [1.7, 1.7, 1.6, 1.5, 1.5, 1.5, 1.5, 1.5, 1.4, 1.0, 1.0, 0.8, -0.4, -2.0, -2.2, -2.3, -2.3, -4.2, -4.3, -4.8, -4.9, -5.0, -6.0, -6.0]

# Filtre kesimleri (Hz), olcu olcu acilir: motor tuslari (330 Hz'lik notaya gore), alcak yayli pedi
KESIM_M = [820, 880, 900, 930, 950, 1300, 1350, 1400, 1450, 1900, 1950, 2000, 2050,
           2000, 2050, 2100, 2150, 2400, 2500, 2800, 2900, 3000, 3100]
KESIM_PED = [650, 700, 720, 760, 780, 1050, 1100, 1150, 1200, 1500, 1550, 1600, 1650,
             1700, 1750, 1800, 1850, 2100, 2200, 2400, 2500, 2600, 2700]
# yuksek yaylilar: olcu 10-13 koyu ve hafif; olcu 14'te acilir; dorukta 5.5-6.5 kHz (parlaklik HARMONIKLERDEN gelir)
KESIM_UST = {10: 2300, 11: 2450, 12: 2650, 13: 2900, 14: 4200, 15: 4400, 16: 4600, 17: 4800, 18: 5200, 19: 5500,
             20: 5800, 21: 6000, 22: 6300, 23: 6500}
# tema seslendirme "hiz"i (0..1): korno parlakligi ve seviyesi
HIZ_PARCA, HIZ_TEMA, HIZ_GUNES, HIZ_YINE = 0.34, 0.66, 0.80, 0.92
HAVA = 0.12             # yaylilarin 'yay havasi' (3-9 kHz gurultu) seviyesi: yalnizca cok hafif bir doku


def hava_carpani(no):
    """Yay havasi olcu 10'da %15'ten baslar, olcu 18'de tam seviyeye ulasir (tislama gibi girmesin)."""
    return float(min(1.0, max(0.15, 0.15 + 0.85 * (no - 10) / 8.0)))

# --- Miks: kanal kazanci (dB), salon gonderimi (dogrusal), hangi salon -----------------
MIKS = {
    #          kazanc_dB  gonderim  salon
    'motor':  (2.5,   0.13, 'orta'),      # ortadaki tuslar: dar salon (yalin pasajlarda sol/sag dengesi kaymasin)
    'tel':    (2.0,   0.16, 'salon'),
    'motor2': (4.5,   0.20, 'salon'),
    'ped':    (-3.5,  0.30, 'orta'),      # olcu 1-5 (bas yokken ped ayni zamanda bastir: 95 Hz YG)
    'ped2':   (-3.5,  0.30, 'salon'),     # olcu 6'dan itibaren (135 Hz YG: La2/Si2 kokleri kilitli bas sinusleriyle vuru yapmasin)
    'ust':    (2.0,   0.38, 'salon'),
    'korno':  (2.0,   0.28, 'tema'),      # tema: daha dar salon (sol/sag dengesi kaymasin)
    'tyay':   (8.5,   0.34, 'tema'),
    'bas1':   (0.0,   0.00, 'salon'),     # kilitli sinusler kuru
    'bas2':   (-4.0,  0.00, 'salon'),
    'bas4':   (-3.5,  0.00, 'salon'),
    'bas3':   (-4.0,  0.00, 'salon'),
    'hale':   (3.0,   0.12, 'salon'),     # yayli bas (kontrbas grubu)
    'cel':    (0.0,   0.16, 'salon'),     # cello grubu, bas cizgisinin bir oktav ustu
    'timp':   (5.0,   0.15, 'salon'),
    'varis':  (12.0,  0.17, 'uzun'),      # varis akoru
    'vbas':   (4.5,   0.03, 'uzun'),
    'kart':   (-2.0,  0.34, 'uzun'),
    'logo':   (3.7,   0.38, 'logo'),
    'lbas':   (2.7,   0.03, 'logo'),
}
# Yan (S) sinyal kazanci: yayli gruplari sahnede biraz daha genis (mono toplam degismez)
GENIS = {'ped2': 1.35, 'ust': 1.35, 'tyay': 1.35, 'tel': 1.2, 'motor2': 1.15}
# kanal -> DINAMIK satiri (ayni fader'i paylasan kanallar)
DINAMIK_ES = {'ped2': 'ped'}


# ----------------------------------------------------------------------------
# 3) CALGILAR
# ----------------------------------------------------------------------------
def hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def db(v):
    return 10 ** (v / 20.0)


def zarf(n, atak, birak):
    """Yukseltilmis-kosinus atak ve birakma rampalari (tik sesi olmasin diye)."""
    e = np.ones(n)
    na = max(2, int(atak * SR))
    nb = max(2, int(birak * SR))
    na = min(na, n // 2)
    nb = min(nb, n - na)
    e[:na] = 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    e[n - nb:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(nb) + 1) / nb)
    return e


def ag(x, derece):
    """Rezonanssiz (Butterworth) alcak geciren genligi, x = f/fc.  derece 2 -> 12 dB/okt, 3 -> 18, 4 -> 24."""
    return 1.0 / np.sqrt(1.0 + x ** (2 * derece))


def harmonik_sin(faz, K):
    """k = 1..K icin sin(k*faz): Chebyshev yinelemesi (np.sin'den ~3 kat hizli)."""
    c2 = 2.0 * np.cos(faz)
    s0 = np.zeros_like(faz)
    s1 = np.sin(faz)
    for k in range(1, K + 1):
        yield k, s1
        s0, s1 = s1, c2 * s1 - s0


# ---- Yumusak analog tus (motor): ucgen/yumusak testere, rezonanssiz AG filtre, nota basi zarf -----
# Iki hafif akortsuz osilator (+-0.35 Hz, ayni fazda baslar). Filtre her notada acik baslar ve ~70 ms'de kapanir;
# genlik 12 ms'de yukselir, yuvarlak bir sonumle tutma seviyesine iner, uzun birakma (pedal gibi).
# Org gibi "kapili, duz tepeli" nota YOK: her nota sonumlenir.
def tus(m, sure, fc0, rng, zarf_mik=1.2, tau_f=0.07, det_hz=0.35, atak=0.009, tau_d=0.12, tut=0.30, birak=0.14,
        sonum=None, faz0=None, cent=0.0):
    f0 = hz(m) * 2 ** (cent / 1200.0)
    n = sure + int(birak * SR)
    t = np.arange(n) / SR
    fc = np.minimum(fc0 * (1.0 + zarf_mik * np.exp(-t / tau_f)), 4600.0)
    y = np.zeros(n)
    ph0 = rng.uniform(0, 2 * np.pi) if faz0 is None else faz0    # iki osilator ayni fazda baslar (atak her notada ayni dolulukta),
    for sgn in (-1.0, 1.0):                         # sonra +-0.35 Hz ile yavasca ayrilir (hafif, canli bir hareket)
        f = f0 + sgn * det_hz * rng.uniform(0.8, 1.2)
        K = max(1, min(int(4500.0 // f), int(4.5 * fc.max() // f) + 1, 40))
        for k, s in harmonik_sin(2 * np.pi * f * t + ph0, K):
            a = (1.0 / k ** 1.35) * (0.70 if k % 2 == 0 else 1.0)       # ucgen ile testere arasi
            y += a * ag((k * f) / fc, 3) * s
    g = tut + (1 - tut) * np.exp(-t / tau_d)
    if sonum:
        g = g * np.exp(-t / sonum)
    return 0.5 * y * g * zarf(n, atak, birak) * (f0 / 440.0) ** -0.30


# ---- Telli (arp / kece cekicli piyano arasi): tam harmonik kismi sesler, tizler cabuk soner ------
# Cekme noktasi tarak filtresi (beta), cift sonum (hizli + yavas), 6-8 ms yumusak atak.
# Inharmoniklik YOK (can/metal tinisi olmasin): kismi sesler tam k x f0.
def telli(m, sure_s, tau1, rng, parlak=1.0, atak=0.007, beta=0.15, us=1.45, birak=0.25, yavas=3.2, cent=0.0):
    f0 = hz(m) * 2 ** (cent / 1200.0)
    n = int(sure_s * SR)
    t = np.arange(n) / SR
    K = max(2, min(int(5000.0 // f0), 16))
    y = np.zeros(n)
    for k, s in harmonik_sin(2 * np.pi * f0 * t, K):
        a = abs(np.sin(k * np.pi * beta)) / k ** us * parlak ** (k - 1)
        tk = tau1 / (1.0 + 0.50 * (k - 1))
        y += a * (0.72 * np.exp(-t / tk) + 0.28 * np.exp(-t / (yavas * tk))) * s
    return y * zarf(n, atak, birak) * (f0 / 440.0) ** -0.25 / abs(np.sin(np.pi * beta))


# ---- Yayli toplulugu (analog "string ensemble"): nota basina 3 ya da 5 akortsuz testere + vibrato ------
# Ust harmonikler ataktan sonra gelir (parlaklik seviyeyi izler). `atla`: cikarilacak harmonikler.
# hava > 0: yay havasi (3-9 kHz bandinda, zarfi izleyen cok hafif gurultu).
# cent  : saf akort sapmasi.   dim_db: tutma suresi (tut) boyunca diminuendo (yay basinci azalir; duz blok degil).
# esitle: kaynaklar rastgele fazla basladigi icin nota seviyeleri birkac dB dagilir; True ise notanin tutulan
#         bolumunun RMS'i, kaynaklarin "ortalama" (faz-bagimsiz) toplamina esitlenir -> her nota ayni dolulukta.
# ilk   : ilk calinan harmonik (yayli basta 2: temel kilitli sinuse birakilir).
def yayli(m, sure, fc, atak=0.30, birak=0.8, tohum=0, det=8.0, vib_c=4.0, derece=3, pan_gen=0.8,
          tut=None, sonum=None, atla=(), hava=0.0, ilk=1, us=1.0, nosc=3, cent=0.0, dim_db=0.0, esitle=False,
          kabar=0.0, agir=None, faz_kat=1.0, tarak=None):
    r = np.random.RandomState(9000 + tohum)
    f0 = hz(m) * 2 ** (cent / 1200.0)
    n = sure + int(birak * SR)
    t = np.arange(n) / SR
    e = zarf(n, atak, birak)
    if kabar:                                            # hafif "messa di voce": notanin ortasina dogru kabarir
        u = np.clip(t / max(sure / SR, 1e-3), 0, 1)
        e = e * (1.0 - kabar + kabar * np.sin(np.pi * u ** 0.7))
    if dim_db and tut:
        e = e * 10 ** (-dim_db / 20.0 * np.clip(t / tut, 0, 1))
    if sonum:
        e = e * np.exp(-np.maximum(t - (tut or 0.0), 0.0) / sonum)
    le = np.log(np.maximum(e, 1e-5))
    e2, e3 = np.exp(0.45 * le), np.exp(0.9 * le)       # ust harmonikler icin ek zarf (gec gelir, erken gider)
    out = np.zeros((2, n))
    ham = np.zeros((2, n)) if esitle else None
    vd = (2 ** (vib_c / 1200.0) - 1.0) * (1.0 - np.exp(-t / 0.5))
    osc = ((-1.0, -1.0), (0.13, 0.0), (0.91, 1.0)) if nosc == 3 else \
        ((-1.0, -1.0), (-0.45, -0.5), (0.13, 0.0), (0.55, 0.5), (0.91, 1.0))        # 5 kaynak: daha duzgun topluluk
    # agir: kaynak agirliklari. Pes seslerde ortadaki kaynak baskin (1.0) ve digerleri hafif tutulur: esit agirlikli
    # akortsuz kaynaklar 250 Hz altinda saniyeler suren derin vurular (olcu icinde 2-3 dB seviye gezinmesi) yapar.
    if agir is not None:                               # baskin kaynak TAM perdede (akortsuzluk ve sapma yok)
        osc = ((-1.0, -1.0), (-0.5, -0.5), (0.0, 0.0), (0.5, 0.5), (1.0, 1.0))
    agir = (1.0,) * len(osc) if agir is None else agir
    p_beklenen = 0.0
    for (dk, pk), w_k in zip(osc, agir):
        pan = pk * pan_gen
        sapma = r.uniform(-1, 1) * det / 8.0
        f = f0 * 2 ** ((dk * det + (sapma if dk else 0.0)) / 1200)
        vib = vd * np.sin(2 * np.pi * (4.7 + 0.9 * r.rand()) * t + r.uniform(0, 6.28))
        faz0 = r.uniform(0, 6.28)
        faz = 2 * np.pi * f * (t + np.cumsum(vib) / SR) + faz_kat * faz0
        K = max(1, min(int(12000.0 // f), int(5.0 * fc // f) + 1, 64))
        y1 = np.zeros(n)
        y2 = np.zeros(n)
        y3 = np.zeros(n)
        for k, s in harmonik_sin(faz, K):
            if k < ilk or k in atla:
                continue
            a = w_k * (1.0 / k ** us) * ag(k * f / fc, derece)
            if tarak:                                    # yay konumu taragi: |sin(k pi beta)|
                a *= abs(np.sin(k * np.pi * tarak)) / abs(np.sin(np.pi * tarak))
            p_beklenen += 0.5 * a * a
            if k <= 2:
                y1 += a * s
            elif k <= 6:
                y2 += a * s
            else:
                y3 += a * s
        y = e * (y1 + e2 * y2 + e3 * y3)
        th = (pan + 1) * np.pi / 4
        out[0] += np.cos(th) * y
        out[1] += np.sin(th) * y
        if esitle:
            ham[0] += np.cos(th) * (y1 + y2 + y3)
            ham[1] += np.sin(th) * (y1 + y2 + y3)
    if esitle:
        a0, a1 = min(int(0.03 * SR), sure // 4), min(sure, int(3.0 * SR))
        if a1 - a0 > int(0.04 * SR):
            p_olc = np.sum(ham[:, a0:a1] ** 2) / (a1 - a0)
            out *= float(np.clip(np.sqrt(p_beklenen / max(p_olc, 1e-12)), 0.6, 1.8))
    if hava > 0:
        g = r.standard_normal((2, n))
        g = ss.sosfilt(ss.butter(2, [3000.0, 9000.0], 'band', fs=SR, output='sos'), g, axis=-1)
        out += hava * g * (e * e3)[None, :]
    return out * 0.45 * np.sqrt(3.0 / float(np.sum(np.square(agir)))) * (f0 / 330.0) ** -0.30


# ---- Korno benzeri ses (tema): testere, hiza bagli AG filtre, ~450 Hz'te genis yumusak formant ------
# Iki kaynak AYNI frekansta ve ayni fazda baslar; yalnizca vibratolari bagimsizdir (hiz / faz). Boylece temel
# hicbir notada iptal olmaz (v1'de +-3.5 cent akortsuz uc kaynak rastgele fazla basliyor, bazi notalarin temeli
# 6-12 dB dusuyordu); ust harmonikler vibrato farkiyla hafifce canlanir. 80 ms atak, hafif "messa di voce".
def korno(m, sure, hiz, rng, atak=0.08, birak=0.16, tut=None, sonum=None, cent=0.0, dim_db=0.0, vib_c=4.5, kabar=0.08):
    f0 = hz(m) * 2 ** (cent / 1200.0)
    n = sure + int(birak * SR)
    t = np.arange(n) / SR
    e = zarf(n, atak, birak)
    u = np.clip(t / max(sure / SR, 1e-3), 0, 1)
    e = e * (1.0 - kabar + kabar * np.sin(np.pi * u ** 0.7))
    if dim_db and tut:
        e = e * 10 ** (-dim_db / 20.0 * np.clip(t / tut, 0, 1))
    if sonum:
        e = e * np.exp(-np.maximum(t - (tut or 0.0), 0.0) / sonum)
    fc = np.clip(f0 * (1.5 + 3.2 * hiz * e), 380.0, 2800.0)
    vd = (2 ** (vib_c / 1200.0) - 1.0) * np.clip((t - 0.30) / 0.5, 0, 1)
    y = np.zeros(n)
    faz0 = rng.uniform(0, 6.28)
    for g in (1.0, 0.45):
        vib = vd * np.sin(2 * np.pi * (4.8 + 0.6 * rng.rand()) * t + rng.uniform(0, 6.28))
        faz = 2 * np.pi * f0 * (t + np.cumsum(vib) / SR) + faz0
        K = max(1, min(int(10000.0 // f0), int(3.2 * fc.max() // f0) + 1, 40))
        for k, s in harmonik_sin(faz, K):
            form = 1.0 + 0.45 * np.exp(-(np.log2(k * f0 / 450.0)) ** 2 / (2 * 0.6 ** 2))
            y += g * (form / k) * ag(k * f0 / fc, 4) * s
    return 0.42 * (1.26 / 1.45) * y * e * (0.55 + 0.45 * hiz) * (f0 / 440.0) ** -0.20


# ---- Bas yigini: mutlak-zaman fazli saf sinus kismi sesleri ------------------------------------
def bas_kismi(f_taban, p, bas, n):
    """p x f_taban frekansli kismi ses; faz mutlak zamana ve BAS_FAZ[p]'ye bagli (her zaman es fazli)."""
    tabs = (bas + np.arange(n)) / SR
    return np.sin(2 * np.pi * p * f_taban * tabs + BAS_FAZ.get(p, 0.0))


def f_taban(kok):
    """Akor koku ('C#', 'E', 'A', 'B') -> yiginin taban frekansi = f(bas-1) / 4."""
    return hz(nn(BAS1_NOTA[kok])) / 4.0


# Yay konumu (tel boyunun orani): 0.36 = klavye ustunde (sul tasto), yuvarlak ton. 3. ve 8. harmonik ~11 dB geride kalir:
# kok oktavlari (2., 4.) besliden (3., 6.) belirgin olur, telefon hoparlorunde KOK okunur; dizi yine tamdir (org miksturu degil).
YAY_KONUMU = 0.36
PES_AGIR = (0.12, 0.18, 1.0, 0.18, 0.12)       # pes yaylilar: ortadaki kaynak baskin (seviye +-1.5 dB icinde kalir)


def kilitli_p(m, kok):
    """Bas notasi -> kokun harmonik dizisindeki kismi ses numarasi (Mi2 = 4, Sol#2 = 5 x Mi0, Fa#2 = 3 x Si0 ...)."""
    oran = hz(m) / f_taban(kok)
    p = int(round(oran))
    assert abs(oran / p - 1.0) < 0.012, (m, kok, oran)       # saf oran esit duzenden en cok ~14 cent sapar
    return p


def bas1_notasi(kok, p, bas, sure, atak=0.06, birak=0.16, vurgu=1.0, sonum=None, tut=None, kabar=0.0):
    """bas-1: kilitli saf sinus (p x f_taban). Govdesi (ust harmonikler) yayli bas katmanindadir."""
    n = sure + int(birak * SR)
    y = bas_kismi(f_taban(kok), p, bas, n)
    e = zarf(n, atak, birak)
    t = np.arange(n) / SR
    if kabar:
        u = np.clip(t / max(sure / SR, 1e-3), 0, 1)
        e = e * (1.0 - kabar + kabar * np.sin(np.pi * u ** 0.7))
    if sonum:
        e = e * np.exp(-np.maximum(t - (tut or 0.0), 0.0) / sonum)
    return vurgu * y * e


def yayli_bas(m, sure, fc, tohum, atak=0.22, birak=0.45, cent=0.0, oktav=0, **kw):
    """Yayli bas (hale): kontrbas grubu -- tam harmonik dizi (1/k), ~700 Hz alcak geciren (12 dB/okt), bes akortsuz
    kaynak, hafif vibrato. oktav=0: bas-1 perdesi, temel CALINMAZ (kilitli sinus tasir). oktav=1: cello grubu,
    bir oktav ustte, temeliyle (139-247 Hz)."""
    # Akortsuzluk (cent) bas perdesine gore: pes notada daha genis (vuru 1-2 Hz olsun, saniyelerce surmesin).
    # Kontrbas ve cello AYNI tohumla calinir ve cellonun kaynak fazlari kontrbasinkilerin 2 (ya da 4) katidir: cellonun
    # k. harmonigi kontrbasin 2k. harmonigiyle her kaynakta es fazlidir (oktav ciftlemesi birbirini iptal etmez).
    det = 5.0 * max(1.0, 330.0 / (2.0 * hz(m))) ** 0.5
    return yayli(m + 12 * oktav, sure, fc, atak=atak, birak=birak, tohum=tohum, det=det, vib_c=2.5, derece=2,
                 pan_gen=0.30, nosc=5, ilk=1 if oktav else 2, cent=cent, esitle=True, agir=PES_AGIR, faz_kat=float(2 ** oktav),
                 tarak=YAY_KONUMU, **kw)


# ---- Timpani / kece tokmakli vurus: yalnizca oktav ve besli kismi sesleri (2:3:4:6), bas yiginiyla es fazli
def timpani(kok, bas, vurgu=1.0, uzun=1.0):
    ft = f_taban(kok)
    n = int(1.6 * uzun * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for p, a, tau in ((4, 1.0, 0.60), (6, 0.45, 0.40), (8, 0.30, 0.30), (12, 0.10, 0.18)):
        y += a * np.exp(-t / (tau * uzun)) * bas_kismi(ft, p, bas, n)
    return vurgu * y * zarf(n, 0.009, 0.3)


# ----------------------------------------------------------------------------
# 4) ICRA  (notayi kanallara yaz)
# ----------------------------------------------------------------------------
class Kanal:
    """Stereo kanal (bus)."""

    def __init__(self):
        self.x = np.zeros((2, N))

    def ekle(self, bas, sig, pan=0.0, kazanc=1.0):
        if sig.ndim == 1:
            n = min(len(sig), N - bas)
            if n <= 0:
                return
            th = (pan + 1) * np.pi / 4
            self.x[0, bas:bas + n] += kazanc * np.cos(th) * sig[:n]
            self.x[1, bas:bas + n] += kazanc * np.sin(th) * sig[:n]
        else:
            n = min(sig.shape[1], N - bas)
            if n <= 0:
                return
            self.x[:, bas:bas + n] += kazanc * sig[:, :n]


def yarim(o, anahtar, yari):
    """Olcunun birinci (0) ya da ikinci (1) yarisindaki perdeler."""
    v = o.get(anahtar, '')
    return nl(v[yari] if isinstance(v, tuple) else v)


def baglilar(anahtar, kes=()):
    """Ardisik yarim olculerde ayni perde suruyorsa tek uzun nota yap -> (midi, ilk_yarim, yarim_sayisi).
    kes: bu olculerin basinda butun acik notalar kapanir ve yeniden baslar."""
    olcu = {o['no']: o for o in NOTA}
    acik, sonuc = {}, []
    kes_h = {2 * (no - 1) for no in kes}
    for h in range(0, 48):
        no = h // 2 + 1
        simdi = set(yarim(olcu[no], anahtar, h % 2)) if no in olcu else set()
        for m in list(acik):
            if m not in simdi or h in kes_h:
                sonuc.append((m, acik[m], h - acik[m]))
                del acik[m]
        for m in simdi:
            if m not in acik:
                acik[m] = h
    return sorted(sonuc, key=lambda x: (x[1], x[0]))


YARIM = OLCU // 2


def icra():
    rng = np.random.RandomState(20261202)        # motor
    rng_t = np.random.RandomState(3000)          # tema
    rng_z = np.random.RandomState(2200)          # timpani
    rng_v = np.random.RandomState(VARIS_TOHUM)   # varis akoru (korno / telli fazlari)
    rng_k = np.random.RandomState(6000)          # kart
    rng_l = np.random.RandomState(6500)          # logo
    K = {ad: Kanal() for ad in MIKS}
    olcu = {o['no']: o for o in NOTA}

    # ---- MOTOR I + telli ciftleme: olcu 1-23, kesintisiz onaltilik ----------------------------
    def motor(kanal, anahtar, d_anahtar, kaz, pan_gen, tel_kanal=None, tel_kaz=0.060, tel_ilk=6):
        for o in NOTA:
            if anahtar not in o:
                continue
            no = o['no']
            b0 = olcu_basi(no)
            desen = DESEN[o[d_anahtar]]
            bag = nl(o.get('bag', '')) if anahtar == 'M' else []
            for i, s in enumerate(desen):
                yuva = yarim(o, anahtar, i // 8)
                ny = len(yuva)
                gecis = bool(bag) and i >= 12
                m = bag[i - 12] if gecis else yuva[min(s, ny - 1)]
                # vurgu: olcu basi > vurus > digerleri  (resim her vurusta kesilir)
                v = 4.0 if i == 0 else (3.5 if i % 4 == 0 else 0.0)
                if gecis and i == 15:
                    v -= 1.5                                  # gecis sesi hafif
                if no == 1:                                   # acilis: sessizlikten kresendo
                    v += -8.0 + 8.0 * i / 15.0
                dv = float(np.clip(rng.normal(0.0, 0.8), -1.6, 1.6))     # dogal seviye oynamasi (zamanlama degil): +-1.6 dB
                if i % 4 == 0:
                    dv *= 0.4                                 # vurus notalari daha kararli (vurus seviyesi dalgalanmasin)
                    if no < 14:
                        v += 0.20 * 20.0 * np.log10(hz(m) / 440.0)    # pes vurus notasi one cikmasin (tus: f^-0.30)
                v += dv
                f0 = hz(m)
                fc0 = max(KESIM_M[no - 1] * (f0 / 330.0) ** 0.6, 1.9 * f0)
                fc0 *= 2 ** (0.10 * dv) * rng.uniform(0.94, 1.06) * (1.12 if i % 4 == 0 else 1.0)   # nota basi parlaklik
                # faz0=0: tus, ayni notayi calan telli ciftlemeyle ayni fazda baslar (rastgele fazda bazi notalarin temeli
                # birbirini goturuyor, vurus seviyeleri 3 dB oynuyordu). Olcu 14'ten itibaren atak daha parlak.
                sig = tus(m, ONALTI, fc0, rng, zarf_mik=1.7 if no >= 14 else 1.2, faz0=0.0)
                egim = (f0 / 440.0) ** 0.20 if no >= 14 else 1.0      # tus()'un pes vurgusunu (-0.30) azaltir
                pan = pan_gen * (min(s, ny - 1) / max(1, ny - 1) - 0.5) * 2.0 * (1.0 if (no % 2 or pan_gen < 0.5) else -1.0)
                K[kanal].ekle(b0 + i * ONALTI, sig, pan, kaz * db(v) * egim)
                if tel_kanal and no >= tel_ilk:
                    # telli ciftleme: vuruslarda belirgin, aralarda hafif (motorun parcasi, ayri bir nabiz sesi degil).
                    # Olcu 14'ten itibaren (yaylilar ve tema one gectiginde) vuruslar 2 dB daha belirgin, aralar 1.5 dB.
                    vt = v + (0.0 if i % 4 == 0 else -6.0)
                    if no >= 14:
                        vt += (3.0 if no >= 20 else 2.0) if i % 4 == 0 else 1.5
                    sg = telli(m, 0.9, 0.28 if no >= 14 else 0.38, rng, parlak=0.82 + 0.007 * (no - 6), atak=0.006,
                               us=1.30 if no >= 14 else 1.45)
                    K[tel_kanal].ekle(b0 + i * ONALTI, sg, -6.0 * pan * (1.0 if no % 2 else -1.0), tel_kaz * db(vt) * ((f0 / 440.0) ** 0.45 if no >= 14 else 1.0))

    motor('motor', 'M', 'dM', 0.105, 0.08, tel_kanal='tel')
    motor('motor2', 'M2', 'dM2', 0.085, 0.85)

    # ---- Alcak yayli pedi ve yuksek yaylilar: ortak sesler olcu cizgisini asarak baglanir -------------
    def ped_derece(m, no0, h0):
        """Ped sesinin akordaki yeri: 0 = kok, 1 = besli, 2 = uclu/onlu (ya da gecikme sesi)."""
        yuva = sorted(yarim(olcu[no0], 'ped', h0 % 2))
        return min(yuva.index(m), 2)

    # Ped: kok - besli - ONLU (uclu ustte): tam akor, acik besli degil. Pes sesler ortada, ust ses genis.
    for j, (m, h0, kac) in enumerate(baglilar('ped')):
        b0 = h0 * YARIM
        no0 = h0 // 2 + 1
        son = (h0 + kac == 46)                       # 57.5'te biten notalar kisa birakilir (kisaltilmaz)
        ilkn = (h0 == 0)
        sig = yayli(m, kac * YARIM - (0 if son else int(0.10 * SR)), KESIM_PED[no0 - 1],
                    atak=1.1 if ilkn else (0.45 if no0 < 14 else 0.32), birak=0.09 if son else 0.7,
                    tohum=j, det=7.0 * max(1.0, 330.0 / hz(m)) ** 0.5, vib_c=3.0, derece=3, cent=saf_akor(m, olcu[no0]['akor']),
                    pan_gen=1.0 * min(1.0, hz(m) / 330.0), nosc=5, esitle=True, agir=PES_AGIR)
        ag_ = (PED_AGIRLIK if no0 < 6 else PED2_AGIRLIK)[ped_derece(m, no0, h0)]
        if ag_ > 0:
            K['ped' if no0 < 6 else 'ped2'].ekle(b0, sig, 0.0, 0.105 * ag_)

    for j, (m, h0, kac) in enumerate(baglilar('ust', kes=UST_KES)):
        b0 = h0 * YARIM
        no0 = h0 // 2 + 1
        son = (h0 + kac == 46)
        sig = yayli(m, kac * YARIM - (0 if son else int(0.12 * SR)), KESIM_UST[no0],
                    atak=0.9 if no0 < 14 else (0.40 if no0 < 18 else 0.28), birak=0.09 if son else 0.8,
                    tohum=200 + j, det=9.0, vib_c=5.0, derece=2, pan_gen=0.95, hava=HAVA * hava_carpani(no0),
                    nosc=5, esitle=True)
        K['ust'].ekle(b0, sig, 0.0, 0.085)

    # ---- TEMA -----------------------------------------------------------------------------------
    def tema_cal(liste, hiz_f, korno_kaz=1.0, yay_kaz=0.0, oktav_alt=False, yay_alt_kaz=0.0):
        for j, (no, vur, sure_v, ad) in enumerate(liste):
            b0 = olcu_basi(no) + int(round(vur * VURUS))
            sure = int(round(sure_v * VURUS))
            m = nn(ad)
            hiz = hiz_f(no)
            son = (b0 + sure >= T_VARIS)
            bk = 0.07 if son else 0.16
            mk = m - 12 if oktav_alt else m
            ct = saf_akor(m, olcu[no]['akor'], uclu=False) if sure_v >= 2 else 0.0    # uzun notada akorun beslisi saf (+2 cent)
            kisa = 1.19 if sure_v <= 1 else 1.0        # dortluk ve sekizlik gecis notalari +1.5 dB (uzun notalarin arasinda kaybolmasin)
            if korno_kaz > 0:
                sig = korno(mk, sure, hiz, rng_t, atak=0.08 if sure_v > 1 else 0.06, birak=bk, cent=ct)
                K['korno'].ekle(b0, sig, 0.0, 0.16 * korno_kaz * kisa)
            if yay_kaz > 0:
                fcy = 2800.0 + 1450.0 * hiz
                sig = yayli(m, sure, fcy, atak=0.10 if sure_v > 1 else 0.07, birak=0.10 if son else 0.30,
                            tohum=500 + 7 * j + no, det=7.0, vib_c=6.0, derece=2, pan_gen=0.95,
                            hava=HAVA * hava_carpani(no), nosc=5, esitle=True, us=1.35, cent=ct)
                K['tyay'].ekle(b0, sig, 0.0, 0.11 * yay_kaz * kisa * (hz(m) / 660.0) ** 0.35)   # tiz notalar zayiflamasin (tirmanis)
            if yay_alt_kaz > 0:
                sig = yayli(m - 12, sure, 2600.0 + 1400.0 * hiz, atak=0.10 if sure_v > 1 else 0.07,
                            birak=0.10 if son else 0.30, tohum=800 + 7 * j + no, det=7.0, vib_c=5.0, derece=2,
                            pan_gen=0.8, nosc=5, esitle=True, cent=ct)
                K['tyay'].ekle(b0, sig, 0.0, 0.11 * yay_alt_kaz * kisa)

    # Bolumler arasi seviye farki burada (DINAMIK['korno'] duzgun bir egri; nota ortasinda basamak yapmaz)
    tema_cal(TEMA_PARCA, lambda no: HIZ_PARCA, korno_kaz=0.62)
    tema_cal([q for q in TEMA if q[0] < 14], lambda no: HIZ_TEMA)
    tema_cal([q for q in TEMA if q[0] >= 14], lambda no: HIZ_GUNES, yay_kaz=1.15)          # gun dogumu: yaylilar unison
    tema_cal(TEMA_YINE, lambda no: HIZ_YINE, korno_kaz=0.60, oktav_alt=True, yay_kaz=1.55, yay_alt_kaz=0.4)  # oktavlarla

    # ---- BAS: bes katman ----------------------------------------------------------------------------
    # bas-1 (duyulan cizgi): kilitli sinus temel + yayli bas (hale) + olcu 14'ten itibaren cello oktavi
    for jb, (no, vur, sure_v, ad) in enumerate(BAS1):
        b0 = olcu_basi(no) + int(round(vur * VURUS))
        sure = int(round(sure_v * VURUS))
        m = nn(ad)
        kok = olcu[no]['kok']
        p = kilitli_p(m, kok)
        cent = 1200.0 * np.log2(p * f_taban(kok) / hz(m))        # saf akort (Sol#2: -13.7, Fa#2: +2.0 cent)
        kok_degil = (p != 4)
        dortluk = no >= 20
        son = (b0 + sure >= T_VARIS)
        fcb = 520.0 + 8.0 * (no - 6)                             # yayli bas olcu olcu biraz acilir (520 -> 656 Hz)
        minor = olcu[no]['akor'].startswith('C#m')
        atla = (5, 10) if minor else ()       # minor akorda kokun 5. harmonigi (buyuk uclu) akorun kucuk uclusuyle surtunur
        # cello: bas cizgisinin bir oktav ustu; olcu 20'de (E/G#) kokte kalir (Mi3): telefon hoparlorunde kok duyulsun
        mc, centc = nn(BAS1_NOTA[kok]), 0.0               # cello her zaman KOKTE (bas cizgisi Sol#/Fa#'a gecse de): telefonda kok duyulur
        okt_c = 2 if hz(mc) * 2 < 150.0 else 1            # cello temeli telefon bandinda (>= 150 Hz): Do# icin Do#4
        kaz_c = 1.25 if okt_c == 2 else 1.0
        if dortluk:
            # yumusak atakli dortlukler: 70 ms atak, vurus icinde hafif sonum, sonraki notayla ortusen birakma
            vg = 1.0 if vur == 0 else 0.92
            sig = bas1_notasi(kok, p, b0, sure, atak=0.07, birak=0.07 if son else 0.22, sonum=0.9, tut=0.10, vurgu=vg)
            yb = yayli_bas(m, sure - (0 if son else int(0.03 * SR)), fcb, 300 + jb, atak=0.07,
                           birak=0.08 if son else 0.25, cent=cent, tut=0.10, sonum=1.1, atla=atla)
            yc = yayli_bas(mc, sure - (0 if son else int(0.03 * SR)), fcb + 300.0, 300 + jb, oktav=okt_c, atak=0.07,
                           birak=0.08 if son else 0.25, cent=centc, tut=0.10, sonum=1.1, atla=atla)
        else:
            vg = 0.88 if kok_degil else 1.0
            sig = bas1_notasi(kok, p, b0, sure, atak=0.08, birak=0.26, vurgu=vg, kabar=0.10)
            yb = yayli_bas(m, sure - int(0.06 * SR), fcb, 300 + jb, atak=0.25, birak=0.45, cent=cent, kabar=0.06, atla=atla)
            yc = yayli_bas(mc, sure - int(0.06 * SR), fcb + 300.0, 300 + jb, oktav=okt_c, atak=0.30, birak=0.45,
                           cent=centc, kabar=0.06, atla=atla)
        K['bas1'].ekle(b0, sig, 0.0, 0.20)
        K['hale'].ekle(b0, yb, 0.0, 0.17 * vg)
        K['cel'].ekle(b0, yc, 0.0, 0.12 * vg * kaz_c)

    # derin katmanlar (bas-2, bas-4, bas-3): akor koku degisene kadar tutar, birakma bir sonrakinin
    # atagiyla ortusur (temel hic kesilmez)
    bolut = []                                          # (kok, ilk_olcu, olcu_sayisi)
    for o in NOTA:
        if 'kok' not in o:
            continue
        if bolut and bolut[-1][0] == o['kok'] and bolut[-1][1] + bolut[-1][2] == o['no']:
            bolut[-1] = (bolut[-1][0], bolut[-1][1], bolut[-1][2] + 1)
        else:
            bolut.append((o['kok'], o['no'], 1))
    for j, (kok, no0, kac) in enumerate(bolut):
        b0 = olcu_basi(no0)
        son = (no0 + kac == 24)
        sure = kac * OLCU
        bk = 0.08 if son else 0.35
        n = sure + int(bk * SR)
        ud = np.clip(np.arange(n) / float(sure), 0, 1)
        e = zarf(n, 0.085, bk) * (0.93 + 0.07 * np.sin(np.pi * ud ** 0.7))        # yay gibi hafif kabarir (duz pedal degil)
        ft = f_taban(kok)
        son_no = no0 + kac - 1
        if son_no >= KATMAN_GIRIS['bas2']:
            K['bas2'].ekle(b0, e * bas_kismi(ft, 2, b0, n), 0.0, 0.22)
        if son_no >= KATMAN_GIRIS['bas4']:
            K['bas4'].ekle(b0, e * bas_kismi(ft, 3, b0, n), 0.0, 0.070)
        if son_no >= KATMAN_GIRIS['bas3'] and ft >= 27.0:
            K['bas3'].ekle(b0, e * bas_kismi(ft, 1, b0, n), 0.0, 0.20)

    # ---- Timpani: olcu 22 (La) ve 23'te (Si) cok yumusak, buyuyen tremolo (otuzikilik izgarada) ------------
    for no, kok in ((22, 'A'), (23, 'B')):
        b0 = olcu_basi(no)
        for i in range(32):
            ilerleme = ((no - 22) * 32 + i) / 63.0
            v = -15.0 + 13.0 * ilerleme ** 0.8 + rng_z.uniform(-0.6, 0.6)
            K['timp'].ekle(b0 + i * (ONALTI // 2), timpani(kok, b0 + i * (ONALTI // 2), uzun=0.45), 0.0, 0.050 * db(v))

    # ---- VARIS (57.5 s): tek akor, tek harmonik dizi (Mi0'in 2, 3, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64. kismi sesleri).
    # Yaylilar gibi sekillenir, blok gibi degil: 60 ms'de TAM seviyeyle iner (sonradan kabarmaz), ~1.5 s tutulurken
    # 2.5 dB diminuendo yapar, genis gecikmeli vibrato; sonra kesilmez, yay kaldirilir gibi yavasca soner.
    t0 = T_VARIS
    TUT = 1.5
    DIM = 2.0
    for q, m in enumerate(nl(VARIS['yayli'])):
        agirlik = {4: 1.15, 8: 1.00, 11: 0.55}[m % 12] * (0.6 if m == nn('G#4') else 1.0) * (0.75 if m >= nn('E6') else 1.0) * \
            (0.85 if m >= nn('B5') else 1.0)                     # kok guclu, besli geride (Mi'lerin 3. harmonigi zaten Si), Sol#4 hafif / Sol#5 tam
        alt = m < nn('B4')
        sig = yayli(m, int((5.4 if alt else 4.6) * SR), 3000.0 if alt else 4500.0, atak=0.06, birak=0.9, tohum=1000 + q,
                    det=7.0, vib_c=9.0, derece=2, pan_gen=0.85 * min(1.0, hz(m) / 330.0), tut=TUT,
                    sonum=0.65 if (alt or m % 12 == 8) else 0.5, dim_db=DIM, hava=0.0 if alt else HAVA, nosc=5, cent=saf_e(m))
        K['varis'].ekle(t0, sig, 0.0, 0.165 * agirlik)
    for q, m in enumerate(nl(VARIS['korno'])):
        sig = korno(m, int(4.4 * SR), 0.85, rng_v, atak=0.06, birak=0.8, tut=TUT, sonum=0.45, cent=saf_e(m), dim_db=DIM,
                    vib_c=6.0, kabar=0.0)
        K['varis'].ekle(t0, sig, (-0.25, 0.25, -0.12, 0.12, 0.0)[q], 0.14 * {4: 1.0, 8: 0.55, 11: 0.5}[m % 12])
    for q, m in enumerate(nl(VARIS['tel'])):
        sig = telli(m, 2.6, 0.60, rng_v, parlak=0.86, atak=0.008, yavas=2.2, birak=0.6, cent=saf_e(m))
        K['varis'].ekle(t0, sig, (-0.3, 0.3, -0.15, 0.15, -0.05, 0.05)[q], 0.085 * (0.7 if m % 12 == 8 else 1.0))
        sig = tus(m, int(1.2 * SR), 2600.0, rng_v, tau_d=0.5, tut=0.25, birak=1.0, sonum=1.0, cent=saf_e(m))
        K['varis'].ekle(t0, sig, (0.3, -0.3, 0.15, -0.15, 0.05, -0.05)[q], 0.055)
    # "ardisik isik": cok hafif, koyu, TAM akor (uclusuyle); tutulan akor sonerken altindan cikar, morendo
    for q, m in enumerate(nl(VARIS['isik'])):
        sig = yayli(m, int(5.0 * SR), 1300.0, atak=1.1, birak=0.85, tohum=1100 + q, det=6.0, vib_c=5.0, derece=3,
                    pan_gen=0.3 * min(1.0, hz(m) / 330.0), tut=TUT, sonum=0.7, nosc=5, cent=saf_e(m))
        K['varis'].ekle(t0, sig, 0.0, 0.036 * (1.2 if m % 12 == 8 else 1.0))
    # bas: bes katmanin hepsi, en dolu hali (eserin en derin ani); 45 ms atak, yaylilarla birlikte diminuendo
    ft = f_taban('E')
    nvb = int(5.6 * SR)
    tv = np.arange(nvb) / SR
    ev = zarf(nvb, 0.045, 1.0) * 10 ** (-1.5 / 20.0 * np.clip(tv / TUT, 0, 1)) * np.exp(-np.maximum(tv - TUT, 0.0) / 0.50)
    K['vbas'].ekle(t0, ev * bas_kismi(ft, 2, t0, nvb), 0.0, 0.33)                    # bas-2  Mi1 41.2 Hz
    K['vbas'].ekle(t0, ev * bas_kismi(ft, 3, t0, nvb), 0.0, 0.085)                   # bas-4  Si1 61.8 Hz (saf besli)
    K['vbas'].ekle(t0, ev * bas_kismi(ft, 1, t0, nvb), 0.0, 0.25)                    # bas-3  Mi0 20.6 Hz (gercek temel)
    K['vbas'].ekle(t0, ev * bas_kismi(ft, 4, t0, nvb), 0.0, 0.29)                    # bas-1  Mi2 82.4 Hz
    yb = yayli_bas(nn('E2'), int(4.6 * SR), 900.0, 390, atak=0.06, birak=0.9, tut=TUT, sonum=0.65, dim_db=DIM)
    K['vbas'].ekle(t0, yb, 0.0, 0.30)
    yc = yayli_bas(nn('E2'), int(4.6 * SR), 1150.0, 390, oktav=1, atak=0.06, birak=0.9, tut=TUT, sonum=0.65, dim_db=DIM)
    K['vbas'].ekle(t0, yc, 0.0, 0.17)
    # yumusak, derin vurus: kece tokmak (Mi2 timpani + Mi1 "bas davul" kismi sesi, yiginla es fazli) + boguk gumleme
    K['vbas'].ekle(t0, timpani('E', t0, uzun=1.5), 0.0, 0.20)
    nd = int(0.9 * SR)
    td = np.arange(nd) / SR
    K['vbas'].ekle(t0, np.exp(-td / 0.28) * zarf(nd, 0.012, 0.3) * bas_kismi(ft, 2, t0, nd), 0.0, 0.14)
    gum = ss.sosfilt(ss.butter(2, [38.0, 140.0], 'band', fs=SR, output='sos'), rng_v.standard_normal(int(0.25 * SR)))
    gum *= np.exp(-np.arange(len(gum)) / (0.045 * SR)) * zarf(len(gum), 0.010, 0.05)
    K['vbas'].ekle(t0, gum, 0.0, 0.20)

    # ---- KART: 60.0 / 61.25 / 62.5 s -- uc yumusak telli ton (alt oktavla ciftli, govdeli; saf akortlu) -------
    for q, (tk, ad) in enumerate(zip(T_KART, KART_TONLARI)):
        if '--kartsiz' in sys.argv:           # olcum: akorun kendi kuyrugu (kart tonlari olmadan)
            break
        m = nn(ad)
        c = saf_e(m)
        g = 4.5 * (1.5, 1.5, 1.7)[q]
        K['kart'].ekle(tk, telli(m, 2.4, 0.42, rng_k, parlak=0.84, atak=0.005, yavas=1.9, cent=c), 0.0, 0.030 * g)
        K['kart'].ekle(tk, telli(m - 12, 2.4, 0.48, rng_k, parlak=0.80, atak=0.006, yavas=1.9, cent=c), 0.0,
                       0.013 * g * (1.0, 1.0, 0.4)[q])      # uclunun (Sol#) alt oktavi hafif
        K['kart'].ekle(tk, tus(m, int(0.5 * SR), 2000.0, rng_k, tau_d=0.4, tut=0.2, birak=1.2, sonum=0.8, faz0=0.0, cent=c),
                       0.0, 0.011 * g)

    # ---- LOGO: 65.000 / 65.625 / 66.250 / 66.875 s, sonra 67.5'te Mi major ---------------------------------
    for q, (tl, ad) in enumerate(zip(T_LOGO, LOGO_NOTALARI)):
        m = nn(ad)
        c = saf_e(m)
        g = (1.0, 0.95, 0.92, 0.90)[q]
        K['logo'].ekle(tl, telli(m, 3.0, 0.65, rng_l, parlak=0.86, atak=0.0045, yavas=2.4, cent=c), 0.0, 0.210 * g)
        if nn('B3') <= m - 12 and m % 12 != 8:      # alt oktav ciftlemesi: 245 Hz ustunde ve uclu (Sol#) haric
            K['logo'].ekle(tl, telli(m - 12, 3.0, 0.72, rng_l, parlak=0.82, atak=0.006, yavas=2.4, cent=c), 0.0, 0.080 * g)
        K['logo'].ekle(tl, tus(m, int(0.5 * SR), 2300.0, rng_l, tau_d=0.4, tut=0.2, birak=1.2, sonum=0.8, faz0=0.0, cent=c),
                       0.0, 0.080 * g)
    t1 = T_SON_AKOR
    for q, m in enumerate(nl(LOGO_AKORU['tel'])):
        K['logo'].ekle(t1, telli(m, 2.8, 0.60, rng_l, parlak=0.85, atak=0.005, yavas=2.2, birak=0.5, cent=saf_e(m)), 0.0,
                       0.065 * (0.75 if m % 12 == 8 else 1.0))
    for q, m in enumerate(nl(LOGO_AKORU['yayli'])):
        sig = yayli(m, int(2.6 * SR), 1500.0, atak=0.06, birak=0.6, tohum=1200 + q, det=6.0, vib_c=3.5, derece=3,
                    pan_gen=0.35 * min(1.0, hz(m) / 330.0), tut=0.6, sonum=0.45, nosc=5, cent=saf_e(m))
        K['logo'].ekle(t1, sig, 0.0, 0.052 * (0.7 if m % 12 == 8 else 1.0))
    ftl = f_taban(LOGO_AKORU['kok'])
    nlb = int(3.2 * SR)
    tb = np.arange(nlb) / SR
    el = zarf(nlb, 0.07, 0.8) * np.exp(-np.maximum(tb - 0.7, 0.0) / 0.55)
    K['lbas'].ekle(t1, el * bas_kismi(ftl, 2, t1, nlb), 0.0, 0.085)                  # bas-2 (Mi1) hafif
    K['lbas'].ekle(t1, bas1_notasi('E', 4, t1, int(2.4 * SR), atak=0.07, birak=0.6, tut=0.7, sonum=0.55), 0.0, 0.10)
    yb = yayli_bas(nn('E2'), int(2.4 * SR), 700.0, 395, atak=0.07, birak=0.6, tut=0.7, sonum=0.55)
    K['lbas'].ekle(t1, yb, 0.0, 0.06)                                                # bas-1'in yayli govdesi (telefon)
    return K


# ----------------------------------------------------------------------------
# 5) MIKS
# ----------------------------------------------------------------------------
def egri(tablo, merkez=False, basamak=()):
    """Olcu dB tablosundan ornek-basi kazanc egrisi (dB'de dogrusal). merkez=False: degerler olcu BASLARINDA;
    merkez=True: olcu ORTALARINDA (ANA fader). basamak: bu olculerde onceki deger olcu cizgisine kadar tutulur."""
    ilk = next(i for i, v in enumerate(tablo) if v is not None)
    val = [tablo[ilk] if v is None else v for v in tablo]
    tx = [olcu_basi(i + 1) + (OLCU / 2.0 if merkez else 0.0) for i in range(24)]
    for no in basamak:
        tx.append(olcu_basi(no) - 0.06 * SR)
        val.append(val[no - 2])
    sira = np.argsort(tx)
    g = np.interp(np.arange(N), np.array(tx, dtype=float)[sira], np.array(val, dtype=float)[sira])
    return 10 ** (g / 20.0)


def mod_gecikme(x, taban_ms, derinlik_ms, hiz, faz, derinlik2_ms=0.0, hiz2=0.0):
    idx = np.arange(len(x), dtype=np.float64)
    d = taban_ms + derinlik_ms * np.sin(2 * np.pi * hiz * idx / SR + faz)
    if derinlik2_ms:
        d = d + derinlik2_ms * np.sin(2 * np.pi * hiz2 * idx / SR + 1.7 * faz)
    return np.interp(idx - d * SR / 1000.0, idx, x, left=0.0)


def topluluk(x, islak=0.5):
    """Yayli 'ensemble' korosu: 3 module gecikme hatti, 120 derece fazli."""
    y = np.zeros_like(x)
    mono = x.mean(axis=0)
    hat = [mod_gecikme(mono, 5.2, 1.1, 0.63, f, 0.22, 5.9) for f in (0.0, 2.094, 4.189)]
    y[0] = (1 - 0.45 * islak / 0.5) * x[0] + islak * hat[0] + 0.6 * islak * hat[1]
    y[1] = (1 - 0.45 * islak / 0.5) * x[1] + islak * hat[2] + 0.6 * islak * hat[1]
    return y


# --- Konser salonu durtu yaniti ----------------------------------------------------------------------
# Ussel sonumlu gurultu; sonum suresi (RT60) frekansa gore SUREKLI degisir (oktav bantlari, kosinus-kare
# gecisli -> toplamlari 1). Tizler cabuk soner (karanlik, ipeksi kuyruk). Peslerde dar, tizlerde genis.
# On gecikme 30 ms, yogun ve duzensiz erken yansimalar (tarak etkisi yok).
_RT_MERKEZ = [31.5, 63.0, 125.0, 250.0, 500.0, 1000.0, 2000.0, 4000.0, 8000.0, 16000.0]
_RT_CARPAN = [0.80, 0.92, 1.02, 1.06, 1.04, 1.00, 0.84, 0.60, 0.38, 0.24]
_RT_EGIM = [0.45, 0.75, 0.95, 1.00, 1.00, 0.95, 0.82, 0.60, 0.36, 0.18]     # baslangic spektrumu (karanlik)


def salon_ir(rt_orta, uzunluk, on_gecikme=0.030, tohum=11, genislik=1.0):
    """Tek (mono) sonumlu gurultu yaniti h kurulur; sol ve sag kanal ayni GENLIK spektrumunu tasir, yalnizca
    fazlari farklidir:  H_L = H e^{+j th/2},  H_R = H e^{-j th/2}.  th(f): frekans boyunca yumusak rastgele faz,
    peslerde ~0 (dar, mono), tizlerde genis. Boylece tutulan her ton iki kanalda ESIT enerjiyle cinlar (yalin
    pasajlarda sol/sag dengesi kaymaz), kanallar arasi korelasyon ise e^{-w^2/2} ile ayarlanir."""
    r = np.random.RandomState(tohum)
    n = int(uzunluk * SR)
    t = np.arange(n) / SR
    W = np.fft.rfft(r.standard_normal(n))
    lf = np.log2(np.maximum(np.fft.rfftfreq(n, 1.0 / SR), 1.0))
    h = np.zeros(n)
    nb = len(_RT_MERKEZ)
    for i, fc in enumerate(_RT_MERKEZ):
        d = lf - np.log2(fc)
        mask = np.where(np.abs(d) < 1.0, np.cos(np.pi * d / 2.0) ** 2, 0.0)
        if i == 0:
            mask = np.where(d < 0, 1.0, mask)
        if i == nb - 1:
            mask = np.where(d > 0, 1.0, mask)
        h += np.fft.irfft(W * mask, n) * 10 ** (-3.0 * t / (rt_orta * _RT_CARPAN[i])) * _RT_EGIM[i]
    h *= (1.0 - np.exp(-t / 0.022))                           # daginik alanin yumusak kurulusu
    # erken yansimalar: 9-95 ms arasinda 26 duzensiz, yumusatilmis vurus (toplam enerjinin ~%14'u)
    e = np.zeros(n)
    for k in range(26):
        p_ = int((0.009 + 0.086 * r.rand() ** 1.3) * SR)
        e[p_] += r.choice([-1.0, 1.0]) * np.exp(-p_ / (0.045 * SR))
    yum = np.hanning(13)
    e = np.convolve(e, yum / yum.sum(), mode='same')
    h = h + e * np.sqrt(0.16 * np.sum(h ** 2) / np.sum(e ** 2))
    h *= 0.5 + 0.5 * np.cos(np.pi * np.clip((t - (uzunluk - 0.4)) / 0.4, 0, 1))        # ucu yumusat
    D = int(on_gecikme * SR)
    nbuf = D + n + int(0.06 * SR)
    buf = np.zeros(nbuf)
    buf[D:D + n] = h
    H = np.fft.rfft(buf)
    f = np.fft.rfftfreq(nbuf, 1.0 / SR)
    g = r.standard_normal(len(f))
    cek = np.hanning(int(2 * 40.0 / f[1]) | 1)                # ~40 Hz'lik yumusatma -> ~+-12 ms dagilma
    g = np.convolve(g, cek / np.sqrt(np.sum(cek ** 2)), mode='same')
    w = genislik * np.interp(np.log2(np.maximum(f, 1.0)), np.log2([60.0, 125.0, 250.0, 500.0, 1000.0, 2000.0, 4000.0]),
                             [0.08, 0.22, 0.60, 1.00, 1.35, 1.55, 1.65])
    th = w * g
    ir = np.vstack([np.fft.irfft(H * np.exp(0.5j * th), nbuf), np.fft.irfft(H * np.exp(-0.5j * th), nbuf)])
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True))     # kanal basina birim enerji
    return ir


def yanki(gonderim, ir, faz=None):
    """Salon: (faz verilirse) gonderim hafifce module edilmis bir gecikmeden gecer (+-0.8 ms, 0.45 Hz; yalnizca montaj
    salonlarinda), sonra konvolusyon. Boylece tutulan bir tonun salon donusu kuru sesle SABIT bir faz iliskisinde kalmaz: sol/sag dengesi
    kaymaz (v1'de tutulan korno notalarinda 1.9 dB'ye varan kayma) ve kuyrukta duragan 'oda modu' olusmaz."""
    g = gonderim
    g = ss.sosfilt(ss.butter(2, 140.0, 'high', fs=SR, output='sos'), g, axis=-1)     # pesler salona gitmez
    out = np.zeros((2, N))
    for ch in range(2):
        gm = g[ch] if faz is None else mod_gecikme(g[ch], 5.0, 0.8, 0.45, faz)     # iki kanalda ayni: genislik degismez
        out[ch] = ss.fftconvolve(gm, ir[ch])[:N]
    return out


RT_SALON = 3.0          # montaj salonu, orta bant RT60 (s): buyuk konser salonu (katedral degil)
RT_UZUN = 2.8           # varis akorunun salonu (v1: 3.6 s; kuyruk kilise hizinda sonuyordu)
DONUS_DB = {'salon': -4.5, 'orta': -4.5, 'tema': -4.5, 'uzun': 0.0, 'logo': 0.0}      # salon donus seviyeleri (dB)
MONTAJ = ('motor', 'tel', 'motor2', 'ped', 'ped2', 'ust', 'korno', 'tyay', 'bas1', 'bas2', 'bas4', 'bas3', 'hale',
          'cel', 'timp')


def miks(K):
    kuru = np.zeros((2, N))
    gon_ = {ad: np.zeros((2, N)) for ad in DONUS_DB}
    govdeler = {}
    ana = egri(ANA, merkez=True)
    tt = np.arange(N) / SR
    # 57.5 s'de butun hareketli sesler durur: montaj kanallari 80 ms'de kapanir (kuru sinyal)
    kapi = 0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 57.5) / 0.08, 0, 1))
    for ad, (kaz, gon, salon) in MIKS.items():
        x = K[ad].x
        if ad in ('ped', 'ped2', 'ust', 'tyay'):
            x = topluluk(x, islak=0.5 if ad != 'tyay' else 0.35)
        if ad == 'ped':                  # olcu 1-5: ped ayni zamanda bas; 95 Hz alti yok
            x = ss.sosfilt(ss.butter(2, 95.0, 'high', fs=SR, output='sos'), x, axis=-1)
        if ad == 'ped2':                 # olcu 6+: 150 Hz alti kilitli bas sinuslerine birakilir (vuru olmasin)
            x = ss.sosfilt(ss.butter(4, 135.0, 'high', fs=SR, output='sos'), x, axis=-1)
        if ad in ('hale', 'cel'):        # yayli basin 125 Hz alti yok (temeller kilitli sinuslerde)
            x = ss.sosfilt(ss.butter(2, 125.0, 'high', fs=SR, output='sos'), x, axis=-1)
        if ad in GENIS:
            o_, y_ = 0.5 * (x[0] + x[1]), 0.5 * (x[0] - x[1]) * GENIS[ad]
            x = np.vstack([o_ + y_, o_ - y_])
        satir = DINAMIK_ES.get(ad, ad)
        if satir in DINAMIK:
            x = x * egri(DINAMIK[satir], basamak=BASAMAK.get(satir, ()))[None, :]
        if ad in MONTAJ:
            x = x * (ana * kapi)[None, :]
        x = x * 10 ** (kaz / 20.0)
        govdeler[ad] = x
        kuru += x
        gon_[salon] += gon * x
    # Varis aninda montaj salonlarinin donusu 0.35 s icinde ~22 dB cekilir: onceki armoninin (Si major: Re#, Fa#)
    # kuyrugu yeni akoru bulandirmasin; akorun kendi salonu devralir.
    cek = (1.0 - 0.92 * (0.5 - 0.5 * np.cos(np.pi * np.clip((tt - 57.5) / 0.35, 0, 1))))[None, :]
    islak = yanki(gon_['salon'], salon_ir(RT_SALON, 4.0, on_gecikme=0.025, tohum=11, genislik=2.0), faz=0.0) * db(DONUS_DB['salon']) * cek
    ir_dar = salon_ir(RT_SALON, 4.0, on_gecikme=0.025, tohum=23, genislik=1.0)          # ayni salon, dar yerlesim
    islak_orta = yanki(gon_['orta'], ir_dar, faz=1.0) * db(DONUS_DB['orta']) * cek
    islak_tema = yanki(gon_['tema'], ir_dar, faz=2.2) * db(DONUS_DB['tema']) * cek
    islak_uzun = yanki(gon_['uzun'], salon_ir(RT_UZUN, 4.2, on_gecikme=0.034, tohum=39, genislik=0.35)) * db(DONUS_DB['uzun'])
    islak_logo = yanki(gon_['logo'], salon_ir(RT_SALON, 4.0, tohum=65, genislik=0.5)) * db(DONUS_DB['logo'])
    govdeler['islak'] = islak + islak_orta
    govdeler['islak_tema'] = islak_tema
    govdeler['islak_uzun'] = islak_uzun + islak_logo
    return kuru + islak + islak_orta + islak_tema + islak_uzun + islak_logo, govdeler


# ----------------------------------------------------------------------------
# 6) MASTER
# ----------------------------------------------------------------------------
def k_agirlik(x):
    """ITU-R BS.1770 K-agirliklama (48 kHz katsayilari)."""
    b1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
    a1 = [1.0, -1.69065929318241, 0.73248077421585]
    b2 = [1.0, -2.0, 1.0]
    a2 = [1.0, -1.99004745483398, 0.99007225036621]
    return ss.lfilter(b2, a2, ss.lfilter(b1, a1, x, axis=-1), axis=-1)


def lufs_butunlesik(x):
    """BS.1770-4 butunlesik ses yuksekligi: 400 ms blok, %75 ortusme, -70 mutlak / -10 LU goreli kapi."""
    y = k_agirlik(x)
    blok, adim = int(0.4 * SR), int(0.1 * SR)
    cs = np.concatenate([np.zeros((2, 1)), np.cumsum(y ** 2, axis=1)], axis=1)
    bas = np.arange(0, x.shape[1] - blok + 1, adim)
    z = ((cs[:, bas + blok] - cs[:, bas]) / blok).sum(axis=0)
    l = -0.691 + 10 * np.log10(z + 1e-20)
    z1 = z[l > -70.0]
    esik = -0.691 + 10 * np.log10(z1.mean()) - 10.0
    return -0.691 + 10 * np.log10(z[(l > -70.0) & (l > esik)].mean())


def sinirla(x, tavan_db):
    """Ileri bakisli seffaf tepe sinirlayici (yalnizca emniyet; yukselisi duzlestirmemeli)."""
    tavan = 10 ** (tavan_db / 20.0)
    tepe = np.max(np.abs(x), axis=0)
    gerek = np.minimum(1.0, tavan / np.maximum(tepe, 1e-9))
    w = int(0.006 * SR)
    g = minimum_filter1d(gerek, size=2 * w + 1, mode='nearest')
    win = np.hanning(2 * w + 1)
    g = np.convolve(np.pad(g, w, mode='edge'), win / win.sum(), mode='valid')
    g = np.minimum(g, gerek)
    return x * g[None, :], float(20 * np.log10(g.min())), float(np.mean(g < 0.989))


def gercek_tepe_db(x):
    return float(20 * np.log10(np.max(np.abs(ss.resample_poly(x, 4, 1, axis=-1)))))


def master(x):
    # 23 Hz yuksek geciren (2. derece): 27.5-35 Hz temelleri yasar, DC ve ses alti gider.
    # Baska master EQ'su ve alcak geciren YOK: ton dengesi calgilarda ve mikste kuruldu.
    x = ss.sosfilt(ss.butter(2, 23.0, 'high', fs=SR, output='sos'), x, axis=-1)
    # 120 Hz alti mono ve ortada: yan (S) sinyale 120 Hz sifir-fazli yuksek geciren
    orta, yan = 0.5 * (x[0] + x[1]), 0.5 * (x[0] - x[1])
    yan = ss.sosfiltfilt(ss.butter(2, 120.0, 'high', fs=SR, output='sos'), yan)
    x = np.vstack([orta + yan, orta - yan])
    x = x - x.mean(axis=1, keepdims=True)
    # emniyet: ilk 2 ms'de sifirdan cik; 71.0-71.5 s arasinda sifira in, sonrasi tam sessizlik
    nf = int(0.002 * SR)
    x[:, :nf] *= (0.5 - 0.5 * np.cos(np.pi * np.arange(nf) / nf))
    f0_, f1_ = int(71.0 * SR), T_SESSIZ
    x[:, f0_:f1_] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(f1_ - f0_) / (f1_ - f0_))
    x[:, f1_:] = 0.0
    gr, oran = 0.0, 0.0
    y = x
    for _i in range(5):                      # kazanc <-> sinirlayici birkac turda oturur
        l = lufs_butunlesik(y)
        x = x * 10 ** ((HEDEF_LUFS - l) / 20.0)
        y, gr, oran = sinirla(x, TAVAN_DB)
    return y, gr, oran


def main():
    burada = os.path.dirname(os.path.abspath(__file__))
    gd = os.path.join(burada, '_govde')
    if '--oku' in sys.argv and os.path.isdir(gd):          # gelistirme: kanallari diskten oku (yalnizca miks degisti)
        K = {}
        for ad in MIKS:
            K[ad] = Kanal()
            K[ad].x = np.load(os.path.join(gd, ad + '.npy')).astype(np.float64)
    else:
        K = icra()
        if '--yaz' in sys.argv:
            os.makedirs(gd, exist_ok=True)
            for ad in MIKS:
                np.save(os.path.join(gd, ad + '.npy'), K[ad].x.astype(np.float32))
    x, govdeler = miks(K)
    y, gr, oran = master(x)
    assert y.shape == (2, N)
    sf.write(os.path.join(burada, '_muzik_kartsiz.wav' if '--kartsiz' in sys.argv else 'muzik.wav'), y.T, SR, subtype='PCM_24')
    print('muzik.wav yazildi: %.3f s, LUFS %.2f, ornek tepe %.2f dBFS, gercek tepe %.2f dBFS, '
          'sinirlayici en cok %.2f dB (orneklerin %% %.3f\'inde >0.1 dB)'
          % (N / SR, lufs_butunlesik(y), 20 * np.log10(np.abs(y).max()), gercek_tepe_db(y), gr, 100 * oran))
    if '--govde' in sys.argv:                # gelistirme: kanal kanal seviye dokumu
        def rmsdb(a, t0, t1):
            s = a[:, int(t0 * SR):int(t1 * SR)]
            return 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-12)
        bol = [('o1', 0, 2.5), ('o2-5', 2.5, 12.5), ('o6-9', 12.5, 22.5), ('o10-13', 22.5, 32.5), ('o14-17', 32.5, 42.5),
               ('o18-19', 42.5, 47.5), ('o20-23', 47.5, 57.5), ('varis', 57.5, 59.0), ('kart', 60, 63), ('logo', 65, 69)]
        print('%-10s' % 'kanal' + ''.join('%8s' % b[0] for b in bol))
        tum = dict(govdeler)
        tum['TOPLAM'] = x
        for ad, a in tum.items():
            print('%-10s' % ad + ''.join('%8.1f' % rmsdb(a, b[1], b[2]) for b in bol))
        if '--govde-yaz' in sys.argv:
            os.makedirs(gd, exist_ok=True)
            kaz = 10 ** ((HEDEF_LUFS - lufs_butunlesik(x)) / 20.0)
            for ad, a in govdeler.items():
                np.save(os.path.join(gd, 'miks_' + ad + '.npy'), (a * kaz).astype(np.float32))


if __name__ == '__main__':
    main()
