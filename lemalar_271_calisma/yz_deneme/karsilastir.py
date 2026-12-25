# 1) yuva dışı kareler özgün parçalarla aynı mı  2) kare numarası ve renk doğruluğu  3) metin katmanı = doğrudan basılan yazı  4) yuva dışı ses aynı mı
import sys, os, glob, subprocess, numpy as np, cv2
W='/tmp/claude-0/s/070624501087/scratchpad/w2'; sys.path.insert(0,W); os.chdir(W)
import yuva, render_tam as RT, yazi
S=RT.sinirlar(); FW,FH=1080,1920
def ac(yol): return subprocess.Popen(['ffmpeg','-v','error','-i',yol,'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
def oku(p):
    b=p.stdout.read(FW*FH*3); return None if len(b)<FW*FH*3 else np.frombuffer(b,np.uint8).reshape(FH,FW,3)
yuv=[(yuva.kare(k['t0']),yuva.kare(k['t3'])) for k in yuva.YUVA]; p10a=(yuva.kare(89.8),yuva.kare(90.3))
R=[(200,60,40),(60,160,70),(40,90,190),(235,225,200),(128,128,128),(24,28,32),(180,140,90),(90,60,130)]
for ad in yuva.PLANLAR:
    en=0; n_ay=0; hata=[]; renk=0
    for (_,j,a,b) in RT.parcalar(ad,*S[ad]):
        P=ac(f'parca/tam_{ad}_{j}.mp4'); Q=ac(f'parca_yz/tam_{ad}_{j}.mp4')
        for n in range(a,b):
            f,g=oku(P),oku(Q); ic=any(x<=n<y for x,y in yuv) or p10a[0]<=n<p10a[1]
            if not ic: d=float(np.abs(f.astype(np.int16)-g).mean()); en=max(en,d); n_ay+=1
            if ad=='p11' and yuv[1][0]+14<=n<=yuv[1][0]+136:
                kod=sum(1<<q for q in range(12) if g[1540,95+q*80].mean()>140); bek=n-yuv[1][0]+45
                if kod!=bek: hata.append((n,kod,bek))
                for q,c in enumerate(R): renk=max(renk,int(np.abs(g[270+(q//4)*260:360+(q//4)*260,100+(q%4)*255:210+(q%4)*255].reshape(-1,3).mean(0)-c).max()))
    print(ad,'yuva dışı kare',n_ay,'en büyük ortalama fark',round(en,3),'| kare no hatası',hata[:3],len(hata),'| renk yaması en çok fark',renk)
for k in yuva.YUVA:
    P=subprocess.Popen(['ffmpeg','-v','error','-i',f"yz/metin_{k['no']}.mov",'-f','rawvideo','-pix_fmt','rgba','-'],stdout=subprocess.PIPE); m=0; dolu=0; z=np.full((FH,FW,3),(.30,.42,.25),np.float32)
    for n in range(yuva.kare(k['t0']),yuva.kare(k['t3'])):
        b=np.frombuffer(P.stdout.read(FW*FH*4),np.uint8).reshape(FH,FW,4).astype(np.float32)/255; t=n/30-.5; A=b[...,3:]; y=z*(1-A)+b[...,:3]*A; d=yazi.yazi_bas(z,t); m=max(m,float(np.abs(y-d).max()*255)); dolu+=A.max()>.5
    print('metin',k['no'],'en büyük piksel farkı',round(m,2),'/255, yazılı kare',dolu)
