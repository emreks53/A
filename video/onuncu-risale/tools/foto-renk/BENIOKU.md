# Son sahne fotoğrafının renk düzeltmesi

`foto/son-sahne-orijinal.png` (üretilen ham görsel) → `foto/son-sahne.png`.
Risale-i Nur ciltleri #D68661'e yakın açık, solgun kırmızı / açık kahverengi deriye; Kur'an kapağı #144173 okyanus
mavisine çekildi (başlık ve süslemeler dokunulmadan). Maskeler yumuşak kenarlı, maske dışındaki pikseller değişmedi.

Sıra: `seg_stack.py`, `seg_quran.py` (siluetler) → `masks.py` → `grade.py orijinal.png çıktı.png`.
Ardından 2.5B kareler: `python tools/foto_paralaks.py foto/son-sahne.png foto/derinlik.npy foto/kare 160`
(numpy, scipy, Pillow, opencv gerekir).
