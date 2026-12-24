# Kapanış (91,72–97,2 sn)

Fotoğraf: kullanıcının ürettiği kapanış görseli (çöl, gündüz, elde tutulan Sözler ve Kur'an-ı Kerim). Özgün dosya `kapanis/kaynak.png` (941×1672), videoda kullanılan `kapanis/kapanis.png`. İkisi de depoda değildir (`kapanis/` git dışı).

## Hazırlık

```
python3 -I tools/kapanis_hazirla.py kapanis/kaynak.png <tam yol>/kapanis/kapanis.png
python3 final.py        # yalnız kapanış parçası yeniden üretilir, sonra ses ile birleşir
```

Sıra:

1. **Kur'an madalyonu** (`tools/madalyon.py`). Görseldeki hat bozuktu: "الكريم"in son harfi yoktu, aralarda anlamsız işaretler vardı. Çerçevenin içi temizlenir, "القرآن / الكريم" iki satır yazılır. Harf maskeleri `tools/hat/*.png`, onları üreten `tools/hat/kelime.js` (Amiri 700; harfleri tarayıcı birleştirir). ر ile يم arasında küçük bir ara vardır, noktalar ر'nin kuyruğuna değmesin diye. Yazı kapağın perspektifine göre eğilir; ışık üsttendir (özgün işlemelerin kenar parlaklığından ölçüldü).
2. **Sözler cildi** `#D68661` tonuna yaklaştırılır (sonuç `#D5835E`).
3. **Gökyüzü** üste doğru hafif koyulaştırılır ki künye okunsun.

`closing.py`: künye gökyüzünde (`KUNYE_CY` 478), 0,7 sn çapraz geçiş, %4,5 yavaş yakınlaşma, ince akan gren.

## Denetim

Yazıyı videodan alınan karede en az 5 kat büyüterek harf harf kontrol et: ا ل ق ر آ ن / ا ل ك ر ي م. Kelimeyi tanımak yetmez; özgün hat ilk bakışta doğru sanılmıştı.
