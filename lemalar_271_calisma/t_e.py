import sys,time; t=time.time(); ik=sys.argv[1]
from dunya_e import *; from motor import *
G=genis(ik); print('g',round(time.time()-t,1)); N=e_nehir(ik,G); print('n',round(time.time()-t,1)); B=e_beri(ik); print('b',round(time.time()-t,1))
MS=meyve_sprite(G['P'],ik); X,Y,s=MEYVE; my=meyve_yerleri(34,7)
L=G['uzak']+[G['zemin'],G['duvar']]+[k for n in G['nesneler'] for k in n[2]]+[('parcacik',lambda t:[(spr(MS[i%3],X+a*s,Y+b*s,0,.52*s*.95,1,.80),t) for i,(a,b) in enumerate(my)])]+[N]+B
S=[]
for cam in ((540,960,1.0),(330,930,1.9)):
    f=Plan('t',0,1,L,Kamera(lambda t:cam)).ciz(.5); S.append(cv2.resize((f.clip(0,1)*255).astype(np.uint8)[...,::-1],(720,1280),interpolation=cv2.INTER_AREA))
cv2.imwrite(f'cizimler/t_e_{ik}.jpg',np.hstack(S),[cv2.IMWRITE_JPEG_QUALITY,90])
