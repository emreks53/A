import time, numpy as np, cv2
from ogeler import *
t0=time.time()
S=1.0
tv=Tuval(1080,1920,S,seed=1)
gok(tv,0,640,PAL['gok_ust'],PAL['gok_ufuk'],seed=1); print('gok',time.time()-t0)
bulut(tv,250,330,330,110,seed=3); bulut(tv,880,190,260,80,seed=4); print('bulut',time.time()-t0)
tepe(tv,tepe_siluet(-20,1100,640,520,seed=2),'#8FB8C9','#7FA9A3',seed=2)
tepe(tv,tepe_siluet(-20,1100,680,600,seed=5,tepe_say=2),'#6FA77C','#5C9467',seed=5)
# karşı kıyı çayır
tv.boya(tv.maske_poly(np.array([(-20,660),(1100,650),(1100,720),(-20,730)])), hexrgb('#7DBA5E'), aci=0, boylar=((12,40,1),(7,22,.7)),seed=7)
# ağaç
govde(tv, bezier(np.array([(585,700),(592,600),(580,520),(560,450)]),20), bezier(np.array([(640,700),(628,600),(640,520),(660,450)]),20), PAL['gövde'], PAL['gövde_k'], seed=8)
lob=lob_bulutu(615,380,230,140,70,40,70,seed=9)
yaprak_kutlesi(tv,lob,['#B08AAE','#E7A9BE','#F6D9E2','#FFF6F4'],seed=10,en=9)
print('agac',time.time()-t0)
nehir(tv,np.array([(-20,720),(1100,708),(1100,880),(-20,900)]),'#7FB2D4','#3F7EA6',seed=11)
# beri kıyı
yy=np.mgrid[0:tv.H,0:tv.W][0].astype(np.float32)/tv.olcek
model=renk_rampa(np.clip((yy-860)/1000,0,1),['#B8955A','#9C7444','#6E5236'])
tv.boya(tv.maske_poly(np.array([(-20,880),(400,860),(1100,875),(1100,1940),(-20,1940)])), model, aci=-0.05, boylar=((16,50,1),(9,28,.8)),seed=12)
adam_arkadan_oturan(tv,380,1040,1.0,seed=20)
print('adam',time.time()-t0)
tv.doku(0.05)
cv2.imwrite('k1.png',cv2.cvtColor(tv.rgb,cv2.COLOR_RGB2BGR))
print(time.time()-t0)
