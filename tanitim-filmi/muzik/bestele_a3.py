#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bestele.py  --  "Kenz" marka filmi icin ozgun muzik, yorum A3
==============================================================
A yorumunun (sicak klavye + synth minimalizmi) yeniden yazimi: kornolar ve sicak yaylilar, yuvarlak analog synth
pedleri, arp + yumusak piyano + synth tus "motor", bes katmanli bas temeli ve gercek, soylenebilir bir tema.
ORG YOK: kilise orgu, boru orgu, cekmeceli org, harmonyum, koro ya da org benzeri hicbir ses kullanilmadi.

Hibrit yontem
  * GERCEK KAYITLI calgi ornekleri: fluidsynth + SoundFont
        FluidR3_GM.sf2 (MIT)          : Strings, French Horns, Contrabass, Yamaha Grand Piano
        GeneralUser GS 2.0.3 (serbest): Fast Strings, French Horns, Solo French Horn, Orchestral Harp, Grand Piano
    ve VSCO-2-CE'den (CC0) tek bir orkestra bas davulu vurusu (kaynak/BDrumNewhit_v3_rr1_Sum.wav).
  * Ornekler "nota bankasi" olarak tek tek KURU basilir (yanki / koro kapali), akordu olculup pitch-bend ile
    duzeltilir, seviyesi esitlenir; sonra numpy'de ORNEK HASSASIYETINDE izgaraya yerlestirilir ve her notaya
    seviye / parlaklik / zarf islenir. Ayni olaylar calgi basina bir MIDI dosyasi olarak da yazilir (midi/).
  * Bas katmanlari 2-4 (saf sinus), pedler ve tus govdeleri numpy'de sentezlenir (tam armonik, ortusmesiz).
  * Miks, konser salonu yankisi (kendi durtu yanitim) ve master numpy / scipy.
  * Besteci (Claude) DUYAMAZ: parca kurularak yazildi, olculerek dogrulandi (olc.py, midi_kontrol.py).

Bolumler:  1) IZGARA   2) NOTA (eser, okunabilir veri)   3) ORNEKLEYICI (fluidsynth)
           4) SENTEZ   5) ICRA   6) MIKS   7) MASTER

DEPO NOTU
  Bu dosya depodaki kopyadir (tanitim-filmi/muzik/bestele_a3.py): musterinin once sectigi A3 kaydi; A4 (bestele.py) ve
  A4g (bestele_a4g.py) bunun ustune kuruldu ve olcumlerde karsilastirma dosyasi budur.  Calisma dizinindeki ozgun betikten
  farki yalnizca dosya yollari (ortam degiskenleri, sf/, kaynak/), cikti dizini (a3/, --cikti) ve bu aciklamadir; ses
  ureten kod aynidir ve bu kopyanin da ayni md5'i urettigi dogrulanmistir:
      a3/muzik.wav  md5 2ea8fc2827713d99df353d0b5180bf99   (72.5 s, 48 kHz, 24 bit, -16 LUFS)
  Dis dosyalar: `bash kaynak_indir.sh` ve `apt install fluidsynth fluid-soundfont-gm`.  Adi gecen olc.py ve
  midi_kontrol.py calisma dizininde kalmistir; depodaki olcum betikleri olcum/ altindadir.
Calistirma:  python3 bestele_a3.py                 -> a3/muzik.wav (+ a3/midi/*.mid, a3/_akort.json); deterministik (ayni md5)
             python3 bestele_a3.py --govde         -> ayrica kanal kanal seviye dokumu ve _govde.npy (olcum betikleri icin)
             python3 bestele_a3.py --cikti DIZIN   -> ciktilar DIZIN'e
Ortam degiskenleri (istege bagli): KENZ_SF_FLUIDR3, KENZ_SF_GU, KENZ_MUZIK_KAYNAK, KENZ_MUZIK_ONBELLEK (bkz. bestele.py).
"""
import os
import sys
import json
import hashlib
import subprocess
import tempfile
import numpy as np
import scipy.signal as ss
from scipy.ndimage import minimum_filter1d
import soundfile as sf

BURADA = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------
# 1) IZGARA  (A yorumuyla birebir ayni)
# ----------------------------------------------------------------------------
SR = 48000
BPM = 96
VURUS = 30000            # 0.625 s
ONALTI = 7500            # 0.15625 s
OLCU = 120000            # 2.5 s
N = int(72.5 * SR)       # 3 480 000 ornek
T_VARIS = 23 * OLCU      # 57.5 s
T_KART = [int(60.0 * SR), int(61.25 * SR), int(62.5 * SR)]
T_LOGO = [int(65.0 * SR) + i * VURUS for i in range(4)]
T_SON_AKOR = int(67.5 * SR)
T_SESSIZ = int(71.5 * SR)
HEDEF_LUFS = -16.0
TAVAN_DB = -2.0


def ob(no, vurus=0.0):
    """Olcu no (1'den) + vurus (0..4, kesirli olabilir) -> ornek indeksi."""
    return (no - 1) * OLCU + int(round(vurus * VURUS))


# ----------------------------------------------------------------------------
# 2) NOTA  (eser)
# ----------------------------------------------------------------------------
# Ton: Do# minor / Mi major. Yalnizca uc sesli akorlar ve acik (sus) sesler.
#   olcu 1        C#m (acilis)
#   olcu 2-9      | C#m | C#m | A | A | E | E | B | B |      (samimi)
#   olcu 10-17    | C#m | C#m | A | A | E | E | B | B |      (buyuyen; olcu 14 = "gun dogumu")
#   olcu 18-23    | C#m | A | E/G# | B | A | Bsus4 -> B |    (armonik ritim 1 olcu)
#   olcu 24       E (57.5 s VARIS: kok durumunda, genis dizilim)
_AD = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def nn(s):
    return 12 * (int(s[-1]) + 1) + _AD[s[:-1]]


def nl(s):
    return [nn(x) for x in s.split()] if s else []


def hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


AKOR = {1: 'C#m', 2: 'C#m', 3: 'C#m', 4: 'A', 5: 'A', 6: 'E', 7: 'E', 8: 'B', 9: 'B',
        10: 'C#m', 11: 'C#m', 12: 'A', 13: 'A', 14: 'E', 15: 'E', 16: 'B', 17: 'B',
        18: 'C#m', 19: 'A', 20: 'E/G#', 21: 'B', 22: 'A', 23: 'Bsus4>B'}

# --- TEMA -------------------------------------------------------------------
# (olcu, vurus, sure_vurus, nota).  Motif: uzun nota + yukari adim + uzun nota.
# Ayni uc ses (Mi-Fa#-Sol#) once Do# minorde (olcu 10), sonra bir oktav ustte Mi majorde
# (olcu 14, gun dogumu) duyulur; tek anlamli sicrama Si3 -> Mi4 (tam dortlu) tam o andadir.
TEMA = [
    (10, 0, 3, 'E3'), (10, 3, 1, 'F#3'), (11, 0, 4, 'G#3'),
    (12, 0, 3, 'A3'), (12, 3, 1, 'B3'), (13, 0, 2, 'C#4'), (13, 2, 2, 'B3'),
    (14, 0, 3, 'E4'), (14, 3, 1, 'F#4'), (15, 0, 4, 'G#4'),
    (16, 0, 3, 'F#4'), (16, 3, 1, 'E4'), (17, 0, 4, 'D#4'),
]
# Olcu 6-9: temanin ikinci yarisi, tek korno, cok hafif (on duyum)
TEMA_PARCA = [(6, 0, 3, 'E4'), (6, 3, 1, 'F#4'), (7, 0, 4, 'G#4'),
              (8, 0, 3, 'F#4'), (8, 3, 1, 'E4'), (9, 0, 4, 'D#4')]
# Olcu 18-23: tema bir oktav ustte (ana ses), oktav alti ile ciftlenir; dort olcude sikistirilmis
# tema + iki olculuk tirmanis; parcanin en tiz notasi Mi6 olcu 23'te (4-3 gecikmesi), varista Mi6.
TEMA_DORUK = [
    (18, 0, 2, 'E4'), (18, 2, 1, 'F#4'), (18, 3, 1, 'G#4'),
    (19, 0, 2, 'A4'), (19, 2, 1, 'B4'), (19, 3, 1, 'C#5'),
    (20, 0, 2, 'E5'), (20, 2, 1, 'F#5'), (20, 3, 1, 'G#5'),
    (21, 0, 3, 'F#5'), (21, 3, 1, 'G#5'),
    (22, 0, 2, 'A5'), (22, 2, 1, 'B5'), (22, 3, 1, 'C#6'),
    (23, 0, 2, 'E6'), (23, 2, 2, 'D#6'),
]

# --- MOTOR (kesintisiz onaltilik arpej) ---------------------------------------
# Yuvalar (pesten tize akor sesleri); desenlerdeki sayilar yuva indeksidir.
# x.5 = iki yuva arasindaki gecis notasi: akorun pentatonik komsusu (yedili / tritona olusturmaz).
MOTOR_YUVA = {   # acik dizilim: kok - besli - oktav - onlu; uclu yalnizca ~500 Hz ustunde (pes ucluler bulandirir)
    'I':   {'C#m': 'C#4 G#4 C#5 E5 G#5', 'A': 'A3 E4 A4 C#5 E5', 'E': 'B3 E4 B4 E5 G#5',
            'B': 'B3 F#4 B4 D#5 F#5', 'Bacik': 'B3 F#4 B4 F#5 B5'},
    'II':  {'C#m': 'C#4 G#4 C#5 E5 G#5 C#6', 'A': 'A3 E4 A4 C#5 E5 A5', 'E': 'E4 B4 E5 G#5 B5 E6',
            'B': 'B3 F#4 B4 D#5 F#5 B5', 'Bacik': 'B3 F#4 B4 F#5 B5 B5'},
    'III': {'C#m': 'C#4 G#4 C#5 E5 G#5 C#6', 'A': 'E4 A4 C#5 E5 A5 C#6', 'E/G#': 'B3 E4 B4 E5 G#5 B5',
            'B': 'B3 F#4 B4 D#5 F#5 B5', 'Bsus4': 'B3 F#4 B4 E5 F#5 B5'},
}
MOTOR_DESEN = {
    'ac':   [0, 2, 0, 2,  0, 2, 1, 2,  0, 1, 2, 1,  0, 1, 2, 3],     # acilis: besli -> +uclu -> +oktav
    'd1':   [0, 1, 2, 3,  2, 1, 2, 1,  0, 1, 2, 3,  2, 1, 2, 1],
    'd1b':  [0, 1, 2, 3,  2, 1, 2, 1,  0, 1, 2, 3,  2, 3, 2, 1],
    'd2':   [0, 1, 2, 3,  4, 3, 2, 1,  0, 1, 2, 3,  4, 3, 2, 1],
    'd2b':  [0, 1, 2, 3,  4, 3, 2, 1,  0, 2, 3, 4,  3, 2, 1, 2],
    'd3':   [0, 1, 2, 3,  1, 2, 3, 4,  2, 3, 4, 3,  2, 1, 2, 1],
    'd3b':  [0, 1, 2, 3,  1, 2, 3, 4,  2, 3, 4, 3.5,  3, 2.5, 2, 1.5],  # son vurusta inen dizi
    'g1':   [0, 1, 2, 3,  2, 3, 4, 5,  4, 3, 2, 3,  4, 3, 2, 1],
    'g1b':  [0, 1, 2, 3,  2, 3, 4, 5,  4, 3.5, 3, 2.5,  2, 1.5, 1, 0.5],  # iki vurusluk inen dizi
    'z1':   [0, 1, 2, 3,  2, 3, 4, 5,  3, 4, 5, 4,  3, 2, 3, 2],
    'z2':   [0, 1, 2, 3,  2, 3, 4, 5,  4, 3.5, 3, 2.5,  2, 3, 4, 5],
    'kosu': [0, 1, 2, 3,  1, 2, 3, 4,  2, 3, 4, 5,  3, 4, 4.5, 5],   # varisa kosu
}
# olcu -> (bolum, desen); olcu 8 ve 16'nin son vurusunda Re# yok (tema Mi'den gecer), olcu 23 iki akor
MOTOR_PLAN = {1: ('I', 'ac'), 2: ('I', 'd1'), 3: ('I', 'd1b'), 4: ('I', 'd1'), 5: ('I', 'd1b'),
              6: ('I', 'd2'), 7: ('I', 'd2b'), 8: ('I', 'd2'), 9: ('I', 'd2b'),
              10: ('II', 'd3'), 11: ('II', 'd3b'), 12: ('II', 'd3'), 13: ('II', 'd3b'),
              14: ('II', 'g1'), 15: ('II', 'g1b'), 16: ('II', 'g1'), 17: ('II', 'g1b'),
              18: ('III', 'z1'), 19: ('III', 'z2'), 20: ('III', 'z1'), 21: ('III', 'z2'),
              22: ('III', 'z1'), 23: ('III', 'kosu')}

# Motorun "sol eli": her vurusta yumusak bir pes nota (bas notasi, oktav oktav degisir: pes - tiz - pes - tiz).
# Kesmeler vurusa dustugu icin vurus boylece yumusak ama acik duyulur (davul / nabiz sesi yok).
SOL_EL = {'C#m': ('C#3', 'C#4'), 'A': ('A2', 'A3'), 'E': ('E3', 'E4'), 'B': ('B2', 'B3'),
          'E/G#': ('G#2', 'G#3'), 'Bsus4': ('B2', 'B3')}

# --- PED (tutulan akorlar): orta yaylilar + analog synth ped -------------------
PED = {1: 'C#4 G#4', 2: 'C#4 G#4', 3: 'C#4 G#4', 4: 'A3 E4', 5: 'A3 E4',     # olcu 1-9: yalnizca kok + besli (acik besli; ucluyu motor verir)
       6: 'E4 B4', 7: 'E4 B4', 8: 'B3 F#4', 9: 'B3 F#4',                  # olcu 10'dan sonra acik dizilimli uc ses (altili / besli)
       10: 'C#4 G#4 E5', 11: 'C#4 G#4 E5', 12: 'C#4 A4 E5', 13: 'C#4 A4 E5',
       14: 'B3 G#4 E5', 15: 'B3 G#4 E5', 16: 'B3 F#4 B4', 17: 'B3 F#4 D#5',
       18: 'C#4 G#4 E5', 19: 'C#4 A4 E5', 20: 'B3 G#4 E5', 21: 'B3 F#4 D#5',
       22: 'C#4 A4 E5', 23: ('B3 F#4 E5', 'B3 F#4 D#5')}       # 23: Bsus4 -> B (ust seste 4-3)
# Tiz yaylilar: gun dogumunda (olcu 14) girer; acik besli/oktav
TIZ = {14: 'B4 B5', 15: 'B4 B5', 16: 'B4 B5', 17: 'B4 B5',
       18: 'C#5 G#5', 19: 'C#5 A5', 20: 'B4 B5', 21: 'B4 B5', 22: 'C#5 A5', 23: 'B4 B5'}
# Kornolar olcu 22-23'te temayi yaylilara birakip armoniyi tutar
KORNO_ARMONI = {22: 'A3 E4', 23: 'B3 F#4'}

# --- BAS TEMELI (bes katman) ----------------------------------------------------
# Katman 1 (duyulan bas cizgisi; kontrbas + cello ornekleri): (olcu, vurus, sure_vurus, nota)
#   Cizgi en kucuk hareketle yurur ve temaya ters hareket eder:
#   Mi2 - Si2 | Do#3 - La2 - Mi2 - Si2 | Do#3 - La2 - Sol#2 - Si2 - La2 - Si2 || Mi2
#   Gecis notalari (yalnizca katman 1): olcu 11 Si2, 13 Fa#2, 15 Sol#2, 18 Si2.
BAS1 = [(6, 0, 4, 'E2'), (7, 0, 4, 'E2'), (8, 0, 4, 'B2'), (9, 0, 4, 'B2'),
        (10, 0, 4, 'C#3'), (11, 0, 3, 'C#3'), (11, 3, 1, 'B2'),
        (12, 0, 4, 'A2'), (13, 0, 3, 'A2'), (13, 3, 1, 'F#2'),
        (14, 0, 4, 'E2'), (15, 0, 3, 'E2'), (15, 3, 1, 'G#2'),
        (16, 0, 4, 'B2'), (17, 0, 4, 'B2')]
for _no, _n4 in ((18, 'C#3 C#3 C#3 B2'), (19, 'A2 A2 A2 A2'), (20, 'G#2 G#2 G#2 G#2'),
                 (21, 'B2 B2 B2 B2'), (22, 'A2 A2 A2 A2'), (23, 'B2 B2 B2 B2')):
    for _i, _s in enumerate(_n4.split()):            # olcu 18-23: yumusak atakli dortlukler
        BAS1.append((_no, _i, 1, _s))
# Derin katmanlar (sentez, saf sinus, faz-uyumlu): (ilk olcu, olcu sayisi, katman-1 perdesi f1)
#   K2 = f1/2 (oktav alti)      K3 = f1/4 (>= 27 Hz ise)      K4 = 3/4 f1 (K2'nin tam 3:2 saf beslisi)
#   Do#: 69.3 / 34.6 / 103.9 Hz   La: 55 / 27.5 / 82.5   Si: 61.7 / 30.9 / 92.6   Sol#: 51.9 (yalniz K2)
#   Mi : 41.2 / (Mi0 = 20.6 Hz yok: K2 + K4 = 41.2 + 61.8 Hz'in fark tonu 20.6 Hz "akustik bas") / 61.8
DERIN = [  # (olcu, kac_olcu, f1 notasi, K2, K3, K4)   True/False = katman acik mi
    (10, 2, 'C#3', True, False, False), (12, 2, 'A2', True, False, False),
    (14, 2, 'E2', True, False, True), (16, 2, 'B2', True, False, True),
    (18, 1, 'C#3', True, True, True), (19, 1, 'A2', True, True, True),
    (20, 1, 'G#2', True, False, False),          # E/G#: Sol#'in beslisi Re# akora yabanci -> K3/K4 susar
    (21, 1, 'B2', True, True, True), (22, 1, 'A2', True, True, True), (23, 1, 'B2', True, True, True),
]

# --- VARIS (57.5 s): Mi major, kok durumu, Mi1 ... Mi6 ----------------------------
# Acik dizilim: peste yalnizca kok / besli / oktav; ucluyu (Sol#) Sol#5 tasir (Sol#4 cok hafif) -> genis, aydinlik, temiz
VARIS = dict(
    yayli_orta='E3 B3 E4 B4', yayli_tiz='E5 G#5 B5 E6', korno='E3 B3 E4 G#4 B4',
    ped='E3 B3 E4 B4 E5', ped_tiz='G#5 B5 E6', telli='E2 B2 E3 B3 E4 B4 E5 G#5',
    bas1='E2', bas1_cello='E3',
)
# --- KART tonlari (60.0 / 61.25 / 62.5): yukselen, sicak, cok hafif -----------------
KART_NOTALARI = ['B3', 'E4', 'G#4']
# --- LOGO (65.000 / 65.625 / 66.250 / 66.875) ve 67.5'te tonik akor ------------------
LOGO_NOTALARI = ['E4', 'B4', 'F#5', 'G#5']
LOGO_AKORU = dict(ped='E3 B3 E4 B4', telli='E3 B3 E4 B4', bas='E2')     # acik besli; ucluyu cinlayan Sol#5 (logo notasi) verir

# --- DINAMIK (dB, olcu baslarinda; arasi dogrusal) -----------------------------------
#            1     2     3     4     5     6     7     8     9    10    11    12    13    14    15    16    17    18    19    20    21    22    23    24
DINAMIK = {
    'motor': [-9.0, -4.0, -4.0, -4.0, -4.0, -3.5, -3.5, -3.0, -3.0, -1.5, -1.5, -1.0, -1.0, -1.0, -1.0, -0.5, -0.5, 1.0, 1.0, 1.5, 1.5, 2.0, 2.5, 2.5],
    # motorun ornek katmanlari (arp, piyano) basta geride, synth tus onde: acilis temiz ve yuvarlak; sonra gercek teller one gelir
    'motor_o': [-13.0, -8.0, -8.0, -7.5, -7.0, -6.0, -5.5, -5.0, -4.5, -3.0, -3.0, -2.0, -2.0, -1.0, -1.0, -0.5, -0.5, 1.0, 1.0, 1.5, 1.5, 2.0, 2.5, 2.5],
    'motor_s': [-6.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.5, -1.5, -1.5, -1.5, -1.0, -1.0, -1.0, -1.0, -0.5, 0.0, 0.0],
    'ped':   [-10.0, -6.0, -6.0, -5.5, -5.5, -5.0, -5.0, -4.5, -4.5, -3.5, -3.5, -3.0, -3.0, -1.0, -1.0, -0.5, -0.5, 0.0, 0.0, 0.5, 0.5, 1.0, 1.5, 1.5],
    'tema':  [0.0] * 9 + [2.5, 2.5, 3.0, 3.0, 2.5, 2.5, 2.5, 2.5, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.0],
    'bas':   [0.0] * 5 + [-6.0, -6.0, -5.0, -5.0, -3.5, -3.5, -3.0, -3.0, -1.5, -1.5, -1.0, -1.0, 0.0, 0.0, 0.5, 0.5, 1.0, 1.5, 1.5],
    'hale':  [0.0] * 5 + [-9.0, -9.0, -8.0, -8.0, -7.0, -7.0, -6.0, -6.0, -4.0, -4.0, -3.5, -3.5, -2.0, -1.5, -1.0, 0.0, 1.0, 2.0, 2.0],
}
# Ana fader (olcu basi, dB): olculen olcu-olcu ses yuksekligini hedef egriye oturtur
#       1    2    3    4    5    6    7    8    9   10   11   12   13   14   15   16   17   18   19   20   21   22   23   24
ANA = [1.60, -1.84, -0.31, -4.13, -0.72, -1.63, -1.55, -2.47, -2.16, -2.60, -2.47, -3.50, -2.73, -1.38, -2.37, -0.97, -0.93, -1.30, -2.68, -1.06, -1.55, -1.38, 0.00, 0.00]
# Parlaklik (0..1, olcu basi): motorun ve pedin filtresi; olcu 14'te belirgin basamak
PARLAK = [0.00, 0.05, 0.05, 0.08, 0.08, 0.14, 0.14, 0.18, 0.18, 0.26, 0.26, 0.30, 0.30,
          0.58, 0.60, 0.64, 0.66, 0.76, 0.80, 0.88, 0.92, 0.96, 1.00, 1.00]

# --- MIKS: kanal -> (kazanc dB, yanki gonderimi, salon) --------------------------------
MIKS = {
    'motor_arp':  (0.0, 0.15, 'salon'),
    'motor_pno':  (0.0, 0.14, 'salon'),
    'motor_syn':  (-1.0, 0.12, 'salon'),
    'motor_ust':  (-6.0, 0.25, 'salon'),
    'motor_sol':  (0.0, 0.10, 'salon'),
    'ped_syn':    (-13.0, 0.22, 'salon'),
    'ped_yay':    (-15.0, 0.26, 'salon'),
    'ped_korno':  (-10.0, 0.25, 'salon'),
    'tiz_syn':    (-14.0, 0.28, 'salon'),
    'tiz_yay':    (-13.0, 0.30, 'salon'),
    'tema_korno': (-1.5, 0.26, 'salon'),
    'tema_yay':   (-6.0, 0.28, 'salon'),
    'tema_ust':   (-4.0, 0.28, 'salon'),
    'tema_syn':   (-3.0, 0.26, 'salon'),
    'bas1':       (9.0, 0.06, 'salon'),
    'bas_derin':  (0.5, 0.00, 'salon'),
    'bas_hale':   (1.0, 0.08, 'salon'),
    'varis':      (-4.0, 0.15, 'uzun'),
    'varis_korno': (-4.0, 0.15, 'uzun'),
    'varis_k34':  (4.0, 0.00, 'uzun'),
    'varis_kb':   (3.0, 0.03, 'uzun'),
    'varis_yay':  (-11.0, 0.16, 'uzun'),
    'varis_tel':  (-1.5, 0.15, 'uzun'),
    'varis_bas':  (4.0, 0.03, 'uzun'),
    'varis_hale': (-5.0, 0.05, 'uzun'),
    'varis_vur':  (1.0, 0.03, 'uzun'),
    'kart':       (-4.5, 0.28, 'kart'),
    'logo':       (7.5, 0.10, 'logo'),
    'logo_akor':  (-10.5, 0.10, 'logo'),
}
GRUP = {'motor_arp': 'motor_o', 'motor_pno': 'motor_o', 'motor_syn': 'motor_s', 'motor_ust': 'motor', 'motor_sol': 'motor',
        'ped_syn': 'ped', 'ped_yay': 'ped', 'ped_korno': 'ped', 'tiz_syn': 'ped', 'tiz_yay': 'ped',
        'tema_korno': 'tema', 'tema_yay': 'tema', 'tema_ust': 'tema', 'tema_syn': 'tema',
        'bas1': 'bas', 'bas_derin': 'bas', 'bas_hale': 'hale'}
# akor sesleri (ses sinifi) olcu olcu: motorda gecis notalarini ayirmak icin
_PC = {'C#m': {1, 4, 8}, 'A': {9, 1, 4}, 'E': {4, 8, 11}, 'B': {11, 3, 6}, 'E/G#': {4, 8, 11}, 'Bsus4>B': {11, 3, 4, 6}}
AKOR_SESLERI = {no: _PC[a] for no, a in AKOR.items()}

# ----------------------------------------------------------------------------
# 3) ORNEKLEYICI  (fluidsynth nota bankasi)
# ----------------------------------------------------------------------------
def _dis(ortam, *adaylar):
    """Ortam degiskeni tanimliysa o; degilse var olan ilk aday (hicbiri yoksa ilki)."""
    v = os.environ.get(ortam, '').strip()
    if v:
        return os.path.abspath(os.path.expanduser(v))
    for a in adaylar:
        if os.path.isfile(a):
            return a
    return adaylar[0]


FR3 = _dis('KENZ_SF_FLUIDR3', os.path.join(BURADA, 'sf', 'FluidR3_GM.sf2'), '/usr/share/sounds/sf2/FluidR3_GM.sf2')   # MIT lisansi (Frank Wen)
GU = _dis('KENZ_SF_GU', os.path.join(BURADA, 'sf', 'gu.sf2'))                                                         # GeneralUser GS 2.0.3
BDAVUL = os.path.join(_dis('KENZ_MUZIK_KAYNAK', os.path.join(BURADA, 'kaynak')), 'BDrumNewhit_v3_rr1_Sum.wav')        # VSCO-2-CE, CC0
ONBELLEK = _dis('KENZ_MUZIK_ONBELLEK', os.path.join(BURADA, '_onbellek'))
CIKTI = os.path.join(BURADA, 'a3')       # ciktilarin yazildigi dizin; main() '--cikti DIZIN' ile degistirir
FS_GECIKME = 64          # fluidsynth: nota olayi bir sonraki 64 ornekli blokta baslar (olculdu)

# ad -> (soundfont, banka, program, tur, kuyruk_s, mono mu, stereo genislik)
#   tur 'sus' = tutulan (seviye 0.4-2.0 s RMS'ine gore esitlenir), 'tel' = cekilen/vurulan (ilk 0.4 s)
CALGILAR = {
    'yayli':  (FR3, 0, 48, 'sus', 1.0, False, 0.80),   # FluidR3_GM "Strings" (topluluk)
    'yayli2': (GU, 0, 48, 'sus', 1.0, False, 1.00),    # GeneralUser GS "Fast Strings"
    'korno':  (FR3, 0, 60, 'sus', 0.6, False, 0.90),   # FluidR3_GM "French Horns" (grup)
    'korno1': (GU, 1, 60, 'sus', 0.6, True, 0.0),      # GeneralUser GS "Solo French Horn"
    'korno2': (GU, 0, 60, 'sus', 0.6, False, 1.00),    # GeneralUser GS "French Horns" (grup; en temiz spektrum)
    'kbas':   (FR3, 0, 43, 'sus', 0.6, True, 0.0),     # FluidR3_GM "Contrabass"
    'arp':    (GU, 0, 46, 'tel', 3.2, True, 0.0),      # GeneralUser GS "Orchestral Harp"
    'piyano': (GU, 0, 0, 'tel', 3.5, True, 0.0),       # GeneralUser GS "Grand Piano" (dusuk hiz = yumusak)
    'piyano2': (FR3, 0, 0, 'tel', 3.0, True, 0.0),     # FluidR3_GM "Yamaha Grand Piano" (ust oktav piriltisi: biraz hava)
}


def _fs_bas(sf2, banka, prog, notalar, kuyruk, egim=None):
    """notalar: [(midi, hiz, sure_s)]. Her nota ayri bir yuvaya basilir; (2, n) dizileri doner.
    1 tik = 1 ms; yuvalar 4 ms'nin (= 192 ornek = 3 fluidsynth blogu) kati -> ornek hassasiyeti."""
    import mido
    anahtar = hashlib.md5(repr((os.path.basename(sf2), banka, prog, notalar, kuyruk, egim)).encode()).hexdigest()[:20]
    os.makedirs(ONBELLEK, exist_ok=True)
    dosya = os.path.join(ONBELLEK, anahtar + '.npz')
    if os.path.exists(dosya):
        z = np.load(dosya)
        return [z['n%d' % i].astype(np.float64) for i in range(len(notalar))]
    mid = mido.MidiFile(ticks_per_beat=500)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=500000, time=0))
    tr.append(mido.Message('control_change', control=0, value=banka, time=0))
    tr.append(mido.Message('program_change', program=prog, time=0))
    t, son, bas, olay = 1000, 0, [], []
    for i, (p, v, d) in enumerate(notalar):
        dm = int(round(d * 1000))
        b = 0 if egim is None else int(round(-egim[i] / 200.0 * 8192))       # sent -> pitch bend (+-200 sent)
        olay.append((t - 8, 'bend', max(-8191, min(8191, b)), 0))
        olay.append((t, 'on', p, v))
        olay.append((t + dm, 'off', p, 0))
        bas.append(t)
        t = (t + dm + int(kuyruk * 1000) + 15) // 4 * 4
    for (tt, k, p, v) in olay:
        if k == 'bend':
            tr.append(mido.Message('pitchwheel', pitch=p, time=tt - son))
        else:
            tr.append(mido.Message('note_on' if k == 'on' else 'note_off', note=p, velocity=v, time=tt - son))
        son = tt
    tr.append(mido.Message('control_change', control=120, value=0, time=t + 500 - son))
    with tempfile.TemporaryDirectory() as td:
        mf, wf = os.path.join(td, 'b.mid'), os.path.join(td, 'b.wav')
        mid.save(mf)
        r = subprocess.run(['fluidsynth', '-ni', '-g', '1.0', '-r', str(SR), '-R', '0', '-C', '0',
                            '-o', 'synth.polyphony=256', '-O', 'float', '-T', 'wav', '-F', wf, sf2, mf],
                           capture_output=True, text=True)
        if not os.path.exists(wf):
            raise RuntimeError('fluidsynth basarisiz: ' + r.stderr[-500:])
        x, sr = sf.read(wf, always_2d=True, dtype='float64')
        assert sr == SR
    out = []
    for s, (p, v, d) in zip(bas, notalar):
        a = s * 48 + FS_GECIKME
        b = a + int((d + kuyruk) * SR)
        seg = x[a:b].T.copy()
        if seg.shape[1] < b - a:
            seg = np.pad(seg, ((0, 0), (0, b - a - seg.shape[1])))
        out.append(seg)
    np.savez(dosya, **{'n%d' % i: o.astype(np.float32) for i, o in enumerate(out)})
    return out


def _sent_olc(mono, midi, harmonikler=(1, 2)):
    """Akort sapmasi (sent): temel ve 2. armonik cevresindeki +-45 sentlik bantlarin guc agirlik merkezi."""
    nfft = len(mono)
    S = np.abs(np.fft.rfft(mono * np.hanning(nfft))) ** 2
    f = np.fft.rfftfreq(nfft, 1.0 / SR)
    f0 = hz(midi)
    pay, payda = 0.0, 0.0
    for k in harmonikler:
        b = (f > k * f0 * 2 ** (-45 / 1200.0)) & (f < k * f0 * 2 ** (45 / 1200.0))
        if b.sum() < 3 or S[b].sum() <= 0:
            continue
        fm = (f[b] * S[b]).sum() / S[b].sum()
        w = np.sqrt(S[b].sum())
        pay += w * 1200 * np.log2(fm / (k * f0))
        payda += w
    return pay / payda if payda > 0 else 0.0


class Calgi:
    """Bir soundfont sesi: istenen (perde, hiz) notalarini basar, akordunu ve seviyesini esitler."""

    def __init__(self, ad):
        self.ad = ad
        (self.sf2, self.banka, self.prog, self.tur, self.kuyruk, self.mono, self.genislik) = CALGILAR[ad]
        self.istek = {}          # (midi, hiz) -> en uzun sure (s)
        self.nota = {}
        self.sent = {}

    def iste(self, midi, hiz, sure_s):
        k = (int(midi), int(hiz))
        self.istek[k] = max(self.istek.get(k, 0.0), float(sure_s))

    def hazirla(self):
        if not self.istek:
            return
        anahtarlar = sorted(self.istek)
        # 1. gecis: kalibrasyon (akort olcumu) -- 2.6 s'lik notalar
        kal = _fs_bas(self.sf2, self.banka, self.prog, [(p, v, 2.6) for (p, v) in anahtarlar], self.kuyruk)
        sent = []
        for (p, v), x in zip(anahtarlar, kal):
            m = x.mean(axis=0)
            if self.tur == 'sus':
                c = _sent_olc(m[int(0.5 * SR):int(2.5 * SR)], p)
            else:
                c = _sent_olc(m[int(0.03 * SR):int(1.2 * SR)], p, harmonikler=(1,))
            sent.append(float(np.clip(c, -25, 25)))
        # 2. gecis: gercek notalar, akort duzeltmesi pitch-bend ile
        notalar = [(p, v, round(self.istek[(p, v)] + 0.05, 2)) for (p, v) in anahtarlar]
        ham = _fs_bas(self.sf2, self.banka, self.prog, notalar, self.kuyruk, egim=sent)
        for (p, v), x, c in zip(anahtarlar, ham, sent):
            if self.mono:
                m = x.mean(axis=0)
                x = np.vstack([m, m])
            else:
                mid, yan = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2
                # sol/sag dengesi esitlenir (bazi ornekler tusa gore kayik), genislik daraltilir
                gl, gr = np.sqrt(np.mean(x[0] ** 2) + 1e-20), np.sqrt(np.mean(x[1] ** 2) + 1e-20)
                yan = (x[0] / gl - x[1] / gr) * 0.5 * np.sqrt(gl * gr)
                x = np.vstack([mid + self.genislik * yan, mid - self.genislik * yan])
            if self.tur == 'sus':
                seg = x[:, int(0.4 * SR):int(min(2.0, self.istek[(p, v)]) * SR)]
                if seg.shape[1] < 2000:
                    seg = x[:, :int(self.istek[(p, v)] * SR)]
            else:
                seg = x[:, :int(0.4 * SR)]
            rms = np.sqrt(np.mean(seg ** 2) + 1e-20)
            self.nota[(p, v)] = x * (0.1 / rms)
            self.sent[(p, v)] = c

    def al(self, midi, hiz):
        return self.nota[(int(midi), int(hiz))]


# ----------------------------------------------------------------------------
# 4) SENTEZ  (numpy)
# ----------------------------------------------------------------------------
def zarf(n, atak, birak):
    """Yukseltilmis-kosinus atak ve birakma (tik olmasin)."""
    e = np.ones(n)
    na = max(2, min(int(atak * SR), n // 2))
    nb = max(2, min(int(birak * SR), n - na))
    e[:na] = 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    e[n - nb:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(nb) + 1) / nb)
    return e


def ag2(x):
    return 1.0 / np.sqrt(1 + x ** 4)


def synth_ped(m, sure, fc, atak=0.6, birak=1.0, tohum=0, det=6.0, sonum=None):
    """Yuvarlak analog synth pedi: 3 hafif akortsuz osilator (testere, 1/k^1.25), 2 kutuplu AG filtre.
    Toplamsal kurulur -> ortusme yok, kismi sesler tam armonik. Stereo (2, n)."""
    r = np.random.RandomState(7000 + tohum)
    f0 = hz(m)
    n = sure + int(birak * SR)
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    for dk, pan in ((-1.0, -0.9), (0.13, 0.0), (0.92, 0.9)):
        f = f0 * 2 ** ((dk * det + r.uniform(-1, 1) * det / 8.0) / 1200)
        vib = 0.0012 * np.sin(2 * np.pi * (4.3 + 0.7 * r.rand()) * t + r.uniform(0, 6.28))
        faz = 2 * np.pi * f * (t + np.cumsum(vib) / SR) + r.uniform(0, 6.28)
        K = max(1, int(min(7000.0, 5.0 * fc) // f))
        y = np.zeros(n)
        for k in range(1, K + 1):
            y += (1.0 / k ** 1.25) * (1 if k % 2 else -1) * ag2(k * f / fc) * np.sin(k * faz)
        th = (pan + 1) * np.pi / 4
        out[0] += np.cos(th) * y
        out[1] += np.sin(th) * y
    e = zarf(n, atak, birak)
    if sonum:
        e = e * np.exp(-np.maximum(t - sure / SR * 0.0, 0) / sonum)
    return out * e * 0.5 * (f0 / 330.0) ** -0.25


def synth_tus(m, sure_s, tau, parlak=0.5, atak=0.010, rng=None, us=1.35, det=2.5):
    """Sicak analog 'tus' / cekme sesi: tam armonik kismi sesler (1/k^us), tizler daha cabuk soner,
    +-det sentlik iki katman (det = 0: tek, vurusuz). Yumusak atak. Mono."""
    f0 = hz(m)
    n = int(sure_s * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    K = max(2, int(min(6000.0, (3.0 + 9.0 * parlak) * f0, 5500.0) // f0))
    for sgn in ((-1.0, 1.0) if det > 0 else (0.0, 0.0)):       # det = 0: tek osilator (kuyrukta vuru / dalgalanma olmaz)
        f = f0 * 2 ** (sgn * det / 1200)
        ph = rng.uniform(0, 2 * np.pi) if (rng is not None and det > 0) else 0.0
        for k in range(1, K + 1):
            a = (1.0 / k ** us) * (0.35 + 0.65 * parlak if k > 1 else 1.0)
            y += a * np.exp(-t / (tau / k ** 0.65)) * np.sin(k * (2 * np.pi * f * t + ph))
    return 0.5 * y * zarf(n, atak, min(0.25, sure_s / 3)) * (f0 / 440.0) ** -0.30


def sinus_katman(f, bas, n, atak, birak_n, faz_t0=0.0):
    """Saf sinus; faz, nota basindan olculen zamana gore (butun katmanlar ayni anda sifir fazda baslar)."""
    t = (np.arange(n) + faz_t0) / SR
    y = np.sin(2 * np.pi * f * t)
    e = np.ones(n)
    na = int(atak * SR)
    e[:na] = 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    e[n - birak_n:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(birak_n) + 1) / birak_n)
    return y * e


def vurus_sesi(f_son=41.2034, sure_s=2.2):
    """Varis vurusu: kece tokmakli bas davul benzeri derin, yumusak ton. Perde 2.1x'ten f_son'a (Mi1) kayar;
    kayma bittikten sonra K2 sinusuyle ayni fazdadir (birbirini goturmez)."""
    n = int(sure_s * SR)
    t = np.arange(n) / SR
    f = f_son * (1.0 + 1.1 * np.exp(-t / 0.035))
    faz = 2 * np.pi * np.cumsum(f) / SR
    faz -= (faz[-1] - 2 * np.pi * f_son * t[-1])            # asimptotik olarak sin(2 pi f_son t)
    y = np.sin(faz) * np.exp(-t / 0.55)
    return y * zarf(n, 0.010, 0.4)


# ----------------------------------------------------------------------------
# 5) ICRA
# ----------------------------------------------------------------------------
class Kanal:
    def __init__(self):
        self.x = np.zeros((2, N))

    def ekle(self, bas, sig, pan=0.0, kazanc=1.0):
        if bas < 0:
            sig = sig[..., -bas:]
            bas = 0
        if sig.ndim == 1:
            n = min(len(sig), N - bas)
            if n <= 0:
                return
            th = (pan + 1) * np.pi / 4
            self.x[0, bas:bas + n] += kazanc * np.cos(th) * sig[:n] * np.sqrt(2) * 0.7071
            self.x[1, bas:bas + n] += kazanc * np.sin(th) * sig[:n] * np.sqrt(2) * 0.7071
        else:
            n = min(sig.shape[1], N - bas)
            if n <= 0:
                return
            gl = np.cos((pan + 1) * np.pi / 4) * np.sqrt(2)
            gr = np.sin((pan + 1) * np.pi / 4) * np.sqrt(2)
            self.x[0, bas:bas + n] += kazanc * gl * sig[0, :n]
            self.x[1, bas:bas + n] += kazanc * gr * sig[1, :n]


def db(v):
    return 10 ** (v / 20.0)


def motor_notalari():
    """Motorun 23 olculuk nota dizisi: [(ornek, midi, olcu, adim)]."""
    def gecis(alt, ust, akor_adi):
        """alt < ust iki akor sesi arasindaki gecis notasi: akorun pentatonik komsulari (major akorda 2. ve 6.,
        minor akorda 4. ve 7. derece) icinden ust sese en yakin olan. Boylece gecis notalari hic buyuk yedili,
        tritona ya da dominant yedili olusturmaz; uygun ses yoksa alt ses yinelenir."""
        kok = {'C#m': 1, 'A': 9, 'E': 4, 'B': 11, 'E/G#': 4, 'Bsus4': 11, 'Bacik': 11}[akor_adi]
        izinli = {5, 10} if akor_adi == 'C#m' else {2, 9}
        for m in range(ust - 1, alt, -1):
            if (m - kok) % 12 in izinli:
                return m
        return alt
    out = []
    for no in range(1, 24):
        bolum, desen = MOTOR_PLAN[no]
        akor = AKOR[no]
        for i, s in enumerate(MOTOR_DESEN[desen]):
            a = akor
            if akor == 'Bsus4>B':
                a = 'Bsus4' if i < 8 else 'B'
            if no in (8, 16) and i >= 12:
                a = 'Bacik'                      # tema Mi'den gecerken Re# calinmaz
            yuva = nl(MOTOR_YUVA[bolum][a])
            if s == int(s):
                m = yuva[int(s)]
            else:
                lo, hi = yuva[int(np.floor(s))], yuva[int(np.ceil(s))]
                m = gecis(lo, hi, a)
            out.append((ob(no) + i * ONALTI, m, no, i))
    return out


def baglilar(tablo, ilk, son):
    """Olcu->nota tablosundan, ardisik olculerde suren perdeleri tek uzun nota yapar.
    Deger demet ise olcu iki yariya bolunur. -> [(midi, baslangic_ornek, bitis_ornek)]"""
    dilimler = []
    for no in range(ilk, son + 1):
        v = tablo.get(no)
        if v is None:
            continue
        if isinstance(v, tuple):
            dilimler.append((ob(no), ob(no, 2), set(nl(v[0]))))
            dilimler.append((ob(no, 2), ob(no + 1), set(nl(v[1]))))
        else:
            dilimler.append((ob(no), ob(no + 1), set(nl(v))))
    acik, sonuc = {}, []
    onceki_bitis = None
    for (a, b, kume) in dilimler:
        if onceki_bitis is not None and a != onceki_bitis:
            for m in list(acik):
                sonuc.append((m, acik.pop(m), onceki_bitis))
        for m in list(acik):
            if m not in kume:
                sonuc.append((m, acik.pop(m), a))
        for m in kume:
            if m not in acik:
                acik[m] = a
        onceki_bitis = b
    for m in list(acik):
        sonuc.append((m, acik.pop(m), onceki_bitis))
    return sorted(sonuc, key=lambda x: (x[1], x[0]))


def olcu_degeri(tablo, ornek):
    """Olcu basi tablosundan (24 deger) verilen ornekteki dogrusal ara deger."""
    return float(np.interp(ornek, [ob(i + 1) for i in range(len(tablo))], tablo))


def icra(midi_yaz=True):
    rng = np.random.RandomState(20261203)
    C = {ad: Calgi(ad) for ad in CALGILAR}
    K = {ad: Kanal() for ad in MIKS}
    isler = []            # ertelenmis yerlestirmeler: ornekler basildiktan sonra calisir
    midi_olay = {}        # calgi adi -> [(ornek, midi, hiz, sure_ornek)]  (belgeleme icin MIDI)

    def sus(kanal, calgi, t0, t1, midi, kaz_db=0.0, pan=0.0, atak=0.08, birak=0.25, on_cek=0.0,
            sekil=None, hiz=90):
        """Tutulan ornek nota: [t0, t1) + birakma. on_cek: yavas atakli ornekler vurustan once baslar."""
        sure = (t1 - t0) / SR + on_cek
        C[calgi].iste(midi, hiz, sure + birak + 0.05)
        midi_olay.setdefault(calgi, []).append((t0, midi, hiz, t1 - t0))

        def yap():
            x = C[calgi].al(midi, hiz)
            n = min(x.shape[1], int((sure + birak) * SR))
            e = zarf(n, atak, birak)
            if sekil is not None:
                tn = np.arange(n) / max(1, n - 1)
                e = e * db(np.interp(tn, sekil[0], sekil[1]))
            K[kanal].ekle(t0 - int(on_cek * SR), x[:, :n] * e, pan, db(kaz_db))
        isler.append(yap)

    def tel(kanal, calgi, t0, midi, hiz, kaz_db=0.0, pan=0.0, tau=None, uzun=1.4, kes_hz=None):
        """Cekilen / vurulan ornek nota; tau ile ek ustel sonum, kes_hz ile nota basi parlaklik."""
        C[calgi].iste(midi, hiz, uzun)
        midi_olay.setdefault(calgi, []).append((t0, midi, hiz, int(0.25 * SR)))

        def yap():
            x = C[calgi].al(midi, hiz)
            n = min(x.shape[1], int((uzun + 0.3) * SR))
            y = x[0, :n].copy()
            t = np.arange(n) / SR
            e = zarf(n, 0.002, 0.3)
            if tau:
                e = e * np.exp(-t / tau)
            if kes_hz:
                y = ss.lfilter(*ss.butter(1, min(kes_hz, 20000.0), 'low', fs=SR), y)
            K[kanal].ekle(t0, y * e, pan, db(kaz_db))
        isler.append(yap)

    # ============ MOTOR: olcu 1-23, kesintisiz onaltilik =====================================
    notalar = motor_notalari()
    ort = {}
    for (t0, m, no, i) in notalar:
        ort.setdefault(no, []).append(m)
    ort = {no: float(np.mean(v)) for no, v in ort.items()}
    for (t0, m, no, i) in notalar:
        p = olcu_degeri(PARLAK, t0)
        akor_sesi = (m % 12) in AKOR_SESLERI[no]
        vurgu = 5.0 if i == 0 else (4.0 if i % 4 == 0 else (0.0 if i % 2 == 0 else -1.0))
        if no == 1:
            vurgu += -8.0 + 8.0 * i / 15.0               # acilis: sessizlikten kresendo
        oyn = float(np.clip(rng.normal(0, 0.8), -1.5, 1.5))    # dogal seviye oynamasi (+-1.5 dB)
        v_db = vurgu + oyn
        parl = rng.uniform(0.8, 1.25)                     # nota basi parlaklik oynamasi
        pan = float(np.clip(0.30 * (m - ort[no]) / 12.0 + rng.uniform(-0.03, 0.03), -0.4, 0.4))
        tau = (0.24 - 0.06 * p) * (1.0 if akor_sesi else 0.6)   # gecis notalari kisa: adim adim sesler ust uste binmesin
        hiz_arp = int(np.clip(round((64 + 4 * vurgu + 2 * oyn) / 6.0) * 6, 40, 100))
        hiz_pno = int(np.clip(round((46 + 14 * p + 3 * vurgu) / 6.0) * 6, 30, 84))
        if m <= nn('B5'):
            tel('motor_arp', 'arp', t0, m, hiz_arp, v_db, pan, tau=tau, uzun=1.0,
                kes_hz=(2200 + 9000 * p) * parl)
        tel('motor_pno', 'piyano', t0, m, hiz_pno, v_db, -pan * 0.6, tau=tau, uzun=1.0,
            kes_hz=(1700 + 8000 * p) * parl)
        sig = synth_tus(m, 0.8, tau=tau * 0.9, parlak=0.10 + 0.10 * p, atak=0.008, rng=rng, us=2.0)   # temel agirlikli alt katman
        K['motor_syn'].ekle(t0, sig, pan * 0.5, 0.42 * db(v_db + (2.5 if i % 4 == 0 else 0.0)))
        if m + 12 <= nn('B5') and ((no >= 14 and i % 2 == 0) or (no >= 10 and i % 4 == 0)):   # ust oktav piriltisi: olcu 10'dan vuruslarda, 14'ten sekizliklerde
            tel('motor_ust', 'piyano2', t0, m + 12, 66, v_db - (0.0 if i % 4 == 0 else 5.0) - (3.0 if no < 14 else 0.0), -pan * 1.6, tau=0.20, uzun=0.9, kes_hz=12000 * parl)
        # sol el: her vurusta kok / besli (olcu 2'den itibaren)
        if i % 4 == 0 and no >= 2:
            a = AKOR[no]
            if a == 'Bsus4>B':
                a = 'Bsus4'
            ms = nn(SOL_EL[a][(i // 4) % 2])
            g = (1.5 if i == 0 else 0.0) + oyn * 0.5 + (3.5 if 10 <= no <= 13 else (2.0 if no >= 14 else 0.0))
            tel('motor_sol', 'piyano', t0, ms, 60, g, 0.05, tau=0.30, uzun=1.2, kes_hz=2000 + 3000 * p)
            tel('motor_sol', 'arp', t0, ms, 76, g - 1.0, -0.05, tau=0.30, uzun=1.2, kes_hz=3000 + 3000 * p)

    # ============ PED: analog synth + kornolar + yaylilar; akor degisiminde yeniden calinir ============
    araliklar, bas_no = [], 1
    for no in range(2, 25):                                # ayni akorun suren olculeri tek aralik
        if no == 24 or AKOR[no] != AKOR[bas_no]:
            araliklar.append((bas_no, no - 1))
            bas_no = no
    kokler = {'C#m': 1, 'A': 9, 'E': 4, 'B': 11, 'E/G#': 4, 'Bsus4>B': 11}
    j = 0
    for (n0, n1) in araliklar:
        kok = kokler[AKOR[n0]]
        for (m, a, b) in baglilar(PED, n0, n1):
            j += 1
            no = a // OLCU + 1
            p = olcu_degeri(PARLAK, a)
            son = (b >= T_VARIS)
            ilk = (a == 0)
            agr = 0.0 if m % 12 == kok else -5.0             # kok one cikar (telefon hoparlorunde de kok okunur)
            sig = synth_ped(m, b - a - (0 if son else int(0.06 * SR)), 480 + 1700 * p,
                            atak=1.4 if ilk else (0.5 if no < 14 else 0.30), birak=0.06 if son else 0.32, tohum=j)
            K['ped_syn'].ekle(a, sig, 0.0, 0.5 * db(agr))
            if no >= 10:                                      # yaylilar tam tema ile girer
                sus('ped_yay', 'yayli2', a, b, m, kaz_db=agr, pan=0.0, atak=0.45, birak=0.07 if son else 0.30)
                sus('ped_yay', 'yayli', a, b, m, kaz_db=agr - 5.0, pan=0.0, atak=0.45, birak=0.07 if son else 0.30)
            if no >= 6 and m <= nn('A4'):                     # korno pedi (olcu 6'dan): alttaki sesler
                sus('ped_korno', 'korno2', a, b, m, kaz_db=agr, pan=0.08, atak=0.30, birak=0.07 if son else 0.30)
        for (m, a, b) in baglilar(TIZ, n0, n1):
            j += 1
            son = (b >= T_VARIS)
            p = olcu_degeri(PARLAK, a)
            sig = synth_ped(m, b - a - (0 if son else int(0.06 * SR)), 900 + 1500 * p, atak=1.0 if a == ob(14) else 0.35,
                            birak=0.06 if son else 0.32, tohum=500 + j, det=5.0)
            K['tiz_syn'].ekle(a, sig, 0.0, 0.5)
            sus('tiz_yay', 'yayli2', a, b, m, kaz_db=0.0 if m < nn('A5') else -2.0, pan=-0.20,
                atak=1.0 if a == ob(14) else 0.35, birak=0.07 if son else 0.30)
            sus('tiz_yay', 'yayli', a, b, m, kaz_db=-4.0, pan=0.20, atak=1.0 if a == ob(14) else 0.35,
                birak=0.07 if son else 0.30)
        for (m, a, b) in baglilar(KORNO_ARMONI, n0, n1):
            sus('tema_korno', 'korno2', a, b, m, kaz_db=-4.0 if m % 12 == kok else -7.0, pan=0.0, atak=0.10,
                birak=0.07 if b >= T_VARIS else 0.25)

    # ============ TEMA ===============================================================================
    def tema_cal(liste, oktav, kanallar, kaz=0.0, ust_sinir=None):
        """kanallar: [(kanal, calgi, kaz_db, pan, atak, on_cek)]"""
        for q, (no, v0, sv, ad) in enumerate(liste):
            m = nn(ad) + 12 * oktav
            if ust_sinir is not None and m > ust_sinir:
                continue
            a, b = ob(no, v0), ob(no, v0 + sv)
            son = (b >= T_VARIS)
            uzun = sv >= 3
            sekil = ([0, 0.45, 1.0], [-1.0, 0.6, -0.8]) if uzun else None      # uzun notalar nefes alir
            for (kanal, calgi, kdb, pan, atak, on_cek) in kanallar:
                sus(kanal, calgi, a, b + (0 if son else int(0.03 * SR)), m, kaz_db=kaz + kdb, pan=pan, atak=atak,
                    birak=0.07 if son else 0.18, on_cek=on_cek, sekil=sekil)

    def tema_synth(liste, oktav, kaz_db, fc0, fc1, kanal='tema_syn'):
        for q, (no, v0, sv, ad) in enumerate(liste):
            a, b = ob(no, v0), ob(no, v0 + sv)
            m = nn(ad) + 12 * oktav
            fc = max(fc0 + (fc1 - fc0) * (no - 10) / 13.0, 2.2 * hz(m))
            sig = synth_ped(m, b - a, fc, atak=0.07, birak=0.06 if b >= T_VARIS else 0.20, tohum=900 + 31 * oktav + q, det=4.0)
            K[kanal].ekle(a, sig, 0.0, 0.5 * db(kaz_db))

    KORNOLAR = [('tema_korno', 'korno2', 0.0, -0.08, 0.06, 0.0), ('tema_korno', 'korno', -3.0, 0.10, 0.07, 0.0),
                ('tema_korno', 'korno1', -4.0, 0.0, 0.06, 0.0)]
    # on duyum (olcu 6-9): tek korno, uzakta
    tema_cal(TEMA_PARCA, 0, [('tema_korno', 'korno1', -8.0, -0.05, 0.10, 0.0), ('tema_korno', 'korno2', -12.0, 0.05, 0.12, 0.0)])
    # tam tema (olcu 10-17): kornolar + cello bolgesinde yaylilar, Mi3 oktavi
    tema_cal(TEMA, 0, KORNOLAR + [('tema_yay', 'yayli2', 0.0, 0.14, 0.14, 0.04), ('tema_yay', 'yayli', -3.0, -0.14, 0.14, 0.04)])
    tema_synth(TEMA, 0, -6.0, 700.0, 900.0)
    # gun dogumu (olcu 14-17): ust oktav katilir (yaylilar + sicak synth)
    gd = [x for x in TEMA if x[0] >= 14]
    tema_cal(gd, 1, [('tema_ust', 'yayli2', -3.0, -0.18, 0.16, 0.04), ('tema_ust', 'yayli', -6.0, 0.18, 0.16, 0.04)])
    tema_synth(gd, 1, -3.0, 2200.0, 2200.0)
    # doruk (olcu 18-23): ana ses Mi4'ten Mi6'ya (sicak synth + yaylilar, Do#5'e kadar kornolar da)
    tema_cal(TEMA_DORUK, 0, [('tema_ust', 'yayli2', 0.0, -0.18, 0.10, 0.03), ('tema_ust', 'yayli', -3.0, 0.18, 0.10, 0.03)])
    tema_cal(TEMA_DORUK, 0, [('tema_korno', 'korno2', -1.0, 0.0, 0.06, 0.0)], ust_sinir=nn('C#5'))
    tema_synth(TEMA_DORUK, 0, 0.0, 2200.0, 3400.0)
    #   oktav alti: kornolar (Sol#4'e kadar) + yaylilar + synth
    tema_cal([x for x in TEMA_DORUK if x[0] <= 21], -1, KORNOLAR)
    tema_cal(TEMA_DORUK, -1, [('tema_yay', 'yayli2', 0.0, 0.14, 0.10, 0.03), ('tema_yay', 'yayli', -3.0, -0.14, 0.10, 0.03)])
    tema_synth(TEMA_DORUK, -1, -5.0, 1000.0, 1300.0)

    # ============ BAS: katman 1 (kontrbas + cello ornekleri) =========================================
    for (no, v0, sv, ad) in BAS1:
        m = nn(ad)
        a, b = ob(no, v0), ob(no, v0 + sv)
        son = (b >= T_VARIS)
        dortluk = (no >= 18)
        sus('bas1', 'kbas', a, b, m, kaz_db=0.0, pan=0.0, atak=0.06 if dortluk else 0.08,
            birak=0.07 if son else (0.16 if dortluk else 0.30), on_cek=0.03,
            sekil=([0, 0.25, 1.0], [0.0, 0.5, -1.5]) if dortluk else None)
        sus('bas1', 'yayli', a, b, m, kaz_db=-7.0, pan=0.10, atak=0.09, birak=0.07 if son else 0.30, on_cek=0.03)
        # hale: (1) cellolar bas cizgisini bir oktav ustten ciftler (150-500 Hz'de kok),
        #       (2) kontrbas katman-2 perdesinde (temeli miksajda suzulur; 2.-5. armonikleri kalir)
        sus('bas_hale', 'yayli2', a, b, m + 12, kaz_db=3.0 if ad == 'C#3' else 0.0, pan=0.12, atak=0.08, birak=0.07 if son else 0.22, on_cek=0.03)
        sus('bas_hale', 'korno2', a, b, m + 12, kaz_db=2.0 if ad == 'C#3' else -1.0, pan=0.0, atak=0.07, birak=0.07 if son else 0.22)
        if no >= 14:
            sus('bas_hale', 'kbas', a, b, m - 12, kaz_db=-3.0, pan=0.0, atak=0.08,
                birak=0.07 if son else 0.25, on_cek=0.03)

    # ============ BAS: katman 2-4 (saf sinus, faz-uyumlu, saf oranlar 2:1 / 4:1 / 3:2) ================
    for q, (no, kac, ad, k2, k3, k4) in enumerate(DERIN):
        f1 = hz(nn(ad))
        a, b = ob(no), ob(no + kac)
        son = (b >= T_VARIS)
        bn = int(0.07 * SR) if son else int(0.35 * SR)
        n = (b - a) + (0 if son else bn)                         # birakmalar sonraki notanin atagina biner
        y = np.zeros(n)
        if k2:
            y += 1.00 * sinus_katman(f1 / 2.0, a, n, 0.07, bn)
        if k3 and f1 / 4.0 >= 27.0:
            y += 0.90 * sinus_katman(f1 / 4.0, a, n, 0.09, bn) * (db(-3.0) if no == 18 else 1.0)
        if k4:
            y += 0.20 * sinus_katman(f1 * 0.75, a, n, 0.08, bn)
        K['bas_derin'].ekle(a, y, 0.0, 0.25)

    # ============ VARIS (57.5 s) =======================================================================
    t0 = T_VARIS
    tut = int(6.9 * SR)       # ornekler uzun basilir; ~1.5 s tutus ve sonraki sonum miksteki zarflarla verilir
    for q, m in enumerate(nl(VARIS['korno'])):                   # govde: kornolar (temiz, sicak); kok onde
        g = {4: 0.0, 11: -4.0, 8: -8.0}[m % 12]
        sus('varis_korno', 'korno2', t0, t0 + tut, m, kaz_db=g, pan=-0.2 + 0.1 * q, atak=0.070, birak=0.3)
        sus('varis_korno', 'korno', t0, t0 + tut, m, kaz_db=g - 4.0, pan=0.2 - 0.1 * q, atak=0.070, birak=0.3)
    for q, m in enumerate(nl(VARIS['yayli_orta'])):               # yaylilar: 1.5 s sonra yay kalkar (ayri zarf)
        g = {4: -1.0, 11: -4.0}[m % 12]
        sus('varis_yay', 'yayli2', t0, t0 + tut, m, kaz_db=g, pan=(-0.3, 0.3, -0.15, 0.15)[q], atak=0.070, birak=0.3)
    for q, m in enumerate(nl(VARIS['yayli_tiz'])):
        sus('varis_yay', 'yayli2', t0, t0 + tut, m, kaz_db=(-5.0, -3.0, -6.0, -5.0)[q], pan=-0.25 + 0.16 * q, atak=0.070, birak=0.3)
    for q, m in enumerate(nl(VARIS['ped'])):
        sig = synth_ped(m, tut, 2400.0, atak=0.070, birak=0.3, tohum=300 + q, det=4.0)
        K['varis_korno'].ekle(t0, sig, 0.0, 0.5 * db({4: -1.0, 11: -4.0}[m % 12]))      # parlak ped: tutustan sonra kornolarla susar
        sig = synth_ped(m, tut, 650.0, atak=0.070, birak=0.3, tohum=350 + q, det=3.0)    # koyu, yuvarlak ped: kuyrugu tasir
        K['varis'].ekle(t0, sig, 0.0, 0.5 * db({4: -1.0, 11: -4.0}[m % 12]))
    for q, m in enumerate(nl(VARIS['ped_tiz'])):                 # tiz sesler: sicak synth (uclu burada)
        sig = synth_ped(m, tut, 3600.0, atak=0.070, birak=0.3, tohum=390 + q, det=3.0)
        K['varis_korno'].ekle(t0, sig, 0.0, 0.5 * db((-1.0, -6.0, -2.0)[q]))
        sig = synth_ped(m, tut, 1.3 * hz(m), atak=0.070, birak=0.3, tohum=395 + q, det=2.0)   # kuyrukta yalnizca temeller
        K['varis'].ekle(t0, sig, 0.0, 0.5 * db((-3.0, -9.0, -5.0)[q]))
    for q, m in enumerate(nl(VARIS['telli'])):                   # vurulan akor: pesler arp (yuvarlak), ustler piyano
        g = 3.0 - 0.3 * q
        if m >= nn('E4'):
            tel('varis_tel', 'piyano', t0, m, 84, g, pan=-0.3 + 0.085 * q, tau=1.8, uzun=3.4, kes_hz=9000)
        if m <= nn('E4'):
            tel('varis_tel', 'arp', t0, m, 94, g + 1.0, pan=0.3 - 0.085 * q, tau=1.8, uzun=3.0, kes_hz=9000)
    for q, m in enumerate(nl('E4 B4 E5 G#5')):                   # baslangici keskinlestiren sicak tus katmani (5 ms atak, temel agirlikli)
        sig = synth_tus(m, 2.5, tau=0.9, parlak=0.1, atak=0.005, rng=rng, us=2.5, det=0.0)
        K['varis_tel'].ekle(t0, sig, 0.0, 0.42 * db(4.0))
    # bas: bes katman en dolu halinde
    sus('varis_kb', 'kbas', t0, t0 + tut, nn('E2'), kaz_db=0.0, atak=0.07, birak=0.3)
    sus('varis_hale', 'kbas', t0, t0 + tut, nn('E1'), kaz_db=0.0, atak=0.04, birak=0.3)       # hale (temeli suzulur)
    for m in nl(VARIS['bas1_cello']):
        sus('varis_hale', 'yayli2', t0, t0 + tut, m, kaz_db=-3.0, pan=0.1, atak=0.04, birak=0.3)
        sus('varis_hale', 'korno2', t0, t0 + tut, m, kaz_db=-2.0, pan=0.0, atak=0.04, birak=0.3)

    def varis_bas_sentez():
        f1 = hz(nn('E2'))
        n = tut
        bn = int(0.3 * SR)
        y = 1.00 * sinus_katman(f1 / 2.0, t0, n, 0.080, bn)               # K2: Mi1 41.2 Hz (kuyrugu da tasir)
        K['varis_bas'].ekle(t0, y, 0.0, 0.25 * db(3.0))
        y = 0.22 * sinus_katman(f1 * 0.75, t0, n, 0.080, bn)              # K4: Si1 61.8 Hz (3:2) -> fark tonu Mi0 (20.6 Hz)
        y += 0.22 * sinus_katman(f1 / 4.0, t0, n, 0.08, bn)               # K3: gercek Mi0 20.6 Hz, cok hafif (bas payi el verdigince)
        K['varis_k34'].ekle(t0, y, 0.0, 0.25 * db(3.0))                   # K3/K4 tutustan sonra cabuk cekilir: kuyruk saf Mi kalir
        K['varis_vur'].ekle(t0, vurus_sesi(f1 / 2.0), 0.0, 0.25 * db(3.0))   # yumusak derin vurus (sentez)
    isler.append(varis_bas_sentez)

    def bas_davulu():
        """VSCO-2-CE orkestra bas davulu (CC0), yumusak vurus; 110 Hz ustu suzulur, 0.6 s'de soner."""
        if not os.path.exists(BDAVUL):
            return
        x, sr0 = sf.read(BDAVUL, always_2d=True, dtype='float64')
        m = x.mean(axis=1)
        m = ss.resample_poly(m, 160, 147)                                   # 44.1 -> 48 kHz
        m = ss.sosfilt(ss.butter(4, 110.0, 'low', fs=SR, output='sos'), m)
        ilk = int(np.argmax(np.abs(m) > 0.02 * np.abs(m).max()))
        m = m[max(0, ilk - 96):][:int(0.6 * SR)]
        m = m * zarf(len(m), 0.002, 0.35)
        m = m / (np.sqrt(np.mean(m[:int(0.1 * SR)] ** 2)) + 1e-12) * 0.1
        K['varis_vur'].ekle(t0 - 96, m, 0.0, db(-1.0))
    isler.append(bas_davulu)

    # ============ KART tonlari (60.0 / 61.25 / 62.5) ===================================================
    # piyano (armonik govde) + arp (yuvarlak temel); ayni notada tek kismi-ses kaynagi -> vuru / puruz yok
    for q, (tk, ad) in enumerate(zip(T_KART, KART_NOTALARI)):
        m = nn(ad)
        pan = (-0.08, 0.0, 0.08)[q]
        tel('kart', 'piyano', tk, m, 84, (1.0, 0.0, 0.0)[q], pan=pan, tau=0.60, uzun=2.6, kes_hz=7000)
        tel('kart', 'arp', tk, m, 78, -5.0, pan=-pan, tau=0.60, uzun=2.6, kes_hz=7000)
        # sicak tus govdesi: tam armonik kismi sesler (2. armonik -7 dB, 3. -11 dB ...), tek osilator, 6 ms atak
        sig = synth_tus(m, 2.2, tau=0.55, parlak=1.0, atak=0.006, rng=rng, us=1.2, det=0.0)
        K['kart'].ekle(tk, sig, 0.0, 0.42 * db(-9.0))

    # ============ LOGO (65.000 / 65.625 / 66.250 / 66.875) + 67.5 tonik akor ===============================
    for q, (tl, ad) in enumerate(zip(T_LOGO, LOGO_NOTALARI)):
        m = nn(ad)
        pan = (-0.08, -0.03, 0.03, 0.08)[q]
        tau = (1.4, 1.3, 0.45, 1.6)[q]                  # Fa#5 kisa: Sol#5 ile ust uste binip buyuk ikili olusturmasin
        tiz = m >= nn('F#5')                             # tiz notalarda piyano ornegi gec acilir: govdeyi synth tus tasir
        ng = (1.5, 0.0, -0.5, -2.5)[q]                   # nota seviyeleri: dort nota esit yukseklikte duyulsun (olculdu)
        tel('logo', 'piyano', tl, m, 84, ng + (-4.0 if tiz else -1.0), pan=pan, tau=tau, uzun=3.4, kes_hz=8000)
        tel('logo', 'arp', tl, m, 88, ng - 4.0, pan=-pan, tau=tau, uzun=3.0, kes_hz=7000)
        sig = synth_tus(m, 2.8, tau=tau * 0.7, parlak=1.0, atak=0.006, rng=rng, us=1.2, det=0.0)   # sicak tus govdesi (tam armonik)
        K['logo'].ekle(tl, sig, 0.0, 0.42 * db(ng + (-6.0 if tiz else -9.0)))
    t1 = T_SON_AKOR
    for q, m in enumerate(nl(LOGO_AKORU['ped'])):
        g = {4: 0.0, 11: -3.0}[m % 12]
        sig = synth_ped(m, int(1.6 * SR), 900.0, atak=0.03, birak=1.6, tohum=400 + q, det=3.0)
        K['logo_akor'].ekle(t1, sig, 0.0, 0.5 * db(g - 3.0))
        if m != nn('B3'):                                # kornolar: Mi3 - Mi4 - Si4 (oktav + besli; pes dortlu yok)
            sus('logo_akor', 'korno1', t1, t1 + int(1.5 * SR), m, kaz_db=g - 2.0, pan=(0.25, 0.0, 0.1, -0.25)[q], atak=0.06, birak=1.5)
        sig = synth_tus(m, 2.6, tau=1.0, parlak=0.3, atak=0.006, rng=rng, us=2.0, det=0.0)       # cabuk, yuvarlak baslangic
        K['logo_akor'].ekle(t1, sig, 0.0, 0.42 * db(g - 1.0))
    for q, m in enumerate(nl(LOGO_AKORU['telli'])):
        tel('logo_akor', 'piyano' if m == nn('E4') else 'arp', t1, m, 78, 6.0 - 0.5 * q, pan=-0.2 + 0.1 * q, tau=1.4, uzun=3.2, kes_hz=7000)
    sus('logo_akor', 'kbas', t1, t1 + int(1.4 * SR), nn(LOGO_AKORU['bas']), kaz_db=-4.0, atak=0.05, birak=1.4)   # katman 1

    def logo_bas():
        n = int(1.4 * SR) + int(1.5 * SR)
        y = sinus_katman(hz(nn('E1')), t1, n, 0.06, int(1.5 * SR))                                        # katman 2
        K['logo_akor'].ekle(t1, y, 0.0, 0.25 * db(2.0))
    isler.append(logo_bas)

    # ---- ornekleri bas, yerlestir ---------------------------------------------------------------------
    for c in C.values():
        c.hazirla()
    for is_ in isler:
        is_()
    if midi_yaz:
        midi_disari(midi_olay)
    return K, C


def midi_disari(midi_olay):
    """Belgeleme / dis dogrulama icin: calgi basina bir MIDI dosyasi (96 BPM, 480 tik; onaltilik = 120 tik
    = tam 7500 ornek). Miksteki kanallar bu olaylardan nota bankasi ile kurulur (bkz. rapor)."""
    import mido
    klasor = os.path.join(CIKTI, 'midi')
    os.makedirs(klasor, exist_ok=True)
    for ad, olaylar in midi_olay.items():
        sf2, banka, prog = CALGILAR[ad][:3]
        mid = mido.MidiFile(ticks_per_beat=480)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage('track_name', name=ad, time=0))
        tr.append(mido.MetaMessage('set_tempo', tempo=625000, time=0))
        tr.append(mido.Message('control_change', control=0, value=banka, time=0))
        tr.append(mido.Message('program_change', program=prog, time=0))
        ev = []
        for (t0, m, v, d) in olaylar:
            a = int(round(t0 / 62.5))
            b = int(round((t0 + d) / 62.5))
            ev.append((a, 1, m, v))
            ev.append((max(a + 1, b), 0, m, 0))
        ev.sort()
        son = 0
        for (tt, on, m, v) in ev:
            tr.append(mido.Message('note_on' if on else 'note_off', note=m, velocity=v, time=tt - son))
            son = tt
        mid.save(os.path.join(klasor, ad + '.mid'))


# ----------------------------------------------------------------------------
# 6) MIKS
# ----------------------------------------------------------------------------
def olcu_egri(tablo):
    return np.interp(np.arange(N), [ob(i + 1) for i in range(len(tablo))], tablo)


def salon_ir(rt_nokta, uzunluk, on_gecikme=0.022, tohum=11, erken=0.9):
    """Konser salonu durtu yaniti. Kuyruk: STFT duzleminde frekansa surekli bagli sonum (RT60(f)) verilmis
    Gauss gurultusu -> bant kenari yok, duzgun kuyruk. Orta/yan yapi: pesler ortada, tizler genis.
    Bas: seyrek erken yansimalar (salon duvarlari). rt_nokta: [(Hz, RT60 s), ...]"""
    r = np.random.RandomState(tohum)
    n = int(uzunluk * SR)
    fx = np.array([p[0] for p in rt_nokta], dtype=float)
    rx = np.array([p[1] for p in rt_nokta], dtype=float)
    out = []
    for kanal in ('m', 's'):
        w = r.standard_normal(n)
        f, t, Z = ss.stft(w, fs=SR, nperseg=1024, noverlap=768)
        rt = np.interp(np.log(np.maximum(f, 20.0)), np.log(fx), rx)
        Z = Z * 10 ** (-3.0 * t[None, :] / rt[:, None])
        if kanal == 's':
            gen = np.interp(np.log(np.maximum(f, 20.0)), np.log([100.0, 250.0, 1000.0, 4000.0]), [0.10, 0.55, 0.95, 1.1])
            Z = Z * gen[:, None]
        else:
            Z = Z * (1.0 / np.sqrt(1 + (f[:, None] / 9000.0) ** 4))
        _, y = ss.istft(Z, fs=SR, nperseg=1024, noverlap=768)
        out.append(y[:n])
    m, s = out
    tt = np.arange(n) / SR
    kur = 1.0 - np.exp(-tt / 0.030)                        # daginik alanin kurulusu
    ir = np.vstack([m + s, m - s]) * kur
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True))
    er = np.zeros((2, n))
    for ch in range(2):
        for k in range(9):                                  # erken yansimalar 9-95 ms
            p = int((0.009 + 0.0105 * k + r.uniform(0, 0.007)) * SR)
            er[ch, p] += r.choice([-1.0, 1.0]) * 0.80 ** k
    er = ss.sosfilt(ss.butter(1, 5000.0, 'low', fs=SR, output='sos'), er, axis=-1)
    er /= np.sqrt(np.sum(er ** 2, axis=1, keepdims=True))
    ir = ir + erken * 0.35 * er
    ir *= (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - (uzunluk - 0.4)) / 0.4, 0, 1)))
    ir = np.concatenate([np.zeros((2, int(on_gecikme * SR))), ir], axis=1)
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True))
    return ir


def yanki(gonderim, ir):
    g = np.vstack([0.8 * gonderim[0] + 0.2 * gonderim[1], 0.2 * gonderim[0] + 0.8 * gonderim[1]])
    out = np.zeros((2, N))
    for ch in range(2):
        out[ch] = ss.fftconvolve(g[ch], ir[ch])[:N]
    return out


def ag(x, fc, derece=2):
    return ss.sosfilt(ss.butter(derece, fc, 'low', fs=SR, output='sos'), x, axis=-1)


def yg(x, fc, derece=2):
    return ss.sosfilt(ss.butter(derece, fc, 'high', fs=SR, output='sos'), x, axis=-1)


def can_eq(x, f0, q, kazanc_db):
    A = 10 ** (kazanc_db / 40.0)
    w0 = 2 * np.pi * f0 / SR
    al = np.sin(w0) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w0), 1 - al * A]
    a = [1 + al / A, -2 * np.cos(w0), 1 - al / A]
    return ss.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1)


def raf(x, f0, kazanc_db):
    """Yuksek raf (RBJ, S = 0.7)."""
    A = 10 ** (kazanc_db / 40.0)
    w0 = 2 * np.pi * f0 / SR
    al = np.sin(w0) / 2 * np.sqrt((A + 1 / A) * (1 / 0.7 - 1) + 2)
    c = np.cos(w0)
    b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * al)]
    a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * al]
    return ss.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1)


def kanal_isle(ad, x):
    """Kanal EQ'su: sicak, yuvarlak; 250-500 Hz yigilmasi acilir, 2-6 kHz yumusak tutulur, 6 kHz ustune biraz hava."""
    if ad == 'ped_yay':
        x = can_eq(ag(yg(x, 180.0, 2), 4000.0, 2), 350.0, 0.8, -3.0)
    elif ad == 'ped_korno':
        x = can_eq(ag(yg(x, 150.0, 2), 3000.0, 1), 350.0, 0.8, -3.0)
    elif ad == 'tiz_yay':
        x = raf(can_eq(yg(x, 300.0, 2), 3000.0, 0.9, -3.0), 7000.0, 10.0)
    elif ad == 'tema_yay':
        x = can_eq(ag(yg(x, 110.0, 2), 4500.0, 2), 350.0, 0.8, -2.0)
    elif ad == 'tema_ust':
        x = raf(can_eq(yg(x, 200.0, 2), 3200.0, 0.9, -4.0), 7000.0, 10.0)
    elif ad == 'tema_korno':
        x = can_eq(can_eq(ag(yg(x, 110.0, 2), 5000.0, 1), 330.0, 0.8, -3.0), 1400.0, 0.8, 2.0)
    elif ad == 'tema_syn':
        x = yg(x, 150.0, 2)
    elif ad == 'bas1':
        x = ag(yg(x, 45.0, 2), 600.0, 2)
    elif ad in ('bas_hale', 'varis_hale'):
        x = ag(yg(x, 110.0, 4), 520.0, 2)                 # temel suzulur: yalnizca ust armonikler ("hale")
    elif ad in ('bas_derin',):
        x = ag(x, 160.0, 4)
    elif ad in ('motor_arp', 'motor_pno', 'motor_syn'):
        x = raf(yg(x, 140.0, 2), 5000.0, 4.0)
    elif ad == 'motor_ust':
        x = raf(yg(x, 300.0, 2), 6000.0, 6.0)
    elif ad == 'motor_sol':
        x = yg(x, 70.0, 2)
    elif ad in ('ped_syn', 'tiz_syn'):
        x = can_eq(yg(x, 160.0, 2), 350.0, 0.8, -3.0)
    elif ad in ('varis', 'varis_korno'):
        x = can_eq(yg(x, 70.0, 2), 330.0, 0.8, -2.0)
    elif ad == 'varis_k34':
        x = ag(x, 200.0, 2)
    elif ad == 'varis_yay':
        x = raf(can_eq(yg(x, 90.0, 2), 3000.0, 0.9, -3.0), 7000.0, 6.0)
    elif ad in ('varis_bas', 'varis_kb'):
        x = ag(x, 500.0, 2)
    elif ad == 'varis_vur':
        x = ag(x, 300.0, 2)
    elif ad in ('kart', 'logo', 'logo_akor', 'varis_tel'):
        x = yg(x, 35.0, 2)
    return x


def varis_zarfi(tt, hizli=25.0, egim=4.0):
    """Varis akoru: 59.0 s'ye kadar (1.5 s) tam tutulur; sonra hizli bir inis (0.25 s sabitli, 'hizli' dB) ve
    'egim' dB/s'lik duzgun, tekduze bir sonumle salona birakilir (-60 dBFS'ye ~64 s'de iner)."""
    d = np.maximum(tt - 59.0, 0.0)
    return db(-hizli * (1.0 - np.exp(-d / 0.25)) - egim * d)


def miks(K):
    kuru = np.zeros((2, N))
    gon_ = {'salon': np.zeros((2, N)), 'uzun': np.zeros((2, N)), 'kart': np.zeros((2, N)), 'logo': np.zeros((2, N))}
    govde = {}
    tt = np.arange(N) / SR
    ana = db(np.interp(np.arange(N), [(i + 0.5) * OLCU for i in range(24)], ANA))     # olcu ortalarinda
    # montaj kanallari 57.5 s'de 70 ms'de kapanir: butun hareketli sesler durur
    kes = 0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 57.5) / 0.07, 0, 1))
    vz = varis_zarfi(tt)
    for ad, (kaz, gon, salon) in MIKS.items():
        x = kanal_isle(ad, K[ad].x)
        if ad in GRUP:
            x = x * (db(olcu_egri(DINAMIK[GRUP[ad]])) * ana * kes)[None, :]
        if ad in ('varis', 'varis_bas'):
            x = x * vz[None, :]
        if ad in ('varis_yay', 'varis_korno', 'varis_k34', 'varis_kb', 'varis_hale'):  # yaylar, kornolar, kontrbas susar: kuyrugu koyu synth pedi ve Mi1 sinusu tasir
            x = x * varis_zarfi(tt, hizli=45.0, egim=8.0)[None, :]
        if ad == 'varis_tel':                                # vurulan akor da susturucuyla yumusakca kisilir
            x = x * varis_zarfi(tt, hizli=14.0, egim=3.0)[None, :]
        gl, gr = np.sqrt(np.mean(x[0] ** 2) + 1e-20), np.sqrt(np.mean(x[1] ** 2) + 1e-20)
        dn = float(np.clip((gr / gl) ** 0.5, 0.8, 1.25))          # kanal sol/sag dengesi ortalanir
        x = x * np.array([[dn], [1.0 / dn]])
        x = x * db(kaz)
        govde[ad] = x
        kuru += x
        gon_[salon] += gon * x
    # konser salonu (montaj): RT60 ~2.1 s orta, tizlerde kisa
    ir_salon = salon_ir([(60, 2.2), (250, 2.2), (500, 2.2), (1000, 2.1), (2000, 1.9), (4000, 1.5), (8000, 1.1), (16000, 0.7)],
                        3.2, tohum=11)
    islak = raf(yanki(gon_['salon'], ir_salon), 6000.0, 4.0)
    # varista montaj salonunun donusu 0.30 s'de kapatilir: Si majorun (Re#, Fa#) kuyrugu Mi akoruna karismasin
    islak = islak * (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 57.5) / 0.30, 0, 1)))[None, :]
    # varis akoru: uzun salon
    ir_uzun = salon_ir([(60, 4.0), (250, 4.0), (500, 3.9), (1000, 3.7), (2000, 3.1), (4000, 2.3), (8000, 1.5), (16000, 0.9)],
                       5.8, on_gecikme=0.030, tohum=39, erken=0.6)
    islak_uzun = yanki(gon_['uzun'], ir_uzun)
    ir_logo = salon_ir([(60, 2.4), (250, 2.5), (500, 2.5), (1000, 2.4), (2000, 2.0), (4000, 1.5), (8000, 1.1), (16000, 0.7)],
                       3.4, tohum=65)
    islak_kart = yanki(gon_['kart'], ir_logo)
    islak_logo = yanki(gon_['logo'], ir_logo)
    # logo sessizlikten girsin: logo disindaki her sey 64.2-64.95 s arasinda sifira cekilir (fader)
    son_fader = 0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 64.2) / 0.75, 0, 1))
    x = (kuru - govde['logo'] - govde['logo_akor'] + islak + islak_uzun + islak_kart) * son_fader[None, :] + govde['logo'] + govde['logo_akor'] + islak_logo
    govde['islak_salon'] = islak
    govde['islak_uzun'] = islak_uzun
    govde['islak_kart'] = islak_kart
    govde['islak_logo'] = islak_logo
    return x, govde


# ----------------------------------------------------------------------------
# 7) MASTER
# ----------------------------------------------------------------------------
def k_agirlik(x):
    b1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
    a1 = [1.0, -1.69065929318241, 0.73248077421585]
    b2 = [1.0, -2.0, 1.0]
    a2 = [1.0, -1.99004745483398, 0.99007225036621]
    return ss.lfilter(b2, a2, ss.lfilter(b1, a1, x, axis=-1), axis=-1)


def lufs_butunlesik(x):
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
    """Ileri bakisli seffaf tepe sinirlayici (yalnizca emniyet)."""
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
    # 23 Hz ustu geciren (2. derece): 27-35 Hz temelleri yasar; DC yok
    x = ss.sosfilt(ss.butter(2, 23.0, 'high', fs=SR, output='sos'), x, axis=-1)
    # 120 Hz alti mono ve ortada: yan kanal 120 Hz'den yuksek gecirilir (sifir fazli)
    orta, yan = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2
    yan = ss.sosfiltfilt(ss.butter(2, 120.0, 'high', fs=SR, output='sos'), yan)
    x = np.vstack([orta + yan, orta - yan])
    x = x - x.mean(axis=1, keepdims=True)
    # sol/sag dengesi: 2.5 s'lik bloklarda olculen kayma, yavas ve yumusak bir denge duzeltmesiyle ortalanir (+-1.5 dB sinir)
    nb = N // OLCU
    oran = np.array([np.log(np.sqrt((np.mean(x[1, i * OLCU:(i + 1) * OLCU] ** 2) + 1e-12) /
                                    (np.mean(x[0, i * OLCU:(i + 1) * OLCU] ** 2) + 1e-12))) for i in range(nb)])
    oran = np.clip(np.convolve(np.pad(oran, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid'), -0.17, 0.17)
    egri = np.interp(np.arange(N), (np.arange(nb) + 0.5) * OLCU, oran)
    x = np.vstack([x[0] * np.exp(egri / 2), x[1] * np.exp(-egri / 2)])
    f0, f1 = int(71.0 * SR), T_SESSIZ
    x[:, f0:f1] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(f1 - f0) / (f1 - f0))
    x[:, f1:] = 0.0
    x[:, 0] = 0.0
    gr, oran = 0.0, 0.0
    y = x
    for _i in range(4):
        l = lufs_butunlesik(y)
        x = x * 10 ** ((HEDEF_LUFS - l) / 20.0)
        y, gr, oran = sinirla(x, TAVAN_DB)
    return y, gr, oran


def main():
    global CIKTI
    if '--cikti' in sys.argv:
        CIKTI = os.path.abspath(os.path.expanduser(sys.argv[sys.argv.index('--cikti') + 1]))
    for _p in (FR3, GU, BDAVUL):
        if not os.path.isfile(_p):
            raise SystemExit('bestele_a3.py DURDU: eksik dosya %s\n  bash kaynak_indir.sh  (FluidR3 icin: apt install fluid-soundfont-gm)' % _p)
    os.makedirs(CIKTI, exist_ok=True)
    K, C = icra()
    x, govde = miks(K)
    y, gr, oran = master(x)
    assert y.shape == (2, N)
    sf.write(os.path.join(CIKTI, 'muzik.wav'), y.T, SR, subtype='PCM_24')
    print('muzik.wav yazildi: %.3f s, LUFS %.2f, ornek tepe %.2f dBFS, gercek tepe %.2f dBFS, '
          'sinirlayici en cok %.2f dB (orneklerin %% %.3f\'inde >0.1 dB)'
          % (N / SR, lufs_butunlesik(y), 20 * np.log10(np.abs(y).max()), gercek_tepe_db(y), gr, 100 * oran))
    with open(os.path.join(CIKTI, '_akort.json'), 'w') as f:
        json.dump({ad: {'%d/%d' % k: round(v, 2) for k, v in c.sent.items()} for ad, c in C.items()}, f, indent=1)
    if '--govde' in sys.argv:
        yk = {ad: k_agirlik(a) for ad, a in govde.items()}
        yk['TOPLAM'] = k_agirlik(x)
        bol = [('o1', 0, 2.5), ('o2-5', 2.5, 12.5), ('o6-9', 12.5, 22.5), ('o10-13', 22.5, 32.5), ('o14-17', 32.5, 42.5),
               ('o18-19', 42.5, 47.5), ('o20-23', 47.5, 57.5), ('varis', 57.5, 59.0), ('kart', 60, 64), ('logo', 65, 69)]
        print('K-agirlikli seviye (LUFS benzeri, master oncesi)')
        print('%-12s' % 'kanal' + ''.join('%8s' % b[0] for b in bol))
        for ad, a in yk.items():
            print('%-12s' % ad + ''.join('%8.1f' % (-0.691 + 10 * np.log10(np.mean(a[:, int(b[1] * SR):int(b[2] * SR)] ** 2) * 2 + 1e-12))
                                         for b in bol))
        np.save(os.path.join(CIKTI, '_govde.npy'), np.stack([govde[k].astype(np.float32) for k in govde]))
        with open(os.path.join(CIKTI, '_govde.txt'), 'w') as f:
            f.write('\n'.join(govde.keys()))


if __name__ == '__main__':
    main()
