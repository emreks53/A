# Mektubat · 29. Mektup · Üçüncü Nokta: guaj animasyon (dikey kısa video)

**Video:** `mektubat-29-ucuncu-nokta.mp4`: 1080×1920 (9:16), 30 fps, H.264 + AAC, 59,6 sn.

Bu, ikinci sürümdür. Kullanıcının yeni kuralları (`../KURALLAR.md`) ve kaynaklı tasvir rehberi (`../GORSEL_REHBER.md`)
esas alınarak baştan düzenlendi.

- **Üslup:** Atölye Stil Kataloğu **S-041 Guaj**. Örtücü, mat, tebeşirimsi düz renkler ve fırça yönünde
  çizgilenme kullanıldı. Kurallar gereği üslubun "halkalı ışıklar" özelliği kapalı.
- **Model:** Anlatılan cümlenin manası, o cümle okunurken ekranda canlanır. Hız Kurzgesagt ölçüsündedir;
  her kelimeye ayrı görsel konmadı.
- **İnanç ve tasvir:**
  - Allah ile ilgili hiçbir şey görselleştirilmedi: gökten ışık yok, parlama yok, dairesel süs yok.
  - Mecazlar cisimleştirilmedi. "Meyve verir" ve "meyvesini yemek" kavram olarak gösterildi; ağaçta meyve ya da
    yeme sahnesi yok.
  - Berzah, dışarıdan görülen sakin bir Osmanlı mezarlığıdır. Cennet, altından ırmaklar akan bir bahçedir; güneş,
    bulut ve cennet ehli yoktur.
  - Lamba temsili ayrı bir sahnedir ve veliye bağlanmaz.
- **Ses:** Okuyucunun sesi baskındır. Müzik yoktur. Ses efektleri sentezlenmiş, yumuşak ve kısıktır: konuşmanın
  yaklaşık 32 LU altında. Gök gürültüsü, çakıl, ısırma ve çınlama yoktur. Kayıttaki "Üçüncü Nokta" okunuşu
  kesildi (kaydın ilk 1,52 sn'si).
- **Kelime manaları:** Eski kelimelerin manası, kelime okunmaya başladığı anda ekranda belirir. Kutu kullanılmaz,
  kelimenin aslı yazılmaz. Yeni mana gelirken eskisi gider. Zamanlama, wav2vec2 CTC ile kelime kelime yapılan
  hizalamaya dayanır.
- **Kapanış:** Kullanıcının Shutterstock yapay zekâsıyla ürettiği görsel kullanıldı
  (`endcard/shutterstock_orijinal.png`): Boğaz kıyısında, elde tutulan Mektubat ve Kur'an-ı Kerim.
  - `endcard/kapak_duzelt.py` görseli şöyle düzeltir:
    - Kur'an kapağındaki yapay zekâ harf taklidini siler ve yerine doğrulanmış beyaz "القرآن الكريم" ile
      altına italik "Kur'ân-ı Kerîm" yazar.
    - Kur'an kapağını #144173'e ayarlar ve işlemeleri beyaza çevirir.
    - Risale'nin rengini #D68661'e ayarlar; kabartmalar ve gölgeler korunur.
  - `scenes/endcard_photo.js`, düzeltilmiş görseli (`engine/endphoto/photo.jpg`) kamerayla çekilmiş gibi yavaş
    bir yaklaşma ve hafif el titreşimiyle gösterir.
  - "Risale-i Nur · Mektubat · sf. 502" yazısı denizin sakin yüzeyinde durur. Bu sahnede ses olarak kıyıda
    hafif rüzgâr ve çok kısık su sesi duyulur.

## Sahne akışı

| Süre (sn) | Okunan | Ekranda |
|---|---|---|
| 0 – 5,6 | Bu dünya dârü'l-hikmettir, dârü'l-hizmettir; dârü'l-ücret ve mükâfat değil. | Bir arı çiçekten çiçeğe gider (hikmet, yeryüzündeki eserleriyle). Adam gelip fidanı sular (hizmet). "Değil" denince boş toprağa bakar; hiçbir şey belirmez. |
| 5,6 – 10,6 | Buradaki a'mal ve hizmetlerin ücretleri berzahta ve âhirettedir. | Suyun düştüğü toprakta üç küçük ışık belirir (ameller). Kesmeyle mezarlığa geçilir: yeni bir mezarın üstünde bir ışık durur. Kesmeyle bahçeye geçilir: ırmak kıyısında iki ışık durur. |
| 10,6 – 14,8 | Buradaki a'mal, berzahta ve âhirette meyve verir. | Adam diz çöker, yoldaki taşı alıp kenara koyar; temizlenen yerde bir ışık kalır. Üç panel: dünya · berzah · âhiret. "Meyve verir" denince ışık mezarda 3'e, bahçe kıyısında 13'e çoğalır. |
| 14,8 – 18,0 | Madem hakikat budur; a'mal-i uhreviyeye ait neticeleri… | Bahçe paneli tüm kareye açılır; kıyıdaki ışıklar. |
| 18,0 – 20,5 | …dünyada istememek gerektir. | Bir komşu örtülü ekmek sepetiyle gelir. Adam avucuyla nazikçe geri çevirir, elini göğsüne koyar. |
| 20,5 – 24,6 | Verilse de memnunane değil, mahzunane kabul etmek lâzımdır. | Komşu yaklaşıp sepeti verir. Adam başı eğik kabul eder; renkler serinler. |
| 24,6 – 29,0 | Çünkü cennetin meyveleri gibi kopardıkça yerine aynı gelmek sırrıyla… | Cennet bahçesinde alçak bir dalda üç nar, koyu yeşil gölgelik. Kamera aşağı iner: dal dolu kalır, altta çimende sade bir tepside aynı nar, önünde dere akar. El yok, büyüme animasyonu yok. |
| 29,0 – 35,6 | …bâki hükmünde olan amel-i uhrevî meyvesini bu dünyada fâni bir surette yemek, kâr-ı akıl değildir. | İnfografik. Üstte bahçe kıyısında kalıcı ışık; çizgisi kadrajın dışına uzanır. "Bu dünyada" denince o ışık söner, aynı ışık dünyadaki fidanın dibinde belirir. Kısa çizgisi biter ve ışık söner. "Kâr-ı akıl değildir"de kalıcı çizgi geri gelir ve vurgulanır. |
| 35,6 – 42,0 | Bâki bir lambayı, bir dakika yaşayacak ve sönecek bir lamba ile mübadele etmek gibidir. | Temsil sahnesi: rafta pirinç fener ve kısa bir mum. Eller ikisini değiş tokuş eder. Mum hızla erir ve söner, oda kararır. Kadran, halka ve parıltı yoktur. |
| 42,0 – 51,8 | İşte bu sırra binaen ehl-i velayet, hizmet ve meşakkat ve musibet ve külfeti hoş görüyorlar, nazlanmıyorlar, şekva etmiyorlar. | Bulutlu bir akşamüstü dağ yolu. Adam sırtında yük, elinde ibrikle yürür ve kuru fidanı sular. Yol dikleşir, fırtına çıkar, yük ıslanır; adam sakin yürümeyi sürdürür. Uzakta yol alan başka insanlar görünür. |
| 51,8 – 54,6 | اَلْحَمْدُ لِلّٰهِ عَلٰى كُلِّ حَالٍ diyorlar. | Zirvede, fırtına sürerken adam yükünü indirir ve dua eder. Kamera göz hizasında ve sabittir. Arapça ifade sade fildişi yazıyla kadrajın alt bölümünde, Türkçe manasının üstünde durur. |
| 54,6 – 59,6 | — | Boğaz kıyısında ellerde Risale-i Nur (Mektubat) ve Kur'an-ı Kerim; ekranda "Risale-i Nur · Mektubat · sf. 502". |

## Yeniden üretim

- `engine/`: Canvas2D ile çizim, ardından WebGL ile guaj bitirme katmanı (kâğıt, boya kabartısı, kırık kenar).
  Headless Chromium (Playwright) ile render edilir.
  - Kare önizleme: `node preview.mjs <klasör> <saniye…> --tl=./timeline.js`
  - Video: `node render.mjs cikti.mp4 --tl=./timeline.js --from=0 --to=59.6 --workers=2`
  - Sahneler:
    - `scenes/world3.js` + `scenes/world3_env.js` (dünya, berzah, âhiret);
    - `scenes/lamps.js` (lamba temsili);
    - `scenes/mountain.js` (veliler);
    - `scenes/endcard_photo.js` (kapanış).
  - `*.NOTES.md` dosyaları her sahnenin tasarım kararlarını anlatır.
- `sfx/`: `make_sfx.py` (`cues.json`'dan efekt sentezi) → `mix.py` (ses temizliği, efekt kısma, -14 LUFS).
  `REPORT.md` ilk sürüme aittir.
- `hizalama/`: wav2vec2 CTC kelime hizalaması (`align.py`) ve `timing.js` üretimi (`gen_timing.py`).

Yazı tipleri Google Fonts'tan (SIL Open Font License): Amiri, Cormorant Garamond, Cormorant SC, EB Garamond, Marcellus.
