# G planı notları
- 2026-12-23 (4. tur): figür kanonik, sini/ibrik tam, zemin dokusu, yollar serin, kamera profili, kuş girişi bitmişti (önceki ajan). Bu turda:
  - Ön plan: eski kesik tabanlı ot öbekleri ve cam_rig kaldırıldı; dünyaya bağlı gece çayırı (`build_meadow`, `d_meadow`, `_mtuft/_mleaf/_msprig`; önbellek g_mt*, g_ml*, g_ms*). Uçlar y<1372'ye girmeden karanlığa karışır.
  - Göğüs ışığı F2 `_heart_glow` ile birebir (g_glow3_*, g_glowsoft3_*); 82.5'te aynı desenle güle döner.
  - Fener havuzu yumuşak (sarı tane yok), ufuktaki turuncu kısıldı, bez kenarı düzgün daire (wav 0.002), KH1 0.855 (bez kenarı <=1042), XM0 384, ağaç diplerine ot.
  - Rüzgâr: `meadow_wind` (ön plan, ışık alan uç katmanı g_mtl*, g_mll*), `tgust` (taçlar; iki hamle arası esinti). Sis/ufuk koyulaştırıldı (kaçış noktası 138 < göğüs 150). Kuşlar sağ yakın tacın arkasından çıkar.
  - Kamera: itme %0.6 -> %3, çekiliş tepesi %24/sn, 87.5'te %7, son saniyede %1.5.
  - DURUM: BİTTİ. Son ölçüm: hareketli %87, yakınlaşma 2.21, yerel %5.32, durgun %0; previews/g_prev.mp4 (sonrasında yalnız kuş çıkışı ve çalı dibi otu ince ayarı).
  - Araçlar: scratchpad g_bitir/ (chk.py: delik/bant/göğüs-ufuk ölçümü; q4.py: hızlı 4 fps dinamiklik; r.sh: montaj).
- 23 Ara, son denetim: gök bulutları yeniden (`_cloud`, g_cloudv2_*): 3–4 örtüşen yassı tül, sivri uç, taneyle eriyen taban, altı gül/şeftali; sonuncusu sola alındı (son karede uç gibi kalmasın).
