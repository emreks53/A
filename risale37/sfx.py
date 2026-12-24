# Ses: okuyanın sesi baskın; müzik yok. Kısık, yumuşak, doğal efektler + çok hafif hava yatağı.
# Çıktı: audio/mix.wav (48 kHz stereo). Seviyeler: ses -16 LUFS, efekt yatağı >=18 LU kısık ve konuşmada 4.5 dB bastırılmış,
# son miks -14 LUFS, tepe <= -1 dBTP.
import os, sys, json, importlib, subprocess, numpy as np
from timeline import SHOTS, OFF, TOTAL, CLOSE_T0
D = os.path.dirname(os.path.abspath(__file__))
SR = 48000
os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
rng = np.random.default_rng(37)

def _filt(x, mag):
    n = len(x); nf = 1 << int(np.ceil(np.log2(max(2, n))))
    X = np.fft.rfft(x, nf); f = np.fft.rfftfreq(nf, 1 / SR)
    return np.fft.irfft(X * mag(f), nf)[:n]

def lp(x, fc, order=2):
    return _filt(x, lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * order)))

def hp(x, fc, order=2): return _filt(x, lambda f: 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * order)))
def bp(x, lo, hi): return lp(hp(x, lo), hi)

def env(n, att, rel, shape=2.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(att, 1e-3)) ** shape
    tail = np.clip((n / SR - t) / max(rel, 1e-3), 0, 1) ** shape
    return e * tail

def noise(n): return rng.standard_normal(n).astype(np.float64)

# ---- efektler: doğal dokular (hava, kumaş, kâğıt, ahşap, yaprak); yumuşak giriş/çıkış, 8 kHz üstü kısık, tiz çınlama/bip yok
def _hann(n, peak=0.45):
    """tepe noktası peak'te olan yumuşak çan (giriş ve çıkış sıfır eğimli)"""
    t = np.arange(n) / max(1, n - 1)
    u = np.where(t < peak, t / peak, (1 - t) / (1 - peak))
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(u, 0, 1))
def _sweep(n, cents, q=0.55):
    """zamanla merkez frekansı kayan yumuşak bant gürültüsü: komşu bantlar gauss ağırlıkla harmanlanır"""
    bands = np.geomspace(140, 3200, 9); x = noise(n); out = np.zeros(n)
    c = np.interp(np.arange(n) / max(1, n - 1), np.linspace(0, 1, len(cents)), np.log2(cents))
    c = lp(np.concatenate([np.full(2000, c[0]), c, np.full(2000, c[-1])]), 12)[2000:2000 + n]
    for f0 in bands:
        w = np.exp(-0.5 * ((np.log2(f0) - c) / q) ** 2)
        out += bp(x, f0 / 1.35, f0 * 1.35) * w
    return out
def _am(n, rate, depth):
    """düzensiz genlik dalgalanması (rastgele, düşük frekanslı)"""
    m = lp(rng.standard_normal(n + 2 * SR), rate)[SR:SR + n]
    m = m / (np.std(m) + 1e-9)
    return np.clip(1 + depth * m, 0.05, 2.5)
def _norm(x, r=0.12):
    return x * r / (np.sqrt(np.mean(x ** 2)) + 1e-9)
def _tail(x): return lp(x, 7500)

def s_whoosh(g):                                  # kamera yolculuğu: hafif hava geçişi
    n = int(1.7 * SR); return _tail(_norm(_sweep(n, [220, 420, 760, 460, 240]) * _hann(n, 0.42))) * 0.95 * g
def s_pop(g):                                     # küçük bir şeyin yumuşakça konması (ahşap/meyve): tok, kısa, tonu belirsiz
    n = int(0.26 * SR); t = np.arange(n) / SR
    f = rng.uniform(132, 168)
    body = np.sin(2 * np.pi * (f * t - 60 * t ** 2)) * np.exp(-t / 0.045)
    tap = bp(noise(n), 350, 1500) * np.exp(-t / 0.014)
    x = body * 0.55 + tap / (np.std(tap[:1200]) + 1e-9) * 0.16
    return _tail(x * env(n, 0.014, 0.09, 1.5)) * 0.42 * g
def s_wing(g):                                    # kanat: seyrekleşen yumuşak hava püfleri
    n = int(1.0 * SR); x = bp(noise(n), 420, 2400); t = np.arange(n) / SR; e = np.zeros(n); tt = 0.03; k = 0
    while tt < 0.86:
        e += np.exp(-0.5 * ((t - tt) / 0.017) ** 2) * (0.96 ** k) * rng.uniform(0.75, 1.0) * np.exp(-tt / 0.6)
        tt += 0.074 + 0.004 * k; k += 1
    return _tail(_norm(x * e, 0.1)) * 0.8 * g
def s_wind(g):                                    # rüzgâr + yaprak hışırtısı
    n = int(3.0 * SR); air = _sweep(n, [180, 320, 480, 300, 190])
    lv = bp(noise(n), 1400, 5200) * _am(n, 9, 0.75) * 0.16
    return _tail(_norm((air / np.std(air) + lv / np.std(lv) * 0.35) * _hann(n, 0.4))) * 1.0 * g
def s_water(g):
    n = int(1.6 * SR); x = bp(noise(n), 500, 2800) * _am(n, 6, 0.5)
    return _tail(_norm(x * _hann(n, 0.4), 0.09)) * 0.8 * g
def s_paper(g):                                   # sayfa: kalkış + yerine oturuş, ince kâğıt kıtırtısı
    n = int(0.85 * SR); t = np.arange(n) / SR
    e = np.exp(-0.5 * ((t - 0.2) / 0.085) ** 2) + 0.7 * np.exp(-0.5 * ((t - 0.55) / 0.07) ** 2)
    x = bp(noise(n), 900, 4800) * _am(n, 28, 0.7) * e
    return _tail(_norm(x, 0.09)) * 0.75 * g
def s_cloth(g):                                   # kumaş: düzensiz sürtünme
    n = int(0.9 * SR); x = bp(noise(n), 260, 2300) * _am(n, 14, 0.55) * _hann(n, 0.35)
    return _tail(_norm(x, 0.1)) * 0.85 * g
def s_wood(g):
    n = int(0.34 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 118 * t) * np.exp(-t / 0.07) + bp(noise(n), 250, 1100) * np.exp(-t / 0.02) * 0.5
    return _tail(x * env(n, 0.014, 0.11, 1.5)) * 0.3 * g
def s_glow(g):                                    # ışık/fener/iman ışığı: sıcak, alçak bir nefes (çınlama ve parıltı yok)
    n = int(1.6 * SR); return _tail(_norm(_sweep(n, [170, 260, 380, 330, 240], 0.7) * _hann(n, 0.5), 0.1)) * 0.85 * g
KIND = dict(whoosh_soft=s_whoosh, pop_soft=s_pop, wing=s_wing, wind=s_wind, water=s_water, paper=s_paper,
            cloth=s_cloth, wood=s_wood, glow=s_glow, chime_soft=s_glow)

def build():
    N = int(TOTAL * SR) + SR
    L = np.zeros(N); R = np.zeros(N)
    events = []
    for code, t0, t1, mod in SHOTS:
        try:
            m = importlib.import_module(mod)
            events += [(t, k, g, code) for t, k, g in getattr(m, 'SFX', [])]
        except Exception as e:
            print('SFX okunamadı', code, e)
    events += [(CLOSE_T0 + 0.05, 'whoosh_soft', 0.35, 'kapanış'), (CLOSE_T0 + 1.6, 'wind', 0.3, 'kapanış')]
    # skill: efekt sayısı olay sayısını geçmez. Kademeli grupların ara adımları sessiz kalır (aynı tür 0,55 sn'den yakınsa),
    # aynı ana binen iki efektten kısığı ve çok kısık olanlar atılır.
    kept = []
    for e in sorted(events, key=lambda e: (e[0], -e[2])):
        if e[2] < 0.17: continue
        if any(k[1] == e[1] and e[0] - k[0] < 0.55 for k in kept) or any(abs(e[0] - k[0]) < 0.12 for k in kept): continue
        kept.append(e)
    print('efekt', len(events), '->', len(kept)); events = kept
    for t, k, g, code in events:
        f = KIND.get(k)
        if f is None: print('bilinmeyen efekt', k); continue
        x = f(g); i = int(t * SR)
        pan = rng.uniform(-0.25, 0.25)
        j = min(N, i + len(x))
        L[i:j] += x[:j - i] * (1 - pan); R[i:j] += x[:j - i] * (1 + pan)
    # çok hafif hava yatağı: her planda biraz başka renk (gündüz bahçesi, açık tepe, gece, şafak, alaca); kesmelerde 0,8 sn'de geçer
    BED = {'A': (900, 1.0), 'B': (900, 0.95), 'C': (700, 0.8), 'D': (1100, 1.15), 'E': (420, 0.8), 'F1': (850, 0.95), 'F2': (1000, 1.0), 'G': (480, 0.85)}
    tt = np.arange(N) / SR
    for ch in (L, R):
        nz = noise(N); slow = _am(N, 0.25, 0.22)
        for code, t0, t1, _ in SHOTS:
            fc, lv = BED[code]; r = 0.8
            w = np.clip((tt - t0 + r / 2) / r, 0, 1) * np.clip(((t1 if code != 'G' else CLOSE_T0 + 1.2) + r / 2 - tt) / r, 0, 1)
            w = w * w * (3 - 2 * w); i0, i1 = int(max(0, t0 - r) * SR), min(N, int((t1 + r + 2) * SR))
            ch[i0:i1] += (hp(lp(nz[i0:i1], fc), 90) * w[i0:i1] * slow[i0:i1]) * 0.05 * lv
        i0 = int((CLOSE_T0 - 0.2) * SR)                 # kapanış: açık hava, kumların üstünde çok kısık esinti
        w = np.clip((tt[i0:] - CLOSE_T0) / 1.2, 0, 1) * np.clip((TOTAL - tt[i0:]) / 1.4, 0, 1)
        ch[i0:] += hp(lp(noise(N - i0), 850), 110) * _am(N - i0, 0.7, 0.35) * w * 0.055
    json.dump([(t, k, g, c) for t, k, g, c in events], open(os.path.join(D, 'audio', 'sfx_events.json'), 'w'), ensure_ascii=False, indent=0)
    return L, R, events

def write_wav(path, L, R):
    x = np.stack([L, R], 1)
    x = np.clip(x, -1, 1)
    (x * 32767).astype('<i2').tofile(path + '.raw')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', path + '.raw', path], check=True)
    os.remove(path + '.raw')

def lufs(path):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = [l for l in o.splitlines() if l.strip().startswith('I:')][-1]
    P = [l for l in o.splitlines() if l.strip().startswith('Peak:')][-1]
    return float(I.split()[1]), float(P.split()[1])

if __name__ == '__main__':
    A = os.path.join(D, 'audio')
    # 1) ses kaydı: 70 Hz altı süz, -16 LUFS (doğrusal kazanç), başa OFF sn sessizlik
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(D, 'ses.mp3'), '-af',
                    f'highpass=f=70,adelay={int(OFF*1000)}|{int(OFF*1000)},apad=whole_dur={TOTAL}', '-ar', str(SR), '-ac', '2', os.path.join(A, 'voice_raw.wav')], check=True)
    I, P = lufs(os.path.join(A, 'voice_raw.wav'))
    gain = -16 - I
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(A, 'voice_raw.wav'), '-af', f'volume={gain:.2f}dB', os.path.join(A, 'voice.wav')], check=True)
    print('ses', I, '->', -16, 'kazanç', round(gain, 2))
    # 2) efekt yatağı
    L, R, ev = build()
    write_wav(os.path.join(A, 'sfx_raw.wav'), L * 0.5, R * 0.5)
    Is, _ = lufs(os.path.join(A, 'sfx_raw.wav'))
    target = -16 - 19.5
    g = 10 ** ((target - Is) / 20)
    # konuşmada 4.5 dB bastırma: ses zarfından
    v = np.fromfile(os.path.join(A, 'voice.wav'), dtype='<i2', offset=78).astype(np.float64)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(A, 'voice.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    vm = np.frombuffer(raw, np.float32).astype(np.float64)
    e = np.sqrt(np.maximum(lp(vm ** 2, 3.0), 0))
    act = np.clip((20 * np.log10(e + 1e-9) + 50) / 12, 0, 1)
    act = lp(act, 2.0)
    duck = 10 ** (-4.5 * act / 20)
    n = min(len(L), len(duck))
    L[:n] *= duck[:n]; R[:n] *= duck[:n]
    write_wav(os.path.join(A, 'sfx.wav'), L * 0.5 * g, R * 0.5 * g)
    Is2, _ = lufs(os.path.join(A, 'sfx.wav'))
    g *= 10 ** ((-16 - 19.0 - Is2) / 20)          # bastırma sonrası yatak: sesten 19 LU kısık (kural: en az 18)
    write_wav(os.path.join(A, 'sfx.wav'), L * 0.5 * g, R * 0.5 * g)
    Is2, _ = lufs(os.path.join(A, 'sfx.wav'))
    print('efekt yatağı', round(Is2, 1), 'LUFS')
    # 3) miks ve son seviye
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(A, 'voice.wav'), '-i', os.path.join(A, 'sfx.wav'),
                    '-filter_complex', 'amix=inputs=2:normalize=0:duration=longest', '-ar', str(SR), os.path.join(A, 'mix_pre.wav')], check=True)
    Im, Pm = lufs(os.path.join(A, 'mix_pre.wav'))
    gm = -14 - Im
    # yalnız seyrek tepeleri yakalayan yumuşak sınırlayıcı (ses karakteri korunur), 4x örneklemede gerçek tepe güvenliği
    for it in range(3):
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(A, 'mix_pre.wav'), '-af',
                        f'volume={gm:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=disabled,aresample=48000',
                        '-t', str(TOTAL), os.path.join(A, 'mix.wav')], check=True)
        I2, P2 = lufs(os.path.join(A, 'mix.wav'))
        if abs(I2 + 14) < 0.25: break
        gm += (-14 - I2)
    print('miks', lufs(os.path.join(A, 'mix.wav')))
