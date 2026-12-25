# Lem'alar 271 (gençlik) — Shorts videosunun çalışma dosyaları
Video kodla üretilir; bu klasör düzeltme gerektiğinde yalnız ilgili sahneyi yeniden üretmek içindir.
- `plan.md` mana planı ve olaylar, `STIL.md` stil kuralları (S-209), `KIT.md` boya motoru kılavuzu.
- `planlar/pNN.py` sahneler; `kare.py pNN t` tek kare; `render_tam.py --plan pNN` sahnenin tam render'ı; `render_tam.py --birlestir` birleştirme; `ses.py planlar --son` ses miksi.
- Depoda olmayan girdiler: `ses.mp3` (okuma kaydı, Drive'daki "047 - Lem'alar - 26.Lem'a.mp3") ve `kapanis_ozgun.png` (kullanıcının kapanış fotoğrafı). Fotoğraf hiç değiştirilmeden kullanılır (kullanıcı kuralı); künye ayrı katmandır, `kunye_uret.py` üretir.
- `son_kontrol.py VIDEO` bitmiş dosyayı denetler: eşzaman, kontak sayfaları, ses.
- **Yapay zekâ yuvaları** (kullanıcı kararı, 2026-12-25: âhiret, cennet ve cehennemden bahsedilen yerler çizilmez): `yuva.py`. İki yuva var; aralıklar ve prompt'lar `yz_prompt_listesi.md` içinde. Klip gelince: `yuva.py hazirla 1 KLIP.mp4 [başlangıç sn]`, `hazirla 2 …`, `yuva.py render`, `birlestir`, `ses`, `cikti Lemalar_271_9x16_yz.mp4`, sonra `son_kontrol.py`. Yuvanın dışındaki çizimler, kapanış ve ses özgün sürümle aynıdır; çizimler silinmez. `yz_deneme/` düzeni sınayan betiklerdir; klipler ve deneme videoları depoya konmaz.
