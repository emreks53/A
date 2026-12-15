# son_kontrol.py VIDEO ÇIKTI_KLASÖRÜ — bitmiş videodan denetim kareleri ve kontak sayfaları
import sys, os, json, subprocess as sp
from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
FPS = 30

def kare(t):
    n = round(t * FPS)
    raw = sp.run(['ffmpeg', '-v', 'error', '-ss', f'{n / FPS + 0.001:.4f}', '-i', src, '-frames:v', '1',
                  '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return Image.frombytes('RGB', (1080, 1920), raw)

# 1) eşzaman: her mana için giriş−0,3 ve giriş anı (bant bölgesi)
M = json.load(open('manalar.json', encoding='utf-8'))
satirlar = []
for m in M:
    a = kare(m['giris'] - 0.3).crop((0, 1030, 1080, 1330)).resize((540, 150))
    b = kare(m['giris']).crop((0, 1030, 1080, 1330)).resize((540, 150))
    satirlar.append((m, a, b))
for p in range(0, len(satirlar), 12):
    grup = satirlar[p:p + 12]
    c = Image.new('RGB', (1100, len(grup) * 170), (25, 25, 25)); d = ImageDraw.Draw(c)
    for i, (m, a, b) in enumerate(grup):
        y = i * 170
        c.paste(a, (0, y + 16)); c.paste(b, (560, y + 16))
        d.text((4, y + 2), f"{m['mana']}  giriş {m['giris']:.2f}: sol −0,3 sn, sağ giriş anı", fill=(255, 255, 255))
    c.save(f'{out}/eszaman_{p // 12}.png')

# 2) 0,5 sn aralıklı kontak sayfaları
anlar = [i * 0.5 for i in range(int(float(sys.argv[3]) * 2) + 1)] if len(sys.argv) > 3 else []
for p in range(0, len(anlar), 40):
    grup = anlar[p:p + 40]
    c = Image.new('RGB', (135 * 10, 256 * 4), (25, 25, 25)); d = ImageDraw.Draw(c)
    for i, t in enumerate(grup):
        im = kare(min(t, float(sys.argv[3]) - 1 / FPS)).resize((135, 240))
        x, y = (i % 10) * 135, (i // 10) * 256
        c.paste(im, (x, y)); d.text((x + 3, y + 242), f'{t:.1f}', fill=(255, 255, 255))
    c.save(f'{out}/kontak_{p // 40}.png')
print('tamam')
