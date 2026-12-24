# hizli_olc.py — sahnelerin yerel canlılığını 4 fps, 360x640 karelerden doğrudan ölçer (render almadan).
# --tam: kareler render'daki gibi tam boyda (2 kat örnekleyerek) çizilip küçültülür; yavaş (~3 dk) ama bitmiş videodaki ölçüme eşittir
# python3 hizli_olc.py [--tam] [--sahne 5,7] [--gok w0,w1,L0,L1,aci,sapma,yog] [--v 38]
import sys, argparse, multiprocessing as mp, numpy as np, cv2, skia
from PIL import Image
p = argparse.ArgumentParser(); p.add_argument('--sahne', default=''); p.add_argument('--gok', default=''); p.add_argument('--v', type=float, default=0); p.add_argument('--seri', type=int, default=0); p.add_argument('--tam', action='store_true'); A = p.parse_args()
W_, H_, F = 360, 640, 4
def olc(a, b):
    M = None; p = cv2.goodFeaturesToTrack(a, 600, 0.01, 6)
    if p is not None and len(p) >= 12:
        q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=4); ok = st.ravel() == 1
        if ok.sum() >= 12: M, _ = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    if M is None: M = np.float64([[1, 0, 0], [0, 1, 0]])
    g = lambda x: cv2.GaussianBlur(x, (5, 5), 0)
    m = cv2.absdiff(g(cv2.warpAffine(a, M, (W_, H_), borderMode=cv2.BORDER_REPLICATE)), g(b))[14:-14, 14:-14] > 14
    return [m.mean() * 100, m[:240].mean() * 100, m[240:420].mean() * 100, m[420:].mean() * 100]
def is_(i):
    cv2.setNumThreads(1)
    import dunya, ogeler, sahneler as S
    from yazi import Manalar
    if A.gok:                                                    # w0,w1,L0,L1,sapma,yog,ust_yog,ust_a0,ust_a1
        q = [float(v) for v in A.gok.split(',')]
        from motor import parca
        from dunya import onbellek
        S.sp_gok = lambda ad, x0, y0, x1, y1, seed=1, res=1.0: onbellek('gokd_' + ad + '_'.join(map(str, q[:6])), lambda: parca(lambda k: ogeler.gok(k, x0, y0, x1, y1, w=(q[0], q[1]), L=(q[2], q[3]), sapma=q[4], yog=q[5]), x0, y0, x1, y1, res, (0, 0), seed))
        S.sp_gok_ust = lambda ad, x0, y0, x1, y1, seed=1, res=1.0: onbellek('gokdu_' + ad + '_'.join(map(str, q[:4] + q[6:])), lambda: parca(lambda k: ogeler.gok_ust(k, x0, y0, x1, y1, w=(q[0], q[1]), L=(q[2], q[3]), yog=q[6], alfa=(q[7], q[8])), x0, y0, x1, y1, res, (0, 0), seed))
    if A.v: S.GOK_V = A.v
    sh = S.SAHNELER[i](); man = Manalar(); k_ = 1 if A.tam else 1 / 3; surf = skia.Surface(round(1080 * k_), round(1920 * k_)); cv = surf.getCanvas(); once, R = None, []
    for n in range(int(np.ceil(sh.t0 * F)), int(min(sh.t1, 82.9) * F - 1e-6) + 1):
        t = n / F; cv.clear(skia.Color(0, 0, 0)); cv.save(); cv.scale(k_, k_); sh.ciz_ince(cv, t); man.ciz(cv, t); cv.restore()
        g = cv2.cvtColor(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3], cv2.COLOR_RGB2GRAY)
        if A.tam: g = np.asarray(Image.fromarray(g).resize((W_, H_), Image.BICUBIC))
        if once is not None: R.append([t] + olc(once, g))
        once = g
    return i, R
if __name__ == '__main__':
    if A.gok:                                                    # gök önce tek işçide üretilir
        A_ = [int(s) - 1 for s in A.sahne.split(',')] if A.sahne else list(range(11))
    sec = [int(s) - 1 for s in A.sahne.split(',')] if A.sahne else [4, 7, 6, 8, 0, 1, 5, 9, 10, 2, 3]
    with mp.get_context('spawn').Pool(min(4, len(sec))) as h: so = dict(h.imap_unordered(is_, sec))
    hep = np.array([r for i in so for r in so[i]])
    for i in sorted(so):
        r = np.array(so[i]); print(f'S{i + 1:<2d} medyan %{np.median(r[:, 1]):5.2f} en az %{r[:, 1].min():.2f} | üst %{np.median(r[:, 2]):.1f} orta %{np.median(r[:, 3]):.1f} alt %{np.median(r[:, 4]):.1f} | <4: {(r[:, 1] < 4).sum()}/{len(r)}')
    if A.seri:
        for i in sorted(so): print(f'S{i + 1}', ' '.join(f'{r[0]:.0f}:{r[1]:.1f}' if abs(r[0] - round(r[0])) < 0.01 else f'{r[1]:.1f}' for r in so[i]))
    print('GENEL medyan %.2f' % np.median(hep[:, 1]))
