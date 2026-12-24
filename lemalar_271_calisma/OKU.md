# Lem'alar 271 (gençlik) — Shorts videosunun çalışma dosyaları
Video kodla üretilir; bu klasör düzeltme gerektiğinde yalnız ilgili sahneyi yeniden üretmek içindir.
- `plan.md` mana planı ve olaylar, `STIL.md` stil kuralları (S-209), `KIT.md` boya motoru kılavuzu.
- `planlar/pNN.py` sahneler; `kare.py pNN t` tek kare; `render_tam.py --plan pNN` sahnenin tam render'ı; `render_tam.py --birlestir` birleştirme; `ses.py planlar --son` ses miksi.
- Depoda olmayan girdiler: `ses.mp3` (okuma kaydı, Drive'daki "047 - Lem'alar - 26.Lem'a.mp3") ve `kapanis_ozgun.png` (kullanıcının kapanış fotoğrafı). Fotoğraf hiç değiştirilmeden kullanılır (kullanıcı kuralı); künye ayrı katmandır, `kunye_uret.py` üretir.
- `son_kontrol.py VIDEO` bitmiş dosyayı denetler: eşzaman, kontak sayfaları, ses.
