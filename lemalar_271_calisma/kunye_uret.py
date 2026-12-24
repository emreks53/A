# Künye satırlarını (metin aynı) verilen boy ve gölgeyle yeniden üretir. Fotoğrafa dokunulmaz; yazı ayrı katmandır.
import numpy as np, json, os, yazi
def uret(boylar, golge, klasor='yazi', on='kunye'):
    metin = [s for s, _ in yazi.KUNYE]; isler = [dict(id=f'k{i}', html=yazi.html_satir(yazi.tipografik(s)), size=b, weight=yazi.KALINLIK, top=150) for i, (s, b) in enumerate(zip(metin, boylar))] + [dict(id='m_x', html='x', size=80, weight=yazi.KALINLIK, top=150), dict(id='m_H', html='H', size=80, weight=yazi.KALINLIK, top=150)]
    R = yazi.chromium_bas(isler); xh, ch = yazi.metrikler(R); c_em = (xh + ch) / 4; sat = []; eski = yazi.GOLGE; yazi.GOLGE = golge
    for i, (s, b) in enumerate(zip(metin, boylar)):
        a2, t2, _ = R[f'k{i}']; tuval = np.zeros((600 * yazi.SS, yazi.FW * yazi.SS), np.float32); yazi.yerlestir(tuval, a2, t2, 300); g = yazi.indir(tuval); P, A = yazi.golgele(g); r = np.where(A.max(axis=1) > .5 / 255)[0]; y0, y1 = int(r[0]), int(r[-1]) + 1
        yazi.png_yaz(os.path.join(klasor, f'{on}_{i + 1}.png'), P[y0:y1], A[y0:y1]); sat.append(dict(dosya=f'{klasor}/{on}_{i + 1}.png', metin=s, boy_px=b, png_w=yazi.FW, png_h=y1 - y0, merkez_y=round(300 - c_em * b - y0, 2), taban_y=round(300 - y0, 2)))
    yazi.GOLGE = eski; return sat
if __name__ == '__main__':
    import cv2, itertools
    s = cv2.imread('../kap/kaynak.png'); f0 = cv2.resize(s, (1080, 1919), interpolation=cv2.INTER_LANCZOS4); f0 = np.vstack([f0, f0[-1:]])[..., ::-1].astype(np.float32) / 255
    os.makedirs('yazi_dene', exist_ok=True); G1 = ((2.5, .80), (16., .70)); G2 = ((2.5, .88), (15., .82)); D = []
    for ad, boy, ys, G in (('A', (96, 68, 68, 68), (634, 748, 834, 920), G1), ('B', (92, 64, 64, 64), (690, 792, 866, 940), G1), ('C', (92, 64, 64, 64), (690, 792, 866, 940), G2), ('D', (88, 60, 60, 60), (722, 816, 884, 952), G2)):
        sat = uret(boy, G, 'yazi_dene', ad); f = f0.copy()
        for q, y in zip(sat, ys): P, A, x0, y0 = yazi._sprite_oku(q['dosya']); yf = y + y0 - q['merkez_y']; f = yazi._bas(f, (P, A, x0, int(np.floor(yf))), 1.0, yf - np.floor(yf))
        D.append((f[560:1040, 60:1020].clip(0, 1) * 255).astype(np.uint8)[..., ::-1])
    cv2.imwrite('cizimler/kunye_sec.png', np.vstack([np.hstack(D[:2]), np.hstack(D[2:])]))
