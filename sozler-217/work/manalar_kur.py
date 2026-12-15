import json
OFS = 0.5
K = json.load(open('kelimeler.json', encoding='utf-8'))
# (mana, ilk kelime idx, son kelime idx)
M = [("mü'min insana", 1, 2), ("iman nuru", 3, 4), ("ölüm", 8, 8), ("yok etme", 9, 9),
     ("yer değiştirmedir", 11, 12), ("karanlıklı", 15, 15), ("nurlu", 20, 20),
     ("dünya zindanından", 33, 34), ("cennet bahçelerine", 35, 36), ("rahatsız edici", 39, 39),
     ("maddi hayatın sıkıntılarından", 40, 42), ("rahat âlemine", 43, 44),
     ("ruhların uçuş meydanına", 46, 48), ("yaratılmışların", 51, 51), ("Rahman'ın huzuruna", 55, 56),
     ("mutluluktur", 67, 67)]
ALLAH = {"Rahman'ın"}
out = []
for txt, a, b in M:
    s = K[a]['s'] + OFS; e = K[b]['e'] + OFS
    out.append(dict(t=txt, kapsam=' '.join(K[i]['w'] for i in range(a, b + 1)), s=round(s, 3), e=round(e, 3)))
for i, m in enumerate(out):
    prev = out[i - 1] if i else None; nxt = out[i + 1] if i + 1 < len(out) else None
    close_prev = prev is not None and m['s'] - prev['s'] < 1.0
    close_next = nxt is not None and nxt['s'] - m['s'] < 1.0
    fin = 0.1 if (close_prev or close_next) else 0.22
    m['in0'] = round(m['s'] - 0.1, 3); m['in1'] = round(m['in0'] + fin, 3)
    hold = max(m['e'] + 1.2, m['s'] + 1.6)
    fout = 0.35
    if nxt is not None:
        nxt_in0 = nxt['s'] - 0.1
        fo = 0.1 if (close_next or close_prev) else 0.15
        if hold + fout > nxt_in0:
            hold = nxt_in0 - fo; fout = fo
    m['out0'] = round(hold, 3); m['out1'] = round(hold + fout, 3)
    m['yukari'] = [w for w in m['t'].split() if w in ALLAH]
    m['gorunur'] = round(m['out1'] - m['in0'], 2)
json.dump(out, open('manalar.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for m in out:
    print(f"{m['t']:32s} s={m['s']:6.2f} in {m['in0']:6.2f}-{m['in1']:6.2f} out {m['out0']:6.2f}-{m['out1']:6.2f} görünür {m['gorunur']:.2f} {m['yukari']}")
