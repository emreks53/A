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

SABIT = """Rules. Follow all of them. Rules 1 to 8 are exactly where earlier images went wrong: check each of them again before finishing.
1. Books: the picture contains exactly the books named in the scene and nothing else: the Qur'an, exactly the listed Risale-i Nur books (exactly that many, each title exactly once, in the listed order; no repeated, extra, blank or filler book) and the closed lesson book "{ders}" in front. Count the books before finishing.
2. Spelling: copy every title character for character exactly as written in the scene, in standard Turkish Latin letters only. "İ" always keeps its dot ("İman", "İşârâtü'l-İ'caz"); "Ş" and "ş" have the small cedilla attached under the letter as in the reference typeface (not a separate dot, not a comma); keep exactly the circumflexes written (î, â, û) and add none anywhere ("Şualar" has none; "Mektubat" has no mark at all; in "Bediüzzaman Said Nursî" the only marks are the dots of ü and the circumflex of î). Never "ə" or any reversed, turned, invented or stray mark. Read every title letter by letter before finishing.
3. The Qur'an carries no Latin letters at all: no English or Turkish word, no title in Latin script, no author name, and no gold anywhere on it. Its only lettering is the white Arabic calligraphy "القرآن الكريم", with exactly the correct letters (no stars, asterisks or decorative marks between them). Its spine follows the spine of the Qur'an in the reference photo (blue ornament panels, at most a small white Arabic "القرآن الكريم"), never the layout of a Risale spine: it must not look like a blue volume of the Risale-i Nur set. "Said Nursî" appears only on Risale-i Nur books.
4. The Qur'an is never turned or angled toward the camera. In an upright row it stands exactly parallel to the Risale-i Nur books as the first book at the left end, touching the first Risale, its spine facing the same way as their spines and in the same straight line, its base on the same line. Its front cover (its outer left side, because the mushaf opens from right to left) is seen only thanks to the camera position, foreshortened in perspective like the side of any book at the end of a shelf. In a stack it lies on the very top, front cover up. If its cover would not be visible, move the camera, never the book.
5. Camera: exactly the viewpoint given at the start of the scene. Never replace it with a flat, head-on view of the spines.
6. Thickness: every Risale-i Nur book, the lesson book included, has exactly the spine thickness of the real books in the attached reference photo, with exactly the same ratio of spine thickness to height as in that photo: thick, heavy volumes, never a slim book, paperback or notebook. The titles differ from one another only slightly (at most about fifteen percent). The lesson book's cream page block, seen along its edge, is as thick as a standing Risale spine is wide. The Qur'an has the same height and width as the Risale-i Nur books, and its thickness is exactly two thirds of the thickness of the "Sözler" book: a full-size, substantial mushaf, never a slim pocket edition.
7. Embossing on the Risale-i Nur bindings (covers and spines): flat, very shallow blind-stamped patterns whose surface is a slightly lighter, matte tone of the leather (about #DE9E81 on the #D68661 leather), clearly visible as a lighter color, exactly as on the books in the reference photo. They read by their lighter color, not by shadows: no dark recesses, no raised or bevelled panel around the title, no carved 3D look, never gold, yellow or white. Only the titles and "Said Nursî" / "Bediüzzaman Said Nursî" are gold.
8. Lettering: one single typeface for all gold lettering on all books, the one on the reference books. On every spine the title and "Said Nursî" have the same size and sit at the same height as on the reference, whatever the length of the title or the width of the spine ("Sözler" is not enlarged to fill its spine), so the lettering lines up across the row. On upright Risale spines the text runs lengthwise from top to bottom: the first letter at the top (the "S" of "Sözler" and of "Said Nursî" at the top), the bottoms of the letters facing left, toward the head of the row. On books lying in a stack, front cover up, the spine text reads normally from left to right. The lesson book's own spine also carries its gold title and "Said Nursî".
9. Reference photos: on the Risale-i Nur bindings the ornamental patterns (borders, corner pieces, medallions, spine ornaments) are of the same kind as on the reference but not identical to it; the embossing depth and all lettering (stroke thickness, style, size, placement, spacing) are exactly identical to the reference. The Qur'an looks like the Qur'an in the reference photo in design (cover layout, calligraphy, ornaments), but its colors are always the ones given below.
10. Colors: the Risale-i Nur books are genuine new leather of #D68661, a pale, dusty pinkish terracotta like faded rose clay, with fine natural grain and a soft satin sheen; even in warm light they stay pale and pinkish, never orange-brown, cognac, rust, copper or tan. The Qur'an is genuine new leather of #144173 (RGB 20,65,115), a saturated medium ocean blue that stays ocean blue in the scene's light, never navy, slate or near-black, whatever color the reference photo shows; its patterns are blind-pressed in a soft matte blue only a little lighter (about #2D5886), low in contrast, never grey, silver or white-looking lines; its calligraphy is flat matte white, with no metallic or silver sheen and no bevel.
11. The lesson book lies closed in front, closest to the camera and in sharp focus, slightly turned, as if someone has just put it there to open it next; it lies to the right of the Qur'an, never in front of it, so the Qur'an stays completely free. Its cover shows the gold title "{ders}" and, below it, "Bediüzzaman Said Nursî". There is no open book.
12. All bindings are brand new and pristine: no wear, scuffs, scratches, rubbed or damaged corners; the patterns are crisp. No publisher name or logo anywhere: never "RNK" or any other brand.
13. Arrangement: a natural, real place, but the books are arranged very neatly: straight, tidy and aligned; never messy, scattered, fanned out, leaning or tipped over; never on the floor. They stand or lie directly on wood or stone: no cloth, runner, mat, tray, stand or reading rest under them.
14. Space for the source text: the top quarter of the frame shows only calm, soft, out-of-focus background (sky, wall, ceiling or the upper part of a window view). Nothing in sharp focus reaches into it (no window post or frame), no landmark or minaret tip and no bright light source; landmarks such as the Kaaba stay in the middle band of the frame.
15. Photograph: an unedited, real, documentary-style photograph, vertical 9:16, impossible to tell apart from a real camera photo: no CGI, no 3D render, no mockup or catalog look. The only light comes from the light sources of the scene (no studio or front fill light), with natural shading, soft shadows and falloff; the cream page edges are visible at the heads of the standing books; the gold lettering and the leather sheen vary slightly and naturally from book to book; faint natural sensor noise. The books and the place are balanced in the frame.
16. No prayer beads (tesbih). No hands and no people near the camera; only far in the background, tiny and out of focus, people may appear where the place naturally has them. No quote, caption, logo or watermark, and no readable text other than the spine titles listed in the scene with "Said Nursî" on those spines, the lesson book's title with "Bediüzzaman Said Nursî", and the Qur'an's Arabic calligraphy."""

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
     "Retake the photo from the viewpoint given in my prompt: the row is not seen head-on but recedes diagonally into the depth of the "
     "frame from the near left; keep everything else exactly the same."),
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
