# Yeni sürüm – teslim edilen sürüm: yazı bandının DIŞINDA hiçbir şey değişmemiş olmalı (yuvalar hariç); bandın içinde yalnız yazı.  bantfark.py YENI ESKI [yuva2]
import sys, os, subprocess, numpy as np; W='/tmp/claude-0/s/070624501087/scratchpad/w2'; sys.path.insert(0,W); os.chdir(W)
import yuva, json
def ac(y): return subprocess.Popen(['ffmpeg','-v','error','-i',y,'-map','0:v:0','-vf','scale=540:960:flags=area:in_color_matrix=bt709:out_range=pc,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=10**7)
A,B=ac(sys.argv[1]),ac(sys.argv[2]); N=540*960*3; Z=json.load(open('manalar_zaman.json')); dis=[]; ic=[]; bos=[]; n=0
atla=set(range(1920,2070))|(set(range(yuva.kare(89.8),yuva.kare(95.3))) if len(sys.argv)>3 else set())
while True:
    a,b=A.stdout.read(N),B.stdout.read(N)
    if len(a)<N or len(b)<N: break
    d=np.abs(np.frombuffer(a,np.uint8).astype(np.int16)-np.frombuffer(b,np.uint8)).reshape(960,540,3).mean(2); t=n/30-.5
    if n not in atla:
        m=np.ones((960,540),bool); kap=t>=104.8; y=(290,520) if kap else (540,665); m[y[0]:y[1]]=False; var=kap or any(z['a0']<t<z['b1'] for z in Z); dis.append((d[m].mean(),n)); (ic if var else bos).append((d[~m].mean(),n))
    n+=1
f=lambda L: (round(float(np.mean([x for x,_ in L])),3),'en çok',round(float(max(L)[0]),3),'kare',max(L)[1],f'({max(L)[1]/30:.2f} sn)')
print('kare',n,'| bant dışı',*f(dis)); print('bant içi, yazısız kareler',*f(bos)); print('bant içi, yazılı kareler',*f(ic))
