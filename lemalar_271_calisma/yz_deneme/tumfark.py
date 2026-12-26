# İki videonun kare kare farkı (540x960): yuvaların dışında teslim edilen sürümle aynı mı, bozuk/kayık kare var mı?  tumfark.py YENI ESKI
import sys, os, subprocess, numpy as np; W='/tmp/claude-0/s/070624501087/scratchpad/w2'; sys.path.insert(0,W); os.chdir(W)
import yuva
def ac(y): return subprocess.Popen(['ffmpeg','-v','error','-i',y,'-map','0:v:0','-vf','scale=540:960:flags=area:in_color_matrix=bt709:out_range=pc,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=10**7)
A,B=ac(sys.argv[1]),ac(sys.argv[2]); N=540*960*3; D=[]
while True:
    a,b=A.stdout.read(N),B.stdout.read(N)
    if len(a)<N or len(b)<N: print('kare sayısı bitti; kalan bayt',len(a),len(b)); break
    a=np.frombuffer(a,np.uint8).astype(np.int16); b=np.frombuffer(b,np.uint8); D.append(np.abs(a-b).mean())
D=np.array(D); print('kare',len(D)); yv=[(yuva.kare(k['t0']),yuva.kare(k['t3'])) for k in yuva.YUVA]; p10=(yuva.kare(89.8),yv[1][0])
dis=np.ones(len(D),bool)
for k,(x,y) in enumerate(yv):
    if D[x+30:y-30].mean()>5: dis[x:y]=False; print('yuva',k+1,'değişmiş: kare',x,'–',y-1,'video',round(x/30,2),'–',round(y/30,2)); 
    if k==1 and not dis[x+5]: dis[p10[0]:x]=False
print('yuva dışı',dis.sum(),'kare: ortalama fark',D[dis].mean().round(3),'en çok',D[dis].max().round(3),'kare',int(np.flatnonzero(dis)[np.argmax(D[dis])]))
