# Kenz tanıtım filmi

Kenz için hazırlanan ~72 saniyelik tanıtım filminin kurgu ve render araçları. Film; her vuruşta değişen,
film dokusu verilmiş stok görüntülerin üzerinde küçük harfli mottolar, ardından krem bir kart ve Kenz logosuyla biter.

Stok görüntüler ve render çıktıları depoda **tutulmaz** (lisans ve boyut nedeniyle); kimlikleri kurgu defterinde yazılıdır.

## Dosyalar

| Dosya | Görev |
|---|---|
| `plan_olustur.py` | **Kurgu defteri.** Motto sırası, satır kırılımları, her mottonun kaç vuruş kaldığı ve altındaki klipler burada elle yazılır. |
| `kurgu.py` | Planı (vuruş cinsinden) kare hassasiyetinde kurgu listesine (`kurgu.json`) çevirir, özet ve uyarı basar. |
| `render.py` | Kurgu listesini kare kare render eder: itme, renk, mikro erime, yazı, kart, logo, film dokusu, ses. |
| `gorunum.py` | Film görünümü: ton eğrisi, renk, halasyon (`grade`) ve gren, titreme, toz (`texture`). |
| `yazi.py` | Türkçe yazı katmanları (kerning, harf aralığı, alt-piksel ortalama). |
| `muzik/bestele.py` | Filmin özgün müziği, kod olarak (yorum **A5** = A4 + yeni bitiş): nota, örnekleyici, sentez, miks ve master tek dosyada. Gerçek çalgı örnekleri (fluidsynth + iki ses bankası) ile numpy sentezi birlikte kullanılır. `python3 muzik/bestele.py` → `muzik/muzik.wav` (72,5 sn, 48 kHz / 24 bit, −16 LUFS); her çalıştırmada bayt bayt aynı dosya. |
| `muzik/bestele_a4g.py` | Aynı beste, bas sesi belirgin biçimde önde (yorum **A5g** = A4g + yeni bitiş; **filmde kullanılan**) → `muzik/a4g/muzik.wav`. |
| `muzik/bestele_a6.py`, `muzik/a6_katmanlar.py` | A5g + montajın kesmelerine oturan, birbiri ardına giren dört yeni katman (yorum **A6**): ışıltı (celesta / glockenspiel), timpani, yaylı ostinato, bakır → `muzik/a6/muzik.wav`. A5g'yi kendi fonksiyonlarıyla kurar, katmanları ekler, A5g'nin master'ından geçirir. |
| `muzik/bestele_a3.py` | Bas sesi eklenmeden önce seçilen kayıt (yorum **A3**) → `muzik/a3/muzik.wav`; ölçümlerde karşılaştırma dosyası. |
| `muzik/kaynak_indir.sh` | Müziğin dış ses dosyalarını (bir ses bankası, bir bas davulu örneği) indirir ve md5 ile denetler. |
| `muzik/olcum/` | Müziği dinlemeden denetleyen ölçüm betikleri: teslim ölçüleri, işaret anları, bas sesinin katkısı, riskler. |
| `muzik/rapor.md`, `muzik/rapor_a4g.md`, `muzik/rapor_a5.md`, `muzik/rapor_a6.md` | A4, A4g, yeni bitişin (A5 / A5g) ve dört yeni katmanın (A6) ölçüm raporları ve bilinen zayıflıkları. |
| `araclar/sstk.py` | Shutterstock arama / önizleme indirme yardımcısı (yalnızca okuma). |
| `araclar/koleksiyon.py` | Kurgudaki bütün klipleri Shutterstock hesabında tek koleksiyonda toplar ve hepsinin abonelik planında olduğunu denetler. Lisanslamaz; lisanslamayı hesap sahibi yapar. |
| `araclar/lisansli_indir.py` | Kurgudaki kliplerin hesapta **zaten lisanslanmış** filigransız dosyalarını `footage/lisansli/` altına indirir. Yeni lisans almaz (yalnızca lisans listesini okur ve var olan lisansın indirme bağlantısını ister); indirmenin hak harcamadığını ilk dosyada doğrular. |
| `araclar/cekim_tablosu.py` | Her çekimden üç kareyle numaralı kontrol tabloları üretir (kurguyu izlemeden gözden geçirmek için). |
| `varliklar/` | Logo katmanları ve yazı tipi: Kenz Serif (Sedan Regular'ın türevi; "a" ve "e" daha büyük iç boşlukla yeniden çizildi, SIL OFL). Çizim betikleri `varliklar/font/kaynak/` içinde. |

## Çalıştırma

```bash
pip install numpy opencv-python-headless pillow        # ffmpeg de kurulu olmalı
export KENZ_CALISMA=/yol/calisma                       # içinde footage/previews/<id>.mp4 (veya footage/lisansli/<id>.mp4)

python3 plan_olustur.py claude > plan.json
python3 kurgu.py plan.json kurgu.json                  # özet + uyarılar
python3 muzik/bestele.py                               # müziği üretir (~1 dakika; önce "Müzik" bölümündeki kurulum)
python3 render.py kurgu.json film.mp4 --boyut 1920x1080
python3 render.py kurgu.json kare.png --kare 12.5      # tek kare önizleme
python3 araclar/cekim_tablosu.py kurgu.json tablo        # tablo_1.jpg, tablo_2.jpg ...
```

`footage/lisansli/` klasöründe aynı kimlikle lisanslı (filigransız) dosya varsa önizleme yerine o kullanılır.

### Lisanslı dosyalarla son çizim

Kurgu, hepsi 29,97 kare/sn olan filigranlı önizlemelerle ayarlandı; lisanslı dosyalar ise 23,976 / 24 / 25 / 29,97 / 30
kare/sn'dir ve kimi taramalı ya da telesinelidir. `render.py` onaylanan taslağı şöyle tutturur:

- **Hız:** kaynak her zaman tam kare adımıyla okunur (hareket pürüzsüz kalır). Tam adım taslaktaki hızı tutturamıyorsa
  (25 karelik dosyada 0,8x yerine 0,96x gibi) fark çekimin iki ucuna eşit dağıtılır: çekimin ortası taslaktaki anın aynısıdır.
- **Tarama:** "taramalı" işaretli dosyanın kullanılan aralığı ölçülür (`idet`). Gerçek video taraması açılır (`bwdif`);
  3:2 telesine geri alınır (`fieldmatch` + `decimate`, yinelenen kare kalmaz); işaret yanlışsa dokunulmaz.
- **Renk:** bütün kaynaklar önizlemeler gibi BT.601 katsayılarıyla çözülür ("bt709" etiketli dosyalar da), film de aynı
  katsayılarla kodlanıp "bt709" diye etiketlenir. Onaylanan taslaklar böyle üretildi; görüntü onlardaki gibi kalır.
  Tek kare çıktısı (`--kare`) ve kontrol tabloları, oynatıcının göstereceği renklerle yazılır (`render.ekran_rengi`).
- **Çekime özel düzeltmeler** (kurgu defterinde çekimin seçenekleri): `"aralik": "tv"`: dosya "tam aralık" diye
  etiketli ama verisi 16-235 ise; `"tekrarsiz": True`: dosya 24 karelik görüntüyü kare yineleyerek 30 karede taşıyorsa
  yinelenen kareler atlanır.

```bash
python3 araclar/lisansli_indir.py kurgu.json            # hesapta lisanslı dosyaları indirir (yeni lisans almaz)
python3 render.py kurgu.json film.mp4 --boyut 1920x1080 # ~11 dakika (2 işçi); 1080p'de bit hızı tavanı 45 Mbit/sn
```

## Müzik

Müzik kodla bestelendi. Yapım sırasında onu dinleyebilen kimse olmadı: parça kurularak yazıldı ve yalnızca ölçülerek
doğrulandı (raporlar: `muzik/rapor.md`, `muzik/rapor_a4g.md`, `muzik/rapor_a5.md`, `muzik/rapor_a6.md`). Son kararı dinleyen kişi verir.

```bash
apt install fluidsynth fluid-soundfont-gm              # fluidsynth 2.3.4 ve FluidR3_GM.sf2
pip install numpy scipy soundfile mido
bash muzik/kaynak_indir.sh                             # gu.sf2 → muzik/sf/, bas davulu örneği → muzik/kaynak/

python3 muzik/bestele.py                               # A5  → muzik/muzik.wav       md5 2c709ea9beb3891c231434fd7bf3dc26
python3 muzik/bestele_a4g.py                           # A5g → muzik/a4g/muzik.wav   md5 92c288efbaf08c985f3e328a363a536e   (filmdeki müzik)
python3 muzik/bestele_a3.py                            # A3  → muzik/a3/muzik.wav    md5 2ea8fc2827713d99df353d0b5180bf99
python3 muzik/bestele_a6.py                            # A6  → muzik/a6/muzik.wav    md5 08d27b7f3bdd47a45d3a34113a3a8caf   (A5g + 4 katman)
python3 render.py kurgu.json film.mp4 --muzik muzik/muzik.wav        # filmi başka bir yorumla denemek için
```

- **A3:** seçilen kayıt. Kornolar, sıcak yaylılar, yuvarlak synth pedleri, arp + piyano "motor", beş katmanlı bas, söylenebilir bir tema.
- **A4:** A3 + baştan sona sıklaşan, yükselen ve parlaklaşan bas sesi (ölçüde 1 notadan 8–12 notaya); 57,5. saniyede Mi'ye iner.
- **A4g:** A4 ile aynı notalar; bas belirgin biçimde önde, eşlik sesleri geride.
- **A5 / A5g:** A4 / A4g'nin 56,25. saniyeye kadarki bölümü aynen; ondan sonrası yeniden yazıldı ("motivasyon + epik"):
  varıştan önce yükselen arp ve yumuşak davul, varışta açılan akor, kart kelimelerinde yükselen üç akorluk bir cümle
  (La - Si - Do diyez minör 7), logo çizilirken gerilim, harflerde çıkan dört nota ve tam bir Mi majör son akor.
  Eski A4 / A4g betikleri depo geçmişindedir (md5 bda99725…, 83317b67…).
- **A6:** A5g aynen + dört yeni katman, kesmelere oturan ve birbiri ardına giren: 12,5 sn ışıltı (her kesmede logonun imza
  motifi, akora taşınarak; 23. ölçüde varışa yükselen "roket"), 22,5 sn timpani (Si2 üzerinde kresendo ruloyla girer),
  32,5 sn yaylı ostinato (onaltılıklar), 42,5 sn bakır (trombon + korno, açık beşli vuruşlar). Yeni katmanlar varıştan hemen
  önce nefes alıp 57,42 sn'de kapanır; 57,5 sn'den sonrası A5g ile aynıdır (yalnızca master kazancı farkı).
- Hepsinde işaret anları aynıdır: varış 57,5 sn; kart kelimeleri 60,0 / 61,25 / 62,5 sn; logo 65,0–66,875 sn; son akor 67,5 sn.
- Org, koro ve davul seti yoktur; A3–A5g'de tek vurmalı ses varıştaki yumuşak bas davulu vuruşudur, A6'da ayrıca orkestra
  timpanisi vardır.
- md5 değerleri yukarıdaki sürümlerle (fluidsynth 2.3.4, numpy 2.5, scipy 1.18) doğrulandı; başka sürümlerde parça aynı kurulur, son bitler değişebilir.

Ölçüm (her çizim ~8 GB bellek ister; sırayla çalıştırın):

```bash
for t in A3 A4 A4g; do bash muzik/olcum/s0_render.sh $t; done      # kanalları muzik/_olcum/ altına çizer
python3 muzik/olcum/s1_teslim.py                                    # sonra s2_isaret, s2b_isaret_ek, s3_bas … s8_son (bu sırayla)
```

Ses kaynaklarının lisansları: FluidR3_GM (MIT), GeneralUser GS 2.0.3 (GeneralUser GS License v2.0: ticari işler dahil
müzik yapımında serbest), VSCO-2-CE bas davulu örneği (CC0). Ses dosyaları depoda tutulmaz.

## Kurgu kuralları

Referans filmden ölçülen kurallar uygulanır:

- Her vuruşta bir görüntü (96 BPM, vuruş = 0,625 sn = 24 kare/sn'de 15 kare).
- Her kesmede 4 karelik yumuşak geçiş; her çekimde merkezden doğrusal itme (%100 → %140).
- Motto kesme karesinde kaybolur, yenisi 2 kare sonra belirir; harf aralığı çekim boyunca yavaşça açılır.
- İki satırlı bazı mottolarda ikinci satır bir iki vuruş sonra belirir (soru-cevap, ek düşünce): `satir_vuruslari`.
- Açılışta ve finale doğru itme hızlanır (%100 → %162); son iki vuruş çift hızda dört görüntüyle geçer.
- Aynı klip en fazla iki kez, farklı kesitlerle ve en az 19 vuruş arayla kullanılır.
- Bütün klipler hesabın abonelik planının içinden seçilir (API aramasından çıkan klipler planın içindedir; plan dışı kimlikler API'den dönmez).
- Montaj doruk noktasında krem karta erir; kartta ikinci satır kelime kelime gelir, sonra logo çizilerek kurulur.

Mottoların metni kullanıcının listesinden alınır; satır kırılımları seçilmiştir. Kullanıcının onayladığı üç yazım
düzeltmesi vardır: "zekâ" (düzeltme işaretiyle), "nispetinde", "bilgisiyledir".
