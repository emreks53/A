import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[2] if len(sys.argv)>2 else 'large-v3', device='cpu', compute_type='int8', cpu_threads=4)
import subprocess, numpy as np
aud=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','ses.mp3','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
segs, info = m.transcribe(aud, language='tr', word_timestamps=True, beam_size=5, vad_filter=False,
    initial_prompt="İşte ey insan! Bu rahmeti bulan, ebedî tükenmez bir hazine-i nur buluyor. Rahmeten li'l-âlemîn, aleyhissalâtü vesselâm, salavat.")
out=[]
for s in segs:
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}", flush=True)
    for w in s.words: out.append(dict(w=w.word, s=round(w.start,2), e=round(w.end,2), p=round(w.probability,2)))
json.dump(out, open('asr_words.json','w',encoding='utf-8'), ensure_ascii=False, indent=0)
