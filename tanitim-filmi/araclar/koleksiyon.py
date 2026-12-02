#!/usr/bin/env python3
"""Kurgudaki bütün klipleri Shutterstock hesabında tek bir video koleksiyonunda toplar.

Lisanslama YAPMAZ: yalnızca koleksiyon oluşturur, klipleri ekler ve sonucu doğrular. Lisanslamayı hesap sahibi yapar.
Ayrıca her klibin abonelik planının içinde olduğunu denetler (plan dışı klipler API'den dönmez).

Kullanım: python3 araclar/koleksiyon.py kurgu.json "Koleksiyon adı" durum.json
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sstk  # noqa: E402  (ortak saatlik istek sayacı)

API = "https://api.shutterstock.com/v2"


def cagri(yontem: str, yol: str, govde=None):
    assert "/licenses" not in yol, "bu araç lisans uç noktalarını çağırmaz"
    sstk._budget()
    veri = json.dumps(govde).encode("utf-8") if govde is not None else None
    req = urllib.request.Request(API + yol, data=veri, method=yontem,
                                 headers={"User-Agent": "stock-scout/1.0", "Accept": "application/json", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            t = r.read().decode("utf-8")
            return r.status, (json.loads(t) if t.strip() else None)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")[:500]


def klipler(kurgu_yolu: str) -> list[str]:
    out: list[str] = []
    for c in json.load(open(kurgu_yolu, encoding="utf-8"))["cekimler"]:
        if c["klip"] not in out:
            out.append(c["klip"])
    return out


def plan_disi(idler: list[str]) -> list[str]:
    """Abonelik planının dışındaki klipler: toplu sorguda dönmeyen kimlikler."""
    donen: set[str] = set()
    for i in range(0, len(idler), 45):
        kod, y = cagri("GET", "/videos?view=minimal&" + "&".join("id=" + x for x in idler[i:i + 45]))
        if kod != 200:
            raise SystemExit(f"plan denetimi başarısız: HTTP {kod} {y}")
        donen.update(str(v["id"]) for v in y.get("data", []))
    return [x for x in idler if x not in donen]


def main():
    kurgu, ad, durum_yolu = sys.argv[1:4]
    idler = klipler(kurgu)
    disarida = plan_disi(idler)
    if disarida:
        raise SystemExit(f"plan dışı klipler var, koleksiyon oluşturulmadı: {disarida}")
    durum = {"ad": ad, "idler": idler}
    kod, y = cagri("POST", "/videos/collections", {"name": ad})
    if kod not in (200, 201):
        raise SystemExit(f"koleksiyon oluşturulamadı: HTTP {kod} {y}")
    kid = durum["id"] = str(y["id"])
    for i in range(0, len(idler), 50):
        kod, y = cagri("POST", f"/videos/collections/{kid}/items", {"items": [{"id": x} for x in idler[i:i + 50]]})
        if kod not in (200, 204):
            raise SystemExit(f"klipler eklenemedi: HTTP {kod} {y}")
        time.sleep(1)
    time.sleep(3)
    kod, y = cagri("GET", f"/videos/collections/{kid}/items?per_page=150")
    icinde = [str(d["id"]) for d in (y.get("data") or [])] if isinstance(y, dict) else []
    durum["eksik"] = [x for x in idler if x not in icinde]
    json.dump(durum, open(durum_yolu, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"koleksiyon {kid} «{ad}»: {len(icinde)} klip, eksik: {durum['eksik'] or 'yok'}")


if __name__ == "__main__":
    main()
