#!/bin/bash
# Son kontrol: tools/kontrol.sh [VIDEO]  (boşsa render/ parçalarından anlatım videosu kurar ve onu ölçer)
cd "$(dirname "$0")/.."; W=/home/user/W; V=$1
if [ -z "$V" ]; then : > $W/render/a.txt; for i in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16; do echo "file '$W/render/S$i.mp4'" >> $W/render/a.txt; done
  V=$W/kontrol/anlatim.mp4; ffmpeg -v error -y -f concat -safe 0 -i $W/render/a.txt -i $W/audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $V; fi
echo "== biçim"; ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,color_space,nb_read_packets,sample_rate:format=duration,size -of default=nw=1 "$V" | tr '\n' ' '; echo
T=$(mktemp -d)   # ölçümler birbirinden bağımsız: aynı anda koşar
(node tools/lint.js 2>&1 | tail -2) > $T/1 & (ffmpeg -hide_banner -nostats -i "$V" -vn -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak|LRA:" | tr '\n' ' '; echo) > $T/2 &
python3 tools/dinamiklik_olc.py "$V" 112.6 > $T/3 2>&1 & python3 tools/eszaman.py "$V" > $T/4 2>&1 & (python3 tools/kesme.py "$V"; python3 tools/cakma.py "$V" | head -12) > $T/5 2>&1 & wait
for i in 1 2 3 4 5; do echo "== $(echo 'lint ses dinamiklik eşzaman kesme-çakma' | cut -d' ' -f$i)"; cat $T/$i; done; rm -rf $T
