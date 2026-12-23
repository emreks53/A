# p11 denetimi: kontak sayfası (0,25 sn aralık, 270x480), boşluk testi (macenta arka plan) ve kare süresi.
# Kullanım: python3 planlar/p11_kontak.py [--bosluk] [--adim 0.25]
import sys, os, time, numpy as np, cv2
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W); os.chdir(W)
from planlar import p11

def main():
    adim = float(sys.argv[sys.argv.index('--adim') + 1]) if '--adim' in sys.argv else 0.25
    p = p11.plan()
    ts = list(np.arange(p11.T0, p11.T1 - 1e-6, adim)) + [p11.T1 - 0.01]
    if '--bosluk' in sys.argv:
        p.arka = (1.0, 0.0, 1.0)
        sure = []
        for t in np.arange(p11.T0, p11.T1, 0.1):
            t0 = time.time(); f = p.ciz(float(t)); sure.append(time.time() - t0)
            im = f
            mac = (im[..., 0] > 0.9) & (im[..., 1] < 0.12) & (im[..., 2] > 0.9)
            if mac.sum() > 0:
                ys, xs = np.nonzero(mac)
                print(f't={t:.2f} BOŞLUK {mac.sum()} px  x {xs.min()}–{xs.max()} y {ys.min()}–{ys.max()}')
        print(f'boşluk testi bitti; kare süresi ort {np.mean(sure):.3f} sn, en çok {np.max(sure):.3f} sn')
        return
    kare = []
    for t in ts:
        f = p.ciz(float(t))
        im = np.clip(f * 255, 0, 255).astype(np.uint8)
        k = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)
        cv2.putText(k, f'{t:.2f}', (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1, cv2.LINE_AA)
        kare.append(k)
    n = 9
    while len(kare) % n: kare.append(np.zeros_like(kare[0]))
    satir = [np.hstack(kare[i:i + n]) for i in range(0, len(kare), n)]
    sayfa = np.vstack(satir)
    cv2.imwrite('cizimler/p11_kontak.png', cv2.cvtColor(sayfa, cv2.COLOR_RGB2BGR))
    print('cizimler/p11_kontak.png', sayfa.shape)

main()
