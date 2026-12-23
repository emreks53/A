# PLAN E (44.9–59.9): "Sonra manevî çok rızık ve nimetler isteyen insaniyeti sana verdiğinden âlem-i mülk ve melekût gibi
# geniş bir sofra-i nimet, o mide-i insaniyetin önüne ve aklın eli yetişecek nisbette sana açmıştır."
# Fikir: gece, aynı tepe. Adam diz çökmüş, elinde kitap (kapak #D68661, sayfalarda yazı yok), yanında pirinç fener.
# Fener yanar, kitap açılır (insaniyetin manevî rızkı). Kamera geri çekilip hafifçe yükselir: adam küçülür ama tepede, kadrajda
# kalır; önünde yıldızlı âlem ve vadi (köy ışıkları, ırmak) bir sofra gibi serilir — gök kadrajın büyük kısmını kaplar, ama odak
# adamın önüne açılan âlemdir (kamera göğe dönmez). Sonra adama geri yaklaşır: fenerin sıcak ışık dairesi tepenin üstünde
# genişler ve bir sınırda durur (aklın eli yetişecek nisbette); dairenin içinde çiçek ve meyveler görünür; adam sayfa çevirir.
# Edep: gök âlem-i mülktür (Allah'a işaret değil): yukarıdan inen ışık, ışın, takımyıldız çizgisi, hale yok. Samanyolu üst gökte
# sönük bir yay; uçları ufka ve kadraj üst kenarına değmez, hiçbir an gökten yere inen şerit gibi okunmaz. Yıldızlar yuvarlak
# tane noktaları, pırıltı yavaş ve flaşsız. Ay küçük dolunay, ışıması çok dar; adamın başının arkasına hiçbir an gelmez.
# Fenerin ışığı yalnız fenerin çevresinde ve yerde; yukarı doğru ışın yok. Kitapta yazı yok. Hilal + yıldız birleşimi yok.
# Alt bölüm: ekran uzayında çok katmanlı yakın ön plan (kamera yükselirken aşağı kayıp çıkar, inerken döner; saydamlık geçişi yok)
# ve tepenin yakın yamacı (d=1); rüzgâr esintisi ot uçlarının açılması ve eğilmesiyle görünür.
import math, os, json, numpy as np, cv2
from PIL import Image
from lib import *
import lib
from engine import Node, Camera, Shot, draw_node, blit, mT, mS, mR
from scenery import grass_img, flower_img, fruit_img, cloud_img

T0, T1 = 44.9, 59.9
KF = 1.5                      # figür/kitap çizim çözünürlüğü
MAN = (460.0, 1000.0)         # adamın kökü (diz-kalça tabanı), dünya
FIG_S = 1.05                  # figür ölçeği (figure.py biriminde)
LAMP = (712.0, 1010.0)        # fener tabanı (dünya)
POOL_C = (700.0, 1012.0)      # ışık dairesinin merkezi (yerde)
POOL_RX, POOL_RY = 300.0, 66.0  # dairenin son sınırı (perspektifte elips); son karede bütünüyle güvenli alanda
POOL_R0 = 0.36                # fener yanınca ilk küçük daire (oran)

T_LAMP, T_BOOK, T_RISE, T_DESC, T_POOL, T_PAGE = 45.7, 46.8, 47.9, 54.6, 55.7, 58.9
T_WIDE, T_MED = 51.0, 57.6    # kamera yolculuklarının bitişi
T_BLOOM = (57.7, 58.05, 58.4)

EVENTS = [
    (44.9, 'cut', 'gece, aynı tepe: adam diz çökmüş, elinde kapalı kitap (kapak #D68661), önünde sofra bezi, üstünde sönük pirinç fener; üstte yıldızlar'),
    (45.7, 'main', 'fener yanar: sıcak ışıma yalnız fenerin çevresinde, yerde küçük bir daire'),
    (46.8, 'main', 'adam kitabı açar (kapak elle çevrilir)'),
    (47.9, 'camera', 'kamera geri çekilip hafifçe yükselir: adam küçülür ama tepede kalır; önünde yıldızlı âlem ve vadi serilir (47.9-51.0)'),
    (54.6, 'camera', '"önüne": kamera adama ve fenere geri yaklaşır (54.6-57.6)'),
    (55.7, 'main', 'aklın eli yetişecek nisbette: fenerin ışık dairesi tepede genişler ve bir sınırda durur (55.7-57.0)'),
    (57.7, 'group', 'bezin üstünde meyveler, çevresinde çiçekler görünür (57.7 nar ve çiçekler, 58.05 kayısı ve fidanda nar, 58.4 üzüm ve çiçekler)'),
    (58.9, 'main', 'adam sayfa çevirir'),
]
SFX = [(45.7, 'glow', 0.32), (46.8, 'paper', 0.34), (47.9, 'whoosh_soft', 0.46),
       (54.6, 'whoosh_soft', 0.42), (55.7, 'glow', 0.3), (57.7, 'pop_soft', 0.3), (58.05, 'pop_soft', 0.27),
       (58.4, 'pop_soft', 0.27), (58.9, 'paper', 0.3)]

# ------------------------------------------------------------------ renkler (yerel genişletme; C'ye 'e_' önekiyle eklenir)
def mixc(a, b, k):
    a = C[a] if isinstance(a, str) else a; b = C[b] if isinstance(b, str) else b
    return (a * (1 - k) + b * k).astype(np.float32)
_LOC = dict(
    bookc=hx('#D68661'), brass=hx('#D9A441'), ember=hx('#FFD58A'), flame=hx('#FFF3D6'), madder=hx('#A8473A'),
)
_LOC['bookd'] = mixc(_LOC['bookc'], 'wood2', 0.5)
_LOC['bookl'] = mixc(_LOC['bookc'], 'peach', 0.45)
_LOC['brassd'] = mixc(_LOC['brass'], 'wood2', 0.55)
_LOC['brassdd'] = mixc('wood2', 'deep', 0.45)
_LOC['beard'] = mixc('hair', 'wood', 0.42)           # gecede sakal kömür karası değil, koyu kahve okunsun
_LOC['moon'] = mixc('lav', 'sky', 0.45)               # ay ışığı kenar tanesi (serin)
_LOC['moonhi'] = mixc('lav', 'ivory', 0.5)
_LOC['sky0'] = mixc('deep', 'night', 0.35)            # gök tepe
_LOC['sky1'] = mixc('night', 'indigo', 0.28)          # gök orta
_LOC['skyh'] = mixc('indigo', 'lav', 0.32)            # ufuk ışıması
_LOC['mtnf'] = mixc('night', 'indigo', 0.62)          # uzak dağ
_LOC['mtnn'] = mixc('deep', 'night', 0.55)            # yakın dağ
_LOC['land'] = mixc('deep', 'petrol', 0.3)
_LOC['land2'] = mixc('night', 'petrol', 0.45)
_LOC['fieldA'] = mixc('night', 'leaf2', 0.30)
_LOC['fieldB'] = mixc('deep', 'petrol', 0.45)
_LOC['fieldC'] = mixc('night', 'petrol', 0.30)
_LOC['fieldD'] = mixc('deep', 'leaf2', 0.40)
_LOC['grass'] = mixc('petrol', 'deep', 0.38)
_LOC['grassL'] = mixc('leaf2', 'night', 0.3)          # ay ışığında ot
_LOC['grassM'] = mixc('leaf2', 'lav', 0.38)           # ay ışığında ot ucu (parlak)
_LOC['grassD'] = mixc('deep', 'petrol', 0.25)
_LOC['litg'] = mixc('emerald', 'mustard', 0.38)       # fener ışığında ot
_LOC['litg2'] = mixc('leaf2', 'mustard', 0.3)
_LOC['warm'] = mixc('mustard', 'gold', 0.5)
_LOC['window'] = hx('#FFCF6E')
_LOC['glass'] = mixc('night', 'indigo', 0.5)
_LOC['cloud'] = mixc('night', 'indigo', 0.55)
for _k, _v in _LOC.items(): C['e_' + _k] = _v
def col(c): return C[c] if isinstance(c, str) else c
def cn(n): return 'e_' + n

# ------------------------------------------------------------------ küçük yardımcılar
def sway(amp, per, ph=0.0):
    return lambda t: amp * math.sin(2 * math.pi * t / per + ph)

def K(f, k):
    return lambda d, s: f(d, s * k)

def layers_paint(h, w, base, layers, ox=0, oy=0, soft=0.45):
    """S-033: düz taban + yoğunluk alanlarına göre tane katmanları. layers: [(renk, yoğunluk, tohum)]"""
    out = np.empty((h, w, 3), np.float32); out[:] = col(base)
    for c, dens, sd in layers:
        m = noise(h, w, sd, ox, oy) < dens
        out[m] = col(c)
    if soft: out = cv2.GaussianBlur(out, (0, 0), soft)
    return out

def stamp(dst, img, x, y, ax=0.5, ay=1.0):
    a = img if isinstance(img, np.ndarray) else np.asarray(img, np.float32) / 255.0
    h, w = a.shape[:2]
    over(dst, a, int(round(x - w * ax)), int(round(y - h * ay)))

def to_arr(img): return np.asarray(img, np.float32) / 255.0

def fbm(h, w, scale, seed, octaves=3):
    """düşük frekanslı yumuşak gürültü (0..1)"""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        s = scale / (2 ** o)
        gh, gw = max(2, int(h / s) + 3), max(2, int(w / s) + 3)
        g = rng.random((gh, gw)).astype(np.float32)
        up = cv2.resize(g, (int(gw * s), int(gh * s)), interpolation=cv2.INTER_CUBIC)[:h, :w]
        out += up * amp; tot += amp; amp *= 0.5
    out /= tot
    return np.clip((out - out.mean()) / (out.std() * 3.2 + 1e-6) + 0.5, 0, 1)

def tone_dir(A, L, r):
    """biçimin siluetinden yüzey normali; L=(x sağ, y aşağı, z bakan) ışık yönü"""
    L = np.array(L, np.float32); L /= np.linalg.norm(L)
    ks = int(r * 2) | 1
    B = cv2.GaussianBlur(A, (ks, ks), r / 2.2)
    gy, gx = np.gradient(B)
    nx, ny = -gx * r * 2.2, -gy * r * 2.2
    nn = np.sqrt(nx * nx + ny * ny + 1)
    t = (nx * L[0] + ny * L[1] + L[2]) / nn
    return np.clip((t - 0.2) / 0.8, 0, 1)

def rim(arr, color, width, dens, seed, dirx=1.0, diry=-0.8, alpha_only=False):
    """ışığa bakan kenarda taneli renk bandı (dir: ışığın geldiği yön)"""
    A = arr[..., 3]; h, w = A.shape
    nrm = math.hypot(dirx, diry); dx, dy = dirx / nrm * width, diry / nrm * width
    sh = cv2.warpAffine(A, np.float32([[1, 0, -dx], [0, 1, -dy]]), (w, h), borderValue=0)
    band = cv2.GaussianBlur(np.clip(A - sh, 0, 1), (0, 0), 0.7)
    m = (noise_raw(h, w, seed % 4, seed) < band * dens) & (A > 0.5)
    out = arr.copy()
    out[m, :3] = col(color)
    return out

NIGHT_M = np.array([0.48, 0.53, 0.70], np.float32)
def night_grade(arr, k=1.0):
    out = arr.copy()
    rgb = arr[..., :3]
    lum = (rgb * np.array([0.3, 0.55, 0.15], np.float32)).sum(-1, keepdims=True)
    g = np.clip((rgb * 0.55 + lum * 0.45) * NIGHT_M + C['night'] * 0.16, 0, 1)
    out[..., :3] = arr[..., :3] * (1 - k) + g * k
    return out

WARM_M = np.array([1.20, 0.98, 0.70], np.float32)
def lit_color(rgb):
    """fener ışığı rengi: mavi kumaş griye değil sıcak leylak-mercana döner (Kurzgesagt gece dili)"""
    return np.clip(rgb * 0.62 + C['coral'] * 0.24 + C['e_ember'] * 0.14, 0, 1)
def lit_overlay(day, L=(0.78, 0.42, 0.42), r=10, lo=0.32, hi=0.92, strength=1.0, seed=5, rim_w=2.4, rim_d=0.8, base=0.0, yfall=0.0):
    """fener ışığı kaplaması: gündüz renkleri sıcak tonla, ışığa bakan yüzlerde tane yoğunluğuyla; kenarda kor tanesi"""
    A = day[..., 3]; h, w = A.shape
    t = tone_dir(A, L, r)
    dens = np.clip(smooth(lo, hi, t) * strength + base, 0, 1)
    yf = np.ones((h, 1), np.float32)
    if yfall:
        ys = np.nonzero(A.max(1) > 0.5)[0]
        yy = (np.arange(h, dtype=np.float32)[:, None] - ys.min()) / max(1, ys.max() - ys.min())
        yf = smooth(yfall, 1.0, yy) ** 0.8
    dens = dens * yf
    m = (noise_raw(h, w, (seed + 1) % 4, seed * 3 + 11) < dens) & (A > 0.5)
    out = np.zeros_like(day)
    out[..., :3] = lit_color(day[..., :3])
    out[..., 3] = m.astype(np.float32) * A
    # en kenarda kor/altın tane (sıcak ışığın imzası)
    Ln = np.array(L[:2], np.float32); Ln /= np.linalg.norm(Ln)
    sh = cv2.warpAffine(A, np.float32([[1, 0, -Ln[0] * rim_w], [0, 1, -Ln[1] * rim_w]]), (w, h), borderValue=0)
    band = cv2.GaussianBlur(np.clip(A - sh, 0, 1), (0, 0), 0.6)
    m2 = (noise_raw(h, w, (seed + 2) % 4, seed * 5 + 3) < band * rim_d * min(1.0, strength * 1.2) * yf) & (A > 0.5)
    out[m2, :3] = C['e_ember']; out[m2, 3] = A[m2]
    out[..., :3] = cv2.GaussianBlur(out[..., :3], (0, 0), 0.35)
    return out

# ------------------------------------------------------------------ figür: KANONİK (figure.build_parts; BRIEF 3. tur A) + gece renk notu
# Biçim, oran ve renk figure.py'nin aynısıdır (üst kol 62, ön kol 50, el yenin ARKASINDA, sakal/yen/kuşak, arkada iki çıplak
# ayak tabanı). Burada yalnız sahnenin ışığı eklenir: ay ışığı (gece tonu + serin kenar tanesi) ve fenerin sıcak kaplaması.
# Oturuş gövdesi (sitbody) kuşağın üst kenarından ikiye ayrılır: kucak (kuşak dahil, sabit) ve gövde (kuşak üstünde döner: eğilme,
# nefes). Dikiş kuşağın üst kenarında kalır, dönme merkezi kuşağın ortası.
import figure as FIG
L_UP, L_FORE = FIG.UARM_L, FIG.FARM_L            # 62, 50 (kanonik)
SIT_ANC = (85.0, 288.0)                           # sitbody yerelinde kök (diz-kalça tabanı); figure.py: boyun (85,30), body_y -258
TP = (86.0, 120.0)                                # gövdenin dönme merkezi (sitbody yerelinde; kuşak üst kenarının ortası)
BELT = [(40, 122), (132, 118), (132, 131.5), (40, 135.5)]      # figure.py sitbody kuşağı (yalnız maske için)
_BEARD = path([((56, 49), (59, 48), (62, 48), (64.5, 49)), ((64.5, 49), (64, 58), (64.5, 66), (66.5, 73)),
               ((66.5, 73), (70, 80), (76, 85), (82, 87.5)), ((82, 87.5), (86, 89.5), (91, 89.5), (94.5, 91)),
               ((94.5, 91), (97.5, 97), (96.5, 105), (89.5, 111)), ((89.5, 111), (81, 116.5), (68, 116.5), (58, 111.5)),
               ((58, 111.5), (50, 105), (46, 93), (47, 82)), ((47, 82), (49, 74), (53, 62), (56, 49))])   # figure.py sakal (maske)

def _arr(im): return np.asarray(im.convert('RGBA'), np.float32) / 255.0

def _day_parts(k=KF):
    """figure.build_parts'ın gündüz parçaları (rim yok: kenar ışığı gece notunda ay ışığıyla eklenir) + E'nin bölme/maske ekleri"""
    CP = FIG.build_parts(k=k, rim=None)
    P_ = {n: (_arr(CP[n][0]), tuple(CP[n][1])) for n in ('head', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far',
                                                          'hand_far', 'lid')}
    full, _ = _arr(CP['sitbody'][0]), CP['sitbody'][1]
    h, w = full.shape[:2]
    P_['belt_mask'] = mask_from(K(poly(BELT), k), h, w)
    s9 = mask_from(K(poly(FIG.sole_poly('near')), k), h, w); s0 = mask_from(K(poly(FIG.sole_poly('far')), k), h, w)
    out = 1 - mask_from(K(poly(FIG.sit_poly()), k), h, w)                          # topuklar cübbenin altında (cübbe üstte çizilir)
    s9 = s9 * out; s0 = s0 * out
    P_['feet_mask'] = np.maximum(s9, s0)
    P_['sole_back'] = np.clip(s0 - s9, 0, 1)                                        # uzak ayağın görünen kısmı
    rim9 = np.clip(cv2.dilate(s9, np.ones((int(2.2 * k) | 1,) * 2, np.uint8)) - s9, 0, 1)
    P_['sole_seam'] = rim9 * s0                                                     # iki ayak arasındaki temas çizgisi
    P_['beard_mask'] = mask_from(K(many(poly(_BEARD), poly(FIG.nape_poly())), k), *P_['head'][0].shape[:2])     # sakal + ense saçı
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k
    belt_top = 122.0 - 4.0 * (xx - 40.0) / 92.0
    lap_m = smooth(-0.6, 0.6, yy - belt_top)                       # kucak: kuşak ve altı
    ext = 10.0 + 22.0 * np.clip((xx - 40.0) / 92.0, 0, 1)          # gövde kuşağın altına uzanır (dönünce dikişte boşluk kalmaz)
    tor_m = 1 - smooth(-0.6, 0.6, yy - belt_top - ext)
    lap = full.copy(); lap[..., 3] *= lap_m
    tor = full.copy(); tor[..., 3] *= tor_m
    P_['lap'] = (lap, (SIT_ANC[0] * k, SIT_ANC[1] * k))
    P_['torso'] = (tor, (TP[0] * k, TP[1] * k))
    return P_

# fener ışığının her parçaya göre şiddeti ve yönü (x sağ, y aşağı, z bakan): fener adamın sağ önünde, aşağıda
LITCFG = {'head': dict(L=(0.80, 0.50, 0.33), r=9, strength=0.62, lo=0.40, rim_d=0.6),
          'torso': dict(L=(0.85, 0.40, 0.35), r=12, strength=0.7, lo=0.48, rim_d=0.75, yfall=0.3),
          'lap': dict(L=(0.82, 0.05, 0.4), r=9, strength=0.85, lo=0.55, rim_d=0.9),
          'uarm_near': dict(L=(0.75, 0.35, 0.45), r=9, strength=0.6, lo=0.42, rim_d=0.45),
          'farm_near': dict(L=(0.55, 0.6, 0.5), r=8, strength=0.6, lo=0.45, rim_d=0.45),
          'hand_near': dict(L=(0.5, 0.5, 0.7), r=5, strength=1.0, lo=0.05, base=0.45),
          'uarm_far': dict(L=(0.8, 0.3, 0.3), r=9, strength=0.35, lo=0.45, rim_d=0.4),
          'farm_far': dict(L=(0.7, 0.4, 0.4), r=8, strength=0.55, lo=0.38, rim_d=0.5),
          'hand_far': dict(L=(0.7, 0.4, 0.5), r=5, strength=0.7, lo=0.25, base=0.1),
          'lid': dict(L=(0.6, 0.5, 0.6), r=3, strength=0.5, lo=0.3)}
FIG_NAMES = ['head', 'lap', 'torso', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'lid']
FIG_TAG = 'e_kfig'                                 # kanonik figürün E önbelleği (eski e_fig_* silindi)

_FP = None
def fig_parts():
    """(gece, fener kaplaması, çapa) — e_kfig_*_n.png / e_kfig_*_l.png olarak önbellekte"""
    global _FP
    if _FP is not None: return _FP
    p = os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_meta.json')
    have = os.path.exists(p) and all(os.path.exists(os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_{n}_{v}.png')) for n in FIG_NAMES for v in 'nl')
    if have:
        meta = json.load(open(p))
        if set(meta) == set(FIG_NAMES):
            _FP = {n: (Image.open(os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_{n}_n.png')).copy(),
                       Image.open(os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_{n}_l.png')).copy(), tuple(meta[n])) for n in FIG_NAMES}
            return _FP
    D = _day_parts()
    _FP = {}; meta = {}
    for i, n in enumerate(FIG_NAMES):
        day, anc = D[n]
        if n == 'head':
            nt = night_grade(day, 0.8)
            bm = D['beard_mask'][..., None] * (day[..., 3:4] > 0.5)      # sakal gecede kömür karası değil, koyu kahve okunsun
            nb = night_grade(day, 0.5)
            nt[..., :3] = nt[..., :3] * (1 - bm) + nb[..., :3] * bm
            nt = rim(nt, cn('moon'), width=2.4 * KF, dens=0.62, seed=40 + i, dirx=0.75, diry=-1.0)
            nt = rim(nt, cn('moonhi'), width=1.4 * KF, dens=0.45, seed=60, dirx=0.4, diry=-1.0)
        else:
            far = n.endswith('far')
            nt = night_grade(day, 0.62 if n == 'hand_near' else (0.8 if n == 'hand_far' else 1.0))
            if n in ('lap', 'torso'):          # kuşak belirgin teal kalsın (gece tonlu)
                bm = D['belt_mask'][..., None] * (day[..., 3:4] > 0.5)
                nb = night_grade(day, 0.42)
                nb[..., :3] = np.clip(nb[..., :3] * 0.9 + C['teal'] * 0.06, 0, 1)
                nt[..., :3] = nt[..., :3] * (1 - bm) + nb[..., :3] * bm
                fm = D['feet_mask'][..., None] * (day[..., 3:4] > 0.5)          # çıplak ayak: el gibi hafif gece işlemi (ten okunsun)
                nf = night_grade(day, 0.6)
                nt[..., :3] = nt[..., :3] * (1 - fm) + nf[..., :3] * fm
                # iki taban ayrı okunsun (renk notu; biçim kanonik): arkadaki taban gölgede, aralarında ince koyu temas çizgisi
                sb = D['sole_back'][..., None] * (day[..., 3:4] > 0.5)
                nt[..., :3] = nt[..., :3] * (1 - sb * 0.38) + sb * 0.38 * mixc('wood', 'night', 0.35)
                hh_, ww_ = day.shape[:2]
                ss = ((noise_raw(hh_, ww_, 2, 97) < D['sole_seam'] * 0.85) & (day[..., 3] > 0.5)).astype(np.float32)[..., None]   # taneli temas gölgesi
                nt[..., :3] = nt[..., :3] * (1 - ss * 0.7) + ss * 0.7 * mixc('wood2', 'deep', 0.5)
            nt = rim(nt, cn('moon'), width=2.4 * KF, dens=0.35 if far else 0.62, seed=40 + i, dirx=0.75, diry=-1.0)
        cfg = dict(LITCFG[n]); cfg['r'] = cfg['r'] * KF
        lt = lit_overlay(day, seed=70 + i, rim_w=2.2 * KF, **cfg)
        im_n, im_l = rgba_img(nt), rgba_img(lt)
        im_n.save(os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_{n}_n.png')); im_l.save(os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_{n}_l.png'))
        meta[n] = list(map(float, anc)); _FP[n] = (im_n, im_l, tuple(anc))
    json.dump(meta, open(p, 'w'))
    return _FP

# iskelet (figure.py birimi; kök = diz-kalça tabanı). Gövde TP etrafında döner; omuz figure.SHOULDER, dirsek ELBOW, bilek WRIST.
HIP = np.array([TP[0] - SIT_ANC[0], TP[1] - SIT_ANC[1]])                    # (1, -168)
SH_LOC = np.array([FIG.SHOULDER[0] - TP[0], FIG.SHOULDER[1] - TP[1]])      # dönme merkezinden omuza (gövde yerel)
def _rot(v, a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])
def shoulder(lean, breath=1.0):
    return HIP + _rot(SH_LOC * np.array([1, breath]), lean)
def ik2(sh, target, L1=L_UP, L2=L_FORE, elbow_down=True):
    dx, dy = target[0] - sh[0], target[1] - sh[1]
    d = max(1e-3, min(math.hypot(dx, dy), L1 + L2 - 0.5))
    av = math.degrees(math.atan2(-dx, dy))
    al = math.degrees(math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)))
    be = math.degrees(math.acos(clamp((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1)))
    best = None
    for sgn in (1, -1):
        a1 = av + sgn * al
        a2 = a1 - sgn * (180 - be)
        ey = sh[1] + L1 * math.cos(math.radians(a1))
        if best is None or (ey > best[0]) == elbow_down: best = (ey, a1, a2)
    return best[1], best[2]
def arm_angles(lean, br, target):
    a1, a2 = ik2(shoulder(lean, br), target)
    return a1 - lean, a2 - a1

# ------------------------------------------------------------------ kitap (3/4 üstten görünüş; kapak #D68661, altın ince çerçeve; sayfalarda yazı yok)
# Kitap gerçek ölçüsünde (BKS: sırt ~ yüz boyu) ve okuyucuya doğru eğik tutulur; açık sayfalar krem, oluk gölgeli.
BK_O = np.array([62.0, -200.0])   # sırtın alt ucu (kök koordinatı, figure.py birimi): kanonik kısa kollarla göğüs-karın önünde
BK_ROT = -28.0                    # kitabın uzak ucu (dizlere doğru) yukarı kalkık: okuyana doğru eğik
BL, BW, BTH = 80.0, 54.0, 7.0     # sırt uzunluğu, sayfa genişliği, sayfa bloğu kalınlığı
EL_Y, EL_Z, SH_Z = 0.90, 0.46, 0.36      # hafif 3/4: sayfa kavisleri ve oluk okunur
def bproj(x, y, z):
    """kitap yerel 3B (x sırt boyunca, y yukarı, z kameraya) -> kitap düzlemi 2B (sağ, aşağı)"""
    return (x + SH_Z * z, -y * EL_Y + z * EL_Z)
BKS = 0.86                        # kitabın çizim ölçeği: kanonik kısa kollarla gerçek kitap ölçüsü (sırt ~ yüz boyu, 20x14 cm)
def bk_world(x, y, z):
    u, v = bproj(x, y, z)
    return BK_O + _rot(np.array([u, v]) * BKS, BK_ROT)

BK_PAD = (30.0, 66.0)             # sprite içinde (0,0,0) noktasının yeri (figure birimi)
def _book_sheet():
    return Sheet(int((BL + 62) * KF), int(104 * KF))

def _bpoly(pts3):
    return [((bproj(*p)[0] + BK_PAD[0]) * KF, (bproj(*p)[1] + BK_PAD[1]) * KF) for p in pts3]

def _page_surface(zsign, y0, n=26, lift=6.5):
    """sayfa yüzeyi (martı kanadı): oluktan dik kalkar, dışa doğru yayılıp hafifçe iner; zsign +1 yakın yarı, -1 uzak yarı"""
    zs = np.linspace(0, BW, n)
    ys = y0 + lift * (1 - np.exp(-zs / 6.0)) * (1 - 0.2 * (zs / BW) ** 2)
    return zs * zsign, ys

def book_img(state, ph=0.0, lit=True):
    """state: 'closed' | 'opening' (ph 0..1) | 'open' | 'turn' (ph 0..1). Gündüz renkleriyle çizilir, sonra gece/sıcak işlenir."""
    s = _book_sheet()
    cov_t = lambda A, xa, ya: np.clip(tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.8 + 0.2, 0, 1)
    page_t = lambda A, xa, ya: np.clip(0.6 + 0.4 * tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])), 0, 1)
    def quad(x0, x1, z0, z1, y):
        return _bpoly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
    def cover_flat(zsign, y=0.0, d=1.8, frame=False, m=1.8):
        z1 = (BW + m) * zsign
        s.shape(poly(_bpoly([(-m, y - d, 0), (BL + m, y - d, 0), (BL + m, y - d, z1), (-m, y - d, z1)])), cn('bookd'), tone=None)
        s.shape(poly(quad(-m, BL + m, 0, z1, y)), cn('bookc'), tone=cov_t, sh=cn('bookd'), hi=cn('bookl'), seed=301, sh_rng=(0.4, 1.0), hi_amt=0.45)
        if frame:   # ön kapakta ince altın çerçeve (Risale cildi), yazı yok
            zz = lambda f: f * zsign
            s.shape(poly(quad(4.5, BL - 4.5, zz(4.5), zz(BW - 3.0), y + 0.01)), 'gold', tone=None, sh='mustard', sh_rng=(0.0, 1.6), seed=309)
            s.shape(poly(quad(6.0, BL - 6.0, zz(6.0), zz(BW - 4.5), y + 0.02)), cn('bookc'), tone=cov_t, sh=cn('bookd'), hi=cn('bookl'), seed=301,
                    sh_rng=(0.4, 1.0), hi_amt=0.45)
    def block(zsign, th, near_lit=True):
        zz = BW * zsign
        if zsign > 0:   # yakın kenar yüzü: sayfa demeti (3-4 ince çizgi)
            side = _bpoly([(0, 0.3, zz), (BL, 0.3, zz), (BL, th, zz), (0, th, zz)])
            s.shape(poly(side), 'sand', tone=lambda A, xa, ya: np.full_like(A, 0.62), sh='peach', hi='cream', seed=302, sh_rng=(0.3, 0.9), hi_amt=0.4)
            for f in (0.24, 0.48, 0.72):
                yj = 0.3 + (th - 0.3) * f
                ln = _bpoly([(0.8, yj, zz + 0.01), (BL - 0.8, yj, zz + 0.01), (BL - 0.8, yj + 0.32, zz + 0.01), (0.8, yj + 0.32, zz + 0.01)])
                s.shape(poly(ln), mixc('peach', 'sand', 0.3), tone=None)
        zs, ys = _page_surface(zsign, th)
        end = [(BL, 0.3, 0), (BL, 0.3, zz)] + [(BL, ys[i], zs[i]) for i in range(len(zs) - 1, -1, -1)]
        s.shape(poly(_bpoly(end)), 'sand', tone=lambda A, xa, ya: np.full_like(A, 0.45), sh='peach', seed=303)
        top = [(0, ys[i], zs[i]) for i in range(len(zs))] + [(BL, ys[i], zs[i]) for i in range(len(zs) - 1, -1, -1)]
        # ton: oluğa doğru tane yoğunluğuyla gölge; yakın (sağ-alt) sayfa fenere bakar, daha açık
        g0 = np.array(_bpoly([(0, th, 0)])[0]); g1 = np.array(_bpoly([(BL, th, 0)])[0]); e0 = np.array(_bpoly([(0, ys[-1], zs[-1])])[0])
        gd = (g1 - g0) / np.linalg.norm(g1 - g0); gn = np.array([-gd[1], gd[0]]); wpx = abs(np.dot(e0 - g0, gn)) + 1e-3
        base_t = 1.0 if (zsign > 0) == near_lit else 0.8
        def pt(A, xa, ya, base_t=base_t):
            hh, ww = A.shape
            yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
            dn = np.abs((xx + xa - g0[0]) * gn[0] + (yy + ya - g0[1]) * gn[1]) / wpx
            along = ((xx + xa - g0[0]) * gd[0] + (yy + ya - g0[1]) * gd[1]) / np.linalg.norm(g1 - g0)
            return np.clip((0.3 + 0.7 * smooth(0.0, 0.5, dn)) * base_t - 0.08 * smooth(0.85, 1.0, dn) + 0.06 * (1 - along), 0, 1)
        s.shape(poly(_bpoly(top)), 'ivory', tone=pt, sh='sand', sh2='peach', hi='ivory', seed=304 + (zsign > 0), sh_rng=(0.3, 0.8), sh2_rng=(0.55, 0.95))
        # oluk: iki sayfanın buluştuğu koyu V çizgisi
        gl = _bpoly([(0, th - 0.2, 0), (BL, th - 0.2, 0), (BL, ys[1], zs[1] * 0.6), (0, ys[1], zs[1] * 0.6)])
        s.shape(poly(gl), 'sand', tone=None, sh='peach', sh2=cn('bookd'), sh_rng=(0.0, 0.8), sh2_rng=(0.0, 2.5), seed=306)
    def leaf(theta, y0, front, back, seed, curl=0.0, thick=0.0, frame=False):
        """sırt ekseninde theta (0: yakına yatık, pi: uzağa yatık) açısında dönen yaprak/kapak; curl: uç geride kalır"""
        n = 16; pts_a, pts_b = [], []
        zc = yc = 0.0
        ext = 1.8 if thick else 0.0
        for i in range(n + 1):
            pts_a.append((-ext, y0 + yc, zc)); pts_b.append((BL + ext, y0 + yc, zc))
            th_ = theta - curl * (i / n) * math.sin(theta) * 0.9
            step = (BW + ext) / n
            zc += step * math.cos(th_); yc += step * math.sin(th_)
        outline = _bpoly(pts_a + pts_b[::-1])
        mid = theta - curl * 0.5 * math.sin(theta) * 0.9
        facing = math.cos(mid) * EL_Y + math.sin(mid) * EL_Z
        if facing >= 0:
            if front == cn('bookc'):
                s.shape(poly(outline), front, tone=cov_t, sh=cn('bookd'), hi=cn('bookl'), seed=seed, sh_rng=(0.4, 1.0), hi_amt=0.45)
                if frame and theta < 1.2:   # dönen ön kapağın altın çerçevesi (yatıkken)
                    fr = [];
                    for (x_, z_) in ((4.5, 4.5), (BL - 4.5, 4.5), (BL - 4.5, BW - 3.0), (4.5, BW - 3.0)):
                        fr.append((x_, y0 + z_ * math.sin(theta), z_ * math.cos(theta)))
                    fi = [];
                    for (x_, z_) in ((6.0, 6.0), (BL - 6.0, 6.0), (BL - 6.0, BW - 4.5), (6.0, BW - 4.5)):
                        fi.append((x_, y0 + z_ * math.sin(theta), z_ * math.cos(theta)))
                    s.shape(poly(_bpoly(fr)), 'gold', tone=None, sh='mustard', sh_rng=(0.0, 1.6), seed=309)
                    s.shape(poly(_bpoly(fi)), front, tone=cov_t, sh=cn('bookd'), hi=cn('bookl'), seed=seed, sh_rng=(0.4, 1.0), hi_amt=0.45)
            else:
                s.shape(poly(outline), front, tone=page_t, sh='cream', sh2='sand', hi='ivory', seed=seed, sh_rng=(0.35, 1.0), sh2_rng=(0.82, 1.0))
        else:
            s.shape(poly(outline), back, tone=page_t, sh='sand', sh2='peach', seed=seed + 1, sh_rng=(0.45, 1.0), sh2_rng=(0.8, 1.0))
    def endcap(h):      # kapalı kitabın sol ucu (sırt kapağının ucu): sayfa bloğu ile iki kapak arasında boşluk kalmaz
        s.shape(poly(_bpoly([(-1.8, -1.8, 0), (-1.8, -1.8, BW + 1.8), (-1.8, h, BW + 1.8), (-1.8, h, 0)])), cn('bookd'), tone=None)
    if state == 'closed':
        endcap(BTH + 0.8)
        cover_flat(+1, 0.0)
        block(+1, BTH)
        leaf(0.0, BTH + 0.8, cn('bookc'), 'cream', 310, thick=1, frame=True)
    elif state == 'opening':
        endcap(BTH * (1 - smooth(0.3, 0.6, ph)))
        cover_flat(+1, 0.0)
        th = math.pi * ease(ph)
        if th > math.pi / 2:      # kapak uzağa geçti: uzak yarı arkada kalır, önce çizilir
            cover_flat(-1, 0.0)
            block(+1, BTH)
            leaf(th, BTH + 0.4, cn('bookc'), 'cream', 310, thick=1, frame=True)
        else:
            block(+1, BTH)
            leaf(th, BTH + 0.8, cn('bookc'), 'cream', 310, thick=1, frame=True)
    elif state == 'open':      # mercan kapak sayfaların çevresinde pay bırakır (uçlarda ve kenarda görünür)
        cover_flat(-1, 0.0, m=3.2); block(-1, 3.0)
        cover_flat(+1, 0.0, m=3.2); block(+1, BTH - 0.8)
    elif state == 'turn':
        cover_flat(-1, 0.0, m=3.2); block(-1, 3.0 + 0.4 * ease(ph))
        cover_flat(+1, 0.0, m=3.2); block(+1, BTH - 0.8)
        th = math.pi * ease(ph)
        leaf(th, BTH + 0.2 if th < 1.6 else 3.4, 'ivory', 'cream', 320, curl=0.55)
    a = s.a.copy()
    if lit:
        a[..., :3] = np.clip(a[..., :3] * np.array([1.05, 0.97, 0.86], np.float32) + C['e_ember'] * 0.03, 0, 1)
        a = rim(a, cn('ember'), width=1.8 * KF, dens=0.55, seed=330, dirx=0.8, diry=0.5)
    else:
        a = night_grade(a, 0.85)
        a = rim(a, cn('moon'), width=2.0 * KF, dens=0.55, seed=331, dirx=0.7, diry=-1.0)
    return a

N_OPEN, N_TURN = 18, 20
_BK = {}
def book_sprites():
    if _BK: return _BK
    def mk(name, state, ph, lit):
        return cached(name, lambda: rgba_img(book_img(state, ph, lit)))
    _BK['closed_n'] = mk('e_book_closed_n', 'closed', 0, False)
    _BK['closed_l'] = mk('e_book_closed_l', 'closed', 0, True)
    _BK['open'] = mk('e_book_open', 'open', 0, True)
    _BK['opening'] = [mk(f'e_book_op{i:02d}', 'opening', (i + 0.5) / N_OPEN, True) for i in range(N_OPEN)]
    _BK['turn'] = [mk(f'e_book_tu{i:02d}', 'turn', (i + 0.5) / N_TURN, True) for i in range(N_TURN)]
    return _BK

T_OPEN_D, T_TURN_D = 0.62, 0.66
def book_state(t):
    if t < T_BOOK: return 'closed', None
    if t < T_BOOK + T_OPEN_D:
        i = min(N_OPEN - 1, int((t - T_BOOK) / T_OPEN_D * N_OPEN)); return 'opening', i
    if T_PAGE <= t < T_PAGE + T_TURN_D:
        i = min(N_TURN - 1, int((t - T_PAGE) / T_TURN_D * N_TURN)); return 'turn', i
    return 'open', None

def book_node():
    B = book_sprites()
    anc = (BK_PAD[0] * KF, BK_PAD[1] * KF)
    def pick(t, lit):
        st, i = book_state(t)
        if st == 'closed': return B['closed_l' if lit else 'closed_n']
        if st == 'opening': return B['opening'][i]
        if st == 'turn': return B['turn'][i]
        return B['open']
    imgs = {}
    def hook_for(lit):
        def h(canvas, M, t, a):
            img = pick(t, lit)
            aa = a * (min(1.0, lamp(t)) if lit else 1.0)
            if not lit and book_state(t)[0] != 'closed': return
            if lit and book_state(t)[0] == 'closed' and lamp(t) <= 0.002: return
            if aa <= 0.002: return
            nd = imgs.get(id(img))
            if nd is None:
                nd = Node(img); imgs[id(img)] = nd
            blit(canvas, nd, M @ mT(-anc[0], -anc[1]), aa)
        return h
    pos = tuple(BK_O * KF)
    return Node(None, pos=pos, rot=BK_ROT, scale=BKS, children=[Node(None, hook=hook_for(False)), Node(None, hook=hook_for(True))], name='book')

# ------------------------------------------------------------------ fener (pirinç, camlı; içinde mum)
LW = 64.0                      # fener genişliği (dünya)
def lamp(t):
    """fenerin yanma şiddeti 0..1 (+ yumuşak titreşim)"""
    if t < T_LAMP: return 0.0
    u = ease_out((t - T_LAMP) / 0.38)
    return u * flick(t)

def flick(t):
    return 1.0 + 0.035 * math.sin(t * 7.3) + 0.025 * math.sin(t * 11.9 + 1.3) + 0.02 * math.sin(t * 17.3 + 0.4)

def _lantern(lit, k=2.5):
    """pirinç fener: taban, altıgen cam gövde (3 yüz görünür), kubbe, halka. lit: cam ışıklı."""
    w, h = int(90 * k), int(150 * k)
    s = Sheet(w, h)
    cx, by = 45 * k, 146 * k
    def P(pts): return [(cx + x * k, by - y * k) for x, y in pts]
    brass_t = lambda A, xa, ya: np.clip(tone_lin(A.shape[0], A.shape[1], (A.shape[1] * 0.85, 0), (A.shape[1] * 0.1, A.shape[0])) * 1.1, 0, 1)
    # taban: basamaklı ayak
    s.shape(poly(P([(-24, 0), (24, 0), (21, 6), (-21, 6)])), cn('brassd'), tone=brass_t, sh=cn('brassdd'), hi=cn('brass'), seed=401, sh_rng=(0.3, 0.9))
    s.shape(poly(P([(-20, 6), (20, 6), (18, 11), (-18, 11)])), cn('brass'), tone=brass_t, sh=cn('brassd'), hi='cream', seed=402, sh_rng=(0.4, 1.0), hi_amt=0.4)
    # cam gövde (altıgen prizma: ön orta yüz + iki yan yüz, yan yüzler daralmış)
    gy0, gy1 = 12, 72
    faces = [(-21, -9), (-9, 9), (9, 21)]
    glow = C['e_ember'] if lit else C['e_glass']
    for i, (xa, xb) in enumerate(faces):
        q = P([(xa + 1.2, gy0), (xb - 1.2, gy0), (xb - 1.2, gy1), (xa + 1.2, gy1)])
        if lit:
            # cam: kenarlarda kehribar, ortada (mumun çevresinde) açık; yan yüzler daha koyu
            cxp = (cx + (xa + xb) / 2 * k)
            def tf(A, xa_, ya_, cxp=cxp, i=i):
                hh, ww = A.shape
                yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
                d = np.hypot((xx + xa_ - cx) / (16 * k), (yy + ya_ - (by - 26 * k)) / (30 * k))
                return np.clip(1.05 - d * 0.75 - (0.28 if i != 1 else 0.0), 0, 1)
            s.shape(poly(q), cn('warm'), tone=tf, sh='mustard', sh2=cn('brassd'), hi=cn('ember'), seed=410 + i, sh_rng=(0.35, 0.95), sh2_rng=(0.72, 1.0),
                    hi_rng=(0.35, 0.9), hi_amt=0.95)
        else:
            tf = lambda A, xa_, ya_: np.clip(tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])), 0, 1)
            s.shape(poly(q), cn('glass'), tone=tf, sh='deep', hi='lav', seed=410 + i, sh_rng=(0.4, 1.0), hi_rng=(0.75, 1.0), hi_amt=0.35)
    if not lit:
        # mum (sönük): cama yansıma şeridi
        s.shape(poly(P([(-3.5, 13), (3.5, 13), (3.5, 34), (-3.5, 34)])), 'sand', tone=None, sh='lav', seed=420, sh_rng=(0.0, 1.0))
        s.shape(poly(P([(4, 24), (6.5, 24), (12, 66), (9.5, 66)])), 'lav', tone=None)
    else:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((xx - cx) / (11 * k), (yy - (by - 40 * k)) / (19 * k))
        inside = (np.abs(xx - cx) < 20 * k) & (yy > by - gy1 * k) & (yy < by - gy0 * k)
        for c_, dens, sd in ((cn('ember'), np.clip(1.15 - d, 0, 1) ** 1.2, 421), (cn('flame'), np.clip(1 - d * 1.35, 0, 1) ** 1.1, 422)):
            m = (noise_raw(h, w, sd % 4, sd) < dens) & inside
            s.a[m, :3] = col(c_)
        s.shape(poly(P([(-3.5, 13), (3.5, 13), (3.5, 33), (-3.5, 33)])), 'ivory', tone=None, sh='cream', seed=420, sh_rng=(0.0, 1.0))
    # çerçeve çubukları (köşeler) ve yatay bantlar
    for x in (-21, -9, 9, 21):
        q = P([(x - 1.4, gy0), (x + 1.4, gy0), (x + 1.4, gy1), (x - 1.4, gy1)])
        s.shape(poly(q), cn('brassdd'), tone=None, sh='deep', seed=430, sh_rng=(0.0, 1.0))
    for y0_, y1_ in ((gy0 - 1.5, gy0 + 1.5), (gy1 - 1.5, gy1 + 2.0)):
        q = P([(-22.5, y0_), (22.5, y0_), (22.5, y1_), (-22.5, y1_)])
        s.shape(poly(q), cn('brass'), tone=brass_t, sh=cn('brassd'), hi='cream', seed=431, sh_rng=(0.2, 0.9), hi_amt=0.3)
    # kubbe çatı (delikli), tepe ve halka
    dome = P([(-23, gy1 + 2)] + [(23 * math.cos(a), gy1 + 2 + 20 * math.sin(a) ** 0.85) for a in np.linspace(0, math.pi, 30)] + [(23, gy1 + 2)])
    dome = P([(23 * math.cos(a), gy1 + 2 + 21 * math.sin(a) ** 0.9) for a in np.linspace(0, math.pi, 36)])
    s.shape(poly(dome), cn('brass'), tk=dict(r=9 * k), sh=cn('brassd'), sh2=cn('brassdd'), hi='cream', seed=440, sh_rng=(0.3, 0.95), hi_amt=0.6)
    for j, (dx_, dy_) in enumerate([(-11, 8), (0, 10), (11, 8), (-5.5, 15), (5.5, 15)]):
        q = P([(dx_ - 1.5, gy1 + 2 + dy_ - 1.7), (dx_ + 1.5, gy1 + 2 + dy_ - 1.7), (dx_ + 1.5, gy1 + 2 + dy_ + 1.7), (dx_ - 1.5, gy1 + 2 + dy_ + 1.7)])
        s.shape(poly(q), cn('ember') if lit else cn('brassdd'), tone=None)
    s.shape(poly(P([(-3, gy1 + 22), (3, gy1 + 22), (2, gy1 + 30), (-2, gy1 + 30)])), cn('brass'), tone=brass_t, sh=cn('brassd'), seed=445)
    ring = P([(9 * math.cos(a), gy1 + 38 + 8 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)])
    inner = P([(6 * math.cos(a), gy1 + 38 + 5.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)])
    A_r = mask_from(poly(ring), h, w) - mask_from(poly(inner), h, w)
    over(s.a, grain_paint(np.clip(A_r, 0, 1), cn('brass'), t=tone_auto(np.clip(A_r, 0, 1), r=3 * k), sh=cn('brassd'), hi='cream', seed=446), 0, 0)
    a = s.a.copy()
    if lit:
        a = rim(a, cn('flame'), width=1.2 * k, dens=0.35, seed=450, dirx=0.0, diry=1.0)
    else:
        a = night_grade(a, 0.65)
        a = rim(a, cn('moon'), width=2.2 * k, dens=0.7, seed=451, dirx=0.8, diry=-1.0)
    return rgba_img(a)

def _flame(k=3):
    w, h = int(16 * k), int(30 * k)
    s = Sheet(w, h); cx, by = w / 2, h - 2 * k
    fl = path([((cx, by), (cx - 7 * k, by - 4 * k), (cx - 5 * k, by - 15 * k), (cx, by - 26 * k)),
               ((cx, by - 26 * k), (cx + 5 * k, by - 15 * k), (cx + 7 * k, by - 4 * k), (cx, by))])
    s.shape(poly(fl), cn('ember'), tone=lambda A, xa, ya: tone_rad(A.shape[0], A.shape[1], (A.shape[1] / 2, A.shape[0] * 0.72), 0, A.shape[0] * 0.75),
            sh='mustard', hi=cn('flame'), seed=460, sh_rng=(0.45, 1.0), hi_rng=(0.4, 1.0), hi_amt=1.0)
    s.shape(ellipse(cx, by - 5 * k, 2.4 * k, 4.2 * k), cn('flame'), tone=None)
    return s.img()

def _halo(r, seed=470):
    """fenerin çevresinde sıcak ışıma: kısa yarıçaplı, yoğun tane degradesi (ışınsız; havada tek tek dağılan tane yok)"""
    w = int(r * 2 + 6); h = int(r * 2 + 6)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx - w / 2) / r, (yy - h / 2) / (r * 0.92))
    out = np.zeros((h, w, 4), np.float32)
    for c_, dens, sd in ((cn('warm'), smooth(1.0, 0.45, d) ** 1.4 * 0.62, seed), (cn('ember'), smooth(0.72, 0.2, d) ** 1.3 * 0.7, seed + 1),
                         (cn('flame'), smooth(0.4, 0.05, d) ** 1.2 * 0.7, seed + 2)):
        m = noise_raw(h, w, sd % 4, sd) < dens
        out[m, :3] = col(c_); out[m, 3] = 1.0
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.35) * smooth(1.0, 0.8, d)
    return rgba_img(out)

# ------------------------------------------------------------------ figür kurulumu ve poz
BLINKS = [45.25, 49.2, 53.0, 56.25, 59.45]
def kneel_figure(pose_fn, pos, depth=1.0):
    """diz çökmüş adam (profil, sağa bakar), elinde kitap. kök = diz-kalça tabanı. Her parçanın üstünde fener kaplaması."""
    P_ = fig_parts(); k = KF
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    lit_a = lambda t: min(1.0, lamp(t))
    def part(pname, kids=(), **kw):
        n_, l_, anc = P_[pname]
        return Node(n_, anchor=anc, children=[Node(l_, alpha=lit_a)] + list(kids), **kw)
    tanc = P_['torso'][2]
    hipk = tuple(HIP * k)
    br = lambda t: pose_fn(t).get('breath', 1.0)
    def tgroup(img_part=None, kids=()):
        if img_part is None:
            return Node(None, anchor=tanc, pos=hipk, rot=g('lean'), sy=br, children=list(kids))
        return part(img_part, kids, pos=hipk, rot=g('lean'), sy=br)
    shoulder_px = (FIG.SHOULDER[0] * k, FIG.SHOULDER[1] * k)
    fpiv = P_['farm_near'][2]                      # ön kol pivotu (30,10)*k
    wrist = ((FIG.WRIST[0]) * k - fpiv[0], (FIG.WRIST[1]) * k - fpiv[1])    # dirsekten bileğe (ön kol yerelinde)
    def arm(nm, ks, ke, kw):
        # kanonik: el yenin ARKASINDA (yarıya kadar yen ağzının içinde): önce el, sonra yen
        hand = part('hand_' + nm, pos=wrist, rot=g(kw))
        fa = Node(None, pos=(FIG.ELBOW[0] * k, FIG.ELBOW[1] * k), rot=g(ke), children=[hand, part('farm_' + nm, pos=(0, 0))])
        return part('uarm_' + nm, [fa], pos=shoulder_px, rot=g(ks))
    lid = part('lid', pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))
    head = part('head', [lid], pos=(86 * k, 22 * k), rot=g('head'), name='head')
    far = tgroup(None, [arm('far', 'sh_f', 'el_f', 'wr_f')])
    torso = tgroup('torso', [head])
    lap = part('lap', pos=(0, 0))
    near = tgroup(None, [arm('near', 'sh_n', 'el_n', 'wr_n')])
    return Node(None, pos=pos, scale=FIG_S / KF, depth=depth, children=[far, torso, lap, book_node(), near], name='man')

LEAN0, HEAD0 = 11.0, 14.0          # okuma eğilişi (gövde kuşaktan öne), baş kitaba eğik
U_GRAB, GRAB_OFF = 0.62, np.array([0.0, 4.0])   # kapak/sayfa ucunu tutan avuç noktası
def _edge_pt(theta, y0, u=0.62, curl=0.0):
    zc = yc = 0.0; n = 16
    for i in range(n):
        th_ = theta - curl * (i / n) * math.sin(theta) * 0.9
        zc += BW / n * math.cos(th_); yc += BW / n * math.sin(th_)
    return bk_world(BL * u, y0 + yc, zc)

# El hedefleri AVUÇ noktasıdır (elin yenden çıkan görünen ortası; bilekten el yönünde HAND_G): IK bileği el yönünde geri çekerek
# çözülür, böylece el kitaba gerçekten değer (kanonik kol: üst kol 62, ön kol 50).
HAND_G = 21.0
def _hdir(a):
    return np.array([-math.sin(math.radians(a)), math.cos(math.radians(a))])
def grip_angles(lean, br, G, wr):
    """avucun görünen ortası G'ye otursun: (omuz, dirsek) açıları"""
    sh = shoulder(lean, br)
    w = G - HAND_G * np.array([0.8, -0.6])
    for _ in range(5):
        a1, a2 = ik2(sh, w)
        w = G - HAND_G * _hdir(a2 + wr)
    a1, a2 = ik2(sh, w)
    return a1 - lean, a2 - a1

# yakın el: yakın sayfa kenarını tutar (başparmak sayfada, el kenarın üstünde); uzak el: kapalıyken sırtı, açıkken uzak kenarı
# arkadan tutar (parmaklar uzak sayfanın üstünden görünür). Uzak dirsek sırt çizgisini geçmez (gövdenin içinde kalır).
U_N, U_F = 0.25, 0.70
HOLD_N = bk_world(BL * U_N, 6.0, BW + 1.5)
HOLD_N_CL = bk_world(BL * U_N, BTH * 0.5, BW + 1.5)
HOLD_F_CLOSED = bk_world(BL * U_F, BTH + 1.0, 0.0) + np.array([0.0, -7.0])
HOLD_F_OPEN = bk_world(BL * U_F, 8.0, -BW) + np.array([1.0, -8.0])
WR_N, WR_F = -35.0, -6.0

def pose(t):
    br = 1 + 0.007 * math.sin(2 * math.pi * (t - T0) / 3.6)
    lean = LEAN0 + 0.9 * math.sin(2 * math.pi * (t - T0) / 6.4)
    # baş: kitaba eğik; fener yanınca hafifçe kalkıp fenere bakar, kitap açılırken yeniden eğilir; okurken çok hafif salınım
    look = ease((t - T_LAMP - 0.05) / 0.5) * (1 - ease((t - T_BOOK + 0.55) / 0.5))
    head = HEAD0 - 10.0 * look + 1.0 * math.sin(2 * math.pi * (t - T0) / 2.9) * (1 - look) - 0.12 * (lean - LEAN0)
    p = dict(breath=br, lean=lean, head=head)
    hn = HOLD_N_CL + (HOLD_N - HOLD_N_CL) * ease((t - T_BOOK - 0.4) / 0.5)
    tn = hn.copy()
    for (ts, dur, y0, curl, rel) in ((T_BOOK, T_OPEN_D, BTH + 0.8, 0.0, 0.62), (T_PAGE, T_TURN_D, BTH + 0.2, 0.55, 0.6)):
        a0 = ts - 0.32
        if a0 <= t < ts + dur + 0.5:
            grab = _edge_pt(0.0, y0, u=U_GRAB, curl=curl) + GRAB_OFF
            if t < ts:
                w = ease((t - a0) / 0.32); tn = hn + (grab - hn) * w
            else:
                ph = clamp((t - ts) / dur)
                th = math.pi * ease(min(ph, rel))
                follow = _edge_pt(th, y0, u=U_GRAB, curl=curl) + GRAB_OFF
                back = ease((t - ts - dur * rel) / 0.45)
                tn = follow + (hn - follow) * back
    tf = HOLD_F_CLOSED + (HOLD_F_OPEN - HOLD_F_CLOSED) * ease((t - T_BOOK - 0.25) / 0.4)
    p['wr_n'], p['wr_f'] = WR_N, WR_F
    p['sh_n'], p['el_n'] = grip_angles(lean, br, tn, WR_N)
    p['sh_f'], p['el_f'] = grip_angles(lean, br, tf, WR_F)
    return p

# ------------------------------------------------------------------ kamera
# Üç yol, adamın kökünün ekran konumu ve log yakınlaşmayla tanımlanır; yolculuklarla hız sürekliliği korunarak harmanlanır.
# A: adam + kitap + fener (yakın, itme %4.5/sn) -> B: geniş âlem (adam küçük ama tepede kadrajda; yavaş çekilme + sağa kayma:
# önüne açılan dünya) -> C: adam + ışık dairesi (orta, itme %4.2/sn). Kamera göğe dönmez: adam ve ufuk her an kadrajdadır.
def _anc(sx, sy, lz, ax=MAN[0], ay=MAN[1]):
    z = math.exp(lz)
    return (ax - (sx - 540) / z, ay - (sy - 960) / z, lz)
def _pA(t):
    u = t - T0; return _anc(420 - 40 * u, 1008 + 2 * u, math.log(1.40) + 0.065 * u)
def _pB(t):     # geniş: yavaş çekilme (%5/sn) + adam sola süzülür (önündeki âlem açılır)
    u = t - T_WIDE; return _anc(300 - 22 * u, 1040 + 2.0 * u, math.log(0.68) - 0.05 * u)
def _pC(t):     # orta: adam + ışık dairesi; sakin itme (%2.8/sn) + sağa yavaş kayma; son karede bütün grup güvenli alanda
    u = t - T_MED; return _anc(310 - 31 * u, 968 - 4 * u, math.log(1.06) + 0.028 * u)

def _cam_raw(t):
    w1 = cam_curve(t, T_RISE, T_WIDE - T_RISE)
    w2 = cam_curve(t, T_DESC, T_MED - T_DESC)
    a, b, c = _pA(t), _pB(t), _pC(t)
    return [lerp(lerp(x, y, w1), zz, w2) for x, y, zz in zip(a, b, c)]

def cam(t):
    x, y, lz = _cam_raw(t)
    return (x, y, math.exp(lz))

REF = tuple(map(float, cam(T0)[:2]))   # kameranın ilk merkezi (paralaks referansı)
TS = 52.2                              # geniş kompozisyonun (gök, dağ, vadi) tasarım anı

def s2w(d, sx, sy, t):
    """t anındaki kamerada ekran (sx,sy) noktasında görünen d derinlikli katmanın dünya noktası"""
    cx, cy, z = cam(t)
    ex = REF[0] + (cx - REF[0]) * d; ey = REF[1] + (cy - REF[1]) * d
    zd = z ** d
    return (ex + (sx - 540) / zd, ey + (sy - 960) / zd)

def w2s(d, wx, wy, t):
    cx, cy, z = cam(t)
    ex = REF[0] + (cx - REF[0]) * d; ey = REF[1] + (cy - REF[1]) * d
    zd = z ** d
    return (540 + zd * (wx - ex), 960 + zd * (wy - ey))

def vis_box(d, pad=60, sy0=0, sy1=1920):
    xs, ys = [], []
    for i in range(0, int((T1 - T0) * 10) + 1):
        t = T0 + i / 10
        for sx, sy in ((0, sy0), (1080, sy0), (0, sy1), (1080, sy1)):
            x, y = s2w(d, sx, sy, t); xs.append(x); ys.append(y)
    return (int(min(xs) - pad), int(min(ys) - pad), int(max(xs) + pad), int(max(ys) + pad))

def ref_map(d, tref, x0, y0, k, w, h):
    """katman tuvalinin piksel ızgarası -> tref anındaki ekran koordinatı (sx, sy dizileri)"""
    cx, cy, z = cam(tref)
    ex = REF[0] + (cx - REF[0]) * d; ey = REF[1] + (cy - REF[1]) * d; zd = z ** d
    wx = x0 + np.arange(w, dtype=np.float32) / k; wy = y0 + np.arange(h, dtype=np.float32) / k
    return 540 + zd * (wx - ex), 960 + zd * (wy - ey), zd

# ------------------------------------------------------------------ gök (d=D_SKY): gradyan, samanyolu, sönük yıldızlar — TS ekranında tasarlanır
D_SKY, D_CLOUD, D_MOON, D_MF, D_MN, D_VAL = 0.34, 0.40, 0.37, 0.43, 0.49, 0.62
SKY_K = 1.1
import hashlib
CAMKEY = hashlib.md5(repr([tuple(round(v, 3) for v in cam(T0 + i * 0.1)) for i in range(151)] + [TS]).encode()).hexdigest()[:6]
def ck(name): return f'{name}_{CAMKEY}'
SKY_BOX = vis_box(D_SKY, pad=40, sy1=1000)
# samanyolu: göğü çapraz, boydan boya geçen sönük, ince bant (TS ekranında soldan yukarı sağa). İki ucu da kadraj DIŞINDA biter;
# sol uçta ufkun ~260 px üstünde kalır (gökten yere inen şerit DEĞİL), bulutların üstünden ve ayın uzağından geçer; fener ve kitaptan sönük.
MOON_S = (960.0, 300.0)                                              # ay (TS ekranında), küçük; yakın planlarda kadraj dışında
MOON_R = 18
MW_P = ((-120.0, 505.0), (430.0, 215.0), (1200.0, -20.0))           # bandın ikinci derece Bezier merkez çizgisi (x(u) yaklaşık doğrusal)

def _mw_fields(SX, SY):
    (x0_, y0_), (x1_, y1_), (x2_, y2_) = MW_P
    u = np.clip((SX - x0_) / (x2_ - x0_), -0.15, 1.3)
    yc = (1 - u) ** 2 * y0_ + 2 * u * (1 - u) * y1_ + u * u * y2_
    dy = (2 * (1 - u) * (y1_ - y0_) + 2 * u * (y2_ - y1_)) / (x2_ - x0_)
    h, w = SX.shape
    f1 = fbm(h, w, 150, 11); f2 = fbm(h, w, 70, 12); f3 = fbm(h, w, 26, 13)
    across = (SY - yc) / np.sqrt(1 + dy * dy) + 40 * (fbm(h, w, 330, 14) - 0.5) + 18 * (f1 - 0.5)
    wd = 40 * (0.8 + 0.4 * f2)                                       # yarı genişlik: ince, hafif düzensiz
    ends = smooth(-0.14, 0.0, u)                                     # sol uç kadrajın solunda söner; sağ uç kadrajdan çıkar
    core = np.exp(-(across / wd) ** 2 * 1.4)
    D = (0.72 * core + 0.28 * np.exp(-(across / (wd * 2.0)) ** 2 * 1.4)) * ends * (0.62 + 0.5 * f1)
    # tek, yumuşak ve sönük toz yarığı: bandın içinde onunla birlikte akar (leke değil, hafif seyrelme)
    g = fbm(h, w, 120, 21)
    lane = np.exp(-((across / wd - 0.12 - 0.5 * (g - 0.5)) / 0.2) ** 2) * smooth(0.32, 0.62, g) * ends
    return D, core, lane, f3

def _sky_grid():
    x0, y0, x1, y1 = SKY_BOX; w, h = int((x1 - x0) * SKY_K), int((y1 - y0) * SKY_K)
    sx, sy, zd = ref_map(D_SKY, TS, x0, y0, SKY_K, w, h)
    SX = np.broadcast_to(sx[None, :], (h, w)).astype(np.float32); SY = np.broadcast_to(sy[:, None], (h, w)).astype(np.float32)
    return x0, y0, w, h, SX, SY

def _sky():
    x0, y0, w, h, SX, SY = _sky_grid()
    moon_d = np.hypot(SX - MOON_S[0], SY - MOON_S[1])
    L = [(cn('sky0'), smooth(160, -330, SY), 20),
         ('deep', smooth(-150, -430, SY) * 0.85, 21),
         ('indigo', smooth(560, 780, SY) * 0.5, 22),
         (cn('skyh'), smooth(640, 800, SY) * 0.6, 23),
         (cn('skyh'), smooth(70, 20, moon_d) ** 1.6 * 0.14, 25)]
    out = layers_paint(h, w, cn('sky1'), L, ox=x0, oy=y0)
    D, core, lane, f3 = _mw_fields(SX, SY)
    nl = 1 - 0.6 * lane
    for c_, dens, sd in ((cn('skyh'), np.clip(D * 0.50, 0, 1), 30), ('lav', np.clip(D ** 1.5 * 0.22 * nl, 0, 1), 31),
                         (mixc('lav', 'cream', 0.5), np.clip(D ** 2.4 * 0.10 * (0.4 + 0.6 * core) * (0.35 + 1.1 * f3) * nl, 0, 1), 32),
                         (cn('sky1'), np.clip(lane * 0.32, 0, 1), 35)):
        m = noise(h, w, sd, x0, y0) < dens
        out[m] = col(c_)
    out = cv2.GaussianBlur(out, (0, 0), 0.4)
    # sönük yıldızlar: samanyolunda biraz sık; ufka doğru seyrek
    rng = np.random.default_rng(91)
    n = int(w * h / 1000)
    xs = rng.random(n) * w; ys = rng.random(n) * h
    xi, yi = xs.astype(int), ys.astype(int)
    keep = rng.random(n) < (0.28 + 0.9 * D[yi, xi]) * smooth(820, 640, SY[yi, xi]) * (1 - smooth(70, 34, moon_d[yi, xi]))
    cols = [C['cream'], C['ivory'], C['lav'], C['sky'], C['peach']]
    for x, y, kk in zip(xi[keep], yi[keep], rng.random(int(keep.sum()))):
        c_ = cols[int(kk * 7) % 5]; b = 0.3 + 0.5 * (kk ** 2)
        out[y, x] = out[y, x] * (1 - b) + c_ * b
        if kk > 0.85 and x + 1 < w and y + 1 < h:
            for dy, dx in ((0, 1), (1, 0), (1, 1)):
                out[y + dy, x + dx] = out[y + dy, x + dx] * (1 - b * 0.5) + c_ * b * 0.5
    # bandın içinde sık, çok küçük yıldızlar (bandı leke değil yıldız kalabalığı olarak okutur)
    n = int(w * h / 260)
    xi, yi = (rng.random(n) * w).astype(int), (rng.random(n) * h).astype(int)
    keep = rng.random(n) < 0.75 * np.clip(D[yi, xi], 0, 1) ** 1.3 * (1 - 0.5 * lane[yi, xi])
    for x, y, kk in zip(xi[keep], yi[keep], rng.random(int(keep.sum()))):
        b = 0.28 + 0.42 * kk ** 2
        out[y, x] = out[y, x] * (1 - b) + cols[int(kk * 11) % 5] * b
        if kk > 0.9 and x + 1 < w: out[y, x + 1] = out[y, x + 1] * (1 - b * 0.5) + cols[0] * b * 0.5
    return rgba_img(np.dstack([out, np.ones((h, w), np.float32)]))

def _star(r, seed):
    w = int(r * 7 + 6)
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(xx - w / 2 + 0.5, yy - w / 2 + 0.5)
    out = np.zeros((w, w, 4), np.float32)
    halo = np.clip(1 - d / (r * 3.2), 0, 1) ** 2 * 0.35
    m = noise_raw(w, w, seed % 4, seed) < halo
    out[m, :3] = C['lav']; out[m, 3] = 0.8
    core = np.clip(1.25 - d / r, 0, 1)
    out[..., :3] = np.where(core[..., None] > 0, C['ivory'] * core[..., None] + C['cream'] * (1 - core[..., None]), out[..., :3])
    out[..., 3] = np.maximum(out[..., 3], np.clip(core * 1.6, 0, 1))
    return rgba_img(out)

def _moon(r=MOON_R, seed=520, k=4):
    """dolunay: tam daire (eliptik/yumurta biçimi yok), sakin; ay denizleri seyrek taneli, kenarı sağ üstten açık. k kat çözünürlük"""
    R = r * k; w = int(R * 2 + 8 * k); c = w / 2
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    A = mask_from(ellipse(c, c, R, R), w, w)
    rr = np.hypot(xx - c, yy - c) / R
    t = np.clip(0.78 - 0.32 * smooth(0.55, 1.0, rr) + 0.18 * ((xx - c) - (yy - c)) / (2 * R), 0, 1)
    lay = grain_paint(A, 'ivory', t=t, sh='cream', sh2='lav', hi='ivory', sh_rng=(0.25, 0.7), sh2_rng=(0.55, 0.95), seed=seed)
    f = cv2.GaussianBlur(fbm(w, w, 22 * k, seed), (0, 0), 3.0 * k)
    mare = smooth(0.5, 0.66, f) * A * smooth(0.92, 0.6, rr)
    lay[noise_raw(w, w, 1, seed) < mare * 0.45, :3] = C['cream']
    lay[noise_raw(w, w, 2, seed) < mare * 0.2, :3] = C['lav']
    lay[..., 3] = A
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.5 * k)
    return rgba_img(lay).resize((w // k, w // k), Image.LANCZOS)

def _moon_glow(r=MOON_R):
    """ayın çevresinde çok dar ve sönük ışıma (hale gibi baskın değil): yalnız diskin hemen çevresinde seyrek tane"""
    R = r * 1.7; w = int(R * 2 + 8)
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(xx - w / 2, yy - w / 2)
    out = np.zeros((w, w, 4), np.float32)
    m = (noise_raw(w, w, 2, 530) < np.clip(1 - (d - r) / (R - r), 0, 1) ** 2.0 * 0.3) & (d > r - 1)
    out[m, :3] = C['e_skyh']; out[m, 3] = 1
    return rgba_img(out)

def _ncloud(w, h, seed, n=None):
    """gece bulutu (S-033): farklı yarıçaplı, üst üste binen loblar; tabanı hafif dalgalı (düz levha yok). Üstü ay ışığında
    soluk leylak, altı koyu çivit; hafif saydam. Tuvalde her yandan pay vardır (kenar alfası 0)."""
    rng = np.random.default_rng(seed)
    pad = 14; W_, H_ = w + 2 * pad, h + 2 * pad
    n = n or int(rng.integers(3, 6))
    base = pad + h * 0.86
    xs = np.sort(pad + w * (0.14 + 0.72 * rng.random(n)))
    fs = []
    for i, x in enumerate(xs):
        mid = 1 - abs((x - pad) / w - 0.5) * 1.5
        r = h * (0.2 + 0.26 * max(0.15, mid) * (0.7 + 0.6 * rng.random()))
        fs.append(ellipse(x, base - r * (0.55 + 0.35 * rng.random()), r * (1.05 + 0.35 * rng.random()), r))
    fs.append(ellipse(pad + w * 0.5, base - h * 0.1, w * 0.42, h * 0.16))      # taban gövdesi (yumuşak, yassı elips)
    def draw(d, sc):
        for f in fs: f(d, sc)
    A = mask_from(draw, H_, W_)
    xx = np.arange(W_, dtype=np.float32)[None, :]; yy = np.arange(H_, dtype=np.float32)[:, None]
    wave = base + 2.2 * np.sin(xx / 17 + seed) + 1.4 * np.sin(xx / 7.3 + 2 * seed)
    A = A * smooth(wave + 0.8, wave - 0.8, yy)
    t = np.clip(1.05 - (yy - pad) / (h * 0.95), 0, 1) * 0.8 + 0.2 * (xx - pad) / w
    lay = grain_paint(A, mixc('indigo', 'lav', 0.12), t=np.clip(t, 0, 1), sh=cn('cloud'), sh2='night', hi='lav', sh_rng=(0.4, 0.95), sh2_rng=(0.78, 1.0),
                      hi_rng=(0.72, 1.0), hi_amt=0.5, seed=seed + 30)
    lay = rim(lay, mixc('lav', 'ivory', 0.2), width=2.0, dens=0.32, seed=seed, dirx=0.5, diry=-1.0)
    lay[..., 3] *= 0.82
    return rgba_img(lay)

# ------------------------------------------------------------------ dağlar (TS ekranında tasarlanır)
def _mtn_box(d, sy0, sy1):
    b = vis_box(d, pad=40)
    _, ya = s2w(d, 540, sy0, TS); _, yb = s2w(d, 540, sy1, TS)
    return (b[0], int(ya), b[2], int(yb))
MTN_BOX = {D_MF: _mtn_box(D_MF, 560, 840), D_MN: _mtn_box(D_MN, 640, 930)}

def _mtn(d, ridge_fn, colr, sh, lit, seed, haze=None):
    x0, y0, x1, y1 = MTN_BOX[d]; w, h = x1 - x0, y1 - y0
    sx, sy, zd = ref_map(d, TS, x0, y0, 1.0, w, h)
    ridge = ridge_fn(sx)
    SY = sy[:, None] * np.ones((1, w), np.float32)
    A = smooth(-0.6 / zd, 0.6 / zd, SY - ridge[None, :])
    slope = np.gradient(ridge) / max(1e-3, (sx[1] - sx[0]))
    lit_side = np.clip(slope * 1.4, -1, 1)           # sağa doğru inen yamaç ışığa (sağ üstteki aya) bakar; sol yamaç çivit gölgede
    depth = np.clip((SY - ridge[None, :]) / 60, 0, 1)
    t = np.clip(0.42 + 0.45 * lit_side[None, :] * (1 - depth) + 0.18 * (1 - depth) - 0.25 * smooth(0, 200, SY - ridge[None, :]), 0, 1)
    lay = grain_paint(A, colr, t=t, sh=sh, hi=lit, sh_rng=(0.4, 0.95), hi_rng=(0.62, 1.0), hi_amt=0.75, seed=seed, ox=x0, oy=y0)
    if haze is not None:
        m = noise(h, w, seed + 5, x0, y0) < smooth(80, 240, SY - ridge[None, :]) * haze * A
        lay[m, :3] = C['deep']
        f = fbm(h, w, 70, seed + 9)
        m = noise(h, w, seed + 7, x0, y0) < smooth(0.55, 0.85, f) * 0.3 * A * smooth(15, 60, SY - ridge[None, :])
        lay[m, :3] = mixc(colr, 'indigo', 0.35)
    rimd = np.exp(-np.clip(SY - ridge[None, :], 0, None) / 2.4) * (A > 0.3) * np.clip(0.3 + lit_side[None, :], 0, 1)
    m = noise(h, w, seed + 6, x0, y0) < rimd * 0.8
    lay[m, :3] = C['lav']
    return rgba_img(lay)

PEAKS_FAR = [(-160, 700, 250), (70, 672, 285), (300, 640, 275), (540, 688, 240), (780, 650, 285), (1030, 676, 275), (1260, 690, 250)]   # (x, tepe y, yarı genişlik)
def _mtn_far():
    """uzak sıradağ: her tepe ayrı katman, yüksek (uzak) önce, alçak (yakın) onun önüne çapraz biner; ışık sınırı (omurga) eğik iner"""
    x0, y0, x1, y1 = MTN_BOX[D_MF]; w, h = x1 - x0, y1 - y0
    sx, sy, zd = ref_map(D_MF, TS, x0, y0, 1.0, w, h)
    SY = sy[:, None] * np.ones((1, w), np.float32); SX = sx[None, :] * np.ones((h, 1), np.float32)
    out = np.zeros((h, w, 4), np.float32); rng = np.random.default_rng(566)
    wob = 2.5 * np.sin(sx / 21) + 1.6 * np.sin(sx / 8.3)
    for j, (px, py, wd) in enumerate(sorted(PEAKS_FAR, key=lambda p: p[1])):
        q = np.abs(sx - px) / wd
        ridge = py + (790 - py) * q ** 1.3 + wob * (0.5 + 0.5 * np.minimum(1, q * 5)) + 1.2 * np.sin(sx / 13 + 1.9 * j)     # taban çizgisinde kesilmez, aşağı inmeyi sürdürür
        dep = SY - ridge[None, :]
        A = smooth(-0.6 / zd, 0.6 / zd, dep)
        sl = 0.30 + 0.25 * rng.random()
        spine = px + (SY - py) * sl + 5 * np.sin(SY / 11 + j) * smooth(py + 6, py + 40, SY)
        side = np.tanh((SX - spine) / 9.0)                    # omurganın sağı ay ışığında, solu gölgede
        spur = np.zeros_like(SY)
        for off, k_ in ((-0.30, -0.5), (0.34, 0.6)):            # yamaçta eğik inen iki ince yan sırt
            spx = px + off * 0.45 * wd + (SY - py) * (sl + 0.45 * np.sign(off))
            spur += k_ * np.exp(-((SX - spx) / 5.0) ** 2) * smooth(6, 26, dep)
        t = np.clip(0.50 + 0.36 * side * (1 - 0.55 * smooth(0, 90, dep)) + 0.12 * spur + 0.10 * np.clip(1 - dep / 40, 0, 1) - 0.22 * smooth(10, 150, SY - py), 0, 1)
        lay = grain_paint(A, cn('mtnf'), t=t, sh='night', hi=cn('moon'), sh_rng=(0.4, 0.95), hi_rng=(0.62, 1.0), hi_amt=0.75, seed=560 + j, ox=x0, oy=y0)
        rimd = np.exp(-np.clip(dep, 0, None) / 2.4) * (A > 0.3) * np.clip(0.3 + side, 0, 1)
        lay[noise(h, w, 566 + j, x0, y0) < rimd * 0.7, :3] = C['lav']
        over(out, lay, 0, 0)
    return rgba_img(out)

def _ridge_near(sx):
    return (752 + 10 * np.sin(sx / 150 + 0.7) + 6 * np.sin(sx / 57 + 2.0) + 2.2 * np.sin(sx / 19) - 20 * np.exp(-((sx - 640) / 170) ** 2)).astype(np.float32)

def _house(sc, wd, ht, seed):
    W_, H_ = wd * sc, ht * sc
    w, h = int(W_ * 1.5 + 8), int(H_ * 2.2 + 8)
    s = Sheet(w, h); bx, by = 4, h - 4
    fw, sw = W_ * 0.62, W_ * 0.38; rh = H_ * 0.55
    s.shape(poly([(bx, by), (bx + fw, by), (bx + fw, by - H_), (bx, by - H_)]), mixc('night', 'indigo', 0.25), tone=None, sh='deep', sh_rng=(0, 1), seed=seed)
    s.shape(poly([(bx + fw, by), (bx + fw + sw, by - sw * 0.35), (bx + fw + sw, by - H_ - sw * 0.35), (bx + fw, by - H_)]), mixc('indigo', 'lav', 0.35), tone=None,
            sh='indigo', seed=seed + 1)
    ridge_y = by - H_ - rh
    s.shape(poly([(bx - 2, by - H_ + 1), (bx + fw + 2, by - H_ + 1), (bx + fw * 0.5 + sw * 0.5, ridge_y), (bx + fw * 0.5, ridge_y + rh * 0.05)]),
            mixc(cn('madder'), 'deep', 0.72), tone=None, seed=seed + 2)
    s.shape(poly([(bx + fw + 2, by - H_ + 1), (bx + fw + sw + 2, by - H_ - sw * 0.35 + 1), (bx + fw * 0.5 + sw, ridge_y - sw * 0.2), (bx + fw * 0.5 + sw * 0.5, ridge_y)]),
            mixc(cn('madder'), 'night', 0.62), tone=None, sh='plum', seed=seed + 3)
    wins = []
    rng = np.random.default_rng(seed)
    if rng.random() < 0.75:
        q = [(bx + fw * 0.3, by - H_ * 0.4), (bx + fw * 0.52, by - H_ * 0.4), (bx + fw * 0.52, by - H_ * 0.72), (bx + fw * 0.3, by - H_ * 0.72)]
        s.shape(poly(q), cn('window'), tone=None); wins.append(((bx + fw * 0.41) / sc, (by - H_ * 0.56) / sc))
    if rng.random() < 0.5:
        q = [(bx + fw + sw * 0.35, by - H_ * 0.5 - sw * 0.12), (bx + fw + sw * 0.65, by - H_ * 0.5 - sw * 0.23),
             (bx + fw + sw * 0.65, by - H_ * 0.8 - sw * 0.23), (bx + fw + sw * 0.35, by - H_ * 0.8 - sw * 0.12)]
        s.shape(poly(q), cn('window'), tone=None); wins.append(((bx + fw + sw * 0.5) / sc, (by - H_ * 0.65 - sw * 0.17) / sc))
    im = s.img().resize((max(1, w // sc), max(1, h // sc)), Image.LANCZOS)
    return to_arr(im), wins, (bx / sc, by / sc)

def _mosque(sc=4):
    w, h = 60 * sc, 96 * sc
    s = Sheet(w, h); bx, by = 6 * sc, h - 3 * sc
    mx = bx + 8 * sc
    dark, lit = mixc('night', 'indigo', 0.3), mixc('indigo', 'lav', 0.4)
    s.shape(poly([(mx - 2.6 * sc, by), (mx + 2.6 * sc, by), (mx + 2.4 * sc, by - 64 * sc), (mx - 2.4 * sc, by - 64 * sc)]), dark,
            tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)), sh='deep', hi=lit, hi_rng=(0.6, 1), hi_amt=0.8, seed=71)
    s.shape(poly([(mx - 3.6 * sc, by - 50 * sc), (mx + 3.6 * sc, by - 50 * sc), (mx + 3.6 * sc, by - 52 * sc), (mx - 3.6 * sc, by - 52 * sc)]), lit, tone=None)
    s.shape(poly([(mx - 2.6 * sc, by - 64 * sc), (mx + 2.6 * sc, by - 64 * sc), (mx, by - 76 * sc)]), mixc(cn('madder'), 'night', 0.5), tone=None)
    gw, gh = 40 * sc, 20 * sc
    s.shape(poly([(bx + 10 * sc, by), (bx + 10 * sc + gw * 0.6, by), (bx + 10 * sc + gw * 0.6, by - gh), (bx + 10 * sc, by - gh)]), dark, tone=None, sh='deep', seed=73)
    s.shape(poly([(bx + 10 * sc + gw * 0.6, by), (bx + 10 * sc + gw, by - 5 * sc), (bx + 10 * sc + gw, by - gh - 5 * sc), (bx + 10 * sc + gw * 0.6, by - gh)]), lit,
            tone=None, sh='indigo', seed=74)
    dcx, dcy, dr = bx + 10 * sc + gw * 0.55, by - gh - 1 * sc, 12 * sc
    s.shape(poly([(dcx + dr * math.cos(a), dcy - dr * 0.95 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]), dark,
            tk=dict(r=dr * 0.6), sh='deep', hi=lit, hi_amt=0.9, seed=75)
    wins = []
    for i in range(2):
        xw = bx + 10 * sc + gw * 0.6 + (i + 0.7) * gw * 0.4 / 3
        q = [(xw - 1.3 * sc, by - 6 * sc - i * 1.6 * sc), (xw + 1.3 * sc, by - 6 * sc - i * 1.6 * sc), (xw + 1.3 * sc, by - 13 * sc - i * 1.6 * sc), (xw - 1.3 * sc, by - 13 * sc - i * 1.6 * sc)]
        s.shape(poly(q), cn('window'), tone=None); wins.append((xw / sc, (by - 9.5 * sc - i * 1.6 * sc) / sc))
    im = s.img().resize((w // sc, h // sc), Image.LANCZOS)
    return to_arr(im), wins

def _ntree(r, seed, sc=3):
    R = r * sc; w, h = int(R * 2.6 + 6), int(R * 3.0 + 6)
    s = Sheet(w, h); cx, cy = w / 2, R * 1.15 + 3
    s.shape(poly([(cx - R * 0.12, cy + R * 0.5), (cx + R * 0.12, cy + R * 0.5), (cx + R * 0.1, h - 2), (cx - R * 0.14, h - 2)]), 'deep', tone=None)
    rng = np.random.default_rng(seed)
    fs = [ellipse(cx, cy, R, R * 0.92)] + [ellipse(cx + math.cos(a) * R * 0.45, cy + math.sin(a) * R * 0.35, R * 0.62, R * 0.58) for a in rng.random(4) * 6.28]
    s.shape(many(*fs), mixc('deep', 'petrol', 0.45), sh='deep', hi=cn('grassL'), sh_rng=(0.3, 0.9), hi_rng=(0.7, 1), hi_amt=0.7, seed=seed, tk=dict(r=R * 0.55, vert=0.25))
    a = rim(s.a, cn('moon'), width=max(1.2, R * 0.12), dens=0.55, seed=seed)
    im = rgba_img(a).resize((max(1, w // sc), max(1, h // sc)), Image.LANCZOS)
    return to_arr(im)

def _wglow(r=7.0):
    w = int(r * 2 + 4)
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(xx - w / 2, yy - w / 2) / r
    out = np.zeros((w, w, 4), np.float32)
    m = noise_raw(w, w, 2, 77) < np.clip(1 - d, 0, 1) ** 1.8 * 0.6
    out[m, :3] = C['e_ember']; out[m, 3] = 0.9
    core = d < 0.22
    out[core, :3] = C['e_flame']; out[core, 3] = 1
    return rgba_img(out)

def _dash(w, h):
    s = Sheet(int(w + 4), int(h + 4))
    s.shape(ellipse(w / 2 + 2, h / 2 + 2, w / 2, h / 2), 'lav', tone=None, hi='cream', seed=5)
    return s.img()


def _mist(w, h, seed):
    """vadide alçak gece pusu: yatay, çok yumuşak, seyrek lavanta tane"""
    yy = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w), np.float32)
    xx = np.arange(w, dtype=np.float32)[None, :] / w * np.ones((h, 1), np.float32)
    f = fbm(h, w, 40, seed)
    dens = np.clip(np.exp(-((yy - 0.5) / 0.28) ** 2) * np.clip(1 - ((xx - 0.5) / 0.5) ** 2, 0, 1) * (0.3 + 0.9 * f), 0, 1) * 0.16
    dens *= smooth(0.0, 0.12, yy) * smooth(1.0, 0.88, yy) * smooth(0.0, 0.06, xx) * smooth(1.0, 0.94, xx)     # kenar alfası 0
    out = np.zeros((h, w, 4), np.float32)
    m = noise_raw(h, w, seed % 4, seed) < dens
    out[m, :3] = col(cn('skyh')); out[m, 3] = 0.8
    return rgba_img(out)

# ------------------------------------------------------------------ vadi (TS ekranında tasarlanır; d=D_VAL)
VAL_K = 1.3
def _val_box():
    b = vis_box(D_VAL, pad=40)
    _, ya = s2w(D_VAL, 540, 740, TS); _, yb = s2w(D_VAL, 540, 1220, TS)
    return (b[0], int(ya), b[2], int(yb))
VAL_BOX = _val_box()
def _val_edge(sx):
    return (782 + 5 * np.sin(sx / 150 + 1) + 3 * np.sin(sx / 61) + 1.5 * np.sin(sx / 23)).astype(np.float32)
RIVER_TS = [(1160, 790), (1040, 797), (920, 808), (965, 824), (860, 842), (740, 861), (800, 890), (690, 920), (560, 958), (440, 1004), (300, 1075)]
VILLAGE_TS = (556.0, 880.0)

def _valley():
    x0, y0, x1, y1 = VAL_BOX; w, h = int((x1 - x0) * VAL_K), int((y1 - y0) * VAL_K)
    sx, sy, zd = ref_map(D_VAL, TS, x0, y0, VAL_K, w, h)
    SX = np.broadcast_to(sx[None, :], (h, w)).astype(np.float32); SY = np.broadcast_to(sy[:, None], (h, w)).astype(np.float32)
    edge = _val_edge(sx)
    dv = SY - edge[None, :]
    A = smooth(-0.6, 0.6, dv)
    rng = np.random.default_rng(5)
    # tarlalar: perspektifte satırlar ve kaçış noktasına yakınsayan sütunlar
    vx, vy = 600.0, 690.0
    rows = np.cumsum([4, 6, 8, 11, 15, 20, 27, 36, 48, 64, 85, 115, 160, 400])
    ri = np.searchsorted(rows, dv + 2 * np.sin(SX / 47))
    uu = vx + (SX - vx) * (120.0 / np.maximum(SY - vy, 1.0))
    ci = np.floor((uu + ri * 29.0) / (40 + 18 * np.sin(ri * 1.7))).astype(np.int32)
    cell = ri * 1000 + ci
    uk, inv = np.unique(cell, return_inverse=True); inv = inv.reshape(cell.shape)
    pal = [cn('fieldA'), cn('fieldB'), cn('fieldC'), cn('fieldD'), cn('land'), cn('fieldA'), cn('land2')]
    choice = rng.integers(0, len(pal), len(uk))
    jit = (rng.random(len(uk)) - 0.5) * 0.16
    near = smooth(0, 220, dv)
    t = np.clip(0.62 - 0.35 * near + jit[inv] + 0.06 * np.sin(SX / 130), 0, 1)
    out = np.zeros((h, w, 3), np.float32)
    for pi, pc in enumerate(pal):
        m = choice[inv] == pi
        if not m.any(): continue
        lay = grain_paint(m.astype(np.float32), pc, t=t, sh='deep', sh_rng=(0.62, 1.25), seed=600 + pi, ox=x0, oy=y0, soft=0)
        out[m] = lay[..., :3][m]
    arr = np.dstack([out, A]).astype(np.float32)
    ed = np.zeros((h, w), np.float32)
    ed[:, 1:] = np.maximum(ed[:, 1:], cell[:, 1:] != cell[:, :-1]); ed[1:, :] = np.maximum(ed[1:, :], cell[1:, :] != cell[:-1, :])
    ed = np.where(near > 0.3, cv2.dilate(ed, np.ones((2, 2), np.uint8)), ed) * A
    m = noise(h, w, 610, x0, y0) < ed * 0.5
    arr[m, :3] = C['deep']
    # tarla sınırlarında ince ay ışığı kenarı (yalnız sınırın ışığa bakan yanında, seyrek)
    edl = np.zeros((h, w), np.float32)
    edl[1:, :] = np.maximum(edl[1:, :], cell[1:, :] != cell[:-1, :])
    m = (noise(h, w, 612, x0, y0) < edl * 0.32 * (1 - 0.6 * near)) & (A > 0.5)
    arr[m, :3] = mixc(cn('grassL'), 'lav', 0.35)
    hz = np.exp(-np.clip(dv, 0, None) / 18.0) * 0.22
    m = noise(h, w, 611, x0, y0) < hz
    arr[m & (A > 0.5), :3] = col(cn('skyh'))
    # ırmak (ay ışığını yansıtır)
    from PIL import ImageDraw
    im = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(im)
    def s2p(px, py):  # TS ekranından tuval pikseline
        return ((px - sx[0]) / (sx[1] - sx[0]), (py - sy[0]) / (sy[1] - sy[0]))
    P = [s2p(*p) for p in RIVER_TS]
    pts = []
    for i in range(len(P) - 1):
        a_, b_ = np.array(P[i]), np.array(P[i + 1])
        for u in np.linspace(0, 1, 12, endpoint=False):
            pts.append(a_ + (b_ - a_) * u)
    pts.append(np.array(P[-1]))
    pts = np.array(pts)
    sm = cv2.GaussianBlur(pts.astype(np.float32).reshape(-1, 1, 2), (1, 9), 3).reshape(-1, 2)
    for i in range(len(sm) - 1):
        u = i / (len(sm) - 1); wd = (1.4 + 10 * u ** 1.6) * VAL_K
        dr.line([tuple(sm[i]), tuple(sm[i + 1])], fill=255, width=max(2, int(wd)))
        dr.ellipse([sm[i][0] - wd / 2, sm[i][1] - wd / 2, sm[i][0] + wd / 2, sm[i][1] + wd / 2], fill=255)
    RA = cv2.GaussianBlur(np.asarray(im, np.float32) / 255.0, (0, 0), 0.6) * A
    streak = (0.5 + 0.5 * np.sin(SY * 1.4 + np.sin(SX / 9) * 2.5)) ** 3
    rv = layers_paint(h, w, mixc('night', 'indigo', 0.45), [('indigo', 0.45, 620), (cn('skyh'), 0.22 + 0.22 * smooth(1000, 800, SY), 621),
                                                             ('lav', streak * 0.32 * smooth(1100, 800, SY), 622), ('cream', streak ** 2 * 0.1, 623)], ox=x0, oy=y0, soft=0)
    over(arr, np.dstack([rv, RA]), 0, 0)
    bank = np.clip(cv2.dilate(RA, np.ones((3, 3), np.uint8)) - RA, 0, 1)
    arr[(noise(h, w, 624, x0, y0) < bank) & (A > 0.5), :3] = C['deep']
    # ırmağın uzak (üst) kıyısında ince ay ışığı kenarı
    upb = np.clip(RA - np.roll(RA, 2, axis=0), 0, 1)
    arr[(noise(h, w, 625, x0, y0) < upb * 0.5) & (A > 0.5), :3] = C['lav']
    meta = dict(river=[list(map(float, p)) for p in sm[::3]])
    # ağaçlar: çit boylarında ve kümeler hâlinde (ay ışığı sağ üstte)
    spr = {}
    placed = []
    eys, exs = np.nonzero((ed > 0.5) & (A > 0.9) & (RA < 0.1))
    idx = rng.choice(len(exs), size=min(70, len(exs)), replace=False)
    for i in idx:
        placed.append((exs[i], eys[i]))
    for cxs, cys, n_ in ((300, 850, 7), (450, 905, 6), (930, 870, 6), (120, 930, 6), (880, 950, 5), (700, 820, 4)):
        px, py = s2p(cxs, cys)
        for j in range(n_):
            placed.append((px + rng.normal() * 34 * VAL_K, py + rng.normal() * 8 * VAL_K))
    for x_s in np.arange(-60, 1400, 8.0):
        if rng.random() < 0.55:
            px, py = s2p(x_s + rng.random() * 5, float(_val_edge(np.array([x_s], np.float32))[0]) + 1.5 + rng.random() * 4)
            placed.append((px, py))
    vxp, vyp = s2p(*VILLAGE_TS)
    placed.sort(key=lambda p: p[1])
    for (x, y) in placed:
        xi, yi = int(x), int(y)
        if not (0 <= xi < w and 0 <= yi < h) or RA[yi, xi] > 0.1: continue
        if abs(x - vxp) < 110 * VAL_K and -30 * VAL_K < y - vyp < 45 * VAL_K: continue
        r = (1.3 + 4.6 * near[yi, xi] ** 1.2) * VAL_K * (0.8 + 0.4 * rng.random())
        key = (round(r * 2) / 2, int(x * 7 + y) % 3)
        if key not in spr: spr[key] = _ntree(key[0], 700 + key[1])
        stamp(arr, spr[key], x, y + 1, 0.5, 1.0)
    # köy (ırmak kıyısında): evler ve cami; pencereler ayrı ışık düğümü olarak döner
    wins = []
    mq, mw = _mosque()
    stamp(arr, mq, vxp - 8 * VAL_K, vyp - 6 * VAL_K, 0.3, 1.0)
    mqx, mqy = vxp - 8 * VAL_K - mq.shape[1] * 0.3, vyp - 6 * VAL_K - mq.shape[0]
    wins += [(mqx + a_, mqy + b_) for a_, b_ in mw]
    spots = [(-70, -8), (-48, -12), (-26, -4), (6, -2), (30, -9), (54, -3), (78, -10), (-60, 10), (-34, 14), (-8, 12), (20, 16), (46, 12), (72, 18),
             (-90, 4), (96, 6), (-16, 30), (12, 34), (40, 30)]
    for i, (dx_, dy_) in enumerate(sorted(spots, key=lambda p: p[1])):
        hx_, hy_ = vxp + dx_ * VAL_K * 0.85, vyp + dy_ * VAL_K * 0.85
        img, hw, base = _house(3, int(10 + (i * 7) % 5), int(7 + (i * 5) % 4), 800 + i)
        img_k = cv2.resize(img, (int(img.shape[1] * VAL_K), int(img.shape[0] * VAL_K)), interpolation=cv2.INTER_LINEAR)
        ox_, oy_ = hx_ - base[0] * VAL_K, hy_ - base[1] * VAL_K
        stamp(arr, img_k, ox_, oy_, 0.0, 0.0)
        wins += [(ox_ + a_ * VAL_K, oy_ + b_ * VAL_K) for a_, b_ in hw]
    meta['windows'] = [[float(x0 + a_ / VAL_K), float(y0 + b_ / VAL_K)] for a_, b_ in wins]
    arr[..., :3] = cv2.GaussianBlur(arr[..., :3], (0, 0), 0.4)
    return rgba_img(arr), meta

# ------------------------------------------------------------------ tepe düzlüğü (d=1, dünya koordinatı)
def plateau_edge(x):
    x = np.asarray(x, np.float32)
    return (902 + 2.5 * np.sin(x / 41 + 0.4) + 1.5 * np.sin(x / 15) + 95 * smooth(1000, 2100, x) ** 1.3 + 26 * smooth(150, -450, x) ** 1.2).astype(np.float32)

_PB = vis_box(1.0, pad=40)
PLT_BOXES = [((_PB[0], 860, _PB[2], 1700), 1.5), ((_PB[0], 1640, _PB[2], _PB[3]), 0.8)]   # üst (yakın planda net), alt (yalnız geniş planda)
def _plateau(box, k):
    x0, y0, x1, y1 = box
    w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    xs = np.arange(w, dtype=np.float32) / k + x0
    ys = np.arange(h, dtype=np.float32)[:, None] / k + y0
    top = plateau_edge(xs)
    blades = 2.4 * np.abs(np.sin(xs * 0.83)) ** 6 + 1.8 * np.abs(np.sin(xs * 0.31 + 1)) ** 8 + 1.2 * np.abs(np.sin(xs * 1.7 + 2)) ** 10
    A = smooth(-0.5 / k, 0.5 / k, ys - (top - blades)[None, :])
    d = ys - top[None, :]
    t = 0.74 - 0.22 * smooth(4, 150, d) - 0.32 * smooth(150, 260, d) - 0.14 * smooth(300, 900, d)
    t = np.clip(t + 0.04 * np.sin(xs[None, :] / 120 + ys / 260), 0, 1)
    ox, oy = int(x0 * k), int(y0 * k)
    lay = grain_paint(A, cn('grass'), t=t, sh=cn('grassD'), sh2='deep', hi=cn('grassL'), sh_rng=(0.32, 0.72), sh2_rng=(0.7, 1.0),
                      hi_rng=(0.55, 1.0), hi_amt=0.75, seed=901, ox=ox, oy=oy, soft=0.0)
    rimd = np.exp(-np.clip(d + blades[None, :], 0, None) / 3.5) * (A > 0.3)
    lay[noise(h, w, 902, ox, oy) < rimd * 0.75, :3] = C['e_moon']
    lay[noise(h, w, 903, ox, oy) < rimd ** 2 * 0.4, :3] = C['lav']
    f = fbm(h, w, 60 * k, 904)
    m = (noise(h, w, 905, ox, oy) < smooth(0.55, 0.8, f) * 0.35 * smooth(240, 40, d)) & (A > 0.5)
    lay[m, :3] = C['e_grassD']
    # bandın düştüğü geniş düzlükte büyük leke yok: yalnız çok hafif, düşük kontrastlı ton salınımı (mana bandı sakin kalır)
    f2 = fbm(h, w, 160 * k, 906)
    sl = smooth(200, 420, d)
    m = (noise(h, w, 907, ox, oy) < smooth(0.55, 0.9, f2) * 0.1 * sl) & (A > 0.5)
    lay[m, :3] = C['e_grass']
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.42)
    if y1 == 1700: lay[..., 3] *= smooth(1700, 1660, ys)   # alttaki düşük çözünürlüklü katmana yumuşak geçiş
    return rgba_img(lay)


# ------------------------------------------------------------------ ışık dairesi (yerde, fenerin çevresi) — tane eşiğiyle her karede
def pool_r(t):
    """dairenin oranı (POOL_RX'e göre)"""
    if t < T_LAMP: return 0.0
    r = POOL_R0 * ease_out((t - T_LAMP) / 0.5)
    if t >= T_POOL:
        u = clamp((t - T_POOL) / 1.3)
        r = POOL_R0 + (1 - POOL_R0) * (1 - (1 - u) ** 3)
    return r

def pool_flick(t):
    return 1.0 + 0.018 * math.sin(t * 5.1) + 0.01 * math.sin(t * 8.3 + 1.1)

class PoolHook:
    def __init__(self):
        self.k = 1.2
        self.x0, self.y0 = POOL_C[0] - POOL_RX * 1.06, POOL_C[1] - POOL_RY * 1.12
        self.w, self.h = int(2 * POOL_RX * 1.06 * self.k), int(2 * POOL_RY * 1.12 * self.k)
        xs = self.x0 + np.arange(self.w, dtype=np.float32) / self.k; ys = self.y0 + np.arange(self.h, dtype=np.float32)[:, None] / self.k
        self.rn = np.sqrt(((xs[None, :] - POOL_C[0]) / POOL_RX) ** 2 + ((ys - POOL_C[1]) / POOL_RY) ** 2)
        self.n = [noise(self.h, self.w, s_, int(self.x0 * self.k), int(self.y0 * self.k)) for s_ in (1, 2, 3)]
        self.n4 = noise_raw(self.h, self.w, 0, 517)
        edge = plateau_edge(xs)
        self.ground = smooth(-1, 2, ys - edge[None, :])
        # adamın ve fenerin gölgesi (ışıktan uzağa, sola doğru uzar)
        sh1 = np.exp(-(((xs[None, :] - (MAN[0] - 40)) / 150) ** 2 + ((ys - (MAN[1] + 2)) / 13) ** 2) ** 1.4)
        sh1 *= smooth(MAN[0] + 120, MAN[0] + 40, xs[None, :])
        sh2 = np.exp(-(((xs[None, :] - (LAMP[0] - 4)) / 30) ** 2 + ((ys - (LAMP[1] + 1)) / 6) ** 2))
        self.shadow = np.clip(sh1 * 0.85 + sh2 * 0.7, 0, 1)
        self.node = Node(None)
        self.cols = [mixc('leaf2', 'mustard', 0.42), mixc('emerald', 'gold', 0.58), C['mustard'], C['e_warm'], C['e_ember']]
    def __call__(self, canvas, M, t, a):
        I = lamp(t) / max(1e-3, flick(t)) * pool_flick(t)
        R = pool_r(t)
        if I <= 0.002 or R <= 0.01: return
        q = self.rn / R
        inside = smooth(1.0, 0.95, q) * self.ground * (1 - self.shadow)
        fq = np.clip(1 - q, 0, 1)
        settled = smooth(T_POOL + 1.0, T_POOL + 1.5, t)
        ring = np.exp(-((q - 0.975) / 0.022) ** 2) * (0.1 + 0.18 * settled) * (R > 0.9)
        dens = [np.clip((0.2 + 0.3 * fq) * inside + ring, 0, 1) * I,              # ışıklı ot (dış hale)
                np.clip(0.48 * fq ** 0.9 * inside, 0, 1) * I,
                np.clip(0.5 * fq ** 1.7 * inside, 0, 1) * I,
                np.clip(0.55 * fq ** 2.8 * inside, 0, 1) * I,
                np.clip(0.6 * fq ** 4.8 * inside, 0, 1) * I]
        img = np.zeros((self.h, self.w, 4), np.float32)
        noises = [self.n[0], self.n[1], self.n[2], self.n4, self.n[0][::-1]]
        for c_, d_, n_ in zip(self.cols, dens, noises):
            m = n_ < d_
            img[m, :3] = c_; img[m, 3] = 1.0
        im = rgba_img(img)
        self.node.img = im; self.node._mip = None
        blit(canvas, self.node, M @ mT(self.x0, self.y0) @ mS(1 / self.k), a)

# ------------------------------------------------------------------ sofra bezi (C/D'deki yuvarlak bezin gece kopyası): plan başından beri yerde
CLOTH_C, CLOTH_RX, CLOTH_RY = (704.0, 999.0), 188.0, 34.0         # ön kenar ~1036: en yakın planda bile mana bandının üstünde
CLOTH_K = 2.0
_LOC2 = dict(ccream=mixc('cream', 'sand', 0.25), ccoral=mixc('coral', 'e_madder', 0.12))
for _k, _v in _LOC2.items(): C['e_' + _k] = _v
def _cloth_day():
    """D'deki _cscloth ile aynı tasarım: krem kenar + mercan testere dişi, mercan zemin, ince hardal şerit"""
    k = CLOTH_K; rx, ry = CLOTH_RX * k, CLOTH_RY * k
    w, h = int(2 * rx + 16 * k), int(2 * ry + 14 * k); cx, cy = w / 2, 6 * k + ry
    s = Sheet(w, h)
    def E(sc, dy=0, wav=0.008, n=180):
        return [(cx + rx * sc * (1 + wav * math.sin(11 * a + 0.7)) * math.cos(a), cy + dy + ry * sc * (1 + wav * math.sin(11 * a + 0.7)) * math.sin(a))
                for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    def tone(A, xa, ya):
        xx = np.arange(A.shape[1], dtype=np.float32)[None, :] + xa; yy = np.arange(A.shape[0], dtype=np.float32)[:, None] + ya
        return np.clip(0.80 - 0.10 * np.abs(xx - cx) / rx - 0.10 * (yy - cy) / ry, 0, 1) * np.ones_like(A)
    kw = dict(tone=tone, sh_rng=(0.3, 0.95), sh2_rng=(0.78, 1.0))
    s.shape(poly(E(1.0, 2.6 * k)), 'wood2', tone=None, sh='deep', sh_rng=(0, 1), gamma=2, seed=970)
    s.shape(poly(E(1.0)), cn('ccream'), sh='sand', sh2='peach', seed=971, **kw)
    s.shape(poly(E(0.86, 0, 0.004)), cn('ccoral'), sh=cn('madder'), sh2='wood2', seed=972, **kw)
    s.shape(poly(E(0.83, 0, 0.003)), 'mustard', sh='wood', seed=973, **kw)
    s.shape(poly(E(0.80, 0, 0.002)), cn('ccoral'), sh=cn('madder'), sh2='wood2', seed=974, **kw)
    n = 40
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 0.5) / n; am = (a0 + a1) / 2
        p = lambda a, sc: (cx + rx * sc * math.cos(a), cy + ry * sc * math.sin(a))
        s.shape(poly([p(a0, 0.875), p(a1, 0.875), p(am, 0.965)]), cn('ccoral'), sh=cn('madder'), seed=975, **kw)
    return s.a.copy()
def _cloth_night():
    n = night_grade(_cloth_day(), 0.82); n[..., :3] = n[..., :3] * 0.72 + C['deep'] * 0.26       # fener sönükken koyu durur
    return rgba_img(n)
def _cloth_lit():
    a = _cloth_day(); a[..., :3] = np.clip(a[..., :3] * np.array([1.08, 1.0, 0.80], np.float32), 0, 1)
    return rgba_img(a)

class ClothHook:
    """bezin fener ışığındaki yüzü: ışık dairesiyle birlikte büyür; dairenin içinde yumuşak + taneli geçişle ısınır"""
    def __init__(self, lit):
        self.a = np.asarray(lit, np.float32) / 255.0; h, w = self.a.shape[:2]
        self.x0, self.y0 = CLOTH_C[0] - w / 2 / CLOTH_K, CLOTH_C[1] - CLOTH_RY - 6
        xs = self.x0 + np.arange(w, dtype=np.float32) / CLOTH_K; ys = self.y0 + np.arange(h, dtype=np.float32)[:, None] / CLOTH_K
        self.rn = np.sqrt(((xs[None, :] - POOL_C[0]) / POOL_RX) ** 2 + ((ys - POOL_C[1]) / POOL_RY) ** 2)
        self.sh = 0.6 * np.exp(-(((xs[None, :] - (LAMP[0] - 4)) / 30) ** 2 + ((ys - (LAMP[1] + 1)) / 5) ** 2))
        self.n = noise(h, w, 976); self.node = Node(None)
    def __call__(self, canvas, M, t, a):
        I = lamp(t) / max(1e-3, flick(t)) * pool_flick(t); R = pool_r(t)
        if I <= 0.002 or R <= 0.01: return
        q = self.rn / R
        d = np.clip(1.12 * np.clip(1 - q, 0, 1) ** 0.55, 0, 1) * smooth(1.0, 0.94, q) * (1 - self.sh)
        o = self.a.copy(); o[..., 3] *= np.clip((d - self.n) / 0.30 + 0.5, 0, 1) * smooth(0, 0.12, d) * min(1.0, I)
        self.node.img = rgba_img(o); self.node._mip = None
        blit(canvas, self.node, M @ mT(self.x0, self.y0) @ mS(1 / CLOTH_K), a)

def _grapes(k=2, seed=983):
    """üzüm salkımı (yan yatmış): mor taneler + kısa sap + yaprak"""
    s = Sheet(46 * k, 28 * k)
    s.shape(poly([(8 * k, 9 * k), (2 * k, 4 * k), (3.5 * k, 3 * k), (10 * k, 7.5 * k)]), 'wood2', tone=None)
    s.shape(poly(path([((5 * k, 8 * k), (9 * k, 0), (17 * k, 1 * k), (19 * k, 7 * k)), ((19 * k, 7 * k), (15 * k, 11 * k), (9 * k, 12 * k), (5 * k, 8 * k))])), 'emerald', sh='petrol', hi='mustard', seed=seed)
    P_ = [(12, 13), (18, 11), (24, 12), (30, 14), (15, 18), (21, 17), (27, 18.5), (33, 18), (18, 22.5), (24, 23), (30, 22.8), (37, 20.5)]
    for i, (x, y) in enumerate(P_):
        s.shape(ellipse(x * k, y * k, 4.4 * k, 4.2 * k), 'plum', sh='night', hi='rose', seed=seed + 1 + i, tk=dict(r=2.6 * k), hi_amt=0.8, sh_rng=(0.45, 1.0))
    a = s.a.copy(); a[..., :3] = np.clip(a[..., :3] * np.array([1.12, 0.98, 0.88], np.float32), 0, 1)
    return rgba_img(rim(a, cn('ember'), width=1.4 * k / 2, dens=0.4, seed=seed, dirx=-0.8, diry=-0.2))

def reach(t, x, y):
    """ışık dairesinin (x,y) noktasına ulaşma oranı 0..1"""
    q = math.hypot((x - POOL_C[0]) / POOL_RX, (y - POOL_C[1]) / POOL_RY)
    return smooth(q - 0.02, q + 0.08, pool_r(t))

# ------------------------------------------------------------------ bitkiler (gece + fener kaplaması)
def _blades(seed, w, h, n, spread=0.07, lean_k=0.8, hmin=0.45):
    """dipte daralan ince sivri yapraklar: [(nokta listesi, uç, boy)]; dip kütük/blok değil"""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        bx = w / 2 + rng.normal() * w * spread
        bh = h * (hmin + (1 - hmin) * rng.random()); lean = (rng.random() - 0.5) * w * lean_k
        bw = w * (0.022 + 0.018 * rng.random())
        tip = (bx + lean, h - bh)
        pts = path([((bx - bw, h), (bx - bw * 0.8, h - bh * 0.45), (tip[0] - lean * 0.25, tip[1] + bh * 0.25), tip),
                    (tip, (tip[0] - lean * 0.15, tip[1] + bh * 0.3), (bx + bw * 0.8, h - bh * 0.4), (bx + bw, h))])
        out.append((pts, tip, bh))
    return out

def _clump_pair(seed, w=120, h=170, n=10, rimc='grassM', dark=0.0, spread=0.07, lean_k=0.8):
    """ot öbeği (gece) + rüzgâr uç katmanı (aynı yaprakların uçlarında açık ay ışığı tanesi). Tuvalde her yandan pay var;
    dip zemine yumuşakça karışır. anchor: (W/2, H-PAD_B)"""
    pad = 8
    W_, H_ = w + 2 * pad, h + 2 * pad
    bl = _blades(seed, w, h, n, spread=spread, lean_k=lean_k)
    s = Sheet(W_, H_)
    tips = np.zeros((H_, W_, 4), np.float32)
    yy = np.arange(H_, dtype=np.float32)[:, None]
    g1 = mixc(cn('grass'), 'deep', dark); g2 = mixc(mixc(cn('grass'), 'petrol', 0.4), 'deep', dark)
    for i, (pts, tip, bh) in enumerate(bl):
        P = [(x + pad, y + pad) for x, y in pts]
        A = s.shape(poly(P), g1 if i % 3 else g2, tone=lambda A, x0, y0: tone_lin(A.shape[0], A.shape[1], (0, 0), (0, A.shape[0])),
                    sh=cn('grassD'), sh2='deep', hi=cn('grassL'), seed=seed + i, sh_rng=(0.3, 0.9), sh2_rng=(0.7, 1.0), hi_rng=(0.7, 1.0), hi_amt=0.5)
        ty = tip[1] + pad
        wgt = A * smooth(ty + 0.5 * bh, ty + 0.06 * bh, yy)
        m = noise_raw(H_, W_, (seed + i) % 4, seed * 3 + i) < wgt * 0.75
        tips[m, :3] = mixc(cn('grassM'), 'lav', 0.25); tips[m, 3] = 1.0
    a = rim(s.a, cn(rimc), width=1.8, dens=0.55, seed=seed, dirx=0.6, diry=-1.0)
    a[..., 3] *= smooth(pad + h, pad + h * 0.88, yy)
    tips[..., 3] = cv2.GaussianBlur(tips[..., 3], (0, 0), 0.4)
    return rgba_img(a), rgba_img(tips)

def _leaf_clump(seed, w=200, h=300, n=7, wmin=24, wmax=40, dark=0.0, fan=55, hmin=0.45):
    """geniş yapraklı ön plan öbeği (S-033 iki tonlu yaprak): her yaprak orta damarından ikiye ayrılır; aya (sağ üst) bakan yarı
    açık petrol-lavanta tane, öbür yarı koyu. Rüzgâr katmanı: yaprakların üst yarısında ay ışığı açılması. Tuvalde her yandan pay."""
    rng = np.random.default_rng(seed)
    pad = 10; W_, H_ = w + 2 * pad, h + 2 * pad
    bx0, by0 = pad + w / 2, pad + h
    s = Sheet(W_, H_)
    tips = np.zeros((H_, W_, 4), np.float32)
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    dk = mixc(mixc(cn('grassD'), 'deep', 0.3), 'deep', dark); md = mixc(mixc('petrol', 'leaf2', 0.55), 'deep', dark * 0.6)
    lt = mixc(mixc(cn('grassL'), 'lav', 0.3), 'deep', dark * 0.3)
    order = sorted(range(n), key=lambda i: rng.random())
    for k, i in enumerate(order):
        ang = math.radians((rng.random() * 2 - 1) * fan)
        L_ = h * (hmin + (1 - hmin) * rng.random()) * (1 - 0.25 * abs(math.sin(ang)))
        W0 = wmin + (wmax - wmin) * rng.random()
        bend = (rng.random() - 0.5) * 0.5 + 0.35 * math.sin(ang)
        bx = bx0 + rng.normal() * w * 0.05
        d = np.array([math.sin(ang), -math.cos(ang)]); nrm = np.array([-d[1], d[0]])
        p0 = np.array([bx, by0]); p3 = p0 + d * L_ + nrm * bend * L_ * 0.5
        p3[0] = np.clip(p3[0], pad + 4, W_ - pad - 4); p3[1] = max(p3[1], pad + 4)
        p1 = p0 + d * L_ * 0.4; p2 = p0 + d * L_ * 0.75 + nrm * bend * L_ * 0.25
        ts_ = np.linspace(0, 1, 40)[:, None]
        cl = (1 - ts_) ** 3 * p0 + 3 * (1 - ts_) ** 2 * ts_ * p1 + 3 * (1 - ts_) * ts_ ** 2 * p2 + ts_ ** 3 * p3
        tg = np.gradient(cl, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6
        nm = np.stack([-tg[:, 1], tg[:, 0]], 1)
        if nm[len(nm) // 2, 0] < 0: nm = -nm                       # nm: ekranda sağa bakan yan
        sv = ts_[:, 0]
        wprof = (W0 / 2) * (1 - sv ** 1.7) ** 0.9 * (0.62 + 0.38 * np.clip(sv * 4, 0, 1))
        right = cl + nm * wprof[:, None]; left = cl - nm * wprof[:, None]
        mid = cl + nm * wprof[:, None] * 0.08
        sd = seed * 7 + i * 3
        Al = s.shape(poly([tuple(p) for p in np.vstack([left, mid[::-1]])]), dk, tone=lambda A, x0, y0: tone_lin(A.shape[0], A.shape[1], (0, A.shape[0] * 0.3), (0, A.shape[0])),
                     sh='deep', hi=md, sh_rng=(0.3, 1.0), hi_rng=(0.55, 1.0), hi_amt=0.35, seed=sd)
        Ar = s.shape(poly([tuple(p) for p in np.vstack([mid, right[::-1]])]), md, tone=lambda A, x0, y0: tone_lin(A.shape[0], A.shape[1], (0, 0), (0, A.shape[0])),
                     sh=dk, sh2='deep', hi=lt, sh_rng=(0.5, 1.0), sh2_rng=(0.85, 1.0), hi_rng=(0.3, 1.0), hi_amt=0.7, seed=sd + 1)
        # rüzgâr katmanı: yaprağın üst yarısı (iki yan da) ay ışığında açılır
        ty = p3[1]; by_ = by0
        wgt = np.maximum(Ar * 1.0, Al * 0.55) * smooth(by_ - (by_ - ty) * 0.35, by_ - (by_ - ty) * 0.85, yy)
        m = noise_raw(H_, W_, sd % 4, sd + 5) < wgt * 0.8
        tips[m, :3] = mixc(cn('grassM'), 'lav', 0.3); tips[m, 3] = 1.0
        if k < n - 1:                                                   # öndeki yaprak arkadakinin rüzgâr tanesini örter
            cov = np.maximum(Al, Ar) > 0.5
            tips[cov & ~m] = 0
    a = rim(s.a, cn('grassM'), width=2.2, dens=0.5, seed=seed, dirx=0.6, diry=-1.0)
    a[..., 3] *= smooth(pad + h + 1, pad + h - 10, yy)
    tips[..., 3] *= smooth(pad + h + 1, pad + h - 10, yy)
    return rgba_img(a), rgba_img(tips)

PAD_B = 8
def _shrub(seed, w=150, h=110, ox=20, oy=24):
    """alçak meyve fidanı (nar/kayısı): yaprak öbekleri. Tuval (w+40, h+26): bütün öbekler kenardan en az 4 px içeride."""
    W_, H_ = w + 2 * ox, h + oy + 2
    def draw(day):
        s = Sheet(W_, H_); rng = np.random.default_rng(seed)
        s.shape(poly([(ox + w * 0.48, oy + h), (ox + w * 0.52, oy + h), (ox + w * 0.53, oy + h * 0.5), (ox + w * 0.47, oy + h * 0.5)]),
                'wood' if day else 'deep', tone=None, sh='wood2' if day else 'deep', seed=seed)
        for j in range(9):
            r = h * (0.16 + 0.12 * rng.random())
            bx = ox + w * (0.18 + 0.64 * rng.random()); by = oy + h * (0.25 + 0.45 * rng.random())
            bx = min(max(bx, 1.25 * r + 4), W_ - 1.25 * r - 4); by = max(by, r + 4)
            if day:
                s.shape(ellipse(bx, by, r * 1.25, r), 'emerald' if j % 2 else 'leaf2', sh='leaf2', sh2='petrol', hi='mustard', seed=seed + j, tk=dict(r=r * 0.5), hi_amt=0.5)
            else:
                s.shape(ellipse(bx, by, r * 1.25, r), cn('grass') if j % 2 else cn('grassD'), sh='deep', hi=cn('grassL'), seed=seed + j, tk=dict(r=r * 0.5), hi_amt=0.4)
        return s.a.copy()
    nt = rim(draw(False), cn('moon'), width=2.0, dens=0.55, seed=seed, dirx=0.6, diry=-1.0)
    day = draw(True)
    day[..., :3] = day[..., :3] * 0.8 + C['e_warm'] * 0.12 + C['night'] * 0.08
    lt = lit_overlay(day, L=(-0.75, 0.25, 0.55), r=10, lo=0.3, strength=1.0, seed=seed, base=0.12, rim_w=2.0)
    return rgba_img(nt), rgba_img(lt)
SHRUB_ANC = (95.0, 134.0)
SHRUB_OFF = (20.0, 24.0)

def _bloom(seed, base='cream', sh='peach', center='mustard', r=13, stem=34):
    a = to_arr(flower_img(r, petals=5, base=base, sh=sh, center=center, csh='coral', seed=seed, stem_h=stem))
    a[..., :3] = np.clip(a[..., :3] * np.array([1.08, 0.98, 0.82], np.float32), 0, 1)
    return rgba_img(rim(a, cn('ember'), width=1.6, dens=0.5, seed=seed, dirx=0.8, diry=0.3))

def _fruit(base, sh, hi, r=8, seed=0, leaf=True):
    a = to_arr(fruit_img(r, base=base, sh=sh, hi=hi, seed=seed, leaf=leaf))
    a[..., :3] = np.clip(a[..., :3] * np.array([1.06, 0.98, 0.85], np.float32), 0, 1)
    return rgba_img(rim(a, cn('ember'), width=1.4, dens=0.5, seed=seed, dirx=0.8, diry=0.3))

def _soft_shadow(rx, ry, a=0.5):
    """bez üstündeki temas gölgesi: yumuşak, benek yok (kumaş temiz görünür)"""
    w, h = int(rx * 2 + 8), int(ry * 2 + 8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = np.clip(1 - (((xx - w / 2 + 0.5) / rx) ** 2 + ((yy - h / 2 + 0.5) / ry) ** 2), 0, 1) * a
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['deep'] * 0.7 + C['wood2'] * 0.3; out[..., 3] = A
    return rgba_img(out)

def _cfruit(base, sh, hi, r, seed, dirx=-0.8):
    """bez üstündeki meyve: 2x çözünürlük; ışık fenerden (sol) gelir"""
    a = to_arr(fruit_img(r * 2, base=base, sh=sh, hi=hi, seed=seed, leaf=True))
    a[..., :3] = np.clip(a[..., :3] * np.array([1.06, 0.98, 0.85], np.float32), 0, 1)
    return rgba_img(rim(a, cn('ember'), width=2.2, dens=0.5, seed=seed, dirx=dirx, diry=-0.2))

def _shadow_blob(rx, ry, dens=0.6, seed=61):
    w, h = int(rx * 2 + 12), int(ry * 2 + 12)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = np.clip(1 - (((xx - w / 2) / rx) ** 2 + ((yy - h / 2) / ry) ** 2), 0, 1) ** 0.7
    m = noise_raw(h, w, seed % 4, seed) < A * dens
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['deep']; out[..., 3] = m * 0.85
    return rgba_img(out)

def _fg_flower(i):
    base = ['cream', 'rose', 'lav'][i % 3]
    a = night_grade(to_arr(flower_img(12, base=base, sh='peach', center='mustard', csh='coral', seed=970 + i, stem_h=80)), 0.82)
    a = rim(a, cn('moonhi'), 1.6, 0.55, 970 + i, 0.6, -1.0)
    out = np.zeros((a.shape[0] + 8, a.shape[1] + 8, 4), np.float32); out[4:-4, 4:-4] = a
    return rgba_img(out)

# ------------------------------------------------------------------ rüzgâr (döngü): rüzgâr yönünde uzamış ince esinti kuşakları sağa
# ilerler; görünürlüğü zemin tanesinden değil, ot öbeklerinin uçlarının ay ışığında açılmasından ve 4-8° eğilmesinden gelir.
WV = 105.0                              # dünya rüzgârı (d=1, dünya px/sn), sağa
WVP = 118.0                             # yakın ön plan düzleminde (ekran px/sn, S=1)
WG_S = 6.0
def _band_field(h, w, seed):
    g = fbm(h, int(w / 5.0) + 2, 17, seed, octaves=3)
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)        # x'te 5 kat esnetilmiş: rüzgâr yönünde uzun ince kuşaklar
    g = cv2.GaussianBlur(g, (0, 0), 1.0)
    return ((g - g.mean()) / (g.std() + 1e-6)).astype(np.float32)

class Wind:
    def __init__(self, x0, x1, y0, y1, v, seed):
        self.v = v
        self.x0 = x0 - v * (T1 - T0) - 100; self.y0 = y0
        w = int((x1 + 100 - self.x0) / WG_S); h = int((y1 + 60 - y0) / WG_S)
        self.g = _band_field(h, w, seed)
    def __call__(self, t, x, y):
        g = self.g
        u = (x - self.v * (t - T0) - self.x0) / WG_S; v = (y - self.y0) / WG_S
        i, j = int(clamp(u, 0, g.shape[1] - 2)), int(clamp(v, 0, g.shape[0] - 2))
        fu, fv = clamp(u - i, 0, 1), clamp(v - j, 0, 1)
        G = (g[j, i] * (1 - fu) + g[j, i + 1] * fu) * (1 - fv) + (g[j + 1, i] * (1 - fu) + g[j + 1, i + 1] * fu) * fv
        return float(smooth(0.75, 1.55, G))                         # dar eşik: ince kuşak

WIND = Wind(_PB[0], _PB[2], 860.0, _PB[3], WV, 1207)
WINDP = Wind(-500.0, 2300.0, 1300.0, 2500.0, WVP, 1311)

def sway_rot(amp, per, ph, gfn, bend):
    """sürekli 1-3° salınım + esinti geçerken rüzgâr yönünde eğilme"""
    return lambda t: amp * math.sin(2 * math.pi * t / per + ph) + bend * gfn(t)

# ------------------------------------------------------------------ yakın ön plan: ekran uzayında çok katmanlı (multiplane) düzlem.
# Kamera geri çekilip yükselirken bu düzlem aşağı kayıp kadrajdan çıkar (vinç etkisi), inerken geri yükselir; yanal paralaks
# A ve C evrelerinde d=1 dünyanın ~4 katı (kameraya çok yakın ot), yolculuklarda 1.6 katı. Ölçekleme bant alt çizgisine
# (y=1345) göre yapılır: hiçbir an bandın içine giremez. Saydamlık geçişi yok.
FG_Y0 = 1345.0
class FGMap:
    def __init__(self):
        DT = 1 / 120.0
        self.ts = np.arange(T0 - 0.1, T1 + 0.2, DT)
        cams = np.array([cam(t) for t in self.ts])
        dcx = np.gradient(cams[:, 0], DT)
        # yanal paralaks: A ve C evrelerinde (yazısız) kameraya çok yakın ot ~4 kat; yolculuklarda (düzlem aşağı kayarken) 1.6 kat
        kx = 4.0 - 2.4 * smooth(48.3, 48.9, self.ts) * (1 - smooth(56.7, 57.4, self.ts))
        U = -np.concatenate([[0.0], np.cumsum((kx * cams[:, 2] * dcx)[1:] * DT)])
        U -= np.interp(T0, self.ts, U)
        UC = np.interp(T_MED, self.ts, U)
        self.U = U - UC * smooth(50.5, 54.5, self.ts)       # dönüş yolculuğunda düzlem A'daki konumuna denk gelir (görünmezken)
        self._c = {}
    def __call__(self, t):
        r = self._c.get(t)
        if r is None:
            zr = math.exp(lerp(math.log(1.40), math.log(1.06), float(smooth(50.5, 55.0, t))))
            S = (cam(t)[2] / zr) ** 1.3
            V = 820.0 * ease((t - 48.7) / 1.5) * (1 - ease((t - 55.2) / 2.0))
            r = (float(np.interp(t, self.ts, self.U)), S, V)
            if len(self._c) > 64: self._c.clear()
            self._c[t] = r
        return r
FGM = None
def fg_pos(px, py):
    def f(t):
        U, S, V = FGM(t)
        return (540 + S * (px - 540) + U, FG_Y0 + S * (py - FG_Y0) + V)
    return f
def fg_scale(sc):
    return lambda t: FGM(t)[1] * sc

FG_X = (-240.0, 2480.0)
def ledge_edge(x):
    """yakın tümseğin üst çizgisi: köşelerde hafif kabarır, ortada alçalır (düz çizgi değil)"""
    x = np.asarray(x, np.float32)
    y = 1446 + 9 * np.sin(x / 97 + 1.2) + 3 * np.sin(x / 31 + 0.3)
    for cx_, a_, w_ in ((-330, 40, 230), (40, 46, 240), (330, 30, 140), (620, 34, 160), (900, 26, 120), (1180, 52, 280), (1500, 30, 150), (1720, 38, 210), (2240, 48, 260)):
        y = y - a_ * np.exp(-((x - cx_) / w_) ** 2)
    return y.astype(np.float32)
LEDGE_BOX = (-640, 1370, 3100, 2320)
def _ledge():
    """yakın tümsek: karanlık çimen kütlesi (siluet); üst kenarında ay ışığında ince ot uçları"""
    x0, y0, x1, y1 = LEDGE_BOX; w, h = x1 - x0, y1 - y0
    xs = np.arange(w, dtype=np.float32) + x0; ys = np.arange(h, dtype=np.float32)[:, None] + y0
    top = ledge_edge(xs)
    blades = 5.0 * np.abs(np.sin(xs * 0.61)) ** 8 + 3.5 * np.abs(np.sin(xs * 0.23 + 1)) ** 10 + 2.5 * np.abs(np.sin(xs * 1.37 + 2)) ** 12
    A = smooth(-0.6, 0.6, ys - (top - blades)[None, :])
    d = ys - top[None, :]
    t = 0.55 - 0.3 * smooth(2, 70, d) - 0.25 * smooth(70, 420, d)
    lay = grain_paint(A, mixc(cn('grassD'), 'deep', 0.45), t=np.clip(t, 0, 1), sh='deep', sh2=mixc('deep', 'night', 0.4), hi=cn('grassD'),
                      sh_rng=(0.3, 0.8), sh2_rng=(0.62, 1.0), hi_rng=(0.5, 1.0), hi_amt=0.4, seed=1401, ox=x0, oy=y0, soft=0)
    rimd = np.exp(-np.clip(d + blades[None, :], 0, None) / 3.2) * (A > 0.3)
    lay[noise(h, w, 1402, x0, y0) < rimd * 0.75, :3] = C['e_grassL']
    lay[noise(h, w, 1403, x0, y0) < rimd ** 2 * 0.4, :3] = C['e_grassM']
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.4)
    return rgba_img(lay)

def random_flip(x, y):
    return -1 if (int(x * 7.3 + y * 3.1) % 5) in (1, 3) else 1

def _place_rows(rows, x0, x1, seed, cl=(2, 5)):
    """düzensiz kümeler: her satırda küme merkezleri, çevresinde 2-5 öbek; boylar ±%40"""
    rng = np.random.default_rng(seed)
    out = []
    for (y, gap, sc0, sc1) in rows:
        x = x0 + rng.random() * gap
        while x < x1:
            k = int(rng.integers(cl[0], cl[1] + 1))
            for j in range(k):
                out.append((x + rng.normal() * gap * 0.22, y + rng.normal() * gap * 0.06, sc0 + (sc1 - sc0) * rng.random()))
            x += gap * (0.8 + 0.9 * rng.random())
    return out

# ------------------------------------------------------------------ kurulum
def k_node(img, d, box, k=1.0, **kw):
    return Node(img, pos=(box[0], box[1]), scale=1.0 / k, depth=d, **kw)

def ts_node(img, d, sx, sy, ax=0.5, ay=0.5, tref=None, **kw):
    """TS (ya da tref) ekranında (sx,sy)'de görünen sprite; ekran pikseliyle aynı boyda"""
    tref = TS if tref is None else tref
    wx, wy = s2w(d, sx, sy, tref)
    z = cam(tref)[2] ** d
    return Node(img, anchor=(img.width * ax, img.height * ay), pos=(wx, wy), scale=1.0 / z, depth=d, **kw)

def build():
    global FGM
    FGM = FGMap()
    L = []
    # gök + samanyolu (sönük, çapraz bant)
    L.append(k_node(cached(ck('e_sky3'), _sky), D_SKY, SKY_BOX, SKY_K))
    # parlak yıldızlar (üç derinlikte: kamera yürürken hafif paralaks; yavaş, flaşsız pırıltı)
    rng = np.random.default_rng(404)
    sizes = [1.2, 1.5, 1.8, 2.2, 2.6]
    simgs = [cached(f'e_star{i}', lambda r=r, i=i: _star(r, 480 + i)) for i, r in enumerate(sizes)]
    placed = []
    while len(placed) < 72:
        sx, sy = rng.random() * 1320 - 120, rng.random() * 1330 - 620
        if math.hypot(sx - MOON_S[0], sy - MOON_S[1]) < 90: continue
        if sy > 690: continue
        if any(math.hypot(sx - a, sy - b) < 64 for a, b, _ in placed): continue
        placed.append((sx, sy, rng.random()))
    for i, (sx, sy, r_) in enumerate(placed):
        si = min(4, int(r_ ** 2.2 * 5))
        d = (0.30, 0.36, 0.44)[i % 3]
        per = 2.2 + 2.6 * rng.random(); ph = rng.random() * 6.28
        L.append(ts_node(simgs[si], d, sx, sy, alpha=(lambda t, per=per, ph=ph: 0.62 + 0.38 * (0.5 + 0.5 * math.sin(2 * math.pi * t / per + ph)) ** 1.5)))
    # ay: küçük dolunay, çok dar ışıma (geniş görünümde sağ üstte; yakın planlarda kadraj dışında)
    L.append(ts_node(cached('e_moonglow2', _moon_glow), D_MOON, *MOON_S))
    L.append(ts_node(cached('e_moon2', _moon), D_MOON, *MOON_S))
    # gece bulutları: alçakta, dağların üstünde; samanyoluyla kesişmez; yavaşça kayar
    for i, (sx, sy, w, h, sp, sd) in enumerate([(150, 560, 230, 58, 13.0, 541), (640, 515, 290, 66, 15.0, 548), (905, 600, 210, 50, 11.0, 555)]):
        c = cached(f'e_ncl{i}', lambda w=w, h=h, sd=sd: _ncloud(w, h, sd))
        nd = ts_node(c, D_CLOUD, sx, sy)
        nd.pos = (lambda t, b=nd.pos(0), sp=sp: (b[0] + sp * (t - TS), b[1]))
        L.append(nd)
    # dağlar
    L.append(k_node(cached(ck('e_mtnf3'), _mtn_far), D_MF, MTN_BOX[D_MF]))
    L.append(k_node(cached(ck('e_mtnn2'), lambda: _mtn(D_MN, _ridge_near, cn('mtnn'), 'deep', mixc('indigo', 'lav', 0.3), 570, haze=0.5)), D_MN, MTN_BOX[D_MN]))
    # vadi: tarlalar, ırmak, ağaçlar, köy; pencere ışıkları ve ırmak parıltısı (döngü)
    vimg, vm = cached(ck('e_valley2'), _valley, meta=True)
    val = k_node(vimg, D_VAL, VAL_BOX, VAL_K)
    gl = cached('e_wglow', _wglow)
    rng = np.random.default_rng(17)
    for i, (wx, wy) in enumerate(vm['windows']):
        per = 2.5 + 2.0 * rng.random(); ph = rng.random() * 6.28
        val.children.append(Node(gl, anchor=(gl.width / 2, gl.height / 2), pos=((wx - VAL_BOX[0]) * VAL_K, (wy - VAL_BOX[1]) * VAL_K),
                                 scale=0.5 * VAL_K, alpha=(lambda t, per=per, ph=ph: 0.82 + 0.18 * math.sin(2 * math.pi * t / per + ph))))
    dash = cached('e_dash', lambda: _dash(10, 2.0))
    rp = np.array(vm['river'], np.float32)
    for i in range(24):
        u = rng.random() * (len(rp) - 1.01); j = int(u); f = u - j
        p = rp[j] * (1 - f) + rp[j + 1] * f
        per = 1.8 + rng.random() * 1.8; ph = rng.random() * 6.28
        sc_ = 0.55 + 0.8 * (j / len(rp))
        val.children.append(Node(dash, anchor=(dash.width / 2, dash.height / 2), pos=(float(p[0] + rng.normal() * 2), float(p[1])), scale=sc_,
                                 alpha=(lambda t, per=per, ph=ph: max(0.0, math.sin(2 * math.pi * t / per + ph)) ** 2 * 0.8)))
    for i, (sx, sy, w, h, sp) in enumerate([(380, 840, 600, 70, 9.0), (900, 865, 560, 64, -7.0), (160, 905, 640, 80, 8.0)]):
        mi = cached(f'e_mist{i}c', lambda w=w, h=h, i=i: _mist(w, h, 560 + i * 5))
        wx, wy = s2w(D_VAL, sx, sy, TS); z = cam(TS)[2] ** D_VAL
        val.children.append(Node(mi, anchor=(mi.width / 2, mi.height / 2), pos=(lambda t, wx=wx, wy=wy, sp=sp: ((wx - VAL_BOX[0] + sp * (t - TS)) * VAL_K, (wy - VAL_BOX[1]) * VAL_K)),
                                 scale=VAL_K / z, alpha=0.8))
    L.append(val)
    # tepe düzlüğü (alt: geniş plan, üst: yakın plan) ve ışık dairesi
    for j, (box, k) in reversed(list(enumerate(PLT_BOXES))):
        L.append(k_node(cached(ck(f'e_plateau{j}'), lambda box=box, k=k: _plateau(box, k)), 1.0, box, k))
    L.append(Node(None, hook=PoolHook(), depth=1.0))
    L.append(Node(cached('e_mansh', lambda: _shadow_blob(150, 12, 0.6)), anchor=(156, 18), pos=(MAN[0] + 30, MAN[1] + 2), depth=1.0))   # çimdeki temas gölgesi (bezin altında)
    # sofra bezi: adamın önünde, fenerin altında; plan başından beri serili (gece tonu), ışıklı yüzü ışık dairesini izler
    cln = cached('e_cloth_n', _cloth_night)
    L.append(Node(cln, anchor=(cln.width / 2, (CLOTH_RY + 6) * CLOTH_K), pos=CLOTH_C, scale=1 / CLOTH_K, depth=1.0))
    L.append(Node(None, hook=ClothHook(cached('e_cloth_l', _cloth_lit)), depth=1.0))
    ks = cached('e_kneesh', lambda: _soft_shadow(78, 11, 0.7))            # dizin bez üstündeki yumuşak gölgesi
    L.append(Node(ks, anchor=(ks.width / 2, ks.height / 2), pos=(MAN[0] + 118, MAN[1] + 1), depth=1.0))
    # düzlüğün uzak kenarında ot öbekleri: 3-5'li düzensiz kümeler, boylar ±%40, dipte blok yok; rüzgârla eğilir
    tuf = [cached(f'e_tf{i}', lambda i=i: _clump_pair(900 + i, w=62, h=86, n=7)[0]) for i in range(4)]
    tft = [cached(f'e_tf{i}t', lambda i=i: _clump_pair(900 + i, w=62, h=86, n=7)[1]) for i in range(4)]
    rng = np.random.default_rng(31)
    spots = []
    for cx_ in (40, 250, 330, 640, 905, 1180, 1300, 1560, 1790, 1985):
        for j in range(int(rng.integers(3, 6))):
            x = cx_ + rng.normal() * 26
            spots.append((x, float(plateau_edge([x])[0]) + 4 + rng.random() * 12, 0.62 + 0.5 * rng.random()))
    for i, (gx, gy, sc_) in enumerate(sorted(spots, key=lambda p: p[1])):
        gf = (lambda t, gx=gx, gy=gy: WIND(t, gx, gy))
        L.append(Node(tuf[i % 4], anchor=(39, 94), pos=(gx, gy), scale=sc_, rot=sway_rot(1.6, 2.3 + (i % 4) * 0.45, i * 1.7, gf, 6.0), depth=1.0,
                      children=[Node(tft[i % 4], alpha=(lambda t, gf=gf: 0.85 * gf(t)))]))
    # düzlük yüzeyinde (ışık dairesinin dışında, bandın üstünde) birkaç alçak ot öbeği
    pc = [cached(f'e_pc{i}', lambda i=i: _clump_pair(940 + i, w=70, h=70, n=8, spread=0.1, lean_k=1.0)[0]) for i in range(3)]
    pct = [cached(f'e_pc{i}t', lambda i=i: _clump_pair(940 + i, w=70, h=70, n=8, spread=0.1, lean_k=1.0)[1]) for i in range(3)]
    for i, (gx, gy, sc_) in enumerate(sorted(_place_rows([(948, 150, 0.55, 0.8), (985, 190, 0.65, 0.95), (1022, 210, 0.75, 1.0)], -60, 2060, 77, cl=(1, 3)),
                                              key=lambda p: p[1])):
        if 300 < gx < 1060: continue                       # ışık dairesi ve adam bölgesi boş kalır
        gf = (lambda t, gx=gx, gy=gy: WIND(t, gx, gy))
        L.append(Node(pc[i % 3], anchor=(43, 78), pos=(gx, gy), scale=sc_, rot=sway_rot(1.8, 2.6 + (i % 3) * 0.4, i * 1.3, gf, 6.5), depth=1.0,
                      children=[Node(pct[i % 3], alpha=(lambda t, gf=gf: 0.85 * gf(t)))]))
    # meyve fidanları (karanlıkta durur; ışık ulaşınca ısınır, meyveleri belirir) — son karede güvenli alanın içinde
    SHRUBS = [(852.0, 966.0, 1.0, 950), (944.0, 1006.0, 0.85, 960)]      # bezin arkasında ve sağında (bezin üstünde bitmez)
    fr_n = [cached('e_pom', lambda: _fruit('coral', 'e_madder', 'peach', 8, 951)), cached('e_apr', lambda: _fruit('mustard', 'coral', 'cream', 7, 952))]
    fr_spots = [[(42, 40), (78, 30), (108, 48), (60, 62)], [(38, 44), (70, 32), (98, 52), (62, 60), (114, 34)]]
    for si, (sx_, sy_, sc_, sd) in enumerate(SHRUBS):
        n_, l_ = cached(f'e_shr{si}_n', lambda sd=sd: _shrub(sd)[0]), cached(f'e_shr{si}_l', lambda sd=sd: _shrub(sd)[1])
        kids = [Node(l_, alpha=(lambda t, x=sx_, y=sy_: min(1.0, lamp(t)) * reach(t, x, y)))]
        t0s = T_BLOOM[1] if si == 0 else T_BLOOM[2]
        for j, (fx, fy) in enumerate(fr_spots[si]):
            fi = fr_n[si]
            kids.append(Node(fi, anchor=(fi.width / 2, fi.height * 0.62), pos=(fx + SHRUB_OFF[0], fy + SHRUB_OFF[1]), rot=sway(3, 2.4 + j * 0.3, j),
                             scale=(lambda t, t0=t0s + 0.06 * j: pop(t, t0, 0.15))))
        gf = (lambda t, x=sx_, y=sy_: WIND(t, x, y))
        L.append(Node(n_, anchor=SHRUB_ANC, pos=(sx_, sy_), scale=sc_, rot=sway_rot(0.8, 3.3, si, gf, 1.8), depth=1.0, children=kids))
    # çiçekler (açar): bezin ön kenarının çevresinde, dairenin içinde; eteğin en az 40 px önünde
    blooms = [cached('e_bloom0', lambda: _bloom(961)), cached('e_bloom1', lambda: _bloom(962, base='rose', sh='coral', center='cream')),
              cached('e_bloom2', lambda: _bloom(963, base='cream', sh='lav', center='mustard', r=11, stem=28))]
    FLOWERS = [(T_BLOOM[0], 576, 1056, 1), (T_BLOOM[0] + 0.07, 618, 1071, 2), (T_BLOOM[0] + 0.14, 850, 1067, 2), (T_BLOOM[0] + 0.1, 891, 1050, 1),
               (T_BLOOM[2] + 0.06, 597, 1065, 0), (T_BLOOM[2] + 0.12, 871, 1059, 0)]
    for i, (t0, fx, fy, bi) in enumerate(FLOWERS):
        b = blooms[bi]
        gf = (lambda t, fx=fx, fy=fy: WIND(t, fx, fy))
        L.append(Node(b, anchor=(b.width / 2, b.height), pos=(fx, fy), depth=1.0, rot=sway_rot(2.5, 2.2 + i * 0.27, i, gf, 4.0),
                      scale=(lambda t, t0=t0: pop(t, t0, 0.16))))
    # fener: gölge, sönük/yanık gövde, alev, ışıma (yalnız fenerin çevresinde, kısa yarıçaplı yoğun degrade)
    LS = 0.95; lk = 2.5
    lam_n = cached('e_lantern_n', lambda: _lantern(False)); lam_l = cached('e_lantern_l', lambda: _lantern(True))
    lanc = (lam_n.width / 2, lam_n.height - 4 * lk)
    L.append(Node(cached('e_lampsh2', lambda: _soft_shadow(36, 6.5, 0.75)), anchor=(40, 10), pos=(LAMP[0] - 6, LAMP[1] + 1), depth=1.0))
    hl = cached('e_halo2', lambda: _halo(64))           # ışıma fenerin ARKASINDA: fener gövdesi net kalır
    L.append(Node(hl, anchor=(hl.width / 2, hl.height / 2), pos=(LAMP[0], LAMP[1] - 38 * LS), depth=1.0,
                  alpha=lambda t: 0.85 * min(1.0, lamp(t)), scale=lambda t: 0.92 + 0.08 * ease_out((t - T_LAMP) / 0.6)))
    L.append(Node(lam_n, anchor=lanc, pos=LAMP, scale=LS / lk, depth=1.0))
    L.append(Node(lam_l, anchor=lanc, pos=LAMP, scale=LS / lk, depth=1.0, alpha=lambda t: min(1.0, lamp(t))))
    fl = cached('e_flame', _flame)
    L.append(Node(fl, anchor=(fl.width / 2, fl.height - 2 * 3), pos=(LAMP[0], LAMP[1] - 33 * LS), depth=1.0,
                  scale=lambda t: LS / 3 * 0.75 * pop(t, T_LAMP, 0.18), sy=lambda t: 1 + 0.07 * math.sin(t * 13.1) + 0.05 * math.sin(t * 7.7 + 1),
                  rot=lambda t: 3.0 * math.sin(t * 5.3) + 2.0 * math.sin(t * 9.1 + 0.5)))
    # meyveler bezin ÜSTÜNDE belirir (57.7 ayva, 58.05 yeşil elma, 58.4 üzüm): fenerin iki yanında iki küçük öbek; ışık fenerden gelir
    qui = cached('e_cqui', lambda: _cfruit('mustard', 'bread', 'cream', 11, 981)); appl = cached('e_cappl', lambda: _cfruit('emerald', 'leaf2', 'cream', 8.5, 982, dirx=0.8))
    grp_ = cached('e_cgrape', _grapes); shd = cached('e_cfsh2', lambda: _soft_shadow(14, 4.0, 0.62))
    CFRUIT = [(T_BLOOM[0] + 0.04, 770, 1000, qui, 12), (T_BLOOM[0] + 0.12, 795, 999, qui, 12), (T_BLOOM[0] + 0.2, 783, 1010, qui, 12),
              (T_BLOOM[1] + 0.05, 645, 1016, appl, 9), (T_BLOOM[1] + 0.12, 664, 1014, appl, 9), (T_BLOOM[1] + 0.18, 655, 1023, appl, 9),
              (T_BLOOM[2] + 0.02, 822, 1014, grp_, 20)]
    for t0, fx, fy, im_, hw in sorted(CFRUIT, key=lambda f: f[2]):
        sc_ = lambda t, t0=t0: pop(t, t0, 0.16)
        L.append(Node(shd, anchor=(shd.width / 2, shd.height / 2), pos=(fx + 2, fy - 0.5), scale=(lambda t, hw=hw, f=sc_: f(t) * hw / 11), depth=1.0))
        L.append(Node(im_, anchor=(im_.width / 2, im_.height - 4), pos=(fx, fy), scale=(lambda t, f=sc_: 0.5 * f(t)), depth=1.0))
    # adam
    L.append(kneel_figure(pose, MAN))
    # tepenin yakın yamacı (d=1, geniş planın alt bölümü): sık ot öbekleri; bandın altında kalır (her an kontrol edilir)
    slope = [cached(f'e_sl{i}b', lambda i=i: _leaf_clump(1300 + i, w=250, h=220, n=6 + i % 2, wmin=20, wmax=34, dark=0.22)[0]) for i in range(4)]
    slt = [cached(f'e_sl{i}bt', lambda i=i: _leaf_clump(1300 + i, w=250, h=220, n=6 + i % 2, wmin=20, wmax=34, dark=0.22)[1]) for i in range(4)]
    rows = [(1680 + k * 105 + 6 * k * k, 150 + 14 * k, 0.55 + 0.06 * k, 0.8 + 0.08 * k) for k in range(8)]
    sl_items = []
    tchk = [T0 + i * 0.1 for i in range(int((T1 - T0) * 10) + 1)]
    for (x, y, sc_) in _place_rows(rows, -80, 2080, 55, cl=(1, 3)):
        ok = True
        for t in tchk:
            sx, sy = w2s(1.0, x, y, t); z = cam(t)[2]
            if -160 < sx < 1240 and sy > 1000 and sy - 232 * sc_ * z < 1352: ok = False; break
        if ok: sl_items.append((x, y, sc_))
    for i, (gx, gy, sc_) in enumerate(sorted(sl_items, key=lambda p: p[1])):
        gf = (lambda t, gx=gx, gy=gy: WIND(t, gx, gy))
        L.append(Node(slope[i % 4], anchor=(135, 230), pos=(gx, gy), scale=sc_, sx=random_flip(gx, gy), rot=sway_rot(1.8, 2.4 + (i % 4) * 0.4, i * 1.9, gf, 7.0), depth=1.0,
                      children=[Node(slt[i % 4], alpha=(lambda t, gf=gf: 0.9 * gf(t)))]))
    # yakın ön plan (multiplane): karanlık tümsek + iki tonlu geniş yapraklı öbekler + ince ot + birkaç kır çiçeği
    grp = Node(None, pos=(REF[0] - 540, REF[1] - 960), depth=0.0)
    led = cached('e_ledge4', _ledge)
    grp.children.append(Node(led, pos=fg_pos(LEDGE_BOX[0], LEDGE_BOX[1]), scale=fg_scale(1.0)))
    lfc = [cached(f'e_lf{i}', lambda i=i: _leaf_clump(1200 + i, dark=0.12 + 0.06 * (i % 3), n=6 + i % 3)[0]) for i in range(6)]
    lft = [cached(f'e_lf{i}t', lambda i=i: _leaf_clump(1200 + i, dark=0.12 + 0.06 * (i % 3), n=6 + i % 3)[1]) for i in range(6)]
    fgc = [cached(f'e_fc{i}', lambda i=i: _clump_pair(1100 + i, w=130, h=180, n=12, dark=0.35)[0]) for i in range(3)]
    fgt = [cached(f'e_fc{i}t', lambda i=i: _clump_pair(1100 + i, w=130, h=180, n=12, dark=0.35)[1]) for i in range(3)]
    flw = [cached(f'e_nfl{i}b', lambda i=i: _fg_flower(i)) for i in range(3)]
    def ledge_y(x): return float(ledge_edge([x])[0])
    lrows = [(0, 150, 0.36, 0.48), (95, 190, 0.55, 0.75), (220, 240, 0.78, 1.05), (370, 290, 1.0, 1.35), (540, 340, 1.2, 1.6), (730, 380, 1.35, 1.8)]
    items = []
    for (x, dy, sc_) in _place_rows([(r[0], r[1], r[2], r[3]) for r in lrows], FG_X[0], FG_X[1], 63, cl=(1, 3)):
        y = ledge_y(x) + 46 + dy
        if y - 310 * sc_ > 1356: items.append((y, x, 'l', sc_, random_flip(x, y)))
    for (x, dy, sc_) in _place_rows([(40, 120, 0.5, 0.7), (180, 170, 0.7, 0.95), (330, 220, 0.9, 1.2)], FG_X[0], FG_X[1], 65, cl=(1, 2)):
        y = ledge_y(x) + 40 + dy
        if y - 196 * sc_ > 1356: items.append((y + 0.3, x, 'g', sc_, random_flip(x, y)))
    rngf = np.random.default_rng(64)
    for k in range(8):
        x = FG_X[0] + 80 + (FG_X[1] - FG_X[0] - 160) * (k + 0.6 * rngf.random()) / 8
        items.append((ledge_y(x) + 120 + 200 * rngf.random() + 0.5, x, 'f', 1.0 + 0.35 * rngf.random(), 1))
    for n_, (y, x, kind, sc_, fl_) in enumerate(sorted(items)):
        gf = (lambda t, x=x, y=y: WINDP(t, x, y))
        if kind == 'l':
            grp.children.append(Node(lfc[n_ % 6], anchor=(110, 310), pos=fg_pos(x, y), scale=fg_scale(sc_), sx=fl_,
                                     rot=sway_rot(1.4, 2.6 + (n_ % 5) * 0.37, n_ * 1.3, gf, 6.0),
                                     children=[Node(lft[n_ % 6], alpha=(lambda t, gf=gf: 0.85 * gf(t)))]))
        elif kind == 'g':
            grp.children.append(Node(fgc[n_ % 3], anchor=(73, 188), pos=fg_pos(x, y), scale=fg_scale(sc_), sx=fl_,
                                     rot=sway_rot(1.8, 2.3 + (n_ % 4) * 0.4, n_ * 1.1, gf, 7.0),
                                     children=[Node(fgt[n_ % 3], alpha=(lambda t, gf=gf: 0.85 * gf(t)))]))
        else:
            f_ = flw[n_ % 3]
            grp.children.append(Node(f_, anchor=(f_.width / 2, f_.height - 4), pos=fg_pos(x, y), scale=fg_scale(sc_),
                                     rot=sway_rot(2.2, 2.2 + (n_ % 3) * 0.35, n_, gf, 6.0)))
    L.append(grp)
    return Shot(T0, T1, Camera(cam, ref=REF), L, bg=(18, 24, 48))
