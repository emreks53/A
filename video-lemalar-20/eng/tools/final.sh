#!/bin/bash
# Son render: 1080x1920, 30 fps, 118 sn. 4 parça paralel üretilir, kayıpsız birleştirilir, sesle paketlenir.
# Kapanış görseli yoksa ÇALIŞMAZ (geçici görselli video teslim edilmez).
set -e
cd "$(dirname "$0")/.."; W=/home/user/W
[ -s $W/kapanis.png ] || { echo "HATA: $W/kapanis.png yok — kapanış görselsiz render alınmaz" >&2; exit 2; }
[ -s $W/audio/mix.wav ] || { echo "HATA: mix.wav yok" >&2; exit 2; }
OUT=${1:-$W/Lemalar_20_9x16.mp4}; N=${2:-4}; TOT=3540; T=$(mktemp -d); : > $T/l.txt; pids=()
for i in $(seq 0 $((N-1))); do a=$((TOT*i/N)); b=$((TOT*(i+1)/N)); echo "file '$T/p$i.mp4'" >> $T/l.txt
  ( set -o pipefail; node render.js raw $a $b | ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - -vf "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" -c:v libx264 -preset slow -crf 17 -profile:v high -bf 2 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 $T/p$i.mp4 ) & pids+=($!)
done
for p in "${pids[@]}"; do wait $p || { echo "HATA: bir parça üretilemedi" >&2; exit 3; }; done
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -i $W/audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart $OUT
rm -rf $T
F=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $OUT); [ "$F" = "$TOT" ] || { echo "HATA: kare sayısı $F, beklenen $TOT" >&2; exit 4; }
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels:format=duration,size -of default=nw=1 $OUT
