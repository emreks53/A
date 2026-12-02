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
| `muzik/bestele.py` | Filmin özgün müziği, kod olarak: nota, sentez, miks ve master tek dosyada (numpy / scipy / soundfile; örnek ses yok). `python3 muzik/bestele.py` → `muzik/muzik.wav` (72,5 sn, −16 LUFS). |
| `araclar/sstk.py` | Shutterstock arama / önizleme indirme yardımcısı (yalnızca okuma). |
| `araclar/koleksiyon.py` | Kurgudaki bütün klipleri Shutterstock hesabında tek koleksiyonda toplar ve hepsinin abonelik planında olduğunu denetler. Lisanslamaz; lisanslamayı hesap sahibi yapar. |
| `araclar/cekim_tablosu.py` | Her çekimden üç kareyle numaralı kontrol tabloları üretir (kurguyu izlemeden gözden geçirmek için). |
| `varliklar/` | Logo katmanları ve yazı tipi: Kenz Serif (Sedan Regular'ın türevi; "a" ve "e" daha büyük iç boşlukla yeniden çizildi, SIL OFL). Çizim betikleri `varliklar/font/kaynak/` içinde. |

## Çalıştırma

```bash
pip install numpy opencv-python-headless pillow        # ffmpeg de kurulu olmalı
export KENZ_CALISMA=/yol/calisma                       # içinde footage/previews/<id>.mp4 (veya footage/lisansli/<id>.mp4)

python3 plan_olustur.py claude > plan.json
python3 kurgu.py plan.json kurgu.json                  # özet + uyarılar
python3 muzik/bestele.py                               # müziği üretir (birkaç dakika)
python3 render.py kurgu.json film.mp4 --boyut 1920x1080
python3 render.py kurgu.json kare.png --kare 12.5      # tek kare önizleme
python3 araclar/cekim_tablosu.py kurgu.json tablo        # tablo_1.jpg, tablo_2.jpg ...
```

`footage/lisansli/` klasöründe aynı kimlikle lisanslı (filigransız) dosya varsa önizleme yerine o kullanılır.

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
