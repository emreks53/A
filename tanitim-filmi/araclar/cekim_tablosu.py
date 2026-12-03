#!/usr/bin/env python3
"""Kurgu listesindeki her çekimden üç kare (baş, orta, son) alıp numaralı kontrol tabloları üretir.

Kareler render hattından geçer (itme, renk, yazı, doku); kurguyu izlemeden gözden geçirmeye yarar.

Kullanım: python3 araclar/cekim_tablosu.py kurgu.json cikti_on_eki [--satir 12] [--boyut 640x360]
Çıktı: cikti_on_eki_1.jpg, cikti_on_eki_2.jpg ...
"""
from __future__ import annotations

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import render  # noqa: E402

KW, KH = 266, 150      # küçük kare boyutu


def _cekim(args):
    kurgu, boyut, i = args
    cv2.setNumThreads(1)
    film = render.Film(kurgu, boyut)
    c = film.cekimler[i]
    f0, f1 = int(round(c["t0"] * film.fps)), int(round(c["t1"] * film.fps))
    f1 = min(f1, film.n)
    secim = [min(f1 - 1, f0 + 4), (f0 + f1) // 2, max(f0, f1 - 1)]
    out = []
    for f in secim:
        k = (render.ekran_rengi(film.kare(f))[..., ::-1] * 255 + 0.5).astype(np.uint8)      # filmde görüleceği renklerle
        out.append(cv2.resize(k, (KW, KH), interpolation=cv2.INTER_AREA))
    T = film.k["izgara"]["T"]
    motto = next((m["id"] for m in film.mottolar if m["t0"] - 1e-6 <= c["t0"] < m["t1"] - 1e-6), "-")
    etiket = f"#{i} v{c['t0'] / T:.1f} {c['t0']:.2f}s {c['klip']}@{c['giris']:g} {motto}"
    return i, out, etiket


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kurgu")
    ap.add_argument("on_ek")
    ap.add_argument("--satir", type=int, default=12, help="tablo başına satır (satırda iki çekim)")
    ap.add_argument("--boyut", default="640x360")
    a = ap.parse_args()
    boyut = tuple(int(x) for x in a.boyut.split("x"))
    n = len(render.Film(a.kurgu, boyut).cekimler)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 1)) as ex:
        sonuc = sorted(ex.map(_cekim, [(a.kurgu, boyut, i) for i in range(n)], chunksize=4))
    ET = 16
    hucre_w, hucre_h = KW * 3 + 6, KH + ET
    per = a.satir * 2
    for s in range(0, n, per):
        grup = sonuc[s:s + per]
        satir = (len(grup) + 1) // 2
        tablo = np.zeros((satir * hucre_h, hucre_w * 2, 3), np.uint8)
        for j, (i, kareler, etiket) in enumerate(grup):
            x0, y0 = (j % 2) * hucre_w, (j // 2) * hucre_h
            cv2.putText(tablo, etiket, (x0 + 3, y0 + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (80, 230, 255), 1, cv2.LINE_AA)
            for k, kare in enumerate(kareler):
                tablo[y0 + ET:y0 + ET + KH, x0 + k * KW:x0 + (k + 1) * KW] = kare
        yol = f"{a.on_ek}_{s // per + 1}.jpg"
        cv2.imwrite(yol, tablo, [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(yol)


if __name__ == "__main__":
    main()
