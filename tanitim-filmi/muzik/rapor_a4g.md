# Kenz marka filmi müziği — A4g ("güçlü") = A4 + motivasyon bası belirgin biçimde öne (alternatif kayıt)

> **Depo notu.** Bu rapor çalışma dizininde yazıldı; depoya olduğu gibi alındı. Adı geçen `olc.py`, `olc_bas.py`, `midi_kontrol.py`, `olcumler*.json`, `analiz*.png`, `_qa/` ve `_is/` depoda yoktur; depodaki ölçüm betikleri `olcum/` altındadır (bağımsız son ölçüm). Depoda bu kaydın betiği `bestele_a4g.py` (çıktısı `a4g/muzik.wav`); A4 `bestele.py` → `muzik.wav`. A4g 3.12.2026'da müşteriye karşılaştırma için gönderildi.

**Kimse dinlemedi.** Bu kaydı yazan besteci (Claude) duyamaz; yapım tarafında da dinleyebilen kimse yok. Aşağıdaki her şey
kurarak yazıldı ve yalnızca ölçülerek doğrulandı. "Daha itici", "telefonda duyulur", "tırmalamıyor" gibi her yargı bir
ölçümden çıkarılmış tahmindir; son sözü yalnızca dinleyebilen biri söyleyebilir.

- Kayıt: `muzik.wav`, md5 `83317b6795c98df478829379ddff382b`. **Müşteriye gönderilmedi.** Müşteriye giden kayıt A4'tür ve
  `../A4` dizininde değişmeden durur (`muzik.wav` md5 `bda99725b40c3ea35203d3045b3f0549`, `bestele.py` md5
  `3b5ad9b9357238a870a2d811b9764dd3`).
- `python3 bestele.py` bu dosyayı bayt bayt yeniden üretir (boş önbellekten de dolu önbellekten de aynı md5; bölüm 7).
- Sayılar iki yerden gelir: bağımsız denetimin A4 için yazdığı betikler (`_qa/m1 … m8`, hiçbir formül değişmedi; logları
  `_qa/log/`, loglarda "A4" etiketi bu kaydı gösterir) ve aynı formüllerle "sesli / sessiz" kanal karşılaştırması.
  Köşeli ayraç içindeki sayılar hep A4'ün aynı yöntemle ölçülen değeridir.

## 1. Neden bu kayıt

Müşterinin sözü "aşırı motivasyon verici" idi ve film çoğu kez önce telefon hoparlöründe duyulur; telefon 200 Hz'in altını
neredeyse hiç vermez. A4'te motivasyon bası ("nabız") ağırlıkla o bölgede duruyordu: 150 Hz üstünde mikse en çok 1,7 LU
katıyordu, telefon bandında (300 Hz – 3,4 kHz) notalarının başlangıcı miksi ortanca 0,2 – 1,7 dB kaldırıyordu. A4g aynı
bestedir; nabız erken ölçülerden itibaren kendi başına süren bir ses olarak öne alındı ve varışa (57,5 s) kadar bölüm bölüm
daha çok itiyor.

## 2. A4'e göre değişen, değişmeyen

**Değişmeyen:** notalar (MIDI dosyaları A4 ile aynı; denetimin nota dökümü `m7` satır satır aynı), armoni, tema, tempo,
çalgılar, salon, kart / logo bölümü (A4 ile dalga biçimi korelasyonu 1,00000; seviye −0,04 dB), bütün işaret zamanları,
teslim biçimi. Çalgı eklenmedi, vurmalı eklenmedi.

**Değişen (yalnızca nabız sesi ve miksin dengesi):**

| Ne | A4 | A4g |
|---|---|---|
| Nabzın çello katmanı (220 Hz üstü) | — | ölçü ölçü +2,0 … +7,4 dB (`NABIZ_YAY_EK`); ölçülen: ölçü 1 +2,1, 2-5 +5,4, 6-9 +6,2, 10-13 +6,1, 14-17 +4,2, 18-21 +2,2, 22-23 +2,1 dB |
| Nabzın sentez gövdesi (alt bölge) | — | −1,0 … +2,0 dB (`NABIZ_GOVDE_EK`); ölçülen: +0,1 / +1,0 / +0,7 / −0,2 / 0,0 / −2,4 / −1,9 dB |
| "Isırık": notanın başı | yok | her nota, kendisini izleyen süzgeç daha açık başlayıp (temel frekansın 7 katı, en çok 2,4 kHz) 60 ms sabitiyle A4'teki yuvarlak tınıya kapanır; ağırlığı ölçü ölçü 3,6 … 10,5 dB. Vuruş dışı sekizliklerde 2,5 – 4,8 dB, oktav çiftlerinde 3 dB geride |
| Atak (uzun notalar) | 30 / 26 / 22 / 16 ms | 24 / 21 / 18 / 15 ms (onaltılık 12 ms aynı); ölçülen %10-90 atak ortancası 18,2 → 14,0 ms |
| Karşı hamleler (ölçü 6 / 10 / 14'ten itibaren) | — | tema +0,5 … +1,8 dB; pedler −0,5 / −1; bas halesi −1 / −1,5; tutulan kontrbas −0,5 / −1; sol el ve üst motor −0,5 / −1; arp + piyano + synth tuş −0,5; tiz yaylılar −0,5; derin sinüsler +0,5 / +0,7 |
| Ana fader (`ANA`) | — | yeniden ayarlandı: ölçü ölçü ses yüksekliği A4 ile aynı (+0,03 / −0,02 LU) |

Teslim dosyasında grupların A4'e göre yeri (K-ağırlıklı, dB; ölçü 6-9 / 10-13 / 14-17 / 18-19 / 20-23):
nabız +4,6 / +5,0 / +3,4 / +1,9 / +1,7 (ölçü 1 +1,0; ölçü 2-5 +3,8) · tema +0,1 / −0,3 / −0,2 / −0,3 / −0,2 ·
motor −0,5 / −1,4 / −2,1 / −2,5 / −2,6 · pedler −0,5 / −1,9 / −2,3 / −2,7 / −2,8 · bas katmanları −0,6 / −1,7 / −2,3 / −2,6 / −2,8.
Yani nabzın öne gelmesinin bedeli şudur: ölçü yüksekliği A4 ile aynı tutulduğu için eşlik 14. ölçüden sonra A4'e göre
2 – 3 dB geridedir (bölüm 6, madde 2).

## 3. Hedefler

**Hedef 1 — sesin 150 Hz üstündeki katkısı (sesli eksi sessiz, LU):**

| Ölçüler | Hedef | A4 | A4g | |
|---|---|---|---|---|
| 6-9 | ≥ 0,8 | 0,29 | **0,92** | tamam |
| 10-13 | ≥ 1,5 | 0,45 | **1,59** | tamam |
| 14-17 | ≥ 2,2 | 1,01 | **2,29** | tamam |
| 18-21 | ≥ 3,0 | 1,53 | **2,52** | **verilemedi (0,48 eksik)** |
| 22-23 | ≥ 3,5 | 1,73 | **2,92** | **verilemedi (0,58 eksik)** |

Her bölümde bir öncekinden büyük (ölçü 1: −0,01; 2-5: +0,19).

**Hedef 2 — telefon bandında (300 Hz – 3,4 kHz) nota başlangıcı kazancı, ortanca (dB):**

| Ölçüler | Hedef | A4 | A4g | |
|---|---|---|---|---|
| 2-9 | ≥ 1,5 | 0,24 | **2,07** | tamam (12 notanın 9'u ≥ 1,5) |
| 10-17 | ≥ 3,0 | 0,71 | **3,27** | tamam, payı dar (48 notanın 27'si ≥ 3,0) |
| 18-21 | ≥ 4,5 | 1,05 | **4,96** | tamam |
| 22-23 | ≥ 6,0 | 1,68 | **5,20** | **verilemedi (0,80 eksik)** |

Dört ölçülük kademelerle aynı ölçüm: 0,0 / 0,9 / 2,2 / 2,7 / 3,7 / 5,0 / 5,2 dB [A4 0,0 / 0,2 / 0,5 / 0,3 / 0,8 / 1,0 / 1,7].
Denetimin kendi bandında (150 – 900 Hz, `m2`): −0,3 / +0,8 / +2,4 / +4,7 / +5,3 / +6,7 [A4 −0,2 / +0,3 / +0,4 / +1,9 / +1,9 / +3,3].

**Hedef 3 — bölüm bölüm tekdüze büyüme (ölçü 1 / 2-5 / 6-9 / 10-13 / 14-17 / 18-21 / 22-23):**

- Seviye: nabız kanalı −40,8 / −31,8 / −23,5 / −17,3 / −12,9 / −9,6 / −8,4 dB; nabız eksi miks −19,3 / −15,0 / −8,8 / −5,8 /
  −4,7 / −3,6 / −3,2 LU. Tekdüze. Ölçü ölçü bakınca da nabız seviyesi hiç düşmüyor.
- Nota yoğunluğu: ölçü başına 1 / 1 / 2 / 4 / 8 / 8,25 / 11 başlangıç (A4 ile aynı). Tekdüze.
- Parlaklık: spektral ağırlık merkezi 193 / 279 / 304 / 323 / 348 / 376 / 431 Hz [A4 169 … 348]; 150 Hz üstü enerji payı
  % 39,0 / 72,9 / 86,8 / 91,3 / 93,7 / 97,9 / 99,3; 175 Hz üstü pay da tekdüze. **Tekdüze olmayan ölçüler:** 200 Hz üstü pay
  (72,8 → 68,0 ve 80,9 → 75,2), 225 Hz üstü pay, 250 Hz üstü pay (… 65,1 → 61,7 → 64,7 …), 300 Hz üstü pay ve % 85
  devrilme frekansı (437 → 372). Bunlar hangi notanın çalındığına bağlı eşik ölçüleridir ve çoğu A4'te de aynı yerde
  tekdüze değildir (200 Hz payı ve devrilme frekansı ölçü 6-9'da, 250 Hz payı ölçü 14-17'de); 200 ve 225 Hz paylarının
  ölçü 14-17'deki düşüşü ise A4'te yoktu. Yani "parlaklık her ölçüyle tekdüze" denemez (`_is/pay.log`).
- Son sekiz ölçüde (16-23) denetimin sıkı sınaması (`m3`: her ölçü bir öncekinden yüksek): nabız seviyesi, nabız
  parlaklığı ve nabız eksi miks üçü de tamam [A4'te üçü de tamam değildi]. Ölçü ölçü parlaklık yalnızca ölçü 9'da (−27 Hz)
  ve 12'de (−16 Hz) düşüyor [A4: ölçü 4, 9, 12, 18, 22].

## 4. Verilemeyen hedefler ve nedeni (çatışmada korkuluklar kazanır)

- **Hedef 1, ölçü 18-21 ve 22-23 (2,52 / 2,92; hedef 3,0 / 3,5).** Çatışan korkuluk: "tema A4'e göre en çok 1 LU daha
  geride". Nabzın 150 Hz üstü katkısı büyüdükçe tema aynı bölgede arkada kalıyor: bu kayıtta ölçü 18-23'te, 150 Hz üstünde
  tema A4'e göre 0,83 LU geride (sınıra 0,17 LU kaldı). Temayı daha da yükseltmek ölçü yüksekliğini ve sınırlayıcıyı
  zorluyor. İlk turda katkı 2,67 / 3,13 LU idi ama tema aynı ölçümde 1,35 LU geride kalıyordu (korkuluk dışı); tema
  yerine konunca katkı 2,5 / 3,0 dolayında doyuyor (`_is/turlar.txt`).
- **Hedef 2, ölçü 22-23 (5,20; hedef 6,0).** Üç şey birden sınırlıyor: sınırlayıcı (ölçü 22'de −1,77 dB; sınır 2 dB), tema
  korkuluğu ve vuruş hiyerarşisi. Altıncı turda bütün notalara eşit ısırık verildiğinde vuruş üstü ile vuruş dışı notalar
  arasındaki fark 1,4 / 1,3 / 2,4 dB'ye düşmüş, yer yer vuruş dışı nota vuruştan yüksek çıkmıştı (mekanik, düz bir çizgi;
  A4'ün bitiriş turunda aynı kusur düzeltilmişti). Vuruş dışı sekizliklerin ısırığı geri alındı; ortancayı aşağı çeken de
  bu notalardır (ölçü 23'te vuruş üstü notalar +7,3 dB, vuruş dışı +5,4 dB).

## 5. Korkuluklar

| Korkuluk | Ölçülen | |
|---|---|---|
| Biçim | 48 kHz, stereo, 24 bit PCM, 3 480 000 örnek; son sıfır olmayan örnek 71,499 s | tamam |
| Bütünleşik yükseklik | −16,00 LUFS | tamam |
| Gerçek tepe | −1,98 dBFS | tamam |
| Sınırlayıcı | en çok −1,77 dB; 0,1 dB'yi aşan azaltma yalnızca ölçü 20-24'te (örneklerin % 0,48'i) | tamam |
| 2-6 kHz payı, ölçü 20-23 | % 2,69 [A4 2,82] | tamam |
| Pürüz, ölçü ölçü, A4'e oran (denetimin `m6` tablosu, 85 ms) | en çok ×1,060 (ölçü 6); ölçü 16 ×1,058, ölçü 9 ×1,055, ölçü 23 ×1,050 | tamam; başka kestirimlerde değil (bölüm 6, madde 6) |
| 20-60 Hz payı, ölçü 20-23 | % 4,10 [A4 5,51] | tamam |
| Varış filmin en yüksek anı | anlık en yüksek −10,02 LUFS, 57,75 s; montajın en yükseği −10,64 (pay 0,62 dB) [A4 0,57] | tamam |
| Tema eksi geri kalan, A4'e göre | ölçü 10-13 −0,53; 14-17 −0,32; 18-23 −0,47; 20-23 −0,42; 150 Hz üstü 18-23 −0,83 LU | tamam (sınır −1) |
| İşaret zamanları, A3'e göre çapraz korelasyon kayması | 57,5 / 60,0 / 61,25 / 62,5 / 65,0 / 65,625 / 66,25 / 66,875 / 67,5 s: hepsi 0 örnek | tamam |
| Sonda sayısal sessizlik | 71,5 s'den sonra tam sıfır | tamam |

Vuruş hiyerarşisi (denetimin `m2b` ölçüsü, vuruş üstü eksi vuruş dışı): ölçü 14-17 3,1 dB, 18-21 3,0 dB, 22 3,6 dB
[A4 5,4 / 3,9 / 5,1].

## 6. Zayıflıklar (dürüstçe)

1. **Kimse dinlemedi.** Telefon hoparlörü de dinlenerek değil, 300 Hz – 3,4 kHz bandı ölçülerek temsil edildi.
2. **Öteki sesler yerinden oynadı; istenen "0,5 – 1 dB"den çok fazla.** Eşlik (motor, pedler, bas katmanları) ölçü 14-23'te
   A4'e göre 2 – 3 dB, müşterinin seçtiği A3'e göre 3 – 5 dB geride; tema A3'e göre 0,3 – 1,6 dB geride. Bunun büyük kısmı
   ana faderden geliyor ve faderin ölçüden ölçüye adımı 2,25 dB'ye çıkıyor (ölçü 9 → 10; 1 dB'yi aşan 9 adım). A4'te en
   büyük adım 0,95 dB idi ve denetim büyük adımları kusur saymıştı. Dokunulmamış montaj sesleri müşterinin duyduğu yerden
   −3,2 … +2,7 dB uzakta (ortanca −0,9) [A4: −1,2 … +2,9, ortanca +0,3].
3. **Üç hedef verilemedi** (bölüm 4): katkı 0,48 ve 0,58 LU, telefon bandı 0,80 dB eksik.
4. **Vuruş vurgusu A4'ten düz**: 3,1 / 3,0 / 3,6 dB [A4 5,4 / 3,9 / 5,1]; ölçü 23'te 2,3 dB [A4 3,0]; ölçü 10-13'te
   birinci vuruşun öteki vuruşlara üstünlüğü 2,4 → 1,4 dB. Çizgi A4'e göre daha eşit, daha "motor gibi" olabilir.
   Birinci vuruşu en yüksek notası olan ölçü sayısı 22'de 12 [A4 14]. (Vuruş dışı bir notanın kendinden önceki notadan
   yüksek çıktığı yer ölçü 18-23'te 4 tane; A4'te 6 idi.)
5. **Isırık abartılı bir ataktır.** Notanın ilk 60 ms'si belirgin biçimde parlak; zayıf notalarda nota büyük ölçüde "atak"
   olarak duyulabilir. Nabız kanalının ölçü 22-23'te 1 kHz üstü enerjisi % 0,33'ten % 3,07'ye çıktı. Tını ölçüleri
   (2-6 kHz payı, pürüz) sınırların içinde, ama "vurmalı gibi" ya da "sert" duyulup duyulmadığını ölçüm söyleyemez.
6. **Pürüz A4'ten yüksek ve ölçüm yöntemine duyarlı.** Ana tabloda en çok +% 6. Başka kestirimlerde tek tek ölçüler
   +% 8 sınırını aşıyor: 43 ms pencereyle ölçü 9 ×1,09; 171 ms pencereyle ölçü 23 ×1,13; yalnızca 600 Hz altı tepelerle
   ölçü 15 ×1,09 ve ölçü 23 ×1,11. Nabız varken / yokken pürüz oranı en çok ×1,15 (ölçü 14) [A4 ×1,11]. Tek bir kolla
   düzeltilemedi (çello katmanını indirmek ölçü 23'teki değeri daha da kötüleştiriyor).
7. **Alt bölge hafifledi, alt-orta doldu.** Ölçü 20-23'te 20-60 Hz payı % 5,5 → 4,1, 60-250 Hz % 28,7 → 23,4, 250-500 Hz
   % 31,8 → 37,3. Büyük hoparlörde A4'ten daha az "gövde", daha çok "kutu" duyulabilir. Sentez gövdesi ölçü 18-23'te A4'e
   göre 1,9 – 2,4 dB geride. Varışta 250-500 Hz bandı ölçü 23'ün 0,6 dB altında [A4 +0,1].
8. **İlk ölçüler telefonda hâlâ zayıf.** Ölçü 1'de telefon bandı kazancı yok, ölçü 2-3'te de yok (≈ 0 dB); ses telefonda
   ancak ölçü 4'ten sonra seçiliyor (ölçü 2-5 kademesi +0,9 dB). "Erken ölçülerden itibaren" sözü tam hoparlörde doğru
   (nabız eksi miks ölçü 2-5'te −18,8 → −15,0 LU), telefonda ancak 4. ölçüden.
9. **Telefon bandında hedef 10-17 dar payla tuttu** (3,27; 48 notanın 27'si). Ölçü ölçü ortancalar: 10-13'te 2,7 / 2,6 /
   4,2 / 2,8 dB, 14-15'te 2,6 / 2,3 dB, 16-17'de 4,6 / 5,6 dB: kademe hedefini son iki ölçü taşıyor, ölçü 14-15 (nota
   sayısı ikiye katlanırken) nota başına kazançta ölçü 10-13'ü geçmiyor. Orada ısırığı artırmak denendi (tur 12); vuruş
   vurgusunu 2,7 dB'ye indirdiği ve ölçü 14-17 ile 18-21 arasındaki farkı kapattığı için geri alındı. Tek tek notalarda
   kazanç çok oynak (ölçü 10 ve 11'in ikinci notasında eksi: nota eşliğin kendi vuruşuyla çakışıyor).
10. **Sınırlayıcı daha sık çalışıyor**: tavana yakın örnek 31 → 48 (`m1`, −2,05 dBFS üstü). Azaltma sınırın içinde
    (−1,77 dB) ama pay 0,23 dB.
11. **Tema 150 Hz üstünde 0,83 LU daha geride** (sınır 1). Ezgi A4'e göre biraz daha arkada duyulabilir.
12. Denetimin birleşik "itki" göstergesi ölçü 4 (−0,32), 6 (−0,20), 18 (−0,01) ve 21'de (−0,09) düşüyor [A4: 4, 6, 18].
    Ölçü 21'deki küçük düşüş A4'te yoktu.

## 7. Nasıl bu hâle geldi, dosyalar, yeniden üretim

On dört tur çizildi, her biri ölçülüp düzeltildi (günlük: `DURUM.md`). Tur 1-6: ısırık, çello katmanı, karşı hamleler,
ana fader ayarı. Tur 4-6 korkulukların hepsini tutuyordu, ama denetimin `m2b` betiği tur 6'da vuruş vurgusunun
düzleştiğini gösterdi (1,4 / 1,3 / 2,4 dB); tur 7-11 vurguyu geri getirdi ve son sekiz ölçüyü ölçü ölçü tekdüze yaptı.
Tur 12-14: ölçü 10-13'te telefon bandı kazancı ölçü 6-9'un gerisindeydi (1,7'ye karşı 2,2 dB); ısırık orada artırıldı
(şimdi 2,7 dB). Bu son üç tur yalnızca ölçü 10-13'ü değiştirdi.

- `muzik.wav` (md5 `83317b67…`), `bestele.py` (onu üreten betik; başlığında A4'e göre değişenlerin dökümü),
  `midi/` (A4 ile aynı), `kaynak/` (ses kaynakları; A4'ünkilerin kopyası, lisanslar A4 raporunun 7. bölümünde).
- Hedef ölçümleri: `_is/hedef.py` (hedef 1-3 ve korkuluklar tek geçişte, denetimin formülleriyle; çıktısı
  `_is/hedef_A4g.log`, A4 tabanı `_is/hedef_A4.json`), `_is/vurgu.py`, `_is/dusuk.py` (pürüzün öteki kestirimleri),
  `_is/pay.py` (eşik üstü enerji payları), `_is/turlar.txt` (on dört turun md5'i ve ana sayıları).
- Denetimin ölçümleri: `_qa/` (betikler; yalnızca `q.py`'de iki yol satırı bu dizine çevrildi) ve `_qa/log/*.log`,
  `_qa/m1.json`, `_qa/m2_tiers.json`, `_qa/m3.json`; bestecinin betikleri `olc.py`, `olc_bas.py`, `ozet.py`,
  `midi_kontrol.py` ve çıktıları `olcumler.json`, `olcumler_bas.json`, `_midi_kontrol.json`, `analiz.png`;
  `_sinir.json` (sınırlayıcının ölçü ölçü azaltması), `_govde.txt` (kanal adları), `_akort.json`.
- Yeniden üretim: `python3 bestele.py --cikti <boş dizin>` (boş önbellekten 41 s, kanal dökümüyle 53 s; önbellek
  `_onbellek/` bu dizinde kurulur, `KENZ_MUZIK_ONBELLEK` ile başka yere alınabilir; teslimde silindi). Betik çizimden
  sonra md5'i yazar ve yerindeki `muzik.wav` dosyasının üstüne farklı bir çizim yazmaz. Boş önbellekten ve dolu
  önbellekten çizim aynı md5'i verdi; temizlikten sonra yerindeki betik boş önbellekten bir kez daha çizildi: yine
  `83317b6795c98df478829379ddff382b`.
- Denetim betiklerini yeniden koşmak için kanal dosyaları gerekir (her biri ≈ 1 GB, geçici; teslimde silindi):
  `python3 bestele.py --govde --cikti _qa/render_A4` ve A3 için `python3 _qa/render_A3/bestele.py --govde`
  (`_qa/render_A3/bestele.py`, `../A4/bestele_A3_ham.py` dosyasının değişmemiş kopyasıdır). `olc_bas.py` aynı kanal
  dosyasını bu dizinde `_govde.npy` adıyla arar.
