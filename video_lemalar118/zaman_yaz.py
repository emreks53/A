# zaman_yaz.py — tek zaman kaynağı: sahne sınırları, olaylar, manalar → zaman.json + denetim
import json, gc
import sahneler as S, kapanis as K
for i, f in enumerate(S.SAHNELER):
    sh = f(); assert (sh.t0, sh.t1) == K.SINIRLAR[i]; del sh; gc.collect()
olaylar = sorted({(o['t'], o['tur'], o['ack'], o['ana']) for o in S.OLAY})
man = json.load(open('manalar.json', encoding='utf-8'))
z = dict(fps=30, anlatim_son=K.ANLATIM_SON, gecis_bas=K.GECIS_BAS, son=K.SON,
         sahneler=[dict(no=i + 1, t0=a, t1=b) for i, (a, b) in enumerate(K.SINIRLAR)],
         olaylar=[dict(t=t, tur=tur, ack=ack, ana=ana) for t, tur, ack, ana in olaylar],
         manalar=[dict(mana=m['mana'], giris=m['giris'], pencere=[round(m['giris'] - 0.4, 3), round(m['giris'] + 0.8, 3)]) for m in man])
json.dump(z, open('zaman.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# denetim
hata = 0
for o in z['olaylar']:
    for m in z['manalar']:
        a, b = m['pencere']
        if a <= o['t'] < b:
            print(f"PENCERE İHLALİ {o['t']:6.2f} {o['tur']:10s} {o['ack']}  ← mana '{m['mana']}' {m['giris']}"); hata += 1
ana = [o for o in z['olaylar'] if o['ana']]
for a, b in zip(ana, ana[1:]):
    if b['t'] - a['t'] < 1.0 and b['tur'] != 'kesme' and a['tur'] != 'kesme':
        print(f"YAKIN ANA OLAY {a['t']:.2f} {a['ack']} / {b['t']:.2f} {b['ack']}")
say = [o for o in z['olaylar'] if o['tur'] != 'ikincil']; n = len(say); dk = K.ANLATIM_SON / 60
print(f'olay {n} (ana {len(ana)}, ikincil hareket {len(z["olaylar"]) - n}) — dakikada {n / dk:.1f} | pencere ihlali {hata}')
for o in z['olaylar']: print(f"{o['t']:6.2f} {'*' if o['ana'] else ' '} {o['tur']:10s} {o['ack']}")
