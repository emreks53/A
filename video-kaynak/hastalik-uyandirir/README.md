# Hastalık uyandırır — video kaynağı

Lem'alar · Yirmi Beşinci Lem'a · Üçüncü Deva · 240. sayfa ("Ey tahammülsüz hasta! İnsan bu dünyaya keyif sürmek…").
Dikey (1080×1920, 30 fps, 122 sn) video. Okunan cümlenin manası o anda ekranda canlanır (Kurzgesagt modeli);
üslup Atölye Stil Kataloğu **S-042 Akrilik**. Bütün kareler kodla çizilir; sondaki kaynak sahnesi (gün batımında
göl kıyısında bir okuma köşesi: Risale-i Nur kitapları, 240. sayfada açık Lem'alar ve Kur'an-ı Kerim) Blender
Cycles ile fotoğraf gerçekçiliğinde işlendi (`books/build_nook.py`) ve derinlik haritasıyla gerçek bir kamera
kayması gibi canlandırıldı.

Uygulamadaki kopya: `public/videolar/hastalik-uyandirir.mp4` (720×1280).
Tam çözünürlüklü kopya: `hastalik-uyandirir_1080x1920.mp4` (1080×1920, GitHub'ın 100 MB sınırına sığsın diye crf 22).

**Bağlayıcı kurallar:** `VIDEO-KURALLARI.md` (mecazı maddileştirmemek, Allah ile ilgili hiçbir şeyi görselleştirmemek,
kelime anlamlarının birbirinin yerine geçmesi, son sahne ve ses kuralları). `STYLE.md`'nin üstündedir.

## Yapı

| Yol | İçerik |
|---|---|
| `engine/` | Çekirdek: akrilik fırça darbeleri ve ton katmanları (`paint.js`), ortak nesneler (`props.js`), insan figürü iskeleti (`man.js`), kelime anlamı alt yazıları (`gloss.js`) |
| `scenes/` | 27 sahne (`s01.js`…`s27.js`), zaman çizelgesi ve geçişler (`index.js`), yardımcı modüller (`_*.js`) |
| `timing.json` | Ses kaydındaki her kelimenin başlangıcı (wav2vec2 Türkçe CTC zorunlu hizalama, ±0,03 sn) ve anlamlar |
| `VIDEO-KURALLARI.md`, `STORYBOARD.md`, `STYLE.md` | Kurallar, sahne senaryosu (kelime zamanlarıyla) ve üslup |
| `audio/` | Anlatım, yordamsal ses efektleri ve miks (`sfx.py`: efektler konuşmanın ~17 LU altında, konuşma varken ayrıca kısılır; toplam −14 LUFS; müzik yok) |
| `align/` | Hizalama betikleri |
| `books/` | Son sahne: Blender sahnesi (`build_nook.py`, `make_nook_textures.py`), işlenmiş katmanlar (yakın nesneler olmadan temiz arka plan, kitap yığını, çay takımı, açık kitap, tül perde, dış manzara, maskeler; her biri kendi derinlik haritasıyla), `prep_layers.py` ve Poly Haven künyesi (`CREDITS.txt`) |

## Yeniden işleme

```bash
npm install                      # @napi-rs/canvas
pip install numpy scipy soundfile pillow
(cd books && python3 prep_layers.py nook)   # son sahne katmanları → books/nook_*.rgba, nook_*_depth.f32, nook_layers.json
node render.js scene s05 8       # bir sahnenin temas sayfası → render/scene_s05.png
node render.js still 61.3 kare.png
./make_final.sh                  # bütün kareler + ses → render/hastalik-uyandirir_1080x1920.mp4 ve render/app.mp4
```

`node render.js video` kareleri 6 saniyelik parçalar hâlinde `render/seg/` altına işler; bir sahneyi değiştirince
yalnız ilgili parçaları silip yeniden çalıştırmak yeter.

Kelime anlamları (`timing.json` → `glosses`) eski kelimenin ilk harfi okunduğu karede çıkar; kutu yok, kelimenin
kendisi yazılmaz. Ard arda gelen anlamlar üst üste dizilmez: yenisi çıkarken önceki kaybolur.

Son sahne (`scenes/s27.js`): her katman kendi derinlik haritasıyla ters eşlenir (kamera 4 cm ileri, 5 mm yukarı) ve
arkadan öne üst üste konur: temiz arka plan → tül perde → kitap yığını → çay → açık kitap; böylece yakın nesnelerin
çevresinde esneme/yırtılma olmaz. Camın ardındaki göl sonsuz uzaklıkta kalır; dalgalar kıyıya doğru ilerler (derin su
dağılımı), güneş pırıltısı düzensiz bir gürültüyle kıpırdar. Perde kendi uzaklığında rüzgârla salınır. Her kareye özgü
film greni, gölgelerde hafif serin dolgu ve objektif köşe düşmesi eklenir. Dua sahnesinden (s26) koyuya inip açılarak
geçilir (iki sahne üst üste binmez).

Sahne geçişlerindeki boya fırçası maskesi (`render.js` → `paintMask`) kare kare yalnız büyür (geri sıçrama yok).
