#!/bin/bash
# Son paket: bütün parçalar + kapanış + ses. Kapanış görseli yoksa ÇALIŞMAZ (geçici görselli video teslim edilmez).
set -e
cd "$(dirname "$0")/.."; W=/home/user/W; OUT=${1:-$W/Lemalar_20_9x16.mp4}
[ -s $W/kapanis.png ] || { echo "HATA: $W/kapanis.png yok — kapanış görselsiz video teslim edilmez" >&2; exit 2; }
[ -s $W/audio/mix.wav ] || { echo "HATA: mix.wav yok" >&2; exit 2; }
taze=1; for f in $W/kapanis.png $W/kapanis_cfg.json $W/manalar.json timeline.js render.js core.js scenes/S17.js scenes/S16.js; do [ ! -e $f ] || [ $W/render/KAP.mp4 -nt $f ] || taze=0; done
[ $taze = 1 ] && [ -s $W/render/KAP.mp4 ] || tools/parca.sh KAP      # kapanış parçası güncelse yeniden üretilmez
: > $W/render/l.txt; for i in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16; do [ -s $W/render/S$i.mp4 ] || { echo "HATA: S$i parçası yok" >&2; exit 3; }; echo "file '$W/render/S$i.mp4'" >> $W/render/l.txt; done; echo "file '$W/render/KAP.mp4'" >> $W/render/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/render/l.txt -i $W/audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart $OUT
F=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $OUT); [ "$F" = 3540 ] || { echo "HATA: kare sayısı $F, beklenen 3540" >&2; exit 4; }
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels:format=duration,size -of default=nw=1 $OUT
