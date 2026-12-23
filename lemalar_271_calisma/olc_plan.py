# olc_plan.py VIDEO — her plan için kamera/yerel canlılık (dinamiklik_olc ile aynı yöntem)
import sys, subprocess as sp, numpy as np, cv2, json
src = sys.argv[1]; W, H, F = 360, 640, 4; Z = json.load(open('zaman_cizelgesi.json'))
fr = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={F},scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, H, W); T = []; R = []
for i in range(1, len(fr)):
    a, b = fr[i - 1], fr[i]; M = None; p = cv2.goodFeaturesToTrack(a, 600, 0.01, 6)
    if p is not None and len(p) >= 12:
        q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=4); ok = st.ravel() == 1
        if ok.sum() >= 12: M, _ = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    if M is None: M = np.float64([[1, 0, 0], [0, 1, 0]])
    c = np.array([W / 2, H / 2]); d = M[:, :2] @ c + M[:, 2] - c; g = lambda x: cv2.GaussianBlur(x, (5, 5), 0)
    df = cv2.absdiff(g(cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REPLICATE)), g(b))[14:-14, 14:-14]; R.append((abs(np.hypot(M[0, 0], M[1, 0]) - 1) * 100 * F, np.hypot(*d) / W * 100 * F, (df > 14).mean() * 100)); T.append(i / F - .5)
R = np.array(R); T = np.array(T); off = float(sys.argv[2]) if len(sys.argv) > 2 else 0; T = T + off
for z in Z[:-1]:
    m = (T > z['t0'] + .3) & (T < z['t1'] - .1)
    if m.sum(): q = R[m]; print(f"{z['plan']:5s} zum {np.median(q[:,0]):.1f} %/sn  kayma {np.median(q[:,1]):.1f}  yerel medyan %{np.median(q[:,2]):.2f} (min {q[:,2].min():.2f} maks {q[:,2].max():.1f})")
n = R[:, 2] <= 60; print('toplam yerel medyan', round(float(np.median(R[n, 2])), 2))
