#!/usr/bin/env python3
# 12. sürüm planı: 50 senaryonun her birine ders kitabı, diziliş (dik sıra / yatay yığın), yer (masa, raf, pencere/niş,
# uzaktaki raf), kamera açısı ve sırayla kitap adları atanır. Kullanım: plan12.py yeni30.json plan50.json
import os, sys, json, random
from collections import Counter

SP = os.path.dirname(os.path.abspath(__file__)) + '/'
ns = {}
exec(open(SP + 'senaryolar10.py').read().split('def sahne(')[0], ns)
ESKI = [dict(zip(('baslik', 'mekan', 'yuzey', 'n', 'yan', 'isik'), s)) for s in ns['SENARYOLAR']]
YENI = json.load(open(sys.argv[1]))['senaryolar']
assert len(ESKI) == 20 and len(YENI) == 30, (len(ESKI), len(YENI))
HEPSI = ESKI + YENI

DAGILIM = [("Sözler", 13), ("Lem'alar", 8), ("Mektubat", 7), ("Mesnevî-i Nuriye", 6), ("Şualar", 3), ("İşârâtü'l-İ'caz", 3),
           ("Tarihçe-i Hayat", 2), ("Barla Lâhikası", 2), ("Kastamonu Lâhikası", 2), ("Asâ-yı Mûsâ", 2), ("Emirdağ Lâhikası", 1),
           ("İman ve Küfür Muvazeneleri", 1)]


def esit_dagit(dagilim, toplam):
    """Her öğenin k. kopyası (k+0.5)·toplam/c konumuna; sonra art arda aynı öğe kalmayacak biçimde takas."""
    yer = sorted(((k + 0.5) * toplam / c, i, t) for i, (t, c) in enumerate(dagilim) for k in range(c))
    d = [t for _, _, t in yer]
    for _ in range(500):
        degisti = False
        for i in range(1, toplam):
            if d[i] == d[i - 1]:
                for j in list(range(i + 1, toplam)) + list(range(0, i - 1)):
                    if d[j] != d[i] and d[j] != d[i - 1] and (j + 1 >= toplam or d[j + 1] != d[i]) and (j == 0 or d[j - 1] != d[i]):
                        d[i], d[j] = d[j], d[i]
                        degisti = True
                        break
        if not degisti:
            break
    assert all(d[i] != d[i - 1] for i in range(1, toplam)), d
    assert Counter(d) == Counter(dict(dagilim))
    return d


DERS = esit_dagit(DAGILIM, 50)

# Diziliş + yer: (anahtar, sayı)
DUZEN = [("masa-dik", 10), ("masa-yigin", 9), ("raf-dik", 8), ("pencere-dik", 6), ("uzak-raf-dik", 6), ("raf-yigin", 6),
         ("uzak-yigin", 5)]
assert sum(c for _, c in DUZEN) == 50
DZ = esit_dagit(DUZEN, 50)

DUZEN_TANIM = {
    "masa-dik": ("upright row", "standing upright in one neat row directly on a table, desk or low wooden table near the camera "
                 "(held straight by the wall, a plain wooden bookend or simply standing firmly on their own)"),
    "masa-yigin": ("horizontal stack", "lying flat in one neat, straight horizontal stack directly on a table, desk or low wooden "
                   "table near the camera, spines toward the camera, edges aligned"),
    "raf-dik": ("upright row", "standing upright in one neat row on a wooden wall shelf or on one shelf of a bookcase close to "
                "the camera, beside or just behind the surface where the lesson book lies"),
    "pencere-dik": ("upright row", "standing upright in one neat row on a deep windowsill, a wide wooden ledge or in an arched "
                    "stone wall niche close to the camera"),
    "uzak-raf-dik": ("upright row", "standing upright in one neat row on one shelf of a wooden bookcase in the middle distance or "
                     "across the room, softly out of focus but still clearly recognizable; the lesson book lies sharp in the "
                     "foreground on the near surface"),
    "raf-yigin": ("horizontal stack", "lying flat in one neat, straight horizontal stack on a wooden wall shelf, a bookcase shelf, "
                  "a windowsill or in a wall niche close to the camera, spines toward the camera, edges aligned"),
    "uzak-yigin": ("horizontal stack", "lying flat in one neat, straight horizontal stack on a side table, a chest or a shelf in "
                   "the middle distance, softly out of focus but still clearly recognizable; the lesson book lies sharp in the "
                   "foreground on the near surface"),
}

# Kamera açıları. Dik sırada Kur'an sol uçta, ön kapağı sol yanında: kamera soldan bakar (ön kapak görünür).
# Yığında Kur'an en üstte, ön kapağı yukarı bakar: kamera yığının üst yüzünü görecek yükseklikten bakar.
ACI_DIK = [
    "from the front-left at a classic three-quarter angle, at the height of the books",
    "from the left, almost along the row (about 60 degrees to the side), so the spines recede into the depth of the frame",
    "from the front-left and slightly above, looking down about 30 degrees",
    "from a low angle at the front-left, the lens just above the surface, the books rising slightly above the camera",
    "from the front-left at a shallow angle of about 20 degrees, nearly facing the spines, at eye level",
    "from the front-left and well above, looking down about 45 degrees, as a person standing beside the table would see it",
]
ACI_UZAK = [
    "wide, from a standing person's height across the room, from the front-left, the lesson book large in the foreground",
    "from a seated person's eye level behind the near table, from the front-left, the books in the middle distance",
    "from low over the near surface at the front-left, the lesson book close and sharp, the books further back",
]
ACI_YIGIN = [
    "from the front and slightly above, looking down about 35 degrees, the top cover of the stack clearly visible",
    "from the front-right at a three-quarter angle, slightly above the top of the stack",
    "from high above at the front, looking down about 60 degrees",
    "from the front-left at a three-quarter angle, slightly above the top of the stack",
    "from the right side at about 50 degrees, a little above the stack, the spines receding",
]
OBJEKTIF = ["24mm", "28mm", "35mm", "40mm", "50mm", "85mm"]

KULLIYAT = ["Sözler", "Mektubat", "Lem'alar", "Şualar", "Mesnevî-i Nuriye", "İşârâtü'l-İ'caz", "Tarihçe-i Hayat",
            "Barla Lâhikası", "Kastamonu Lâhikası", "Emirdağ Lâhikası", "Asâ-yı Mûsâ", "İman ve Küfür Muvazeneleri",
            "Muhâkemat", "Sikke-i Tasdik-i Gaybî"]

rnd = random.Random(1212)
plan = []
sayac = Counter()
kullanilan = set()
for i, (s, ders, dz) in enumerate(zip(HEPSI, DERS, DZ)):
    tur, yer = DUZEN_TANIM[dz]
    if dz.endswith("yigin"):
        n = rnd.randint(3, 7) if dz != "uzak-yigin" else rnd.randint(5, 9)
        aci = ACI_YIGIN[sayac["y"] % len(ACI_YIGIN)]; sayac["y"] += 1
    elif dz.startswith("uzak"):
        n = rnd.randint(9, 13)
        aci = ACI_UZAK[sayac["u"] % len(ACI_UZAK)]; sayac["u"] += 1
    else:
        n = rnd.randint(3, 9) if dz != "raf-dik" else rnd.randint(6, 13)
        aci = ACI_DIK[sayac["d"] % len(ACI_DIK)]; sayac["d"] += 1
    objektif = OBJEKTIF[(i * 5) % len(OBJEKTIF)]
    # Kitap seçimi ve sırası: her fotoğrafta farklı; Sözler (ders kitabı değilse) her sırada/yığında bir yerde bulunur
    # (Kur'an'ın kalınlığı ona göredir), ama yeri rastgele.
    while True:
        havuz = [k for k in KULLIYAT if k != ders]
        if ders == "Sözler":
            secim = rnd.sample(havuz, n)
        else:
            digerleri = [k for k in havuz if k != "Sözler"]
            secim = rnd.sample(digerleri, n - 1) + ["Sözler"]
            rnd.shuffle(secim)
        anahtar = (tuple(secim), dz)
        if anahtar not in kullanilan and (i == 0 or secim[:2] != plan[-1]["basliklar"][:2]):
            kullanilan.add(anahtar)
            break
    plan.append(dict(no=i + 1, ders=ders, duzen=dz, tur=tur, yer=yer, aci=aci, objektif=objektif, n=n, basliklar=secim,
                     baslik=s["baslik"], mekan=s["mekan"], yuzey=s["yuzey"], yan=s["yan"], isik=s["isik"]))

# Ardışık iki senaryoda aynı açı ya da aynı ilk kitap olmasın
for a, b in zip(plan, plan[1:]):
    assert a["aci"] != b["aci"], (a["no"], b["no"])
json.dump(plan, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(Counter(p["duzen"] for p in plan))
print(Counter(p["ders"] for p in plan))
print(Counter(p["basliklar"].index("Sözler") if "Sözler" in p["basliklar"] else -1 for p in plan))
for p in plan[:8]:
    print(p["no"], p["ders"], p["duzen"], p["n"], p["basliklar"][:4], p["aci"][:40])
