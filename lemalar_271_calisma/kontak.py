# kontak.py VIDEO CIKTI_ON_EK [t0 t1 adim sutun genislik] — zaman damgalı kontak sayfaları
import sys, subprocess as sp, numpy as np, cv2
v, on = sys.argv[1:3]; t0, t1, ad, sut, w = (float(x) for x in (sys.argv[3:8] if len(sys.argv) > 7 else (0, 105, 1, 14, 180))); sut, w = int(sut), int(w); h = w * 16 // 9
r = sp.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-to', str(t1), '-i', v, '-vf', f'fps={1/ad},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout; F = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3).copy()
for i, f in enumerate(F): cv2.putText(f, f'{t0 + i * ad - .5:.1f}', (4, 16), 0, .45, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(f, f'{t0 + i * ad - .5:.1f}', (4, 16), 0, .45, (255, 255, 255), 1, cv2.LINE_AA)
sat = [np.hstack([F[j] if j < len(F) else np.zeros((h, w, 3), np.uint8) for j in range(i, i + sut)]) for i in range(0, len(F), sut)]
for k in range(0, len(sat), 3): cv2.imwrite(f'{on}_{k//3}.jpg', np.vstack(sat[k:k + 3]), [cv2.IMWRITE_JPEG_QUALITY, 88])
print(len(F), 'kare', len(sat), 'satır')
