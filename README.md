# Nur-u Hakikat

Tek kod tabanından çıkan **web sitesi** ve **mobil uygulama** (Android + iOS).
Ana ekranın arka planı kullanıcının "Ege Kıyısı Ufuk" görselidir: 12 en-boy oranında hazırlanmıştır, her ekranda
oranı en yakın olanı gösterilir ve söz görselin içinde yazılıdır (`design/OLCULER.md`). Uygulama simgesi
`design/logo-kaynak.png` sarı logodur. Ana ekranın ekran görüntüsü: `npm run test:visual` → `test-results/ana-ekran.png`.

## Yapı

```
index.html                 Uygulama iskeleti (arka plan, ekranlar, alt menü)
src/main.ts                Yönlendirme (#/ ana ekran, #/oku, #/kenz, #/gunes, #/gunes/<kitap>/<sayfa>), geri tuşu, Capacitor ve PWA kurulumu
src/surum.ts               Yeni sürümün kimsenin işini bölmeden ekrana gelmesi (service worker)
src/gorseller.ts           Yüklenemeyen görselde kırık resim simgesi yerine zemin; ana görselin internetsiz açılışa saklanması
src/styles.css             Renkler, yazı tipleri, ana ekran ve alt menü ölçüleri (390 genişliğe göre, --u ile ölçeklenir)
src/assets/bg/             Ana ekranın arka planı: 12 en-boy oranı × 2 genişlik (AVIF / WebP), bir JPG yedek
src/assets/icons/          Düğüm (kullanıcının logosu; videolardaki soluk im). Alt menünün simgeleri (karası belli
                           sade dünya, güneş) ve düğüm (#dugum) index.html'in içindedir
src/assets/fonts/          EB Garamond 500/600/500 italik (başlıklar, kitap sırtları), Tinos kalın italik (okuyucu başlıkları),
                           Crimson Pro italik 400/600 ve PT Serif 700 (Güneş'teki söz ve levha) ve Encode Sans 500/600/700
                           (arayüz) — kendi sunucumuzdan
src/kenz/                  Kenz ekranı: arama (ara.ts; kelime bilgisi kelime.ts) ve kitap kitap video kütüphanesi (kutuphane.ts, kenz.ts)
src/gunes/                 Güneş: Risale-i Nur kütüphanesi (gunes.ts), PDF okuyucu (okuyucu.ts, pdf.ts: pdf.js) ve
                           levhanın açtığı "Hakikatin Kaynağı" sayfası (kaynak.ts; kesitler kaynak-kesitleri.ts)
src/assets/gunes/          Güneş'in Kur'an'ı ve Külliyat rafı: kullanıcının görselinden kesilmiş saydam WebP'ler (sırt yazıları silinmiş)
src/oku/                   Oku: dikey video akışı (akis.ts), sağa kaydırıp çıkma (kaydir-cik.ts, firlatma.ts), Neşret, üç
                           noktanın ayarları (hiz.ts: hız ve çözünürlük), Menba (menba.ts; resmi Güneş'tekinin aynısı)
content/oku/videolar.json  Oku akışındaki videolar (akış her açılışta karışık sırada); "Oku: video ekleme" bölümüne bakın
content/oku/metinler.json  Videoların okunan metni, satır satır ve saniyesiyle (Kenz araması ve kesitleri)
public/videolar/           Videolar (720×1280 H.264), kapak, paylaşım önizlemesi ve Kenz kartı (-kart.webp) görselleri;
                           480/ ve 360/ altındaki küçük çözünürlükler depoda yoktur, scripts/cozunurluk.mjs üretir
content/kitaplar/kitaplar.json  Güneş'te okunabilen kitaplar (PDF, sayfa farkı, içindekiler); "Güneş: kitap ekleme"
public/kitaplar/           Kitapların PDF'leri (<kimlik>.pdf)
vite/kitaplar.ts           Kitap listesini denetleyen, pdf.js yazı tipi/cmap dosyalarını derlemeye koyan eklenti
vite/oku-videolar.ts       Video listesini denetleyen, her video için paylaşım sayfasını (v/<id>/) ve bulunamayan adresin sayfasını
                           (404.html) üreten eklenti
public/icons/              Favicon, PWA ve Apple simgeleri (sarı logo)
resources/                 Android/iOS simge ve açılış ekranı kaynakları (sarı logo)
android/, ios/             Capacitor yerel projeleri
design/                    Tasarım kaynakları ve vektör logo (logo.svg, knot.svg)
scripts/compare-mockup.mjs Ana ekranın ekran görüntüsü (ilk tasarım maketiyle yan yana)
scripts/oku-test.mjs       Uygulamayı (ana ekran, Oku, Kenz, Güneş, okuyucu) gerçek tarayıcıda baştan sona deneyen test
scripts/kitap-ekle.mjs     Güneş'e kitap ekler: PDF'i kopyalar, sayfa sayısını ve içindekileri listeye yazar
scripts/cozunurluk.mjs     Videoların 480p ve 360p sürümlerini üretir (ffmpeg; önbellekli; sitenin derlemesinde çalışır)
```

Açılış **ana ekrandır** (`#/`): yalnız arka plan görseli (söz görselin içinde) ve alt menü; hiçbir sekme seçili
değildir. Alt menüdeki üç sekme ayrı ekranlar açar: **Oku** kâinat kitabını "okumak" için tam ekran kısa video
akışıdır, **Kenz** Risale-i Nur'dan videoların kütüphanesidir, **Güneş** Risale-i Nur Külliyatı'nın kendisidir:
kitaba dokununca dijital okuyucuda açılır.

Açık sekmeye yeniden dokunmak, telefonun geri tuşu ya da tarayıcının geri düğmesi ana ekrana döndürür. Kenz ile
Güneş arasında geçmek geçmişe kayıt eklemez (geri hep ana ekrana gider); ana ekranda geri tuşu uygulamadan çıkar.
Menüye ya da karta çift dokunmak tek dokunmak gibidir: ikinci dokunuş yeni açılan ekranda bir şeye basmaz.

## Kenz

Ayrı bir ekran: çok açık, ten rengi fildişi zeminde sade bir kütüphane (lacivert başlıklar, kutusuz satırlar, ince altın çizgiler). Videolar geçtiği **Risale-i Nur kitabına**,
kitapta da **bölümüne** göre gruplanır.

- Başlığın altında **arama çubuğu** (*Soru ya da konu yazın*): yazdıkça soruyla ya da konuyla ilgili videolar
  derlenir (kütüphane o sırada gizlenir; çarpı ya da Escape aramayı temizler). Arama videoların konularında (#),
  adında, geçtiği yerde ve okunan metninde (`content/oku/metinler.json`) yapılır, cihazda çalışır. Türkçe harfsiz
  ve ekli yazılan da bulunur (*sukur* → *şükür*, *şükrünü*; *namazın* → *namaz*; *kalp* → *kalbin*; *tanımak* →
  *tanıttırıyorlar*), günlük kelimeyle ya da tek harfi yanlış yazılan da (*hapishane* → *hapis*, *hastalk* →
  *hastalık*); en çok soru kelimesini karşılayan, konusunda geçen önce gelir. Hatırlanan bir söz yazılınca o sözün
  aynen geçtiği video başta, kesiti o sözden başlar. Doğru yazılmış kelime benzer yazılan başka bir konuya
  çevrilmez (*konser*, *vahiy*), Türkçe harfi başka olan kelimeyle karışmaz (*açı*, *acı*). Yazarken bir harfte
  sonuç çıkmazsa öncekiler ekranda durur. Her sonuç kütüphanedeki gibi bir karttır (görsel, süre, ad,
  geçtiği yer, konular); altında videonun metninden soruyla en alakalı kısa kesit (yaklaşık 24 kelime, cümle yarım
  kalabilir; eşleşen kelimeler vurgulu) yazar. İlgili video yoksa bunu söyler ve videosu olan konuları düğme
  olarak gösterir.
- Kitaplar RNK Neşriyat kütüphanesindeki sırayla gelir (Sözler, Mektubat, Lem’alar, Şuâlar, …); her kitabın başında
  küçük, yatık bir cilt sırtı (#D7787B, kalınlığı fotoğraftaki orandan), adı ve video sayısı vardır. Altında bölümler (ör. **ON YEDİNCİ
  LEM’A**), bölümlerde videolar; ikisi de kitaptaki sayfa sırasıyla (ör. Onuncu Söz, sonra Yirmi Birinci Söz'ün
  287, 288 ve 289. sayfaları).
- Kartta önizleme görseli ve süre, videonun adı (geçtiği yer: *On Yedinci Lem’a’dan*), kısım ve sayfa
  (*Altıncı Mesele · 203. sayfa*) ve konuları bulunur: konu listesinden bir ile üç konu, alt alta (*#İhlas*,
  *#Şefkat*; uzun konu kırılırsa devamı "#"in hizasından içeride sürer). Kartın tamamına
  dokununca video Oku'da açılır; sağa kaydırınca kütüphanede aynı yere dönülür.
- Bir bölümde tek video varsa geniş kart, birden çok video varsa yana kaydırılan bir raf gösterilir. Üç ve
  daha çok kitap olunca başta kitap fihristi çıkar (dokununca o kitaba kayar).
- Menünün arkası ve altı hep düz zemin rengidir; oradaki görünmeyen kartlara dokunulmaz (saydam kalkanlar),
  kaydırma oradan da başlar. Geniş ekranda kütüphane ortada 600 px'lik bir sütundur; kitap düğmeleri ve raflar
  kenarda kesilmez, alt satıra geçer (bir satırda dört kart).

## Güneş

Kullanıcının görseli: çok açık pembe zeminde mavi, kabartmalı bir Kur’an-ı Kerim; çevresine beyaz nur yayılır
(hemen çevresinde yumuşak, beyaz bir hale; ondan dışa doğru gitgide sönen bir aydınlık; ışın yok; ikisi de nefes alır
gibi yavaşça parlayıp söner, hareket azaltılmışsa durur). Kur'an yalnız süstür, dokunulmaz. Altında rafta dik duran 14 koyu kırmızı cilt:
Risale-i Nur Külliyatı'nın eserleri, RNK Neşriyat kütüphanesindeki sırayla soldan sağa (Sözler … Muhâkemat). Rafın
altında Said Nursî'nin sözü (*Risale-i Nur’da şahıs yok, şahs-ı manevî var. Ben bir hiçim;* ***Risale-i Nur,
Kur’an’ın malıdır, Kur’an’dan süzülmüştür. Şeref ve hüsün Kur’an’ındır.***) ve lacivert levha: *Hakikatin Kaynağı
Ne? / Risale-i Nur’un Ayna Tuttuğu Güneş?*

- Levhaya dokununca alttan **Hakikatin Kaynağı** sayfası açılır: Risale-i Nur'dan hakikatlerin güneşi ve kaynağının
  Kur'an olduğunu, Risale-i Nur'un Kur'an'ın tefsiri, manası, tereşşuhatı olduğunu anlatan 11 kısa kesit, üç konu
  altında (*Hakikatlerin güneşi ve kaynağı Kur’an’dır*; *Risale-i Nur Kur’an’ın tefsiridir, manasıdır,
  tereşşuhatıdır*; *Risale-i Nur Kur’an’ın malıdır*). Metinler kelimesi kelimesine alınmıştır (atlanan yer "…");
  altlarında eser ve bölüm; eserin adı RNK Neşriyat'ın okuma sitesindeki (`rnk.tr`) adresine bağlanır. rnk.tr'nin
  metni tarayıcıda JavaScript ile yüklendiği için kesitler Risale-i Nur Enstitüsü'nün külliyat sitesinde (Yeni
  Asya metni) tek tek doğrulandı; sayfa numaraları baskıdan baskıya değiştiğinden yazılmadı. Kesitler
  `src/gunes/kaynak-kesitleri.ts` içindedir.
- Kur'an ve raf görselden kesilmiş saydam WebP'lerdir (`src/assets/gunes/kuran.webp`, `raf.webp`). Görseldeki sırt
  yazılarının bir kısmı bozuk olduğu için hepsi silindi (yalnız harfler: deri, parlak şeridi ve dokusuyla
  kaldı) ve canlı yazıyla yeniden dizildi: eser adı ve altında "Said Nursî", sırt boyunca dikey, mercan rengi
  (#F3664F), hafif kabartma EB Garamond, görseldeki basılı yazılar gibi sırtın görünen yüzünde ortalı. Uzun adlar
  hangisi daha iri yazı veriyorsa bir ya da iki satıra dizilir ve sırta sığacak kadar küçülür (390 × 844'te Sözler
  17,7 px, en küçüğü 7,8 px); ince sırttaki kısa ad (Muhâkemat) da yüzü doldurmaz. Söz Crimson Pro italiktir (ilk iki
  satır düz, son üçü kalın; on açık lisanslı seçenek arasından seçildi), levha PT Serif kalın (görseldeki yazıya en
  yakın açık lisanslı yazı tipi).
- Raf, ekran okuyucuya "Risale-i Nur Külliyatı" başlıklı bir listedir; her cilt görselin kendi dilimi ve kendi
  bağlantısıdır (eserin adı duyulur, sırt yazısı ayrıca okunmaz). Ölçek ekranın enine ve menünün üstündeki boşluğa
  göre seçilir, görselin oranları korunur (390 × 844'te raf 366 px eninde); kısa ekranda önce Kur'an küçülür.
  Raf tek bir katmandır ve komşu ciltler 1 px binişiktir: iPhone'da kesirli konumda ciltlerin arasına ince, dikey
  bir çizgi girmez.
  Yatay telefonda Kur'an ve levha solda, raf sağdadır; yer kalmadığı için söz gizlenir (çok alçak ekranda levha da).
- Kütüphane ekranında sayfa iki parmakla ya da çift dokunuşla büyütülmez (kaydırma serbest; `src/yakinlasma.ts`:
  touch-action, iOS'un iki parmak olayları ve viewport'a `maximum-scale=1`). Uzun okuma metni olan Hakikatin
  Kaynağı sayfası açıkken yakınlaşma açıktır. Öbür ekranlarda tarayıcının yakınlaşması olduğu gibi kalır;
  okuyucunun kendi yakınlaşması vardır. Başka ekranda büyütülmüşken gelinirse
  Android'de sayfa 1'e döner; iOS'ta sayfa programla küçültülemediği için kilit, sayfa parmakla 1'e inince kurulur.
- PDF'i okuyucuda olmayan eser, listede bağlantısı varsa yayınevinin okuma sitesinde açılır (şimdi RNK Neşriyat'ın
  okuma sitesi `rnk.tr`; tarayıcıda yeni sekmede, telefon uygulamasında sistem tarayıcısında; ekran okuyucu bunu
  bağlantının adında duyar). Ne PDF'i ne bağlantısı olan eser soluk görünür ve "yakında" yazar; dokunulmaz.
- En son okunan kitap için levhanın altında **Kaldığın yer** kartı çıkar (kitap, bölüm, sayfa); dokununca
  okuyucu o sayfada açılır. O kitabın cildi rafta biraz yukarı çekilmiş durur, altından kurdelesi sarkar.
- Basılırken ciltler yerinden oynamaz (öne çıkma yok). PDF'i olan kitaba dokununca açılış geçişi oynar: cildin
  kopyası raftan kalkar, dönüp kapağını gösterir (aynı koyu kırmızı deri, #961D1A), kapak açılır ve
  okuyucu tam ekran açılır
  (`#/gunes/<kitap>/<sayfa>`; alt menü yoktur). Hareket azaltılmışsa geçiş oynatılmaz. Sayfalar PDF'te basıldığı
  gibi gösterilir, metne dokunulmaz.
  - Yana kaydırmak, kenarlara dokunmak ya da ok tuşları sayfa çevirir; ortaya dokunmak üst ve alt çubuğu
    gizler/gösterir (dokunarak sayfa çevrilince çubuklar kendiliğinden çekilir, klavyeyle gezilirken açık kalır).
    İki parmakla ya da çift dokunuşla yakınlaşılır.
  - Üstte kapat, kitap ve bölüm adı, **İçindekiler** (bölümler, bulunulan bölüm, "Sayfaya git") ve **Sayfa
    görünümü** (Gündüz: sayfanın kendi renkleri; Sepya: sıcak kâğıt, kahve mürekkep; Gece: lacivert kâğıt, krem
    yazı; seçim hatırlanır; renkler yalnız ekranda değişir). Altta sayfa göstergesi (*154 / 480 · %32*),
    bölüm başları çentikli kaydırıcı ve sayfada geçen bir video varsa **Bu sayfanın videosu** (Oku'da açılır,
    çıkınca kitaba dönülür).
  - Kitap kalınan yerden açılınca bir an *Kaldığın yerden: 154. sayfa · Baştan aç* bildirimi çıkar.
  - Yatay geniş ekranda (tablet, masaüstü) iki sayfa yan yana açılır; kapak tektir.
  - Sayfa değişince adres de değişir (geçmişe kayıt eklenmez); kalınan yer bu cihazda hatırlanır. Kapat,
    Escape ya da geri tuşu açıldığı yere (Güneş ya da Menba) döner.
  - Sayfalar cihazın piksel yoğunluğunda çizilir; yalnız görünen sayfa ve iki yanı çizili tutulur. PDF
    sunucusu bayt aralığını destekliyorsa büyük kitabın yalnız açılan sayfaları indirilir.
- Menba'da videonun geçtiği kitabın PDF'i varsa **Kitapta oku** düğmesi çıkar: kitap videonun sayfasında
  açılır, kapatınca aynı videoya dönülür. PDF'i yoksa düğme kitabı okuma sitesinde (`rnk.tr`) videonun sayfasında
  açar (videolardaki sayfa numaraları RNK baskısınındır).

### Güneş: kitap ekleme

```bash
node scripts/kitap-ekle.mjs "Lem'alar" ~/indirilenler/lemalar.pdf --sayfa-farki 4
```

PDF `public/kitaplar/lemalar-<içerik özeti>.pdf` olarak kopyalanır (kitap başka bir baskıyla güncellenince yeni bir
dosya olur; eskisi silinmez, telefona kurulmuş eski uygulamalar onu okumayı sürdürür); sayfa sayısı ve PDF'in kendi içindekiler listesi (varsa)
`content/kitaplar/kitaplar.json`'a yazılır. `--sayfa-farki`: basılı 1. sayfadan önceki numarasız sayfaların
(kapak, önsöz …) sayısı; adreslerdeki ve içindekilerdeki sayfa numaraları basılı numaradır (videolardaki
*154. sayfa* ile aynı baskıya göre). PDF'te içindekiler yoksa listede elle yazılabilir:

```json
{ "kitap": "Lem'alar", "pdf": "kitaplar/lemalar-3f9a0c21d4.pdf", "sayfaSayisi": 480, "sayfaFarki": 4,
  "icindekiler": [{ "baslik": "On Yedinci Lem’a", "sayfa": 151 }, { "baslik": "Birinci Nota", "sayfa": 152, "derinlik": 1 }] }
```

`pdf` bir `https://` adresi de olabilir (sunucu CORS izni vermelidir). PDF'i olmayan eserlerin dış adresleri
listenin `baglanti` alanındadır:

```json
"baglanti": { "ad": "RNK Neşriyat", "sayfaParametresi": "p",
  "adresler": { "Sözler": "https://rnk.tr/r?s=tr&b=sozler", "Emirdağ Lâhikası": "https://rnk.tr/r?s=tr&b=emirdag1" } }
```

`sayfaParametresi` verilirse sayfaya bağlantı adrese o parametreyle eklenir (Menba'daki *Kitapta oku*:
`…&b=sualar&p=203`). PDF'i eklenen eser, bağlantısı olsa da okuyucuda açılır. Liste derlemede denetlenir: bilinmeyen
eser, olmayan ya da PDF olmayan dosya, sayfa sayısını aşan içindekiler derlemeyi durdurur. PDF'ler sitede
yayınlanır; mobil uygulamaya konmaz (paket küçük kalır), uygulama onları siteden okur: sitenin sunucusu bayt
aralığı istediği için yalnız açılan sayfaların parçaları iner (başka kaynaktaki PDF için de, sunucu `Range`
isteğine 206 ile yanıt veriyorsa). Okuyucu (pdf.js) ilk kitap açılınca yüklenir ve önbelleğe alınır; eski
tarayıcılar (iOS 15+) için eksik JavaScript özellikleri tamamlanır. Kalınan yer hangi PDF dosyasında
kalındığıyla birlikte saklanır (dosya değişince eski sayfa numarası kullanılmaz).

## Oku sekmesi

Instagram Reels gibi tam ekran dikey video akışı (`#/oku/<video>`). Oku açıkken alt menü yoktur (Oku ekranı
onu örter); çıkmak için
ekran **sağa kaydırılır** (parmağı izler, altından dönülecek sekme görünür), telefonun geri tuşu ya da
klavyede Escape de çıkarır. İlk açılışta bir kez "Çıkmak için sağa kaydırın" ipucu gösterilir (fareli
bilgisayarda "Çıkmak için Esc tuşuna basın"). Ekran okuyucu ve klavye için görünmez bir "Oku’dan çık" düğmesi
vardır; yalnız klavyeyle odaklanınca belirir, dokunmatik ekranda hiç görünmez.

- Videolar her açılışta **karışık sıradadır** (hep aynı sırayla gelmez). Oku paylaşılan bir bağlantıyla
  (`v/<video>/`, `#/oku/<video>`) ya da Kenz'deki bir karta dokunarak ilk kez açılınca o video başta olur,
  öbürleri altından karışık sırayla gelir. Akışın sonu yoktur: son videodan sonra baştakiler yeniden gelir.
- Yukarı/aşağı kaydırınca sonraki/önceki video ekrana oturur ve kendiliğinden, sesli oynar; önceki durur.
  Geri dönülen video baştan başlar. Videoya dokununca durur / sürer; bu sırada ekranın tam ortasında soluk,
  küçük bir simge (durunca ‖, başlayınca ▶) kısa süre belirip söner (kalıcı simge yoktur). Alttaki ince çizgiyle videoda ileri geri
  gidilir. Kulaklık ya da medya tuşuyla durdurulan video kendiliğinden yeniden başlamaz.
- Sağda üstten alta **Menba**, **Neşret** ve yazısız **üç nokta** vardır:
  - **Neşret** — videonun bağlantısını telefonun paylaşım menüsüyle gönderir (WhatsApp, Instagram, …).
    Bağlantı `https://emreks53.github.io/A/v/<video>/` biçimindedir; mesajlaşma uygulamaları önizlemeyi o
    videonun görseli ve adıyla çizer, bağlantıyı açan kişi doğrudan o videoya gelir. Siteyi daha önce açmış telefon
    uygulamayı saklanan sürümüyle açar; o sürüm yeni eklenen videoyu tanımıyorsa paylaşım sayfası onu bırakır ve
    güncel uygulama gelir (uygulamanın içinde ise yeni sürüm inene dek videonun kapağında beklenir). Paylaşım menüsü
    olmayan tarayıcıda bağlantı panoya kopyalanır.
  - **Menba** — videonun kaynağı, Güneş'in açık gül rengi sayfasında. Üstte Güneş'teki resmin tıpatıp aynısı:
    beyaz nur saçan Kur’an-ı Kerim ve altında rafta 14 cilt Risale-i Nur Külliyatı (aynı görseller ve sırt adları;
    hiçbir cilt raftan çekilmez, resim dokunulmaz; nur sayfanın yuvarlak üst kenarında kesilir, başlık kaydırınca
    çekilir). Altında eser, bölüm, (varsa) kısım ve sayfa (*Şuâlar · On Birinci Şuâ · Altıncı Mesele · 203.
    sayfa*), **Kitapta oku** (kitabı o sayfada açar: PDF'i varsa Güneş'in okuyucusunda, yoksa RNK Neşriyat'ın
    okuma sitesinde), konuları (ince çerçeveli; sığmayan uzun konu çerçevesinde iki satıra kırılır), varsa
    görüntü ve ses künyesi (lisansın gerektirdiği atıflar) ve en altta kırmızı çerçeve içinde, kırmızı ve biraz
    kalın uyarı: *Videodaki görseller hiçbir şekilde hakikatlerin manalarını temsil etmez ve edemez. Metinle hiçbir
    bağlantısı olmayan hayal ürünüdürler. Tefekkür penceresi açma ihtimalleri içindirler. İtibar etmeyiniz,
    Hakikati temsil etmezler.* Sayfa üstteki tutamağa dokunarak, aşağı sürükleyerek ya da arkasına dokunarak
    kapanır.
  - **Üç nokta** — altta **Ayarlar** sayfasını açar: üst üste iki satır, **Hız** ve altında **Çözünürlük**
    (yanlarında seçili değer). Satıra dokununca o ayarın seçenekleri açılır (sol üstteki *‹ Ayarlar* geri
    götürür); seçilince sayfa kapanır. Hız: 0,5× · 0,75× · Normal · 1,25× · 1,5×; akıştaki bütün videolara
    uygulanır (uygulama yeniden açılınca Normal'e döner), Normal değilse üç noktanın altında yazar ("1,5×").
    Çözünürlük: 720p (videoların aslı) · 480p · 360p; bütün videolara uygulanır, oynayan video kaldığı saniyeden
    sürer, seçim cihazda saklanır. 4K ve 1080p yoktur: asıl videolar 720p'dir ve site GitHub Pages'in 1 GB
    sınırına sığmalıdır (26 video: 720p ≈ 470 MB, 480p 182 MB, 360p 98 MB). Küçük çözünürlükler yoksa (telefon
    uygulaması, geliştirme) üç nokta doğrudan hız seçeneklerini açar.
- İki parmak Oku'yu kapatmaz. Sayfa başka bir ekranda büyütülmüşken gelinirse parmak büyütülmüş sayfayı gezdirir, iki
  parmakla küçültülür.
- Başka sekmeye geçince ya da uygulama arka plana alınınca video durur; dönünce kaldığı yerden sürer.
  Ana ekrandayken hiçbir video indirilmez. Yalnız ekrandaki video ve bir sonraki yüklenir; ikiden uzakta kalan
  videonun verisi bırakılır.
- Bağlantı kopunca videonun üstünde yazar; internet gelince video kaldığı saniyeden kendiliğinden sürer
  (dokununca da yeniden denenir). Kilit ekranında ve kulaklık denetimlerinde videonun adı, geçtiği yer ve görseli
  görünür.
- Açık bir sayfayı (Menba, Ayarlar, Hakikatin Kaynağı) Android'in geri tuşu ve geri hareketi de kapatır, ekrandan
  çıkmaz (tarayıcıda Chrome ve benzerleri; `CloseWatcher`).
- Ses kapatıp açma yoktur; videolar hep sesli oynar. Tarayıcı kendiliğinden oynatmaya izin vermezse (bazı mobil
  tarayıcılar) video durur ve ortada soluk bir ▶ kalır; dokununca sesli başlar. Telefon uygulamasında videolar
  doğrudan başlar.
- Ekranın üstünde hiçbir yazı yoktur. En altta çok küçük, geçtiği yer yazar (*On Yedinci Lem’a*, *On Birinci
  Şuâ · Altıncı Mesele*); sağ altta küçük ve soluk beyaz Nur-u Hakikat imi durur. Videoların altyazıları karenin
  %64–82 bandında olduğundan düğmeler ekranın en az %38 yukarısında, altyazının üstündedir.
- İlerleme çizgisi Instagram'daki gibidir: ekranın en altında kenardan kenara 2 px, parlamasız, uçsuz.
  Sürüklerken 4 px'e kalınlaşır, beyaz bir tutamak ve "0:42 / 2:05" zamanı görünür; düğmeler, alt yazı ve im
  bu sırada çekilir.
- Klavye ve ekran okuyucu: video odaklanabilir (Enter / boşluk durdurur, sürdürür), ilerleme çizgisi
  kaydırıcıdır (←/→ 5 sn), ↑/↓ ya da PageUp/PageDown video değiştirir.

### Oku: video ekleme

1. Videoyu 720×1280'e sıkıştırıp `public/videolar/` altına koyun (hızlı başlaması için `+faststart`):

   ```bash
   ffmpeg -i kaynak.mp4 -vf "scale=720:1280:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow \
     -profile:v high -crf 23 -maxrate 2500k -bufsize 5000k -g 48 -c:a aac -b:a 128k -movflags +faststart \
     public/videolar/yeni-video.mp4
   ffmpeg -ss 0.5 -i public/videolar/yeni-video.mp4 -frames:v 1 -q:v 4 public/videolar/yeni-video-kapak.jpg
   ffmpeg -ss 6 -i public/videolar/yeni-video.mp4 -frames:v 1 -q:v 3 public/videolar/yeni-video-onizleme.jpg
   ffmpeg -i public/videolar/yeni-video-onizleme.jpg -vf scale=396:704:flags=lanczos -quality 78 \
     public/videolar/yeni-video-kart.webp
   ```

2. `content/oku/videolar.json` listesine ekleyin (Oku akışı her açılışta karışık sıradadır; listedeki sıra yalnız
   uçtan uca denemelerin `OKU_SABIT_SIRA=1` derlemesinde korunur. Kenz'de kitap ve bölüme göre gruplanır, kitapta
   bölümler ve videolar sayfa sırasıyla gelir):

   ```json
   {
     "id": "yeni-video",
     "baslik": "On Dokuzuncu Söz'den",
     "kitap": "Sözler",
     "bolum": "On Dokuzuncu Söz",
     "kisim": "İsteğe bağlı: Birinci Reşha",
     "sayfa": 230,
     "etiketler": ["Resulullah'a iman", "Tefekkür mesleği"],
     "video": "videolar/yeni-video.mp4",
     "kapak": "videolar/yeni-video-kapak.jpg",
     "onizleme": "videolar/yeni-video-onizleme.jpg",
     "kunye": ["İsteğe bağlı: lisansın gerektirdiği atıflar"]
   }
   ```

   - `baslik` videonun adıdır ve geçtiği yeri söyler (*On Yedinci Lem'a'dan*, *Yedinci Şuâ'dan*).
   - `kitap` Külliyat'taki eserlerden biri olmalıdır (`src/oku/ortak.ts` içindeki `KULLIYAT`); `bolum` kitaptaki
     bölüm, `kisim` (isteğe bağlı) bölümün içindeki yer, `sayfa` (isteğe bağlı) sayfa numarasıdır.
   - `etiketler` videonun anlattığı konulardır: aşağıdaki listeden bir ile üç konu, birbirinden farklı; listedeki
     gibi yazılır (`#` olmadan, büyük harfi ve kesme işaretleri listedeki gibi). Ekranda başlarına `#` konur
     (*#Resulullah’a iman*); Kenz kartında alt alta, Menba'da çerçeveli, paylaşımda aralarında nokta
     (*#Resulullah’a iman · #Tefekkür mesleği*). Liste `src/oku/ortak.ts` içindeki `KONULAR`'dır:
     Allah'a ve birliğine iman · Resulullah'a iman · Ahirete iman · Kur'an'a iman · Meleklere iman · Kadere iman ·
     İbadet · Hamd ve şükür · İstiğfar ve tövbe · Dua · İhlas · Sünnet-i seniye · Acz ve fakr · Şefkat · Tefekkür
     mesleği · Musibette sabır · Hastalık · İhtiyarlık · Ölüm · İktisat ve kanaat · Uhuvvet · Gençlik · Tesettür ve
     aile · Benlik (ene) · İman hizmeti · Nefisle mücadele · Şeytanla mücadele, şeytandan Allah'a sığınma · İnsanın
     mahiyeti · Namaz · Zikirler · Semavi kitaplara iman · Peygamberlere iman · Allah'ın isimleri ve Allah'ı tanıma ·
     Allah sevgisi, muhabbetullah · Ahiret hayatı, cennet, cehennem · İmanın nurları ve lezzetleri, inkârın karanlık
     ve elemleri · Tebliğ ve hakka davet.
   - Kesme işaretleri veride düz (`'`) yazılır; ekranda ve paylaşımda tipografik (`’`) görünür.
   - `id` paylaşım bağlantısında görünür (küçük harf, rakam, tire). Eksik dosya, tekrar eden `id`, Külliyat dışı
     `kitap` ya da listede olmayan konu derlemeyi anlaşılır bir hatayla durdurur. Süre video dosyasından
     okunur. `kapak` video yüklenirken görünen ilk kare, `onizleme` paylaşılan bağlantının önizleme görselidir;
     Kenz kartı onun küçüğünü (`<video adı>-kart.webp`, ≈ 20 kB) kullanır; o dosya yoksa önizlemenin kendisini
     (derleme bunu uyarı olarak yazar, yayın durmaz).
   - `yaziKenarda` (isteğe bağlı, `true`): yazısı karenin iki kenarına kadar uzanan video; çok uzun ekranda yanları
     kırpılmasın diye üstte ve altta ince siyah pay bırakılır.

3. Videonun okunan metnini `content/oku/metinler.json` dosyasına ekleyin (Kenz araması ve sonuçtaki kesit
   buradan): video kimliğinden satır listesine; her satırın başladığı saniye (`t`, artan sırayla), metni ve Arapça
   satırsa `"arapca": true` (aramada ve kesitte atlanır):

   ```json
   "yeni-video": [
     {"t": 0.0, "metin": "Ey nefis! Namazın ne kadar kıymettar bir iş olduğunu anlamak istersen…"},
     {"t": 6.4, "metin": "بِسْمِ اللّٰهِ", "arapca": true}
   ]
   ```

   Metni olmayan video da yayınlanır (derleme uyarır), aramada konusu, adı ve geçtiği yerle bulunur (kesitsiz). Metinde başka türlü geçen günlük
   bir kelimeyle de bulunsun isteniyorsa `src/kenz/kelime.ts` içindeki `KARSILIK` tablosuna bir satır eklenir
   (solda yazılan, sağda metinde geçen). Aramanın gerçek sorularla denendiği testler ilk 26 videoyla çalışır: yeni
   video onları bozmaz.

4. 480p ve 360p sürümleri sitenin derlemesinde kendiliğinden üretilir. Yerelde denemek için:
   `node scripts/cozunurluk.mjs` (ffmpeg gerekir; yalnız yeni ya da değişen videolar kodlanır, adı değişen video
   yeniden kodlanmaz; `--yalniz ad1,ad2`; `--denetle` kaç sürümün kodlanacağını yazar).
   Bulunan sürüm asıl videoyla aynı uzunlukta olmalıdır, değilse derleme durur.

Şimdilik videolar uygulamayla birlikte gelir (26 video ≈ 470 MB; Android paketi de bu kadar büyür). Video sayısı
artınca bir video barındırma hizmetine (Cloudflare Stream, Bunny vb.) taşınmalı; `video` alanına tam adres yazılabilecek şekilde
genişletilir.

### Paylaşılan bağlantının uygulamada açılması

- **Web sitesi:** `main` dalı GitHub Pages'te yayınlanınca bağlantılar hemen çalışır (önizleme + videoya
  yönlendirme). Pages yalnız `main` dalından yayınlanır.
- **Android uygulaması:** `AndroidManifest.xml` `…/A/v/` bağlantılarını uygulamaya bağlar; uygulama açılınca
  ilgili videoya gider (`appUrlOpen`). Android'in bağlantıyı tarayıcı yerine doğrudan uygulamada açması için
  alan adının **kökünde** `https://emreks53.github.io/.well-known/assetlinks.json` dosyası olmalı (bu dosya
  `emreks53/emreks53.github.io` deposuna ya da kendi alan adınızın köküne konur) ve içinde uygulamanın imza
  anahtarının SHA-256 parmak izi bulunmalı:

  ```json
  [{ "relation": ["delegate_permission/common.handle_all_urls"],
     "target": { "namespace": "android_app", "package_name": "com.nuruhakikat.app",
                 "sha256_cert_fingerprints": ["<yükleme anahtarının SHA-256 parmak izi>"] } }]
  ```

  GitHub Pages varsayılan Jekyll derlemesi nokta ile başlayan klasörleri yayınlamaz: o depoya boş bir
  `.nojekyll` dosyası (ya da `_config.yml` içine `include: [".well-known"]`) eklenmeli ve
  `curl -sI https://emreks53.github.io/.well-known/assetlinks.json` 200 dönmeli (yönlendirmesiz).
  CI'daki hata ayıklama APK'sı her derlemede farklı anahtarla imzalandığından bu doğrulama ancak sabit bir
  yükleme anahtarıyla (Play Store sürümü) yapılabilir. Doğrulama yokken bağlantı web sitesinde açılır.
- **iPhone uygulaması:** Xcode'da *Associated Domains* yeteneğine `applinks:emreks53.github.io` eklenmeli ve
  alan adının kökünde `.well-known/apple-app-site-association` dosyası (Apple ekip kimliğiyle) bulunmalı.
  Uygulama tarafındaki yönlendirme hazırdır.
- Alan adı değişirse `content/oku/videolar.json` içindeki `site` ve `AndroidManifest.xml` içindeki `host` /
  `pathPrefix` birlikte değiştirilir.

## Geliştirme

```bash
npm install
npm run dev          # http://localhost:5173
npm run build        # dist/ klasörüne üretim derlemesi
npm run test:visual  # derlemenin ana ekranını 854 × 1842 ekran görüntüsü olarak alır (ilk maketle yan yana)
npm run typecheck    # türler; tsconfig.tarayici.json ayrıca eski telefonlarda (iOS 15) olmayan işlevleri yakalar
npm test             # birim testleri (video ve kitap listesi, Kenz araması, paylaşım sayfası, yönlendirme)
npm run test:oku     # deneme derlemesi yapıp gerçek tarayıcıda dener: ana ekran, Oku, Neşret, Menba, Ayarlar (hız,
                     # çözünürlük), Kenz ve araması, Güneş, Hakikatin Kaynağı, okuyucu (örnek PDF ve sabit kitap/video
                     # listeleri: scripts/fixtures/; Risale metni değildir), geri dönüşler; gerçek video listesinin
                     # Oku ve Kenz'de doğru dizildiğini, yeni sürümün gelişini, internetsiz açılışı, kopan
                     # bağlantıyı ve gerçek parmak hareketlerini de dener (Playwright + Chromium ve ffmpeg gerekir).
                     # Altı bağımsız bölüm, üçü aynı anda; tek bölüm:
                     # node scripts/oku-test.mjs --bolum oku|kenz|gunes|cihazlar|yayin|parmak
node scripts/cozunurluk.mjs  # videoların 480p ve 360p sürümleri (public/videolar/480, 360; depoya konmaz)
```

## Web sitesi (GitHub Pages)

`.github/workflows/pages.yml`, `main` dalına her gönderimde siteyi derleyip GitHub Pages'e yayınlar.
İlk seferde depo ayarlarından **Settings → Pages → Build and deployment → Source: GitHub Actions** seçilmelidir.
Site göreli yollarla derlendiği için `https://<kullanıcı>.github.io/<depo>/` gibi alt yollarda da çalışır.
Site PWA'dır: telefonda "Ana ekrana ekle" ile uygulama gibi kurulabilir. Bir kez açıldıktan sonra internetsiz de
açılır: ana ekran, Kenz (kartlar ve arama) ve Güneş eksiksizdir; videolar ve kitaplar internet ister.
Yeni bir sürüm yayınlanınca açılan sayfa eski sürümle gelse de yenisini arkadan indirir ve kendini bir kez yeniler;
kullanıcı dokunmaya başladıysa uygulama arka plana geçince yeniler (video, kitap, açık bir sayfa varken ya da Kenz'de
arama yazılmış, aşağı kaydırılmışken hiç yenilemez; `src/surum.ts`).
Derlemeden önce `scripts/cozunurluk.mjs` videoların 480p ve 360p sürümlerini üretir (ffmpeg; kodlanan dosyalar
yalnız kaynak videonun içeriğine göre adlanıp Actions önbelleğinde durur, yalnız yeni ya da değişen video yeniden
kodlanır, silinen videonunkiler önbellekten çıkar; ffmpeg yalnız kodlanacak sürüm varsa kurulur). GitHub bir hafta
kullanılmayan önbelleği siler: o zaman değişmeyen videoların sürümleri yayındaki siteden geri alınır (`--siteden`;
hangi dosyanın hangi videodan kodlandığı sitedeki `videolar/surumler.json`'da yazar). Bir video kodlamak yaklaşık yarım
dakika sürer; hiçbiri alınamazsa bütün videolar 14 dakikada kodlanır.

Site en çok 1 GB olabilir (26 videoyla ≈ 800 MB; bir video, küçük çözünürlükleriyle ortalama 30 MB): 850 MB'ı
geçince yayının özetinde kaç video daha sığacağı uyarı olarak yazar, 1 GB'ı aşarsa yayın durur.

Yayından kalkmış bir videonun paylaşılmış bağlantısı ve yanlış yazılmış adresler `404.html`'i açar (Türkçe, uygulamaya
götüren bir düğmeyle).

## Android (APK)

Gereksinimler: Node 22, JDK 21, Android SDK (platform 36).

```bash
npm run android:apk
# çıktı: android/app/build/outputs/apk/debug/app-debug.apk
```

Uygulama videoların küçük çözünürlüklerini kullanmaz (videolar paketin içindedir): `android:apk` ve `cap:sync`
`OKU_SURUMSUZ=1` ile derler, `scripts/yerel-paket.mjs` sürümleri paketten çıkarır; üç nokta doğrudan hızı açar.

`.github/workflows/android.yml` her gönderimde hata ayıklama APK'sını derleyip **Actions → Artifacts**
altına koyar; `v1.0.0` gibi bir etiket gönderildiğinde APK'yı GitHub Release'e ekler. Uygulamanın sürüm numarası
GitHub'daki çalışma numarasıdır (`SURUM_NO`; 1.0.<numara>). Her derleme kendi deneme anahtarıyla imzalandığından yeni
APK eskisinin üzerine kurulamaz, önce eskisi silinir.
Play Store için imzalı sürüm (`assembleRelease` / `bundleRelease`) kendi anahtar deponuzla oluşturulmalıdır.

## iOS

macOS ve Xcode gerekir:

```bash
npm run cap:sync
npx cap open ios     # Xcode'da imzalama ekibini seçip çalıştırın
```

## Simge ve açılış ekranı

Kaynaklar `resources/` klasöründedir (sarı logo). Değiştirdikten sonra:

```bash
npm run assets:native
```

## Notlar

- Uygulama kimliği `com.nuruhakikat.app`, adı `Nur-u Hakikat` (`capacitor.config.ts`, Android `build.gradle` /
  `strings.xml`, iOS proje dosyası). Mağazaya ilk gönderimden sonra kimlik değiştirilemez.
- Başlık ve sırt yazı tipi EB Garamond (OFL), arayüz yazı tipi Encode Sans (OFL), okuyucu başlıklarında Tinos kalın
  italik (Apache 2.0), Güneş'teki sözde Crimson Pro italik (@fontsource/crimson-pro 5.3.1, OFL) ve levhada PT Serif kalın
  (@fontsource/pt-serif 5.3.1, OFL); hepsi uygulamayla birlikte gelir.
- Videolar `emreks53/B` deposundan: *On Birinci Şuâ'dan* (Altıncı Mesele, fenler Hâlık'ı tanıttırır;
  `claude/kurzgesagt-style-turkish-video-2on8vi` dalı) ve *On Yedinci Lem'a'dan* (ihlas;
  `claude/kurzgesagt-style-video-p5a1gi` dalı). Kaynakları ve lisansları o dallarda; künyesi Menba'da.
- Telefon tarayıcısı: ölçü birimi dikeyde boy 640 px'e göre sınırlanır (`--u`), adres ve araç çubukları ekranı
  kısalttığında menü küçülmez. Ana ekranın arka planı ekranın oranına en yakın görseldir (12 oran: 9:20'den 21:9'a);
  görselin içindeki söz hiçbir ekranda kesilmez (sınırlar ve kırpma payları `design/OLCULER.md`'de). Çubuklar açık
  ekranın rengindedir: Android ve eski Safari `theme-color`'a, yeni iPhone Safari'si (26+) sayfanın zeminine
  (`--cubuk`) bakar; o Safari ekran boyunda sabit (`position: fixed`) bir kutu görürse çubuğu ilk ekranın renginde
  bırakır, uygulamada böyle bir kutu yoktur. Reels videosu
  dar ekranlarda kenardan kenara, geniş ekranlarda ortada 9:16'dır.
