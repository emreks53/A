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
PARALEL = (", so that the Qur'an's front cover (its outer left side) is seen as a foreshortened panel while the Qur'an stands "
           "exactly parallel to the other books")
KUTU = ("In the picture the row runs diagonally, receding toward the right; the corner nearest to the camera is the "
        "Qur'an's spine edge: its front cover runs away to the left of that corner and the line of spines runs away to the right, "
        "like two sides of a closed box seen from its corner. Farther books look smaller only because of perspective; all books are "
        "physically the same size.")

# Açının sonucunda görüntünün nasıl görüneceği (GPT açı derecesini uygulamayıp önden çekti)
SONUC = [
    ("almost along the row", KUTU),
    ("classic three-quarter angle", KUTU),
    ("shallow angle of about 20 degrees", KUTU),
    ("looking down about 30 degrees", KUTU + " The tops of the books are visible."),
    ("looking down about 45 degrees", KUTU + " The tops of the books are visible."),
    ("from a low angle at the front-left", KUTU + " The books rise slightly above the camera."),
    ("across the room", KUTU + " The books are smaller and farther away, while the lesson book is large and sharp in the foreground."),
    ("eye level behind the near table", KUTU + " The books are in the middle distance, while the lesson book is large and sharp in the foreground."),
    ("from low over the near surface", KUTU + " The lesson book is large and sharp in the foreground, the books further back."),
    ("the top of the stack", "The top of the stack, with the Qur'an lying front cover up on it, is clearly seen from above."),
    ("stack", "The top of the stack, with the Qur'an lying front cover up on it, is clearly seen from above."),
    ("looking down about 60 degrees", "The top of the stack, with the Qur'an lying front cover up on it, is clearly seen from above."),
    ("looking down about 35 degrees", "The top of the stack, with the Qur'an lying front cover up on it, is clearly seen from above."),
]

for s in d["sahneler"]:
    p = plan[s["no"]]
    t = s["sahne"].strip()
    t = t.replace("Holy Qur'an", "Qur'an")
    t = re.sub(r"(thin-waisted|tulip-shaped) (Turkish )?tea glass", "small Turkish tea glass", t)
    t = re.sub(r"\s*Balanced composition\.", "", t)
    t = re.sub(r"[;,]\s*(quiet, |clean, )?balanced composition\.", ".", t)
    t = re.sub(r"\s+balanced composition\.", ".", t)
    if s["no"] == 3:  # GPT kitapları pencere pervazına dizdi; rafın yeri belirsizdi
        eski = "on a low wooden wall shelf right beside the cumba, just behind the end of its wide ledge"
        assert eski in t
        t = t.replace(eski, "along the back edge of a deep, low wooden wall shelf on the left side wall of the cumba, joined to "
                      "the cumba's ledge as one continuous wooden surface; the shelf runs from the near left toward the window, so "
                      "the row leads the eye to the window and leaves the view free")
        eski2 = "lies slightly turned on the bare ledge"
        assert eski2 in t
        t = t.replace(eski2, "lies slightly turned on the bare front part of the same shelf, in front of the middle of the row")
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
    yeni = re.sub(r"from the left, almost along the row \(about 60 degrees to the side\), so the spines recede [^,;]*",
                  "from the front-left, about 45 degrees away from looking straight at the spines, a little above the tops of the books", yeni)
    if not p["duzen"].startswith("uzak"):
        yeni, k = re.subn(r"(\d+mm) lens at f/\d+(?:\.\d+)?", r"\1 lens at f/8 (the lesson book and every spine sharp, only the view beyond softly out of focus)", yeni)
        if not k:
            yeni = yeni.rstrip(".") + "; f/8, the lesson book and every spine sharp, only the view beyond softly out of focus."
        yeni = re.sub(r"(f/8 \(the lesson book and every spine sharp, only the view beyond softly out of focus\))[^.;]*", r"\1", yeni)
    sonuc = next((v for k, v in SONUC if k in kam), None)
    assert sonuc, (s["no"], kam)
    geri = (t[:m.start()] + t[m.end():]).strip()
    geri = re.sub(r"\s{2,}", " ", geri)
    # kitap sayısı ve listesi kesin
    son = p["basliklar"][-1]
    liste = re.search(r'"' + re.escape(son) + r'"', geri)
    assert liste, (s["no"], son)
    ek = (f'. Exactly {p["n"] + 1} books stand in the row: the blue Qur\'an and {p["n"]} rose Risale-i Nur books, each title once; '
          f'the last one is "{son}", and the shelf or surface continues as bare wood after it' if p["tur"] == "upright row"
          else f'. The stack has exactly {p["n"] + 1} books: the blue Qur\'an on top and {p["n"]} rose Risale-i Nur books below it, each '
          f'title once; the bottom one is "{son}"')
    geri = geri[:liste.end()] + ek + geri[liste.end():]
    s["sahne"] = yeni + " " + sonuc + " " + geri
    assert "front cover faces the lens" not in s["sahne"] and "facing the lens" not in s["sahne"], s["no"]
json.dump(d, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
print("dönüştürüldü:", len(d["sahneler"]))
