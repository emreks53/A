# -*- coding: utf-8 -*-
# Âhiret yerleri için yapay zekâ videosu yuvaları (kullanıcı kararı, 2026-12-25: âhiret, cennet ve cehennemden bahsedilen yerler ÇİZİLMEZ; oralara yapay zekâ videosu konur).
#
#   python3 yuva.py liste                     → yuvaların video saniyesi, süresi ve okunan cümlesi
#   python3 yuva.py hazirla 1 KLIP.mp4 [bas]  → klibi yuvaya hazırlar (yalnız kareye sığdırma + kırpma, 30 fps, BT.709); bas: klibin başlangıç sn'si
#   python3 yuva.py gorsel 1 GORSEL.png [yakınlaşma cx cy] → klip yerine kullanıcının hazır görseli (değiştirilmeden; yalnız yavaş yakınlaşma)
#   python3 yuva.py metin                     → her yuvanın metin katmanı: yz/metin_N.mov (saydam, kayıpsız) — arka plansız
#   python3 yuva.py render [p08,p11]          → yazılı ve yuvalı planların parçaları parca_yz/ altına (kayıpsız); parca/ altındaki özgünlere dokunmaz
#   python3 yuva.py birlestir                 → bütün parçalar → video_sessiz_yz.mp4   (YUVA_ARA=1 … render p11 ve birlestir --ara: klip gelmeden iç denetim)
#   python3 yuva.py ses                       → ses_miks_yz.m4a (yuvada görünmeyen çizimlerin sesleri çıkarılmış)
#   python3 yuva.py cikti AD.mp4              → görüntü + ses
# Kurallar: klip değiştirilmez — renk, hız, keskinlik, gren, ara kare yok. Çizimler silinmez: planlar ve parca/ olduğu gibi durur.
# Bütün zamanlar SES saniyesidir (video t = ses t + 0,5).
import os, sys, json, math, glob, subprocess, time
import numpy as np, cv2
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W)
import render
from render import ZAMAN, OFFSET, yukle
from motor import FW, FH
FPS = 30; YZ = os.path.join(W, 'yz'); PYZ = os.path.join(W, 'parca_yz')

# t0–t1: klip yumuşakça belirir · t2–t3: çizime yumuşakça dönülür · once/sonra: iki yandaki çizim
YUVA = [
    dict(no=1, t0=63.50, t1=63.95, t2=68.05, t3=68.50, once='p07', sonra='p08', cumle='ibadete ve hayrata ve ticaret-i uhreviyeye sarf edilse;'),
    dict(no=2, t0=90.30, t1=90.75, t2=94.85, t3=95.30, once='p10', sonra='p11', cumle='Taşkınlıklarıyla, saadet-i ebediyesini ve hayat-ı uhreviyesini zedeler,'),
]
PLANLAR = ('p01', 'p01b', 'p05', 'p06', 'p07', 'p08', 'p09', 'p10', 'p11', 'kapanis')      # yeniden üretilenler: yuvalar p08 ve p11'de; ötekilerde yalnız yazı yenilendi (yumuşak kontur). p02, p03, p04, p12 yazısız: özgün parça
ARA = bool(os.environ.get('YUVA_ARA'))         # iç denetim: klibi gelmemiş yuvada çizim durur
IND = {z['plan']: i for i, z in enumerate(ZAMAN)}
kare = lambda t: int(round((t + OFFSET) * FPS))
yum = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))

# ------------------------------------------------------------------ klip
def _bilgi(yol):
    r = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate,nb_frames,duration,pix_fmt,color_space,color_range,color_transfer:stream_side_data=rotation:format=duration', '-of', 'json', yol], capture_output=True, text=True, check=True).stdout)
    return r['streams'][0], float(r['streams'][0].get('duration') or r['format']['duration'])

def hazirla(no, yol, bas=0.0, x=0.5, y=0.5):
    """Klibi yuvanın karelerine çözer: yz/klip_N.raw (16 bit RGB, tam aralık). x, y: kırpma yeri (0 sol/üst – 1 sağ/alt)."""
    yv = next(k for k in YUVA if k['no'] == no); n = kare(yv['t3']) - kare(yv['t0']); s, sure = _bilgi(yol); os.makedirs(YZ, exist_ok=True)
    kf = eval(s['avg_frame_rate'].replace('/0', '/1')) if '/' in s['avg_frame_rate'] else float(s['avg_frame_rate'])
    if s.get('color_transfer') in ('smpte2084', 'arib-std-b67'): sys.exit('HDR klip: ton eşleme gerekir, elle bak')
    kalan = sure - bas
    if kalan < n / FPS - 1.5 / max(kf, 1): sys.exit(f'KLİP KISA: {kalan:.2f} sn var, {n / FPS:.2f} sn gerekli')
    mat = {'smpte170m': 'bt601', 'bt470bg': 'bt601', 'bt2020nc': 'bt2020'}.get(s.get('color_space'), 'bt709'); ar = 'pc' if s.get('color_range') == 'pc' else 'tv'
    rgb = s['pix_fmt'].startswith(('rgb', 'bgr', 'gbr')); renk = '' if rgb else f':in_color_matrix={mat}:in_range={ar}:out_range=pc'
    vf = f"trim=start={bas},setpts=PTS-STARTPTS,fps={FPS},tpad=stop_mode=clone:stop_duration=1,scale={FW}:{FH}:force_original_aspect_ratio=increase:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp{renk},crop={FW}:{FH}:(iw-ow)*{x}:(ih-oh)*{y},format=rgb48le"
    cik = os.path.join(YZ, f'klip_{no}.raw'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', yol, '-map', '0:v:0', '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', cik], check=True)
    boy = os.path.getsize(cik) / (FW * FH * 6); assert boy == n, (boy, n)
    json.dump(dict(kaynak=os.path.abspath(yol), bas=bas, x=x, y=y, en=s['width'], boy=s['height'], fps=kf, sure=sure, matris=mat, aralik=ar, kare=n), open(os.path.join(YZ, f'klip_{no}.json'), 'w'), ensure_ascii=False, indent=1)
    print(f"yuva {no}: {s['width']}x{s['height']} {kf:.2f} fps {sure:.2f} sn ({mat}, {ar}) → {n} kare"); return cik

def gorsel(no, yol, yak=0.09, cx=0.66, cy=0.46):
    """Kullanıcının hazır görselini yuvaya koyar: kareyi doldurur, yalnız yavaş ve sabit hızla yakınlaşır (toplam yak). Renk, ton, rötuş, gren yok.
    cx, cy: yakınlaşırken yerinde kalan nokta (0–1). Örnekleme: kayan noktalı Lanczos (PIL, 'F' kipi); yuvarlama olmadığı için titremez."""
    from PIL import Image
    yv = next(k for k in YUVA if k['no'] == no); n = kare(yv['t3']) - kare(yv['t0']); im = Image.open(yol); assert im.mode == 'RGB' and im.getexif().get(274, 1) == 1, (im.mode, dict(im.getexif())); w, h = im.size
    K = [Image.fromarray(np.asarray(im)[..., c].astype(np.float32), 'F') for c in range(3)]; o = max(FW / w, FH / h); os.makedirs(YZ, exist_ok=True); cik = os.path.join(YZ, f'klip_{no}.raw')
    with open(cik, 'wb') as f:
        for i in range(n):
            b = kutu(w, h, o, i / (n - 1), yak, cx, cy); f.write((np.clip(np.dstack([np.asarray(k.resize((FW, FH), Image.LANCZOS, box=b)) for k in K]), 0, 255) * 257 + .5).astype(np.uint16).tobytes())
    json.dump(dict(tur='görsel', kaynak=os.path.abspath(yol), en=w, boy=h, yakinlasma=yak, cx=cx, cy=cy, kare=n), open(os.path.join(YZ, f'klip_{no}.json'), 'w'), ensure_ascii=False, indent=1)
    print(f'yuva {no}: görsel {w}x{h} → {n} kare, büyütme {o:.3f}–{o * (1 + yak):.3f}, yakınlaşma %{yak * 100:.0f} ({(math.exp(math.log(1 + yak) / (n / FPS)) - 1) * 100:.2f} %/sn)'); return cik

def kutu(w, h, o, u, yak, cx, cy):
    """u (0–1) anında kaynağın karede görünen dikdörtgeni (piksel, kayan nokta)."""
    z = o * math.exp(math.log(1 + yak) * u); a, b = FW / z, FH / z; return cx * (w - a), cy * (h - b), cx * (w - a) + a, cy * (h - b) + b

_K = {}
def klip(yv, t):
    no = yv['no']
    if no not in _K: _K[no] = np.memmap(os.path.join(YZ, f'klip_{no}.raw'), np.uint16, 'r').reshape(-1, FH, FW, 3)
    i = min(len(_K[no]) - 1, max(0, kare(t) - kare(yv['t0']))); return _K[no][i].astype(np.float32) / 65535.0

# ------------------------------------------------------------------ kare
def zemin(t):
    """Yazısız kare: yuvada klip, sınırlarda yumuşak geçiş, gerisinde çizimin kendisi."""
    for yv in YUVA:
        if ARA and not os.path.exists(os.path.join(YZ, f"klip_{yv['no']}.json")): continue
        i = IND[yv['sonra']]; bas = ZAMAN[i]['t0']
        if bas - 1e-6 <= t < yv['t0'] - 1e-6: return yukle(IND[yv['once']]).ciz(t)          # önceki çizim klip gelene kadar sürer
        if yv['t0'] - 1e-6 <= t < yv['t3'] - 1e-6:
            k = klip(yv, t)
            if t < yv['t1']: a = yum((t - yv['t0'] + 1 / FPS) / (yv['t1'] - yv['t0'] + 1 / FPS)); return yukle(IND[yv['once']]).ciz(t) * (1 - a) + k * a
            if t > yv['t2']: a = yum((t - yv['t2']) / (yv['t3'] - yv['t2'])); return k * (1 - a) + yukle(i).ciz(t) * a
            return k
    return render.kare_uret(t, None)

def kare_uret(t, yazi_bas): f = zemin(t); return yazi_bas(f, t) if yazi_bas else f

# ------------------------------------------------------------------ metin katmanı (saydam)
def metin():
    import yazi; os.makedirs(YZ, exist_ok=True)
    for yv in YUVA:
        a, b = kare(yv['t0']), kare(yv['t3']); cik = os.path.join(YZ, f"metin_{yv['no']}.mov")
        pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{FW}x{FH}', '-r', str(FPS), '-i', '-', '-c:v', 'png', '-pix_fmt', 'rgba', cik], stdin=subprocess.PIPE)
        for n in range(a, b):
            t = n / FPS - OFFSET; s = yazi.yazi_bas(np.zeros((FH, FW, 3), np.float32), t); b_ = yazi.yazi_bas(np.ones((FH, FW, 3), np.float32), t)
            A = np.clip(1 - (b_ - s).mean(2, keepdims=True), 0, 1); R = np.where(A > 1e-5, s / np.maximum(A, 1e-5), 0)          # iki zeminden saydamlık: birebir aynı yazı
            pr.stdin.write((np.clip(np.dstack([R, A]), 0, 1) * 255 + .5).astype(np.uint8).tobytes())
        pr.stdin.close(); assert pr.wait() == 0; print('metin', cik)

# ------------------------------------------------------------------ render
def main_render(planlar=PLANLAR):
    import render_tam as RT; from multiprocessing import Process, Queue
    os.makedirs(PYZ, exist_ok=True); S = RT.sinirlar(); q = Queue()
    for a in planlar:
        for f in glob.glob(os.path.join(PYZ, f'tam_{a}_*.mp4')): os.remove(f)
        for p in RT.parcalar(a, *S[a]): q.put(p)
    P = [Process(target=_isci, args=(q, k)) for k in range(4)]; [q.put(None) for _ in P]; [p.start() for p in P]; [p.join() for p in P]
    if any(p.exitcode for p in P): sys.exit('HATA: ' + str([p.exitcode for p in P]))
    print('TAMAM', flush=True)

def _isci(q, no):
    import yazi, numba, render_tam as RT; numba.set_num_threads(1); cv2.setNumThreads(1)
    while True:
        i = q.get()
        if i is None: return
        ad, j, a, b = i; yol = os.path.join(PYZ, f'tam_{ad}_{j}.mp4'); t0 = time.time()
        # ara dosya kayıpsız (-qp 0): kullanıcının görseli ara kodlamada değişmez
        pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FW}x{FH}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv444p', *RT.RENK, '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '0', '-threads', '1', yol + '.tmp.mp4'], stdin=subprocess.PIPE)
        for n in range(a, b): pr.stdin.write(np.clip(kare_uret(n / FPS - OFFSET, yazi.yazi_bas) * 255 + .5, 0, 255).astype(np.uint8).tobytes())
        pr.stdin.close(); assert pr.wait() == 0; os.replace(yol + '.tmp.mp4', yol); print(f'[{no}] {ad}_{j} {b - a} kare {time.time() - t0:.0f}s', flush=True)

def kodla(L, cik, crf='18', gop='60'):
    import render_tam as RT; n = len(L)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *[q for d in L for q in ('-i', d)], '-filter_complex', ''.join(f'[{i}:v:0]' for i in range(n)) + f'concat=n={n}:v=1:a=0,format=yuv420p[v]', '-map', '[v]', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-g', gop, '-profile:v', 'high', '-level:v', '4.1', '-refs', '4', *RT.RENK, '-movflags', '+faststart', cik], check=True)

def birlestir(crf='18', ara=False):
    """ara=True: klibi henüz gelmemiş yuvada çizim durur (yalnız iç denetim; teslim edilmez) → video_sessiz_ara.mp4"""
    import render_tam as RT; S = RT.sinirlar(); yer = lambda p, j: os.path.join(PYZ if p in PLANLAR else os.path.join(W, 'parca'), f'tam_{p}_{j}.mp4')
    L = [yer(z['plan'], p[1]) for z in ZAMAN for p in RT.parcalar(z['plan'], *S[z['plan']])]; ek = [d for d in L if not os.path.exists(d)]
    if ek: sys.exit('EKSİK PARÇA: ' + ', '.join(ek))
    # Parçalar AYRI AYRI çözülür (concat süzgeci). concat demuxer kullanma: parçaların kodlama ayarı farklıysa (kayıpsız + CRF) görüntü bozulur.
    kodla(L, os.path.join(W, 'video_sessiz_ara.mp4' if ara else 'video_sessiz_yz.mp4'), crf); print('bitti')

# ------------------------------------------------------------------ ses
# Yuvanın dışı teslim edilen miksin kendisidir (ses_miks.wav, örnek örnek aynı). Yuvada, görünmeyen çizimin sesleri (kumaş, filiz, yağmur) yerine sahneye uygun sakin ortam duyulur;
# geçişte özgün ses resimle birlikte geri gelir. Klibin kendi sesi kullanılmaz (müzik yok kuralı; okuyanın sesi baskın).
CIKAR = [(63.8, 'kumas'), (67.4, 'filiz'), (90.1, 'tasma'), (94.05, 'ruzgar_esinti'), (94.15, 'suya_dusme')]
EKLE = [(90.1, 'tasma', -9.5, 2.6)]
ORTAM_CIKAR = [(63.5, 74.4, 'su_ortam'), (89.8, 98.3, 'su_ortam'), (89.8, 98.3, 'yagmur_ortam')]
ORTAM_EKLE = [(63.5, 68.3, 'su_ortam', -14.5, 0.32), (68.3, 74.4, 'su_ortam', -15.5, 0.3), (63.5, 68.3, 'yaprak_hisirti', -17.0, 0.22, {'gir': .6, 'cik': .6}),
              (89.8, 90.3, 'su_ortam', -11.0, 0.8), (90.3, 98.3, 'su_ortam', -12.5, 0.6), (89.8, 90.45, 'yagmur_ortam', -11.0, 0.6, {'cik': .45})]
SES_GECIS = {1: (63.25, 63.75, 68.05, 68.50), 2: (90.05, 90.55, 94.85, 95.30)}      # özgün → yuva, yuva → özgün

def ses_listesi():
    import ses; ol, orr, vs, _ = ses.planlardan_topla(tam=True); es = lambda o, c: abs(o[0] - c[0]) < 1e-6 and o[1] == c[1]
    for c in CIKAR: assert any(es(o, c) for o in ol), c
    ol = [o for o in ol if not any(es(o, c) for c in CIKAR)] + EKLE; oes = lambda o, c: tuple(o[:3]) == tuple(c)
    for c in ORTAM_CIKAR: assert any(oes(o, c) for o in orr), c
    return sorted(ol, key=lambda o: o[0]), [o for o in orr if not any(oes(o, c) for c in ORTAM_CIKAR)] + ORTAM_EKLE, vs

def ses_yap(yuvalar=(1, 2), ad='ses_miks_yz'):
    import ses; ol, orr, vs = ses_listesi(); ham = os.path.join(W, 'ses_yuva_ham.wav'); ses.miksle(ol, orr, ham, vs, kodla=None, sessiz=True)
    A, B = ses._coz(os.path.join(W, 'ses_miks.wav')), ses._coz(ham); n = A.shape[1]; assert B.shape[1] == n; q = np.zeros(n); s = lambda t: (t + OFFSET) * ses.SR
    for a, b, c, d in (SES_GECIS[k] for k in yuvalar): q = np.maximum(q, np.clip((np.arange(n) - s(a)) / (s(b) - s(a)), 0, 1) * np.clip((s(d) - np.arange(n)) / (s(d) - s(c)), 0, 1))
    Y = np.where(q > 0, A * (1 - q) + B * q, A); cik = os.path.join(W, ad + '.wav'); ses._wav_yaz(cik, Y); return ses.kodla_dogrula(cik, os.path.join(W, ad + '.m4a'))

if __name__ == '__main__':
    a = sys.argv[1:] or ['liste']
    if a[0] == 'liste':
        for k in YUVA: print(f"{k['no']}. {k['t0'] + OFFSET:.2f}–{k['t3'] + OFFSET:.2f} sn ({k['t3'] - k['t0']:.2f} sn; tam görünen {k['t1'] + OFFSET:.2f}–{k['t2'] + OFFSET:.2f}) kare {kare(k['t0'])}–{kare(k['t3']) - 1} | {k['cumle']}")
    elif a[0] == 'hazirla': hazirla(int(a[1]), a[2], float(a[3]) if len(a) > 3 else 0.0)
    elif a[0] == 'metin': metin()
    elif a[0] == 'gorsel': gorsel(int(a[1]), a[2], *map(float, a[3:]))
    elif a[0] == 'render': main_render(a[1].split(',') if len(a) > 1 else PLANLAR)
    elif a[0] == 'birlestir': birlestir(ara='--ara' in a)
    elif a[0] == 'ses': ses_yap()
    elif a[0] == 'cikti':
        for k in YUVA:      # deneme klibiyle yapılmış çıktı teslim adına yazılmaz
            j = json.load(open(os.path.join(YZ, f"klip_{k['no']}.json")))
            if 'yz_deneme' in j['kaynak'] and 'yz_deneme' not in a[1]: sys.exit(f"yuva {k['no']}: deneme klibi duruyor, gerçek klip gerekir")
        import ses; ses.muksle(os.path.join(W, 'video_sessiz_yz.mp4'), os.path.join(W, 'ses_miks_yz.m4a'), os.path.join(W, a[1]))
