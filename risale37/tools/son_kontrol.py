# Son kontrol yardımcıları: python3 tools/son_kontrol.py VIDEO OUTDIR
import sys, os, json, subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
pr = sp.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels:format=duration',
             '-of', 'json', src], capture_output=True, text=True).stdout
print(pr)
def grab(t, w=None):
    raw = sp.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                 capture_output=True).stdout
    im = Image.frombytes('RGB', (1080, 1920), raw)
    return im
M = json.load(open('manalar.json'))
# eşzaman: her mana girişinde ve 0,3 sn öncesinde bant kırpıntısı
rows = []
for m in M:
    g = m['giris']
    a = grab(g - 0.3).crop((40, 1060, 1040, 1360)).resize((500, 150))
    b = grab(g).crop((40, 1060, 1040, 1360)).resize((500, 150))
    row = Image.new('RGB', (1000, 170), (0, 0, 0)); row.paste(a, (0, 20)); row.paste(b, (500, 20))
    ImageDraw.Draw(row).text((5, 2), f"{g:.2f}  (−0,3 | giriş)  {m['mana']}", fill=(255, 255, 0))
    rows.append(row)
for i in range(0, len(rows), 9):
    part = rows[i:i + 9]
    sheet = Image.new('RGB', (1000, 170 * len(part)))
    for j, r in enumerate(part): sheet.paste(r, (0, 170 * j))
    sheet.save(f'{out}/esz_{i // 9}.png')
# kontak: 0,5 sn (tek geçişte çözülür)
raw = sp.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'fps=2:round=down,scale=135:240:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
th = [Image.fromarray(x) for x in np.frombuffer(raw, np.uint8).reshape(-1, 240, 135, 3)]; ts = np.arange(len(th)) * 0.5
cols = 16
for p in range(0, len(th), cols * 4):
    part = th[p:p + cols * 4]
    sheet = Image.new('RGB', (135 * cols, 260 * ((len(part) + cols - 1) // cols)))
    for j, im in enumerate(part):
        x, y = 135 * (j % cols), 260 * (j // cols)
        sheet.paste(im, (x, y + 20)); ImageDraw.Draw(sheet).text((x + 3, y + 3), f'{ts[p + j]:.1f}', fill=(255, 255, 0))
    sheet.save(f'{out}/kontak_{p // (cols * 4)}.png')
print('dinamiklik (anlatım):'); sp.run(['python3', 'tools/dinamiklik_olc.py', src, '91.7'])
print('ses:'); r = sp.run(['ffmpeg', '-v', 'info', '-nostats', '-i', src, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
print('\n'.join(r.stderr.splitlines()[-14:]))
