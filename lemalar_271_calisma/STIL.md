# Üretim rehberi — Lem'alar 271 "Gençlik" Shorts videosu (2. vites, Stil 209)

Çalışma klasörü: `/tmp/claude-0/s/070624501087/scratchpad/w` (bundan sonra `W`). Bütün komutları `cd W` ile, `python3` ile çalıştır.
Tam kullanıcı kuralları: `/root/.claude/skills/synced/d5bfe73d-0f58-4399-928a-569873e75bf3_81aeb4db-d611-41cc-b77c-0489cc054743/risale-shorts-video/SKILL.md`
(özellikle "Düstur", "Mana planı ve dinamiklik ölçüsü", "Neyi nasıl gösterirsin", "Görsel kalite" bölümlerini OKU).
Plan tablosu: `W/plan.md`. Kelime zamanları: `W/kelimeler.json`. Kelime manaları ve girişleri: `W/manalar_kapsam.json`.
Stil örneği: `W/stil209.png` (Atölye Stil Kataloğu S-209 "Elle Boyanmış Animasyon Fonu"). Referans plan: `W/planlar/p01.py`
(çıktısı `W/cizimler/p01_*.png`).

## Düstur (kullanıcının sözü, asla gevşetilmez)
Kalite Kurzgesagt'ın en iyi işinin gerisinde kalmayacak, onu açık farkla geçecek. "İdare eder" hiçbir kare yok.
Her karede sor: bir tasarım stüdyosunun elinden mi çıkmış, programcı çizimi gibi mi? Geride kalıyorsa düzelt.
Daha fazla süs/hareket değil: mananın önde kalması, edep ve kusursuz işçilik.

## Tek dünya
Bir nehir vadisi. **Karşı kıyı = bahar = gençlik** (çiçekli "gençlik ağacı", taze çayır). **Beri kıyı = sonbahar = ihtiyarlık**
(okr/kahve zemin, kuru otlar, dökülmüş yapraklar). **Nehir = geçen zaman.** Planlar 7–11 karşı kıyının bahçesinde (gençliğin
doğru kullanılışı: genç adam ibadet eder, eker, ağaç büyür, meyve verir; istikamet yoksa nehir taşar).
- Güneş/ışık bütün videoda **sağ üstten** (`ogeler.ISIK`). Gölgeler sola-aşağı. Yağmurlu planlarda ışık yumuşak, gri, yine sağ üstten.
- Palet: gök `#4D9DDD→#A6D4EE`, bulut beyazı `#FAFAF5`, bulut gölgesi `#89A3C2`, ara ton `#C4D2E2`, krem `#EFE6CF`,
  yeşiller `#3FA762 #3C775A`, gençlik ağacı `#A07AA0 #DDA0B8 #F4CCD8 #FFF4F2`, sonbahar zemin `#B8915A→#584129`,
  cübbe `#6F6150/#4B4136`, takke `#F4EEDF`. Palet başlangıçtır; manaya göre genişlet, uyumu koru. Yağmur/hüzün planlarında
  doygunluğu düşür (gri gök `#8C99A6→#B9C0C3`), taşkın planında çamurlu su `#7A6A55`.
- Stil 209 kuralları: illüstrasyon kartonuna opak guaj; geniş, hafif dalgalı yatay gök darbeleri; kümülüsler beyaz kavisli
  darbeli tepe + mavi-gri düz taban; katman katman leke yeşillik (koyu→orta→ışık→kuru fırça); açık düzlemli yapılar; temiz,
  hafif dalgalı kenarlar; degrade yok gibi görünen ama darbelerle kurulmuş geçişler; ince karton dokusu (katmanda kalıcı).

## Kod mimarisi (DEĞİŞTİRME: boya.py, ogeler.py, dunya.py, motor.py, katmanlar.py, spritelar.py, kare.py)
- `boya.Tuval(w,h,olcek,seed,ox,oy)` katmanı **dünya koordinatında** boyar; `tv.boya(maske, model, aci, boylar, ...)` guaj darbeleri,
  `tv.maske_poly`, `tv.cizgi`, `tv.XY()`. `ogeler`: `gok, bulut, tepe, tac, yaprak_kutlesi, govde, dal, nehir, cimen_kumesi,
  kaya, boya_sekil, yatay_isik, cicek_beneği`. `dunya`: dünya öğeleri + hareket yardımcıları (`ruzgar, tac_salinim, nefes,
  kus_ucusu, yaprak_dokulmesi, su_isiltisi, sprite_yer, Ornek`). `spritelar`: yaprak/kuş/ışıltı/yağmur sprite'ları.
- `katmanlar.katman(ad, fn, kutu, olcek, seed, par, anim)` katmanı bir kez boyar ve `W/cache/<ad>.png` olarak saklar.
  **Katman adlarını kendi plan önekinle başlat** (`p05_...`). `d_...` katmanları p01'in ortak dünya katmanlarıdır: aynı
  adla çağırırsan önbellekten okunur (yeniden boyama, silme yok).
- Kutu yakın plan zumuna yetecek çözünürlükte boyanır: `olcek ≥ en büyük kamera zumu × 1.1` (yalnız o katmanın kutusu).
- Parallaks: `par` (uzak 0.3 … yakın 1.0, ön plan 1.1–1.3). Komşu katmanlar arasında boşluk kalmasın: arkadaki katmanı öndekinin
  altına doğru uzat.
- `motor.Plan(ad, t0, t1, katmanlar, Kamera(fn))`; `fn(t) -> (cx, cy, z)`; referans çerçeve (540,960) z=1: dünya = ekran.
  Katman `anim(t) -> dict(dx,dy,rot(derece),px,py(pivot),sx,sy,alpha)`. Parçacıklar: `('parcacik', fn(t)->[(Ornek,t)])`.
- Zamanlar **ses saniyesidir** (videoda +0,5 eklenir; plan 1 -0,5'te başlar). `motor` yardımcıları: `ease, ease_io, ease_out,
  overshoot, yolculuk (kamera yolculuğu: ~%37 hızlanma, yavaş oturma), lerp`.
- Kare önizleme: `python3 kare.py p05 37.0 40.2 45.0 [--rehber]` → `W/cizimler/p05_<t>.png` (1080×1920). `--rehber`:
  sarı kutu = YouTube arayüzünün kapatmadığı güvenli alan; mor çizgiler = mana bandı (%56–%70 → y 1075–1344).
  Görselleri Read aracıyla AÇ ve gerçekten bak.

## Kompozisyon kuralları (kullanıcı kuralı)
- Dikey 1080×1920. Tek odak, karenin üst-orta bölümünde; odak ve önemli öğeler güvenli alanda (üstten 290, alttan 670,
  soldan 50, sağdan 190 px içeride).
- **Mana bandı (y 1075–1344) sakin ve yaklaşık tek tonlu, orta-koyu** (fildişi yazı okunacak). Mana ekrandayken bant içinde
  yüksek kontrastlı/parlak/hızlı hareket yok. Açık-koyu sınırı banda düşmesin.
- Alt bölüm boş değil: sahnenin önemsiz devamı (zemin, ön plan).
- İlk karesi dolu; yazı yok (kelime manaları ayrı katmanda gelecek, sen yazı koyma).

## 2. vites dinamiklik (Kurzgesagt ölçüsü)
- Sahne hiçbir an durmaz: kamera zamanın ~%80'inde hareketli (itme/çekme saniyede %2–8 ya da kayma saniyede ekranın %1,5–10'u);
  kamera yolculuğu ~1 ekran 3–3,5 sn. Kamera duruyorsa plan ≤5 sn ve döngüler karenin %3–9'unu oynatır.
- Döngüler (olay sayılmaz): ot/yaprak salınımı 1–3°, su ışıltısı, düşen yaprak, kuş, yağmur, nefes; farklı fazlar, 1,5–4 sn.
  Çeyrek saniyede karenin medyan ~%8'i değişsin, en sakin anda %1–3.
- Olaylar: dakikada 25–30. Küçük öğe girişi 0,13–0,17 sn ölçeklenerek, hafif taşıp oturur (`overshoot`); büyük öğe 0,5–0,9 sn
  kayarak/açılarak; bağlı parçalar ~0,3 sn gecikir. Aynı anda tek ana olay. İki bağımsız ana olay arası ≥1 sn.
- **Mana penceresi:** her kelime manası girişinin 0,4 sn öncesi ile 0,8 sn sonrası arasında YENİ olay ya da kesme başlamaz
  (başlamış kamera hareketi ve döngüler sürer). Girişler `manalar_kapsam.json`'da (`giris`).
- Hiç olmayacaklar: flaş, yanıp sönme, hızlı renk değişimi, ekranı kaplayan parçacık yağmuru, titreyen doku, sarsıntı.
- Her olay için sor: "Bunu çıkarsam mana eksilir mi?" Hayırsa çıkar. Her kelimeye ayrı görsel yok; sayılan şeyler tek kompozisyon.

## Edep (kullanıcı kuralı — kesin)
- Allah ile ilgili HİÇBİR şey görselleştirilmez: gökten inen ışık, hale, parıltı, göğe dönen kamera, yukarıyı gösteren el/ok,
  madalyon, hat levhası yok. "nimet-i İlahiye" okunurken görsel nimette (meyve, bahçe) kalır.
- Kalpteki ışık yalnız insanın hâli olarak (göğüste ılık, küçük, yumuşak parıltı) çizilebilir.
- Mistik öğe yok (sihirli lamba, kristal küre, büyü parıltısı, hale…). Seccade saygıyla, yerde düzgün serili; şaka malzemesi değil.
- Mecaz lafzıyla değil manasıyla. Peygamber, melek, sahabe, gayb varlıkları çizilmez.
- İnsan: yalnız erkek; sade ve ayrıntısız ama oranları doğru, hatasız (iki kol, iki bacak, doğru eklemler, kayan yüz yok).
  Aynı kişi bütün videoda aynı oran/kıyafet/renk (ihtiyar: beyaz-gri saç ve sakal; genç: koyu kahve kısa sakal; aynı cübbe ve
  takke). Figür kütüphanesi: `W/figur.py` (hazır olunca; parçalar ayrı katman ve eklem pivotlarıyla).

## Teknik temizlik
Tırtık, bantlanma, kareden kareye titreyen doku, boşluk (katmanlar arası arka plan görünmesi), kopuk dal/uzuv, kesik kenar
(kutu sınırında biten boya) yok. Kare kenarına taşan her katmanın kutusu kameranın gördüğü alanın tamamını kaplamalı —
plan boyunca ilk/orta/son karelere ve kamera yolculuğunun ortasına bak.
