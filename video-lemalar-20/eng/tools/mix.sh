#!/bin/bash
# Miks: ses kaydı (-16 LUFS, 70 Hz altı süzülür) + efekt izi (ses kaydından >=18 LU kısık) -> -14 LUFS, TP <= -1 dBTP, 48 kHz stereo
set -e
cd "$(dirname "$0")/.."
W=/home/user/W
mkdir -p $W/audio
# 1) olayları topla
node -e "
const {SCENES}=require('./timeline');const fs=require('fs');let ev=[];
for(const s of SCENES){const f='./'+s.file;if(!fs.existsSync(f))continue;const m=require(f);for(const e of (m.events||[]))ev.push(Object.assign({sid:s.id},e));
 if(m.beds)for(const b of m.beds)ev.push(Object.assign({sid:s.id},b));}
fs.writeFileSync('$W/audio/events.json',JSON.stringify(ev,null,1));console.log(ev.length+' olay');"
# 2) ses kaydı: 70 Hz yüksek geçiren, 48k stereo, -16 LUFS (iki geçişli loudnorm)
ffmpeg -v error -y -i $W/ses.mp3 -af "highpass=f=70,aresample=48000" -ac 2 $W/audio/voice_raw.wav
J=$(ffmpeg -hide_banner -i $W/audio/voice_raw.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])")
read II ITP ILRA ITH OFF <<< "$MI"
ffmpeg -v error -y -i $W/audio/voice_raw.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$II:measured_TP=$ITP:measured_LRA=$ILRA:measured_thresh=$ITH:offset=$OFF:linear=true,aresample=48000" -ar 48000 $W/audio/voice.wav
# 3) efekt izi
python3 tools/sfx.py $W/audio/events.json $W/audio/voice.wav $W/audio/sfx_raw.wav
# efekt izini -36 LUFS'a ayarla (ses kaydından 20 LU kısık)
SI=$(ffmpeg -hide_banner -i $W/audio/sfx_raw.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(-36 - ($SI))")
ffmpeg -v error -y -i $W/audio/sfx_raw.wav -af "volume=${G}dB" $W/audio/sfx.wav
# 4) karıştır, toplam süre 118 sn, -14 LUFS / -1 dBTP
ffmpeg -v error -y -i $W/audio/voice.wav -i $W/audio/sfx.wav -filter_complex "[0]apad=whole_dur=118[v];[v][1]amix=inputs=2:duration=longest:normalize=0,atrim=0:118[m]" -map "[m]" -ar 48000 $W/audio/mix_pre.wav
J=$(ffmpeg -hide_banner -i $W/audio/mix_pre.wav -af loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])")
read II ITP ILRA ITH OFF <<< "$MI"
ffmpeg -v error -y -i $W/audio/mix_pre.wav -af "loudnorm=I=-14:TP=-1.2:LRA=11:measured_I=$II:measured_TP=$ITP:measured_LRA=$ILRA:measured_thresh=$ITH:offset=$OFF:linear=true,aresample=48000" -ar 48000 -c:a pcm_s24le $W/audio/mix.wav
echo "--- ölçüm ---"
for f in voice sfx mix; do echo -n "$f: "; ffmpeg -hide_banner -i $W/audio/$f.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' ' | tr '\n' ' '; echo; done
