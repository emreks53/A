import subprocess, numpy as np, torch, torchaudio, sys
SR=16000
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','ses.mp3','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
x/=np.abs(x).max()
b=torchaudio.pipelines.MMS_FA
m=b.get_model(with_star=False,dl_kwargs={'progress':False}).eval()
lab=b.get_labels(star=None)
t0,t1=float(sys.argv[1]),float(sys.argv[2])
seg=x[int(t0*SR):int(t1*SR)]
with torch.inference_mode():
    em,_=m(torch.from_numpy(seg)[None])
em=em[0]; fs=(t1-t0)/em.shape[0]
ids=em.argmax(-1).tolist()
out=[];prev=None
for i,c in enumerate(ids):
    if c!=prev and c!=0: out.append((t0+i*fs,lab[c]))
    prev=c
# group into words by gaps
line='';last=None
for t,ch in out:
    if last is not None and t-last>0.25: line+=' | '
    if last is None or t-last>0.25: line+=f'[{t:.2f}]'
    line+=ch; last=t
print(line)
