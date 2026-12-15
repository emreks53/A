import time, numpy as np, skia
from PIL import Image
from stil import *; from motor import *; from figur import *
t=time.time()
fg=Figur(seed=11)
print('parcalar', time.time()-t)
S=skia.Surface(1800,1100); cv=S.getCanvas(); cv.clear(skia.Color(*C('yer')[:3]))
# yürüyüş fazları (x(t)=280*t, adım 280 → faz=t)
w=fg.yuruyen(lambda t: 230*t)
for i,ph in enumerate([0.0,0.25,0.5,0.75]):
    cv.save(); cv.translate(150+i*200,520); cv.scale(1.1,1.1); cv.translate(-230*ph,0)
    w.ciz(cv, ph); cv.restore()
# durmuş + kol kaldırılmış
st=fg.yuruyen(lambda t: 0.0, kol_ac=lambda t: -78)
cv.save(); cv.translate(980,520); cv.scale(1.1,1.1); st.ciz(cv,0); cv.restore()
# tesbihli ayakta
ts=fg.ayakta_tesbihli(0,cek=cekis([0.2]))
cv.save(); cv.translate(1200,520); cv.scale(1.1,1.1); ts.ciz(cv,1.0); cv.restore()
# diz çökmüş
dz=fg.diz_cokmus(0,cek=cekis([0.2]))
cv.save(); cv.translate(1420,520); cv.scale(1.1,1.1); dz.ciz(cv,1.0); cv.restore()
# büyük yakın: diz çökmüş 3x
cv.save(); cv.translate(300,1080); cv.scale(2.6,2.6); dz.ciz(cv,2.0); cv.restore()
# büyük ayakta 2.4x, aynalı
ts2=fg.ayakta_tesbihli(0,flip=True)
cv.save(); cv.translate(1000,1080); cv.scale(2.4,2.4); ts2.ciz(cv,1.0); cv.restore()
# küçük 0.4x
for i in range(5):
    cv.save(); cv.translate(1350+i*80,1060); cv.scale(0.4,0.4); dz.ciz(cv,i*0.3); cv.restore()
arr=S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
Image.fromarray(arr).save('test/figur_test.png'); print(time.time()-t)
