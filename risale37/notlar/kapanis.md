# Kapanış (91,72–97,2 sn)

**Kural (kullanıcı, 24.12.2026):** "Attığım kapanış görselleri üzerinde değişiklik yapmadan aynen kullansınlar". Renk, ton, rötuş, gren, kapak yazısı: hiçbirine dokunulmaz.

Fotoğraf: kullanıcının attığı kapanış görseli (çöl, gündüz, elde tutulan Sözler ve Kur'an-ı Kerim), 941×1672. `kapanis/kapanis.png` o dosyanın bayt bayt kopyasıdır (`kapanis/` git dışı).

`closing.py` görsele yalnız şunları yapar:

- kareye sığdırma ölçeği (×1,148; yanlardan toplam 1 pikselden az taşar),
- 5,5 saniyede %4'lük çok yavaş yakınlaşma,
- anlatımın son sahnesinden 0,7 sn geçiş.

Künye ayrı katmandır, gökyüzünde durur. Gök açık renkli olduğu için okunaklılık yazının kendi yumuşak lacivert gölgesiyle sağlanır; gölgenin kenarı dağınıktır, harfin çevresinde ince koyu hat görünmez (yazı/kenar karşıtlığı en az 3,7).

Yeniden üretmek için: `python3 final.py` (yalnız kapanış parçası render edilir, sonra ses ile birleşir).

**Kur'an kapağındaki hat:** Bir ara "الكريم"in son harfi eksik sanıldı ve madalyon yeniden yazıldı. Yanlıştı: م yerinde, kapalı başlı yazılmış; iki bağımsız okuyucu bütün harfleri tam buldu (yalnız bazı küçük işaretler düzensiz). O denemenin betikleri 29b60e0 kaydında duruyor, kullanılmıyor.
