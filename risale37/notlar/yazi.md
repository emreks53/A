# Yazıların çevresi (kelime manaları ve künye)

**Kullanıcı (26.12.2026):** "yazılardaki harflerin etrafındaki siyah ince hat çok siyah olunca, çok iyi durmuyor gibi geldi" ve teslim edilen videolar için "Hepsi yeniden yapılsın".

Bu videoda kontur hiç yoktu; harfin dibinde siyaha yakın, sıkı bir gölge vardı. Yeni hâli (`mana.py`):

- Dolgu, yazı tipi, boyut, yer ve zamanlama aynı.
- Gölge siyah değil, koyu füme (`KOYU`), daha dağınık: 5 px bulanık %75 + 14 px bulanık %35.
- Yazı bitmiş hâliyle tek katman olarak belirir ve çekilir; belirirken grileşmez.

Kahve-füme yarı saydam kontur (2 px, %60) da 26 mananın karesinde denendi. Bu videonun koyu yeşil ve lacivert zeminlerinde harflerin çevresine eskisinde olmayan belirgin bir hat ekledi, o yüzden kullanılmadı. Ölçü (harfin 1–3 px dışı, çevresine göre):

| Ayar | Kenar koyulaşması (ΔL, ort.) | Renk farkı (ΔE, ort.) | Yazı/kenar karşıtlığı (en az) |
|---|---|---|---|
| Eski gölge | −5,9 | 7,4 | 8,2 |
| Yarı saydam kahve kontur | −11,1 | 18,0 | 11,0 |
| Yeni (kontursuz füme gölge) | −4,5 | 6,1 | 7,4 |
