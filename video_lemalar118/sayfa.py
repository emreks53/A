# python3 sayfa.py CIKTI ad:x0,y0,x1,y1:en …   (kırpıntılardan karşılaştırma sayfası)
import sys
from PIL import Image
G=1990; R=[]; x=y=hh=0
for q in sys.argv[2:]:
    n,b,w=q.split(':'); b=tuple(map(int,b.split(','))) if b else (0,0,1080,1920); w=int(w)
    i=Image.open(f'test/k{n}.png').convert('RGB').crop(b); i=i.resize((w,int(w*(b[3]-b[1])/(b[2]-b[0]))),Image.LANCZOS)
    if x+w>G: x=0; y+=hh+6; hh=0
    R.append((i,x,y)); x+=w+5; hh=max(hh,i.height)
W=Image.new('RGB',(G,y+hh),'white')
for i,a,b in R: W.paste(i,(a,b))
W.save(sys.argv[1])
