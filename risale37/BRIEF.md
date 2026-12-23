# Risale Shorts — 37. metin (Sözler, 24. Söz, sf. 386) — Ortak brifing

Bu proje, bir Risale-i Nur pasajının okunuşuna eşlik eden **dikey (1080×1920, 30 fps) animasyonlu Shorts videosu**dur.
Tam kurallar `SKILL_risale.md` dosyasındadır; **"Düstur", "Değişmez kurallar", "Mana planı ve dinamiklik ölçüsü" (2. vites sütunu),
"Neyi nasıl gösterirsin", "İnsan figürü", "Görsel kalite" bölümlerini mutlaka oku.** Kalite çıtası: işçilik ve özen bakımından
Kurzgesagt'ın en iyi karesinin yanına konsa geride kalmamalı, onu geçmeli. "İdare eder" yok. Ama çıta daha fazla hareket ya da süs
demek DEĞİL: mana önde, edep tam, işçilik kusursuz.

## Pasaj (okunan)
Ey nefis! Ubudiyet (kulluk), mukaddime-i mükâfat-ı lâhika (sonra verilecek ödülün başlangıcı) değil belki netice-i nimet-i sâbıkadır
(önceki nimetin sonucudur). Evet, biz ücretimizi almışız. Ona göre hizmetle ve ubudiyetle (kullukla) muvazzafız (görevliyiz).
Çünkü ey nefis! Hayr-ı mahz (bütünüyle iyilik) olan vücudu (varlığı) sana giydiren Hâlık-ı Zülcelal (sonsuz büyüklük sahibi Yaratıcı),
sana iştihalı bir mide verdiğinden Rezzak (rızık veren) ismiyle bütün mat'umatı (yiyecekleri) bir sofra-i nimet (nimet sofrası) içinde
senin önüne koymuştur. Sonra sana hassasiyetli bir hayat verdiğinden o hayat dahi bir mide gibi rızık ister. Göz, kulak gibi bütün
duyguların, eller gibidir ki rûy-i zemin (yeryüzü) kadar geniş bir sofra-i nimeti (nimet sofrasını), o ellerin önüne koymuştur.
Sonra manevî çok rızık ve nimetler isteyen insaniyeti sana verdiğinden âlem-i mülk ve melekût (görünen ve görünmeyen âlem) gibi geniş
bir sofra-i nimet, o mide-i insaniyetin (insanlık midesinin) önüne ve aklın eli yetişecek nisbette sana açmıştır. Sonra nihayetsiz
nimetleri isteyen ve hadsiz rahmetin meyveleriyle tagaddi eden (beslenen) ve insaniyet-i kübra (en büyük insanlık) olan İslâmiyet'i
ve imanı sana verdiğinden, daire-i mümkinat (yaratılmışlar dairesi) ile beraber esma-i hüsna (Allah'ın güzel isimleri) ve sıfât-ı
mukaddesenin (kutsal sıfatlarının) dairesine şâmil (kapsayan) bir sofra-i nimet ve saadet ve lezzet sana fethetmiştir (açmıştır).
Sonra imanın bir nuru olan muhabbeti sana vermekle, gayr-ı mütenahî (sonsuz) bir sofra-i nimet ve saadet ve lezzet sana ihsan etmiştir.

**Mana:** Kulluk, sonra verilecek ödülün ön şartı değil, önceden verilmiş nimetlerin karşılığıdır; ücret peşin alınmıştır. Delil:
nimet sofrası katman katman genişler — (1) bedene/mideye yiyecek sofrası, (2) hayata ve duygulara yeryüzü kadar sofra, (3) insaniyete
görünen ve görünmeyen âlem kadar sofra (aklın yettiği ölçüde), (4) İslâm ve imana yaratılmışlar dairesiyle birlikte esma ve sıfatlar
dairesini kapsayan sofra, (5) imanın nuru olan muhabbete sonsuz sofra. **Görsel omurga: aynı adam ve önündeki SOFRA; sofra her planda
bir kat büyür** (yemek sinisi → yeryüzü → âlem → bütün dünya serili dev yuvarlak sofra → sonsuza uzanan sofralar).

## Dosyalar ve API (paylaşılanları DEĞİŞTİRME)
Paylaşılan (salt okunur): `lib.py` (palet `P`/`C`, `Sheet`, `grain_paint`, maskeler `poly/ellipse/path/bez/blob/many`,
`tone_auto/tone_lin/tone_rad`, `ease/ease_out/back_out/pop/cam_curve/lerp/clamp`, `cached`), `engine.py` (`Node`, `Camera`, `Shot`),
`figure.py` (`figure(pose_fn, pos, scale, depth)`), `scenery.py` (gök, bulut, tepe, ağaç, meyve, ot, çiçek, kuş, seccade, gölge),
`render.py`, `mana.py`, `timeline.py`, `manalar.json`, `kelimeler.json`, `shots/shot_a.py` (**stil ve kod referansı — önce bunu oku**).
Paylaşılan bir dosyada hata/eksik bulursan DÜZELTME; kendi modülünde yerel yardımcı yaz ve raporunda belirt.

**Plan modülü sözleşmesi** (`shots/shot_<kod>.py`, kod küçük harf: b, c, d, e, f1, f2, g):
- `T0, T1` (timeline.py ile aynı), `build() -> Shot(T0, T1, Camera(fn, ref=REF), layers)`.
- Zamanlar **global video saniyesi**dir (ses 0.5 sn'de başlar; manalar.json zaten video saniyesinde).
- `EVENTS = [(t, tür, açıklama)]`, tür ∈ `cut | main | group | camera` (kademeli grubun yalnız ilk anı yazılır, adımlar açıklamada).
- `SFX = [(t, tür, kazanç)]` — tür ∈ `whoosh_soft, pop_soft, wing, wind, water, paper, cloth, wood, glow, chime_soft`; kısık ve hoş.
- Varlık adları plan önekiyle: `cached('c_sofra', ...)`. Çizimi değiştirirsen eski önbelleği sil: `rm assets/c_*` (yalnız kendi önekin).
- `Node`: `img, anchor, pos, rot, scale, sx, sy, shear, alpha, depth, visible, hook, children, blend`; sabit ya da `t -> değer`.
  Çocukların `pos`'u ebeveyn görüntüsünün piksel koordinatındadır. `depth` paralakstır (1 ana düzlem; <1 uzak; >1 ön plan).
  `hook(canvas, M, t, alpha)` ile dinamik çizim yapılabilir (ör. yumuşak ışıma) — bkz. engine.draw_node.
- Kamera `fn(t) -> (cx, cy, zoom)` dünya koordinatında; ekran = 1080×1920. Paralaks `ref` noktasına göre hesaplanır.
- Figür: `figure(pose_fn, pos, scale)` — **profil, SAĞA bakar**, kök = ayak tabanı (oturuşta diz-kalça tabanı). `pose_fn(t)` sözlük:
  `sit` (inşada sabit), `step` (yürüyüş fazı 0..1 ya da yok), `sh_n/el_n` yakın omuz/dirsek, `sh_f/el_f` uzak kol (derece; negatif = ileri/yukarı),
  `fs_n/fs_f` ön kol kısaltma (kıyamda ~0.55), `head`, `lean`, `bob`, `dx`. Oturuş ve ayakta duruş ayrı figürlerdir (geçiş gerekiyorsa kesmede değiştir).
  Ayakta ölçek ~0.95 (yaklaşık 420 px). Her pozda uç kareleri tek tek incele: uzuv, eklem, oran hatası olmayacak.

**Komutlar** (proje kökünden `/home/user/A/risale37`):
- `python3 render.py frames 9.0 11.5 ...` → `keyframes/f_XXX.XXX.png` (tam boy, mana altyazısı dahil). Görmek için Read ile aç;
  birden fazlasını küçültüp yan yana birleştirerek bak (bağlamı korur).
- `python3 render.py contact B 0.5 0.2` → plan boyunca 0,5 sn aralıklı kontak sayfası.
- `python3 render.py seg 8.0 14.4 previews/b_prev.mp4 0.5` → yarım çözünürlük hareket önizlemesi, sonra
  `python3 tools/dinamiklik_olc.py previews/b_prev.mp4` (2. vites hedefleri: kamera hareketli ≥%70, yerel alan medyanı %4–10, durgun ≤%5).
- `python3 tools/check_events.py B` → olay pencereleri, 1 sn aralık, dakikadaki olay, kamera hareketi.
- Tam boy kare süresi ~1 sn'yi geçmemeli (4 çekirdek, toplam ~2750 kare).

## Görsel dil (S-033 Taneli Gradyan — `ref/s33.png` örnek görsel)
- Kontursuz düz biçimler; ton yalnız **tane yoğunluğuyla** (gölgeye doğru ikinci rengin taneleri sıklaşır, en parlakta açık tane).
  Geniş alanlar sakin: tane ya seyrek ya neredeyse dolu; orta yoğunluk yalnız geçişlerde. Işık **sağ üstten**.
- Palet: krem, şeftali, mercan, hardal, zümrüt, petrol, gök mavisi, çivit (+ manaya göre: night, deep, wood, rose, gold, teal...).
  Her rengin rolü sabit (taşta şeftali→çivit gölge, yeşilde petrol gölge, ışıkta krem/hardal).
- Derinlik: 3–5 paralaks katmanı; uzak katmanlar hava perspektifiyle soluk ve serin.
- **Döngüler hiç durmaz** (2. vites): ot/yaprak salınımı 1–3°, su parıltısı, bulut kayması, buhar, nefes (bob), kuş; farklı fazda, 1,5–4 sn.
- Girişler: küçük öğe `pop(t, t0, 0.15)` (sıfırdan ölçeklenip hafif taşar ve oturur); büyük öğe 0,5–0,9 sn kayarak/maskeyle/dönüşerek.
  Kamera yolculuğu `cam_curve` (~%35 hızlanma, sonra yavaşlayarak oturma). Sakin planda itme/çekme saniyede %2–8. Sarsıntı yok.
- Kesmeler düz kesme ve cümle sınırında (timeline.py'deki sınırlar sabittir; değiştirme).

## Kompozisyon (her karede)
- **Mana bandı**: ekranın y = 1075–1345 aralığı (yazı merkezi y≈1210) her an **sakin, yaklaşık tek tonlu, orta-koyu** olmalı
  (fildişi yazı okunacak). Açık/koyu sınırı, parlak nesne, hızlı hareket bu banda düşmez. Zemin çizgisi (ayak, sofra) genelde ekran
  y ≈ 980–1050'de, yani bandın hemen üstünde.
- Odak karenin üst-orta bölümünde; odak ve önemli her şey **güvenli alanda**: üstten 290, alttan 670, soldan 50, sağdan 190 px içeride.
- Alt bölüm (1345–1920) boş değil: ön plan (ot, çiçek, çalı, zemin) ama önemsiz ve sakin.
- İlk kare dolu ve tasarlanmış.

## Edep (kesin)
- **Allah ile ilgili hiçbir şey görselleştirilmez**: "Hâlık-ı Zülcelal", "Rezzak", "rahmet", "esma-i hüsna", "sıfât-ı mukaddese" okunurken
  ekrana O'nun için hiçbir şey gelmez; ışık, parıltı, hale, yukarıdan inen ışık, göğe dönen kamera, madalyon/süslü daire, hat levhası YOK.
  O anlarda görsel mahlukta/nimette kalır ya da sakince sürer (yalnız döngüler ve başlamış kamera hareketi).
- Adamın başının arkasında güneş diski, parlak daire ya da ışık lekesi olmayacak (hale gibi okunur). Kalpteki iman/muhabbet ışığı yalnız
  **göğüste**, yumuşak, ışınsız; başa ulaşmaz.
- Yalnız bu tek adam figürü (erkek, sade). Başka insan, melek, kanatlı varlık yok. Mistik öğe yok (sihirli lamba, kristal küre, burç,
  takımyıldız çizgisi, sihir parıltısı, hale...). Seccade/kitap gibi mukaddes nesneler saygılı: şaka malzemesi değil.
- Yazı YOK (kelime manaları dışında): kitap sayfalarında okunur yazı, seccadede yazı, levha yok.
- Mecaz lafzıyla değil manasıyla: "duygular eller gibidir" → el çizilmez; adam bakar/dinler, nimetler önüne serilir.

## Mana girişleri (video saniyesi) — her birinin [giriş−0,4 , giriş+0,8] penceresinde YENİ olay/kesme başlamaz
1.86 kulluk · 2.54 sonra verilecek ödülün başlangıcı · 5.50 önceki nimetin sonucudur · 12.59 kullukla · 13.17 görevliyiz ·
15.99 bütünüyle iyilik · 16.87 varlığı · 17.99 sonsuz büyüklük sahibi Yaratıcı · 22.15 rızık veren · 23.43 yiyecekleri ·
24.49 nimet sofrası · 38.84 yeryüzü · 40.18 nimet sofrasını · 50.27 görünen ve görünmeyen âlem · 52.25 nimet sofrası ·
53.77 insanlık midesinin · 64.38 beslenen · 65.94 en büyük insanlık · 70.32 yaratılmışlar dairesi · 72.44 Allah'ın güzel isimleri ·
73.66 kutsal sıfatlarının · 75.26 kapsayan · 76.38 nimet, mutluluk ve lezzet sofrası · 79.34 açmıştır · 85.47 sonsuz ·
86.53 nimet, mutluluk ve lezzet sofrası. (Tam çizelge: manalar.json; kelime zamanları: kelimeler.json, ses saniyesi = video − 0.5)

## Ortak dünya ve süreklilik
Aynı adam (figure.py), aynı bahçe dünyası (A'daki şafak bahçesi, yol, tek ağaç ve seccade), aynı **sofra**: C'de tanıtılan yuvarlak
sofra bezi (mercan/krem kenarlı) üstünde alçak, yuvarlak ahşap sini. Işık: A–C sabah, D akşam altını, E gece, F1 şafak, F2 gün, G akşam
alacası. Adam her planda sağa bakar.

---
## PLANLAR (her plan kendi dosyasında; olay zamanları öneridir, pencere kurallarına uyarak ince ayar yapılabilir)

### B — 8.0–14.4 · "Evet, biz ücretimizi almışız. Ona göre hizmetle ve ubudiyetle muvazzafız."
Daha yakın (figür ~1.25 ölçek). A'nın sonundaki yerin devamı: tek ağacın altında seccade; yanında hasır sepet dolu meyve ve bir somun
ekmek = **peşin alınmış ücret**. Olaylar: 8.0 kesme (adam yürüyerek seccadeye yaklaşır) · 9.0 grup: ağaçtan iki meyve sepete düşer
(9.0, 9.4) · 10.3 adam seccadeye basıp durur (yürüyüş → duruş, yumuşak) · 11.3 kollarını bağlar (kıyam; profilde ön kol karna, kısaltılmış) ·
12.19–13.97 yeni olay yok · kamera baştan sona yavaş itme + hafif kayma. Döngüler: yaprak, ot, sepet üstünde ışık tozu, kuş dalda.

### C — 14.4–28.3 · "Çünkü ey nefis! Hayr-ı mahz olan vücudu sana giydiren Hâlık-ı Zülcelal, sana iştihalı bir mide verdiğinden Rezzak ismiyle bütün mat'umatı bir sofra-i nimet içinde senin önüne koymuştur."
Aynı ağacın gölgesinde bir kilim; adam diz çökmüş oturur (sağa bakar); önünde yuvarlak sofra bezi ve boş ahşap sini.
Olaylar: 14.4 kesme: kilimde boş yer, havada ince krem/şeftali taneler süzülür · 14.5–15.5 **"vücud giydirmek"**: taneler toplanır,
figür tane eşiğiyle (noise < ilerleme) belirerek bedenlenir; ışık/parıltı yok, sakin (15.59'dan önce biter) · 15.59–18.79 yeni olay YOK
(Hâlık-ı Zülcelal okunurken hiçbir şey) · 18.9 kamera yolculuğu: adamdan sağdaki boş siniye kayar (18.9–21.6) · 19.9 grup: sinide yemekler
belirir (ekmek 19.9, nar-üzüm kâsesi 20.25, ibrik 20.6, hurma-incir tabağı 20.95, buharlı çorba 21.3) · 21.75–25.29 yeni olay YOK
(Rezzak okunurken hiçbir şey) · 25.4 adam yakın eliyle ekmeğe uzanır · 26.6 kamera geri çekilmeye başlar (kesmeye kadar sürer).
Döngüler: buhar kıvrımları, yaprak gölgeleri, nefes.

### D — 28.3–44.9 · "Sonra sana hassasiyetli bir hayat verdiğinden o hayat dahi bir mide gibi rızık ister. Göz, kulak gibi bütün duyguların, eller gibidir ki rûy-i zemin kadar geniş bir sofra-i nimeti, o ellerin önüne koymuştur."
Akşam altın ışığı. Adam bir tepenin başında AYAKTA (solda, ön planda), yanında küçük sofra; önünde **yeryüzü bir sofra gibi serili**:
yamalı tarlalar (hardal buğday, yeşil), meyve bahçeleri, bağ sıraları, kıvrılan nehir (gök mavisi, krem parıltı), arı kovanları,
otlayan koyunlar, çatılı köy, uzakta deniz ve dağlar. Olaylar: 28.3 kesme (kamera ~1.6 yakın: adam + küçük sofra) · 28.4 kamera yolculuğu:
geniş açıya çekilir (28.4–31.8) · 32.8 grup: kuş sürüsü vadiyi geçer · 34.0 rüzgâr dalgası buğday tarlasında ilerler · 35.3 adam başını
araziye çevirir (göz) · 36.4 grup: ayaklarının dibinde çiçekler açar (36.4, 36.75, 37.1) · 37.6 kamera yolculuğu: yükselip daha da çekilir,
ufkun kavsi görünür — bütün yeryüzü bir sofra (37.6–41.4) · 41.3 grup: köyde ışıklar yanar (41.3, 41.6, 41.9) · 42.6 koyun sürüsü yer
değiştirir · 43.8 ilk soluk yıldızlar (E'ye geçiş). Nehir/parlak alan mana bandına düşmesin; banttaki arazi orta-koyu.

### E — 44.9–59.9 · "Sonra manevî çok rızık ve nimetler isteyen insaniyeti sana verdiğinden âlem-i mülk ve melekût gibi geniş bir sofra-i nimet, o mide-i insaniyetin önüne ve aklın eli yetişecek nisbette sana açmıştır."
Gece, aynı tepe: adam diz çökmüş, dizlerinde bir kitap (kapak #D68661 tonunda, sayfalarda okunur yazı yok), yanında pirinç fener.
Üstte yıldızlı geniş gök, samanyolu bandı (krem/lavanta tane), ay; aşağıda karanlık arazi, minik köy ışıkları. Bu gök âlem-i mülktür
(Allah'a işaret değil): yukarıdan inen ışık, ışın, takımyıldız çizgisi yok. Olaylar: 44.9 kesme (fener sönük, kitap kapalı) · 45.7 fener
yanar (sıcak ışıma yalnız fenerin çevresinde) · 46.8 kitap açılır · 47.9 kamera yolculuğu: adamdan yıldızlı âleme yükselir (47.9–50.9) ·
51.3 samanyolu hafifçe belirginleşir · 54.6 kamera yolculuğu: adama geri iner (54.6–57.5) · 55.7 **"aklın eli yetişecek nisbette"**:
fenerin sıcak ışık dairesi tepenin üstünde genişler ve bir sınırda durur (55.7–57.0) · 57.7 grup: dairenin içinde çiçek ve meyveler
görünür (57.7, 58.05, 58.4) · 58.9 adam sayfa çevirir. Döngüler: yıldız pırıltısı (yavaş, flaşsız), fener alevi titrer, çim.

### F1 — 59.9–69.5 · "Sonra nihayetsiz nimetleri isteyen ve hadsiz rahmetin meyveleriyle tagaddi eden ve insaniyet-i kübra olan İslâmiyet'i ve imanı sana verdiğinden,"
Yumuşak şafak. Çok çeşit meyveyle yüklü büyük bir ağaç (nar mercan, kayısı hardal, incir mor, üzüm salkımı lavanta, hurma).
Adam altında AYAKTA. Olaylar: 59.9 kesme (alçak, geniş) · 60.6 grup: dallarda meyveler belirir (60.6, 60.95, 61.3, 61.65) · 62.6 kamera
yolculuğu: yüklü dallar boyunca YATAY kayar (göğe doğru DEĞİL; "rahmet" okunurken kamera yukarı dönmez) · 63.6 grup: iki kuş dala konar,
meyveden yer (63.6, 63.9) · 66.8 kamera yolculuğu: adama döner (66.8–69.3) · 67.85 **iman**: adamın göğsünde yumuşak krem ışık yanar,
68.9'a doğru hafifçe büyür (ışınsız, başa ulaşmaz).

### F2 — 69.5–81.7 · "daire-i mümkinat ile beraber esma-i hüsna ve sıfât-ı mukaddesenin dairesine şâmil bir sofra-i nimet ve saadet ve lezzet sana fethetmiştir."
Kuşbakışı 3/4 görünüm: **bütün dünyanın üstüne serildiği dev yuvarlak sofra bezi** (perspektifte elips; kenarında sade, geometrik kenar
şeridi — madalyon/süslü daire DEĞİL, yazı yok). Üstünde tarlalar, bahçeler, nehir, deniz, dağlar, kasaba, meyve yığınları. Adam yakın
kenarda diz çökmüş, göğsünde krem ışık; mana bandı sofranın dışındaki sakin koyu zemine düşer, adam bandın üstünde kalır.
Olaylar: 69.5 kesme (adam ve sofranın kenarı yakın) · 69.6 kamera yolculuğu: geri ve yukarı çekilerek bütün daireyi gösterir (69.6–72.9) ·
72.04–77.18 yeni olay YOK (esma-i hüsna ve sıfatlar okunurken yalnız döngüler) · 77.3 grup: dairenin çevresinde meyve ve ekmek yığınları
belirir (77.3, 77.6, 77.9, 78.2) · 80.2 **"fethetmiştir"**: sofra bezinin kenarı dışa doğru açılır, daire genişler (80.2–81.3).

### G — 81.7–91.72 · "Sonra imanın bir nuru olan muhabbeti sana vermekle, gayr-ı mütenahî bir sofra-i nimet ve saadet ve lezzet sana ihsan etmiştir."
Akşam alacası. Yakın: adam sinisinin başında diz çökmüş, göğsünde krem ışık. Olaylar: 81.7 kesme · 82.5 **muhabbet**: göğüsteki ışık
kremden sıcak güle döner ve yumuşakça büyür (82.5–83.5) · 83.6 kamera yolculuğu: uzun geri çekiliş (83.6–87.5), sonra yavaşlayarak sürer:
**ufka kadar sonsuza uzanan sofralar ve bahçeler**, fenerli ağaç sıraları, sisle kaybolan uzaklık · 84.6 grup: fenerler sıra sıra,
uzaklaşarak yanar (84.6, 84.9) · 87.4 grup: sıralar boyunca meyve/çiçek açar (87.4, 87.75, 88.1, 88.45) · 89.0 kuş sürüsü uzaklara uçar ·
91.72'de kapanışa kesme. Son 1 sn sakin (kamera çok yavaş).

---
## 2. TUR — KESİN KAPILAR VE ORTAK NOTLAR (2026-12-16; yukarıdakilerle birlikte geçerli, çelişirse bu bölüm geçerli)

### A) Dinamiklik kapısı (skill'in "Son kontrol" maddesi — tutmazsa video teslim edilemez)
İlk turda bütün planlar hedefin ALTINDA ölçüldü (yarım çözünürlük önizleme, `tools/dinamiklik_olc.py`):
A %2.75 · B %1.70 · C %2.41 · D %0.70 · E %1.50 yerel alan medyanı (hedef %4–10); kamera yakınlaşması 0.9–1.9 %/sn (hedef itme/çekme %2–8/sn); E'de kamera hareketli %69 (hedef ≥70), durgun %7 (hedef ≤5).
**Her plan için kapı** (önizleme: `python3 render.py seg T0 T1 previews/<kod>_prev.mp4 0.5`, ölçüm: `python3 tools/dinamiklik_olc.py previews/<kod>_prev.mp4`):
- yerel alan medyanı **≥ %4.5** (≤ %10). Yalnız C ve F2'de (planın yarısı edep penceresi) **≥ %3.5** kabul; ama bütün videonun medyanı ≥ %4 olmalı.
- kamera hareketli **≥ %75**, durgun **≤ %3**; sakin itme/çekme saniyede **%2–8**; kamera yolculuğu ~1 ekran / 3–3,5 sn.
- Ölçüm aracı DEĞİŞTİRİLMEZ ve kandırılmaz: her karede yeniden rastgele tane, titreyen doku, flaş, yanıp sönme, hızlı renk değişimi YASAK.
**Neden düşük çıktı:** araç 0,25 sn arayla, 360 px genişlikte, kamera düzeltmesinden sonra >14 gri seviye değişen pikselleri sayar. 1–3°'lik yavaş
salınımlar ve yeşil üstüne yeşil hareketler bu eşiği neredeyse hiç geçmez. **Manayı gölgelemeden yükseltmenin yolları** (hepsi döngüdür, olay sayılmaz):
1. **Paralaks:** kamera hareket ederken farklı derinlikteki taneli katmanlar birbirine göre kayar ve en büyük, en doğal katkıyı bu verir. Derinlikleri
   belirgin ayır: uzak 0.3–0.6, orta 0.8–1.0, ön plan 1.4–2.2 (alt bölümde ve kenarlarda, bandın DIŞINDA). Kamera hızını hedef aralığa çıkar.
2. **Rüzgâr dalgaları:** tarla, çayır, ot ve taç üstünde ilerleyen yumuşak bir ışık–gölge kuşağı. Alanı geniş tut; bandın dışında 20–40 gri seviye
   kontrast, bandın içinde düşük. Otlar dalga geçerken 4–8° eğilsin; uçlar açık tonla parlasın.
3. **Bulut gölgeleri:** gündüz planlarında araziyi yavaşça geçen büyük, yumuşak, taneli koyu lekeler.
4. **Canlı öğeler:** kuş sürüleri, kelebek, düşen yaprak, sakin polen ve toz zerresi akışı, baca dumanı, su parıltısı, koyunlar; figürde nefes,
   göz kırpma, etek ve yen salınımı.
5. Hareketin çoğu **üst ve alt bölümde** olsun; mana bandında (y 1075–1345) düşük kontrastlı ve yavaş kalsın. Her eklemeyi "manayı gölgeliyor mu?" diye
   sına; odak tek kalır.
Ölçümü raporla: `kamera hareketli | yakınlaşma | kayma | yerel medyan | durgun`. Ayrıca kapıyı geçen son önizlemenin yolunu yaz.

### B) Figür sürekliliği ve kusurları
- `figure.py` güncellendi: **ayaklar çıplak ayak (ten rengi `skin`/`skin2`)**, çünkü seccadeye ve kilime ayakkabıyla basmak edebe aykırıdır.
  Diz çökmüş oturuşta arkadaki ayak tabanları `skin2`. El artık ayrı parça (`hand_near/hand_far`), bu yüzden `fs` kısaltması eli basıklaştırmıyor.
  Ayakta (`step=None`) ayaklar hafif ayrık. **Yerel figür kopyası olan planlar (C, D, E ve kopya yapan herkes) bu üç değişikliği kendi kopyasına
  uygulamalı.**
- Figür bütün videoda **aynı kişi**: takke (krem), sakal (`hair`), cübbe (`robe/robe2/deep/lav`), kuşak (`teal`), ten, oranlar aynı. Yüksek
  çözünürlüklü yerel kopya serbest (C'nin `_parts_hi`/`kneel_figure` 1.5x yaklaşımı), ama siluet, oran ve renk değişmez.
- Yürüyüşte ayak kayması ("moonwalk") olmayacak. Doğrusu B'nin `foot_state` yaklaşımı: adım planı gövdenin konumuna bağlı, yere basan ayak dünyada sabit.
- Kol ve elin her uç karesine tam boy bak: boru gibi görünen kol, kopuk eklem, gövdeye gömülen el olmayacak.

### C) Sofra ve dünya sürekliliği
- Sofra C'deki tasarımdır (`shots/shot_c.py`: `_cloth` mercan/krem yuvarlak bez, `_sini` alçak yuvarlak ahşap sini, yemekler). Başka plan bunu
  kendi önekiyle ve **aynı biçimle** çizer. Kodu kendi modülüne kopyala; C'nin `assets/c_*.png` dosyalarını doğrudan okuma, çünkü C eşzamanlı güncelleniyor olabilir.
- C, A'nın `assets/a_far.png, a_mid.png, a_meadow.png, a_cloud0/1.png, a_tree0-2.png` dosyalarını doğrudan okuyor. A'yı düzelten ajan bunları
  aynı ad, boyut ve çapayla, atomik biçimde (geçici dosyaya yazıp `os.replace` ile) günceller; `rm assets/a_*` YAPMAZ.

### D) Çalışma düzeni (aynı anda 4 ajan çalışıyor)
- Scratchpad'de yalnız `/tmp/claude-0/s/278644516734/scratchpad/<kod>_<aşama>/` altında çalış (ör. `.../f1_build/`); başka klasöre yazma.
- Yalnız kendi `shots/shot_<kod>.py` dosyanı, kendi `assets/<kod>_*` önbelleğini, `previews/<kod>_prev*.mp4` ve `keyframes/` altındaki kendi zaman aralığının
  karelerini (ve `keyframes/contact_<KOD>.png`) değiştir. Paylaşılan dosyalar salt okunur. **Git işlemi yok.**
- CPU 4 çekirdek: aynı anda en fazla **bir** render süreci çalıştır. Uzun önizlemeyi arka planda başlatıp bitmesini bekle.
- Tam boy kare süresi en çok ~1,2 sn.
- Komşu planlarla kesme: kesmeden önceki son kare ile ilk kareyi yan yana koy (ör. `render.py frames 28.27 28.3`). Işık, adam ve dünya tutarlı mı bak.

## 3. TUR — KANONİK FİGÜR VE MOTOR (2026-12-16, ana oturum)

**A) Kanonik figür = figure.py (yeni).** D denetiminde kolların anatomik olarak çok uzun olduğu bulundu (parmak ucu diz hizasında).
D'nin düzeltilmiş adamı figure.py'ye taşındı; artık bütün planlar AYNI KİŞİDİR ve şu ölçülere uyar:
- `figure.build_parts(k=1.0, rim=None)`: k çözünürlük çarpanı (çapalar k ile ölçeklenir; Node'a scale=s/k ver), rim = None ya da
  (ten_kenar_rengi, kumaş_kenar_rengi) — sahnenin ışığına göre kenar parlaması. Parçalar: head, body, sitbody, uarm_near/far,
  farm_near/far, hand_near/far, foot, foot_far, lid (göz kırpma; başın yerelinde (82,62)).
- Ölçüler: `UARM_L=62` (omuz→dirsek), `FARM_L=50` (dirsek→bilek); `SHOULDER=(84,52)` gövde yerelinde, `ELBOW=(30,76)` üst kol
  yerelinde (ön kol pivotu), `WRIST=(31,60)` ön kol yerelinde (el çapası). Ön kol görüntüsüz bir Node'dur, çocukları [el, yen]:
  **el yenin ARKASINDA** çizilir (yarıya kadar yenin içinde). Ayakta: parmak ucu yerden boyun ~%38'i, dirsek ~%56, kuşak gövdede
  y 118–135.5. Sakal elmacık altından başlar (yanak açık), renk hair→wood %30, ince bıyık ve ağız boşluğu. Yen bileğe doğru açılır.
  Gövde çok hafif S. Oturuş gövdesinde (sitbody) kuşak aynı yükseklikte, arkada İKİ ayrı çıplak ayak tabanı.
- `figure.figure(...)` (A ve B bunu kullanır) yeni parçalarla çalışır. Yerel kopyası olan planlar (C, E, F1, F2, G):
  yerel parça çizimini `figure.build_parts(k=KF, rim=(...))` ile DEĞİŞTİR (kendi önbellek adınla sakla) ya da birebir aynı
  geometriyi kullan; kendi poz/IK kodunu yeni kol boylarına göre yeniden ayarla (uzanma, tutma, kitap, sepet: el hedefe
  değmeli; eski 98/102 boylarına göre yazılmış açıları yeniden çöz). Sahneye özgü renk notu (ışık, gece tonu) serbesttir ama
  biçim ve oran aynı kalır. Kontrol: figürün göründüğü her olay anında tam boy kare + uç pozlar.

**B) engine.blit artık trilinear.** Sert mip eşiği yakınlaşmada dokuyu tek karede keskinleştirip yumuşatıyordu. Artık iki mip
seviyesi kesirli log2 ölçeğe göre önçarpımlı harmanlanıyor (sc 0.66→0.46), büyük çıktılar cv2 ile dönüştürülüyor ve kırpma
tuval boyutuna göre yapılıyor (global W,H değil). D ve F1'in yerel dblit kopyaları kalabilir.

**C) Kesme sürekliliği (tam video denetimi bunlara bakacak):** aynı kişi (oran, kıyafet, renk), ışığın saate göre mantıklı
ilerleyişi (şafak → gün → akşam → gece → ...), kesmede kamera hızının sıçramaması, mana bandının kesmenin iki yanında sakin olması.

## 4. TUR — BİTİRME (2026-12-23; çelişirse bu bölüm geçerli)

**Durum:** D ve E bitti (dokunma). A yarım (çiziciler ve figür hazır, `build()` yok). B eski sürüm, hiç düzeltilmedi. C, F2, G büyük ölçüde yeniden
yazıldı, son düzeltme ve doğrulama eksik. F1 bitti ama hâlâ ESKİ figürü kullanıyor. Denetçi bulguları (JSON): `/tmp/claude-0/s/278644516734/scratchpad/reviews/review_<KOD>.json`.

**A) Çalışma disiplini (önceki iki tur kullanım sınırına takılıp yarım kaldı):**
- Önce BİTİR, sonra cilala. Her kayıtta modül çalışır durumda olsun (`python3 -c "import shots.shot_<kod> as m; m.build()"`). Büyük yeniden yazımı
  scratchpad'de yap, çalışınca `cp` ile yerine koy.
- `notlar/<kod>.md` dosyasına her aşamada 3–8 satır yaz: ne bitti, ne kaldı, nerede. Oturum kesilirse sonraki ajan oradan sürer.
- Bağlamı koru: SKILL_risale.md'nin tamamını okuma (kurallar bu dosyada özetli; gerekirse grep ile tek bölüm). Kareleri küçültülmüş yan yana
  montajla incele (4 kare × 540 px tek PNG), tam boy yalnız kırpıntı. Aynı şeyi iki kez ölçme. Hedef: ~120 araç çağrısından az.
- Zaten iyi olanı yeniden tasarlama; bulguyu kapat, ölç, geç.

**B) Figür:** `figure.py`'de diz çökmüş oturuşun ayakları yenilendi: yere yatık iki çıplak ayak, parmaklar geride, topuk cübbenin altında
(`figure.sole_poly('near'|'far')`, `figure.sit_poly()`); eski yumurta biçimli tabanlar gitti. Kendi figür önbelleğini sil (c_fig2_*, f2_cfig_*, g_fig2_* silindi,
kendiliğinden yeniden üretilir). Sol uç ~8 birim daha geride: sol güvenli kenarı kontrol et.

**C) Göğüs ışığı (F1, F2, G ORTAK):** kanonik tanım `shots/shot_f2.py` içindeki `_heart_glow` (dolu, yumuşak krem çekirdek + seyrek düşük kontrastlı krem/şeftali
tane), `HEART=(111, 84)`, `HEART_FIG_H=438`; çizim sırası gövde → ışık → yakın kol. Sert beyaz benek, yıldız, sim tozu gibi okunmayacak; sıcak krem bir ışıltı.
F1 bunu birebir kopyalar; G aynı ışıkla başlar, "muhabbet"te sıcak güle döner.

**D) Ön plan öbekleri:** ot, çalı ve çiçek sprite'larının tabanı DÜZ KESİK bitmez (F2 ve G'de alt bölümde yatay kesik kenarlar görünüyor, eski grass_img de öyle).
Taban zemine karışır: bıçaklar farklı yükseklikte başlar, en alt %15–20 zemin rengine taneli geçişle erir ya da kadrajın altına taşar.

**E) Aynı yer, aynı nesne (A–B–C):** ağaç, sepet, seccade, gök ve sabah ışığı üç planda aynı yerdir. A'nın çizicileri (tree_build + LT_*, _basket, _seccade, _sky,
_far/_mid, _hedge) ortak tasarımdır; B bunların yerel kopyasını kullanır. C'nin tacındaki rüzgârla açılan sıcak ışık öbekleri (LitWave) üçünde de olabilir.

**F) Bitti sayma koşulu:** check_events temiz; `render.py seg T0 T1 previews/<kod>_prev.mp4 0.5` + `tools/dinamiklik_olc.py` kapıyı geçiyor (yerel ≥%4.5; C ve F2 ≥%3.5);
delik testi (parlak macenta zeminle hiçbir karede kadraj içinde boşluk/kenar çizgisi yok, üst ve alt satırlar dahil); olay anları, mana girişleri ve kesmenin iki yanı
gözle incelendi; edep pencereleri temiz; mana bandı sakin; `notlar/<kod>.md` güncel.
