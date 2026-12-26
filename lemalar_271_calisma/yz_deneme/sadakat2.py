# Son kodlamadaki yuva karelerini kaynağın aynı kırpım/ölçekteki hâliyle karşılaştırır. Kullanım: sadakat2.py VIDEO kare_kayması
import sys, os, subprocess, json; W='/tmp/claude-0/s/070624501087/scratchpad/w2'; sys.path.insert(0,W); os.chdir(W)
import numpy as np, cv2, yuva
from PIL import Image
V,off=sys.argv[1],int(sys.argv[2]); j=json.load(open('yz/klip_1.json')); im=Image.open(j['kaynak']); w,h=im.size; o=max(1080/w,1920/h)
a,b=1934,2055; p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{(a-off-.3)/30:.4f}','-i',V,'-frames:v',str(b-a),'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE); E=[]
for n in range(a,b):
    f=np.frombuffer(p.stdout.read(1080*1920*3),np.uint8).reshape(1920,1080,3)
    if (n-a)%6: continue
    q=yuva.kutu(w,h,o,(n-1920)/149,j['yakinlasma'],j['cx'],j['cy']); r=np.asarray(im.resize((1080,1920),Image.LANCZOS,box=q)).astype(int); m=np.ones((1920,1080),bool); m[1090:1320,250:830]=False; d=(f.astype(int)-r)[m]; E.append((n,np.abs(d).mean(),np.percentile(np.abs(d),99),*d.mean(0)))
E=np.array(E); print(V,'ortalama fark',E[:,1].mean().round(2),'en çok',E[:,1].max().round(2),'%99',E[:,2].max(),'| renk kayması R,G,B en çok',np.abs(E[:,3:]).max(0).round(2),'| kare kare:',[tuple(x) for x in np.c_[E[::4,0],E[::4,3:].round(1)].tolist()])
