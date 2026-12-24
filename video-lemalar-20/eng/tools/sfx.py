# Ses efekti izi: yumuşak, doğal, müziksiz. Kullanım: python3 sfx.py events.json ses_voice.wav out_sfx.wav
# events.json: [{t, k, sfx, sid}] ; yalnız sfx alanı 'none' olmayanlar seslendirilir.
import sys, json, numpy as np, soundfile as sf
from scipy import signal

SR = 48000
END = 118.0
rng = np.random.default_rng(20)

def noise(n): return rng.standard_normal(n)
def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], btype='band', output='sos'); return signal.sosfilt(sos, x)
def lp(x, f, order=2):
    sos = signal.butter(order, f / (SR / 2), btype='low', output='sos'); return signal.sosfilt(sos, x)
def hp(x, f, order=2):
    sos = signal.butter(order, f / (SR / 2), btype='high', output='sos'); return signal.sosfilt(sos, x)
def env(n, a, r, shape=2.0):
    t = np.linspace(0, 1, n); ia = int(n * a)
    e = np.ones(n)
    if ia > 0: e[:ia] = np.sin(np.linspace(0, np.pi / 2, ia)) ** shape
    ir = int(n * r)
    if ir > 0: e[-ir:] = np.cos(np.linspace(0, np.pi / 2, ir)) ** shape
    return e
def sweep_noise(dur, f0, f1, f2, q=1.4):
    """zamanla merkez frekansı f0->f1->f2 kayan bant gürültüsü (STFT maskesi)"""
    n = int(dur * SR); x = noise(n + 4096)
    f, tt, Z = signal.stft(x, SR, nperseg=2048)
    u = np.clip(tt / dur, 0, 1)
    fc = np.where(u < 0.4, f0 + (f1 - f0) * (u / 0.4), f1 + (f2 - f1) * ((u - 0.4) / 0.6))
    M = np.exp(-0.5 * (np.log((f[:, None] + 1) / fc[None, :]) / (0.45 * q)) ** 2)
    _, y = signal.istft(Z * M, SR, nperseg=2048)
    return y[:n]
def pan(x, p):  # p: -1..1 (dizi ya da sabit)
    p = np.broadcast_to(p, x.shape)
    l = np.cos((p + 1) * np.pi / 4); r = np.sin((p + 1) * np.pi / 4)
    return np.stack([x * l, x * r], 1)
def norm(x, peak=1.0): m = np.max(np.abs(x)) + 1e-9; return x / m * peak

# ---------- sesler ----------
def s_whoosh(dur=1.6, d=1):
    y = sweep_noise(dur, 260, 1300, 420, 1.3) * env(int(dur * SR), 0.42, 0.58, 1.6)
    y = norm(lp(y, 5000)) * 0.9
    return pan(y, np.linspace(-0.45 * d, 0.45 * d, len(y)))
def s_sand(dur=1.8):
    n = int(dur * SR); y = bp(noise(n), 1800, 7000) * 0.6
    grains = np.zeros(n); idx = rng.integers(0, n, int(dur * 260)); grains[idx] = rng.uniform(0.3, 1, len(idx)) * rng.choice([-1, 1], len(idx))
    grains = bp(grains, 2500, 7500)
    y = (y * (0.5 + 0.5 * lp(np.abs(noise(n)), 6)) + grains * 2.2) * env(n, 0.35, 0.55, 1.5)
    y = norm(lp(y, 8000)) * 0.55
    return pan(y, np.linspace(0.4, -0.4, n))
def s_wing(n_flap=5):
    out = np.zeros(int(0.12 * SR * n_flap + SR * 0.2))
    for i in range(n_flap):
        L = int(0.07 * SR); b = bp(noise(L), 350, 1700) * np.hanning(L) * (1 - i / (n_flap + 1))
        st = max(0, int(i * 0.115 * SR + rng.uniform(-0.01, 0.01) * SR)); e2 = min(len(out), st + L); out[st:e2] += b[:e2 - st]
    return pan(norm(lp(out, 6000)) * 0.5, -0.2)
def s_cloth(dur=0.45):
    n = int(dur * SR); e = np.concatenate([np.hanning(n // 2), np.hanning(n - n // 2) * 0.6])
    y = bp(noise(n), 700, 3800) * e
    return pan(norm(y) * 0.42, 0.1)
def s_water(dur=1.6):
    n = int(dur * SR); y = bp(noise(n), 250, 1400) * (0.6 + 0.4 * np.sin(np.linspace(0, 9, n)) ** 2) * env(n, 0.5, 0.5, 1.6)
    return pan(norm(lp(y, 3500)) * 0.4, 0)
def s_drop():
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 750 + 850 * (1 - np.exp(-t / 0.012))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / 0.055) * 0.5
    y += bp(noise(n), 300, 1200) * np.exp(-((t - 0.09) / 0.05) ** 2) * 0.25   # küçük halka sesi
    y += lp(noise(n), 400) * np.exp(-t / 0.03) * 0.4                           # yumuşak dokunuş
    return pan(norm(lp(y, 6000)) * 0.45, 0)
def s_fire(dur):
    n = int(dur * SR); base = lp(noise(n), 500) * 0.35
    cr = np.zeros(n); idx = rng.integers(0, n, int(dur * 14)); cr[idx] = rng.uniform(0.2, 1, len(idx))
    cr = bp(cr, 1200, 6000) * 6
    y = (base + cr) * env(n, 0.15, 0.15, 1)
    return pan(norm(lp(y, 7000)) * 0.35, -0.15)
def s_wind(dur=2.4):
    n = int(dur * SR); y = sweep_noise(dur, 180, 520, 240, 1.8) * env(n, 0.45, 0.55, 1.5)
    return pan(norm(y) * 0.6, np.linspace(-0.3, 0.3, n))
def s_grow(dur=0.9):
    n = int(dur * SR); y = sweep_noise(dur, 400, 1600, 2600, 1.1) * env(n, 0.3, 0.6, 1.4)
    rs = np.zeros(n); idx = rng.integers(0, n, 30); rs[idx] = rng.uniform(0.2, 1, len(idx)); rs = bp(rs, 1500, 5000) * 3
    return pan(norm(y + rs) * 0.4, 0.15)
def s_pop():
    n = int(0.12 * SR); t = np.arange(n) / SR
    y = lp(noise(n), 900) * np.exp(-t / 0.018) + np.sin(2 * np.pi * 260 * t) * np.exp(-t / 0.02) * 0.3
    return pan(norm(y) * 0.32, rng.uniform(-0.3, 0.3))
def s_stone(dur=1.0):
    n = int(dur * SR); y = np.zeros(n)
    for _ in range(14):
        L = int(rng.uniform(0.03, 0.09) * SR); st = int(rng.uniform(0, dur * 0.7) * SR)
        y[st:st + L] += lp(noise(L), rng.uniform(300, 900)) * np.hanning(L) * rng.uniform(0.3, 1)
    y = lp(y, 1800) * env(n, 0.02, 0.4)
    return pan(norm(y) * 0.5, -0.1)
def s_leaves(dur=1.1):
    """kuru yaprak hışırtısı: düzensiz, yumuşak kümeler"""
    n = int(dur * SR); y = np.zeros(n)
    for _ in range(int(dur * 34)):
        L = int(rng.uniform(0.012, 0.05) * SR); st = int(rng.beta(1.6, 2.2) * (n - L)); y[st:st + L] += bp(noise(L), 1500, rng.uniform(4200, 6800)) * np.hanning(L) * rng.uniform(0.2, 1)
    y = lp(y + bp(noise(n), 900, 3200) * 0.12, 6800) * env(n, 0.25, 0.5, 1.3)
    return pan(norm(y) * 0.42, np.linspace(-0.25, 0.3, n))
def s_steps(n_step=4, gap=0.36):
    """kumda adım: tok başlangıçsız, yumuşak kum basışı"""
    out = np.zeros(int((n_step * gap + 0.4) * SR))
    for i in range(n_step):
        L = int(0.2 * SR); e = np.concatenate([np.hanning(int(L * 0.5))[:int(L * 0.25)], np.linspace(1, 0, L - int(L * 0.25)) ** 1.8])
        b = (bp(noise(L), 500, 2600) + lp(noise(L), 380) * 0.5) * e[:L]; st = int((i * gap + rng.uniform(-0.015, 0.015) + 0.02) * SR); out[st:st + L] += b * rng.uniform(0.75, 1)
    return pan(norm(lp(out, 4500)) * 0.4, np.linspace(-0.15, 0.15, len(out)))
def s_seeds(dur=0.55):
    """tohum serpme: havada kısa hışırtı + yere düşen seyrek taneler"""
    n = int(dur * SR); g = np.zeros(n); idx = (rng.beta(2.2, 2.0, 60) * (n - 1)).astype(int); g[idx] = rng.uniform(0.25, 1, len(idx)) * rng.choice([-1, 1], len(idx))
    y = bp(g, 1500, 5200) * 5 + bp(noise(n), 900, 3200) * np.hanning(n) * 0.35
    return pan(norm(lp(y, 6200)) * 0.36, np.linspace(0, 0.3, n))
def s_air(dur=0.9, d=-1):
    """kayan yıldız: kısa, alçak bir hava geçişi (parıltı/tınlama yok)"""
    n = int(dur * SR); y = sweep_noise(dur, 420, 900, 300, 1.2) * env(n, 0.35, 0.6, 1.7)
    return pan(norm(lp(y, 3200)) * 0.5, np.linspace(0.5 * -d, 0.5 * d, n))
def s_lap(dur=6.0):
    """kıyıya vuran çok hafif su / akan dere zemini"""
    n = int(dur * SR); t = np.arange(n) / SR; m = 0.45 + 0.55 * lp(np.abs(noise(n)), 1.6); m = m / (np.max(m) + 1e-9)
    y = bp(noise(n), 320, 1700) * m * (0.7 + 0.3 * np.sin(2 * np.pi * t / 3.1) ** 2) * env(n, 0.12, 0.16, 1)
    return pan(norm(lp(y, 2600)) * 0.3, 0.1)
def s_sahil(dur=5.7):
    """kapanış: sakin koyun kıyı sesi + zeytin yapraklarında hafif esinti (ezgisiz, çok kısık)"""
    n = int(dur * SR); t = np.arange(n) / SR; f = 2 * np.pi * t / 3.3
    kabar = lambda ph: 0.40 + 0.60 * np.clip(np.sin(f - ph), 0, 1) ** 1.5                       # ~3,3 sn'de bir yumuşakça kabaran dalga
    kopuk = lambda ph: np.clip(np.sin(f - ph - 0.5), 0, 1) ** 3                                   # çekilirken ince köpük
    L = bp(noise(n), 150, 1400) * kabar(0.7) + bp(noise(n), 1500, 4200) * kopuk(0.7) * 0.42; R = bp(noise(n), 150, 1400) * kabar(0.95) + bp(noise(n), 1500, 4200) * kopuk(0.95) * 0.42
    y = np.zeros(n)
    for _ in range(int(dur * 16)):
        k = int(rng.uniform(0.02, 0.07) * SR); st = int(rng.uniform(0, 1) * (n - k)); y[st:st + k] += bp(noise(k), 1800, rng.uniform(3800, 5600)) * np.hanning(k) * rng.uniform(0.1, 0.6)
    x = np.stack([L + y * 0.30, R + y * 0.18], 1); x = lp(x.T, 5200).T * env(n, 0.24, 0.20, 1.4)[:, None]
    return x / (np.max(np.abs(x)) + 1e-9) * 0.3
def s_paper(dur=0.4): return s_cloth(dur)

GEN = {'whoosh': s_whoosh, 'sand': s_sand, 'wing': s_wing, 'cloth': s_cloth, 'water': s_water, 'drop': s_drop,
       'leaves': s_leaves, 'steps': s_steps, 'seeds': s_seeds, 'air': s_air, 'lap': s_lap, 'sahil': s_sahil, 'wind': s_wind, 'grow': s_grow, 'pop': s_pop, 'stone': s_stone, 'paper': s_paper}
GAIN = {'leaves': 0.7, 'steps': 0.55, 'seeds': 0.6, 'air': 0.55, 'lap': 0.4, 'sahil': 0.86, 'whoosh': 0.58, 'sand': 0.8, 'wing': 0.7, 'cloth': 0.6, 'water': 0.7, 'drop': 0.6, 'wind': 0.8, 'grow': 0.7, 'pop': 0.5, 'stone': 0.8, 'paper': 0.5, 'fire': 0.6}

OVR = {('S07', 'riders', 0): ('wind', {'dur': 2.0}), ('S08', 'petal', 0): ('paper', {}), ('S10', 'star', 0): ('air', {}), ('S12', 'dry', 0): ('leaves', {'dur': 1.3}),
       ('S13', 'flowerBend', 0): ('paper', {}), ('S14', 'caravan', 0): ('steps', {}), ('S14', 'bushDry', 0): ('leaves', {'dur': 1.2}), ('S15', 'walk', 0): ('steps', {}), ('S15', 'sow', 0): ('seeds', {})}
BEDS = [(44.6, 'lap', {'dur': 10.0}), (54.95, 'lap', {'dur': 5.6}), (108.3, 'lap', {'dur': 5.0}), (112.25, 'sahil', {'dur': 5.75})]   # vaha gölü, havuz, dere, kapanıştaki koy

def main():
    ev = json.load(open(sys.argv[1])); seen = {}
    for e in ev:
        i = seen.get((e['sid'], e['k']), 0); seen[(e['sid'], e['k'])] = i + 1
        o = OVR.get((e['sid'], e['k'], i))
        if o: e['sfx'], e['kw'] = o[0], o[1]
    # kamera yolculuklarının sesi hareketin gerçek süresi kadar sürer (tepe noktası hızın tepe anına denk gelir)
    WD = {3.6: 2.0, 15.1: 1.2, 22.5: 2.5, 38.1: 1.3, 39.25: 2.9, 71.6: 2.9, 82.0: 2.3, 87.35: 1.7, 89.75: 1.4, 97.05: 2.2}
    for e in ev:
        if e.get('sfx') == 'whoosh' and round(e['t'], 2) in WD: e['dur'] = WD[round(e['t'], 2)]
    ev += [{'t': t, 'sfx': k, 'kw': kw, 'sid': '-', 'k': 'bed'} for t, k, kw in BEDS]
    voice, vsr = sf.read(sys.argv[2])
    out = np.zeros((int(END * SR), 2))
    def add(x, t, g=1.0):
        st = int(t * SR); e = min(len(out), st + len(x));
        if st < len(out): out[st:e] += x[:e - st] * g
    # zemin: çok hafif çöl rüzgârı (tonal değil)
    n = len(out); bed = lp(noise(n), 420) * (0.55 + 0.45 * np.sin(np.linspace(0, 2 * np.pi * 7, n) + 1.3))
    bed = norm(bed) * 0.05; out += pan(bed, 0)
    for e in ev:
        k = e.get('sfx', 'none')
        if k in (None, 'none'): continue
        if k == 'fire': add(s_fire(e.get('dur', 3.5)), e['t'], GAIN['fire']); continue
        if k not in GEN: continue
        x = GEN[k](**e.get('kw', {})) if k != 'whoosh' else s_whoosh(e.get('dur', 1.6), e.get('dir', 1))
        lead = 0.25 if k == 'whoosh' else 0.0   # whoosh hareketin biraz önünde başlar
        add(x, max(0, e['t'] - lead), GAIN[k])
    # konuşma sırasında 4–5 dB bastırma
    v = voice if voice.ndim == 1 else voice.mean(1)
    if vsr != SR: v = signal.resample_poly(v, SR, vsr)
    a = lp(np.abs(v), 6); a = a / (np.percentile(a, 95) + 1e-9)
    duck = np.ones(len(out)); m = min(len(a), len(out)); g = np.clip(a[:m] * 1.8, 0, 1)
    duck[:m] = 10 ** (-4.5 * g / 20)
    duck = lp(duck, 3)
    out *= duck[:, None]
    out = lp(out.T, 9000).T
    # 8–10 kHz üstü kısılır; çok yumuşak başlangıç/bitiş
    out[:int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
    out[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None] ** 2
    sf.write(sys.argv[3], out.astype(np.float32), SR, subtype='FLOAT')
main()
