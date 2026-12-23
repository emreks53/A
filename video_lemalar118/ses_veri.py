# ses_veri.py — sesin bağlandığı veri sahnelerin KENDİSİNDEN çıkar: açılan güller, kanat inişleri, kameranın görülen hızı → ses_veri.json
import json, gc, math, numpy as np
import motor, sahneler as S, kapanis as K
W, H = 1080, 1920
IZGARA = np.array([(x, y) for x in (180, 540, 900) for y in (240, 600, 960, 1320, 1680)], float)
cikti = dict(guller=[], kuslar=[], kamera=[])
for no, kur in enumerate(S.SAHNELER, 1):
    motor.SES_KAYIT.clear(); sh = kur(); D = {id(d): D for D, d in sh.katmanlar}
    for k in motor.SES_KAYIT:
        d = D[id(k['kat'])]
        if k['tur'] == 'gul':
            t = k['t'] + 0.15; x, y = sh.ekran(d, k['x'], k['y'], t); b = k['s'] * sh.matris(d, t)[0]
            if -40 < x < W + 40 and -40 < y < H + 60 and sh.t0 <= t < sh.t1 + 0.5: cikti['guller'].append(dict(sahne=no, t=round(k['t'], 3), x=round(x), y=round(y), boy=round(b, 1)))
            continue
        ts = np.arange(max(sh.t0, k['t0']), min(sh.t1, k['t1']), 1 / 240); f = np.array([k['faz'](t) for t in ts]); vurus = []
        for kayma, guc in ((0.28, 1.0), (0.78, 0.45)):                 # kanat inişinin ve kalkışının en hızlı anı
            q = np.floor(f - kayma)
            for i in np.flatnonzero(np.diff(q) > 0):
                t = float(ts[i + 1]); x, y = sh.ekran(d, *k['yer'](t), t); g = guc * float(k['kanat'](t))
                if -30 < x < W + 30 and -30 < y < H and g > 0.05: vurus.append((round(t, 3), round(x), round(g, 2)))
        if vurus: cikti['kuslar'].append(dict(sahne=no, vurus=sorted(vurus)))
    # kameranın ana düzlemde görülen hızı: ekran genişliği / sn ve yatay akış (+: görüntü sola akar = kamera sağa gider)
    dt = 1 / 30; T = np.arange(sh.t0, sh.t1 - dt, dt); hiz, yatay = [], []
    for t in T:
        s0, ox, oy = sh.matris(1000, t); s1, ox1, oy1 = sh.matris(1000, t + dt); a = (IZGARA - (W / 2, H / 2) - (ox, oy)) / s0; b = a * s1 + (W / 2, H / 2) + (ox1, oy1); f = (b - IZGARA) / dt / W
        hiz.append(float(np.hypot(*f.T).mean())); yatay.append(float(-f[:, 0].mean()))
    cikti['kamera'].append(dict(sahne=no, t0=sh.t0, dt=dt, hiz=[round(v, 4) for v in hiz], yatay=[round(v, 4) for v in yatay])); del sh; gc.collect()
json.dump(cikti, open('ses_veri.json', 'w', encoding='utf-8'))
if __name__ == '__main__':
    print('gül', len(cikti['guller']), '| kuş', len(cikti['kuslar']), 'vuruş', sum(len(k['vurus']) for k in cikti['kuslar']))
    for no in range(1, 12):
        g = sorted((k['t'] for k in cikti['guller'] if k['sahne'] == no)); k = cikti['kamera'][no - 1]; h = np.array(k['hiz']); y = np.array(k['yatay'])
        print(f"S{no}: gül {len(g)} {sorted(set(np.round(g, 1)))[:16]}")
        print('   hız %/sn (0,5 sn): ' + ' '.join(f'{v * 100:.0f}' for v in h[::15]) + ' | yatay: ' + ' '.join(f'{v * 100:.0f}' for v in y[::15]))
