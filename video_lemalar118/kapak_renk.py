# kapak_renk.py — kapanış fotoğrafında kapak renklerini ölçer; hedeften uzaksa yalnız o kapağı hedef tona yaklaştırır.
# ölçüm : python3 kapak_renk.py GIRDI isler.json
# düzelt: python3 kapak_renk.py GIRDI isler.json --cikti CIKTI
# isler.json: [{"ad": "Kur'an", "cokgen": [[x, y], …], "hedef": "#144173", "guc": 1.0}, …]  (Risale ciltleri #D68661)
# Kapağın orta tonu, yaldız ve beyaz işlemeler ayıklanarak bulunur. Boyama çarpanla yapılır (doğrusal ışıkta hedef / orta ton): gölge, parlama, deri dokusu kalır;
# yaldız, beyaz hat ve sayfalar renk uzaklığıyla dışarıda bırakılır.
import sys, json, argparse, numpy as np, cv2
p = argparse.ArgumentParser(); p.add_argument('girdi'); p.add_argument('isler'); p.add_argument('--cikti'); A = p.parse_args()
im = cv2.imread(A.girdi, cv2.IMREAD_COLOR); assert im is not None, A.girdi
im = im[..., ::-1].astype(np.float32) / 255; H, W = im.shape[:2]
dogr = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)
lab = lambda c: cv2.cvtColor(np.asarray(c, np.float32).reshape(-1, 1, 3), cv2.COLOR_RGB2Lab).reshape(-1, 3)
hexe = lambda c: '#' + ''.join(f'{int(round(float(v) * 255)):02X}' for v in np.clip(c, 0, 1))
def orta_ton(piksel):
    """kapağın orta tonu: en kalabalık renk kümesinin (a, b) çevresi, sonra o kümenin ortanca rengi"""
    L = lab(piksel); h, xe, ye = np.histogram2d(L[:, 1], L[:, 2], bins=44, range=[[-88, 88], [-88, 88]]); h = cv2.GaussianBlur(h.astype(np.float32), (3, 3), 0)
    i, j = np.unravel_index(int(h.argmax()), h.shape); m = np.array([(xe[i] + xe[i + 1]) / 2, (ye[j] + ye[j + 1]) / 2])
    for _ in range(6):
        s = np.hypot(L[:, 1] - m[0], L[:, 2] - m[1]) < 13; m = np.median(L[s, 1:], 0)
    return np.median(piksel[s], 0), float(s.mean())
son = im.copy()
for q in json.load(open(A.isler, encoding='utf-8')):
    hedef = np.array([int(q['hedef'][i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    M = np.zeros((H, W), np.uint8); cv2.fillPoly(M, [np.round(np.float32(q['cokgen']) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); ic = M > 200
    c0, pay = orta_ton(son[ic]); fark = lambda c: float(np.linalg.norm(lab(c)[0] - lab(hedef)[0]))
    print(f"{q.get('ad', '?')}: orta ton {hexe(c0)} | hedef {q['hedef']} | ΔE {fark(c0):.1f} | kapağın %{pay * 100:.0f}'i bu tonda", end='')
    if A.cikti:
        l0, L = lab(c0)[0], cv2.cvtColor(son, cv2.COLOR_RGB2Lab); kr = np.hypot(l0[1], l0[2])
        olc = np.clip(L[..., 0] / max(1.0, l0[0]), 0.35, 1.6)                                # gölgede renk doygunluğu azalır, ışıkta artar: aynı kapak sayılır
        u = np.hypot(L[..., 1] - l0[1] * olc, L[..., 2] - l0[2] * olc); w = 1 - np.clip((u - 12) / 14, 0, 1)
        w *= 1 - np.clip((L[..., 0] - (l0[0] + 34)) / 14, 0, 1)                              # beyaz hat ve sayfa kenarı
        w = cv2.GaussianBlur(w * w * (3 - 2 * w), (0, 0), 0.8) * (cv2.GaussianBlur(M, (0, 0), 1.0) / 255.0) * float(q.get('guc', 1.0))
        carp = np.clip(dogr(hedef) / np.maximum(dogr(c0), 1e-3), 0.05, 12.0); son = np.clip(srgb(dogr(son) * np.exp(w[..., None] * np.log(carp))), 0, 1).astype(np.float32)
        c1, _ = orta_ton(son[ic]); print(f' → {hexe(c1)} ΔE {fark(c1):.1f}', end='')
    print()
if A.cikti: cv2.imwrite(A.cikti, np.round(son[..., ::-1] * 255).astype(np.uint8)); print('yazıldı', A.cikti)
