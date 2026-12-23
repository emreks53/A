import time,sys; t=time.time()
from doga import *
P=IKLIM['gunes']
tv=Tv(280,150,1000,800,1.6)
print('import',round(time.time()-t,1)); t=time.time()
genclik_taci(tv,640,745,.78,P,'arka'); print('arka',round(time.time()-t,1)); t=time.time()
genclik_dallari(tv,640,745,.78,P); print('dal',round(time.time()-t,1)); t=time.time()
genclik_taci(tv,640,745,.78,P,'on'); print('on',round(time.time()-t,1))
cv2.imwrite('cizimler/t_agac.png',tv.goster('#8CC3E6'))
