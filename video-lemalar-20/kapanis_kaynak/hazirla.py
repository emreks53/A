# Kullanıcının kapanış görselini hazırlar: harf onarımı → 2x büyütme (özgün doku ağırlıklı) → kapak renkleri → gök (polarize) → kapanis.png
import numpy as np, cv2, sys
D='/home/user/W/kapanis_kaynak/'; K=float(sys.argv[1]) if len(sys.argv)>1 else 0.9
rd=lambda p: cv2.cvtColor(cv2.imread(D+p,cv2.IMREAD_COLOR),cv2.COLOR_BGR2RGB)
a=rd('asil.png'); H,W=a.shape[:2]
# 1) harf onarımı (özgün çözünürlükte): "Külliyatından": ı'nın fazladan noktası silinir, ilk l'nin kesiği kapanır
m=np.zeros((H,W),np.uint8); m[1025:1030,339:344]=1
fx=cv2.inpaint(cv2.cvtColor(a,cv2.COLOR_RGB2BGR),m,3,cv2.INPAINT_TELEA)[...,::-1].astype(np.float32)
src=a[1023:1028,345:350].astype(np.float32); hf=src-cv2.GaussianBlur(src,(0,0),1.6)          # komşu derinin ince dokusu
fx[1025:1030,339:344]+=hf*0.8
for x in (306,307): fx[1029,x]=0.5*fx[1028,x]+0.5*fx[1030,x]; fx[1029,x]=np.maximum(fx[1029,x],0.35*fx[1028,x]+0.65*fx[1031,x])
q=fx.copy(); q[1022:1042,345:381]=0.45*fx[1022:1042,345:381]+0.55*fx[1022:1042,344:380]           # "ndan" yarım piksel sağa
zem=np.median(q[1042:1050,330:360].reshape(-1,3),0); q[1029:1040,343:345]=0.25*q[1029:1040,343:345]+0.75*(zem*0.95)   # ı ile n arasındaki tırnak bağı açılır ("m" gibi okunmasın)
b=np.clip(q,0,255).astype(np.uint8)
# 2) büyütme: Lanczos (özgün doku) + model (keskin kenar); yazıda ve ellerde özgün doku ağırlıklı
L2=cv2.resize(b,(W*2,H*2),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); S2=rd('sr2x.png').astype(np.float32)
w=np.full((H,W),0.5,np.float32)
def kutu(x0,y0,x1,y1,v): w[y0:y1,x0:x1]=v
lab=cv2.cvtColor(b.astype(np.float32)/255,cv2.COLOR_RGB2LAB); C=np.hypot(lab[...,1],lab[...,2]); h=np.degrees(np.arctan2(lab[...,2],lab[...,1]))%360
ten=((C>8)&(C<36)&(h>25)&(h<62)&(lab[...,0]>45)).astype(np.uint8); ten[:1040]=0; ten[:, 215:745]=0
ten=cv2.dilate(cv2.morphologyEx(ten,cv2.MORPH_OPEN,np.ones((5,5))),np.ones((9,9))); w[ten>0]=0.22
kutu(165,930,415,1235,0.12); kutu(188,1018,385,1046,0.0); kutu(590,980,745,1165,0.12)
w=cv2.GaussianBlur(w,(0,0),3); w[1020:1045,190:383]=0
w2=cv2.resize(w,(W*2,H*2),interpolation=cv2.INTER_LINEAR)[...,None]; o=L2*(1-w2)+S2*w2
o=o+0.35*(o-cv2.GaussianBlur(o,(0,0),1.4))                                                   # hafif keskinlik
o=np.clip(o,0,255)/255
# 3) kapak renkleri: yalnız kapaklar, dokusu ve ışığı korunarak
lab=cv2.cvtColor(o.astype(np.float32),cv2.COLOR_RGB2LAB); Lc,A,B=lab[...,0].copy(),lab[...,1].copy(),lab[...,2].copy(); C=np.hypot(A,B); h=np.degrees(np.arctan2(B,A))%360
ss=lambda x,e0,e1:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
def cokgen(P,yum=1.6):
    q=np.zeros((H*2,W*2),np.uint8); cv2.fillPoly(q,[np.array(P,np.float32).__mul__(2).round().astype(np.int32)],255,cv2.LINE_AA); return cv2.GaussianBlur(q.astype(np.float32)/255,(0,0),yum)
mR=cokgen([(108,862),(458,861),(465,1369),(320,1371),(196,1377),(70,1378),(92,1060)])*ss(C,33,42)*ss(h,8,16)*(1-ss(h,66,76))
raw=(cokgen([(108,862),(458,861),(465,1369),(320,1371),(196,1377),(70,1378),(92,1060)])>0.5)&(C<42)&(Lc<34)        # derin oluklar (koyu, düşük kroma) da kapağın parçasıdır
raw=cv2.GaussianBlur((raw&(cv2.erode((mR>0.5).astype(np.uint8),np.ones((3,3)))==0)&(cv2.dilate((mR>0.5).astype(np.uint8),np.ones((9,9)))>0)).astype(np.float32),(0,0),1.0); mR=np.clip(np.maximum(mR,raw*0.9),0,1)
hx=lambda s: cv2.cvtColor(np.float32([[[int(s[i:i+2],16)/255 for i in (0,2,4)]]]),cv2.COLOR_RGB2LAB)[0,0]
mb=lambda M: np.array([np.median(z[M>0.8]) for z in (Lc,A,B)])
t=hx('D68661'); c0=mb(mR); d=c0+(t-c0)*K; print('Lemalar', c0.round(1),'->',d.round(1),'hedef',t.round(1))
r=(Lc-c0[0]); nL=d[0]+r*np.where(r>0,(97-d[0])/(97-c0[0])*1.12,0.98); nL=np.minimum(nL,97)
nA,nB=A*d[1]/c0[1],B*d[2]/c0[2]
Lc=Lc+(nL-Lc)*mR; A=A+(nA-A)*mR; B=B+(nB-B)*mR
P=[(462,815.5),(829.2,815),(883.6,1379),(463,1381.5)]; h=np.degrees(np.arctan2(B,A))%360
mK=cokgen(P,1.1)*ss(h,205,222)*(1-ss(h,312,325)); mIc=cokgen([(474,827),(819,827),(872,1367),(475,1369)],3)
t=hx('144173'); zem=(mK>0.8)&(Lc<30); c0=np.array([np.median(z[zem]) for z in (Lc,A,B)]); d=c0+(t-c0)*0.8; print('Kuran zemini', c0.round(1),'->',d.round(1),'hedef',t.round(1))
isl=ss(Lc,34,58)*mIc                                                                             # kabartma işleme ve hat: beyaza yaklaşır
nL=Lc+(d[0]-c0[0])*(1-isl)+15*isl; nA=(A+(d[1]-c0[1]))*(1-0.55*isl); nB=(B+(d[2]-c0[2]))*(1-0.55*isl)
Lc=Lc+(nL-Lc)*mK; A=A+(nA-A)*mK; B=B+(nB-B)*mK
# 4) gök: kademeli filtre (ND) etkisi — doğrusal ışıkta bütün göğe eşit çarpan; ince bulutlar bütün ve doğal kalır; yaprak ve tepeler aynı
y=np.arange(H*2)[:,None]/2; x=np.arange(W*2)[None,:]/2
gok=np.maximum(ss(-B,4,12)*ss(Lc,58,69), ss(x,476,496)*(1-ss(y,395,425)))*(1-ss(y,566,580)); gok=cv2.GaussianBlur(gok.astype(np.float32),(0,0),0.9)
# üretimden kalan ince dikey iz: yalnız yatay yönde yumuşatma (yatay uzanan bulutlar bozulmaz)
mg=cv2.erode((gok>0.9).astype(np.uint8),np.ones((3,25))); mg=cv2.GaussianBlur(mg.astype(np.float32),(0,0),3)
for z in (Lc,A,B): f=cv2.GaussianBlur(z.astype(np.float32),(0,0),sigmaX=7,sigmaY=0.8); z+=(f-z)*mg
g=np.interp(y,[0,250,420,505,545,575],[1.0,1.0,1.0,0.97,0.78,0.5]).astype(np.float32); kat=1-gok*g*(1-0.385)
fy=lambda L:np.where(L>8,((L+16)/116)**3,L/903.3); Yl=fy(Lc)*kat; nL=np.where(Yl>0.008856,116*np.cbrt(Yl)-16,903.3*Yl); r=(nL+16)/(Lc+16)
dz=gok; A=A*r*(1+0.3*dz*g); B=B*r*(1+0.52*dz*g)-3.5*dz*g; Lc=nL      # renk doygunluğu korunur (gri gök olmaz)
out=cv2.cvtColor(np.dstack([Lc,A,B]).astype(np.float32),cv2.COLOR_LAB2RGB); out=(np.clip(out,0,1)*255+0.5).astype(np.uint8)
cv2.imwrite('/home/user/W/kapanis.png',cv2.cvtColor(out,cv2.COLOR_RGB2BGR)); cv2.imwrite(D+'maske.png',np.hstack([(mR*255).astype(np.uint8),(mK*255).astype(np.uint8),(gok*255).astype(np.uint8)])[::4,::4]); print(out.shape)
