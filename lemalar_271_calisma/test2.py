import time, numpy as np, cv2
from ogeler import *
t0=time.time()
tv=Tuval(1080,1920,1.0,seed=1)
gok(tv,0,700,PAL['gok_ust'],PAL['gok_ufuk'],seed=1)
bulut(tv,230,300,360,120,seed=3); bulut(tv,900,170,260,80,seed=4)
tepe(tv,tepe_siluet(-20,1100,640,500,seed=2),'#9DBFD0','#8DB5B8',seed=2)
tepe(tv,tepe_siluet(-20,1100,690,590,seed=5,tepe_say=2),'#7DB48A','#64A070',seed=5)
yy=np.mgrid[0:tv.H,0:tv.W][0].astype(np.float32)
tv.boya(tv.maske_poly(np.array([(-20,672),(300,664),(700,668),(1100,660),(1100,730),(-20,738)])), renk_rampa(np.clip((yy-660)/80,0,1),['#9CCB6E','#6FAE58']), aci=0, boylar=((14,60,1),(8,30,.7)),seed=7)
govde(tv, bezier(np.array([(588,712),(595,640),(585,560),(560,500)]),20), bezier(np.array([(634,712),(626,640),(636,560),(662,500)]),20), PAL['gövde'], PAL['gövde_k'], seed=8)
for p in [[(590,560),(540,500),(500,460)],[(630,560),(690,500),(730,470)],[(612,540),(615,470),(610,420)]]:
    dal(tv,np.array(p),12,PAL['gövde_k'],seed=9)
kum=[(500,420,95),(620,360,115),(740,420,95),(560,470,80),(690,475,80),(610,300,80),(450,480,55),(790,480,55)]
tac(tv,kum,['#9C7A9E','#DB9FB5','#F4CAD6','#FFF3F1'],seed=10,en=8,delik=0.06)
nehir(tv,np.array([(-20,728),(1100,722),(1100,880),(-20,900)]),'#8DBFDD','#4A86AE',seed=11)
model=renk_rampa(np.clip((yy-870)/1050,0,1),['#C59A55','#A77A42','#7A5734'])
tv.boya(tv.maske_poly(np.array([(-20,885),(400,868),(1100,880),(1100,1940),(-20,1940)])), model, aci=-0.04, boylar=((18,90,1),(10,50,.7)),jit=0.015,seed=12)
kaya(tv,390,1080,230,70,seed=13)
ihtiyar_arkadan(tv,390,1050,1.25,seed=20)
tv.doku(0.045)
cv2.imwrite('k2.png',cv2.cvtColor(tv.rgb,cv2.COLOR_RGB2BGR))
print(time.time()-t0)
