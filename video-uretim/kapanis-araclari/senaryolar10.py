#!/usr/bin/env python3
# Kapanış senaryoları, 10. sürüm (Kur'an Sözler'den altıda bir ince; üst dörtte bir kaynak yazısına boş); 9. sürüm notu (Kur'an biraz daha kalın; Ş'nin çengeli referanstaki gibi); 8. sürüm notu (Risale desenleri RNK ile aynı değil ama kabartma/yazı tıpatıp aynı; Kur'an desenleri ana mavinin açık mat tonu #2D5886); 7. sürüm notu (abartısız gerçek kabartma, yazı boyutu/yerleşimi referanstaki gibi, desenler referansa çok yakın, Kur'an hep #144173); 6. sürüm notu (kabartma kendi renginde, sırt yazısı yönü, RNK yazısı yok); 5. sürüm notu: kalınlıklar referans fotoğraftan — önceki 4. sürüm notu: Kur'an sıranın sol ucunda, Risalelerle paralel (sırtı kameraya dönük), ön kapağı 3/4
# açıdan görünür. Mushaf sağdan sola açıldığı için sırtı bize dönük dururken ön kapağı sol yandadır.
import sys

SABIT = """Rules that always apply:
- Reference photos (most important): the attached photos show the real books. On the Risale-i Nur bindings, the ornamental patterns (borders, corner pieces, medallions, spine ornaments) are in the same style as the reference but are not identical to it: draw different motifs of the same kind. Everything about the embossing and the lettering, however, is exactly identical to the reference: the same depth and relief of the embossing, the same letter stroke thickness, the same lettering style, size, placement and spacing of every title and author name, on the covers and on the spines. The Qur'an must look like the Qur'an in the attached photo in design (cover layout, calligraphy, ornaments), but its colors must be exactly the ones given below, whatever colors the photo shows.
- Embossing: every embossed pattern on the bindings (borders, corner pieces, medallions, spine ornaments) is blind-embossed, pressed into the leather in the leather's own color, tone on tone. The embossing is never gold or yellow. Only the titles and the author name on the Risale-i Nur books are in gold. On the Qur'an, choose the pattern colors the same way as on the Qur'an in the reference photo: its ornaments and patterns are in a slightly lighter, matte tone of its own ocean blue (about #2D5886), not white and not gold. The embossing and any raised or pressed lettering look exactly like real embossing in the reference photo: shallow, subtle and natural, never exaggerated, puffy or deeply carved.
- Spine lettering, exactly as in the reference photo: the title and "Said Nursî" run lengthwise along each spine, reading from top to bottom: the first letter is at the top (the "S" of "Sözler" and the "S" of "Said Nursî" are at the top), and the bottoms of the letters face left, toward the Qur'an.
- Turkish letters are typeset correctly and exactly like the lettering in the reference photo: Ş and ş have the same small cedilla attached under the letter as in the reference typeface (not a separate dot, not a comma, not missing), and Ç, Ğ, İ, Ö, Ü and î/â are also correct.
- No publisher name or logo anywhere: never write "RNK" or any other brand on the books.
- Proportions: take the size of the books, and above all their spine thickness, exactly from the attached reference photo; every book is as thick as the real books in that photo (do not make them thinner or thicker), with the natural small differences between titles.
- All bindings are brand new and pristine: no wear, no scuffs, no scratches, no faded, rubbed or damaged corners or edges, no peeling. The embossing and patterns are crisp, sharp and clearly defined.
- Arrangement of the Qur'an: it stands upright as the first book at the left end of the row of Risale-i Nur books, with "Sözler" standing right next to it, exactly parallel to them, with its spine facing the camera just like their spines. Its front cover is its outer left side; because the camera looks from the front-left at a three-quarter angle, both its spine and its front cover are clearly visible. It touches only the book next to it; nothing is in front of, on top of or covering it.
- Space for the source text: keep the top quarter of the frame calm and uncluttered, showing only soft, out-of-focus background (sky, wall, ceiling or the upper part of a window view) with no important object, landmark or bright light source in it, because the source text will be placed there in the video. Landmarks such as the Kaaba sit lower, in the middle of the frame.
- Photograph: an unedited, real photograph, vertical 9:16, taken handheld from the front-left at a natural three-quarter angle (never a frontal product shot), with real perspective and depth and natural light falloff; the row of books recedes diagonally to the right and is neat but not perfectly aligned. It must be impossible to tell apart from a real camera photo: no CGI, no 3D render, no mockup look, nothing symmetrical. The books and the place are balanced in the frame. The books stand or lie directly on the furniture surface (wood or stone): no cloth, runner, mat or tray under them.
- Risale-i Nur books: genuine new leather whose color under neutral daylight is #D68661, a soft dusty rose-terracotta with a light caramel-tan undertone; it looks like real, new dyed leather in the scene's own light (natural fine grain, soft satin sheen), never a flat, printed or oversaturated orange.
- The lesson book lies closed in the front, slightly turned, as if someone has just put it there to open it next; its cover, in the same design as the other Risale-i Nur books, shows the gold title "Mektubat" and "Bediüzzaman Said Nursî", clearly readable.
- The Holy Qur'an has the same height and width as the Risale-i Nur books; its thickness is exactly five sixths of the thickness of the "Sözler" book (one sixth thinner than "Sözler"), in genuine new leather of exactly deep ocean blue #144173 (RGB 20,65,115; an elegant ocean blue, not black, navy-black, green or another blue, even if the reference photo shows a different color); its ornaments and patterns are in a slightly lighter, matte tone of the same ocean blue (about #2D5886), and its calligraphy "القرآن الكريم" (elegant thuluth, correctly spelled) is white. It is never on the floor and never on a stand or holder.
- No prayer beads (tesbih) anywhere.
- People: no hands and no people near the camera. Only far in the background, small and out of focus, people may appear where the place naturally has them.
- Text: no quote or caption, no logos, no watermark, and no readable text other than the book titles, "Said Nursî" / "Bediüzzaman Said Nursî" and the Qur'an's calligraphy."""

# (başlık, mekân ve manzara, yüzey, Risale sayısı, ders kitabının yanındakiler, ışık-hava-objektif)
SENARYOLAR = [
    ("Mekke — Kâbe'ye bakan pencere, fecir vakti",
     "A hotel room in Makkah at dawn, just after the morning prayer. A dark walnut desk stands against a large window; through the glass, softly out of focus, the Kaaba, the white arcades of Masjid al-Haram and tiny, blurred pilgrims circling far below under a pale blue-pink sky.",
     "bare walnut desk", 4, "with a small glass of water and a pair of reading glasses beside it",
     "Cool, soft dawn light from the window with a faint warm lamp glow inside. Calm, cinematic mood, 35mm lens at f/2.2, camera slightly above desk height."),
    ("Medine — Mescid-i Nebevî'ye bakan oda, ikindi sonrası",
     "A quiet room in Madinah in the late afternoon; through a tall window, softly out of focus, the green dome, the minarets and the open white umbrellas of Masjid an-Nabawi, with small blurred worshippers walking far away.",
     "wide bare wooden windowsill", 3, "with a reading-glasses case beside it",
     "Warm golden afternoon light with soft shadows. Serene, documentary-natural mood, 50mm lens at f/2.0."),
    ("İstanbul — Boğaz manzaralı cumba, gün batımı",
     "An old wooden Ottoman bay window (cumba) overlooking the Bosphorus at sunset; through the glass, softly out of focus, the water, a passing ferry and the minarets on the opposite shore.",
     "bare wooden ledge of the bay window", 5, "with a thin-waisted Turkish tea glass of amber tea on a small saucer",
     "Warm orange-rose light. Cinematic mood, 35mm lens at f/2.5."),
    ("Karlı köy evi — sedir ve soba, akşam",
     "A wooden village house in winter at dusk; outside the small window, snow falls on dark pines; a low divan with a handwoven kilim and an old wood stove glowing softly in the background.",
     "small bare wooden table beside the divan", 6, "with a fountain pen",
     "Warm lamp and stove light against the blue snow outside. Natural, cozy mood, 35mm lens at f/2.0."),
    ("Yağmurlu sonbahar — kafe köşesi",
     "A quiet corner table in a small old café on a rainy autumn afternoon; raindrops on the window, blurred amber trees and a wet street outside, a few blurred passers-by far away.",
     "bare dark wooden table", 3, "with a cup of Turkish coffee and a small notebook",
     "Soft grey daylight mixed with a warm pendant lamp. Natural, intimate mood, 50mm lens at f/1.8."),
    ("Eski medrese odası — taş duvar, öğle",
     "A small study room in an old stone madrasa; thick stone walls, a deep arched window, wooden shelves of old books in soft focus; soft midday daylight from the window.",
     "long bare wooden reading desk", 7, "with a fountain pen",
     "Calm, timeless, cinematic mood, 28mm lens at f/2.8, slightly elevated."),
    ("İlkbahar bahçesi — erik çiçekleri altında sabah",
     "A spring garden in the morning; under a blossoming plum tree, a small bare wooden garden table with weathered boards, a few white petals fallen on it; tulips and fresh grass in soft focus.",
     "garden table", 4, "with a fountain pen",
     "Fresh, soft morning light. Natural, airy mood, 50mm lens at f/2.0."),
    ("Göl kıyısında kulübe — sabah sisi",
     "A small wooden lakeside cabin at sunrise; through the open door, thin mist over still water and a dark forest shore.",
     "bare wooden table by the door", 3, "with an enamel cup of tea, steam rising",
     "Soft pastel sunrise light. Quiet, natural mood, 35mm lens at f/2.8, low angle."),
    ("Yayla evi — dağ manzaralı pencere, gündüz",
     "A wooden highland house on a bright day; through a wide window, green mountain slopes, scattered clouds and fir forests in soft focus.",
     "bare rustic wooden table under the window", 5, "beside a copper teapot and a tea glass",
     "Clear daylight. Fresh, natural mood, 35mm lens at f/4."),
    ("Kapadokya taş ev — gün doğumu, balonlar",
     "A carved stone room in Cappadocia at sunrise; through an arched window, fairy chimneys and hot-air balloons in soft focus.",
     "bare stone ledge under the window", 4, "with a pair of reading glasses",
     "Warm, low sunrise light. Cinematic mood, 35mm lens at f/2.2."),
    ("Klasik okuma salonu — akşam, yeşil lamba",
     "A classic wooden reading room in the evening; tall shelves of old books, a leather armchair and a green banker's lamp casting warm light.",
     "large bare walnut desk", 13, "with a fountain pen and a small notebook",
     "Rich, warm lamplight. Cinematic mood, 35mm lens at f/2.0."),
    ("Ege kıyısı evi — beyaz perdeler, gündüz",
     "A white seaside room on the Aegean coast at midday; thin white curtains move in the breeze; through the open balcony door, softly out of focus, the blue sea, an olive tree and a few tiny blurred figures on the shore far away.",
     "bare whitewashed wooden table", 3, "with a small olive branch",
     "Bright, clean daylight. Natural, airy mood, 35mm lens at f/2.8."),
    ("Gece — şehir ışıklarına bakan çalışma masası",
     "A study desk by a large window at night; outside, softly blurred, the lights of Istanbul and illuminated mosques with minarets; a warm desk lamp lights the desk.",
     "bare wooden desk", 6, "with a tea glass and a pair of reading glasses",
     "Warm lamplight against the deep blue night. Cinematic mood, 35mm lens at f/1.8."),
    ("Sabah namazı sonrası — mavi saat",
     "A quiet room just after the dawn prayer, in the blue hour; a prayer rug lies on the floor in the background, and through the window, soft city silhouettes with minarets under a deep blue sky.",
     "bare wooden side table by the window", 4, "with a small notebook",
     "Soft blue light with a small warm lamp. Natural, peaceful mood, 35mm lens at f/2.0."),
    ("Orman kulübesi — alacakaranlık, şömine",
     "A log cabin in a pine forest at dusk; through the window, tall pines in blue twilight; a stone fireplace glows warmly in the background.",
     "heavy bare wooden table", 5, "with a mug of coffee",
     "Warm firelight. Cozy, cinematic mood, 35mm lens at f/2.0."),
    ("Rize — çay bahçelerine bakan pencere, sisli sabah",
     "A wooden house overlooking terraced tea plantations in the Black Sea mountains on a misty morning; through a wide window, layers of green hills fade into the fog, a few tiny blurred tea pickers far away.",
     "bare wooden windowsill", 4, "with a tea glass and a small teapot",
     "Soft, diffused morning light. Natural, fresh mood, 50mm lens at f/2.8."),
    ("Tarihî cami yanındaki ev — avluya bakan pencere",
     "A room in an old house next to a historic Ottoman mosque on a calm afternoon; through the window, softly out of focus, the mosque courtyard, a marble ablution fountain under a domed canopy, pigeons and a few small blurred people far away.",
     "bare wooden table under the window", 3, "with a fountain pen",
     "Warm, dappled afternoon light. Natural, serene mood, 50mm lens at f/2.0."),
    ("Tren kompartımanı — karlı dağlardan geçerken",
     "A wooden-paneled train compartment traveling through snowy mountains on a winter day; outside the window, white peaks and a frozen river blur with motion.",
     "small bare fold-out wooden table under the window", 3, "with a tea glass in a metal holder",
     "Bright, cool snow light. Cinematic travel mood, 35mm lens at f/2.2."),
    ("Endülüs avlusuna bakan oda — çini ve havuz, ikindi",
     "A room opening onto an Andalusian-style courtyard in the afternoon; through a carved arch, colorful geometric tile walls and a long reflecting pool in soft focus.",
     "bare cedar-wood table", 5, "with a fountain pen",
     "Warm afternoon light with soft shade. Cinematic mood, 35mm lens at f/2.5."),
    ("Modern çatı katı — yağmur sonrası sabah",
     "A minimal modern loft on a fresh morning after rain; large steel-framed windows, wet rooftops and city towers glinting outside in soft focus, a green potted plant in the corner.",
     "bare light oak desk", 4, "with a ceramic coffee cup and a notebook",
     "Soft, clean morning light. Natural, contemporary mood, 35mm lens at f/2.8."),
]

def sahne(mekan, yuzey, n, yan, isik):
    return (f"{mekan} On the {yuzey}, seen from the front-left at a three-quarter angle: a row of {n} Risale-i Nur books "
            f"standing upright, slightly uneven, receding diagonally to the right, with the Qur'an standing at the left end "
            f"of the row, parallel to them, its spine toward the camera and its front cover clearly visible. In front, the "
            f"closed lesson book, slightly turned, {yan}. {isik}")

out = ["# Kapanış senaryoları — hazır GPT istemleri, 10. sürüm (1–20)", "",
       "**Her denemede referans fotoğrafları (gerçek bir Risale-i Nur kitabı ve Kur'an) istemle birlikte ChatGPT'ye ekleyin.**",
       "Kalıcı kurallar her isteme gömülü: Risale desenleri referanstaki RNK desenleriyle aynı türden ama tıpatıp aynı değil;",
       "kabartma ve yazılar ise tıpatıp aynı (kabartma derinliği, harf kalınlığı, yazı biçimi, boyutu, yerleşimi, aralığı);",
       "kabartmalar referanstaki gibi gerçek, sığ ve doğal (abartısız); Kur'an tasarımda fotoğraftaki gibi, cildi #144173, desenleri",
       "referanstaki gibi ana rengin biraz açık mat tonunda (#2D5886), hattı beyaz; Risale kabartmaları cildin kendi renginde",
       "(sarı/altın değil), yalnız başlıklar altın; sırt yazısı boyuna, yukarıdan aşağı",
       "(Sözler'in ve Said Nursî'nin S'si yukarıda, harflerin altı Kur'an tarafına bakar); RNK ya da başka bir yayınevi yazısı",
       "yok; ölçüler ve kalınlıklar referanstaki gerçek kitaplar kadar; Kur'an aynı boy ve ende, kalınlığı Sözler'inkinden altıda bir ince (Sözler hemen yanında); fotoğrafın üst dörtte biri kaynak yazısı için boş ve sakin; Türkçe harfler (özellikle Ş'nin altındaki çengel) referanstaki yazı biçimiyle aynı; Kur'an sıranın sol ucunda paralel, ön kapağı",
       "3/4 açıdan görünür; ciltler yepyeni; tesbih yok.", "",
       "Her videoda yalnız `Mektubat` kelimesini o videonun ders kitabının adıyla değiştirin.", "",
       "Düzeltme gerekirse aynı sohbette tek tek isteyin ve her düzeltmeyi \"keep everything else exactly the same\" ile bitirin:",
       "- Kur'an'ın duruşu: \"Stand the Qur'an parallel to the Risale books as the first book at the left end of the row, spine toward the camera like theirs, with its front cover (the white calligraphy) clearly visible on its left side from this three-quarter angle; keep everything else exactly the same.\"",
       "- Tasarım referanstan uzaksa: \"Keep the Risale-i Nur ornamental patterns in the reference style but not identical to it, and make the embossing depth and the lettering (stroke thickness, style, size, placement, spacing) exactly identical to the reference photo; make the Qur'an look like the Qur'an in the attached photo; keep everything else exactly the same.\"",
       "- Kur'an'ın boyu/kalınlığı: \"Give the Qur'an the same height and width as the Risale books and make its thickness exactly five sixths of the Sözler book's thickness (one sixth thinner than Sözler, which stands right next to it); keep everything else exactly the same.\"",
       "- Kalınlık referanstan farklıysa: \"Make every book exactly as thick as the real books in the attached reference photo; keep everything else exactly the same.\"",
       "- Kabartma sarıysa: \"Make all embossed patterns tone on tone in the leather's own color, not gold or yellow; only the titles stay gold; keep everything else exactly the same.\"",
       "- Sırt yazısı ters ise: \"Write the spine titles lengthwise from top to bottom, the first letter at the top, with the bottoms of the letters facing left toward the Qur'an, as in the reference photo; keep everything else exactly the same.\"",
       "- Kabartma abartılıysa: \"Make the embossing and embossed lettering shallow, subtle and natural like the real embossing in the reference photo, not exaggerated; keep everything else exactly the same.\"",
       "- Yazı boyutu/yerleşimi farklıysa: \"Make the size and placement of the titles and author name on the covers and spines exactly as in the reference photo; keep everything else exactly the same.\"",
       "- Kur'an'ın rengi değiştiyse: \"Make the Qur'an's leather exactly deep ocean blue #144173 (RGB 20,65,115), its ornaments and patterns a slightly lighter matte tone of the same blue (about #2D5886) chosen the same way as on the reference Qur'an, and its calligraphy white; keep everything else exactly the same.\"",
       "- Ş harfi yanlışsa: \"Fix the letter Ş in the titles: give it the same small cedilla attached under the letter as in the reference typeface, not a separate dot; check Ç, Ğ, İ, Ö, Ü too; keep everything else exactly the same.\"",
       "- Üst kısım doluysa: \"Keep the top quarter of the frame empty and calm, only soft out-of-focus background, for the source text; move any landmark lower; keep everything else exactly the same.\"",
       "- RNK yazısı varsa: \"Remove any publisher name or logo such as RNK from the books; keep everything else exactly the same.\"",
       "- Eskime varsa: \"Make all bindings brand new and pristine, with crisp, sharp embossing and no wear, scuffs or damaged corners; keep everything else exactly the same.\"",
       "- Renk doğal değilse: \"Make the Risale leather look like real new dyed leather in a soft dusty rose-terracotta (#D68661), not flat orange; keep everything else exactly the same.\"",
       ""]
for i, (baslik, mekan, yuzey, n, yan, isik) in enumerate(SENARYOLAR, 1):
    out += [f"## {i}. {baslik}", "", "```", "Scene: " + sahne(mekan, yuzey, n, yan, isik), "", SABIT, "```", ""]
open(sys.argv[1], 'w').write("\n".join(out))
print(len(SENARYOLAR), 'senaryo yazıldı')
