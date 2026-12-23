# B planı (8.0–14.4) — BİTTİ (4. tur, 23 Aralık)
- shots/shot_b.py A'nın dünyasında yeniden kuruldu; çiziciler yerel kopya (b2_*), yakın plan varlıkları K=1.5 çözünürlükte. Eski b_* önbelleği okunmuyor (silinmedi).
- Kamera: zoom 1.50→1.08 tek yönlü geri çekiliş + sağa kayış; REF son kadraj. Uzak katmanlar at_end() ile son kadrajın ekran yerine göre konur.
- Olaylar: 9.0/9.4 iki elma sepete iner · 10.1 seccadeye basıp durur · 11.3 kıyam. 12.19–13.97 yeni olay yok.
- Ölçüm (previews/b_prev.mp4): kamera %100 | yakınlaşma 5.93 | kayma 4.64 | yerel %5.40 | durgun %0. check_events temiz, delik 0, bant ort 72 / std 1–2.
- Tek ağaç yenilendi: LT_* (sağ yarı kalktı, sağa uzun dal), tree_build'de gövde+dal tek biçim. AYNISI shots/shot_a.py'de; iki dosyadaki LT_* birebir aynı tutulmalı (değişince a2_lt_* ve b2_lt_* silinir).
- A yeni ağaçla yeniden ölçüldü: yerel %6.15, kapı ve check_events temiz. segs/t_A.mp4 bu değişiklikten ÖNCEki A'dır; yeniden üretilmeli.
- SON DENETİM (23 Aralık): BAS (252,1044), sepet ve iki elma figürden sonra çizilir (A ile aynı). Yeni bulut (b2_cloudb*) ve gelincik (b2_fflb*).
