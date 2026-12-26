# Yakınlaşmanın sabit noktası (cx, cy) için yazının çevresindeki zeminin parlaklığı: harf çevresi halkasında karşıtlık (WCAG oranı) — en zayıf %10
import sys, os; W='/tmp/claude-0/s/070624501087/scratchpad/w2'; sys.path.insert(0,W); os.chdir(W)
import numpy as np, cv2, yuva, yazi, json
from PIL import Image
im=Image.open('../yz_gelen/47-1/47-1_gorsel.png'); w,h=im.size; o=max(1080/w,1920/h)
K=[Image.fromarray(np.asarray(im)[...,c].astype(np.float32),'F') for c in range(3)]
lin=lambda v: np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
L=lambda f: (lin(np.clip(f,0,1))*np.array([.2126,.7152,.0722])).sum(-1)
yv=yuva.YUVA[0]; Y0,Y1=1120,1300
def karsitlik(cx,cy,yak=.09):
    r=[]
    for t in (65.45,65.9,66.4,66.9,67.4,67.9,68.2):
        i=yuva.kare(t)-yuva.kare(yv['t0']); b=yuva.kutu(w,h,o,i/149,yak,cx,cy); s=(b[3]-b[1])/1920; bb=(b[0],b[1]+Y0*s,b[2],b[1]+Y1*s)
        z=np.dstack([np.asarray(k.resize((1080,Y1-Y0),Image.LANCZOS,box=bb)) for k in K])/255
        F=np.zeros((1920,1080,3),np.float32); F[Y0:Y1]=z; G=yazi.yazi_bas(F,t); S=yazi.yazi_bas(np.zeros_like(F),t); g=(S.max(-1)/.98)[Y0:Y1]
        m=(g>.5).astype(np.uint8); halka=(cv2.dilate(m,np.ones((13,13),np.uint8))>0)&(g<.02); Lz=L(G[Y0:Y1]); Lt=L(yazi.FILDISI[None])[0]
        # harf harf: 40 px'lik sütunlar
        xs=np.flatnonzero(m.any(0)); q=[]
        for x in range(xs[0],xs[-1],40):
            v=Lz[:,x:x+40][halka[:,x:x+40]]
            if v.size>60: q.append((Lt+.05)/(np.percentile(v,85)+.05))
        r.append((min(q),np.mean(q)))
    r=np.array(r); return r[:3,0].min(), r[:,0].min(), r[:,1].mean()
if __name__=='__main__':
    print('  cx   cy  | en zayıf harf: hayırlı işlere / hepsi | ortalama')
    for cx in (0,.15,.29,.45,.66,.85,1.0):
        for cy in (0,.12,.24,.46,.75,1.0):
            a,b,c=karsitlik(cx,cy); print(f'{cx:5.2f} {cy:5.2f} | {a:5.2f} {b:5.2f} | {c:5.2f}')
