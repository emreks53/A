# Bitmiş mp4'ün son kontrolü: teknik özellikler, mana eşzamanı (giriş anı ve 0,3 sn öncesi), kontak sayfaları, ilk/son kare, ses.
import sys, json, subprocess as sp, numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
V = sys.argv[1]; CK = 'cizimler/son'; os.makedirs(CK, exist_ok=True); OFF = .5; FPS = 30
print(sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size,bit_rate:stream=codec_name,profile,level,width,height,pix_fmt,r_frame_rate,nb_frames,duration,sample_rate,channels,bit_rate,color_space,color_primaries,color_transfer,color_range', '-of', 'compact', V], capture_output=True, text=True).stdout)
FN = 'yazi/font'; 
fontlar = [os.path.join(r, f) for r, _, fs in os.walk('.') for f in fs if f.lower().endswith(('.ttf', '.otf'))]; fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
def kare(n, w=1080, h=1920):       # n: kare numarası (0 tabanlı) → tam o kare
    n = int(n); t = max(0, (n - 2) / FPS); f = sp.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, (n - .3) / FPS):.4f}', '-i', V, '-frames:v', '1', '-vf', f'scale={w}:{h}:in_color_matrix=bt709:out_range=pc:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(f, np.uint8).reshape(h, w, 3)
K = json.load(open('manalar_kapsam.json')); P = []
for i, k in enumerate(K):
    n1 = int(round((k['giris'] + OFF) * FPS)); n0 = int(round((k['giris'] + OFF - .3) * FPS)); a, b = kare(n0), kare(n1)
    p = Image.new('RGB', (900, 190), (20, 20, 20)); d = ImageDraw.Draw(p); d.text((8, 4), f"{i+1}. {k['kelimeler']} → {k['mana']}   (−0,3 sn | giriş {k['giris']+OFF:.2f})", font=fnt, fill=(255, 220, 120))
    for j, im in enumerate((a, b)): p.paste(Image.fromarray(cv2.resize(im[1020:1300, 100:940], (445, 148), interpolation=cv2.INTER_AREA)), (2 + j * 450, 36))
    P.append(np.array(p))
for s in range(2): cv2.imwrite(f'{CK}/mana_{s+1}.png', np.hstack([np.vstack(P[s * 10:s * 10 + 5]), np.vstack(P[s * 10 + 5:s * 10 + 10])])[..., ::-1])
cv2.imwrite(f'{CK}/ilk.png', kare(0)[..., ::-1]); cv2.imwrite(f'{CK}/son.png', kare(3326)[..., ::-1])
# 0,5 sn aralıklı kontak sayfaları (her sayfa 40 kare)
o = sp.run(['ffmpeg', '-v', 'error', '-i', V, '-vf', 'fps=2:round=near,scale=216:384:in_color_matrix=bt709:out_range=pc:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout; o = np.frombuffer(o, np.uint8).reshape(-1, 384, 216, 3); print('kontak kare', len(o))
for s in range(0, len(o), 40):
    q = [o[i].copy() for i in range(s, min(len(o), s + 40))]; [cv2.putText(q[i], f'{(s+i)/2:.1f}', (4, 16), 0, .5, (255, 255, 0), 1) for i in range(len(q))]; q += [np.zeros_like(q[0])] * (40 - len(q)); cv2.imwrite(f'{CK}/kontak_{s//40+1}.png', np.vstack([np.hstack(q[r * 10:r * 10 + 10]) for r in range(4)])[..., ::-1])
# ses
e = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', V, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(e[e.rindex('Summary'):])
# ses ile özgün kayıt arasında kayma: çapraz ilinti
def pcm(y, ss=0): return np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', y, '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
x, y = pcm('ses.mp3') if os.path.exists('ses.mp3') else pcm('../ses.mp3'), pcm(V); n = 1 << int(np.ceil(np.log2(len(x) + len(y)))); c = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n); k = int(np.argmax(np.abs(c))); k = k - n if k > n // 2 else k; print(f'okuyuş videoda {k/8000:.4f} sn sonra başlıyor (beklenen {OFF}); görüntü/ses farkı {(k/8000-OFF)*1000:.1f} ms')
