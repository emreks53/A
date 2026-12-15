# Parantezli metindeki kelime manaları → manalar.json (tek zaman kaynağına girer)
import json
K = json.load(open('kelimeler.json', encoding='utf-8'))
W = [k['w'] for k in K]

def bul(ifade, bas=0):
    """ifadenin kelimelerini sırayla ara; (ilk, son) indeks döndür"""
    p = ifade.split()
    for i in range(bas, len(W) - len(p) + 1):
        if all(W[i + j].strip('.,:!').startswith(p[j]) for j in range(len(p))):
            return i, i + len(p) - 1
    raise SystemExit('bulunamadı: ' + ifade)

# (kapsanan ifade, mana metni harfi harfine, yukarıda yazılacak kelimeler)
LISTE = [
    ("ebedî", "sonsuz", []),
    ("hazine-i nur", "nur hazinesi", []),
    ("mümessili", "temsilcisi", []),
    ("beliğ", "güzel anlatan", []),
    ("dellâlı", "ilan edicisi", []),
    ("Rahmeten li'l-âlemîn unvanıyla", None, []),   # yer tutucu, aşağıda düzeltilir
]
LISTE = [
    ("ebedî", "sonsuz", []),
    ("hazine-i nur", "nur hazinesi", []),
    ("mümessili", "temsilcisi", []),
    ("beliğ", "güzel anlatan", []),
    ("dellâlı", "ilan edicisi", []),
    ("Rahmeten li'l-âlemîn", "âlemlere rahmet", []),
    ("tesmiye edilen", "isimlendirilen", []),
    ("tebaiyetidir", "tâbiliğidir", []),
    ("Rahmeten li'l-âlemîn", "âlemlere rahmet", []),
    ("rahmet-i mücessemeye", "cisimleşmiş rahmete", []),
    ("zîhayat", "canlı", []),
    ("mücessem", "cisimleşmiş", []),
    ("Rahmeten li'l-âlemîn'in", "âlemlere rahmet olanın", []),
    ("vusulüne", "ulaşmasına", []),
    ("Rahmeten li'l-âlemîn'e", "âlemlere rahmet olana", []),
    ("rahmet-i Rahman'a", "Rahman'ın rahmetine", ["Rahman'ın"]),
    ("ittihaz et", "edin", []),
    ("Umum", "bütün", []),
    ("Rahmeten li'l-âlemîn", "âlemlere rahmet", []),
    ("kesretle", "çoklukla", []),
    ("hediye-i İlahiye", "Allah'ın hediyesi", ["Allah'ın"]),
    ("Elhasıl", "özetle", []),
    ("Hazine-i rahmetin", "rahmet hazinesinin", []),
]
out, bas = [], 0
for ifade, mana, yukari in LISTE:
    i, j = bul(ifade, bas); bas = j + 1
    out.append(dict(ifade=' '.join(W[i:j + 1]), mana=mana, yukari=yukari, i0=i, i1=j,
                    giris=K[i]['s'], ifade_son=K[j]['e']))
# zamanlama kuralları
for n, m in enumerate(out):
    yakin_once = n > 0 and m['giris'] - out[n - 1]['giris'] < 1.0
    yakin_sonra = n + 1 < len(out) and out[n + 1]['giris'] - m['giris'] < 1.0
    fin = 0.10 if (yakin_once or yakin_sonra) else 0.22
    m['bel_bas'] = round(m['giris'] - 0.10, 3)
    m['bel_son'] = round(m['bel_bas'] + fin, 3)
    kal = max(m['ifade_son'] + 1.2, m['giris'] + 1.6)
    cek = 0.35
    if n + 1 < len(out):
        sonraki_bel = out[n + 1]['giris'] - 0.10
        cek_sure = 0.10 if (out[n + 1]['giris'] - m['giris'] < 1.0) else 0.15
        if kal + cek > sonraki_bel:
            kal, cek = sonraki_bel - cek_sure, cek_sure
    m['cek_bas'] = round(kal, 3); m['cek_son'] = round(kal + cek, 3)
    m['tam_gorunur'] = round(m['cek_bas'] - m['bel_son'], 2)
    m['pencere'] = [round(m['giris'] - 0.4, 3), round(m['giris'] + 0.8, 3)]
json.dump(out, open('manalar.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for m in out:
    print(f"{m['giris']:6.2f}  {m['bel_bas']:6.2f}-{m['cek_son']:6.2f}  tam {m['tam_gorunur']:4.2f}s  {m['ifade']:28s} → {m['mana']}" + ('  [yukarı: ' + ','.join(m['yukari']) + ']' if m['yukari'] else ''))
# çakışma kontrolü
for a, b in zip(out, out[1:]):
    assert a['cek_son'] <= b['bel_bas'] + 1e-6, (a['mana'], b['mana'])
print('çakışma yok')
