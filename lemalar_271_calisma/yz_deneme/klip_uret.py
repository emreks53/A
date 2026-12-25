# Deneme klipleri (yalnız düzeni sınamak için; hiçbir teslimde kullanılmaz)
import numpy as np, cv2, subprocess, os
D='/tmp/claude-0/s/070624501087/scratchpad/w2/yz_deneme'
def yaz(yol, w, h, fps, n, fn, etiket, ses=True):
    c=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-']
    if ses: c+=['-f','lavfi','-i',f'sine=frequency=440:duration={n/fps}']
    c+=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p']+(['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv'] if etiket else [])+['-c:v','libx264','-crf','12','-c:a','aac','-shortest',yol]
    p=subprocess.Popen(c,stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(fn(i/fps,i).tobytes())
    p.stdin.close(); assert p.wait()==0
foto=cv2.cvtColor(cv2.imread(f'{D}/../kapanis_ozgun.png'),cv2.COLOR_BGR2RGB); H,W=foto.shape[:2]
def f1(t,i):   # fotoğraf üzerinde yavaş ilerleme: gerçekçi zeminde yazı ve geçiş görünümü
    z=(720/W)*(1.05+.035*t); M=np.float32([[z,0,360-z*W/2],[0,z,640-z*H*.42]]); return cv2.warpAffine(foto,M,(720,1280),flags=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
R=[(200,60,40),(60,160,70),(40,90,190),(235,225,200),(128,128,128),(24,28,32),(180,140,90),(90,60,130)]
def f2(t,i):   # renk yamaları + kare numarası (12 bit)
    a=np.full((1920,1080,3),(96,104,98),np.uint8)
    for k,c in enumerate(R): a[200+(k//4)*260:430+(k//4)*260, 40+(k%4)*255:270+(k%4)*255]=c
    for b in range(12): a[1500:1580, 60+b*80:130+b*80]=255 if (i>>b)&1 else 0
    x=int(60+t*100); a[1700:1760,x:x+60]=(250,250,250); return a
yaz(f'{D}/klip_a.mp4',720,1280,24,121,f1,False); yaz(f'{D}/klip_b.mp4',1080,1920,30,240,f2,True); print('tamam')
