// Ses efekti işaretleri (tek yer): sfx(zaman sn, tür, kazanç dB, ek). tools/sfx-list.mjs → data/sfx.json → tools/sfx.py
// Müzik yok: ezgi, akortlu zil/çan, basamaklı yükselen perde dizisi, tonlu zemin yok. Hepsi gürültüden (fırça, kâğıt,
// hava, su, yaprak). Konuşma her zaman baskın; sfx.py efektleri konuşma altında kısar ve sonda -14 LUFS'e getirir.
// Kazanç: dokunuş/geçiş türlerinde ≈ tepe dBFS; zemin türlerinde (air, air-dusk, room-warm, air-soft, paradise,
// room-window, water) kanal başı RMS = -20 dBFS + kazanç. Zamanlar karelerde görülen olaya göre (kelime: data/baslangic.json).
// Kümelerdeki küçük zaman/kazanç/bant sapmaları elle verilmiştir (belirlenimci; düzenli ritim ya da perde dizisi oluşmasın).
'use strict';
(() => {
  // ---------------- zeminler (çok kısık, konuşma altında ayrıca kısılır)
  sfx(0.02, 'air', -25, { dur: 11.08, a: 0.45, r: 0.6 });          // Perde 1: sabah çayırı (dalışta dünya kararır 10.38-10.93; madalyon kadrajı 11.24'te kaplar)
  sfx(10.86, 'room-warm', -25, { dur: 4.94, a: 0.3, r: 0.3 });     // Perde 2: sıcak iç mekân (madalyon yüzünde 10.88'de belirir; 3. perdeye geçiş 15.52-15.80)
  sfx(15.50, 'air-dusk', -24, { dur: 1.97, a: 0.35, r: 0.25 });    // Perde 3: akşam esintisi (silme 17.24-17.47 ile biter)
  sfx(17.25, 'air-soft', -27, { dur: 10.7, a: 0.3, r: 0.6 });      // Perde 4: soyut zemin, yumuşak hava (yükselişte söner)
  sfx(27.4, 'paradise', -26, { dur: 9.4, a: 0.9, r: 0.3 });        // Perde 5: cennet havası (fotoğraf 36.77'de tam örter)
  sfx(28.58, 'water', -17.5, { dur: 8.22, a: 0.9, r: 0.3 });       // ırmak (bulut bandının üstünde ~28.6'da görünür) → ziyafet sonuna dek
  sfx(32.98, 'water', -21, { dur: 3.82, a: 0.3, r: 0.3, close: 1 }); // ziyafet: revak penceresi 32.70-32.92, kemer 32.98-33.20, kadrajı 33.25'te kaplar; öndeki dere
  sfx(36.50, 'room-window', -20.5, { dur: 4.92, a: 0.35, r: 0.67, seed: 5 }); // Perde 6: oda + pencere havası (tohum 5: 38.2-39.6 arası tek yavaş esinti, tepe ~39.0), 40.75-41.42 kararmayla söner

  // ---------------- Perde 1 — Dünya
  // açılış: fırça darbeleri astarı 0.00-0.45'te örter (t=0'da %53 astar, 0.33'te %3, son darbeler sağ kenarda ~0.43);
  // bitmiş resmin üstüne taşan darbe yok, en son darbe en kısık (boya azalırken ses de azalır)
  sfx(0.0, 'brush-big', -19, { dur: 0.2 }); sfx(0.085, 'brush', -20, { dur: 0.17 }); sfx(0.185, 'brush', -22, { dur: 0.15 }); sfx(0.285, 'brush', -25, { dur: 0.13 });
  sfx(2.45, 'whoosh-soft', -21, { dur: 1.6 });                     // kamera geri/yukarı (2.42-4.08)
  // madalyonlar belirir (st = 4.18 + i·0.09; karede görünür st+0.05, tam boy st+0.10): yumuşak boya dokunuşları
  [[4.29, -25, 1150], [4.385, -27.5, 820], [4.47, -26, 1380], [4.565, -28.5, 950], [4.655, -25.5, 1240], [4.745, -28, 760]]
    .forEach(([t, g, fc]) => sfx(t, 'dab', g, { fc }));
  sfx(9.45, 'brush-ring', -25, { dur: 0.5 });                      // nar madalyonuna fırçayla halka (9.37-9.92)
  // nar dalışı 10.38'den yumuşak başlar, 10.95'te madalyondaki nar sofradakine oturur, madalyon yüzü 11.24'e dek kadrajı
  // kaplar (en hızlı 11.0-11.2, altın kenar kadrajdan çıkarken): ses duraklamada (10.33-11.08) büyür, kenar çıkarken biter
  sfx(10.38, 'whoosh-in', -19.5, { dur: 0.86, peak: 0.85 });
  // ---------------- Perde 2 — Lezzet
  sfx(11.06, 'whoosh-out', -22, { dur: 1.0, peak: 0.45 });         // sofra sahnesi: tek yumuşak geri çekilme (en hızlı ~11.3-11.7, 12.45'te oturur)
  // ---------------- Perde 3 — Fânilik
  sfx(15.6, 'leaves', -28, { dur: 1.2 });                          // tacın sağ yarısından yapraklar süzülür (~15.6'dan; adamın sağında)
  sfx(16.74, 'leaves', -34, { dur: 0.46, soft: 1, a: 0.16, r: 0.22 }); // "dünyada"dan sonraki duraklama (16.71-17.23): tek yumuşak kabarma, silmeden (17.24) önce biter
  // ---------------- Perde 4 — Nimetler ve vücut
  sfx(17.24, 'brush-big', -20, { dur: 0.22 }); sfx(17.31, 'brush', -21, { dur: 0.17 }); sfx(17.385, 'brush', -23, { dur: 0.15 }); // silme (17.24-17.50)
  sfx(17.46, 'breath', -33, { dur: 0.36 });                        // adam tek parça saydamlıkla belirir (17.45-17.70): fırça değil, çok hafif hava
  // nimetler belirir (st = 17.62 + i·0.085, görünür st+0.05): 11 nimetin 6'sına düzensiz dokunuş
  [[17.70, -25.5, 900], [17.87, -27.5, 1300], [17.955, -26.5, 780], [18.125, -28.5, 1100], [18.38, -27, 1450], [18.55, -29, 850]]
    .forEach(([t, g, fc]) => sfx(t, 'dab', g, { fc }));
  sfx(18.27, 'airy', -28, { dur: 0.9 });                           // ihsas: noktalı yaylar duyulara akar, baş kalkar (18.30-18.72)
  sfx(18.94, 'breath', -30, { dur: 0.65 });                        // ifaza: nimet kenarlarından ~48 küçük eş fırlar (18.94-19.43)
  sfx(20.38, 'whoosh-down', -23, { dur: 1.0, peak: 0.45 });        // tarama çizgisi yukarıdan aşağı, zemin çivit (20.38-21.38)
  // duyu madalyonları (göz/kulak/burun/dil görünür 22.40 / 22.52 / 22.63 / 22.76): keçe dokunuşu, burun sessiz;
  // el (dokunma) "hissiyat"tan sonra: halka 23.50, madalyon 23.70'te fırlar, 23.77'de görünür
  [[22.425, -28], [22.548, -30], [22.792, -29], [23.77, -31]].forEach(([t, g]) => sfx(t, 'tap', g));
  // kalp: görüntüdeki nabızlar tHis+0.25 / +0.62 / +1.3 (tHis = 22.934)
  sfx(23.175, 'heart', -21, { v: 'lub', pan: 0 }); sfx(23.545, 'heart', -24, { v: 'dub', pan: 0 }); sfx(24.225, 'heart', -25, { v: 'lub', pan: 0 });
  sfx(24.73, 'sweep', -26, { dur: 0.62, peak: 0.45 });             // aza: kol (24.735-24.985) sonra bacak (24.935-25.185) kontur ışığı
  // aletler nimetlerine bağlanır (nimet parlar: 25.71 / 25.87 / 26.03 / 26.19 / 26.35): kısa fırça
  [[25.668, -28.5], [25.84, -31], [25.99, -29.5], [26.162, -31.5], [26.31, -30.5]].forEach(([t, g]) => sfx(t, 'flick', g));
  sfx(26.836, 'breath', -31, { dur: 0.8 });                        // "anlaşılır ki": şema hafifçe çöker, boncuklar altın bağlarda akar (26.836-27.556)
  sfx(27.42, 'rise', -22, { dur: 2.4, peak: 0.49 });               // yukarı yükseliş (ioSine 27.38-29.85, hız tepesi ~28.6)
  // ---------------- Perde 5 — Âhiret (inci parıltısı süpürmeleri 34.98-35.75 bilerek sessiz: ışıltı/kıvılcım sesi yok)
  sfx(28.55, 'airy', -25, { dur: 0.9 });                           // öndeki bulut kütleleri hızla geçer (28.55-29.4), bant dağılır (29.25-29.6)
  sfx(32.40, 'whoosh-in', -26, { dur: 0.86, peak: 0.81 });         // revağa dalış 32.4'ten büyür, en hızlı 33.0-33.15, 33.20'de kemere oturur
  sfx(33.28, 'foliage', -28, { dur: 1.0, a: 0.3, r: 0.45 });       // dal salkımlarını indirir (33.30-34.20)
  // ---------------- Perde 6 — Kaynak
  sfx(36.52, 'brush', -24, { dur: 0.16 }); sfx(36.585, 'brush-big', -23, { dur: 0.2 }); sfx(36.66, 'brush', -26, { dur: 0.15 }); // fotoğraf açılır (36.50-36.77)
  sfx(37.0, 'paper', -27, { dur: 0.45 });                          // kaynak yazısı belirirken (37.05) kâğıda çok hafif dokunuş
})();
