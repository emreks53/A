# 7. sahne: sahne boyunca hiçbir baş başka birinin gövdesine/başına, hiçbir gül bir sarığa ya da yüze değmesin
import numpy as np, skia, sahneler as S
sh = S.sahne7(); izi = S.basizi(sh)
def P(p): q = skia.Path(); q.moveTo(*p[0]); [q.lineTo(*a) for a in p[1:]]; q.close(); return q
BAS = [(-32, -262), (-20, -292), (4, -302), (30, -292), (39, -270), (41, -240), (38, -212), (10, -206), (-12, -215), (-26, -232)]
GOV = [(-26, -212), (20, -212), (39, -180), (36, -160), (72, -163), (71, -81), (54, -81), (36, -110), (38, -80), (60, -62), (92, -46), (108, -25), (104, 0), (-56, 0), (-39, -109), (-37, -170)]
def yol(D, x, y, s, yon, nok, t):
    o = []
    for a, b in nok: o.append(sh.ekran(D, x + (-yon) * a * s, y + b * s, t))
    return P(o)
def alan(a, b):
    o = skia.Op(a, b, skia.PathOp.kIntersect_PathOp)
    if o is None or o.isEmpty(): return 0
    r = o.computeTightBounds(); return r.width() * r.height()
def gor(p): b = p.getBounds(); return b.right() > 0 and b.left() < 1080 and b.top() < 1920
kotu = {}
for t in np.arange(45.2, 54.27, 0.3).tolist() + [54.24]:
    B = [(i, yol(*m, BAS, t)) for i, m in enumerate(sh.saf)]; G_ = [(i, yol(*m, GOV, t)) for i, m in enumerate(sh.saf)]
    B = [q for q in B if gor(q[1])]; G_ = [q for q in G_ if gor(q[1])]
    for i, p in B:
        for j, q in G_ + B:
            if i != j and alan(p, q) > 6: k = ('baş', i, 'adam', j); kotu.setdefault(k, []).append((round(t, 2), round(alan(p, q))))
    for g, (D, x, y, s, d_, sd, cv, ta) in enumerate(sh.obek7):
        if t < ta + 0.3: continue
        m = sh.matris(D, t)[0]; y0 = sh.ekran(D, x, y, t); q_ = skia.Path(); q_.addRect(skia.Rect(y0[0] - 1.6 * s * m, y0[1] - 0.9 * s * m, y0[0] + 1.6 * s * m, y0[1]))      # yapraklar
        d = skia.Path(); [d.addCircle(*sh.ekran(D, x + hx, y + hy, t), r_ * m) for hx, hy, r_ in izi.basi('gul', s, d_, sd, 1.0, cv)]                                           # başlar
        for i, p in B:
            if alan(p, d) > 0 or alan(p, q_) > 0: kotu.setdefault(('gül', g, 'baş', i), []).append((round(t, 2), 1))
        for i, p in G_:
            if alan(p, d) + alan(p, q_) > 8: kotu.setdefault(('gül', g, 'gövde', i), []).append((round(t, 2), round(alan(p, d) + alan(p, q_))))
for k, v in kotu.items(): print(k, len(v), v[:2], v[-1])
print('toplam', len(kotu), '| adam', len(sh.saf), '| gül', len(sh.guller))
for t in (45.2, 46.4, 53.6, 54.07):
    L = []
    for m in sh.saf:
        b = yol(*m, GOV, t).getBounds()
        if b.left() < 0 < b.right() or b.left() < 1080 < b.right(): L.append((m[0], round(b.left()), round(b.right())))
    print(t, 'kenarda kesilen:', L, '| adam sayısı', sum(gor(yol(*m, BAS, t)) for m in sh.saf), '| z', round(sh.kamera(t)[2], 3))
