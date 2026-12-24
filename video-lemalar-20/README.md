# Lem'alar · Üçüncü Lem'a · sf.20 — Shorts videosu (çalışma dosyaları)

2. vites · stil S-135 Atmosferik Katmanlar. Uygulamanın parçası değildir; videoyu yeniden üretmek için yedek.
Ses kaydı ve videolar burada tutulmaz: ses Drive'da "040 - Lem'alar - 3.Lem'a.mp3" (112,5 sn).

- `plan.md` mana planı · `manalar.json` kelime manası zamanları · `kelimeler.json` kelime zamanları
- `eng/` kare üretici (sahneler `eng/scenes/`, zaman tek kaynağı `eng/timeline.js` + `manalar.json`)
- `kapak/` kapanış görselindeki kapak yazıları bozuk çıkarsa kullanılacak doğru yazılar (saydam PNG)

## Baştan kurmak
Betikler dosyaları `/home/user/W` altında bekler.

1. Bu klasörün içeriğini `/home/user/W` altına kopyala; ses kaydını `/home/user/W/ses.mp3` olarak indir.
2. `cd /home/user/W/eng && npm i` · `pip install --break-system-packages numpy scipy soundfile opencv-python-headless`
3. `tools/mix.sh` (ses, ~30 sn) · `tools/parca.sh` (anlatım parçaları, 4 koşut, ~7 dk; tek sahne: `tools/parca.sh S09`)
4. Kapanış görseli Drive'da: "kapanis_040_Lemalar_sakin-koy.png" → `/home/user/W/kapanis_kaynak/asil.png`. `python3 -I sr.py asil.png sr2x.png` (yerel büyütme;
   `model/x2.pth` = huggingface.co/ai-forever/Real-ESRGAN RealESRGAN_x2.pth) ve `python3 hazirla.py` → `/home/user/W/kapanis.png`
   (harf onarımı, kapak renkleri, gök; iki sürüm var. İlk teslim görseldeki özgün sülüs hattı taşır, hat doğrudur: `HAT=asil python3 hazirla.py`.
   İkinci teslimde madalyona daha okunaklı Amiri yazısı kondu: `kapak/kuran_son.png`, `kapak/hat_son.js` ile üretilir). Künyenin yeri: `kapanis_cfg.json`.
5. `tools/final.sh` → `/home/user/W/Lemalar_20_9x16.mp4` (kapanış görseli yoksa bilerek çalışmaz)
6. Denetim: `tools/kontrol.sh VIDEO` (biçim, lint, ses, dinamiklik, 40 mananın eşzamanı, beklenmeyen kesme, tek karelik çakma) · `node tools/bant.js` (okunaklılık)
   · `NODE_PATH=node_modules node tools/kesit.js OUT.png 640 3 "t:x:y:w:h" …` (kare kesitleri)
