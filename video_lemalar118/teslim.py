# teslim.py — kapanış fotoğrafı hazır olunca: yalnız kapanışı render eder, anlatıma ekler, sesi bindirir ve teknik denetimi yapar.
# kullanım: python3 teslim.py [--cikti "Lem'alar_118_9x16.mp4"] [--klasor parcalar]
# Anlatım (anlatim_1080.mp4, 0–GECIS_BAS) aynı kodlayıcı ayarlarıyla üretildiği için yeniden kodlanmadan birleştirilir.
import os, sys, json, argparse, subprocess as sp
import kapanis as K
from PIL import Image

p = argparse.ArgumentParser()
p.add_argument('--cikti', default="Lem'alar_118_9x16.mp4")
p.add_argument('--klasor', default='parcalar')
A = p.parse_args()
FPS, GB, SON = 30, K.GECIS_BAS, K.SON_TAM
N1, N2 = round(GB * FPS), round((SON - GB) * FPS)

def calistir(*a, **k): return sp.run(list(map(str, a)), check=True, capture_output=True, text=True, **k)
def olc(yol):
    j = json.loads(calistir('ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', yol).stdout)
    return {s['codec_type']: s for s in j['streams']}, j['format']

assert os.path.exists(K.FOTO_YOL), 'kapanış fotoğrafı yok: kapanışsız ya da geçici görselli video teslim edilmez'
w, h = Image.open(K.FOTO_YOL).size
assert w * 16 == h * 9 and w >= 1215, f'fotoğraf {w}×{h}: 9:16 ve en az 1215×2160 olmalı (kapanis_hazirla.py)'
assert abs(K.SON - SON) < 1e-9, K.SON
v, _ = olc('anlatim_1080.mp4'); assert int(v['video']['nb_read_frames']) == N1, v['video']['nb_read_frames']
sn = float(olc('ses_miks.wav')[1]['duration']); assert abs(sn - SON) < 0.05, f'ses_miks.wav {sn:.2f} sn: kapanış görseli gelince zaman_yaz.py, ses_veri.py ve ses.py yeniden çalıştırılmalı ({SON} sn)'

os.makedirs(A.klasor, exist_ok=True)
kap, sessiz = os.path.join(A.klasor, 'kapanis_1080.mp4'), os.path.join(A.klasor, 'video_sessiz.mp4')
calistir(sys.executable, 'render.py', '--bas', GB, '--son', SON, '--cikti', kap)
liste = os.path.join(A.klasor, 'son_liste.txt')
open(liste, 'w').write(f"file '{os.path.abspath('anlatim_1080.mp4')}'\nfile '{os.path.abspath(kap)}'\n")
calistir('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, '-c', 'copy', sessiz)
calistir('ffmpeg', '-v', 'error', '-y', '-i', sessiz, '-i', 'ses_miks.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
         '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', A.cikti)

# teknik denetim
v, f = olc(A.cikti); g, a = v['video'], v['audio']
hata = []
def kos(ad, dogru, deger):
    print(('  tamam ' if dogru else '  HATA  ') + f'{ad}: {deger}')
    if not dogru: hata.append(ad)
kos('boyut', (g['width'], g['height']) == (1080, 1920), f"{g['width']}×{g['height']}")
kos('kare hızı', g['r_frame_rate'] == '30/1' == g['avg_frame_rate'], g['avg_frame_rate'])
kos('kare sayısı', int(g['nb_read_frames']) == N1 + N2, g['nb_read_frames'])
kos('görüntü', g['codec_name'] == 'h264' and g['pix_fmt'] == 'yuv420p', f"{g['codec_name']} {g['pix_fmt']} {g.get('color_space')}")
kos('ses', a['codec_name'] == 'aac' and a['sample_rate'] == '48000' and a['channels'] == 2, f"{a['codec_name']} {a['sample_rate']} {a['channels']} kanal")
kos('süre', abs(float(f['duration']) - SON) < 0.06, f['duration'])
kos('ses süresi', abs(float(a['duration']) - SON) < 0.06, a['duration'])
kos('başlangıç', abs(float(g['start_time'])) < 0.001 and abs(float(a['start_time'])) < 0.03, f"{g['start_time']} / {a['start_time']}")
bas = open(A.cikti, 'rb').read(200000); kos('faststart', b'moov' in bas, 'moov başta' if b'moov' in bas else 'moov sonda')
boz = sp.run(['ffmpeg', '-v', 'error', '-i', A.cikti, '-f', 'null', '-'], capture_output=True, text=True).stderr.strip()
kos('çözme hatası', not boz, boz[:200] or 'yok')
e = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', A.cikti, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
son = e[e.rindex('Summary:'):]
I = float(son.split('I:')[1].split('LUFS')[0]); T = float(son.split('Peak:')[1].split('dBFS')[0])
kos('ses yüksekliği', abs(I + 14) <= 0.6, f'{I} LUFS'); kos('ses tepesi', T <= -1.0, f'{T} dBTP')
print('dosya', A.cikti, f"{os.path.getsize(A.cikti) / 1e6:.1f} MB", '| hatalar:', hata or 'yok')
sys.exit(1 if hata else 0)
