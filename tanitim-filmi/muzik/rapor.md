# Kenz marka filmi müziği — A4 = seçilen A3 + "motivasyon bası" + onarım (teslim edilen dosya)

> **Depo notu.** Bu rapor çalışma dizininde yazıldı; depoya olduğu gibi alındı. Adı geçen `olc.py`, `olc_bas.py`, `midi_kontrol.py`, `olcumler*.json`, `analiz*.png`, `_qa/` ve `_is/` depoda yoktur; depodaki ölçüm betikleri `olcum/` altındadır (bağımsız son ölçüm). Depoda bu kaydın betiği `bestele.py`, karşılaştırma kaydı A3'ün betiği `bestele_a3.py` (çıktısı `a3/muzik.wav`).

**Kimse dinlemedi.** Bu kaydı yazan besteci (Claude) duyamaz; yapım tarafında da dinleyebilen kimse yok; bağımsız denetim de
dinleyerek değil, kendi ölçüm betikleriyle yapıldı. Aşağıdaki her şey kurarak yazıldı ve ölçülerek doğrulandı. "Motive ediyor",
"sıcak", "tırmalamıyor" gibi her yargı bir ölçümden çıkarılmış tahmindir; son sözü yalnızca dinleyebilen müşteri söyleyebilir.

- Teslim dosyası: `muzik.wav`, md5 `bda99725b40c3ea35203d3045b3f0549`. **Bu dosya müşteriye gönderildi; ses donduruldu.**
  Bu rapordaki her sayı bu dosyayı (ve onu bayt bayt üreten betiğin kanallarını) anlatır.
- `python3 bestele.py` bu dosyayı bayt bayt yeniden üretir: boş önbellekten 42,0 s, dolu önbellekten 34,1 s, ikisinde de aynı
  md5 (koşulları bölüm 10'da).
- Karşılaştırma dosyası (müşterinin seçtiği kayıt, dokunulmadı): `muzik_A3_ham.wav` (md5 `2ea8fc2827713d99df353d0b5180bf99`),
  betiği `bestele_A3_ham.py` (md5 `77bde587272ccef58b76d89850eb9e19`). Aşağıda "A3" hep bu dosyadır.
- Ölçüm dosyaları: `olcumler.json` (standart tablo), `olcumler_A3_ham.json` (seçilen kayıt, aynı yöntemle),
  `olcumler_bas.json` (yeni ses + onarım), `analiz.png` (spektrogram, seviye, parlaklık), `analiz_bas.png`,
  `analiz_bas_yakin.png` (yeni sesin kanalı). A4 dosyaları kapanışta teslim dosyasından yeniden üretildi; A3 dosyası seçilen
  kayıttan, aynı betikle.
- İki ayrı ölçüm takımı var; aşağıda ikisi de adıyla anılır: **bestecinin betikleri** (`olc.py`, `olc_bas.py`,
  `midi_kontrol.py`) ve **bağımsız denetimin betikleri** (teslim dosyası üzerindeki son okuma: `_is/kapanis_qa/*.log`).
  Aynı şeyi farklı pencerelerle ölçtükleri yerde sayılar birkaç onda bir oynar; önemli yerlerde ikisi de verildi.

## 1. Müşterinin cümlesini nasıl okuduk

> "A3 olsun ve a3 e alt notada aşırı motivasyon verici bir nota ekle baştan sona doğru motive hissi artan"

Okumamız: **Seçilen kayıt A3 kalsın; A3'ün alt sesine (bas bölgesine) çok motive edici yeni bir ses eklensin ve motivasyon
duygusu parçanın başından sonuna doğru sürekli artsın.**

- "alt notada … bir nota" sözünü tek bir sabit nota olarak değil, **yaşayan bir bas çizgisi** olarak okuduk: ritmi, ses
  bölgesi, ağırlığı ve parlaklığı kademe kademe büyüyen, ileri iten bir "nabız".
- "baştan sona doğru" sözünde "son"u **57,5 s'deki varış** (montajın bittiği, akorun çınladığı an) olarak aldık. Yeni ses
  1. ölçüden itibaren var, varışa kadar kademe kademe büyüyor, 57,500 s'de akorla birlikte Mi'ye iniyor ve duruyor
  (denetimin ölçümü: montajdaki nabız kanalları 57,50 s'den sonra tam sessiz; geriye yalnız tutulan iniş notası kalıyor). Kart tonlarında (60,0 / 61,25 / 62,5 s) ve logoda
  (65,0 – 67,5 s) yeni ses yok.
- Bu okuma yanlışsa düzeltmesi kolay iki olasılık: (a) müşteri gerçekten **tek bir uzun pedal nota** istiyorsa, (b) bas
  çizgisinin **logonun altında da** sürmesini istiyorsa. İkisi de notadaki `NABIZ` verisinde birkaç satırlık değişikliktir;
  ama her ikisi de müşterideki dosyadan farklı, yeni bir kayıt demektir.

## 2. Seçilen kayıtta değişmeyenler ve teslim biçimi

Aynı kalanlar: tema, armoni (1. ölçü C#m; 2 – 9 ve 10 – 17: | C#m | C#m | A | A | E | E | B | B |; 18 – 23:
| C#m | A | E/G# | B | A | Bsus4→B |; varış Mi majör), çalgılar, salon, form ve bütün işaret zamanları. İşaretler betikte tam
örnek konumlarına yazılır: varış 2 760 000 (57,500 s), kartlar 2 880 000 / 2 940 000 / 3 000 000, logo 3 120 000 / 3 150 000 /
3 180 000 / 3 210 000, son akor 3 240 000, dosya 3 480 000 örnek (72,500 s).

- Denetimin veri karşılaştırması (iki betiğin nota verileri): tema, akorlar, pedler, tiz katman, motor planı / deseni, derin
  bas, kart ve logo notaları **aynı**; motor notaları aynı. Farklı olan iki yer: kontrbas çizgisinde 13. ölçü (Fa#2 geçiş
  notası kaldırıldı) ve varış akoruna eklenen üst sesler (Sol#5, Si5, Mi6: onarım M3).
- Tema kanallarının dalga biçimi korelasyonu (A4 ile A3): 0,9965 – 0,9998. Ölçü ölçü kroma benzerliği: 0,90 – 1,00
  (en düşük 4. ölçü 0,90 ve 21. ölçü 0,92; 23 ölçünün 13'ünde ≥ 0,99).
- Logo notaları ve son akor örnek düzeyinde A3 ile aynı (korelasyon 1,0000, seviye farkı 0,00 dB); kart tonlarının
  korelasyonu 0,946 / 0,986 / 0,998 (altlarındaki varış kuyruğu farklı), seviyeleri A3'ten −0,2 / +0,1 / −0,1 dB.
- İşaret zamanlarında A4 ile A3 arasındaki çapraz korelasyon kayması her işarette 0 örnek.
- **Aynı kalmayan**: mevcut seslerin birbirine göre seviyeleri (bölüm 6 ve zayıflıklar 8 – 9). Ölçü ölçü toplam yükseklik
  seçilen kayıtla ±0,4 dB içinde aynı, ama iç denge birebir değil.

Teslim biçimi (ölçülen): 48 kHz, 2 kanal, PCM 24 bit, 3 480 000 örnek; bütünleşik **−16,00 LUFS** (pyloudnorm −16,04);
gerçek tepe **−1,98 dBFS** (4×, 8× ve 16× aşırı örneklemede aynı; sınır ≤ −1,5), örnek tepe −2,00 dBFS; kırpılan örnek 0;
DC −2,7·10⁻⁶; ilk ve son örnek sıfır; son sıfır olmayan örnek 71,4987 s, **71,5 s'den sonra tam sayısal sessizlik**.
Ses yüksekliği aralığı (LRA) 12,4 LU (A3 12,7). Sınırlayıcı en çok 1,35 dB indiriyor, örneklerin %0,310'unda 0,1 dB'den
fazla çalışıyor.

## 3. Yeni ses: "motivasyon bası" (kanal adı `nabiz`)

### 3.1 Ses kaynağı ve kuruluşu

İki katman, tek çizgi:

1. **Yay katmanı (`nabiz_y`)**: GeneralUser GS "Cello" (0:42) örnekleri. Sürdürülen örnekten kısa marcato / spiccato nota
   kesilir (atak 12 – 30 ms). 220 Hz altı süzülür (4. derece), 220 Hz üstü enerji nota nota eşitlenir. Her nota kendi temel
   frekansının 4,5 katında alçak geçirenle süzülür (akorun beşlisi olan notalarda 2,6 kat): katman notanın yalnızca 1. – 4.
   armoniklerini taşır, sert üst armonikler gelmez. İkinci bir alçak geçiren kademe ilerledikçe açılır ("yay basıncı":
   550 Hz → 2250 Hz) ve katman gövdeye göre öne gelir (0 → +15 dB). La2'nin altındaki notalar (Do#2, Mi2, Sol#2) bu
   katmanda bir oktav yukarıdan çalınır; alt oktavı gövde taşır.
2. **Gövde (`nabiz_g`)**: numpy'de sentezlenen yuvarlak, tam armonik vuruş (en çok 6 kısmi ses, ≤ 520 Hz, 5. armonik
   bastırılmış, 70 – 250 Hz'e ağırlıklı). Org değil: sürdürülmez, her nota söner (zaman sabiti 0,11 – 0,55 s). Gövdenin her
   kısmi sesi, nota başında mikste o frekansta ne varsa onunla **aynı fazda** başlatılır (tek frekanslı izdüşümle ölçülür).
   Sıkıştırıcı ya da "ducking" yok. Amaç, A3'ün sürdürülen bas katmanlarıyla iptalleşmemesi; ölçülen sonuç çoğu notada
   böyle, **her notada değil** (bölüm 4 ve zayıflık 3).

Akort: kökler eşit tamperaman (A3'ün bas katmanlarıyla aynı), akorun beşlisi kökün tam 3/2 katı (A3'ün K4 sinüsleriyle
aynı perde; eşit tamperamanlı beşliden 1,96 sent yüksek). Yeni sesin kuru sinyali mono ve ortada. Varışta çizgi Mi2 + Mi3'e iner
(cello marcato + sentez gövde), akorla tutulur ve 58,85 s'de yaylılarla birlikte bırakır. Timpani, pizzicato, davul
**eklenmedi**.

### 3.2 Bas notası, ölçü ölçü

Nota adları: C# = Do diyez, D# = Re diyez, E = Mi, F# = Fa diyez, G# = Sol diyez, A = La, B = Si. "X+Y" = aynı anda iki ses:
ilki ana ses; ikincisi 1 – 3. ölçülerde −3,5 dB, 18. ölçüden sonra −5,5 dB (üst ses ana ses, alt oktav ağırlık).
Ölçü 2,5 s; n. ölçü (n−1)·2,5 s'de başlar. Parantez içi: onaltılık notalar.

| Ölçü | Akor | Başlangıç | Notalar (sırayla) |
|---|---|---|---|
| 1 | C#m | 1 (birlik) | C#2+C#3 |
| 2 | C#m | 1 | C#3+C#2 |
| 3 | C#m | 1 | C#3+C#2 |
| 4 | A | 1 | A2 |
| 5 | A | 1 | A2 |
| 6 | E | 2 (ikilik) | E2 · B2 |
| 7 | E | 2 | E2 · E3 |
| 8 | B | 2 | B2 · B2 |
| 9 | B | 2 | B2 · F#3 |
| 10 | C#m | 4 (dörtlük) | C#2 · G#2 · C#3 · G#2 |
| 11 | C#m | 4 | C#2 · G#2 · C#3 · B2 |
| 12 | A | 4 | A2 · E3 · A2 · E3 |
| 13 | A | 4 | A2 · A3 · E3 · E3 |
| 14 | E | 8 (sekizlik) | E2 B2 E3 B2 · E2 B2 E3 B2 |
| 15 | E | 8 | E2 B2 E3 B2 · E2 B2 E3 B3 |
| 16 | B | 8 | B2 F#3 B3 F#3 · B2 F#3 B3 F#3 |
| 17 | B | 8 | B2 F#3 B3 F#3 · B2 F#3 B3 F#3 |
| 18 | C#m | 8 | C#3+C#2 G#3 C#4 G#3 · C#3+C#2 C#3 B2 E3 |
| 19 | A | 8 | A3+A2 E3 A3 E3 · E3+A2 A2 E3 F#3 |
| 20 | E/G# | 8 | G#3+G#2 B3 E3 B3 · G#3+G#2 B3 E3 G#3 |
| 21 | B | 9 (7 sekizlik + 2 onaltılık) | B3+B2 F#3 B3 F#3 · B3+B2 B2 F#3 (B3 C#4) |
| 22 | A | 10 (6 sekizlik + 4 onaltılık) | A3+A2 E3 A3 E3 · A3+A2 E3 (A3 B3 C#4 E4) |
| 23 | Bsus4 → B | 12 (4 sekizlik + 8 onaltılık) | B3+B2 F#3 B3 E4 · (B2 F#3 B3 D#4 F#3 B3 D#4 F#4) |
| varış (57,5 s) | E | akorla tutulur | E2 + E3 (58,85 s'de yaylılarla bırakır) |

Vurgu: ölçü başı en güçlü, 3. vuruş −1 dB, 2. ve 4. vuruş −2 dB, vuruş dışı sekizlik −5,5 dB, onaltılık −7 dB.
18 – 22. ölçülerde ölçünün sonu bir sonraki akora kresendo ile tırmanır (−5,5 / −2 / −4,5 / −3,5 / −2,5 dB). 23. ölçüde bütün
koşu kresendo yapar (ölçü boyunca −2 → +1 dB), zayıf notalar daha az geri çekilir. Ölçülen vurgu derinliği (denetim; vuruş
üstü ile vuruş dışı notaların kanal seviyesi farkı): 5,4 dB (14 – 17), 3,9 dB (18 – 21), 5,1 dB (22).

Nota denetimi (veri üzerinden; `olc_bas.py` ve denetimin `m7` betiği):
- Toplam **116 başlangıç**; ölçü başına 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 4, 8, 8, 8, 8, 8, 8, 8, 9, 10, 12.
  Ölçünün en tiz notası 18 – 23. ölçülerde: Do#4, La3, Si3, Do#4, Mi4, Fa#4.
- 150 Hz altında kök / beşli / oktav olmayan dört nota var: 11. ölçü 4. vuruş **Si2** (123 Hz, bir dörtlük; C#m üzerinde küçük
  yedili), 18. ölçü 4. vuruş Si2 (sekizlik), 20. ölçü 1. ve 3. vuruş **Sol#2** (104 Hz). Si2 seçilen kaydın kendi geçiş
  notası (Do#3 – Si2 – La2), Sol#2 seçilen kaydın o ölçüdeki kendi bas notası (E/G# çevrimi); yeni ses bunları çiftliyor.
- Akor dışı sesler: yukarıdaki iki Si2 (ikisi de 4. vuruşun üstünde; denetimin betiği bunları "güçlü vuruşta akor dışı"
  sayıyor, bestecinin betiği yalnız 1. ve 3. vuruşu güçlü saydığı için saymıyor), 19. ölçünün son sekizliği Fa#3, 21. ölçünün
  son onaltılığı Do#4, 22. ölçüde onaltılık Si3. Başka yok.
- Tema ile paralel oktav / beşli: **yok** (iki betik de). Benzer hareketle varılan (gizli) beşli / oktav: bestecinin betiği
  6 an sayıyor (17,5 s, 29,375 s, 31,25 s, 37,5 s, 50,0 s beşli; 45,0 s oktav), denetimin betiği 5.
- Çizgi adım adım değil, arpej gibi: 115 aralığın 8'i adım (1 – 2 yarım ses), 80'i dörtlü / beşli; beşliden büyük sıçrama 9.

### 3.3 Kademe planı (ölçülen değerlerle)

Kanal RMS: yeni sesin kendi kanalı, master öncesi. "Nabız − miks": yeni sesin K-ağırlıklı seviyesi eksi bütün miksin seviyesi
(LU). Merkez: kanalın spektral ağırlık merkezi. (Bestecinin betiği; denetimin aynı tablodaki okuması nabız − miks için
−20,2 / −18,8 / −13,4 / −10,8 / −8,1 / −5,2 / −4,8 LU.)

| Kademe | Ölçü (süre) | Başlangıç / ölçü | Ne büyüyor | Kanal RMS (dB) | Nabız − miks (LU) | Merkez (Hz) | Parlaklık parametresi |
|---|---|---|---|---|---|---|---|
| 0 | 1 (0 – 2,5 s) | 1 | tek, derin, yumuşak vuruş | −41,7 | −20,0 | 164 | 0,00 |
| A | 2 – 5 (2,5 – 12,5 s) | 1 | sakin kalp atışı | −35,4 | −18,6 | 220 | 0,12 – 0,14 |
| B | 6 – 9 (12,5 – 22,5 s) | 2 | ikilikler, kök → beşli / oktav | −27,9 | −13,3 | 245 | 0,16 – 0,22 |
| C | 10 – 13 (22,5 – 32,5 s) | 4 | her vuruşta bir nota | −22,1 | −10,4 | 264 | 0,42 – 0,50 |
| D | 14 – 17 (32,5 – 42,5 s) | 8 | "gün doğumu": kök – beşli – oktav sekizlikleri | −16,2 | −7,7 | 296 | 0,58 – 0,62 |
| E | 18 – 21 (42,5 – 52,5 s) | 8, 8, 8, 9 | vuruşlarda oktav çifti, tırmanan auftaktlar | −11,3 | −4,7 | 321 | 0,89 – 0,92 |
| F | 22 – 23 (52,5 – 57,5 s) | 10, 12 | Fa#4'e çıkan doruk, onaltılık koşu, kresendo | −9,9 | −4,2 | 348 | 0,94 – 0,97 |
| varış | 57,5 s | – | Mi2 + Mi3, akorla iner ve durur | – | – | – | – |

Kademe adımları (kanal RMS): +6,3 / +7,4 / +5,8 / +5,9 / +5,0 / **+1,3** dB (son adım küçük). Ölçü ölçü kanal RMS (dB), 1 → 23:
−41,6 −36,4 −36,4 −34,9 −34,2 −30,2 −27,7 −27,8 −26,7 −22,9 −22,7 −22,2 −20,9 −17,7 −17,4 −15,4 −15,0 −12,0 −11,7 −11,0
−10,5 −9,9 −10,0 (8. ölçü 7.'den 0,1 dB, 23. ölçü 22.'den 0,07 dB düşük; ötekilerde her ölçü öncekine eşit ya da yüksek).
Ölçü ölçü merkez (Hz): 164 222 225 222 224 224 250 256 249 260 269 252 276 271 282 309 309 300 302 315 351 338 354
(kademe ortalaması her kademede artıyor; ölçü ölçü tekdüze değil: 18. ölçü 17.'nin, 22. ölçü 21.'nin altında).

Yeni sesin mikse kattığı (denetim; master öncesi, sesli miks eksi sessiz miks): tam bantta +0,02 / +0,14 / +0,49 / +0,63 /
+1,17 / +1,62 / +1,64 LU (1 / 2 – 5 / 6 – 9 / 10 – 13 / 14 – 17 / 18 – 21 / 22 – 23); 150 Hz üstünde −0,01 / +0,08 / +0,29 / +0,45 /
**+1,01 / +1,53 / +1,73** LU. Yani ses 14. ölçüden itibaren küçük hoparlörde de ölçülebilir bir katkı yapıyor; ilk 13
ölçüde katkısı 150 Hz üstünde yarım LU'nun altında.

## 4. Yeni ses için kabul ölçümleri

| Ölçüt | Hedef | Ölçülen (teslim dosyası) | Durum |
|---|---|---|---|
| Ölçü başına başlangıç, kademe kademe | 1, 1, 2, 4, 8, 8+, … | 1 / 1 / 2 / 4 / 8 / 8 – 9 / 10 – 12. Kanalda bestecinin dedektörü 116 notanın 116'sını aynı sayılarla buluyor; denetimin kör dedektörü 116'sını ve bir fazladan başlangıç (46,32 s) buluyor | tamam (D → E'de sayı aynı; artan şey oktav çifti, ses bölgesi ve seviye) |
| Yeni sesin kısa süreli seviye artışı, ölçü 2 – 5 → 22 – 23 | ≥ 12 dB | **+25,8 dB** (K-ağırlıklı, 3 s) / +25,4 dB RMS; denetimin okuması 23,6 LU | tamam |
| Kademeden kademeye tekdüze | evet | seviye ve merkez her kademede artıyor; son adım +1,3 dB | tamam (son adım küçük) |
| 60 – 250 Hz modülasyonu doğru kademede | 1,6 Hz dörtlükte, 3,2 Hz sekizlikte belirir | kanalda: 0,4 Hz 1,28 (2 – 5); 0,8 Hz 0,85 (6 – 9); 1,6 Hz 0,58 (10 – 13; önceki kademede 0,44); 3,2 Hz 0,46 / 0,45 / 0,31 (14 – 17 / 18 – 21 / 22 – 23); 6,4 Hz 0,19 (22 – 23). **Mikste** 1,6 Hz ölçü 10 – 13: 0,135 (A3 0,104); 3,2 Hz: 0,146 / 0,211 / 0,115 (A3 0,030 / 0,037 / 0,033); 6,4 Hz ölçü 22 – 23: 0,095 (A3 0,032) | tamam; son kademede 3,2 Hz endeksi bir öncekinden düşük (enerji onaltılıklara kayıyor) |
| Parlaklık kademe kademe artıyor | evet | 164 / 220 / 245 / 264 / 296 / 321 / 348 Hz | tamam (kademe ortalamasında; ölçü ölçü değil) |
| Başlangıçlar ızgarada | ≤ 3 ms | ilk sıfır olmayan örnek ızgaradan en çok 0,021 ms sonra; önceki nota her ızgara noktasından önceki 3 ms'de tam susmuş. −40 dB noktası ortanca 2,1 ms, en çok 4,9 ms (116 notanın 23'ünde > 3 ms). Yumuşak atak yüzünden %10 noktası ortanca 5,1 ms, %50 noktası ortanca 11,8 ms (en çok 24,6), 10 – 90 atak ortanca 20,5 ms (8,2 – 43,0) | kısmen: başlangıç tam ızgarada, ama seviyenin oturması 10 ms dolayında geride |
| Telefon benzetimi (150 – 900 Hz), ölçü 10'dan itibaren | desen bulunuyor | bestecinin dedektörünün bulduğu nota: 16/16 (10 – 13), **25/32** (14 – 17), **30/33** (18 – 21), **19/22** (22 – 23); daha önce 1/1, 4/4, 8/8. Atakta nabız eksi geri kalan her şey: −9,9 / −4,2 / −0,5 / +2,1 dB. Denetim: nabzın miks başlangıcına kattığı ek yükseliş ortanca +0,4 / +1,9 / +1,9 / +3,3 dB; 1 dB'den fazla katan nota 3/16, 22/32, 24/33, 19/22 | kısmen: 14. ölçüden itibaren var; 10 – 13'te telefonda neredeyse katkısı yok; her nota bulunmuyor |
| Genel yükseliş, ölçü 2 – 5 → 20 – 23 | ≥ 10 dB | +11,72 dB (A3 +11,80); denetim +11,74 (A3 +11,82) | tamam |
| Ölçüden ölçüye en büyük düşüş | ≤ 0,5 dB | 0,28 dB (3. ölçü; A3 0,04) | tamam |
| 120 Hz altı mono, faz uyumlu | evet | 120 Hz altı sol/sağ korelasyonu 0,9992 (A3 0,9989); denetim: montaj 0,9990, varış 0,9997 | tamam |
| Sürdürülen baslarla birlikte yaşama | iptal yok | 116 notanın **114'ünde** temel frekansta miks artıyor (ortanca +14,4 dB, alt %5 +3,5 dB); **2'sinde azalıyor**: 22. ölçü 4. vuruş La3 (−12,6 dB) ve 13. ölçü 2. vuruş La3 (−7,0 dB). 60 – 250 Hz bandı 114 notada artıyor (ortanca +2,3 dB), 2'sinde azalıyor (en çok −0,8 dB). Denetimin çerçeve çerçeve sınaması (kuru kanallar; temel ve 2. kısmi ses, 260 Hz altı): çerçevelerin %93'ünde nabız miksi > 1 dB yükseltiyor, **%5,1'inde > 1 dB, %4,2'sinde > 3 dB düşürüyor**; nota boyunca 1. – 3. kısmi seslerde %12,0 / %7,3 | **tam tutmadı** (zayıflık 3) |
| Pompalama | yok | sıkıştırıcı yok; 25 – 60 Hz bandının 1,6 / 3,2 Hz modülasyonu 0,024 / 0,018 (A3 0,024 / 0,017): derin sinüsler nabızla sallanmıyor | tamam |
| Varış en büyük, en derin an | evet | dosyanın en yüksek anlık seviyesi varışta: −9,98 LUFS (57,75 s; montajın en yükseği −10,56, 52,56 s). Varışın ilk 1,5 s'sinde anlık seviye 23. ölçüye göre −0,4 … +1,8 dB (sınır +3); 20 – 60 Hz varışta 23. ölçüden +8,8 dB | tamam |
| 60 – 250 Hz payı, ölçü 20 – 23 | %25 – 32 | %31,8 (A3 %25,2) | tamam, üst kenarda |
| 20 – 60 Hz payı, ölçü 20 – 23 | %6 – 10 | %6,1 (A3 %8,9) | tamam, alt kenarda |

## 5. Zorunlu onarımlar: önce (A3) / sonra (A4, teslim dosyası)

### M1 — motorun synth tuşunda "seviye piyangosu"

Neden: her nota ±2,5 sent aralı iki osilatör ve bağımsız rastgele başlangıç fazıydı; notaların seviyesi rastgeleydi.
Yapılan: osilatörler tek perdede; tuşun her kısmi sesi **aynı notanın arp + piyano örneğinin fazına hizalı** başlar. Uyumlu
toplam daha yüksek çıktığı için tuşun seviyesi indirildi.

| Ölçü | A3 | A4 |
|---|---|---|
| Synth tuş nota seviyesi yayılımı (std, dB): vuruş / çift onaltılık / tek onaltılık, ölçü 2 – 13 | 3,43 / 2,02 / 3,17 | **1,73 / 1,14 / 1,32** |
| Aynı perde + aynı ölçü içi konum (ölçü 2 – 9): ortanca std / en kötü aralık (denetim) | 2,97 dB / 16,6 dB | 0,67 dB / 5,2 dB |
| Ölçü içinde vuruşların seviye yayılımı (dB), ölçü 2, 3, 4, 5 | 4,5 / 4,9 / 4,0 / 4,4 | 3,3 / 2,1 / 2,6 / 2,9 |
| En güçlü vuruş, ölçü 2, 3, 4, 5 | 2., 3., 1., 3. | **1., 1., 1., 1.** |
| Ölçü başının en güçlü vuruş olduğu ölçü sayısı, ölçü 2 – 23 (denetim) | 22'de 5 | 22'de 14 |
| Anlık LUFS aralığı, ölçü 2 – 5 (dB) | 9,74 | 7,43 (inceleme hedefi ≤ 4: **tutmadı**; %5 – 95 aralığı 3,99, A3'te 7,60) |
| Anlık LUFS std, ölçü 2 – 5 | 2,27 | 1,25 |

Durum: neden giderildi; 2 – 5. ölçülerde ölçü başı en güçlü vuruş. Anlık aralık hedefi tutmadı: kalan 7,4 dB'in uçları bestenin
kendisinden (ölçü başı vurgusu, akor değişimi) ve yeni sesin sönen kalp atışından geliyor.

### M2 — sinüse yakın açılış

Yapılan: açılışta motorun gerçek tel örnekleri (arp, yumuşak piyano) öne alındı ve süzgeçleri açıldı, synth tuş geri çekildi;
1. ölçü yuvarlak tuşla başlar, gerçek teller ölçü içinde gelir; açılışta motor hafifçe iki yana yayıldı.

| Ölçü 2 – 5 | A3 | A4 |
|---|---|---|
| Synth tuşun ses yüksekliği payı | %66,8 | **%27,7** (hâlâ en büyük tek katman) |
| Örnek katmanlarının payı | %13,4 | %25,2 |
| 1,2 kHz üstü enerji payı | %0,27 | %1,12; denetimin yöntemiyle %1,20 (inceleme hedefi %1,5 – 3: **altında**) |
| 2 – 6 kHz payı | %0,023 | %0,141 |
| Spektral ağırlık merkezi | 538 Hz | 626 Hz (hedef 500 – 900) |
| Pürüzlülük, ölçü 2 – 5 | 0,0232 | 0,0268 |
| Pürüzlülük, 1. ölçü | 0,0141 | 0,0158 (reddedilen A yorumu 0,0151: **üstünde**). Denetimin kestiricisiyle 0,0188 / A3 0,0164 / A 0,0186 (inceleme hedefi ≤ 0,019) |

Durum: açılış artık yalnız sinüse yakın tuş değil; parlaklık hedefinin altında bıraktık, çünkü her artış açılışın
pürüzlülüğünü yükseltiyor ve müşterinin ilk şikâyeti "kulak tırmalaması"ydı. Pürüzlülük yine de A3'ün üstünde (zayıflık 5).

### M3 — karanlık varış, zayıf Mi6

Yapılan: varışta üst yaylılar ve parlak ped öne, tutuş katmanında 1 – 2 kHz açık; Mi6 tek osilatörle (dalgalanmasın) ve parlak
piyano pırıltısıyla (Sol#5, Si5, Mi6) güçlendi; Mi1 sinüsü geri çekildi; yeni sesin iniş notasına (Mi2 + Mi3) sentez gövdesi
eklendi.

| Varışın ilk 0,5 s'si eksi 23. ölçü (dB) | A3 | A4 |
|---|---|---|
| 20 – 60 Hz | +10,1 | +8,8 |
| 60 – 250 Hz | −1,6 | +0,4 |
| 250 – 500 Hz | +5,0 | −0,1 |
| 1 – 2 kHz | −6,4 | **+1,0** (hedef ±1,5) |
| 2 – 6 kHz | −6,7 | +0,8 |
| 6 – 20 kHz | −14,1 | −3,8 |
| Mi6 varışta (A4'te 23. ölçüde Mi6 −22,4, Re#6 −22,3 dB) | −25,3 dB | **−18,1 dB** |
| Mi6'nın tutuş boyunca dalgalanması (denetim, tepeden tepeye) | 12,5 dB | 5,3 dB |
| Sol#5 / Sol#4 | −18,2 / −31,0 dB | −16,7 / −28,8 dB |
| Mi4 ve Si4 | −15,5 / −13,4 (beşli kökten güçlü) | −17,6 / −18,2 (kök beşliden güçlü) |
| Varış ağırlık merkezi | 861 Hz | 1313 Hz (23. ölçü 1562 Hz) |
| Varışta 2 – 6 kHz payı | %0,71 | %3,79 (sınır %6) |
| Varışta 20 – 60 Hz payı | %28,5 | %17,3 |
| Kroma: Mi + Sol# + Si payı (besteci / denetim) | %91,9 / %98,1 | %88,8 / %97,4 |
| Varış bölümü ses yüksekliği | −12,19 LUFS | −12,27 LUFS |
| Varış pürüzlülüğü | 0,0428 | 0,0468 |

Durum: varış artık kararmıyor; çözülme notası (Mi6) 23. ölçüdeki Mi6 / Re#6'dan 4 dB güçlü ve daha az dalgalanıyor. Bedeli:
varış seçilen kayıttakinden parlak, derin payı küçük, pürüzlülüğü biraz yüksek (zayıflık 7).

### Ucuz ve güvenli "düzeltilse iyi olur" maddeleri

| Madde | Yapılan | A3 → A4 |
|---|---|---|
| Varış akorunun uçurum gibi kesilmesi (org imzası) | katmanlar sırayla bırakır: hale 58,40 s, yaylılar ve nabız notası 58,85 s, kornolar 59,00 s, kontrbas ve K3 / K4 sinüsleri 59,12 s; zaman sabiti 0,25 → 0,48 s | 59 s sonrası en dik düşüş 15,6 → **9,0 dB / 250 ms** (hedef ≤ 9: sınırda); kuyruk −60 dBFS'e 64,13 → 63,89 s'de iner; logo öncesi −79,4 dBFS |
| Varışta yeniden kabarma | – | 0,44 → 0,07 dB |
| Kalın 10., 11., 18. ölçüler | sol el yalnız Do#4; kontrbasta Do#3 380 Hz'te süzülü; 18 – 21'de alt oktav kornoları geride | pürüzlülük 0,075 / 0,071 / 0,083 → 0,071 / 0,064 / 0,077 (yeni ses eklenmiş hâliyle) |
| 13. ölçü 3 – 4. vuruş kümesi | bastaki Fa#2 geçiş notası kaldırıldı, hale yalnız 1 – 2. vuruşta | 0,077 → 0,076 |
| İlk 22,5 s neredeyse mono | motor açılışta hafifçe yayıldı | sol/sağ korelasyonu 1. ölçü 0,960 → 0,940, 2 – 5: 0,967 → 0,942, 6 – 9: 0,933 → 0,935 (küçük etki) |
| Son akor ve logo | ara turda denenen değişiklikler geri alındı | A3 ile örnek düzeyinde aynı (korelasyon 1,0000); son akorda seviye dalgalanması 1,8 dB ve 20 – 60 Hz payı %11,5: A3 ile aynı |

Yapılmayanlar (seçilen kaydı değiştirme riski): korno örneğinin değiştirilmesi, 1. ölçünün motor notaları, 13. ölçüde tema
ritmi, timpani, pizzicato.

## 6. Yan yana: A4 (teslim) ile A3 (aynı betikle, aynı yöntemle)

| | A4 | A3 |
|---|---|---|
| Bütünleşik LUFS / gerçek tepe | −16,00 / −1,98 dBFS | −16,00 / −1,98 dBFS |
| En yüksek anlık / kısa süreli seviye | −9,98 LUFS (57,75 s) / −11,50 LUFS | −9,61 LUFS (57,77 s) / −11,41 LUFS |
| Sınırlayıcı en çok / etkin örnek oranı | −1,35 dB / %0,310 | −1,10 dB / %0,075 |
| Yükseliş ölçü 2 – 5 → 20 – 23 | 11,72 dB | 11,80 dB |
| En büyük ölçü düşüşü | 0,28 dB | 0,04 dB |
| 2 – 6 kHz payı, ölçü 20 – 23 (sınır %6) | %2,32 | %3,42 |
| Hava (6 kHz üstü), ölçü 20 – 23 | %0,07 | %0,11 |
| Ağırlık merkezi ölçü 20 – 23 / 2 – 5 | 1348 / 626 Hz | 1486 / 538 Hz |
| 20 – 60 Hz payı, ölçü 20 – 23 (kaba / hassas) | %4,8 / %6,1 | %7,1 / %8,9 |
| 60 – 250 Hz payı, ölçü 20 – 23 (kaba / hassas) | %30,1 / %31,8 | %25,4 / %25,2 |
| 250 – 500 Hz / 500 – 2000 Hz payı, ölçü 20 – 23 | %34,5 / %28,0 | %24,1 / %39,6 |
| "Çamur": 100 – 300 Hz'de Mi majör dizisi dışı enerji payı, ölçü 20 – 23 | 0,131 | 0,158 |
| Montaj sol/sağ korelasyonu | 0,821 | 0,762 |
| 120 Hz altı korelasyon | 0,9992 | 0,9989 |
| Mono toplamda kayıp | −0,41 dB | −0,55 dB |
| Varış anlık − 23. ölçü (en az / en çok) | −0,44 / +1,80 dB | −0,31 / +2,37 dB |
| Kuyruk −60 dBFS | 63,89 s | 64,13 s |
| Kart tepeleri (dBFS) | −24,5 / −24,9 / −25,5 | −24,5 / −25,3 / −25,7 |
| Kart anlık ses yüksekliği (LUFS) | −32,0 / −35,0 / −32,8 | −31,8 / −35,1 / −32,7 |
| Logo notaları ve son akor, anlık (LUFS) | −20,8 / −20,7 / −21,9 / −20,8 / −20,3 | −20,8 / −20,7 / −21,9 / −20,8 / −20,2 |
| Vuruş / vuruş dışı başlangıç gücü oranı | 1,37 | 1,48 |
| Tema eksi eşlik (LU), ölçü 10 – 13 / 14 – 17 / 18 – 23 | **−4,1 / −3,8 / −2,9** | −3,5 / −2,4 / −0,3 |
| Telefonda (150 – 500 Hz) bas kökü: en güçlü / ilk ikide (19 ölçü) | 13 / 16 | 12 / 17 |
| Yüksek frekans tık sayısı (> 15 dB) | 0 | 0 |

Ölçü LUFS (1 → 23):
- A4: −29,3 −24,0 −24,2 −23,9 −23,4 −22,4 −21,8 −21,4 −21,1 −18,9 −18,8 −18,3 −17,8 −15,7 −15,3 −14,9 −14,5 −13,5 −13,1 −12,7 −12,4 −12,1 −11,8
- A3: −29,0 −24,2 −24,2 −24,0 −23,8 −22,0 −21,8 −21,4 −21,0 −19,0 −18,8 −18,3 −17,9 −15,6 −15,4 −15,0 −14,7 −13,7 −13,3 −12,9 −12,6 −12,3 −12,0

Yani yeni ses eklendi ama parçanın ölçü ölçü yüksekliği seçilen kayıtla −0,4 … +0,4 dB içinde aynı: öteki sesler, yeni sese
yer açacak kadar (sabit, ölçü ölçü önceden hesaplanmış bir fader eğrisiyle; komşu ölçüler arasında en çok 0,95 dB) geri
çekildi. Bunun mevcut seslere etkisi (denetim; teslim alanında K-ağırlıklı grup seviyeleri, A4 eksi A3, bölümler
1 / 2 – 5 / 6 – 9 / 10 – 13 / 14 – 17 / 18 – 19 / 20 – 23):

- motor: +0,4 / +0,2 / −0,3 / −0,1 / −0,7 / −0,9 / −1,5 dB (içinde synth tuş −3 … −10 dB, arp ve piyano 2 – 5'te +3,7 … +3,9 dB: M1 / M2)
- pedler: −0,7 / +0,3 / +0,2 / −0,2 / −0,8 / −0,3 / −1,8 dB
- tema (6. ölçüden): −0,3 / −0,5 / −0,9 / −1,0 / −1,3 dB
- A3'ün bas katmanları (6. ölçüden): −0,9 / −1,2 / −1,6 / −2,5 / −2,1 dB
- salon dönüşü: +0,9 / +1,3 / 0,0 / 0,0 / −0,5 / −0,5 / −0,9 dB
- master kazancı A3'e göre −0,30 dB.

Bölüm bölüm (A4 | A3):

| Bölüm | LUFS | Merkez (Hz) | 60 – 250 Hz payı | Pürüzlülük | Sol/sağ korelasyonu |
|---|---|---|---|---|---|
| 1. ölçü | −29,26 / −29,03 | 567 / 483 | 0,012 / 0,002 | 0,0158 / 0,0141 | 0,940 / 0,960 |
| 2 – 5 | −23,89 / −24,06 | 626 / 538 | 0,170 / 0,253 | 0,0268 / 0,0232 | 0,942 / 0,967 |
| 6 – 9 | −21,65 / −21,55 | 522 / 467 | 0,593 / 0,608 | 0,0381 / 0,0337 | 0,935 / 0,933 |
| 10 – 13 | −18,43 / −18,49 | 650 / 664 | 0,424 / 0,404 | 0,0628 / 0,0644 | 0,853 / 0,829 |
| 14 – 17 | −15,08 / −15,18 | 1111 / 1177 | 0,463 / 0,424 | 0,0562 / 0,0524 | 0,840 / 0,795 |
| 18 – 19 | −13,29 / −13,51 | 941 / 986 | 0,349 / 0,256 | 0,0698 / 0,0700 | 0,787 / 0,724 |
| 20 – 23 | −12,24 / −12,46 | 1348 / 1486 | 0,318 / 0,252 | 0,0556 / 0,0548 | 0,793 / 0,702 |
| varış | −12,27 / −12,19 | 1328 / 879 | 0,209 / 0,158 | 0,0468 / 0,0428 | 0,824 / 0,775 |
| kart | −37,48 / −37,36 | 780 / 642 | 0,317 / 0,353 | 0,0257 / 0,0232 | 0,837 / 0,849 |
| logo | −22,60 / −22,56 | 803 / 803 | 0,141 / 0,144 | 0,0189 / 0,0189 | 0,911 / 0,910 |

Pürüzlülük, denetimin kestiricisiyle (85 ms çerçeve), aynı bölüm sırasıyla A4 / A3 oranı: ×1,15, ×1,23, ×1,11, ×0,97, ×1,08,
×1,00, ×1,03, ×1,06, ×1,16, ×1,00; A4 / reddedilen A yorumu: ×1,01, ×0,92, ×0,69, ×0,92, ×0,76, ×0,94, ×0,77, ×0,84, ×0,74,
×0,81. Ölçü ölçü bakınca 1., 2. ve 3. ölçüler A yorumunun üstünde (×1,01 / ×1,19 / ×1,38); 10., 11. ve 18. ölçüler de A'nın
üstünde, ama bu üçünde seçilen kayıt zaten daha yüksekti (A4 / A3 ×0,94 / ×0,92 / ×0,93). Yeni sesin kendi payı (aynı miks,
nabızlı / nabızsız): en çok ×1,11 (1. ve 14. ölçü), 2 – 5. ölçülerde ×1,00.

İşaret zamanları: başlangıçlar betikte tam örnek konumunda. Bestecinin kestiricisiyle ölçülen gecikmeler (ms; A4 | A3):
varış 6,0 | 5,5; kart 2,5 / 3,0 / 0,5 | 1,5 / 1,5 / 1,5; logo 0,5 / 4,5 / 3,0 / 3,0 | aynı; son akor 6,5 | 6,5. (Bunlar
kestiricinin yumuşak atak üzerindeki okumasıdır; notalar yerinden oynamadı. `midi_kontrol.py`: kurulan kanalların ilk sıfır
olmayan örneği işaretten 1 örnek sonra.)

## 7. Ses kaynakları ve lisanslar

| Rol | Kaynak | Ön ayar | Lisans |
|---|---|---|---|
| **Yeni ses, yay katmanı** | GeneralUser GS (`gu.sf2`) | 0:42 "Cello" | GeneralUser GS License v2.0 |
| **Yeni ses, gövde** | numpy'de sentez | – | kendi kodumuz |
| Yaylılar | FluidR3_GM.sf2; GeneralUser GS | 0:48 "Strings"; 0:48 "Fast Strings" | MIT; GU lisansı |
| Kornolar | GeneralUser GS; FluidR3_GM | 0:60, 1:60; 0:60 | GU lisansı; MIT |
| Kontrbas | FluidR3_GM | 0:43 | MIT |
| Arp, yumuşak piyano | GeneralUser GS | 0:46, 0:0 | GU lisansı |
| Parlak piyano pırıltısı | FluidR3_GM | 0:0 | MIT |
| Varıştaki tek yumuşak bas davulu vuruşu (A3'te vardı) | VSCO-2-CE `BDrumNewhit_v3_rr1_Sum.wav` (`kaynak/`) | – | CC0 1.0 |
| Pedler, tuş gövdeleri, bas sinüsleri, derin vuruş | numpy'de sentez | – | kendi kodumuz |

Üç dış dosya, bu makinede bakılıp doğrulanan hâliyle:

| Dosya | Boyut / md5 | Lisans ve nerede doğrulandı | Kaynak |
|---|---|---|---|
| `FluidR3_GM.sf2` (`/usr/share/sounds/sf2/`) | 148 398 306 bayt / `af289497caf8c76d97fdc67ec8409f05` | MIT. Dosyanın kendi INFO alanında "Licensed under the MIT License" yazıyor; tam metin `/usr/share/doc/fluid-soundfont-gm/copyright` dosyasında. © Frank Wen 2000 – 2002, 2008; Toby Smithe 2008 | Ubuntu paketi `fluid-soundfont-gm` 3.1-5.3 (`apt install fluid-soundfont-gm`) |
| `gu.sf2` (çalışma alanında `sf/gu.sf2`) | 32 319 396 bayt / `bfe69fe5b2702ef7c12c44bd0d34f8f1` | Dosyanın INFO alanına göre "GeneralUser GS 2.0.3 **BETA**", S. Christian Collins, 15.10.2024; lisans metni ("GeneralUser GS License v2.0": müzik yapımında, ticari işler dahil, kısıtsız kullanım) INFO / ICMT alanında gömülü. **Diskte ayrı bir lisans dosyası yok.** | INFO alanındaki adres: yazarın sitesi (schristiancollins.com). **Bu makineye hangi adresten indirildiği kayıtlı değil; doğrulanamadı.** |
| `kaynak/BDrumNewhit_v3_rr1_Sum.wav` | 367 124 bayt / `eadf241dd061a61d335b08d7499df53e` (44,1 kHz, 16 bit, stereo) | CC0 1.0 Universal: `kaynak/LICENSE` (6 555 bayt; VSCO-2-CE deposunun LICENSE dosyasıyla bayt bayt aynı) | VS Chamber Orchestra: Community Edition, github.com/sgossner/VSCO-2-CE (`Percussion/`) |

Bu işte ağ kullanılmadı; ücretli hizmet ya da yapay zekâ müzik üreticisi kullanılmadı; yeni ses kaynağı indirilmedi (Cello
örneği A3'ün zaten kullandığı ses bankasında). Lisans çekincesi A3'teki gibi: GeneralUser GS'in yazarı lisans metninde her
örneğin kökeninden tam emin olamadığını söylüyor; yalnız MIT / CC0 gereken bir yayında GU örnekleri (yeni cello dahil)
değiştirilmelidir, bu da yeni bir kayıt demektir.

## 8. Nasıl bu hâle geldi (kısa günlük)

Ara durumların sayıları teslim dosyasını anlatmadığı için burada verilmedi; ayrıntılı kayıt `DURUM.md` ve `_is/` altında.

1. **Besteci turları 1 – 9**: yeni ses veri olarak yazıldı, cello örnekleri tek tek ölçülerek seçildi, M1 / M2 / M3 ve ucuz
   maddeler işlendi; her turda çiz – ölç – düzelt (24 tam çizim, 8 seviye ayarı koşusu). Tur 9 dosyası (md5 `659e9562…`)
   bağımsız denetime gitti. Kayıt: `_is/bestele_it*.py`, `_is/r*.log`, `_is/o*.log`, `_is/kal*.log`.
2. **Bağımsız denetim** (kimse dinlemedi; kendi betikleri: `_qa/`): dört zorunlu, altı olası madde.
3. **Bitiriş turu** (15 yama; kayıt `_is/bitiris_turu/`): denetimin maddeleri işlendi ve denetimin kendi betikleriyle ölçüldü.
   Müşteriye gönderilen dosya bu turun sonucudur. Denetimin tur 9 okuması → teslim dosyası:

| Madde | Yapılan | Tur 9 → teslim |
|---|---|---|
| Zorunlu 1: yeni ses gövdenin üstünde izlenmiyor | cello katmanı her notanın 1. – 4. armoniğini taşır; yay katmanı +5 → +15 dB | 150 Hz üstünde mikse kattığı +0,40 / +0,37 / +0,49 → +1,01 / +1,53 / +1,73 LU (14 – 17 / 18 – 21 / 22 – 23); telefon bandında başlangıç kazancı ortanca +1,9 / +1,9 / +3,3 dB (hedef +2: iki kademede 0,1 dB eksik) |
| Zorunlu 2: varışta Mi6 dalgalı, 1 – 2 kHz fazla | Mi6 tek osilatör | Mi6 dalgalanması 16 – 17 → 5,3 dB; varışta 1 – 2 kHz payı %20 → %10 |
| Zorunlu 3: varışta alt-orta boşalıyor | iniş notasına sentez gövdesi (Mi2 + Mi3), varış kontrbası öne | varışta 60 – 250 Hz, 23. ölçüye göre −4,5 → −0,7 dB; Mi2 −27,6 → −20,4 dB |
| Zorunlu 4: 18. ölçüde düşüş | 18. ölçü yeniden yazıldı | bileşik gösterge 18. ölçüde −0,58 → −0,02 (hâlâ artmıyor) |
| Olası a: son ölçüler tırmanmıyor | 21 – 23'te başlangıç 9 – 10 – 12, en tiz nota Do#4 – Mi4 – Fa#4 | nabız merkezi 20 – 23: 316 / 347 / 339 / 353 Hz |
| Olası b: vurgu derinliği | vuruş dışı notalar daha geride | 1,7 / 2,8 / 1,1 → 5,4 / 3,9 / 5,1 dB |
| Olası c: yeni sesin pürüz payı | 5. ve üstü armonikler süzüldü, çiftler saf oktav | nabızlı / nabızsız oran en çok 1,20 → 1,11 |
| Olası d: 1. ölçü pürüzü | 1. ölçü yuvarlak tuşla başlar | 0,0247 → 0,0188 (hedef ≤ 0,019) |
| Olası e: ana seviye eğrisi | A3'ün ölçü ölçü yükselişine kalibre | adımlar ≤ 0,95 dB; ölçü yüksekliği A3'ten −0,4 … +0,4 dB |
| Olası f: son akor, kart, logo | A3 değerlerine döndürüldü | son akor ve logo A3 ile aynı; kartlar 0,2 dB içinde |

4. **Kapanış** (ses değişmedi): `bestele.py` taşınabilir yapıldı ve başlığı güncellendi; boş ve dolu önbellekten aynı md5
   yeniden kanıtlandı; bütün ölçümler teslim dosyasında yeniden koşuldu; bu rapor yeniden yazıldı; geçici dosyalar silindi.

## 9. Dürüst zayıflıklar

1. **Kimse duymadı.** "Motive edici" bir ölçüm değil; ölçtüğümüz şey yoğunlaşan ritim, yükselen seviye, açılan tını ve
   kesmelere oturan başlangıçlardır. Bunların toplamının kulakta "aşırı motive edici" olup olmadığını bilmiyoruz. Yeni sesin
   "davul gibi" ya da "rock bası gibi" algılanıp algılanmadığını da ölçemiyoruz: ölçtüğümüz yalnızca 40 – 400 Hz bandında
   vurmalı payın %7,7'den %8,5'e (14 – 23. ölçüler) ve alt bandın en hızlı yükselişinin 18 – 21. ölçülerde 7,6'dan 9,4 dB / 10 ms'ye
   çıktığıdır.
2. **Okuma belirsizliği**: müşteri tek bir pedal nota ya da logonun altında da süren bir bas istemiş olabilir (bölüm 1).
3. **Sürdürülen baslarla iptalsizlik tam değil.** 116 notanın 2'si kendi temel frekansında miksi azaltıyor (22. ölçü
   4. vuruş La3 −12,6 dB; 13. ölçü 2. vuruş La3 −7,0 dB). Çerçeve çerçeve bakınca nabzın etkili olduğu çerçevelerin %5,1'inde
   miks 1 dB'den, %4,2'sinde 3 dB'den fazla düşüyor (en kötü yer 13. ölçüdeki La3); nota boyunca ilk üç kısmi seste bu oranlar
   %12,0 ve %7,3. Faz hizalaması notanın başında, miksin tamamına göre yapılıyor: yalnız sürdürülen alt katmanlara göre
   ölçünce 82 notanın 18'inde faz farkı 90°'nin üstünde. Uzun notalarda (1 – 9. ölçü) 60 – 250 Hz bandında nota boyunca en kötü
   değişim −0,8 dB (9. ölçü): küçük. Sonuç: bas bazı notalarda beklenenden zayıf çıkıyor; yeni sesin bas bandındaki
   nota-nota seviye yayılımı bazı ölçülerde A3'ün aynı yerlerindekinden büyük (ör. 20. ölçü 11,1 dB / A3 4,4 dB; bunun bir
   bölümü yazılı vurgu).
4. **Telefonda (150 Hz üstü) her nota bulunmuyor.** 10 – 13. ölçülerde yeni sesin başlangıçlara katkısı ortanca +0,4 dB
   (16 notanın 3'ü 1 dB'den fazla katıyor): küçük hoparlörde kademe C büyük olasılıkla fark edilmez. Sonraki kademelerde
   dedektör 25/32, 30/33, 19/22 nota buluyor; denetimin +2 dB hedefi iki kademede 0,1 dB eksik.
5. **Pürüzlülük seçilen kayıttan çoğu bölümde yüksek.** Bestecinin kestiricisiyle 1. ölçü 0,0158 / 0,0141, 2 – 5: 0,0268 /
   0,0232, 6 – 9: 0,0381 / 0,0337, 14 – 17: 0,0562 / 0,0524, varış 0,0468 / 0,0428, kart 0,0257 / 0,0232 (10 – 13'te daha
   düşük, 18 – 19'da ve logoda eşit). Denetimin kestiricisiyle en büyük farklar açılışta (×1,15 ve ×1,23) ve kartlarda
   (×1,16); **1 – 3. ölçüler reddedilen A yorumunun da üstünde** (×1,01 / ×1,19 / ×1,38). Açılıştaki artışın kaynağı yeni ses
   değil, M2'nin öne aldığı gerçek tel örnekleri. Müşterinin ilk şikâyeti tırmalama olduğu için en dikkat edilecek nokta bu.
   Varışta 600 Hz altı pürüzlülük A3'ün ×1,17'si.
6. **M1 ve M2 hedefleri tutmadı**: anlık LUFS aralığı 7,43 dB (hedef ≤ 4), 1,2 kHz üstü pay %1,12 (hedef %1,5 – 3).
7. **Varış seçilen kayıttakinden farklı tınlıyor**: daha parlak (merkez 1313 / 861 Hz; 2 – 6 kHz payı %3,79 / %0,71), derin
   payı küçük (20 – 60 Hz %17,3 / %28,5), en yüksek anlık seviyesi 0,4 dB düşük (−9,98 / −9,61 LUFS), bestecinin kestiricisiyle
   akor seslerinin payı biraz düşük (%88,8 / %91,9). İnceleme bunu istedi; ama müşteri koyu varışı olan kaydı seçmişti.
8. **Tema seçilen kayıttakinden daha geride.** Tema eksi eşlik: 10 – 13'te −4,1 LU (A3 −3,5), 14 – 17'de −3,8 (A3 −2,4),
   **18 – 23'te −2,9 LU (A3 −0,3)**; 150 Hz üstünde 18 – 23'te −2,0 LU (A3 +1,1). Yani son altı ölçüde tema eşliğe göre
   2,6 LU daha geride: yeni ses eşliğe enerji ekliyor, tema kanalları da 0,3 – 1,3 dB kısıldı. Seçilen kaydın dengesindeki en
   büyük değişiklik bu.
9. **Öteki sesler yerinden oynadı.** Ölçü yüksekliği aynı kalsın diye mevcut sesler sabit bir fader eğrisiyle kısıldı:
   A3'ün bas katmanları 0,9 – 2,5 dB, pedler son ölçülerde 1,8 dB, tema 0,3 – 1,3 dB geride; açılışta arp ve piyano 3,7 – 3,9 dB
   önde, synth tuş 3 – 10 dB geride (M1 / M2). Sıkıştırıcı değil, ama seçilen kaydın iç dengesi birebir değil.
10. **Tını dengesi son ölçülerde kaydı**: 60 – 250 Hz payı %31,8 (hedefin üst kenarı; A3 %25,2), 250 – 500 Hz %34,5 (A3 %24,1),
    500 – 2000 Hz %28,0 (A3 %39,6), 2 – 6 kHz %2,32 (A3 %3,42), 20 – 60 Hz %6,1 (A3 %8,9), merkez 1348 / 1486 Hz. Son ölçüler
    seçilen kayda göre alt-ortada daha dolu, üst-ortada ve en altta daha az enerjili. Küçük ya da boğuk odalarda "kalın"
    gelebilir.
11. **Kademelerin her adımı eşit belirgin değil**: son kademe adımı yalnız +1,3 dB; D → E'de başlangıç sayısı aynı (8). "Son
    sekiz ölçünün her biri bir adım" koşulu başlangıç sayısında ve miks yüksekliğinde tutuyor; yeni sesin seviyesinde (23. ölçü
    22.'nin 0,07 dB altında), parlaklığında (18. ve 22. ölçüler bir öncekinin altında) ve alt bandın ritmik modülasyonunda
    tutmuyor. Denetimin bileşik göstergesi 4., 6. ve (çok az) 18. ölçülerde düşüyor.
12. **Çizgi adım adım değil; akor dışı ve gizli aralıklar var**: 115 aralığın 8'i adım, 9 sıçrama beşliden büyük. C#m
    üzerinde Si2 (123 Hz, küçük yedili) 11. ölçüde bir tam vuruş, 18. ölçüde bir sekizlik boyunca 4. vuruşun üstünde; 20. ölçüde
    Sol#2 (104 Hz). Tema ile 5 – 6 yerde benzer hareketle varılan beşli / oktav var (paralel yok).
13. **Yeni sesin içinde vuru**: çift seslerde kanal zarfının 8 – 16 Hz'deki dalgalanması 2,9 – 4,9 dB (tepeden tepeye); tek
    notalarda da ortanca 3,3 dB olduğu için çoğu çiftte ek bir vuru ölçülmedi. İstisna: 19. ölçü 3. vuruştaki Mi3 + La2 çifti,
    6,9 dB. Saf beşliler, parçanın başka yerlerindeki eşit tamperamanlı beşlilerle 0,12 – 0,21 Hz'lik çok yavaş vuru yapar.
14. **Örnek gerçekçiliği**: kısa notalar sürdürülen bir General MIDI cello örneğinden kesiliyor, kayıtlı bir spiccato değil;
    alt oktav sentez. Eğitimli bir kulak "örnek / synth bas" diyebilir.
15. **Başlangıçların oturması**: notalar tam ızgarada başlıyor ama yumuşak atak yüzünden seviyenin yarısına ortanca 11,8 ms
    sonra varılıyor; −40 dB noktası 23 notada 3 ms'yi geçiyor (en çok 4,9 ms).
16. **Sınırlayıcı daha çok çalışıyor**: en çok 1,35 dB, örneklerin %0,310'unda (A3: 1,10 dB, %0,075); tavana 0,3 dB'den yakın
    örnek sayısı 98 (A3 45).
17. **Küçük farklar**: kart tonlarının altındaki varış kuyruğu farklı (kart korelasyonu 0,946 / 0,986 / 0,998; 2. kartın
    tepesi 0,4 dB yüksek; kart bölümünün merkezi 780 / 642 Hz); açılışta yeni ses 60 – 250 Hz bandına A3'te olmayan enerji
    ekliyor (1. ölçüde +9,0 dB, pay %0,1 → %1,1); ilk 22,5 s hâlâ neredeyse mono (0,94).
18. **Lisans çekincesi ve kaynak kaydı**: GeneralUser GS dosyası "2.0.3 BETA"; lisans metni dosyanın içinde gömülü, ayrı bir
    lisans dosyası ve indirme kaydı yok (bölüm 7).
19. **Yeniden üretim koşullu**: bayt bayt aynı dosya yalnız bu makinede, bölüm 10'daki sürümlerle doğrulandı. `gu.sf2` yalnız
    geçici çalışma alanında duruyor (kalıcı bir yere kopyalanmadı); kaybolursa aynı md5'li dosya yeniden bulunmadan
    teslim dosyası bayt bayt üretilemez. Seçilen kaydın betiği (`bestele_A3_ham.py`) değiştirilemediği için taşınabilir
    değil: ses bankalarını bu makinedeki mutlak yollarda arar.

## 10. Dosyalar ve yeniden üretim

Komutlar:
- `python3 bestele.py` → `muzik.wav` (+ `midi/*.mid`, `_akort.json`) betiğin yanına. Çizimden sonra md5'i yazar. Yerindeki
  `muzik.wav` teslim edilen dosyaysa ve yeni çizim bayt bayt aynı değilse **üstüne yazmaz**: yeni çizim `muzik_FARKLI.wav`
  olur, çıkış kodu 3 (`--uzerine-yaz` ile bilerek aşılır). Aynıysa yerindeki dosyaya dokunmaz.
- `python3 bestele.py --cikti DIZIN` → bütün çıktılar DIZIN'e (doğrulama için; yerindeki dosyalara dokunmaz).
- `python3 bestele.py --govde` → ayrıca kanal kanal seviye dökümü ve `_govde.npy` (~1 GB, geçici).
- Dış dosyaların aranma sırası: (a) ortam değişkeni tanımlıysa yalnız o yol: `KENZ_SF_FLUIDR3` (FluidR3_GM.sf2 dosyası),
  `KENZ_SF_GU` (gu.sf2 dosyası), `KENZ_MUZIK_KAYNAK` (bas davulu örneğini içeren dizin); (b) betiğin yanında
  `sf/FluidR3_GM.sf2`, `sf/gu.sf2`, `kaynak/`; (c) bu işin yapıldığı makinedeki mutlak yollar. Nota bankası önbelleği:
  `KENZ_MUZIK_ONBELLEK` (varsayılan: betiğin yanında `_onbellek/`, ~1 GB, silinebilir). Bir dosya eksikse betik hiçbir şey
  yazmadan, dosyanın adını, baktığı yeri ve nereden alınacağını söyleyen tek bir iletiyle durur; ses bankasının boyutu / md5'i
  beklenenden farklıysa uyarır. Denemelerin kaydı: `_is/kapanis_tasinabilirlik.log`.
- `python3 olc.py --sessiz` → `olcumler.json`, `analiz.png`; `python3 olc.py --ham` → `olcumler_A3_ham.json`;
  `python3 ozet.py` → özet tablo; `python3 midi_kontrol.py` → zamanlama denetimi.
- `python3 bestele.py --govde && bash _is/govde_ref_uret.sh && python3 olc_bas.py --png` → `olcumler_bas.json`,
  `analiz_bas.png`, `analiz_bas_yakin.png`. Kanal dosyaları (`_govde.npy`, `_is/govde_ref.npy`; ~1 GB'ar) kapanışta silindi;
  bu komutlar yeniden üretir. Denetimin betikleri (`_is/kapanis_qa/`) de aynı kanal dosyalarını ister.

Doğrulama (kapanışta, son betikle, `--cikti` ile geçici dizine; teslim dosyasına dokunulmadan):
- boş önbellekten: md5 `bda99725b40c3ea35203d3045b3f0549`, 42,0 s (`_is/r28_kapanis_bos_onbellek.log`);
- dolu önbellekten: aynı md5, 34,1 s (`_is/r29_kapanis_dolu_onbellek.log`);
- ayrıca: üç ortam değişkeniyle (FluidR3 başka dosya adıyla) aynı md5; betiğin kopyası + yanında `sf/` ve `kaynak/` ile aynı
  md5; `--govde` ile aynı md5 (51 – 54 s). 4 çekirdek; bellek en çok ~4,8 GB (`--govde` ile ~7,7 GB).

Koşullar: fluidsynth 2.3.4, Python 3.13.18, numpy 2.5.3, scipy 1.18.1, soundfile 0.14.0 (libsndfile 1.2.2), mido 1.3.3;
ölçüm için ayrıca librosa 1.0.1, pyloudnorm 0.2.0, matplotlib 3.11.2 (Ubuntu 24.04). Bayt bayt aynı md5 bu sürümlerle ve bölüm
7'deki üç dosyayla doğrulandı; başka sürümlerde parça aynı kurulur ama son bitler değişebilir (betik md5'i yazıp söyler).

Dizinde kalanlar: `muzik.wav`, `bestele.py`, `rapor.md`, `DURUM.md`, ölçüm betikleri ve çıktıları, `midi/`, `kaynak/`,
referans dosyaları (`muzik_A3_ham.wav`, `bestele_A3_ham.py`, `rapor_A3_ham.md`, `qa_A3_ham.md`, `olcumler_A3_ham.json`),
`_qa/` (bağımsız denetimin tur 9 dosyası için kendi kaydı), `_is/` (tur günlükleri, ara betik kopyaları, bitiriş turunun
yamaları, kapanış günlükleri, `kapanis_yama.py` ve betiğin kapanıştan önceki hâli, denetim betiklerinin son okuması).
