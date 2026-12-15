# dinamiklik_olc.py VIDEO [bitiş_sn] — 4 fps; kamera: öznitelik takibi, yerel: kamera düzeltilmiş fark
import sys, subprocess as sp, numpy as np, cv2
src = sys.argv[1]; T1 = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
w, h = map(int, sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.split(',')[:2])
W, H = (360, 640) if h > w else (640, 360); F = 4
fr = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={F},scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, H, W)
R = []
for i in range(1, min(len(fr), int(T1 * F))):
    a, b = fr[i - 1], fr[i]; M = None; p = cv2.goodFeaturesToTrack(a, 600, 0.01, 6)
    if p is not None and len(p) >= 12:
        q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=4); ok = st.ravel() == 1
        if ok.sum() >= 12: M, _ = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    if M is None: M = np.float64([[1, 0, 0], [0, 1, 0]])
    c = np.array([W / 2, H / 2]); d = M[:, :2] @ c + M[:, 2] - c
    g = lambda x: cv2.GaussianBlur(x, (5, 5), 0)
    df = cv2.absdiff(g(cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REPLICATE)), g(b))[14:-14, 14:-14]
    R.append((abs(np.hypot(M[0, 0], M[1, 0]) - 1) * 100 * F, np.hypot(*d) / W * 100 * F, (df > 14).mean() * 100))
z, k, l = np.array(R).T; n = l <= 60; z, k, l = z[n], k[n], l[n]; m = (z > 1) | (k > 1)   # l > 60: kesme
print(f'kamera hareketli %{m.mean()*100:.0f} | yakınlaşma {np.median(z):.2f} %/sn | kayma {np.median(k):.2f} %gen/sn | yerel alan medyan %{np.median(l):.2f} | durgun %{((~m) & (l < 0.5)).mean()*100:.0f} | kesme ~{(~n).sum()}')
if '-v' in sys.argv:
    for i, (zz, kk, ll) in enumerate(zip(*np.array(R).T)):
        print(f'{(i+1)/F:6.2f} z{zz:5.2f} k{kk:5.2f} l{ll:5.2f}' + ('  *durgun' if zz <= 1 and kk <= 1 and ll < 0.5 else ''))
if '-b' in sys.argv:
    A = np.array(R); T = (np.arange(len(A)) + 1) / F
    for b in np.arange(0, T[-1], 2.0):
        s = (T > b) & (T <= b + 2); a = A[s]
        if not len(a): continue
        mm = (a[:, 0] > 1) | (a[:, 1] > 1)
        print(f'{b:5.1f}-{b+2:5.1f}  zoom {np.median(a[:,0]):5.2f}  kayma {np.median(a[:,1]):5.2f}  yerel {np.median(a[:,2]):5.2f}  hareketli {mm.mean()*100:3.0f}%  durgun {((~mm)&(a[:,2]<0.5)).sum()}/{len(a)}')
