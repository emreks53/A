#!/usr/bin/env python3
# 13. sürüm sahne dönüşümü (GPT denemesindeki hatalar üzerine):
# - Kamera cümlesi sahnenin başına alınır (GPT açıyı uyguladı değil, önden çekti).
# - Dik sırada "Kur'an'ın ön kapağı objektife bakar" türü ifadeler, Kur'an'ı kameraya döndürttüğü için,
#   "Kur'an diğerlerine tam paralel kalır, ön kapağı yalnız perspektifte, yandan görünür" ile değiştirilir.
# - "Holy Qur'an" yerine "Qur'an" (GPT "Holy Qur'an"ı sırta yazdı).
# Kullanım: sahne13.py plan50.json sahneler50.json sahneler50-v13.json
import json, re, sys

plan = {p["no"]: p for p in json.load(open(sys.argv[1]))}
d = json.load(open(sys.argv[2]))

KAMERA = re.compile(r"Camera\b.*?\.(?=\s+[A-Z]|\s*$)", re.S)
ON_KAPAK = re.compile(r",?\s*(?:and\s+)?(?:so (?:that )?)?(?:with )?the Qur'an's front cover[^,;.]*", re.I)
PARALEL = (", so that, in perspective, the Qur'an's front cover (its outer left side) is seen at an angle while the Qur'an "
           "itself stays exactly parallel to the other books, not turned toward the camera")

for s in d["sahneler"]:
    p = plan[s["no"]]
    t = s["sahne"].strip()
    t = t.replace("Holy Qur'an", "Qur'an")
    # insan çizdirmesin diye
    t = t.replace("a standing person's height", "standing eye height").replace("a seated person's eye level", "seated eye level")
    t = t.replace("as a person standing beside the table would see it", "as seen from standing height beside the table")
    m = KAMERA.search(t)
    assert m, (s["no"], t)
    kam = m.group(0)
    if p["tur"] == "upright row":
        yeni = ON_KAPAK.sub("", kam)
        yeni = re.sub(r";\s*(\d+mm)", PARALEL + r"; \1", yeni, count=1) if re.search(r";\s*\d+mm", yeni) else yeni.rstrip(".") + PARALEL + "."
    else:
        yeni = kam
    yeni = re.sub(r"^Camera\b", "Viewpoint, to be followed exactly: camera", yeni)
    geri = (t[:m.start()] + t[m.end():]).strip()
    geri = re.sub(r"\s{2,}", " ", geri)
    s["sahne"] = yeni + " " + geri
    assert "front cover faces the lens" not in s["sahne"] and "facing the lens" not in s["sahne"], s["no"]
json.dump(d, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
print("dönüştürüldü:", len(d["sahneler"]))
