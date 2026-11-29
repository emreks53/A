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

# Açının sonucunda görüntünün nasıl görüneceği (GPT açı derecesini uygulamayıp önden çekti)
SONUC = [
    ("almost along the row", "The row is not photographed head-on: it recedes diagonally from the near left into the depth of the "
     "frame, as seen from the left end of the shelf; the Qur'an at the near end is the largest book, and each "
     "following spine is seen at an angle and is a little narrower and smaller than the one before it, the titles still readable."),
    ("classic three-quarter angle", "The row runs diagonally across the frame and recedes to the right; it is not a flat, head-on "
     "lineup of spines."),
    ("shallow angle of about 20 degrees", "The row recedes gently to the right; it is not a flat, head-on lineup of spines."),
    ("looking down about 30 degrees", "The row is seen from above at an angle, the tops of the books visible, receding to the right."),
    ("looking down about 45 degrees", "The row is seen from well above at an angle, the tops of the books visible, receding to the right."),
    ("from a low angle at the front-left", "The books rise slightly above the camera, and the row recedes to the right; it is not "
     "a flat, head-on lineup."),
    ("across the room", "The books are seen at an angle from the left, receding to the right, smaller and farther away, while the "
     "lesson book is large and sharp in the foreground."),
    ("eye level behind the near table", "The books are seen at an angle from the left, receding to the right in the middle "
     "distance, while the lesson book is large and sharp in the foreground."),
    ("from low over the near surface", "The lesson book is large and sharp in the foreground; behind it the books are seen at an "
     "angle from the left, receding to the right."),
    ("the top of the stack", "The top of the stack, with the Qur'an lying front cover up on it, is clearly seen from above."),
    ("stack", "The top of the stack, with the Qur'an lying front cover up on it, is clearly seen from above."),
    ("looking down about 60 degrees", "The top of the stack, with the Qur'an lying front cover up on it, is clearly seen from above."),
    ("looking down about 35 degrees", "The top of the stack, with the Qur'an lying front cover up on it, is clearly seen from above."),
]

for s in d["sahneler"]:
    p = plan[s["no"]]
    t = s["sahne"].strip()
    t = t.replace("Holy Qur'an", "Qur'an")
    t = t.replace("thin-waisted", "tulip-shaped")
    if s["no"] == 3:  # GPT kitapları pencere pervazına dizdi; rafın yeri belirsizdi
        eski = "on a low wooden wall shelf right beside the cumba, just behind the end of its wide ledge"
        assert eski in t
        t = t.replace(eski, "on a separate low wooden wall shelf fixed to the side wall at the left of the cumba, its top level "
                      "with the cumba's ledge; the shelf runs from the near left of the frame toward the window, so the row leads "
                      "the eye to the window and does not block the view")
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
    yeni = yeni.replace("at a shallow angle of about 20 degrees, nearly facing the spines", "at about 35 degrees to the left of the spines")
    sonuc = next((v for k, v in SONUC if k in kam), None)
    assert sonuc, (s["no"], kam)
    geri = (t[:m.start()] + t[m.end():]).strip()
    geri = re.sub(r"\s{2,}", " ", geri)
    # kitap sayısı ve listesi kesin
    son = p["basliklar"][-1]
    liste = re.search(r'"' + re.escape(son) + r'"', geri)
    assert liste, (s["no"], son)
    ek = (f' (exactly these {p["n"]}, each title once; nothing stands after "{son}")' if p["tur"] == "upright row"
          else f' (exactly these {p["n"]}, each title once; nothing lies below "{son}")')
    geri = geri[:liste.end()] + ek + geri[liste.end():]
    s["sahne"] = yeni + " " + sonuc + " " + geri
    assert "front cover faces the lens" not in s["sahne"] and "facing the lens" not in s["sahne"], s["no"]
json.dump(d, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
print("dönüştürüldü:", len(d["sahneler"]))
