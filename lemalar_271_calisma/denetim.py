# Bütün planların OLAYLAR listelerini mana pencerelerine ve kesmelere karşı denetler; dakikadaki olay sayısını verir.
import json, importlib, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
Z = json.load(open('zaman_cizelgesi.json')); K = json.load(open('manalar_kapsam.json'))
pen = [(k['giris'] - 0.4, k['giris'] + 0.8, k['mana']) for k in K]
tum = []
for z in Z:
    if z['plan'] == 'kapanis': continue
    try:
        m = importlib.import_module(f"planlar.{z['plan']}"); ol = getattr(m, 'OLAYLAR', [])
    except Exception as e:
        print(z['plan'], 'YÜKLENEMEDİ', e); continue
    for t, a in ol:
        tum.append((t, z['plan'], a))
        for a0, a1, mn in pen:
            if a0 < t < a1 and abs(t - z['t0']) > 1e-6 or (a0 < t < a1 and abs(t - z['t0']) < 1e-6):
                print(f'!! {z["plan"]} {t:.2f} "{a}" mana penceresinde: {mn} ({a0:.2f}–{a1:.2f})')
    for a0, a1, mn in pen:
        if a0 < z['t0'] < a1: print(f'!! KESME {z["plan"]} {z["t0"]} mana penceresinde: {mn}')
import re
ana=[]
for t,p,a in sorted(tum):
    if re.search(r' [23]$',a): continue      # kademeli grubun sonraki adımları tek olay sayılır
    ana.append((t,p,a))
print(f'ana olay (gruplar tek): {len(ana)} = dakikada {len(ana)/(Z[-2]["t1"]-Z[0]["t0"])*60:.1f}')
tum.sort(); sure = Z[-2]['t1'] - Z[0]['t0']
print(f'toplam olay {len(tum)} / {sure:.1f} sn = dakikada {len(tum)/sure*60:.1f}')
for i in range(1, len(tum)):
    if tum[i][0] - tum[i-1][0] < 1.0 and tum[i][1] == tum[i-1][1]:
        print(f'?? {tum[i-1][0]:.2f}→{tum[i][0]:.2f} {tum[i][1]}: iki olay arası <1 sn ({tum[i-1][2]} / {tum[i][2]})')
