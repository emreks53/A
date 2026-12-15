# zaman.py — TEK ZAMAN KAYNAĞI (video saati, sn). Kare = round(t * FPS).
FPS = 30
OFS = 0.5                       # ses kaydı videoda 0,5 sn'de başlar
SES_SURE = 39.0008
# sahne sınırları: (ad, başlangıç, bitiş) — düz kesmeler cümle sınırında
SAHNELER = [('A', 0.00, 8.55), ('B', 8.55, 13.60), ('C', 13.60, 19.10),
            ('D', 19.10, 29.75), ('E', 29.75, 34.70), ('F', 34.70, 41.00)]
GECIS0, GECIS1 = 40.20, 41.00   # F -> kapanış çapraz geçiş (zaman atlaması)
BITIS = 45.10
KUNYE_T0, KUNYE_ARA = 41.30, 0.50

def kare(t): return int(round(t * FPS))
N_KARE = kare(BITIS)

# Olaylar (ölçüm ve ses efekti için): (t, sahne, tür, açıklama)
# tür: 'ana' (göz çeken olay), 'kesme', 'yol' (kamera yolculuğu başı)
OLAYLAR = [
    (1.00, 'A', 'ana', 'fener tam yanar'),
    (4.60, 'A', 'ana', 'fener kalkar, ışık öne yayılır, kapı görünür'),
    (8.55, 'B', 'kesme', 'kesme: servili yer, kuyu ağzı'),
    (10.40, 'B', 'ana', 'kuyu ağzı kemerli kapıya dönüşür'),
    (12.30, 'B', 'ana', 'kapı açılır, ışık katmanları, kameraya itme'),
    (13.60, 'C', 'kesme', 'kesme: akşam şehri'),
    (14.90, 'C', 'ana', 'pencereler 1. dalga'),
    (15.30, 'C', 'ana', 'pencereler 2. dalga'),
    (15.70, 'C', 'ana', 'pencereler 3. dalga'),
    (16.40, 'C', 'yol', 'kamera geri çekilir: parmaklıklar ve geniş ufuk'),
    (17.80, 'C', 'ana', 'parmaklıklar kademeli iner'),
    (19.10, 'D', 'kesme', 'kesme: kafesli oda, can kuşu'),
    (20.10, 'D', 'ana', 'kafes açılır, kuş çıkar; kamera izler'),
    (22.45, 'D', 'ana', 'kuş ağaca döner'),
    (24.85, 'D', 'ana', 'kuş dala konar; kamera çekilir'),
    (28.45, 'D', 'ana', 'kuş sürüye katılır'),
    (29.75, 'E', 'kesme', 'kesme: akşam çarşısı'),
    (31.30, 'E', 'ana', 'yolcu kalabalıktan sıyrılır; kamera izler'),
    (34.70, 'F', 'kesme', 'kesme: sabah manzarası'),
    (35.80, 'F', 'ana', 'çiçek 1'),
    (36.20, 'F', 'ana', 'çiçek 2'),
    (36.60, 'F', 'ana', 'çiçek 3'),
    (37.00, 'F', 'yol', 'kamera yol boyunca ileri'),
    (38.00, 'F', 'ana', 'güneş tepelerin ardından doğar'),
    (40.20, 'K', 'kesme', 'kapanışa çapraz geçiş'),
]
