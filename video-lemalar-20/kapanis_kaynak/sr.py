# yerel büyütme (Real-ESRGAN x2, RRDBNet) — kullanım: python3 -I sr.py girdi.png cikti.png
import sys, time, torch, numpy as np
import torch.nn as nn, torch.nn.functional as F
from PIL import Image
torch.set_num_threads(4)
class RDB(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__(); s.conv1=nn.Conv2d(n,g,3,1,1); s.conv2=nn.Conv2d(n+g,g,3,1,1); s.conv3=nn.Conv2d(n+2*g,g,3,1,1); s.conv4=nn.Conv2d(n+3*g,g,3,1,1); s.conv5=nn.Conv2d(n+4*g,n,3,1,1); s.a=nn.LeakyReLU(0.2,True)
    def forward(s,x):
        x1=s.a(s.conv1(x)); x2=s.a(s.conv2(torch.cat((x,x1),1))); x3=s.a(s.conv3(torch.cat((x,x1,x2),1))); x4=s.a(s.conv4(torch.cat((x,x1,x2,x3),1))); return s.conv5(torch.cat((x,x1,x2,x3,x4),1))*0.2+x
class RRDB(nn.Module):
    def __init__(s): super().__init__(); s.rdb1=RDB(); s.rdb2=RDB(); s.rdb3=RDB()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*0.2+x
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.conv_first=nn.Conv2d(12,64,3,1,1); s.body=nn.Sequential(*[RRDB() for _ in range(23)]); s.conv_body=nn.Conv2d(64,64,3,1,1); s.conv_up1=nn.Conv2d(64,64,3,1,1); s.conv_up2=nn.Conv2d(64,64,3,1,1); s.conv_hr=nn.Conv2d(64,64,3,1,1); s.conv_last=nn.Conv2d(64,3,3,1,1); s.a=nn.LeakyReLU(0.2,True)
    def forward(s,x):
        f=s.conv_first(F.pixel_unshuffle(x,2)); f=f+s.conv_body(s.body(f)); f=s.a(s.conv_up1(F.interpolate(f,scale_factor=2,mode='nearest'))); f=s.a(s.conv_up2(F.interpolate(f,scale_factor=2,mode='nearest'))); return s.conv_last(s.a(s.conv_hr(f)))
sd=torch.load('/home/user/W/kapanis_kaynak/model/x2.pth',map_location='cpu',weights_only=True)
sd=sd.get('params_ema',sd.get('params',sd)); net=Net().eval(); print(net.load_state_dict(sd,strict=True))
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)/255; H,W=im.shape[:2]
x=torch.from_numpy(im).permute(2,0,1)[None]; T=320; P=16; out=np.zeros((H*2,W*2,3),np.float32); t0=time.time()
with torch.inference_mode():
    for y in range(0,H,T):
        for z in range(0,W,T):
            y0,y1,z0,z1=max(0,y-P),min(H,y+T+P),max(0,z-P),min(W,z+T+P)
            p=x[:,:,y0:y1,z0:z1]; ph,pw=p.shape[2]%2,p.shape[3]%2; p=F.pad(p,(0,pw,0,ph),mode='replicate')
            o=net(p)[0].permute(1,2,0).numpy(); ye,ze=min(H,y+T),min(W,z+T)
            out[y*2:ye*2,z*2:ze*2]=o[(y-y0)*2:(ye-y0)*2,(z-z0)*2:(ze-z0)*2]
        print(y,round(time.time()-t0,1),flush=True)
Image.fromarray((np.clip(out,0,1)*255+0.5).astype(np.uint8)).save(sys.argv[2]); print('bitti',out.shape,round(time.time()-t0,1))
