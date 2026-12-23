# kapak_yazi.py — kapanış fotoğrafındaki kapaklara doğru yazıyı perspektif ve ışıkla oturtur.
# kullanım: python3 kapak_yazi.py GIRDI CIKTI isler.json
# isler.json: [{"resim": "hat_kuran_tek.png", "dortgen": [[x,y] sol-üst, sağ-üst, sağ-alt, sol-alt], "renk": [246,244,238]},
#              {"yazi": "Lem'alar", "dortgen": [...], "renk": [214,176,104], "dondur": 90}, ...]
#   dortgen : yazının sığacağı bölgenin fotoğraftaki dört köşesi (kapağın perspektifinde)
#   temizle : true ise bölgedeki eski (bozuk) yazı önce silinir (kapağın ışık yüzeyi + deri dokusu); ince süsleme bölgenin dışında kalmalı
#   alfa    : mürekkep/yaldız örtücülüğü (0–1, varsayılan 0.92) · bulanik: fotoğrafın netliğine uydurma (piksel, varsayılan 0.7)
# Yazı kapağın düşük frekanslı ışığını ve deri dokusunun bir kısmını alır; düz yapıştırılmış görünmez.
import sys, json, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

KLAS = os.path.dirname(os.path.abspath(__file__))
girdi, cikti, is_yol = sys.argv[1:4]
foto = np.asarray(Image.open(girdi).convert('RGB')).astype(np.float32)
H, W = foto.shape[:2]

def yazi_maskesi(metin, dondur=0, boy=360):
    f = ImageFont.truetype(os.path.join(KLAS, 'fonts', 'CormorantGaramond-600Italic.ttf'), boy)
    x0, _, x1, _ = f.getbbox(metin); _, y0, _, y1 = f.getbbox("Şlâf")      # yükseklik sabit: bütün sırtlarda aynı harf boyu
    im = Image.new('L', (x1 - x0 + 40, y1 - y0 + 40), 0)
    ImageDraw.Draw(im).text((20 - x0, 20 - y0), metin, font=f, fill=255)
    return np.asarray(im.rotate(dondur, expand=True))

def sigdir(mask, en, boy):
    """maskeyi en×boy bölgesine oranını bozmadan ortalar"""
    s = min(en / mask.shape[1], boy / mask.shape[0]); w, h = max(1, round(mask.shape[1] * s)), max(1, round(mask.shape[0] * s))
    k = cv2.resize(mask, (w, h), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    z = np.zeros((round(boy), round(en)), np.uint8); y, x = (z.shape[0] - h) // 2, (z.shape[1] - w) // 2
    z[y:y + h, x:x + w] = k; return z

def temizle(foto, bolge, esik):
    """bölgedeki eski yazıyı siler: kapağın ışığı ikinci dereceden yüzeyle (sağlam regresyon) kestirilir,
    yüzeyden sapan pikseller yüzey + kapağın kendi deri dokusuyla doldurulur"""
    ys, xs = np.nonzero(bolge); x = (xs - xs.mean()) / max(1, np.ptp(xs)); y = (ys - ys.mean()) / max(1, np.ptp(ys))
    A = np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], 1).astype(np.float64); v = foto[ys, xs].astype(np.float64)
    med = np.median(v, 0); uz = np.abs(v - med).sum(1); ic = uz <= np.percentile(uz, 60)      # başlangıç: orta tona en yakın %60
    for _ in range(8):
        k = np.linalg.lstsq(A[ic], v[ic], rcond=None)[0]; art = v - A @ k
        sg = 1.4826 * np.median(np.abs(art[ic]), 0) + 1.0; ic = (np.abs(art) < esik * sg).all(1)
    eski = np.zeros(bolge.shape, np.uint8); eski[ys, xs] = (~ic).astype(np.uint8) * 255
    eski = cv2.morphologyEx(eski, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))                  # tek tük deri gözenekleri yazı sayılmaz
    eski = cv2.dilate(eski, np.ones((9, 9), np.uint8)); eski[bolge == 0] = 0
    dolu = foto.copy(); temiz = np.nonzero(eski[ys, xs] == 0)[0]; hedef = np.nonzero(eski[ys, xs] > 0)[0]
    if len(hedef) == 0 or len(temiz) < 500: return foto
    # doku: hedef pikselin kaydırılmış komşusundaki (yazısız) artık; bulunamazsa 0
    ar = np.zeros_like(foto); gec = np.zeros(bolge.shape, bool); ar[ys[temiz], xs[temiz]] = art[temiz]; gec[ys[temiz], xs[temiz]] = True
    h, w = bolge.shape; doku = np.zeros((len(hedef), 3)); bos = np.ones(len(hedef), bool)
    for dy, dx in [(s1 * a, s2 * b) for a in range(0, 400, 23) for b in range(0, 700, 31) for s1 in (1, -1) for s2 in (1, -1)]:
        if not bos.any(): break
        yy = np.clip(ys[hedef] + dy, 0, h - 1); xx = np.clip(xs[hedef] + dx, 0, w - 1); u = bos & gec[yy, xx]
        doku[u] = ar[yy[u], xx[u]]; bos[u] = False
    dolu[ys[hedef], xs[hedef]] = A[hedef] @ k + doku
    al = cv2.GaussianBlur(eski.astype(np.float32) / 255, (0, 0), 1.2)[..., None]
    print(f'   temizlenen alan: bölgenin %{100 * len(hedef) / len(ys):.0f}')
    return foto * (1 - al) + dolu * al

for no, o in enumerate(json.load(open(is_yol, encoding='utf-8'))):
    d = np.float32(o['dortgen'])
    assert d.shape == (4, 2) and (d >= 0).all() and (d[:, 0] < W).all() and (d[:, 1] < H).all(), f'{no}: dörtgen fotoğrafın dışında'
    en = max(np.hypot(*(d[1] - d[0])), np.hypot(*(d[2] - d[3]))); boy = max(np.hypot(*(d[3] - d[0])), np.hypot(*(d[2] - d[1])))
    K = 4 if max(en, boy) < 700 else 2                                  # üst örnekleme: ince uçlar tırtıklanmasın
    m = np.asarray(Image.open(os.path.join(KLAS, o['resim'])).getchannel('A')) if 'resim' in o else yazi_maskesi(o['yazi'], o.get('dondur', 0))
    m = sigdir(m, en * K, boy * K)
    kay = np.float32([[0, 0], [m.shape[1], 0], [m.shape[1], m.shape[0]], [0, m.shape[0]]])
    m = cv2.GaussianBlur(m, (0, 0), K * 0.42)
    a = cv2.warpPerspective(m, cv2.getPerspectiveTransform(kay, d), (W, H), flags=cv2.INTER_AREA).astype(np.float32) / 255
    bul = o.get('bulanik', 0.7)
    if bul > 0: a = cv2.GaussianBlur(a, (0, 0), bul)
    bolge = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(bolge, np.int32(np.round(d)), 255)
    if o.get('temizle'):
        foto = temizle(foto, bolge, o.get('esik', 3.0))
    L = foto @ np.float32([0.2126, 0.7152, 0.0722])
    genis = cv2.GaussianBlur(L, (0, 0), max(6, min(en, boy) * 0.12)); ort = float(np.median(genis[bolge > 0]))
    isik = np.clip(genis / max(ort, 1), 0.55, 1.6)                       # kapağın üstündeki ışık geçişi
    doku = np.clip(1 + 0.45 * (L - cv2.GaussianBlur(L, (0, 0), 3)) / max(ort, 20), 0.8, 1.2)
    murekkep = np.float32(o.get('renk', [246, 244, 238]))[None, None] * (isik * doku * o.get('parlaklik', 0.94))[..., None]
    al = (a * o.get('alfa', 0.92))[..., None]
    foto = foto * (1 - al) + np.clip(murekkep, 0, 255) * al
    print(f'{no}: {o.get("resim") or o.get("yazi")} → {en:.0f}×{boy:.0f} px, kapak ışığı {ort:.0f}')
Image.fromarray(np.clip(foto + 0.5, 0, 255).astype(np.uint8)).save(cikti)
print('yazıldı', cikti)
