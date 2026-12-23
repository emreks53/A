# sicrama.py VIDEO [t0_ofset] — kare kare ani belirme/kaybolma ve tek karelik titreme arar (30 fps önizleme; kesmeler hariç).
# Blok (12x20) başına |f_t - f_{t-1}|; komşu karelerin medyanına göre tek karede sivrilen bloklar "sıçrama" sayılır.
import sys, subprocess as sp, numpy as np
src=sys.argv[1]; off=float(sys.argv[2]) if len(sys.argv)>2 else 0.0
W,H=240,420; BX,BY=12,20
raw=sp.run(['ffmpeg','-v','error','-i',src,'-vf',f'scale={W}:{H}:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout
f=np.frombuffer(raw,np.uint8).reshape(-1,H,W).astype(np.int16); n=len(f)
def blk(d): return d.reshape(BY,H//BY,BX,W//BX).mean((1,3))
D=np.zeros((n,BY,BX)); G=np.zeros(n)
for i in range(1,n): a=np.abs(f[i]-f[i-1]); D[i]=blk(a); G[i]=a.mean()
cuts=[i for i in range(1,n) if G[i]>18 and G[i]>4*np.median(G[max(1,i-8):i+9])]
print('kesmeler:',[round(off+c/30,2) for c in cuts])
near=np.zeros(n,bool)
for c in cuts: near[max(0,c-1):c+2]=True
out=[]
for i in range(8,n-8):
    if near[i-6:i+7].any() and near[i]: continue
    idx=[j for j in range(i-6,i+7) if j!=i and not near[j]]
    if len(idx)<6: continue
    med=np.median(D[idx],0); mx=np.max(D[idx],0)
    s=(D[i]>7)&(D[i]>3.2*med+3)&(D[i]>1.35*mx)
    if s.any(): by,bx=np.unravel_index(np.argmax(np.where(s,D[i]-med,0)),s.shape); out.append((i,int(s.sum()),float(D[i][by,bx]),float(med[by,bx]),bx*90+45,by*96+48))
print('sıçrama adayı:',len(out))
for i,c,v,m,x,y in sorted(out,key=lambda q:-q[1]*(q[2]-q[3]))[:40]: print(f'  t={off+i/30:7.2f}  blok {c:3d}  fark {v:5.1f} (komşu {m:4.1f})  yer x~{x} y~{y}')
