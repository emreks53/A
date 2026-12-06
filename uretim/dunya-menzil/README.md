# Dünya Menzil — "İman ve Küfür Muvazeneleri" (sf. 155) videosu

`dunya-menzil.mp4`: 1080×1920 (9:16), 30 fps, 99,4 sn, H.264 + AAC. Seslendirme A. Köseoğlu (RNK Neşriyat);
arka planda müzik yok, ses efektleri yumuşak, konuşmanın ~20 dB altında ve konuşma sırasında ayrıca kısılır.

- Stil: Atölye Stil Kataloğu **S-001 Suluboya**, Kurzgesagt anlatım modeliyle (her cümlenin manası, okunduğu
  anda canlanan görsel benzetmelerle). Kodla çizilir: `engine/` (suluboya WebGL katmanı, figür, mana
  altyazıları), `engine/props-*.js` (ortak öğeler), `scenes/s01–s20.js` (sahneler), `docs/STORYBOARD.md`.
- Eski kelimelerin bugünkü karşılıkları (`data/plan.js` → `E.GLOSSES`) kelimenin ilk sesi okunduğu anda çıkar;
  zamanlar sesin metne zorla hizalanmasından gelir (`tools/align.py`, `data/words.json`, ±0,04 sn).
- Kapanış: kullanıcının gönderdiği Shutterstock yapay zekâ fotoğrafı (kır manzarasında iki elde İman ve Küfür
  Muvazeneleri ile Kur'an-ı Kerim), hiçbir değişiklik yapılmadan (yalnızca ölçeklenip hafifçe yaklaştırılarak) 5 sn ekranda;
  ilk 0,5 sn son sahnenin döndüğü kâğıttan açılır; üstünde kaynak yazısı (Risale-i Nur / İman ve Küfür Muvazeneleri / sf. 155). `tools/assemble_final.sh` ekler (`ending/photo/kir-manzarasi_kaynak.png`).

## Yeniden üretmek

```bash
cd uretim/dunya-menzil
python3 tools/make_words.py                      # data/words.json -> data/words.js
node tools/render.cjs video --frames 0:2831 --out /tmp/anim.mp4     # suluboya kısmı (0–94,37 sn)
node tools/render.cjs sfx --out /tmp/cues.json && python3 tools/sfx.py /tmp/cues.json data/ses.mp3 /tmp/mix.wav --total 99.367
tools/assemble_final.sh /tmp/anim.mp4 /tmp/mix.wav dunya-menzil.mp4   # + kapanış fotoğrafı (değiştirilmeden, 5 sn)
node tools/render.cjs shot s05 --n 12 --out /tmp/onizleme   # tek sahne önizlemesi
```
