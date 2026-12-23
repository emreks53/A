#!/bin/bash
# Teslim kalitesinde parça üretir: tools/parca.sh S01 S02 ... KAP   (boşsa bütün anlatım; KAP = kapanış 112.6–118, görsel şart)
# Parçalar /home/user/W/render/SID.mp4; aynı anda 4 parça.
set -e
cd "$(dirname "$0")/.."; W=/home/user/W; mkdir -p $W/render
if [ "$1" = _bir ]; then S=$2
  read A B < <(node -e "const {SCENES}=require('./timeline');if('$S'==='KAP')console.log(3378,3540);else{const s=SCENES.find(x=>x.id==='$S');console.log(Math.ceil(s.t0*30-1e-6),Math.min(3378,Math.ceil(s.t1*30-1e-6)));}")
  [ $S != KAP ] || [ -s $W/kapanis.png ] || { echo "HATA: kapanis.png yok" >&2; exit 2; }
  set -o pipefail; node render.js raw $A $B 2> >(grep -v kullan >&2) | ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - -vf "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" -c:v libx264 -preset medium -crf 16.5 -profile:v high -bf 2 -g 60 -threads 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 $W/render/$S.tmp.mp4
  mv $W/render/$S.tmp.mp4 $W/render/$S.mp4; N=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $W/render/$S.mp4)
  [ "$N" = $((B-A)) ] || { echo "HATA: $S kare $N, beklenen $((B-A))" >&2; exit 4; }; echo "$S tamam ($N kare)"; exit 0
fi
L=${@:-S14 S05 S08 S07 S12 S10 S06 S13 S11 S01 S09 S15 S16 S03 S02 S04}
echo $L | tr ' ' '\n' | xargs -P 4 -I{} "$0" _bir {}
