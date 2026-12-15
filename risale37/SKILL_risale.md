---
name: "risale-shorts-video"
description: "Risale-i Nur pasajı ve ses kaydından, okunan manayı Kurzgesagt modeliyle gösteren dikey (9:16) Shorts videosu üretir (kelime manaları, katalog stili, kitaplı kapanış). Kullanıcı metin ve ses kaydı verip video istediğinde (\"video üret\", \"shorts yap\", \"42. stille video\"), adını anmasa da kullan."
---

# Risale-i Nur Shorts videosu

Kullanıcı bir Risale-i Nur pasajı ile o pasajın okunduğu ses kaydını verir. Sen, ses boyunca **o an okunan cümlenin manasını** yansıtan animasyonlu görsellerle dikey bir YouTube Shorts videosu üretirsin. Örnek alınan şey *Kurzgesagt – In a Nutshell* kanalının **modelidir** (anlatıma paralel akan, manayı gösteren, özenli animasyon); teması (uzay) değil.

Kullanıcı bu işi sürekli yaptırıyor, teknikle uğraşmak istemiyor ve taslak ya da seçenek değil, **tek seferde, olabilecek en iyi tek videoyu** bekliyor. Kalite beklentisi çok yüksek: görsel kalitede Kurzgesagt'ın gerisinde kalan iş başarısızdır; hedef onu geçmektir (bkz. "Düstur"). Ara onay isteme, kararları kendin ver; yalnız "Ne zaman sorarsın" başlığındaki durumlarda sor.

Bütün kararların tek ölçüsü: **video bittiğinde izleyicinin aklında görseller değil, okunan mana kalmalı.** Görsel sese hizmet eder, onunla yarışmaz.

Aşağıda "kullanıcı kuralı" diye geçen her şey, kullanıcının defalarca yazdığı talimatlardan ve yaptığı düzeltmelerden gelir; yorum payı yoktur. Geri kalanı, o kuralları tutturmanın denenmiş yoludur.

**Sözlük**
- *İnteraktif*: kullanıcı bu kelimeyi "anlatıma eşlik eden animasyonlu görsel öğe" anlamında kullanır; tıklanabilir bir şey kastetmez.
- *Kelime manası*: günümüz Türkçesinde kullanılmayan bir kelime okunurken ekranda beliren kısa karşılık.
- *Mana birimi*: tek bir fikri taşıyan cümle ya da cümlecik.
- *Olay*: izleyicinin gözünü çeken her görsel değişiklik (bir öğenin girmesi, dönüşmesi, kameranın yeni bir yere gitmesi, sahne geçişi).
- *Döngü*: sahnede hiç durmadan tekrarlanan küçük, sakin hareket (yaprak salınımı, nefes, akan su). Olay sayılmaz.
- *Vites*: videonun dinamiklik seviyesi; kullanıcı ürettirirken söyler (1 ya da 2). Bkz. "Dinamiklik vitesleri".

## Düstur (çok önemli; asla unutulmaz, asla atlanmaz)

**Kesinlikle riayet edilecek, asla unutulmayacak ve asla atlanmayacak düstur budur.** Kullanıcının kendi sözleri, harfi harfine ("o kanal" Kurzgesagt'tır):

> O kanalın kalitesine yetişebileceğine eminim. Onun 1200 saatte yaptığını sen bir saatte yaparsın. Onun kalite ve seviyesinden biraz da olsa geri kalmamanı kesinlikle istiyorum. Onun kalitesine yetişebileceğin noktasında sana güvenim çok büyük. Hatta öyle bir kaliteli olsun ki “kurzgesagt”ın kalitesinin çok üstünde olsun. Öyle bir kaliteli ve güzel video yap ki çığır açsın, şuana kadar dünya çapında yetişilememiş kalitede bir video olsun. Bu dediğimin dışına kesinlikle çıkma lütfen. videoyu en güzel haliyle üret. Tek video üret onunda olabilecek en mükemmel halinde üret, Kalitede dünya çapında yetişilemeyecek derecede üret tüm yönlerden videoyu. Bu dediğimi bir şekilde kesinlikle başar. Bu dediğimin dışına kesinlikle çıkma.

Düstur her videoda, ilk adımdan teslime kadar geçerlidir; işin uzaması, zorluğu ya da "bu kadarı yeter" düşüncesi onu gevşetmez. "Bir saatte yaparsın" sözü bir güven ifadesidir, süre sınırı değil: işi aceleye getirme. Düsturu tutmanın yolu:

- **Üç durakta bu bölüme dön ve işi onunla ölç:** anahtar karelerde, tam render'dan önceki önizlemede ve teslimden önce ("Son kontrol"ün son maddesi). Uzun işte ilk unutulan şey kalite çıtasıdır; bu duraklar onun içindir.
- **Ölçü:** her kare ve her hareket için sor: işçilik ve özen bakımından Kurzgesagt'ın en iyi işinin yanına konsa geride kalır mı? Kalıyorsa bitmemiştir. Hedef yetişmek değil, onu açık farkla geçmektir. Yolu "Görsel kalite"deki yön yön gözden geçirmedir; "idare eder" denen hiçbir şey videoya girmez.
- **Düstur öbür kullanıcı kurallarını gevşetmez, onlarla birlikte geçerlidir:** çığır açan kalite daha fazla hareketle ya da süsle değil; mananın önde kalmasıyla, seçilen vitesin ölçüsüyle, edeple ve kusursuz işçilikle aranır.
- **Kendini kandırma:** geride kalan bir yön görüyorsan "oldu" deme, düzelt. Bütün imkânları tükettikten sonra hâlâ kalan bir eksik varsa saklama; teslim notunda tek satırla söyle. Notta videoyu övme.

## Girdiler

| Girdi | Açıklama |
|---|---|
| **Ana metin** | Okunan pasaj, harfi harfine. Altındaki `Risale-i Nur/Kitap/sf.N` satırı kaynaktır; seslendirilmez. |
| **Parantezli metin** | Aynı pasajın, bazı kelimelerden sonra parantez içinde günümüz Türkçesi karşılığı yazılmış hali. Bu parantezler ekranda çıkacak kelime manalarıdır; hangilerinin çıkacağına kullanıcı karar vermiştir. Ekleme, çıkarma, düzeltme yapma. (Ana metinde de bulunan parantezler pasajın kendi parçasıdır, kelime manası değildir.) |
| **Künye** | Kapanışta ekranda görünecek satırlar (ör. *Risale-i Nur · Mesnevi-i Nuriye · Onuncu Risale · 215. Sayfa*). Aynen kullan. Verilmemişse kaynak satırından kur; bölüm adını tahmin etme. |
| **Ses kaydı** | Pasajın okunuşu. Videonun süresini ve bütün zamanlamayı o belirler; kesilmez, hızı değiştirilmez. |
| **Stil numarası** | Atölye Stil Kataloğu'ndaki stilin numarası (ör. 42). |
| **Vites** | Dinamiklik seviyesi: **1** (sakin) ya da **2** (Kurzgesagt ölçüsü). Kullanıcı "2. viteste", "vites 2" gibi söyler. |

## Ne zaman sorarsın

- Ses kaydı ya da ana metin yoksa: başlama, iste.
- Stil numarası yoksa: katalogdan pasaja en uygun üç stili (numara ve adıyla) öner, kullanıcı seçsin.
- Vites söylenmemişse: işaretlenebilir seçenekle "1. vites (sakin)" mi "2. vites (Kurzgesagt)" mi diye sor; beklerken vitesten bağımsız işlere (ses, hizalama, manalar, stil, kapanış) devam et.
- Parantezli metin yoksa: kelime manasız mı üretilsin, yoksa önce parantezli metin mi hazırlansın, sor.
- Kapanış görselinde lisanslama, indirme ya da kredi harcayan bir adıma gelince (bkz. Kapanış).
- Ses kaydı metinle ciddi biçimde uyuşmuyorsa (atlanmış ya da fazladan okunmuş cümle).

Kullanıcı soruların **işaretlenebilir seçeneklerle** (soru aracı varsa onunla) sorulmasını ve telefonuna **bildirim** gelmesini ister; bildirim aracı varsa soru sorduğunda ve video bittiğinde gönder. Bunların dışında soru sorma: belirsiz yerde en makul yorumu seç, teslim notunda bir satırla söyle.

## Değişmez kurallar (hepsi kullanıcı kuralı)

1. Dikey 9:16 Shorts. **Tek video**; taslak, seçenek, ikinci sürüm yok.
2. **Arka plan müziği yok.** Ses efekti olabilir ama kısık ve hoş; baskın olan her zaman okuyan kişinin sesidir.
3. Tema uzay değil; videonun görsel dünyası pasajın manalarından çıkar.
4. Stil, katalogdan verilen numaradır; kullanım katalogda bir daireyle işaretlenir.
5. **Dinamiklik, kullanıcının söylediği vitestedir** (1: sakin, 2: Kurzgesagt ölçüsü). Hiçbir viteste Kurzgesagt ölçüsü aşılmaz; her kelimeye ayrı görsel yok; görsel, manayı arka plana itmez.
6. Kelime manaları: kelimenin ilk sesiyle aynı anda, yalnız mana, kutusuz ve çizgisiz, aynı anda tek mana.
7. **Allah ile ilgili hiçbir şey görselleştirilmez.** İslam'ı temsil etmeyen mistik öğe yok. Âhiret tasvirleri kaynaklara tam uygun.
8. Mecaz, lafzıyla değil manasıyla gösterilir.
9. İnsan çizilecekse erkek; sade, ayrıntısız, ama düzgün ve hatasız.
10. Kapanış: fotoğraf gerçekliğinde okuma köşesi; Risale ciltleri `#D68661`, Kur'an-ı Kerim `#144173`; her videoda farklı sahne.
11. Depoda ya da çalışma klasöründe önceki videolar ve kodları varsa (ör. `video`, `video2` klasörleri) **açma, örnek alma**. Her video sıfırdan, bu skill'e göre tasarlanır.

## İş sırası

1. Pasajı anla, mana birimlerine böl
2. Kapanış görselini başlat (kullanıcıyı bekleyebilir; o yüzden erken)
3. Stili katalogdan al
4. Kelime zamanlarını çıkar
5. Kelime manası çizelgesini kur
6. Mana planını yaz, dinamikliği vitese göre denetle
7. Anahtar kareleri çiz, görünümü oturt, Düstur'la ölç
8. Animasyon, ses, render
9. Son kontrol (son maddesi Düstur)
10. Teslim et, katalogda daireyi işaretle

Listede `video-making` skill'i varsa render'a geçmeden onu da yükle; kare üretimi ve kodlama mekaniği oradadır. İş uzun olduğu için adımları görev listesinde tut.

---

## Pasajı anla

- Pasaj ne söylüyor: iddiası, delili, sonucu ne? İki üç cümleyle kendi notuna yaz. Manayı yanlış anlarsan görsel de yanlış olur.
- Eski kelimeleri parantezli metinden ve gerekirse Risale-i Nur lügatinden (rnk.tr/lugat) doğrula.
- Pasajı **mana birimlerine** böl. Kısa hitaplar ("İ'lem eyyühe'l-aziz!") ayrı sahne olmaz, komşusuyla aynı sahneyi paylaşır.
- **Temayı manadan çıkar:** mekân, nesneler ve renk iklimi pasajın kendi temsillerinden ve konusundan gelsin. Yıldızlar, gezegenler, galaksi varsayılan fon değildir; yalnız metin onlardan söz ediyorsa o kadarı gösterilir. Dikkat: Risale'de "dünya" çoğu yerde gezegen değil "bu hayat, bu âlem" demektir; küreyi yıldızlı uzay fonunda gösterme refleksinden kaçın.

## Stil: Atölye Stil Kataloğu

Kullanıcının Claude'da **"Atölye Stil Kataloğu"** adlı bir yapıtı (artifact) var: 240 çizim ve render stili, her biri numaralı (`S-042` gibi) ve aynı örnek sahneyle gösterilmiş.

- **Bul:** yapıt araçlarıyla ara (ör. `list_artifacts`, sorgu `stil kataloğu`). Başlığın sonunda "(Copy)" olabilir.
- **Oku:** sayfa yaklaşık 1 MB; tamamını bağlama alma. `read_file` aracına `paths: ["index.html"]` vererek dosyayı diske indir; içindeki `const KATALOG = {...}` verisinden, küçük bir betikle yalnız `no` alanı istenen numara olan stili çıkar.
- **Bak:** stilin `gorsel` alanındaki örnek görseli (ör. `stiller/S-042-akrilik/ornek.webp`) aynı araçla al ve incele. Stili en iyi o görsel anlatır. Örnek sahnenin konusu (Yeşil Kubbe, minare, çiçekler) stilin parçası değildir; ondan yalnız tekniği al.
- **Stil kurallarını yaz:** `tanim`, `ayirt_edici` ve `kodla_cizim` alanlarından bu video için 5–8 maddelik bir liste çıkar (kenar, doku, gölgeleme, fırça ya da çizgi, renk davranışı). `kodla_cizim` o görünümün kodla nasıl elde edildiğini anlatır; aynı tekniği kullan.
- **Palet** başlangıçtır, sınır değil (kullanıcı kuralı): pasajın manasına göre genişlet, uyumu koru.

Katalog araçlarla açılamıyorsa stili tahminle seçme; kullanıcıdan o stilin kimlik kartını (tanım, ayırt edici özellikler, palet) ve örnek görselini iste.

Stil, videonun animasyonlu bütün sahnelerine tutarlı uygulanır. İki istisna: kelime manaları ile künye (her stilde aynı zarif tipografi) ve kapanış sahnesi (fotoğraf gerçekliği). Stil ne olursa olsun bu skill'in kuralları (okunaklılık, sade insan figürü, edep, dinamiklik) geçerlidir.

## Kelime zamanları

Her şeyin eşzamanı buna dayanır; tahminle ya da cümle süresini kelimelere bölerek yapma. Metin zaten bilindiği için yazıya dökme değil **zorunlu hizalama** (forced alignment) kullan: bilinen metni sese oturtur ve her kelimenin başlangıcını birkaç on milisaniye doğrulukla verir.

1. **Okunuş metnini hazırla** (`okunus.txt`): ana metnin yalnız seslendirilen kısmı. Kaynak satırını ve kelime manası parantezlerini çıkar. Arapça ibare ve âyetleri okunduğu gibi Latin harfleriyle yaz (ör. `tecrî min tahtihe'l-enhâr`); rakam varsa yazıyla yaz.
2. Aşağıdaki betiği çalıştır. Kurulum: `pip install --break-system-packages torch torchaudio --index-url https://download.pytorch.org/whl/cpu`. İlk çalıştırmada yaklaşık 1,2 GB model iner; bir dakikalık kayıt işlemcide yarım dakikadan kısa sürer.

```python
# hizala.py — kullanım: python3 hizala.py SES_DOSYASI okunus.txt kelimeler.json
import sys, json, re, subprocess
import numpy as np, torch, torchaudio

ses, metin_yolu, cikti = sys.argv[1:4]
SR = 16000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', ses, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).copy()
x /= max(1e-6, float(np.abs(x).max()))

TR = str.maketrans({'ç': 'c', 'ş': 's', 'ğ': 'g', 'ı': 'i', 'ö': 'o', 'ü': 'u', 'â': 'a', 'î': 'i', 'û': 'u',
                    'ê': 'e', 'ô': 'o', 'İ': 'i', 'I': 'i', 'Ç': 'c', 'Ş': 's', 'Ğ': 'g', 'Ö': 'o', 'Ü': 'u',
                    'Â': 'a', 'Î': 'i', 'Û': 'u'})
kelimeler = []                                  # (metindeki kelime, hizalanan harfler)
for w in open(metin_yolu, encoding='utf-8').read().split():
    harf = re.sub(r'[^a-z]', '', w.translate(TR).lower())
    if harf:
        kelimeler.append((w, harf))

bundle = torchaudio.pipelines.MMS_FA
model = bundle.get_model(with_star=False, dl_kwargs={'progress': False}).eval()   # ilerleme çubuğu çıktıyı boğar
sozluk = bundle.get_dict(star=None)

PEN, KEN = 40 * SR, 2 * SR                      # uzun kayıtlar için 40 sn'lik pencereler, 2 sn bindirme
parcalar, bas = [], 0
with torch.inference_mode():
    while bas < len(x):
        a, b = max(0, bas - KEN), min(len(x), bas + PEN + KEN)
        em, _ = model(torch.from_numpy(x[a:b])[None])
        em = torch.log_softmax(em[0], -1)
        oran = em.shape[0] / (b - a)
        i0 = int(round((bas - a) * oran))
        i1 = em.shape[0] if b == len(x) else int(round((bas + PEN - a) * oran))
        parcalar.append(em[i0:i1])
        bas += PEN
em = torch.cat(parcalar)[None]
kare_sn = len(x) / SR / em.shape[1]

hedef = torch.tensor([[sozluk[c] for _, h in kelimeler for c in h]], dtype=torch.int32)
yol, skor = torchaudio.functional.forced_align(em, hedef, blank=0)
dilim = torchaudio.functional.merge_tokens(yol[0], skor[0].exp())

n = int(0.02 * SR)
rms = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'same') + 1e-12)
esik = np.percentile(rms, 75) * 10 ** (-30 / 20)

out, k = [], 0
for i, (w, h) in enumerate(kelimeler):
    d = dilim[k:k + len(h)]; k += len(h)
    s, e = d[0].start * kare_sn, d[-1].end * kare_sn
    p = float(np.mean([t.score for t in d]))
    uyari = []
    if p < 0.35: uyari.append('düşük güven')
    if e - s > 1.8: uyari.append('çok uzun')
    if rms[int(s * SR):max(int(s * SR) + 1, int(e * SR))].mean() < esik: uyari.append('sessizliğe oturmuş')
    out.append(dict(i=i, w=w, s=round(s, 3), e=round(e, 3), p=round(p, 2), **({'uyari': uyari} if uyari else {})))
json.dump(out, open(cikti, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for o in out:
    print(f"{o['i']:3d} {o['s']:7.2f} {o['e']:7.2f} {o['p']:.2f} {o['w']}" + ('   <-- ' + ', '.join(o['uyari']) if 'uyari' in o else ''))
```

3. **Doğrula.** Çıktıda uyarılı kelimelere bak. Bir iki tekil "düşük güven" (özellikle Arapça ibarelerde) olağandır. Uyarılar bir bölgede yığılıyorsa okunuş metni sesle uyuşmuyordur: okuyan bir şey atlamış ya da eklemiş olabilir; o bölgeyi bir konuşma tanıma modeliyle yazıya döküp metni düzelt ve yeniden hizala. Ayrıca `ffmpeg -af silencedetect=noise=-35dB:d=0.35` ile bulunan duraksamaların cümle sonlarına denk geldiğini kontrol et.
4. Model indirilemiyorsa: bağlı araçlar arasında kelime zamanı veren bir yazıya dökme aracı varsa onu kullan (kredi harcıyorsa önce sor). O da yoksa duraksamalara dayalı yaklaşık hizalama yap ve teslim notunda eşzamanın yaklaşık olduğunu açıkça söyle.

Kayıt ilk anda konuşmayla başlıyorsa videonun başına yarım saniyelik nefes payı ekleyebilirsin; o zaman bütün zamanları aynı miktarda kaydır.

## Kelime manaları

Kullanıcı kuralı: günümüz Türkçesinde kullanılmayan bir kelime **okunduğu anda**, ekranda zarif bir altyazı gibi günümüzdeki karşılığı belirir. Onun örneği: "tereccuh eder (üstün gelir)" — "tereccuh"un **"t"si duyulduğu anda** "üstün gelir" ekrandadır.

**Çizelgeyi kur** (`manalar.json`):

1. Parantezli metindeki her kelime manası için, önce manayı **hangi ifadenin** karşıladığını belirle; mana kaç kelimeyi karşılıyorsa o kadar geriye git:
   - tek kelime: `havass (duyular)`
   - terkip: `âlem-i âhirete (âhiret âlemine)`
   - fiil öbeği: `ihsas ve ifaza etmek (hissettirmek ve feyizlendirmek)`
   - bütün bir Arapça ibare ya da âyet: mana, ibarenin tamamını karşılar
   - manada karşılığı olmayan baştaki kelimeler kapsama girmez: `bir fihriste (içindekiler listesi)` → kapsam yalnız `fihriste`
2. **Giriş anı** = kapsanan ifadenin ilk kelimesinin başlangıcı (`kelimeler.json`'daki `s`).
3. **Belirme:** girişten 0,1 sn önce başlar, 0,2–0,25 sn'de tamamlanır; yani kelime duyulduğu anda mana okunur haldedir. Geç kalan mana bu işin en görünür hatasıdır.
4. **Kalış:** kapsanan ifadenin okunuşu bitene kadar, üstüne yaklaşık 1,2 sn okuma payı; en az 1,6 sn.
5. **Çekilme:** 0,3–0,4 sn'de yumuşakça. Sıradaki mana gelecekse önceki, yenisi belirmeye başlamadan hemen önce 0,15 sn'de çekilir. **Ekranda hiçbir an iki mana birlikte görünmez.** Bu yüzden art arda gelen manalarda kalış kısalır; olağandır, zamanı ses belirler. İki mana bir saniyeden yakın düşüyorsa okuma süresini korumak için o ikisinde belirme ve çekilmeyi 0,1 sn'ye indir; yine de yarım saniyeden az görünen mana kalırsa hangileri olduğunu teslim notunda söyle.

**Görünüş** (kullanıcı kuralı):

- Yalnız mananın kendisi yazılır: parantezin içi, harfi harfine. Hangi kelimenin manası olduğu yazılmaz; "kelime = mana" eşlemesi, üstünde küçük yazı, tırnak, nokta eklenmez.
- **Kutu, şerit, çerçeve, alt çizgi yok.** Yazı sahnenin üstünde tek başına, zarif ve kaliteli bir altyazı gibi durur.
- **Allah lafzı ve isimleri yukarıda yazılır:** bir manada "Allah", O'nun bir ismi ya da O'nu kasteden kelime (Rab, Yaratıcı, Hak…) geçiyorsa o kelime, satırdaki diğer kelimelerin hizasından biraz yukarıda durur: yazı boyunun yaklaşık altıda biri kadar (0,15–0,18 em). Mananın tamamı böyle bir kelimeyse tamamı o kadar yukarıdadır. Ör. "Allah'ın isimlerine" → "Allah'ın" yukarıda, "isimlerine" olağan hizada.

**Bunu tutturmanın yolu:**

- Zarif, okunaklı bir serif (ör. Cormorant Garamond italik, orta kalınlık); fildişi ya da beyaz. Yazı tipinde `â î û İ ı ş ğ ç ö ü` gliflerinin hepsinin bulunduğunu kontrol et. Yazı tipini Google Fonts'un GitHub deposundan ya da npm'deki `@fontsource` paketlerinden alabilirsin.
- Okunaklılık **iki katmanlı yumuşak gölgeyle** sağlanır: sıkı (2–3 px bulanık, ~%80) ve geniş (15–20 px bulanık, ~%60–70). Yazının arkasına koyu leke ya da bant koyma; kutu gibi görünür.
- **Yer sabittir:** yatayda ortalı, karenin yaklaşık **%63** yüksekliğinde (1080×1920'de y≈1210). Genişlik en çok ~700 px; sığmayan mana dengeli iki satıra bölünür ve yukarı doğru büyür (alt satır yerinde kalır). Boyut 1080 genişlikte ~76–84 px ve video boyunca aynıdır.
- **Mana bandı:** her sahnenin kompozisyonunu, karenin %56–70 yüksekliği arasındaki orta bölüm sakin ve yaklaşık tek tonda (fildişi yazı için orta-koyu) kalacak şekilde kur. Açık ve koyu alanların sınırına düşen yazı, gölgeyle bile yarı yarıya kaybolur.
- Kelime manaları ve kapanıştaki künye dışında ekrana **başka yazı koyma** (başlık, etiket, açıklama, âyetin Arapça yazısı). Her ek yazı manalarla yarışır; Arapça yazıda en küçük hata da ağır kusurdur. Kullanıcı açıkça isterse o başka.

## Mana planı ve dinamiklik ölçüsü

Bu bölüm, kullanıcının en çok önem verdiği ve en sık bozulan noktadır. Kendi ifadesi: "Videodaki görseller aşırı dinamik olmasın, söylenen her kelime için ayrı interaktif devreye girmesin, okunan manalar görsel dinamiklik yüzünden arka planda kalmasın." Bazen aşırı dinamik görsel öğeler yüzünden dikkatin okunan manadan kaydığını, mananın arka planda kaldığını söylüyor. **Bu olmayacak.**

**Neden:** Risale metni yoğundur. İzleyici aynı anda üç iş yapar: sesi dinler, kelime manalarını okur, görsele bakar. Dikkat tektir; görsel onu harcarsa mana kaçar. Bu yüzden görselin işi dikkat çekmek değil, **manayı bir bakışta kavratıp dikkati sese geri vermektir.**

**Dinamiklik vitesleri (kullanıcı kuralı).** Kullanıcı ürettirirken vitesi söyler; video baştan sona o viteste üretilir. Kendi sözü: "Bu birinci vitesteki görsel dinamikliği olsun… Kurzgesagt videolarındaki dinamikliği tam tespit et onu yakala, o da ikinci vites olsun. Benim ürettirirken söylediğim viteste üretsin." Tavan her viteste Kurzgesagt'tır. İlke değişmez: görsel manayı bir bakışta kavratır ve dikkati sese geri verir; her hareket kusursuz olmalıdır.

Sayılar ölçülmüştür (2026-12-15, "Son kontrol"deki betikle ve kare kare): 1. vites Sözler 711 videosundan, 2. vites kullanıcının gönderdiği Kurzgesagt kaydından (2 dk 26 sn, 15 plan; infografik hariç resimli sahneler).

- **1. vites (sakin):** Sözler 711. Kullanıcı "çok durgun" buldu; yine de 1. vites istenirse tam bu ölçüde kal.
- **2. vites (Kurzgesagt):** sahne hiçbir an durmaz. Kamera ya iter, çeker ya da kayar; kamera durunca sahnenin kendisi (figür, ateş, su, balık) oynar. Mizah ve şakacı ayrıntı alınmaz; ton vakur kalır.

| Ölçü | 1. vites | 2. vites |
|---|---|---|
| Görsel fikir | Her mana birimine **bir** tane; her kelimeye değil. | Aynı; uzun mana biriminde fikir aynı dünyada birkaç kompozisyonla gelişir. |
| Plan süresi | 15–25 sn; sahne içinde gelişir. 3 sn'den kısa sahne yok. | Kesmeler arası medyan ~9 sn (2–22). Uzun planda kamera yolculuğuyla 2–4 kompozisyon; hızlı bir olay anlatımında 2–4 sn'lik planlar art arda gelebilir. |
| Olay sıklığı | Dakikada ~9; iki olayın başı arasında en az 2,5 sn. | Dakikada 25–30 (~2 sn'de 1). Kademeli grubun adımları 0,3–0,5 sn arayla; iki bağımsız ana olay arasında en az 1 sn. |
| Girişler | 0,6–1 sn yumuşak (saydamlık, hafif kayma), sonra durur. | Küçük öğe sıfırdan ölçeklenerek 0,13–0,17 sn'de belirir, hafifçe taşıp oturur. Büyük öğe kayarak, maskeyle açılarak ya da dönüşerek 0,5–0,9 sn'de gelir; bağlı parçaları ~0,3 sn gecikir. |
| Aynı anda | Tek olay. | Tek ana olay; ikincil hareketler ve döngüler sürer. |
| Kamera | Çok yavaş yakınlaşma (saniyede ~%0,4); kayma yok. | Zamanın ~%80'inde hareketli. Sakin planda itme ya da çekme saniyede %2–8 (8 sn'de ~1,5 kat) ya da saniyede ekranın %1,5–10'u kadar kayma. Kamera yolculuğu: ~1 ekran 3–3,5 sn'de, ~1,2 sn hızlanıp ~2 sn yavaşlayarak oturur. Kamera duruyorsa plan ≤5 sn ve figür ya da döngü karenin %3–9'unu oynatır. Sarsıntı yok; Allah'ı ima eden yönlere (göğe dönen kamera vb.) gidilmez. |
| Geçişler | 0,6–0,9 sn çapraz geçiş, cümle sınırında. | Düz kesme (ölçülen 14 geçişin 14'ü), cümle sınırında; süreklilik plan içi kamera yolculuğuyla. Çapraz geçiş yalnız zaman atlamasında. |
| Yerel canlılık | Bulut, seyrek yaprak ve kar; karenin ~%0,03'ü. Çeyrek saniyelerin %91'i durgun. | Çeyrek saniyede karenin medyan ~%8'i değişir, en sakin planda bile %1–3; durgun an ~%1. Döngüler farklı fazda, 1,5–4 sn: ot ve yaprak salınımı (1–3°), su, kuş, parçacık, nefes, göz kırpma; 3–5 derinlikte paralaks. |
| Ses efektleri | Çoğu olay sessiz. | Her ana olaya ve kamera yolculuğuna kısa, yumuşak efekt; seviyeler "Ses"teki gibi. |
| Mana bandı | Sakin, tek tonlu. | Aynı; bantta hareket düşük kontrastlı, hızlı ya da parlak değil. |
| Kelime manası penceresi | Mana girişinin 0,4 sn öncesi ile 0,8 sn sonrası arasında **yeni olay ya da kesme başlamaz**. | Aynı; döngüler ve başlamış kamera hareketi sürer. |
| Hiç olmayacaklar | Flaş, yanıp sönme, hızlı renk değişimi, ekranı kaplayan parçacık yağmuru, titreyen doku. | Aynı. |

Kararsız kaldığında seçilen vitesin sütununa dön; 1. viteste sakin olanı seç.

**Kelime manasıyla görsel aynı ana düşerse:** manası çıkan kelimeler çoğu zaman cümlenin anahtar kelimeleridir, görsel de onları anlatır. İkisini aynı anda başlatma. Sahneyi cümle başlarken kur; kelime okunduğunda görsel zaten yerinde olsun, o anda yalnız mana belirsin. Kelimeye denk gelmesi gereken bir vurgu varsa hareketsiz olsun: öğenin hafifçe aydınlanması yeter.

**Sayılan şeyler:** metin "A, B, C, D gibi…" diye sıralıyorsa kelime başına bir öğe çıkarma. Ya grup tek kompozisyon olarak baştan ekrandadır (1. vites) ya da en çok üç dört adımda, cümleciğin ritmiyle kademeli kurulur (2. vites); adımlar kelimelere değil cümleciğe göre atılır.

> Ölçüyü gösteren örnek (görsel fikri kopyalama): "…insanın vücudunda yaratılan havass, hissiyat, cihazat, aza gibi âlât ve edevatından anlaşılır ki…" Burada birkaç saniye içinde dört kelime manası art arda gelir. **Doğrusu:** cümlecik başlarken tek bir görsel yerleşir ve sayım boyunca hiçbir yeni öğe girmez; izleyici dinler ve manaları okur. **Yanlışı:** "havass" için göz ve kulak, "cihazat" için dişliler, "aza" için el ve kol… her kelimede yeni bir şey çıkarmak.

**Alt sınır:** bu bir slayt gösterisi de değildir. Her mana biriminde anlamlı bir görsel gelişme olur; sahne hiçbir an donmuş kare gibi görünmez (yavaş kamera kayması ya da hafif canlılık sürer).

**Her görsel bir bakışta okunmalı:** tek odak, sade kompozisyon, tanıdık nesneler. Çözmek için düşünmek gereken görsel manayı böler.

**Görsel fikir bulma sırası:** (1) pasajın kendi temsili ya da nesnesi varsa onu kullan; (2) yoksa manayı en yalın gösteren tanıdık bir sahne; (3) uygun görsel yoksa zorlama, önceki sahneyi sürdür. Her cümleye yeni görsel şart değildir. Metinde olmayan bir iddiayı görselle ekleme.

**Planı yaz, sonra denetle** (`plan.md`). Çizime plandan önce başlama.

| # | Zaman | Okunan | Mana (tek cümle) | Görsel (tek fikir) | Olaylar (an → ne) | O sırada çıkan manalar |
|---|---|---|---|---|---|---|

Planı seçilen vitesin sütununa karşı satır satır denetle. 2. viteste plana her sahnenin döngülerini ve kamera yolunu da yaz. Her olay için şunu sor: **"Bunu çıkarsam mana eksilir mi?"** Hayırsa çıkar.

## Neyi nasıl gösterirsin

### Mecaz: lafzı değil manayı göster (kullanıcı kuralı)

Mecazi bir manayı cismani öğelerle, mecazi bir fiili gerçek bir eylem gibi gösterme. Kullanıcının iki örneği ölçüdür:

- "Günün bir saatini seccadeye at" → saat simgesinin gerçekten seccadeye atıldığı gösterilmez. Söz, günün bir saatini namaza ayırmayı anlatır; lafzı çizmek hem manayı kaçırır hem ibadeti hafife alan bir şakaya dönüşür.
- "Dünyaya saplansa" → dünyaya hafifçe saplanmış bir insan çizilebilir. Lafzi görüntü burada kastedilen hali (dünyaya gömülmek) kendiliğinden ve vakarla anlatır.

Her mecazda şu üç soruyu sor:
1. Bu görüntü, kelimelerin sözlük anlamını değil **kastedilen manayı** anlatıyor mu?
2. İbadeti, mukaddes bir nesneyi ya da ciddi bir hakikati oyuncak ya da şaka gibi gösteriyor mu?
3. Lafzi görüntü, kastedilen halin doğal ve zarif bir resmi mi (batmak, yük taşımak, yolda kalmak, kalbin aydınlanması gibi)?

1 ve 3 "evet", 2 "hayır" ise çiz, ama hafifçe ve abartısız. Değilse lafzı bırak, kastedilen manayı göster.

### Allah ile ilgili hiçbir şey görselleştirilmez (kullanıcı kuralı)

Kullanıcının verdiği örnekler ve aynı ilkenin kapsadığı diğerleri:

- "Allah" dendiğinde parlaklık, ışıltı, hale çizilmez.
- "Allah'ın rahmeti" gibi ifadelerde yukarıdan ışık inmez, yansımaz.
- Allah'ı gökle ilişkilendiren hiçbir şey olmaz: göğe dönen kamera, bulutların arasından süzülen ışık, yukarıyı gösteren ok ya da el.
- Allah'ın bir ismi okunurken süslü dairesel bir simge, madalyon, hat levhası ya da başka bir öğe çıkmaz.
- El, göz, taht, ışık küresi, kişileştirme, simge: hiçbiri.

Kullanıcı hepsini sayamayacağını, bu örneklerden ilkenin anlaşılmasını istediğini söylüyor. İlke şudur: Allah, isimleri, sıfatları ve fiilleri (rahmet, kudret, irade…) okunurken ekrana **O'nun için** hiçbir şey gelmez ve ekranda O'nu ima eden bir yön, ışık ya da biçim olmaz. O sırada görsel, sözü edilen mahlukta, nimette ya da insanda kalır; ya da sakince durur.

Çizilebilenler: *marifetullah, muhabbetullah, iman-ı billah* gibi kavramlar bir görsel öğeyle temsil edilebilir (kullanıcı kuralı). Görsel bu durumda **insanın** halini gösterir (ör. kalpte yanan bir ışık); Allah'ı değil.

Aynı edebin uzantısı:
- Peygamberler, melekler, sahabe ve gayb âlemine ait varlıklar figür olarak çizilmez; şeytan da figürleştirilmez.
- **İslam'ı temsil etmeyen mistik öğe yok** (kullanıcı kuralı; örneği: Alaaddin'in sihirli lambası). Aynı sınıftan: cin ve peri, sihir değneği, kristal küre, burç ve fal simgeleri, "üçüncü göz", çakra, yin-yang, başka dinlerin simgeleri, başın çevresinde hale, büyü parıltısı.
- Kur'an, seccade, tesbih, cami gibi mukaddes nesneler saygıyla durur: yerde değil, bir şakanın malzemesi değil.

### Âhiret tasvirleri: önce araştır (kullanıcı kuralı; "çok çok önemli")

Haşir, mahşer meydanı, mizan, sırat, cennet, cehennem, kabir ve berzah gibi konular, Kur'an'da, sahih hadislerde, Ehl-i Sünnet kaynaklarında ve Risale-i Nur'da **nasıl anlatılıyorsa öyle** gösterilir.

- Böyle bir sahne çizmeden önce araştır: ilgili âyetler ve mealleri, sahih hadisler, Risale-i Nur'un o konudaki tasvirleri. Web araması varsa kullan; Risale metinleri rnk.tr'dedir.
- Çizeceğin her unsur için dayanağını `plan.md`'ye yaz (hangi âyet, hadis ya da Risale pasajı).
- Kaynakta olmayan ayrıntı uydurma. Kaynağın söylemediği yerde genel, uzak ve sade kal.
- Batı ikonografisinden uzak dur: bulut üstünde cennet, inci kapılar, boynuzlu ve çatallı şeytan, kanatlı insan suretinde melek.
- Cennet sahnesinde cennet ehli, huri ya da melek figürü çizme; mekânı ve nimeti göster. Listede `risale-cennet-gorsel` skill'i varsa kaynak dosyasına ve görsel sözlüğüne dayan. Örnek bir incelik: "altından ırmaklar akan kasırlar"da su binanın temelinden çıkmaz; kasır yüksektedir, ırmaklar aşağısındaki bahçede akar.

### İnsan figürü (kullanıcı kuralı)

- İnsan çizilecekse **erkektir** (kalabalık gerekiyorsa o da).
- **Sade ve ayrıntısızdır**, ama genel hatlarıyla normal bir insana benzer.
- **Hatasızdır:** insan çizimlerinde bozukluk çıkabildiği için buna özellikle dikkat edilir.

Bunu tutturmanın yolu: doğru oranlar, iki kol, iki bacak, yerinde eklemler; yüz en fazla birkaç yalın çizgi; eller parmaksız sade biçimler olabilir (ayrıntı azaldıkça hata ihtimali de azalır). Figürü eklem noktalarından dönen parçalar olarak kur; her pozda ve hareketin uç karelerinde tek tek bak: eklenmemiş ya da fazladan uzuv, ters bükülen eklem, kareden kareye değişen oran, kayan yüz olmayacak. Figür bütün video boyunca aynı kişidir: aynı oran, aynı kıyafet, aynı renk.

## Görsel kalite

Kullanıcının beklentisi kendi sözleriyle: "Videoyu her yönden öyle kaliteli ve güzel üret ki: herhangi bir yönden videonun kalitesinin veya güzelliğinin bir tık bile arttırılması imkansız olsun. Yani evrendeki imkan dairesinin yani mümkün olanlarla imkansızın tam ortasından olabilecek en az miktarda mümkün olanlar tarafında olsun bir tık ötesi imkansız olsun. Malum ki kalitesinin ve güzelliğinin artabileceği bir çok yön ve kriter var. Öyle bir kaliteli ve güzel video yap ki çığır açsın… ama gerçekten çığır açacak derecede bir güzellikte olsun. Kalitede dünya çapında asla yetişilemeyecek derecede üret, tüm yönlerden videoyu."

Bunu şöyle uygula: kalitenin ve güzelliğin her yönünü (kompozisyon, renk, ışık, biçim, doku, hareketin akıcılığı, yazı, eşzaman, ses) tek tek gözden geçir; herhangi birinde bir tık bile iyileştirme mümkünse yap, hiçbirinde artıracak bir şey bulamayınca bitir. Seçilen stil usta bir illüstratörün elinden çıkmış gibi olmalı; "idare eder" bir kare ya da kod çıktısı gibi görünen bir kare kabul edilmez. Bir tık iyileştirme, daha fazla hareket ya da süs eklemek demek değildir: seçilen vitesin ölçüsü aynen geçerlidir.

- **Ton:** vakur, sakin, zarif. Kurzgesagt'tan anlatım modelini ve özeni al; mizahını, sevimli maskotlarını, şakacı ayrıntılarını değil.
- **Tek dünya:** bütün sahneler aynı stil kurallarını, aynı paleti, aynı ışık yönünü, aynı kenar ve doku dilini paylaşır.
- **Biçim dili:** daire ve dikdörtgenden kurulmuş şemalar değil; özenle çizilmiş eğriler, iki üç tonlu gölgeleme, ışık alan kenarlar, ön-orta-arka plan derinliği, stilin dokusu.
- **Dikey kompozisyon:** tek odak karenin üst-orta bölümünde, mana bandı onun altında. Odak ve bütün yazılar YouTube arayüzünün kapatmadığı alanda durur: yaklaşık olarak üstten 290 px, alttan 670 px, soldan 50 px, sağdan 190 px içeride kalan bölge. Alt bölüm boş bırakılmaz; sahnenin önemsiz devamıdır (zemin, ön plan).
- **Hareketin kalitesi:** doğrusal değil yumuşak ivmelenme; hafif hazırlanma ve yerine oturma; girişler ve çıkışlar asla "pat" diye değil.
- **Teknik temizlik:** tırtıklı kenar, renk bantlanması, kareden kareye titreyen doku, bulanık yazı yok. Doku her karede yeniden rastgele üretilmez.
- **İlk kare** dolu ve tasarlanmış olsun (siyah ya da boş açılış yok); **son kare** 1–1,5 sn dursun.

**Önce anahtar kareler.** Animasyona geçmeden en yoğun 3–5 anın karesini tam boyutta çiz ve bak; birini katalogdaki örnek görselin yanına koy. Kendine sor: *Aynı elden çıkmış gibi mi? Bir tasarım stüdyosunun işine mi benziyor, yoksa programcı çizimine mi? İşçilik ve özen bakımından Kurzgesagt'ın en iyi karesinin yanına konsa geride kalır mı? Odak tek mi? Mana bandı sakin mi?* Cevaplar iyi değilse hareket eklemek kurtarmaz; önce kareyi düzelt.

## Kapanış: kitaplar sahnesi

Anlatım bitince video, huzurlu bir okuma köşesine geçer ve künye bu görüntünün üstünde belirir. Bu sahne videonun geri kalanından farklı olarak **fotoğraf gerçekliğindedir**: kullanıcı onu **Shutterstock'un yapay zekâ görsel üreticisiyle** ürettirir ve kamera çekiminden ayırt edilememesini ister ("kesinlikle ve kesinlikle").

**Sahnede olacaklar** (kullanıcı kuralı):

- **Birkaç Risale-i Nur cildi**, güzel bir yerde, güzel bir düzenle; gerçek hayattakilere benzer. Renk `#D68661`: çok açık, zarif, biraz soluk bir kırmızı; açık kahve deri tonuna çalar. Kalınlıkları farklıdır. Kapak süslemesi ve yazı düzeni RNK Neşriyat ciltlerini andırır (ince altın yaldız çerçeve, ortada madalyon içinde kitap adı, sırtta altın bantlar) ama **birebir aynısı değildir**; yayınevi logosu yoktur.
- Ciltlerden **biri açıktır** ve sanki biz okuyormuşuz gibi bize dönüktür.
- **Kur'an-ı Kerim:** kapak `#144173`, çok hoş ve zarif bir okyanus mavisi. Üzerinde beyaz, çok güzel bir yazıyla Kur'an yazar (kullanıcı başka türlü istemedikçe Arapça hatla: القرآن الكريم) ve beyaz ince işlemeler bulunur. Sahnenin **en güzel yerinde, en güzel şekilde** durur: en yüksekte, üstünde hiçbir şey yok, yerde değil. **Rahle, stand ya da herhangi bir aparat üzerinde değildir**; doğal ama düzgün durur.
- **Mekân:** tam bir okuma ortamı, çok huzurlu ve hoş bir yer. Kullanıcının örneği: cam kenarı, gün batımı, camdan şehir, göl ya da doğa manzarası.
- İnsan, el, yüz yok.

**Her videoda farklı** (kullanıcı kuralı): mekân da ciltlerin ve Kur'an'ın dizilişi de önceki videolarla aynı olmaz. Dört şeyi değiştirerek seç:

- *Yer:* pencere önü ahşap masa · geniş pencere pervazı · kitaplık köşesi · bahçeye açılan kapı önünde sehpa · teras masası · dağ evi penceresi
- *Manzara:* göl · orman · dağlar · deniz kıyısı · şehir silueti · vadi · gül bahçesi · karlı kır · yağmurlu cam
- *Işık:* gün batımı · sabahın ilk ışığı · yumuşak bulutlu gün · alacakaranlıkta sıcak masa lambası (sıradan bir lamba; "sihirli lamba" biçiminde değil)
- *Diziliş:* düzgün bir yığın ve yanında açık cilt · dik duran sırtlar ve önde açık cilt · iki küçük yığın · raf ve altında açık cilt

Önceki videolarda ne kullanıldığını biliyorsan (geçmiş sohbet araması varsa "Son sahne:" kayıtlarını ara) onlardan uzak dur. Bilmiyorsan hep ilk akla geleni seçme; seçimi sayfa numarasından türet: sayfa numarasının liste uzunluğuna bölümünden kalan, o listedeki sırayı verir (birbiriyle çelişen bir birleşim çıkarsa bir sonrakine kay). Böylece her pasaj kendiliğinden başka bir sahneye düşer. Bunun için eski video dosyalarını açma.

**Yazılar kusursuz olmalı.** Yapay zekâ görsellerinde yazı çoğu zaman bozuk çıkar. Okunabilen ama yanlış ya da anlamsız yazı kabul edilmez; özellikle Arapça.
- Kur'an kapağındaki yazıyı harf harf kontrol et. Bozuksa ya yeniden ürettir ya da yazısız kapak ürettirip doğru yazıyı (beyaz, zarif bir Arap yazı tipiyle) kapağın perspektifine ve ışığına oturtarak sen ekle. Arapça yazıyı harfleri doğru birleştiren bir araçla üret (ör. tarayıcıda çizip görüntüsünü al); harfler ayrık ya da soldan sağa dizilmiş çıkıyorsa yanlıştır.
- Risale kapak ve sırtlarındaki kitap adları doğru yazılmış gerçek adlar olsun (Sözler, Mektubat, Lem'alar, Şuâlar, Mesnevi-i Nuriye…); pasajın geçtiği kitap aralarında bulunsun. Okunamayacak kadar küçük ya da bulanık sırt yazısı sorun değildir.
- Açık cildin sayfalarındaki yazı ya okunamayacak ölçüde küçük ve yumuşak kalır ya da pasajın gerçek sayfa metniyle kusursuz yerleştirilir.

**Akış:**

1. Sahneyi seç, prompt'u İngilizce ve fotoğraf diliyle yaz (aşağıdaki iskelet).
2. Tarayıcı aracın ve kullanıcının Shutterstock oturumu varsa: Shutterstock'un AI görsel üreticisinde (sitede "AI Image Generator") dikey oranla ürettir, adayları aşağıdaki ölçütlere göre ele, gerekirse prompt'u düzeltip birkaç tur daha dene. Filigranlı önizleme nihai videoda kullanılmaz.
3. **Lisanslama ve indirme kullanıcının planından harcar; bu adımı kendiliğinden yapma.** En iyi adayı (varsa yedeğiyle) kullanıcıya göster ve işaretlenebilir soruyla onay al; isterse kendisi lisanslayıp dosyayı sohbete ekler.
4. Tarayıcı yoksa: prompt'u kopyalanır halde kullanıcıya ver, Shutterstock'ta üretip görseli sohbete eklemesini iste.
5. Beklerken videonun geri kalanını üret. Her şey hazır olup yalnız kapanış görseli eksik kalırsa bildirimle hatırlat ve bekle; kapanışsız ya da geçici görselli video teslim etme.
6. Shutterstock ile olmuyorsa başka bir üreticiye ya da kodla çizime kendiliğinden geçme; seçenekleri kullanıcıya sor.

```
Vertical 9:16 photograph, shot on a full-frame camera with a 35mm lens, natural light. A real photo, not an illustration or a 3D render.
Scene: a quiet, peaceful reading nook, [YER], looking out on [MANZARA] at [IŞIK].
Books: a few hardcover volumes of one matching set, of different thicknesses, [DİZİLİŞ]. Bound in very light, soft, slightly pale terracotta-red leather with a hint of light tan (hex #D68661); a fine gold-foil ornamental border and a small central medallion on each cover, gold bands on the spines, gold-foil titles: [KİTAP ADLARI]. One volume of the set lies open in the foreground, facing the viewer as if we were reading it; cream pages, the print too small and soft to read.
The Quran: one closed book with an elegant deep ocean-blue cover (hex #144173), fine white ornamental tooling and white Arabic calligraphy reading "القرآن الكريم" on the cover. It rests [EN GÜZEL YER: on top of the neat stack / on the highest shelf], flat, neat and respectful. No stand, no lectern, no holder.
Mood: calm, warm, serene; natural shadows; true-to-life colour.
Quality: ultra-realistic, high resolution, sharp focus on the books, natural depth of field, visible leather grain and paper texture, no CGI look.
Must not include: people, hands, book stands or lecterns, clutter, any other text, logos, watermark.
```

**Gelen görseli denetle ve hazırla:**
- Gerçek fotoğraf gibi mi? Plastik parlaklık, erimiş kenar, mantıksız gölge, havada duran nesne varsa reddet.
- Renkler: cilt ve Kur'an kapaklarının orta tonunu örnekle. Işık rengi değiştirir, ama ana ton hedefe yakın olmalı; uzaksa yalnız o kapakları seçerek tona yaklaştır.
- Kur'an en güzel yerde mi, üstünde bir şey var mı, aparat var mı? Açık cilt bize dönük mü? İnsan ya da el var mı?
- Çözünürlük en az 1080×1920 (yakınlaşma payı için daha büyüğü iyi). 9:16'ya kırp; künyenin duracağı bölüm sakin olsun.
- Fotoğrafı canlandırmak için yalnız çok yavaş bir yakınlaşma (%3–5) ve ince film greni kullan. Sahte ışık huzmesi, parıltı, lens parlaması ekleme.

**Künye:** kapanış görüntüsü yerleştikten sonra satırlar sırayla, yumuşakça belirir (kelime manalarıyla aynı yazı ailesi, aynı gölge; ilk satır en büyük). Metin kullanıcının verdiğiyle birebir aynıdır. Kapanış, anlatım bittikten sonra 4–6 sn sürer.

## Ses

- **Müzik yok** (kullanıcı kuralı). Ezgi, akor, ritim ya da müzik gibi algılanacak sürekli tonal zemin de yok.
- **Okuyanın sesi baskın** (kullanıcı kuralı). Kaydı kesme, hızını değiştirme, karakterini bozacak işlem yapma; en fazla 70 Hz altını süz.
- Denenmiş seviyeler: ses kaydı −16 LUFS; efekt yatağı ondan en az **18 LU daha kısık** ve konuşma sırasında 4–5 dB daha bastırılmış; son miks −14 LUFS, tepe en çok −1 dBTP; 48 kHz stereo.
- **Efektler hoş olmalı** (kullanıcı kuralı: kaba ya da kulağı rahatsız eden ses yok). Yumuşak ve doğal dokular seç: hava, hafif rüzgâr, su, kâğıt, kumaş, ahşap, yumuşak geçiş sesleri. Kaçın: ani başlayan sesler, tiz çınlama, metalik çarpma, çizgi film sesleri, bip, derin gümbürtü, sihir parıltısı.
- Efekt sayısı olay sayısını geçmez; çoğu olay sessiz kalabilir. Efektler kodla üretilebilir: her birine yumuşak giriş ve çıkış ver, 8–10 kHz üstünü kıs.
- Bitince `ffmpeg -af ebur128` ile ölç ve seviyeleri doğrula.

## Üretim ve render

- Biçim: **1080×1920, 30 fps**, H.264 (`yuv420p`, CRF 16–18), AAC 48 kHz; `-movflags +faststart`. Süre = ses kaydı + kapanış. Shorts sınırı 3 dakikadır; aşacaksa kullanıcıya söyle.
- **Tek zaman kaynağı:** bütün olaylar, manalar ve sahne sınırları saniye cinsinden tek bir dosyada dursun; kare numarası her yerde `round(t × 30)` ile hesaplansın. Eşzaman kaymalarının çoğu iki ayrı zaman tablosundan çıkar.
- **Pahalı dokuyu bir kez üret.** Stilin dokusu (boya, kâğıt, fırça izi) her karede baştan hesaplanmaz: öğeleri stil dokusuyla bir kez saydam katmanlar olarak çiz, sonra katmanları hareket ettir.
- **2. viteste katmanları parçalı çiz:** taç öbekleri, dallar, ot kümeleri, bulutlar ve figürün eklem parçaları ayrı saydam katmanlar olsun, her biri kendi pivotu etrafında dönsün; tek parça çizim sonradan canlandırılamaz. Kamera planda 1,5 kata kadar yaklaşabildiği için katmanları o oranda büyük çiz.
- Tam render'dan önce: olay anlarındaki ve kelime manası girişlerindeki kareleri tam boyutta üret ve bak; sonra düşük çözünürlükte bir hareket önizlemesi al ve hareketi Düstur'la ölç (render'dan sonra düzeltmek pahalıdır). **Tam render bir kez** yapılır.
- Çalışma dosyalarını (kelime zamanları, çizelge, plan, sahne kodları) sakla; kullanıcı düzeltme isterse yalnız ilgili sahne yeniden üretilir.

## Son kontrol

Bitmiş videodan kare çıkararak (`ffmpeg -ss T -i video -frames:v 1`) tek tek doğrula:

1. **Eşzaman:** en az beş kelime manası için giriş anındaki kare ile 0,3 sn öncesinin karesi. Giriş anında mana okunur, öncesinde yoktur. İlk, ortadaki ve son olay için de bak.
2. **Kelime manaları:** her biri parantezli metinle harfi harfine aynı; hiçbir karede iki mana birlikte yok; kutu ve çizgi yok; Allah lafzı ve isimleri yukarıda; hepsi okunaklı.
3. **Dinamiklik (vitese göre):** 0,5 sn aralıklı kontak sayfası çıkar, olay başlangıçlarını zaman dosyasından say ve aşağıdaki betikle anlatım bölümünü ölç (kapanış hariç; gerekirse `pip install --break-system-packages opencv-python-headless`). Hedefler:
   - 1. vites: kamera hareketli %0–10; yakınlaşma ~0,4 %/sn; yerel alan medyanı %0,1'in altında; dakikada 8–10 olay. (Sözler 711: %0, 0,38, %0,03, durgun %91.)
   - 2. vites: kamera hareketli en az %70; yerel alan medyanı %4–10; durgun en çok %5; dakikada 25–30 olay; iki bağımsız ana olay birlikte başlamaz. (Kurzgesagt resimli sahneler: %77, yerel %8, durgun %1.)
   - Her iki viteste: mana girişinin penceresinde yeni olay yok; kelime manası olan karelerde mana rahat okunuyor.

   ```python
   # dinamiklik_olc.py VIDEO [bitiş_sn] — 4 fps; kamera: öznitelik takibi, yerel: kamera düzeltilmiş fark
   import sys, subprocess as sp, numpy as np, cv2
   src = sys.argv[1]; T1 = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
   w, h = map(int, sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.split(',')[:2])
   W, H = (360, 640) if h > w else (640, 360); F = 4
   fr = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={F},scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, H, W)
   R = []
   for i in range(1, min(len(fr), int(T1 * F))):
       a, b = fr[i - 1], fr[i]; M = None; p = cv2.goodFeaturesToTrack(a, 600, 0.01, 6)
       if p is not None and len(p) >= 12:
           q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=4); ok = st.ravel() == 1
           if ok.sum() >= 12: M, _ = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
       if M is None: M = np.float64([[1, 0, 0], [0, 1, 0]])
       c = np.array([W / 2, H / 2]); d = M[:, :2] @ c + M[:, 2] - c
       g = lambda x: cv2.GaussianBlur(x, (5, 5), 0)
       df = cv2.absdiff(g(cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REPLICATE)), g(b))[14:-14, 14:-14]
       R.append((abs(np.hypot(M[0, 0], M[1, 0]) - 1) * 100 * F, np.hypot(*d) / W * 100 * F, (df > 14).mean() * 100))
   z, k, l = np.array(R).T; n = l <= 60; z, k, l = z[n], k[n], l[n]; m = (z > 1) | (k > 1)   # l > 60: kesme
   print(f'kamera hareketli %{m.mean()*100:.0f} | yakınlaşma {np.median(z):.2f} %/sn | kayma {np.median(k):.2f} %gen/sn | yerel alan medyan %{np.median(l):.2f} | durgun %{((~m) & (l < 0.5)).mean()*100:.0f} | kesme ~{(~n).sum()}')
   ```
4. **Edep ve doğruluk:** Allah ile ilgili hiçbir görsel yok; mistik öğe yok; mecazlar manasıyla gösterilmiş; âhiret tasvirlerinin dayanağı yazılı.
5. **İnsan figürü:** figürün geçtiği her sahneden birkaç kare; uzuvlar, eklemler, oranlar, yüz.
6. **Kapanış:** kapak renkleri; Kur'an'ın yeri; aparat, insan, el, filigran yok; bütün yazılar doğru; künye birebir.
7. **Ses:** okuyan baştan sona net ve baskın; ölçülen seviyeler hedefte; müzik yok.
8. **Teknik:** 1080×1920, 30 fps; süre = ses + kapanış; ilk kare dolu; titreme, bantlanma, kopuk kare yok; odak ve yazılar arayüzün kapatmadığı alanda.
9. **Düstur:** baştaki Düstur'a dön ve bitmiş videoyu onunla ölç; "Görsel kalite"deki yön yön gözden geçirmeyi son bir kez yap. İşçilik ve özen bakımından Kurzgesagt'ın gerisinde kalan ya da bir tık daha iyileştirilebilecek bir yön varsa bu madde tutmamıştır.

Bir madde tutmuyorsa teslim etme; düzelt.

## Teslim

- **Tek mp4** gönder (dosya gönderme aracıyla). Ad örneği: `Mesnevi-i_Nuriye_215_9x16.mp4`.
- **Katalogda daireyi işaretle** (kullanıcı kuralı: stil bir kez kullanıldı, bir daire işaretlenir):
  - Stilin kartında kullanım daireleri varsa bir daireyi daha işaretle.
  - Katalogda henüz daire düzeni yoksa kur: `KATALOG` verisinde o stilin nesnesine `"kullanim":1` ekle (ör. `"kod":"S-042","no":42,` → `"kod":"S-042","no":42,"kullanim":1,`); sayfanın sonundaki betikte kart şablonunun kod satırına ve ayrıntı görünümüne, bu sayı kadar dolu daire (●) basan küçük bir ek yap. Sonraki videolarda yalnız sayıyı artır.
  - Yalnız değişen metni gönderen düzenleme aracını kullan (`edit_version`); sayfayı baştan yayımlama, başka hiçbir şeye dokunma.
  - İşaretleme başarısız olursa videoyu bekletme; notta söyle.
- **Kısa not** (kullanıcı telefondan okur; en çok 5–6 satır): süre · vites · stil (numara ve ad) · `Son sahne: yer · manzara · ışık · diziliş` (sonraki videolarda tekrar etmemek için kayıt) · daire işaretlendi mi · kendi verdiğin kararlar ya da kullanıcının bilmesi gereken bir belirsizlik varsa birer satır. Adımları anlatma.
- Bildirim aracı varsa video hazır olduğunda bildirim gönder.