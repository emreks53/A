# Kontursuz, yalnız yumuşak gölge: geometri (9 px %62 iki kat + 22 px %40, 1 px aşağı; CSS yarıçapı → sigma = yarısı) ve ton denemesi
import sys; sys.path.insert(0,'yz_bak'); sys.path.insert(0,'.')
import numpy as np, cv2, json, yazi_dene as D
from yazi_dene import *
O=kapsamalar(); hx=lambda s: np.array([int(s[i:i+2],16) for i in (1,3,5)],np.float32)/255
def golgeli(g2,boy,ton='#2B2118',kat=((4.5,.62),(4.5,.62),(11.,.40)),dy=1.0):
    g=cv2.resize(g2,None,fx=1/SS,fy=1/SS,interpolation=cv2.INTER_AREA); s=cv2.warpAffine(g,np.float32([[1,0,0],[0,1,dy]]),(g.shape[1],g.shape[0]),flags=cv2.INTER_LINEAR); ac=np.ones_like(g)
    for r,op in kat: ac*=1-cv2.GaussianBlur(s,(0,0),r)*op
    d=(1-ac)*(1-g); return yazi.FILDISI[None,None]*g[...,None]+hx(ton)[None,None]*d[...,None],(g+d)[...,None],g
V={'eski (teslim edilen)':eski,'kontur %55 (once)':lambda g,b:D.yeni(g,b,.55,yum=1.0,sik=(5.,.85),gen=(13,.40)),
   'golge #2B2118':lambda g,b:golgeli(g,b,'#2B2118'),'golge #1F2B26':lambda g,b:golgeli(g,b,'#1F2B26'),'golge #000 (sahnenin kendi koyusu)':lambda g,b:golgeli(g,b,'#000000'),
   'sig9 #1F2B26':lambda g,b:golgeli(g,b,'#1F2B26',((9.,.62),(9.,.62),(22.,.40)))}
if __name__=='__main__':
    print(' '*36,*[f'm{i:02d}'.rjust(9) for i in range(1,21)])
    for ad,f in V.items():
        r=[]
        for i in range(1,21):
            z=cv2.imread(f'yz_bak/zemin/m{i:02d}.png')[1020:1400,:,::-1].astype(np.float32)/255; P,A,g=f(O[i],78); r.append(olc(P+z*(1-A),g))
        print(f'{ad:36s}',*[f'{a:3.1f}/{b:4.1f}'.rjust(9) for a,b in r])
    S=[]
    for i,(x0,y0,w,h) in ((11,(540,135,250,110)),(13,(290,135,250,110)),(3,(420,135,250,110)),(4,(380,135,250,110))):
        z=cv2.imread(f'yz_bak/zemin/m{i:02d}.png')[1020:1400,:,::-1].astype(np.float32)/255; sat=[]
        for ad,f in V.items():
            P,A,g=f(O[i],78); u=(np.clip(P+z*(1-A),0,1)*255+.5).astype(np.uint8)[y0:y0+h,x0:x0+w,::-1]; u=cv2.resize(u,None,fx=2.2,fy=2.2,interpolation=cv2.INTER_CUBIC); cv2.putText(u,ad,(6,18),0,.5,(0,0,0),3); cv2.putText(u,ad,(6,18),0,.5,(255,255,255),1); sat.append(u)
        S.append(np.vstack(sat))
    cv2.imwrite('yz_bak/golge_zoom.png',np.hstack(S))
