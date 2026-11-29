# Son sahne fotoğrafının renk düzeltmesi

`foto/son-sahne-orijinal.png` (üretilen ham görsel) → `foto/son-sahne.png`.
Risale-i Nur ciltleri #D68661'e yakın açık, solgun kırmızı / açık kahverengi deriye; Kur'an kapağı #144173 okyanus
mavisine çekildi (başlık ve süslemeler dokunulmadan). Maskeler yumuşak kenarlı, maske dışındaki pikseller değişmedi.

Sıra: `seg_stack.py`, `seg_quran.py` (siluetler) → `masks.py` → `grade.py orijinal.png çıktı.png`.
Ardından 2.5B kareler: `python tools/foto_paralaks.py foto/son-sahne.png foto/derinlik.npy foto/kare 160`
(numpy, scipy, Pillow, opencv gerekir).

## Açık kitaptaki Arapça etiket düzeltmesi
Üretilen görselde sol sayfadaki ilk etiket `كُلِّ ذِى الْجُزْئِيَّاتِ` yazılmıştı; cümlenin anlattığı küllî/küll farkı kayboluyordu
(Mesnevî-i Nuriye'nin Arapça aslı: «الكلي ذي الجزئي، والكل ذي الجزء»). Etiket `كُلِّىِّ ذِى الْجُزْئِيَّاتِ` olarak yeniden dizildi:
`etiket/etiket_duzelt.py <giriş.png> <çıkış.png> etiket/` eski etiketin harf bileşenlerini kâğıt rengiyle siler, Noto Naskh Arabic ile
dizilmiş kelimeleri (`etiket/n1-n3.png`, `etiket/yazi_render.mjs` ile üretildi) sayfanın eğimine oturtur. Düzeltme hem
`son-sahne-orijinal.png` hem `son-sahne.png` üzerinde yapıldı (bölge renk düzeltmesinin maskesi dışındadır).
