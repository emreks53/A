# Üretilen parçalardan (kayıpsız) her mananın ortasındaki kare: yazı bandı tam boyutta + künye; ayrıca yazısız karelerde özgün parçayla fark
import sys, os, json, subprocess; W='/tmp/claude-0/s/070624501087/scratchpad/w2'; sys.path.insert(0,W); os.chdir(W)
import numpy as np, cv2, yuva, render_tam as RT
S=RT.sinirlar(); Y=[(ad,j,a,b) for ad in S for _,j,a,b in RT.parcalar(ad,*S[ad])]
def kare(n,kok='parca_yz'):
    ad,j,a,b=next(y for y in Y if y[2]<=n<y[3]); p=f'{kok}/tam_{ad}_{j}.mp4'
    if not os.path.exists(p): return None
    d=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,(n-a-.3)/30):.4f}','-i',p,'-frames:v','1','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb24','-f','rawvideo','-'],capture_output=True).stdout; return np.frombuffer(d,np.uint8).reshape(1920,1080,3)
L=[]; D=[]
for z in json.load(open('manalar_zaman.json')):
    t=(z['a1']+z['b0'])/2; n=int(round((t+.5)*30)); f=kare(n)
    if f is None: print(z['no'],z['mana'],'→ parça yok (p11, klip bekliyor)'); continue
    u=f[1110:1290,170:910,::-1].copy(); cv2.putText(u,f"{z['no']}",(6,22),0,.6,(0,0,0),3); cv2.putText(u,f"{z['no']}",(6,22),0,.6,(255,255,255),1); L.append(u)
    o=kare(n,'parca')
    if o is not None and not 1920<=n<2070: m=np.ones((1920,1080),bool); m[1080:1330]=False; D.append(np.abs(f.astype(int)-o)[m].mean())
L.append(cv2.resize(kare(3320)[620:1010,90:990,::-1],(740,321))[:180]) if False else None
while len(L)%3: L.append(L[-1]*0)
cv2.imwrite('yz_bak/parca_manalar.png',np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)])); cv2.imwrite('yz_bak/parca_kunye.png',kare(3320)[620:1010,90:990,::-1]); print('yazı bandı dışında özgün parçayla fark: ortalama',np.mean(D).round(2),'en çok',np.max(D).round(2))
