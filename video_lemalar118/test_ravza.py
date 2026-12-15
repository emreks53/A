import time, numpy as np, skia
from PIL import Image
from stil import *; from ogeler import *
t=time.time()
k=Katman(1024,1024,res=1.0,seed=3)
gok(k,0,0,1024,820)
for (x,y,L,sd) in [(160,180,200,1),(480,95,180,2),(720,215,170,3),(920,330,150,4),(130,390,130,5)]:
    bulut(k,x,y,L,t=15,seed=sd)
acik_zemin(k,0,800,1024,1024)
selvi(k,50,830,520,62,seed=2); selvi(k,975,830,520,62,seed=3)
ravza(k,560,800,olcek=1.0,minare_sol=True)
r=np.random.default_rng(5)
tur=['lale','karanfil','beyaz_gul']
for row,yy in enumerate([870,930,1000]):
    for i in range(12):
        x=40+i*85+(row%2)*42+r.normal(0,4)
        CICEKLER[tur[(i+row)%3]](k,x,yy,16+row*4,egim=r.normal(0,0.08),seed=i+row*20)
arr=k.bitir()
Image.fromarray(arr).save('test/ravza_test.png'); print(time.time()-t)
