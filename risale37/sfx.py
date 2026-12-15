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

def s_whoosh(g):
    n = int(1.1 * SR); x = bp(noise(n), 250, 2200) * env(n, 0.55, 0.5)
    return x * 0.5 * g
def s_pop(g):
    n = int(0.16 * SR); t = np.arange(n) / SR
    f = 560 - 220 * np.minimum(1, t / 0.08)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / 0.035) * env(n, 0.004, 0.05, 1.0)
    x += lp(noise(n), 1800) * np.exp(-t / 0.01) * 0.15
    return lp(x, 3000) * 0.35 * g
def s_wing(g):
    n = int(0.6 * SR); t = np.arange(n) / SR
    am = 0.5 + 0.5 * np.sin(2 * np.pi * 11 * t) ** 2
    return bp(noise(n), 400, 3000) * am * env(n, 0.05, 0.35) * 0.35 * g
def s_wind(g):
    n = int(2.2 * SR); return bp(noise(n), 120, 900) * env(n, 1.0, 1.0) * 0.55 * g
def s_water(g):
    n = int(1.6 * SR); x = bp(noise(n), 600, 3500)
    t = np.arange(n) / SR; am = 0.6 + 0.4 * np.sin(2 * np.pi * 3.3 * t + rng.random() * 6) * np.sin(2 * np.pi * 1.7 * t)
    return x * am * env(n, 0.4, 0.6) * 0.3 * g
def s_paper(g):
    n = int(0.45 * SR); x = bp(noise(n), 1500, 6500)
    t = np.arange(n) / SR; am = (rng.random(n) < 0.004).astype(float); am = lp(am, 60) * 40
    return x * np.clip(0.3 + am, 0, 1) * env(n, 0.02, 0.2) * 0.3 * g
def s_cloth(g):
    n = int(0.5 * SR); return bp(noise(n), 200, 2500) * env(n, 0.12, 0.3) * 0.35 * g
def s_wood(g):
    n = int(0.25 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) + lp(noise(n), 1200) * np.exp(-t / 0.008) * 0.4
    return lp(x, 2500) * 0.3 * g
def s_glow(g):
    n = int(1.4 * SR); x = bp(noise(n), 2500, 7000) * env(n, 0.7, 0.6) * 0.18
    return x * g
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
    events += [(CLOSE_T0 + 0.05, 'whoosh_soft', 0.35, 'kapanış'), (CLOSE_T0 + 1.0, 'paper', 0.4, 'kapanış')]
    for t, k, g, code in events:
        f = KIND.get(k)
        if f is None: print('bilinmeyen efekt', k); continue
        x = f(g); i = int(t * SR)
        pan = rng.uniform(-0.25, 0.25)
        j = min(N, i + len(x))
        L[i:j] += x[:j - i] * (1 - pan); R[i:j] += x[:j - i] * (1 + pan)
    # çok hafif hava yatağı (gece biraz daha koyu)
    bed = lp(noise(N), 500) * 0.06
    L += bed; R += lp(noise(N), 500) * 0.06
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
