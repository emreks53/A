#!/usr/bin/env python3
"""plan.json (vuruş cinsinden kurgu planı) -> kurgu.json (saniye cinsinden kesin kurgu listesi).

Plan, müziğin vuruş ızgarası üzerine yazılır: her motto kaç vuruş ekranda kalacak ve altında hangi
klipler kaçar vuruş gösterilecek. Bu betik vuruşları kare hassasiyetinde zamana çevirir, her çekime
itme (zoom) değerlerini atar, kapanış kartı ile logo zamanlamasını hesaplar ve özet basar.

Kullanım: python3 kurgu.py plan.json kurgu.json
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np


def izgara_bul(plan: dict, kok: str, calisma: str) -> tuple[float, float]:
    """Vuruş ızgarası: vuruş k'nın zamanı = t0 + k*T (müzik zamanı)."""
    if "izgara" in plan:
        return plan["izgara"]["t0"], plan["izgara"]["T"]
    yol = plan["muzik"]["vuruslar"]
    for k in (kok, calisma):
        if os.path.exists(os.path.join(k, yol)):
            yol = os.path.join(k, yol)
            break
    b = np.asarray(json.load(open(yol))["beats"], float)
    k = np.arange(len(b))
    T, t0 = np.polyfit(k, b, 1)
    return float(t0), float(T)


def main():
    plan_yolu, cikti = sys.argv[1], sys.argv[2]
    plan = json.load(open(plan_yolu, encoding="utf-8"))
    kok = os.path.dirname(os.path.abspath(plan_yolu))
    calisma = os.path.expanduser(os.environ.get("KENZ_CALISMA", plan.get("calisma", "")))
    fps = plan.get("fps", 24)
    g_t0, T = izgara_bul(plan, kok, calisma)
    muzik_bas = plan["muzik"].get("bas", 0.0)      # müziğin kullanılmaya başlandığı an (müzik zamanı)
    gecikme = plan["muzik"].get("gecikme", 0.0)    # filmde müzikten önceki sessizlik

    def kare(t: float) -> float:
        return round(t * fps) / fps

    def vurus_zamani(k: float) -> float:
        """Film zamanı (kareye oturtulmuş)."""
        return kare(g_t0 + k * T - muzik_bas + gecikme)

    Z = plan.get("itme", {})
    z_bas = Z.get("bas", 1.0)
    z_vurus = Z.get("vurus_basina", 0.40)   # tek vuruşluk çekimde ölçek artışı (referans: %100 -> %140)
    # tek tip itme: her çekimde ölçek vuruş başına aynı oranla büyür (z1 = z0 * oran ** (süre / T) * telafi);
    # telafi, klibin kendi kamerası geri çekilip ileri giderken ekranda görülen yaklaşmayı eşitler
    z_oran = Z.get("oran")

    cekimler, mottolar = [], []
    imlec = plan["montaj"]["ilk_vurus"]
    for blok in plan["bloklar"]:
        v = blok["vurus"]
        b0 = imlec
        toplam = sum(c["vurus"] for c in blok["cekimler"])
        if abs(toplam - v) > 1e-6:
            raise SystemExit(f"{blok.get('id')}: çekim vuruşları ({toplam}) motto vuruşuna ({v}) eşit değil")
        if blok.get("satirlar"):
            m = {"id": blok["id"], "satirlar": blok["satirlar"], "t0": vurus_zamani(b0), "t1": vurus_zamani(b0 + v)}
            for anahtar in ("merkez", "olcek"):
                if anahtar in blok:
                    m[anahtar] = blok[anahtar]
            if "satir_vuruslari" in blok:      # satırlar sırayla belirir (motto başına göre vuruş)
                m["satir_zamanlari"] = [vurus_zamani(b0 + sv) for sv in blok["satir_vuruslari"]]
            mottolar.append(m)
        cb = b0
        for c in blok["cekimler"]:
            t0, t1 = vurus_zamani(cb), vurus_zamani(cb + c["vurus"])
            sure = t1 - t0
            z0 = c.get("z0", z_bas)
            z1 = c.get("z1", z0 + c.get("itme", z_vurus) * c["vurus"] ** 0.5)
            if c.get("geri"):
                z0, z1 = z1, z0
            cek = {"klip": str(c["klip"]), "giris": float(c["giris"]), "t0": t0, "t1": t1, "zoom": [round(z0, 4), round(z1, 4)],
                   "tohum": len(cekimler)}
            if z_oran is not None:
                if "z1" in c or "itme" in c or c.get("geri"):
                    raise SystemExit(f"{blok.get('id')} / {c['klip']}: tek tip itmede z1, itme ve geri verilmez (yalnızca z0 ve telafi)")
                cek["telafi"] = c.get("telafi", 1.0)
            for anahtar in ("cx", "cy", "ox", "oy", "don", "ayna", "hiz", "guc", "pozlama", "yumusak", "aralik", "tekrarsiz"):
                if anahtar in c:
                    cek[anahtar] = c[anahtar]
            cekimler.append(cek)
            cb += c["vurus"]
        imlec += v

    # kart tam vuruşta erimeye başlar; son çekim karta erir
    K = dict(plan["kart"])
    kart_b = imlec + K.pop("vurus_kayma", 0)
    kart_t0 = vurus_zamani(kart_b)
    K["t0"] = kart_t0
    K.setdefault("erime", 5 / fps)
    cekimler[-1]["t1"] = kare(kart_t0 + K["erime"] + 2 / fps)
    if z_oran is not None:      # bitiş ölçeği, son çekimin karta uzayan süresi dahil, kesin sürelerden
        for cek in cekimler:
            z0 = cek["zoom"][0]
            cek["zoom"] = [round(z0, 4), round(z0 * z_oran ** ((cek["t1"] - cek["t0"]) / T) * cek["telafi"], 4)]
    if mottolar:
        mottolar[-1]["t1"] = kart_t0   # son motto kart yazısıyla üst üste binmesin: kartın ilk karesinde kesilir
    # kart yazısı: kelime zamanları vuruş cinsinden (kart vuruşuna göre)
    K["kelime_zamanlari"] = [vurus_zamani(kart_b + kv) for kv in K.pop("kelime_vuruslari")]
    K["yazi_cikis"] = vurus_zamani(kart_b + K.pop("yazi_cikis_vurus"))

    L = dict(plan["logo"])
    L["t0"] = vurus_zamani(kart_b + L.pop("vurus"))
    L["harf_zamanlari"] = [vurus_zamani(kart_b + hv) for hv in L.pop("harf_vuruslari")]
    son = vurus_zamani(kart_b + plan["son_vurus"])
    sure = kare(son)

    kurgu = {
        "fps": fps, "boyut": plan.get("boyut", [1280, 720]), "sure": sure, "calisma": plan.get("calisma", ""),
        "tohum": plan.get("tohum", 7), "yazi": plan["yazi"],
        "muzik": {**{k: v for k, v in plan["muzik"].items() if k != "vuruslar"}},
        "acilis": plan.get("acilis", {"t0": 0.0, "t1": 0.5}),
        "kapanis": {"t0": kare(sure - plan.get("kapanis_sure", 0.8)), "t1": sure},
        "cekimler": cekimler, "mottolar": mottolar, "kart": K, "logo": L,
        "izgara": {"t0": g_t0, "T": T, "bpm": 60.0 / T},
    }
    json.dump(kurgu, open(cikti, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # ---- özet
    sureler = [c["t1"] - c["t0"] for c in cekimler]
    benzersiz = sorted({c["klip"] for c in cekimler})
    print(f"vuruş: T={T:.4f}s ({60/T:.1f} BPM), ızgara t0={g_t0:.3f}s")
    print(f"süre: {sure:.2f}s | montaj: {cekimler[0]['t0']:.2f}-{kart_t0:.2f}s | kart: {kart_t0:.2f}s | logo: {L['t0']:.2f}s")
    print(f"çekim: {len(cekimler)} (benzersiz klip {len(benzersiz)}), ortalama {np.mean(sureler):.2f}s, en kısa {min(sureler):.2f}s, en uzun {max(sureler):.2f}s")
    print(f"motto: {len(mottolar)} montajda + 1 kartta")
    for m in mottolar:
        metin = " ".join(m["satirlar"])
        d = m["t1"] - m["t0"]
        kelime = len(metin.split())
        uyari = "  <-- hızlı" if kelime / d > 3.4 else ""
        print(f"  {m['t0']:6.2f}-{m['t1']:6.2f} ({d:4.2f}s, {kelime/d:3.1f} kelime/sn) {m['id']} {metin}{uyari}")
    # aynı klibin art arda / yakın kullanımı
    for i, c in enumerate(cekimler):
        for j in range(max(0, i - 6), i):
            if cekimler[j]["klip"] == c["klip"]:
                print(f"  UYARI: {c['klip']} klibi {j}. ve {i}. çekimde yakın tekrar")


if __name__ == "__main__":
    main()
