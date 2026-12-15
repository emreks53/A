# Bir planın EVENTS listesini ve kamerasını skill kurallarına göre denetler.
# Kullanım: python3 tools/check_events.py A   (ya da ALL)
import sys, os, json, importlib, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from timeline import SHOTS
M = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'manalar.json'), encoding='utf-8'))
WIN = [(m['giris'] - 0.4, m['giris'] + 0.8, m['mana']) for m in M]

def check(code):
    s = [x for x in SHOTS if x[0] == code][0]
    mod = importlib.import_module(s[3])
    ev = sorted(mod.EVENTS)
    probs = []
    for t, kind, desc in ev:
        if not (s[1] - 1e-6 <= t < s[2]): probs.append(f'{t:.2f} plan aralığı dışında')
        for a, b, mn in WIN:
            if a <= t <= b:
                probs.append(f'{t:.2f} "{desc}" mana penceresinde ({mn!r} {a:.2f}-{b:.2f})')
    ev_nc = [e for e in ev if e[1] != 'cut']
    mains = [t for t, k, d in ev_nc if k in ('main', 'group', 'camera')]
    for i in range(1, len(mains)):
        if mains[i] - mains[i - 1] < 1.0 - 1e-6:
            probs.append(f'{mains[i-1]:.2f} ve {mains[i]:.2f}: iki bağımsız ana olay arası < 1 sn')
    dur = s[2] - s[1]
    rate = len(ev_nc) / dur * 60
    # kamera hareketi: kamera fonksiyonunu örnekle
    sh = mod.build()
    fn = sh.cam.fn
    moving = 0; n = 0; still_run = 0; max_still = 0
    prev = fn(s[1])
    for k in range(1, int(dur * 30)):
        t = s[1] + k / 30
        c = fn(t)
        dz = abs(math.log(c[2] / prev[2])) * 30 * 100
        dxy = math.hypot(c[0] - prev[0], c[1] - prev[1]) * c[2] * 30 / 1080 * 100
        mv = dz > 0.8 or dxy > 0.8
        moving += mv; n += 1
        still_run = 0 if mv else still_run + 1 / 30; max_still = max(max_still, still_run)
        prev = c
    print(f'[{code}] {s[1]:.1f}-{s[2]:.1f}  olay sayısı {len(ev_nc)} (+kesme)  dakikada {rate:.1f} (hedef 25-30)  kamera hareketli %{moving/n*100:.0f} (hedef ≥70)  en uzun durgun kamera {max_still:.1f} sn (≤5)')
    for p in probs: print('  SORUN:', p)
    if not probs: print('  pencere/aralık sorunu yok')

codes = [x[0] for x in SHOTS] if sys.argv[1] == 'ALL' else sys.argv[1:]
for c in codes:
    try: check(c)
    except ModuleNotFoundError as e: print(f'[{c}] modül yok: {e}')
