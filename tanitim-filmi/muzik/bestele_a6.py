#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bestele_a6.py  --  "Kenz" film muzigi, yorum A6 = A5g (filmdeki muzik, DEGISMEDEN) + dort yeni katman
====================================================================================================================
  python3 muzik/bestele_a6.py                 -> muzik/a6/muzik.wav  (72.5 s, 48 kHz, 24 bit, -16 LUFS)
  python3 muzik/bestele_a6.py --cikti DIZIN   -> DIZIN/muzik.wav

  1. A5g'nin master ONCESI miksi bestele_a4g.py'nin kendi fonksiyonlariyla kurulur (icra + miks; A5g'nin notalari, seviyeleri,
     salonu aynen).  Bu miks A5g'nin master'indan gecince A5g/muzik.wav bayt bayt cikar (md5 92c288ef...): betik bunu da dogrular
     (--a5g-denetle).
  2. Dort yeni katman (a6_katmanlar.py: notalar, calgilar, seviyeler, kesme ve yazi anlari) bu miksin USTUNE eklenir; her biri
     A5g'nin salon yankisina gonderilir; 57.5 s'deki varistan hemen once kapanir.
  3. Toplam, A5g'nin KENDI master'indan gecer (ayni suzgecler, ayni sol/sag dengesi, ayni -16 LUFS hedefi, ayni sinirlayici).
     57.5 s'den sonrasi A5g ile ayni kalir (yalnizca master kazanci farki; olculdu: rapor_a6.md).

  KIMSE DINLEMEDI: katmanlar kurularak yazildi ve yalnizca olculerek dogrulandi (rapor_a6.md).  Son karari dinleyen kisi verir.
  Bagimliliklar: bestele_a4g.py ile ayni (fluidsynth 2.3.4, FluidR3_GM.sf2, GeneralUser GS 2.0.3 -> bash kaynak_indir.sh).
"""
import os, sys, json, hashlib, argparse
import numpy as np
import soundfile as sf

BURADA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURADA)
import bestele_a4g as A          # noqa: E402
import a6_katmanlar as K6         # noqa: E402

SR, N = A.SR, A.N
VARIS = 57.5


class Baglam:
    """Katman tasariminin gordugu baglam: A5g modulu, montajin kesmeleri ve yazi degisimleri, A5g'nin master oncesi miksi."""

    def __init__(self, taban):
        self.A = A
        self.SR, self.N = SR, N
        T = A.VURUS / SR
        self.kesmeler = [(k / SR, k / SR / T, round(k / SR / T * 4) / 4) for k in K6.KESMELER]
        self.mottolar = [(b * T, float(b), float(b)) for b in K6.MOTTO_VURUS]
        self.bolumler = [12.5, 22.5, 32.5, 42.5]
        self.varis = VARIS
        self.taban = taban


def _md5(yol):
    h = hashlib.md5()
    with open(yol, 'rb') as f:
        for p in iter(lambda: f.read(1 << 20), b''):
            h.update(p)
    return h.hexdigest()


def kur(cikti, a5g_denetle=False):
    A.CIKTI = cikti
    os.makedirs(cikti, exist_ok=True)
    A.kaynak_denetle()
    A.kaynak_surum_uyarisi()
    Kn, C, nabiz = A.icra(midi_yaz=False)
    taban, _ = A.miks(Kn, nabiz)
    if a5g_denetle:
        y5, _, _ = A.master(taban)
        yol = os.path.join(cikti, '_a5g_denetim.wav')
        sf.write(yol, y5.T, SR, subtype='PCM_24', format='WAV')
        ozet = _md5(yol)
        os.remove(yol)
        print('A5g (master oncesi miks + A5g master) md5 %s -> %s' % (ozet, 'AYNI' if ozet == A.TESLIM_MD5 else 'FARKLI (beklenen %s)' % A.TESLIM_MD5))
    B = Baglam(taban)
    kl = K6.katmanlar(B)
    tt = np.arange(N) / SR
    kes = 0.5 + 0.5 * np.cos(np.pi * np.clip((tt - VARIS) / 0.07, 0, 1))
    ir_salon = A.salon_ir([(60, 2.2), (250, 2.2), (500, 2.2), (1000, 2.1), (2000, 1.9), (4000, 1.5), (8000, 1.1), (16000, 0.7)], 3.2, tohum=11)
    yeni = []
    for k in kl:
        x = np.asarray(k['x'], dtype=np.float64) * kes[None, :]
        g = k.get('gon', 0.15)
        if g > 0:
            islak = A.raf(A.yanki(g * x, ir_salon), 6000.0, 4.0)
            islak = islak * (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - VARIS) / 0.30, 0, 1)))[None, :]
            x = x + islak
        yeni.append(x)
    toplam = np.array(taban, dtype=np.float64) + sum(yeni)
    y, gr, oran = A.master(toplam)
    assert y.shape == (2, N)
    hedef = os.path.join(cikti, 'muzik.wav')
    gecici = hedef + '.yaziliyor'
    sf.write(gecici, y.T, SR, subtype='PCM_24', format='WAV')
    os.replace(gecici, hedef)
    print('muzik.wav yazildi: %.3f s, LUFS %.2f, gercek tepe %.2f dBFS, sinirlayici en cok %.2f dB (orneklerin %%%.3f\'inde > 0.1 dB)'
          % (N / SR, A.lufs_butunlesik(y), A.gercek_tepe_db(y), gr, 100 * oran))
    print('md5 %s  (A6_MD5 %s: %s)' % (_md5(hedef), K6.A6_MD5, 'AYNI' if _md5(hedef) == K6.A6_MD5 else 'AYNI DEGIL'))
    return hedef


def main():
    ap = argparse.ArgumentParser(prog='bestele_a6.py', description='"Kenz" film muzigi, yorum A6 (A5g + dort yeni katman): muzik.wav kurar.')
    ap.add_argument('--cikti', metavar='DIZIN', default=os.path.join(BURADA, 'a6'), help='cikti dizini (varsayilan: muzik/a6)')
    ap.add_argument('--a5g-denetle', dest='a5g', action='store_true', help='ayrica A5g miksinin A5g md5\'ini verdigini dogrula')
    s = ap.parse_args()
    kur(os.path.abspath(os.path.expanduser(s.cikti)), s.a5g)


if __name__ == '__main__':
    main()
