import time, numpy as np, skia
from PIL import Image
from stil import *; from ogeler import *; from ogeler2 import *
t=time.time()
k=Katman(2400,1400,res=1.0,seed=5)
gok(k,0,0,2400,700)
acik_zemin(k,0,700,2400,1400)
duvar(k,0,1100,700)
tac_kapi(k,550,700)
kapi_kanadi(k,550,700,True); kapi_kanadi(k,550,700,False)
k.c.save(); k.c.translate(700,450); k.g.save(); k.g.translate(700,450); anahtar(k); k.c.restore(); k.g.restore()
for i,(x,y) in enumerate([(1250,150),(1380,200)]):
    k.c.save(); k.c.translate(x,y); k.g.save(); k.g.translate(x,y); guvercin_kanat(k,True); guvercin_govde(k); guvercin_kanat(k); k.c.restore(); k.g.restore()
hurma(k,1250,700,300,seed=1); hurma(k,1350,700,260,seed=2)
cit(k,1150,1500,700,60)
gul_cali(k,1650,700,140,90,seed=3)
kasaba(k,1450,2350,620,s=1.0,seed=4)
ic_duvar(k,1500,2400,720,1400,1100)
pencere_cerceve(k,1950,1040,220,280)
kursu_mushaf(k,1950,1300)
arr=k.bitir()
Image.fromarray(arr).save('test/ogeler2_test.png'); print(time.time()-t)
