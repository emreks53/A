# A planı (0.0–8.0) — BİTTİ (4. tur, 23 Aralık)
- build() yazıldı; bütün varlıklar a2_* (eski a_* dosyalarına dokunulmadı, artık hiçbir plan modülü bunları okumuyor).
- Ölçüm (previews/a_prev.mp4): kamera hareketli %97 | yakınlaşma 3.32 %/sn | kayma 4.97 | yerel medyan %6.15 (tek ağaç B ile birlikte yenilendi) | durgun %0. check_events temiz, delik testi temiz, yere basan ayak hızı 0.
- Olaylar: 1.0 kuşlar · 3.4 kamera · 4.4 rüzgâr (yapraklar kopar) · 6.4 el göğse (şükür), 7.8'de iner.
- Dünya = B'nin koordinatları: ağaç, sepet BAS=(252,1013), seccade SEC, adam man_x(8.0)=420, G=1030, S=1.08. Kadraj 8.0'da: cx 420, cy 964.15, zoom 0.759, REF aynı nokta.
- B için ortak çiziciler: lone_tree_node, orchard_nodes, tree_build/LT_*, _basket, _seccade, _sky, _cloud, _far, _mid, _meadow, _hedge, _ground, _path, foreground (_fg_tuft/_fg_flower/_fg_bush), LitWave, FieldLight, man_node/foot_state/pose.
- A→B kesmesi: B aynı dünyada yeniden kuruldu, kesme kapandı. LT_* B ile birebir aynı tutulur.
- SON DENETİM (23 Aralık): BAS A ve B'de (252,1044), sepet figürden SONRA çizilir (adam arkasından geçer, hiç örtülmez). a2_o2'nin 15/16/21 numaralı narları kaldırıldı (açılışta siluete teğetti). `_cloud` (dalgalı, eriyen, yuvarlak uçlu taban; a2_cloudb*) ve gelincik (`_fg_flower` 'poppy', a2_fflb*) yenilendi; A ve B kopyaları birebir aynı tutulur. Yerdeki yaprak (250,1040)→(366,1040), iki planda.
