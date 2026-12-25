# Sınır kareleri: önceki çizimin plan bitiminden sonra da düzgün sürdüğünü gösterir
import sys, os, time; W='/tmp/claude-0/s/070624501087/scratchpad/w2'; sys.path.insert(0, W); os.chdir(W)
import numpy as np, cv2, render
IND={z['plan']:i for i,z in enumerate(render.ZAMAN)}
def yaz(p, ts, ad):
    im=[]; once=None
    for t in ts:
        t0=time.time(); f=render.yukle(IND[p]).ciz(t); u=np.clip(f*255+.5,0,255).astype(np.uint8)
        d=None if once is None else float(np.abs(u.astype(int)-once.astype(int)).mean()); once=u
        print(p, round(t,3), 'fark', d, round(time.time()-t0,2),'s')
        k=cv2.resize(cv2.cvtColor(u,cv2.COLOR_RGB2BGR),(432,768),interpolation=cv2.INTER_AREA); cv2.putText(k,f'{p} {t:.2f}',(8,34),0,1,(255,255,255),3); cv2.putText(k,f'{p} {t:.2f}',(8,34),0,1,(0,0,0),1); im.append(k)
    cv2.imwrite(f'yz_deneme/{ad}.jpg', np.hstack(im))
yaz('p07', [63.4667, 63.5, 63.5333, 63.7, 63.9333], 'sinir_p07')
yaz('p10', [89.7667, 89.8, 89.8333, 90.1, 90.5333], 'sinir_p10')
