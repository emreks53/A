#!/usr/bin/env python3
"""Kurgudaki kliplerin, hesapta ZATEN lisanslanmış filigransız dosyalarını indirir. Yeni lisans ALMAZ.

Yalnızca şu uçlar çağrılır (yol kalıbı her çağrıda denetlenir, başka hiçbir lisans ucuna gidilemez):
  GET  /videos/licenses?...                     lisans listesi (salt okunur)
  POST /videos/licenses/{lisans_id}/downloads   var olan lisansın dosyası için indirme bağlantısı (hak harcamaz)
  GET  /user/subscriptions                      kalan hak sayısı (indirmenin hak harcamadığını doğrulamak için)
Yeni lisans alan uç (POST /videos/licenses) bu araçtan çağrılamaz. Lisanslamayı hesap sahibi yapar.

Dosyalar $KENZ_CALISMA/footage/lisansli/<klip>.<uzantı> olarak yazılır; render.py önizleme yerine bunları kullanır.
Saatlik istek sınırı sstk.py'nin ortak sayacıyla korunur: sınır dolunca araç durur, sonra aynı komutla kaldığı yerden sürer.

Kullanım:
  python3 araclar/lisansli_indir.py kurgu.json            # eksik dosyaları indir
  python3 araclar/lisansli_indir.py kurgu.json --liste    # yalnızca durum: lisanslı mı, dosya var mı
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sstk  # noqa: E402  (ortak saatlik istek sayacı)

API = "https://api.shutterstock.com/v2"
IZINLI = (
    ("GET", re.compile(r"^/videos/licenses\?[A-Za-z0-9_=&%.-]*$")),
    ("POST", re.compile(r"^/videos/licenses/[A-Za-z0-9_-]{8,}/downloads$")),
    ("GET", re.compile(r"^/user/subscriptions$")),
)


def cagri(yontem: str, yol: str, govde=None):
    if not any(yontem == y and k.match(yol) for y, k in IZINLI):
        raise SystemExit(f"izin verilmeyen çağrı: {yontem} {yol}")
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


def lisanslar() -> dict[str, dict]:
    """klip kimliği -> en yeni indirilebilir lisans kaydı (kullanıcı bilgisi atılır)."""
    har: dict[str, dict] = {}
    sayfa = 1
    while True:
        kod, y = cagri("GET", f"/videos/licenses?per_page=200&page={sayfa}&sort=newest")
        if kod != 200:
            raise SystemExit(f"lisans listesi okunamadı: HTTP {kod} {y}")
        for x in y.get("data", []):
            kimlik = str(x["video"]["id"])
            if kimlik not in har and x.get("is_downloadable", True):
                har[kimlik] = {"lisans": x["id"], "boyut": (x["video"].get("format") or {}).get("size"), "zaman": x.get("download_time")}
        if sayfa * 200 >= y.get("total_count", 0) or not y.get("data"):
            return har
        sayfa += 1


def kalan_hak() -> int | None:
    kod, y = cagri("GET", "/user/subscriptions")
    if kod != 200:
        return None
    for s in y.get("data", []):
        if s.get("asset_type") == "videos":
            return (s.get("allotment") or {}).get("downloads_left")
    return None


def var_olan(dizin: str, klip: str) -> str | None:
    for uz in (".mp4", ".mov"):
        p = os.path.join(dizin, klip + uz)
        if os.path.isfile(p) and os.path.getsize(p) > 100_000:
            return p
    return None


def olc(yol: str) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=codec_name,width,height,r_frame_rate,field_order:format=duration", "-of", "json", yol],
                       capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        s = j["streams"][0]
        return {"kodek": s.get("codec_name"), "en": s.get("width"), "boy": s.get("height"), "fps": s.get("r_frame_rate"),
                "alan": s.get("field_order"), "sure": round(float(j["format"]["duration"]), 2)}
    except Exception:
        return {}


def indir(adres: str, hedef_govde: str) -> str:
    yol = urllib.parse.urlparse(adres).path.lower()
    uz = ".mov" if yol.endswith(".mov") else ".mp4"
    hedef = hedef_govde + uz
    gecici = hedef + ".indiriliyor"
    r = subprocess.run(["curl", "-fsSL", "--retry", "3", "--retry-delay", "2", "-o", gecici, adres], capture_output=True, text=True)
    if r.returncode != 0:
        if os.path.exists(gecici):
            os.remove(gecici)
        raise RuntimeError(f"indirme başarısız (curl {r.returncode}): {r.stderr.strip()[:200]}")
    os.replace(gecici, hedef)
    return hedef


def main():
    kurgu = sys.argv[1]
    yalniz_liste = "--liste" in sys.argv
    calisma = os.environ.get("KENZ_CALISMA") or json.load(open(kurgu, encoding="utf-8")).get("calisma") or "."
    dizin = os.path.join(calisma, "footage", "lisansli")
    os.makedirs(dizin, exist_ok=True)
    idler = klipler(kurgu)
    har = lisanslar()
    lisanssiz = [k for k in idler if k not in har]
    eksik = [k for k in idler if k in har and not var_olan(dizin, k)]
    print(f"kurguda {len(idler)} klip; lisanslı {len(idler) - len(lisanssiz)}, lisanssız {lisanssiz or 'yok'}; "
          f"dosyası hazır {len(idler) - len(lisanssiz) - len(eksik)}, indirilecek {len(eksik)}")
    if yalniz_liste or not eksik:
        return
    hak0 = kalan_hak()
    durum_yolu = os.path.join(dizin, "_durum.json")
    durum = json.load(open(durum_yolu, encoding="utf-8")) if os.path.exists(durum_yolu) else {}
    for n, klip in enumerate(eksik):
        bos = os.statvfs(dizin)
        if bos.f_bavail * bos.f_frsize < 3 * 1024 ** 3:      # diskte 3 GB'tan az yer kaldıysa dur
            print(f"durdu ({n}/{len(eksik)} indi): diskte yer azaldı")
            break
        try:
            kod, y = cagri("POST", f"/videos/licenses/{har[klip]['lisans']}/downloads", {})
        except SystemExit as e:                      # saatlik istek sınırı: dur, sonra kaldığı yerden sür
            print(f"durdu ({n}/{len(eksik)} indi): {e}")
            break
        if kod != 200 or not isinstance(y, dict) or not y.get("url"):
            print(f"{klip}: bağlantı alınamadı: HTTP {kod} {y}")
            continue
        try:
            yol = indir(y["url"], os.path.join(dizin, klip))
        except RuntimeError as e:
            print(f"{klip}: {e}")
            continue
        durum[klip] = {"dosya": os.path.basename(yol), "bayt": os.path.getsize(yol), "boyut": har[klip]["boyut"], **olc(yol)}
        json.dump(durum, open(durum_yolu, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{klip}: {durum[klip]}")
        if n == 0 and hak0 is not None:              # ilk indirmeden sonra: hak sayısı değişmemiş olmalı
            hak1 = kalan_hak()
            if hak1 != hak0:
                raise SystemExit(f"DUR: kalan hak {hak0} -> {hak1} değişti; indirme hak harcıyor olabilir, sürdürülmedi.")
            print(f"kalan hak değişmedi ({hak1}): indirme hak harcamıyor")
        time.sleep(0.5)
    print("bitti:", sum(1 for k in idler if var_olan(dizin, k)), "/", len(idler), "dosya hazır")


if __name__ == "__main__":
    main()
