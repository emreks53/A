import sys, os, json, pickle; W='/tmp/claude-0/s/070624501087/scratchpad/w2'; sys.path.insert(0,W); os.chdir(W)
import numpy as np, cv2, yazi
SS=yazi.SS; KOYU=np.array([0x2B,0x21,0x18],np.float32)/255
def kapsamalar():
    """20 mana ve 4 künye satırının 2x kapsama maskeleri (yazi.uret ile aynı yerleşim)"""
    p='yz_bak/kapsama.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    K=json.load(open(yazi.KAPSAM)); is_=[dict(id='m_x',html='x',size=80,weight=600,top=150),dict(id='m_H',html='H',size=80,weight=600,top=150)]
    for i,k in enumerate(K): is_.append(dict(id=f'n{i}',html=yazi.html_satir(yazi.tipografik(k['mana'])),size=yazi.BOY,weight=600,top=150))
    kj=json.load(open('yazi/kunye.json'))
    for i,s in enumerate(kj['satirlar']): is_.append(dict(id=f'k{i}',html=yazi.html_satir(yazi.tipografik(s['metin'])),size=s['boy_px'],weight=600,top=150))
    R=yazi.chromium_bas(is_); xh,ch=yazi.metrikler(R); c=(xh+ch)/4; O={}
    for i,k in enumerate(K):
        a2,t2,_=R[f'n{i}']; x0,x1=yazi.murekkep_x(a2); assert (x1-x0)/SS<=yazi.MAKS_GEN,k['mana']; T=np.zeros((1920*SS,1080*SS),np.float32); yazi.yerlestir(T,a2,t2,yazi.MERKEZ_Y+c*yazi.BOY); O[i+1]=T[2040:2800].copy()
    Y=[708,802,872,940]
    for i,s in enumerate(kj['satirlar']):
        a2,t2,_=R[f'k{i}']; T=np.zeros((1920*SS,1080*SS),np.float32); yazi.yerlestir(T,a2,t2,Y[i]+c*s['boy_px']); O[f'k{i}']=T[1200:2040].copy()
    pickle.dump(O,open(p,'wb')); return O
def yeni(g2,boy,kontur=.55,em=.025,yum=.8,sik=(5.,.82),gen=(13.,.38),yay=True,kat=1.0):
    """fildişi dolgu + sıcak koyu yumuşak kontur + dipte sıkı gölge + hafif geniş gölge → (P önçarpımlı, A)"""
    d=cv2.distanceTransform((g2<.5).astype(np.uint8),cv2.DIST_L2,5); r=em*boy*SS; k2=np.clip(r-d+.5,0,1).astype(np.float32); k2=np.maximum(cv2.GaussianBlur(k2,(0,0),yum*SS),g2); g=cv2.resize(g2,None,fx=1/SS,fy=1/SS,interpolation=cv2.INTER_AREA); k=cv2.resize(k2,None,fx=1/SS,fy=1/SS,interpolation=cv2.INTER_AREA)
    b=np.clip(cv2.GaussianBlur(k if yay else g,(0,0),sik[0])*kat,0,1)*sik[1]; c=cv2.GaussianBlur(k if yay else g,(0,0),gen[0])*gen[1]; D=1-(1-b)*(1-c)*(1-k*kontur); A=g+D*(1-g); P=yazi.FILDISI[None,None]*g[...,None]+KOYU[None,None]*(D*(1-g))[...,None]; return P,A[...,None],g
def eski(g2,boy,golge=((2.5,.80),(16.,.70))):
    g=cv2.resize(g2,None,fx=1/SS,fy=1/SS,interpolation=cv2.INTER_AREA); s=np.zeros_like(g)
    for r,op in golge: s=1-(1-s)*(1-cv2.GaussianBlur(g,(0,0),r)*op)
    return yazi.FILDISI[None,None]*g[...,None],(g+s*(1-g))[...,None],g
lin=lambda v: np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); L=lambda f:(lin(np.clip(f,0,1))*np.array([.2126,.7152,.0722])).sum(-1); Lt=L(yazi.FILDISI[None])[0]
def olc(F,g):
    m=(g>.5).astype(np.uint8); h=(cv2.dilate(m,np.ones((13,13),np.uint8))>0)&(g<.02); Z=L(F); xs=np.flatnonzero(m.any(0)); q=[]
    for x in range(xs[0],xs[-1],40):
        v=Z[:,x:x+40][h[:,x:x+40]]
        if v.size>60: q.append((Lt+.05)/(np.percentile(v,85)+.05))
    return min(q),float(np.mean(q))
AY={'eski':lambda g,b:eski(g,b),
    'A s2.6':lambda g,b:yeni(g,b,.55,sik=(2.6,.82),gen=(13,.38)),
    'B s4':lambda g,b:yeni(g,b,.60,sik=(4.,.85),gen=(13,.40)),
    'C s5':lambda g,b:yeni(g,b,.60,sik=(5.,.85),gen=(13,.40)),
    'D s5 k1.5':lambda g,b:yeni(g,b,.60,sik=(5.,.85),gen=(13,.40),kat=1.5)}
if __name__=='__main__':
    O=kapsamalar(); print(f"{'':10s}",*[f'm{i:02d}' .rjust(11) for i in range(1,21)])
    for ad,f in AY.items():
        r=[]
        for i in range(1,21):
            z=cv2.imread(f'yz_bak/zemin/m{i:02d}.png')[1020:1400,:,::-1].astype(np.float32)/255; P,A,g=f(O[i],78); r.append(olc(P+z*(1-A),g))
        print(f'{ad:10s}',*[f'{a:4.1f}/{b:4.1f}'.rjust(11) for a,b in r])
    # yan yana: en zor zeminler
    S=[]
    for i,(x0,x1) in ((10,(250,830)),(11,(250,830)),(3,(250,830)),(15,(180,900)),(5,(250,830))):
        z=cv2.imread(f'yz_bak/zemin/m{i:02d}.png')[1020:1400,:,::-1].astype(np.float32)/255; sat=[]
        for ad,f in AY.items():
            P,A,g=f(O[i],78); u=(np.clip(P+z*(1-A),0,1)*255+.5).astype(np.uint8)[110:270,x0:x1,::-1].copy(); u=cv2.resize(u,(580,160)) if u.shape[1]!=580 else u; cv2.putText(u,ad,(6,22),0,.6,(0,0,0),3); cv2.putText(u,ad,(6,22),0,.6,(255,255,255),1); sat.append(u)
        S.append(np.vstack(sat))
    cv2.imwrite('yz_bak/kontur_1.png',np.hstack(S[:3])); cv2.imwrite('yz_bak/kontur_2.png',np.hstack(S[3:]))
