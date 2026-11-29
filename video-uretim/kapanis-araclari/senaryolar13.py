#!/usr/bin/env python3
# Kapanış senaryoları, 13. sürüm (GPT denemesindeki 16 sapmaya göre kurallar sıkılaştırıldı; ilk 8 kural en çok kaçanlar). 12. sürüm notu: 50 senaryo. Kalınlık kuralı en başta ve en kuvvetli; Kur'an Sözler'in 2/3'ü kalınlığında;
# Risale kabartmaları ana rengin biraz açık, mat tonu; her fotoğrafta kitap seti, sırası, diziliş (dik sıra / yığın), yer ve
# açı farklı; Kur'an sıranın başında ya da yığının en üstünde; kitaplar doğal yerde ama çok düzgün.
# Kullanım: senaryolar13.py plan50.json sahneler50-v13.json cikti.md sayfa.html
import os, sys, json, re
SP = os.path.dirname(os.path.abspath(__file__)) + '/'
from collections import Counter

plan = json.load(open(sys.argv[1]))
sahneler = {s["no"]: s for s in json.load(open(sys.argv[2]))["sahneler"]}
assert sorted(sahneler) == list(range(1, 51)), sorted(sahneler)

SABIT = """Create a completely new image from scratch. Rules: follow all of them; rules 1 to 8 cover exactly what earlier images got wrong.
1. Books: the picture contains exactly the books named in the scene and nothing else: the Qur'an, exactly the listed Risale-i Nur books (each title exactly once, in the listed order; no repeated, extra, blank or filler book) and the closed lesson book "{ders}" in front.
2. Spelling: every title is written character for character exactly as in the scene, in standard Turkish Latin letters: "İ" always keeps its dot; "Ş" and "ş" have the small cedilla attached under the letter, as in the reference typeface; every e is an ordinary Latin e; circumflexes (î, â, û) appear only where the scene writes them. The lesson book's cover reads exactly "{ders}" and, below it, "Bediüzzaman Said Nursî", with no other marks on any letter.
3. The Qur'an: its only lettering is the white Arabic calligraphy القرآن الكريم, once, on its front cover, shaped like the calligraphy on the reference Qur'an, with exactly those letters correctly joined and no vowel marks or other signs. It carries no Latin letters, no author name and no gold. Its spine shows only blue ornament panels, like the spine of the reference Qur'an; it does not repeat the bands or the lettering of the Risale spines. "Said Nursî" appears only on Risale-i Nur books.
{DIK|4. The Qur'an stands upright as the first book at the left end of the row, exactly parallel to the Risale-i Nur books and touching the first one: its spine faces the same way as their spines, in the same straight line, its base on the same line. Its front cover (its outer left side, because the mushaf opens from right to left) is seen thanks to the camera position alone, as a foreshortened panel, like the side of a book at the end of a shelf; a narrow, foreshortened view of the cover is enough. The whole Qur'an is inside the frame, with some space to its left, and the wood in front of it stays empty.}{YIGIN|4. The Qur'an lies on the very top of the stack, front cover up, its calligraphy clearly visible, square with the books below it. The whole Qur'an is inside the frame and nothing lies on it.}
5. Camera: exactly the viewpoint given at the start of the scene.
6. Thickness: all Risale-i Nur books, the lesson book included, are physically the same thickness within a few percent, exactly as thick as the real books in the attached reference photo, with exactly the same ratio of spine thickness to height as in that photo: thick, heavy volumes. "Sözler" is exactly as thick as the other volumes. Books farther from the camera only look narrower because of perspective; none is physically thinner. The lesson book's cream page block, seen along its edge, is as thick as a Risale spine is wide. The Qur'an has the same height and width as the Risale-i Nur books, and its thickness is exactly two thirds of the thickness of the "Sözler" book: a full-size, substantial mushaf.
7. Ornaments on the Risale-i Nur bindings (covers and spines): tone-on-tone patterns lying flush with the leather surface, one shade lighter and matte (about #DE9E81 on the #D68661 leather), seen as a lighter color, exactly as on the books in the reference photo; the title area is flat leather in the same plane as the rest of the cover. The ornaments are leather-colored, never gold; only the titles and "Said Nursî" / "Bediüzzaman Said Nursî" are gold.
8. Lettering on the Risale-i Nur books: one single typeface for all their gold lettering, the one on the reference books. On every Risale-i Nur spine the title has one and the same letter height, and "Said Nursî" has one and the same letter height, at the same positions as on the reference; a long title is set in two parallel lines at that same letter height, never in smaller or condensed letters; in the picture farther titles look smaller only because of perspective. {DIK|On the upright spines the text runs lengthwise from top to bottom: the first letter at the top (the "S" of "Said Nursî" at the top), the bottoms of the letters facing left, toward the head of the row. }{YIGIN|On the books lying in the stack, front cover up, the spine text reads normally from left to right. }The lesson book, lying cover up, also carries its gold title and "Said Nursî" on its spine, reading from left to right.
9. Reference photos: the ornamental patterns of the Risale-i Nur bindings (borders, corner pieces, medallions, spine ornaments) are of the same kind as on the reference but not identical to it; all lettering (stroke thickness, style, size, placement, spacing) is exactly identical to the reference. The Qur'an looks like the Qur'an in the reference photo in design (cover layout, calligraphy, ornaments), with the colors given below.
10. Colors: the Risale-i Nur books are clean, new, genuine leather of #D68661, a light, soft salmon-rose like pale clay with a rosy tint, with fine natural grain and a soft satin sheen; it keeps this light salmon-rose color in the scene's light. The Qur'an is clean, new, genuine leather of #144173 (RGB 20,65,115), a rich ocean blue, darker than royal blue and bluer and lighter than navy, whatever color the reference photo shows; its ornaments are a flat, matte tone-on-tone blue, only a little lighter (about #2D5886), low in contrast; its calligraphy is flat matte white.
11. The lesson book lies closed in front, nearer to the camera than the other books and in sharp focus, slightly turned, ready to be opened next. In the picture it lies in front of the middle or right part of the books and does not overlap the Qur'an; its companion objects stand to its right. There is no open book.
12. All bindings are brand new and pristine, with crisp patterns, and carry no publisher name or logo.
13. Arrangement: a natural, real place; the books are arranged very neatly, straight, tidy and aligned, standing or lying directly on bare wood or stone, never on the floor, with nothing under them.
14. Space for the source text: the top quarter of the frame shows only calm, soft, out-of-focus background: sky, a plain wall, a ceiling or the upper glass of a window. Landmarks, minarets, window posts and lamps stay below the top quarter.
15. Photograph: a real, unedited photograph, vertical 9:16, impossible to tell apart from a real camera photo, with real perspective and natural depth of field. Besides the main light of the scene, soft natural daylight from the room lights the books gently from the camera side, so the leather and the Qur'an show their true colors; natural shading and soft shadows; the cream page edges are visible at the heads of the standing books; only the shine of the gold and of the leather varies slightly with the light, never the typeface, size or position of the lettering; faint natural sensor noise.
16. No prayer beads. No hands and no people near the camera; only far away, tiny and out of focus, people may appear where the place naturally has them. No caption, quote, logo or watermark, and no readable text other than the titles and "Said Nursî" on the spines, the lesson book's title with "Bediüzzaman Said Nursî", and the Qur'an's Arabic calligraphy."""

DUZELTME = [
    ("Kur'an'da Latin yazı, \"Holy Qur'an\" ya da \"Said Nursî\" varsa",
     "Remove every Latin letter from the Qur'an: no \"Holy Qur'an\", no \"Said Nursî\", no author name and no gold on it; its spine "
     "looks like the spine of the Qur'an in the reference photo, with blue ornaments and at most a small white Arabic \"القرآن الكريم\"; "
     "keep everything else exactly the same."),
    ("Kur'an kameraya döndürülmüşse",
     "Turn the Qur'an back so that it stands exactly parallel to the Risale-i Nur books, its spine in the same straight line as theirs; "
     "show its front cover only by moving the camera further to the left, never by turning the book; keep everything else exactly the same."),
    ("Fazla ya da tekrar eden kitap varsa",
     "Remove every repeated or extra book: each title listed in my prompt appears exactly once and no other book stands in the row "
     "or lies in the stack; keep everything else exactly the same."),
    ("Önden (düz karşıdan) çekilmişse",
     "Retake the photo from the viewpoint given in my prompt: the camera stands at the front-left, about 45 degrees away from looking "
     "straight at the spines; the row runs diagonally, receding toward the right, and the Qur'an's spine edge is the corner nearest "
     "to the camera, with its cover running away to the left and the spines to the right, like two sides of a closed box seen from "
     "its corner; keep everything else exactly the same."),
    ("Kalınlık referanstan farklıysa",
     "The books are not as thick as in the reference photo. Make every Risale-i Nur book, the lesson book included, exactly as thick as "
     "the real books in the attached reference photo (the same ratio of spine thickness to height), the titles differing only "
     "slightly; make the Qur'an exactly two thirds as thick as Sözler; keep everything else exactly the same."),
    ("Harf hatası varsa (İ'nin noktası, ə, fazladan şapka ya da işaret)",
     "Fix the spelling: copy every title exactly as written in my prompt, character for character; İ keeps its dot, Ş has its "
     "attached cedilla, no ə, no added circumflex and no stray marks on any letter; keep everything else exactly the same."),
    ("Başlık boyları sırttan sırta farklıysa",
     "Set all gold lettering in one typeface, with the same title size and the same \"Said Nursî\" size at the same height on every "
     "spine, as on the reference; keep everything else exactly the same."),
    ("Kabartma rengi yanlışsa (deriyle aynı ton, gölgeli ya da altın)",
     "Make all ornaments on the Risale-i Nur bindings flat, very shallow patterns in a slightly lighter, matte tone of the leather "
     "(about #DE9E81 on #D68661), readable by their lighter color, not by shadows, exactly as on the reference books; only the titles "
     "and the author name stay gold; keep everything else exactly the same."),
    ("Ders kitabı Kur'an'ın önündeyse",
     "Move the lesson book to the right so that it is not in front of the Qur'an at all; keep everything else exactly the same."),
    ("Yapay (render) görünüyorsa",
     "Make it look like a real, unedited documentary photograph: light only from the scene's own light sources, natural shading and "
     "soft shadows, page edges visible, slight natural variation from book to book, faint sensor noise; keep everything else exactly "
     "the same."),
    ("Risale rengi turuncu-kahveye kaydıysa",
     "Make the Risale-i Nur leather a pale, dusty pinkish terracotta (#D68661) like faded rose clay, real new dyed leather, never "
     "orange-brown, cognac or copper; keep everything else exactly the same."),
    ("Kur'an'ın rengi değiştiyse",
     "Make the Qur'an's leather exactly #144173 (RGB 20,65,115), a saturated medium ocean blue, not navy; its patterns a soft matte "
     "blue only a little lighter (about #2D5886), low in contrast; its calligraphy flat matte white; keep everything else exactly the same."),
    ("Sırt yazısı ters ise",
     "Write the spine titles as in the reference photo: on upright books lengthwise from top to bottom, the first letter at the "
     "top, the bottoms of the letters facing left; on books lying in a stack, reading normally from left to right; keep "
     "everything else exactly the same."),
    ("Kabartma abartılıysa",
     "Make the embossing and embossed lettering shallow, subtle and natural like the real embossing in the reference photo, "
     "not exaggerated; keep everything else exactly the same."),
    ("Üst kısım doluysa",
     "Keep the top quarter of the frame empty and calm, only soft out-of-focus background, for the source text; move any "
     "landmark lower; keep everything else exactly the same."),
    ("Eskime varsa",
     "Make all bindings brand new and pristine, with crisp, sharp embossing and no wear, scuffs or damaged corners; keep "
     "everything else exactly the same."),
    ("RNK yazısı varsa", "Remove any publisher name or logo such as RNK from the books; keep everything else exactly the same."),
]

def sabit_yap(p):
    """Sabit kurallar; dik sıra/yığın bölümlerinden yalnız bu sahneye uyanı kalır, {ders} yerleşir."""
    dik = p["tur"] == "upright row"
    t = re.sub(r"\{DIK\|(.*?)\}", lambda m: m.group(1) if dik else "", SABIT, flags=re.S)
    t = re.sub(r"\{YIGIN\|(.*?)\}", lambda m: "" if dik else m.group(1), t, flags=re.S)
    assert "{DIK" not in t and "{YIGIN" not in t
    return t.replace("{ders}", p["ders"])


DUZEN_TR = {"masa-dik": "masada dik sıra", "masa-yigin": "masada üst üste", "raf-dik": "rafta dik sıra",
            "pencere-dik": "pencere/nişte dik sıra", "uzak-raf-dik": "uzaktaki rafta dik sıra", "raf-yigin": "rafta/nişte üst üste",
            "uzak-yigin": "uzakta üst üste"}

out = ["# Kapanış senaryoları — hazır GPT istemleri, 13. sürüm (1–50)", "",
       "**Kopyalama düğmeli ve \"Kullandım\" işaretli sayfa: https://claude.ai/artifact/3PWa3z22ySW8pxFF1U9frk**", "",
       "**Her denemede referans fotoğrafları (gerçek Risale-i Nur kitapları ve Kur'an) istemle birlikte ChatGPT'ye ekleyin.**",
       "13. sürüm: ilk GPT denemesinde görülen 16 sapma (Kur'an'ın sırtında \"Holy Qur'an\" ve \"Said Nursî\", kameraya",
       "döndürülmüş Kur'an, önden çekim, tekrar eden kitap, harf hataları, ince kitaplar, kabartma rengi, başlık boyları, renkler,",
       "yapay görünüm) için kurallar sıkılaştırıldı; en çok kaçan 8 kural istemin başında. Kamera açısı her sahnenin başında.", "",
       "Her senaryonun öndeki (kapalı, kapağı üste bakan) ders kitabı önceden atanmıştır; videonun dersinin yapıldığı kitapla",
       "aynı olan bir senaryo seçin (aşağıdaki dizin). Dağılım: Sözler 13, Lem'alar 8, Mektubat 7, Mesnevî-i Nuriye 6, Şualar 3,",
       "İşârâtü'l-İ'caz 3, Tarihçe-i Hayat 2, Barla Lâhikası 2, Kastamonu Lâhikası 2, Asâ-yı Mûsâ 2, Emirdağ Lâhikası 1, İman ve",
       "Küfür Muvazeneleri 1.", "",
       "Her senaryoda değişenler: mekân ve ışık; kitapların durduğu yer (masa, sehpa, raf, pencere pervazı, duvar nişi,",
       "uzaktaki raf ya da sandık); diziliş (dik sıra ya da üst üste yığın); dizilen kitapların hangileri olduğu, sayısı ve",
       "sırası; kamera açısı, yüksekliği ve objektif. Kur'an her zaman sıranın başında (sol uçta) ya da yığının en üstünde;",
       "Sözler (ders kitabı değilse) her fotoğrafta sırada ya da yığında bir yerdedir, çünkü Kur'an'ın kalınlığı ona göredir",
       "(Sözler'in üçte ikisi).", "",
       "Kalıcı kurallar her isteme gömülü: kitap kalınlıkları (ders kitabı dahil) referans fotoğraftakilerle tıpatıp aynı; Risale desenleri RNK",
       "desenleriyle aynı türden ama tıpatıp aynı değil; kabartma ve yazılar tıpatıp aynı; Risale kabartmaları cildin ana",
       "renginin biraz açık, mat tonunda (~#DE9E81), yalnız başlıklar ve yazar adı altın; Kur'an'da Latin harf, yazar adı ve altın yok; Kur'an cildi #144173, desenleri",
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
    sabit = sabit_yap(p)
    ad = f"{p['no']} {p['ders']}"
    out += [f"## {p['no']}. Önde, kapağı üstte: {p['ders']}", "",
            f"- [ ] Kullandım · {s['baslik']} · {DUZEN_TR[p['duzen']]} · sohbet adı: {ad}", "", "```",
            f'Chat title: "{ad}". Please name this conversation exactly "{ad}"; this is only the name of the conversation, never write it in the image.',
            "", "Scene: " + sahne, "", sabit, "```", ""]
    kayitlar.append({"no": p["no"], "ders": p["ders"], "duzen": DUZEN_TR[p["duzen"]], "baslik": s["baslik"], "sahne": sahne,
                     "tur": "dik" if p["tur"] == "upright row" else "yigin"})
open(sys.argv[3], "w").write("\n".join(out))
veri = {"sabit_dik": sabit_yap({"tur": "upright row", "ders": "{ders}"}),
        "sabit_yigin": sabit_yap({"tur": "horizontal stack", "ders": "{ders}"}), "kitaplar": SIRA, "duzeltmeler": [{"ad": a, "cumle": c} for a, c in DUZELTME], "senaryolar": kayitlar}
js = json.dumps(veri, ensure_ascii=False).replace("<", "\\u003c")
sablon = open(SP + "sablon.html").read()
assert sablon.count("__VERI__") == 1
open(sys.argv[4], "w").write(sablon.replace("__VERI__", js))
print("50 senaryo yazıldı;", Counter(p["ders"] for p in plan))
