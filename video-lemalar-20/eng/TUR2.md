# 2. TUR — alt yarının yeniden kurulması ve kalan kusurlar

Birinci turda sahnelerin ÜST yarısı güçlü çıktı; ALT yarısı değil. Bu turun işi budur. Olay zamanları, sahne sınırları, edep kuralları ve
2. vites ölçüleri BRIEF.md'deki gibi aynen geçerlidir; bu dosya BRIEF'in "Mana bandı" ve "Kompozisyon" maddelerinin YERİNE geçer.

## A. Sorun
Neredeyse her sahnede yazının arkasında düz, yatay, alt ve üst kenarı birbirine paralel KOYU BİR ŞERİT, onun altında da yatay dalga çizgili turuncu bir
levha var. Sonuç: (1) yazı bir şerit/kutu üstünde duruyor gibi — kullanıcı kuralı "kutu, şerit, bant YOK"; (2) kare "katlı pasta" gibi, derinliksiz ve
bütün sahnelerde aynı; (3) gece zeminleri su yüzeyine benziyor. Kurzgesagt'ın en iyi karesinin yanında gerideydi.

## B. Yeni kural (zorunlu)
1. **Şerit yok.** Koyu alan bir kumulun gölgeli yüzüdür. Üst kenarı belirgin kavisli bir sırt, ALT kenarı ÇAPRAZ, S kıvrımlı ön yamaçlardır.
   Karede birbirine paralel iki yatay kenar kalmayacak; en az bir ön yamacın sırtı belirgin eğimli (yatayla ~15–30°) olacak.
2. **Sakinlik yalnız YAZI KUTUSUNDA** (tam genişlikte değil) ve yalnız o mana ekrandayken gerekir. Kutular (y): tek satır 1130–1250 · iki satır 1042–1250 ·
   üç satır 1000–1294; genişlik yazı kadar (+26 px). Kutu orta-koyu ve sakin kalsın; dışında (ör. x<200, x>880) yamaçlar daha yukarı çıkabilir.
   Mana olmayan sahnelerde (S01, S09) ve mana aralarında koyu alan zorunluluğu YOK. Ölç: `node tools/bant.js SXX` → hepsi geçmeli (karşıtlık ≥4,6, yayılım ≤34).
3. **Koyu yüz düz levha değil:** üstte serin-leylak, altta kumdan yansıyan sıcak tona geçen degrade; içinde zirveden kıvrılarak inen düşük kontrastlı ikinci
   sırt (ΔL ≤ %5); sırta paralel ince dalgacıklar (Z.slopeRipples). Koyu alanın yüksekliği gerektiği kadar (tipik 350–550 px), daha fazla değil.
4. **Ön yamaçlar:** `Z.hump` ile 2–3 tepe, farklı p (1.3 / 1.6–1.8), biri ışıklı biri gölgeli yüzünü gösterir; sırtlarda ince ışık çizgisi (rim). `Z.near` ile
   çiz: yatayda gerçek paralaks, dikeyde yer ekranda tutulur (yakınlaşma ön planı kadrajdan itmez).
5. **Köşe bitkileri** (p≈2.1, `Z.near(ctx,cam,2.1,1920,1920,…)`): iri, iki tonlu ot kümeleri; sahnenin manasına göre agave, saz, çiçek, kuru dal. Karede denge:
   köşeleri çerçevelesin, ortayı ve odağı kapatmasın; uçları yazı kutusuna girmesin.
6. **Sahneler birbirinin kopyası olmasın:** yamaçların yönü (sol/sağ), sayısı, bitkileri ve paleti sahneden sahneye değişsin; dil aynı kalsın.
7. Gecede zemin KUM gibi okunmalı: parlak beyazımsı yatay tüller (K.sandVeil) ve yüksek kontrastlı dalga çizgileri yok; ay ışığı alan yamaç yüzü + koyu gölge yüzü + rim + bitki.
8. Canlılık yine ≥%4: kaynaklar çapraz sırtların paralaksı, salınan bitkiler (sway 1.4–2), sırttan savrulan ince kum (yazı kutusunun dışında), akan taneler.

**Örnek: `scenes/S01.js`** (yeniden kuruldu: %100 kamera, yerel %4,7). Kareleri: `../kontrol/son/S01b.png`, `../kontrol/son/k_005.70.png`. ÖNCE bunlara bak; çıta budur.
API: `zemin.js` başındaki açıklama (Z.spline, Z.near, Z.face, Z.hump, Z.slopeRipples, Z.haze, Z.tuft, Z.reeds, Z.agave, Z.flower, Z.leafy, Z.pebbles). Bitki örnekleri: `../kontrol/son/bitki.png`.
S01'den kalıp:
```js
const H1 = Z.spline([[-900,1290],[-430,1168],[-120,1270],[60,1376],[240,1462],[480,1556],[820,1648],[1300,1730],[1900,1790]]);   // dünya x → y (yRef=1400)
Z.near(ctx, cam, 1.35, 1400, yS, q => { Z.hump(ctx, { prof: H1, peak: -430, light: L, lit:'#EDB27E', lit2:'#E09E6A', shade:'#B9775A', rs:150, t:lt,
  ripples:{ d0:26,d1:640,rows:13,flat:.55,flatY:1560,speed:-9,col:'#B9744B',a:.55,colLit:'#FFE0B4',aLit:.55,thick:6,amp:7,len:360,seed:9,persp:1.35,x0:-500,x1:2000 },
  rim:{ col:'#FFE3BC', w:5, ph:1.2, x0:-420, x1:1500 } }); Z.tuft(ctx,{…}); });
```
Yamacın yönünü kameranın kaymasına göre seç: kamera sağa kayarken soldan yükselen yamaç zamanla kadrajdan çıkar, sağdaki girer. `q.toS(x,y)` bir noktanın ekrandaki yerini verir.
Ortak değişiklikler (yapıldı, sen dokunma): K.fog'un alt kenarı artık yumuşak; K.grass ve sazlar iki tonlu yeni bitkiler; bulutlar S-135 biçiminde; güneşte iki soluk halka.
K.shrub'ın yuvarlak lekeli çalısını kullanma; yerine Z.tuft / Z.agave / Z.leafy.

## C. Sahne sahne yönerge
**S02 (gece)** Kum saatinin durduğu sırtın yüzü lacivert; sağdan ay ışığı alan bir yamaç, solda gölgede bir yamaç. Palet: ışık #3C4A7C→#2F3B66, gölge #20284A, rim #93A4D2; bitki #161D38/#4F5F94. Bütün beyazımsı tülleri kaldır.
**S03 (aynı yer, sıcak)** S02 ile AYNI geometri (eşleşen kesme bozulmasın), sıcak palet; ateşe bakan yamaç kenarı ılık ışık alır. 13.2'de kum saati sol kenarda yarım kalıyor: kadrajı, saat ya tam ya da bilinçli küçük bir pay kalacak biçimde düzelt.
**S04 (şafak)** Pembe-şeftali yamaçlar; kum saatinin durduğu tepe belirgin kavisli olsun (masa gibi düz değil).
**S05** Taş döşeme ve pencere kompozisyonu iyi; şerit değil, kalsın. Yalnız: 17.6–21.5 arasında iki satırlı mananın üst satırı mazgallı gölge kenarına yaklaşıyor → gölge kenarını ~40 px yukarı al (y ≤ 1000); alt yarıya biraz zenginlik (döşemede solmayan küçük ayrıntı: saksı, dökülmüş yaprak, ot).
**S06** (1) Kum dalgası kaya/uçurum gibi görünüyor — sahnenin en zayıf yeri. Baştan çiz: S12'deki toz cephesi gibi kabarcıklı, yuvarlanan, iki üç tonlu bir kum fırtınası duvarı (haboob); kabarcıklar dönerek öne devrilir, tabanı yere karışır, önünde savrulan kum; yıkıntıları örter ve gömer; gri-bej tonlar. (2) Mor-gri şerit ve içindeki köşegen çizgiler kalksın; ön yamaçlarda kuma yarı gömülü sütun tamburu, başlık, kırık taş. (3) 32.6 sonrası gök boş: uzakta gömülmüş sütun uçları, pus katmanları.
**S07** (1) Üç satırlı iki uzun mana (37.16–43.0) açık zemine biniyor (bant.js: karşıtlık 1.1 ve 2.0). Bu aralıkta kutu y 1000–1294 tamamen orta-koyu olmalı: yolcunun sırtını, fincan/iğnenin zeminini ve çayırın kenarını ~60 px yukarı al (koyu yüz y ≤ 985'te başlasın); iğne ve kulp yazının arkasından geçmesin. 38.4–39.3 fincan açılışında ve 41–42.6 iğne deliğine girişte de kutu koyu kalmalı (gerekirse koyu ön yüz bu geçişte sabit bir ön katman olarak dursun). (2) Üç bölümde de çapraz ön yamaçlar. (3) Çayırda ön plan S-135 örneğindeki gibi zengin: iri beyaz-pembe çiçekler (Z.flower), oval yapraklı dallar (Z.leafy), doygun yeşil yamaçlar. (4) Çayırdaki ağaç basit bulut gibi; `lib_G6.js`'deki ağacın diline (öbekler, iki üç ton, uçta yapraklar) getir.
**S08** Vaha kıyısı: kıyı yüzü + sağdan inen ışıklı yamaç, sol önde saz öbeği; batışla birlikte renkler gül-mora döner.
**S09 (mana yok)** Koyu bant gerekmiyor: havuzu sahnenin yıldızı yap. Daha büyük (yaklaşık 850×360 px), kare ortasında (y ~900–1300); yansımadaki açmış lale ve güneşli gök net, büyük ve güzel; damlayla dağılması belirgin. Önde çapraz yamaç, saz ve taşlar.
**S10 (gece)** S02 gibi ay ışıklı yamaçlar; suya benzeyen çizgiler kalksın.
**S11** (1) İlk çekilmede alt yarı boş ve çizgili bir levha: ön yamaçlar kur. (2) 71.6–73.1 geçişinde karenin alt %40'ı dümdüz bej: orada da tepeler sürsün. (3) Son kompozisyonda sırtlar pul gibi eş aralıklı duruyor ve altında 800 px'lik düz levha var: tepeler öne geldikçe büyüyerek karenin altına kadar sürsün; yazı en yakın büyük kumulun gölge yüzünde kalsın. (4) bant.js'te "ayrılık" 4.4 → ≥4.6.
**S12** (1) Bahçe sahnesinde çapraz ön yamaçlar. (2) Son kompozisyon: yıkık bahçeler ince bir şeritte kalıyor, karenin %60'ı boş. Bahçe sıraları y≈1020'ye kadar insin; en önde, sol ve sağ alt köşelerde koyu siluet olarak yakın bir yıkık duvar parçası ve kuru ağaç dalları (yazı kutusunun dışında) "hadsiz" derinliği versin. (3) bant.js: "her ne kadar", "ayrılıkları", "hatırlatır" 4.4 → ≥4.6 (yüzü biraz koyult).
**S13** Ön yamaçlarda da ayrılık izleri: solmuş laleler, kırık testi, sönmüş ocak; "doludur" okunur. Yolun altındaki kahverengi şerit kalksın.
**S14** (1) Solda kuru, sağda (pınar yanında) yeşeren zemin: kamera sağa gidince ön yamaçta yeşil otlar, yapraklar, birkaç çiçek. (2) Kervan/deve ağaç gövdesinin arkasında kalıyor: yerini ayarla. (3) Kuşların konduğu düz çubuk yerine taçtan doğal kıvrımla çıkan yapraklı bir dal. (4) Deveyi biraz daha özenli çiz (boyun, hörgüç, bacak eklemleri).
**S15** (1) "gerçekten sonsuz olan Allah'ın" iki satırının üstü açık yola biniyor (karşıtlık 1.7): yolu ~50 px yukarı al ya da koyu yüzü y ≤ 1015'te başlat. (2) Çapraz ön yamaçlar; edep aralığında ışık/gök olayı yok.
**S16 (final)** Yeşil hat ufka gidiyor; ön plan da artık YEŞERMİŞ olsun: kahverengi şerit yerine gölgede koyu yeşil bir çayır yüzü (#2F5E48→#3E7A58), önünde S-135 örneği gibi iri beyaz-pembe çiçekler ve oval yapraklar. Videonun en güzel karesi bu olmalı. Dere ağaçları gerçekten yansıtsın (şimdi silik); ufuk noktasında parıltı yok.

## D. Denetim (teslimden önce, her sahne için)
`tools/preview.sh SXX` (kamera ≥%70, yerel %4–10, durgun ≤%5) · `node tools/bant.js SXX` · `node tools/lint.js` · 0,5 sn'lik kontak sayfası ve en az 4 tam kareye gözle bak
(`node tools/trio.js /tmp/x.png 0.5 3 t1 t2 t3` hızlı bakış için). S01'in yeni karesinin yanına koy: geride kalıyorsa bitmemiştir. Bu makinede 4 çekirdek var ve başka ajanlar da
çalışıyor: aynı anda tek önizleme çalıştır. Yalnız kendi sahne dosyalarına ve kendi lib_GX.js dosyana yaz; zemin.js'te eksik gördüğünü kendi lib'ine ekle. Git kullanma.
