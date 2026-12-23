# olc_hizli.py pNN [t0 t1] — planı 4 fps, 360x640 çizip yerel canlılığı ölçer (video gerekmez)
import sys, importlib, numpy as np, cv2
sys.path.insert(0, '.'); m = importlib.import_module('planlar.' + sys.argv[1]); p = m.plan(); a0, a1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (m.T0 + .1, m.T1 - .05); W, H, F = 360, 640, 4; T = np.arange(a0, a1, 1 / F); fr = []
for t in T: f = (p.ciz(t).clip(0, 1) * 255).astype(np.uint8); fr.append(cv2.cvtColor(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY))
R = []; g = lambda x: cv2.GaussianBlur(x, (5, 5), 0)
for a, b in zip(fr[:-1], fr[1:]):
    M = None; q0 = cv2.goodFeaturesToTrack(a, 600, .01, 6); q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, q0, None, winSize=(21, 21), maxLevel=4); ok = st.ravel() == 1; M, _ = cv2.estimateAffinePartial2D(q0[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    c = np.array([W / 2, H / 2]); d = M[:, :2] @ c + M[:, 2] - c; df = cv2.absdiff(g(cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REPLICATE)), g(b))[14:-14, 14:-14]; R.append((abs(np.hypot(M[0, 0], M[1, 0]) - 1) * 100 * F, np.hypot(*d) / W * 100 * F, (df > 14).mean() * 100))
R = np.array(R); print(f'{sys.argv[1]:5s} zum {np.median(R[:,0]):.1f} kayma {np.median(R[:,1]):.1f} yerel medyan %{np.median(R[:,2]):.2f} min {R[:,2].min():.2f} maks {R[:,2].max():.1f}')
