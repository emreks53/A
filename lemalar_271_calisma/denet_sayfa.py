# Tam render parçalarından denetim sayfaları: denet/plan_<ad>.jpg (8 kare), denet/mana_1..3.jpg (giriş −0,3 / giriş / +0,5 sn), denet/sinir.jpg (kesme öncesi-sonrası)
import json, os, subprocess as sp, numpy as np, cv2, sys
sys.path.insert(0, '.'); from render_tam import sinirlar, parcalar, FPS; S = sinirlar(); os.makedirs('denet', exist_ok=True); ONB = {}
def kare(n):
    """Tam render'dan n. kare (BGR, 1080x1920)."""
    if n in ONB: return ONB[n]
    for ad, (a, b) in S.items():
        if a <= n < b:
            for _, j, x, y in parcalar(ad, a, b):
                if x <= n < y:
                    r = sp.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, (n - x - .3) / FPS):.5f}', '-i', f'parca/tam_{ad}_{j}.mp4', '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:out_color_matrix=bt709', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout; ONB[n] = np.frombuffer(r, np.uint8).reshape(1920, 1080, 3).copy(); return ONB[n]
def yaz(im, s): cv2.putText(im, s, (10, 34), 0, 1.0, (0, 0, 0), 5, cv2.LINE_AA); cv2.putText(im, s, (10, 34), 0, 1.0, (255, 255, 255), 2, cv2.LINE_AA); return im
if __name__ == '__main__':
    neler = sys.argv[1:] or ['plan', 'mana', 'sinir']
    if 'plan' in neler:
        for ad, (a, b) in S.items():
            if ad == 'kapanis': continue
            N = np.linspace(a + 2, b - 3, 8).astype(int); F = [yaz(cv2.resize(kare(n), (480, 853), interpolation=cv2.INTER_AREA), f'{n / FPS - .5:.2f}') for n in N]; cv2.imwrite(f'denet/plan_{ad}.jpg', np.vstack([np.hstack(F[:4]), np.hstack(F[4:])]), [cv2.IMWRITE_JPEG_QUALITY, 90])
    if 'mana' in neler:
        M = json.load(open('manalar_kapsam.json')); R = []
        for m in M:
            g = m['giris']; H = []
            for d in (-.3, 0, .5): n = int(round((g + d + .5) * FPS)); H.append(yaz(cv2.resize(kare(n)[1000:1340], (640, 201), interpolation=cv2.INTER_AREA), f'{g + d:.2f}' + (f'  [{m["mana"]}]'.encode('ascii', 'replace').decode() if d == 0 else '')))
            R.append(np.hstack(H))
        for i in range(0, len(R), 7): cv2.imwrite(f'denet/mana_{i // 7 + 1}.jpg', np.vstack(R[i:i + 7]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    if 'sinir' in neler:
        F = []
        for ad, (a, b) in list(S.items())[1:-1]: F.append(np.vstack([yaz(cv2.resize(kare(a - 1), (270, 480), interpolation=cv2.INTER_AREA), f'{(a - 1) / FPS - .5:.2f}'), yaz(cv2.resize(kare(a), (270, 480), interpolation=cv2.INTER_AREA), f'{a / FPS - .5:.2f} {ad}')]))
        cv2.imwrite('denet/sinir.jpg', np.hstack(F), [cv2.IMWRITE_JPEG_QUALITY, 90])
