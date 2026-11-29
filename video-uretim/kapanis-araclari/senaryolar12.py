#!/usr/bin/env python3
# Kapanış senaryoları, 12. sürüm: 50 senaryo. Kalınlık kuralı en başta ve en kuvvetli; Kur'an Sözler'in 2/3'ü kalınlığında;
# Risale kabartmaları ana rengin biraz açık, mat tonu; her fotoğrafta kitap seti, sırası, diziliş (dik sıra / yığın), yer ve
# açı farklı; Kur'an sıranın başında ya da yığının en üstünde; kitaplar doğal yerde ama çok düzgün.
# Kullanım: senaryolar12.py plan50.json sahneler50.json cikti.md sayfa.html
import os, sys, json, re
SP = os.path.dirname(os.path.abspath(__file__)) + '/'
from collections import Counter

plan = json.load(open(sys.argv[1]))
sahneler = {s["no"]: s for s in json.load(open(sys.argv[2]))["sahneler"]}
assert sorted(sahneler) == list(range(1, 51)), sorted(sahneler)

SABIT = """Rules that always apply:
- BOOK THICKNESS (the most important rule; check it before anything else): every Risale-i Nur book has exactly, precisely the same spine thickness as the real Risale-i Nur books in the attached reference photo: not roughly, not "about", but exactly the same. Before drawing, measure in the reference photo the ratio between each book's spine thickness and its height, and reproduce exactly that ratio for every book in this image. Do not make any book even slightly thinner or thicker than in the reference photo: these are thick, heavy volumes exactly like the ones in the photo, never slim notebooks, paperbacks or novels. Their height and width are also exactly as in the photo. The Holy Qur'an has the same height and width as the Risale-i Nur books, and its thickness is exactly two thirds of the thickness of the "Sözler" book (one third thinner than "Sözler"). Check the thickness of every single book once more before finishing.
- Reference photos: the attached photos show the real books. On the Risale-i Nur bindings, the ornamental patterns (borders, corner pieces, medallions, spine ornaments) are in the same style as the reference but are not identical to it: draw different motifs of the same kind. Everything about the embossing and the lettering, however, is exactly identical to the reference: the same depth and relief of the embossing, the same letter stroke thickness, the same lettering style, size, placement and spacing of every title and author name, on the covers and on the spines. The Qur'an must look like the Qur'an in the attached photo in design (cover layout, calligraphy, ornaments), but its colors must be exactly the ones given below, whatever colors the photo shows.
- Color of the embossing, exactly as on the books in the reference photo: on the Risale-i Nur books, every embossed pattern (borders, corner pieces, medallions, spine ornaments) is pressed into the leather and colored in a slightly lighter, matte tone of the book's own main leather color (about #DB9474 on the #D68661 leather), so the patterns read clearly but softly against the satin leather. They are never gold, never yellow, never white, and not exactly the same tone as the leather. Only the titles and the author name on the Risale-i Nur books are gold. The Qur'an follows the same principle: its ornaments and patterns are in a slightly lighter, matte tone of its own ocean blue (about #2D5886), and its calligraphy is white. All embossing and embossed lettering look exactly like the real embossing in the reference photo: shallow, subtle and natural, never exaggerated, puffy or deeply carved.
- Spine lettering, exactly as in the reference photo: on a book standing upright, the title and "Said Nursî" run lengthwise along the spine, reading from top to bottom: the first letter is at the top (the "S" of "Sözler" and the "S" of "Said Nursî" are at the top), and the bottoms of the letters face the book's back cover, to the left, toward the head of the row. On books lying flat in a stack with the front cover up, the same spine titles therefore read normally from left to right.
- Turkish letters are typeset correctly and exactly like the lettering in the reference photo: Ş and ş have the same small cedilla attached under the letter as in the reference typeface (not a separate dot, not a comma, not missing), and Ç, Ğ, İ, Ö, Ü and î/â are also correct.
- No publisher name or logo anywhere: never write "RNK" or any other brand on the books.
- All bindings are brand new and pristine: no wear, no scuffs, no scratches, no faded, rubbed or damaged corners or edges, no peeling. The embossing and patterns are crisp, sharp and clearly defined.
- The Holy Qur'an is always at the head of the books: when the books stand upright in a row, it stands upright as the first book at the left end of the row, parallel to them, with its spine facing the same way as theirs; its front cover is its outer left side (the mushaf opens from right to left), and it is visible from the camera's angle. When the books lie in a stack, the Qur'an lies on the very top of the stack, front cover up, its calligraphy clearly visible. It is never on the floor, never on a stand or holder, never under or behind another book, and nothing lies on or in front of it.
- Arrangement: the books are in a natural, real place, but arranged very neatly and carefully: straight, tidy and aligned, the way a careful reader keeps them; never messy, scattered, fanned out, leaning or tipped over. They are never on the floor. They stand or lie directly on wood or stone: no cloth, runner, mat, tray, stand or reading rest under them.
- Space for the source text: keep the top quarter of the frame calm and uncluttered, showing only soft, out-of-focus background (sky, wall, ceiling or the upper part of a window view) with no important object, landmark or bright light source in it, because the source text will be placed there in the video. Landmarks such as the Kaaba sit lower, in the middle of the frame.
- Photograph: an unedited, real photograph, vertical 9:16, taken from exactly the camera angle described in the scene, with real perspective and depth, natural light falloff and natural depth of field. It must be impossible to tell apart from a real camera photo: no CGI, no 3D render, no mockup or catalog look. The books and the place are balanced in the frame.
- Risale-i Nur books: genuine new leather whose color under neutral daylight is #D68661, a soft dusty rose-terracotta with a light caramel-tan undertone; it looks like real, new dyed leather in the scene's own light (natural fine grain, soft satin sheen), never a flat, printed or oversaturated orange.
- The lesson book lies closed in the front, closest to the camera and in sharp focus, slightly turned, as if someone has just put it there to open it next; it has exactly the same thickness and design as the other Risale-i Nur books, and its cover shows the gold title "{ders}" and "Bediüzzaman Said Nursî", clearly readable. There is no open book.
- The Holy Qur'an is bound in genuine new leather of exactly deep ocean blue #144173 (RGB 20,65,115; an elegant ocean blue, not black, navy-black, green or another blue, even if the reference photo shows a different color); its ornaments and patterns are in a slightly lighter, matte tone of the same ocean blue (about #2D5886), and its calligraphy "القرآن الكريم" (elegant thuluth, correctly spelled) is white. Its thickness is exactly two thirds of the thickness of the "Sözler" book.
- No prayer beads (tesbih) anywhere.
- People: no hands and no people near the camera. Only far in the background, small and out of focus, people may appear where the place naturally has them.
- Text: no quote or caption, no logos, no watermark, and no readable text other than the book titles, "Said Nursî" / "Bediüzzaman Said Nursî" and the Qur'an's calligraphy."""

DUZELTME = [
    ("Kalınlık referanstan farklıysa (önce bunu deneyin)",
     "The books are not as thick as in the reference photo. Measure the ratio between spine thickness and height of the real "
     "books in the attached reference photo and make every Risale-i Nur book exactly that thick, not thinner and not thicker; "
     "make the Qur'an exactly two thirds as thick as Sözler; keep everything else exactly the same."),
    ("Kur'an'ın kalınlığı",
     "Give the Qur'an the same height and width as the Risale books and make its thickness exactly two thirds of the Sözler "
     "book's thickness (one third thinner than Sözler); keep everything else exactly the same."),
    ("Kabartma rengi yanlışsa (altın, sarı ya da deriyle aynı ton)",
     "Color all embossed patterns on the Risale-i Nur books in a slightly lighter, matte tone of the leather's own color "
     "(about #DB9474 on the #D68661 leather), exactly as on the books in the reference photo, not gold, yellow or white; only "
     "the titles and the author name stay gold; keep everything else exactly the same."),
    ("Kur'an'ın yeri",
     "Put the Qur'an at the head of the books: as the first book at the left end of the upright row (parallel to them, its "
     "front cover visible), or on the very top of the stack, front cover up; keep everything else exactly the same."),
    ("Kitaplar dağınıksa",
     "Arrange the books very neatly: straight, tidy and aligned, in the same place; keep everything else exactly the same."),
    ("Tasarım referanstan uzaksa",
     "Keep the Risale-i Nur ornamental patterns in the reference style but not identical to it, and make the embossing depth "
     "and the lettering (stroke thickness, style, size, placement, spacing) exactly identical to the reference photo; make the "
     "Qur'an look like the Qur'an in the attached photo; keep everything else exactly the same."),
    ("Sırt yazısı ters ise",
     "Write the spine titles as in the reference photo: on upright books lengthwise from top to bottom, the first letter at the "
     "top, the bottoms of the letters facing left; on books lying in a stack, reading normally from left to right; keep "
     "everything else exactly the same."),
    ("Kabartma abartılıysa",
     "Make the embossing and embossed lettering shallow, subtle and natural like the real embossing in the reference photo, "
     "not exaggerated; keep everything else exactly the same."),
    ("Yazı boyutu/yerleşimi farklıysa",
     "Make the size and placement of the titles and author name on the covers and spines exactly as in the reference photo; "
     "keep everything else exactly the same."),
    ("Kur'an'ın rengi değiştiyse",
     "Make the Qur'an's leather exactly deep ocean blue #144173 (RGB 20,65,115), its ornaments and patterns a slightly lighter "
     "matte tone of the same blue (about #2D5886) chosen the same way as on the reference Qur'an, and its calligraphy white; "
     "keep everything else exactly the same."),
    ("Ş harfi yanlışsa",
     "Fix the letter Ş in the titles: give it the same small cedilla attached under the letter as in the reference typeface, "
     "not a separate dot; check Ç, Ğ, İ, Ö, Ü too; keep everything else exactly the same."),
    ("Üst kısım doluysa",
     "Keep the top quarter of the frame empty and calm, only soft out-of-focus background, for the source text; move any "
     "landmark lower; keep everything else exactly the same."),
    ("RNK yazısı varsa", "Remove any publisher name or logo such as RNK from the books; keep everything else exactly the same."),
    ("Eskime varsa",
     "Make all bindings brand new and pristine, with crisp, sharp embossing and no wear, scuffs or damaged corners; keep "
     "everything else exactly the same."),
    ("Renk doğal değilse",
     "Make the Risale leather look like real new dyed leather in a soft dusty rose-terracotta (#D68661), not flat orange; keep "
     "everything else exactly the same."),
]

DUZEN_TR = {"masa-dik": "masada dik sıra", "masa-yigin": "masada üst üste", "raf-dik": "rafta dik sıra",
            "pencere-dik": "pencere/nişte dik sıra", "uzak-raf-dik": "uzaktaki rafta dik sıra", "raf-yigin": "rafta/nişte üst üste",
            "uzak-yigin": "uzakta üst üste"}

out = ["# Kapanış senaryoları — hazır GPT istemleri, 12. sürüm (1–50)", "",
       "**Kopyalama düğmeli ve \"Kullandım\" işaretli sayfa: https://claude.ai/artifact/3PWa3z22ySW8pxFF1U9frk**", "",
       "**Her denemede referans fotoğrafları (gerçek Risale-i Nur kitapları ve Kur'an) istemle birlikte ChatGPT'ye ekleyin.**",
       "Kalınlık en çok kaçan kural olduğu için istemin en başına, en kuvvetli biçimde yazıldı; GPT yine incelterse önce",
       "aşağıdaki ilk düzeltme cümlesini gönderin.", "",
       "Her senaryonun öndeki (kapalı, kapağı üste bakan) ders kitabı önceden atanmıştır; videonun dersinin yapıldığı kitapla",
       "aynı olan bir senaryo seçin (aşağıdaki dizin). Dağılım: Sözler 13, Lem'alar 8, Mektubat 7, Mesnevî-i Nuriye 6, Şualar 3,",
       "İşârâtü'l-İ'caz 3, Tarihçe-i Hayat 2, Barla Lâhikası 2, Kastamonu Lâhikası 2, Asâ-yı Mûsâ 2, Emirdağ Lâhikası 1, İman ve",
       "Küfür Muvazeneleri 1.", "",
       "Her senaryoda değişenler: mekân ve ışık; kitapların durduğu yer (masa, sehpa, raf, pencere pervazı, duvar nişi,",
       "uzaktaki raf ya da sandık); diziliş (dik sıra ya da üst üste yığın); dizilen kitapların hangileri olduğu, sayısı ve",
       "sırası; kamera açısı, yüksekliği ve objektif. Kur'an her zaman sıranın başında (sol uçta) ya da yığının en üstünde;",
       "Sözler (ders kitabı değilse) her fotoğrafta sırada ya da yığında bir yerdedir, çünkü Kur'an'ın kalınlığı ona göredir",
       "(Sözler'in üçte ikisi).", "",
       "Kalıcı kurallar her isteme gömülü: kitap kalınlıkları referans fotoğraftakilerle tıpatıp aynı; Risale desenleri RNK",
       "desenleriyle aynı türden ama tıpatıp aynı değil; kabartma ve yazılar tıpatıp aynı; Risale kabartmaları cildin ana",
       "renginin biraz açık, mat tonunda (~#DB9474), yalnız başlıklar ve yazar adı altın; Kur'an cildi #144173, desenleri",
       "~#2D5886, hattı beyaz; sırt yazısı referanstaki gibi; Ş'nin çengeli doğru; RNK yazısı yok; kitaplar doğal bir yerde",
       "ama çok düzgün; altlarında bez yok, yerde değil; üst dörtte bir kaynak yazısı için boş; ciltler yepyeni; tesbih yok.", "",
       "Düzeltme gerekirse aynı sohbette tek tek isteyin:"]
for ad, cumle in DUZELTME:
    out.append(f'- {ad}: "{cumle}"')
out += ["", "## Dizin: öndeki ders kitabına göre senaryolar", ""]
SIRA = ["Sözler", "Lem'alar", "Mektubat", "Mesnevî-i Nuriye", "Şualar", "İşârâtü'l-İ'caz", "Tarihçe-i Hayat", "Barla Lâhikası",
        "Kastamonu Lâhikası", "Asâ-yı Mûsâ", "Emirdağ Lâhikası", "İman ve Küfür Muvazeneleri"]
for t in SIRA:
    nolar = [f"{p['no']} ({DUZEN_TR[p['duzen']]})" for p in plan if p["ders"] == t]
    out.append(f"- **{t}**: {', '.join(nolar)}")
out.append("")

def norm(s):
    return re.sub(r"[\s’]", lambda m: "'" if m.group() == "’" else " ", s)

kayitlar = []
for p in plan:
    s = sahneler[p["no"]]
    sahne = s["sahne"].strip()
    if sahne.lower().startswith("scene:"):
        sahne = sahne[6:].strip()
    # her başlık sahnede verilen sırayla geçmeli
    konum = -1
    for b in p["basliklar"]:
        k = norm(sahne).find(f'"{b}"', konum + 1)
        assert k > konum, (p["no"], b, sahne)
        konum = k
    assert f'"{p["ders"]}"' in sahne, (p["no"], p["ders"])
    sabit = SABIT.replace("{ders}", p["ders"])
    ad = f"{p['no']} {p['ders']}"
    out += [f"## {p['no']}. Önde, kapağı üstte: {p['ders']}", "",
            f"- [ ] Kullandım · {s['baslik']} · {DUZEN_TR[p['duzen']]} · sohbet adı: {ad}", "", "```",
            f'Chat title: "{ad}". Please name this conversation exactly "{ad}"; this is only the name of the conversation, never write it in the image.',
            "", "Scene: " + sahne, "", sabit, "```", ""]
    kayitlar.append({"no": p["no"], "ders": p["ders"], "duzen": DUZEN_TR[p["duzen"]], "baslik": s["baslik"], "sahne": sahne})
open(sys.argv[3], "w").write("\n".join(out))
veri = {"sabit": SABIT, "kitaplar": SIRA, "duzeltmeler": [{"ad": a, "cumle": c} for a, c in DUZELTME], "senaryolar": kayitlar}
js = json.dumps(veri, ensure_ascii=False).replace("<", "\\u003c")
sablon = open(SP + "sablon.html").read()
assert sablon.count("__VERI__") == 1
open(sys.argv[4], "w").write(sablon.replace("__VERI__", js))
print("50 senaryo yazıldı;", Counter(p["ders"] for p in plan))
