"""Source caption for the closing photo (transparent 1080x1920 PNG): cream letters with a soft dark halo, gold rule."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = 'fonts/'
out = sys.argv[1]
W, H = 1080, 1920
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
gold, cream = (232, 199, 126, 255), (255, 248, 236, 255)
f1 = ImageFont.truetype(F + 'EBGaramondSemiBold.ttf', 44)
f2 = ImageFont.truetype(F + 'EBGaramondMedium.ttf', 70)
f3 = ImageFont.truetype(F + 'CormorantGaramondMediumItalic.ttf', 56)
def spaced(y, s, f, col, sp):
    w = sum(f.getlength(c) for c in s) + sp * (len(s) - 1); x = (W - w) / 2
    for c in s: d.text((x, y), c, font=f, fill=col, anchor='ls'); x += f.getlength(c) + sp
spaced(905, 'Risale-i Nur', f1, gold, 2)
d.line([(W/2 - 232, 940), (W/2 - 22, 940)], fill=gold, width=2); d.line([(W/2 + 22, 940), (W/2 + 232, 940)], fill=gold, width=2)
d.polygon([(W/2, 933), (W/2 + 7, 940), (W/2, 947), (W/2 - 7, 940)], fill=gold)
d.text((W/2, 1018), 'İman ve Küfür Muvazeneleri', font=f2, fill=cream, anchor='ms')
d.text((W/2, 1090), 'sf. 155', font=f3, fill=cream, anchor='ms')
a = txt.split()[3]
halo = Image.new('RGBA', (W, H), (18, 30, 12, 0)); halo.putalpha(a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.62)))
Image.alpha_composite(halo, txt).save(out)
