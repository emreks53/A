# kapanis_hazirla.py — kullanıcının eklediği kapanış fotoğrafını 9:16'ya kırpar ve kapanis_foto.png olarak yazar.
# kullanım: python3 kapanis_hazirla.py GIRDI [--merkez-x 0.5] [--merkez-y 0.5] [--olcek 1.0]
#   merkez-x/y: kırpma penceresinin merkezi (0–1, görsele göre); olcek<1: daha dar pencere (yakın plan)
# Çıktı en az 1215×2160 (yakınlaşma payı); kaynak küçükse Lanczos ile büyütülür ve uyarı verilir.
import sys, argparse
from PIL import Image

p = argparse.ArgumentParser()
p.add_argument('girdi')
p.add_argument('--merkez-x', type=float, default=0.5)
p.add_argument('--merkez-y', type=float, default=0.5)
p.add_argument('--olcek', type=float, default=1.0)
p.add_argument('--cikti', default='kapanis_foto.png')
A = p.parse_args()

im = Image.open(A.girdi).convert('RGB')
w, h = im.size
# kaynağa sığan en büyük 9:16 pencere
cw = min(w, h * 9 / 16) * A.olcek
ch = cw * 16 / 9
cx = min(max(A.merkez_x * w, cw / 2), w - cw / 2)
cy = min(max(A.merkez_y * h, ch / 2), h - ch / 2)
kutu = (round(cx - cw / 2), round(cy - ch / 2), round(cx + cw / 2), round(cy + ch / 2))
kirp = im.crop(kutu)
hedef_w = max(1215, kirp.width)
hedef_w -= hedef_w % 9                       # 9:16 tam bölünsün
hedef = (hedef_w, hedef_w * 16 // 9)
if kirp.size != hedef:
    kirp = kirp.resize(hedef, Image.LANCZOS)
kirp.save(A.cikti)
print(f'kaynak {w}×{h} → kırpma {kutu} ({kutu[2]-kutu[0]}×{kutu[3]-kutu[1]}) → {hedef[0]}×{hedef[1]} {A.cikti}')
if kutu[2] - kutu[0] < 1080:
    print('UYARI: kırpılan bölge 1080 pikselden dar; büyütme netliği düşürebilir')
