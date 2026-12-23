#!/bin/bash
# kullanım: tools/preview.sh SID   -> ../kontrol/prev_SID.mp4 (540x960, manalı) ve dinamiklik ölçümü. Kareler 4 parçada PARALEL üretilir.
#           tools/preview.sh ALL   -> bütün anlatım (0–112.6) -> prev_ALL.mp4
set -e
cd "$(dirname "$0")/.."
SID=$1; N=${2:-3}
if [ "$SID" = ALL ]; then A=0; B=3378; else
read A B < <(node -e "const {SCENES}=require('./timeline');const s=SCENES.find(x=>x.id==='$SID');console.log(Math.round(s.t0*30), Math.round(Math.min(s.t1,112.6)*30))"); fi
mkdir -p ../kontrol; TMP=$(mktemp -d); L=$TMP/l.txt; : > $L
for i in $(seq 0 $((N-1))); do
  a=$((A+(B-A)*i/N)); b=$((A+(B-A)*(i+1)/N)); [ $b -gt $a ] || continue
  echo "file '$TMP/p$i.mp4'" >> $L
  ( set -o pipefail; node render.js raw $a $b | ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - -vf scale=540:960 -c:v libx264 -crf 20 -pix_fmt yuv420p $TMP/p$i.mp4 || echo "PARÇA HATASI $i ($a-$b)" >&2 ) &
done
wait
ffmpeg -v error -y -f concat -safe 0 -i $L -c copy ../kontrol/prev_$SID.mp4; rm -rf $TMP
python3 tools/dinamiklik_olc.py ../kontrol/prev_$SID.mp4
