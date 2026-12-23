import sys,time; t=time.time()
from dunya_a import *; from motor import *
ik=sys.argv[1] if len(sys.argv)>1 else 'gunes'
U=uzak(ik); print('uzak',round(time.time()-t,1)); K=karsi(ik); print('karsi',round(time.time()-t,1)); N=irmak(ik,U+K); print('nehir',round(time.time()-t,1)); B=beri(ik)+cerceve(ik); print('beri',round(time.time()-t,1))
L=U+K+N+B
for ad,cam in (('gen',(540,960,1.0)),('yak',(660,560,1.9))):
    p=Plan('t',0,1,L,Kamera(lambda t:cam)); t1=time.time(); f=p.ciz(.5); print('kare',round(time.time()-t1,2)); t1=time.time(); f=p.ciz(.6); print('kare',round(time.time()-t1,2))
    cv2.imwrite(f'cizimler/t_{ik}_{ad}.png',(f.clip(0,1)*255).astype(np.uint8)[...,::-1])
