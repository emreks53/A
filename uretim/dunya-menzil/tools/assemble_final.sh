#!/usr/bin/env bash
# Final film = watercolour part (0–94.367 s, rendered by tools/render_all.sh / render.cjs video, frames 0..2830)
#            + the user's closing photograph exactly as sent (only scaled to 1080x1920), 5 s on screen,
#              its first 0.5 s fading in from the paper the last shot washes to.
# usage: tools/assemble_final.sh ANIM_MASTER.mp4 MIX.wav OUT.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
ANIM=${1:?anim master}; MIX=${2:?mix wav}; OUT=${3:?out mp4}
PHOTO=ending/photo/kir-manzarasi_kaynak.png
CAP=ending/photo/kaynak_yazisi.png   # source caption, laid over the photo (the photo itself is untouched)
python3 tools/make_caption.py "$CAP"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$ANIM")
ffmpeg -y -loglevel error -i "$ANIM" -loop 1 -framerate 30 -t 5 -i "$PHOTO" -i "$MIX" -loop 1 -framerate 30 -t 5 -i "$CAP" -filter_complex "\
[0:v]format=yuv444p,tpad=stop_mode=clone:stop_duration=0.5,fps=30,settb=1/30[a];\
[1:v]scale=-2:5760:flags=lanczos,crop=3240:5760,setsar=1,zoompan=z='1+0.045*on/149':x='iw/2-iw/zoom/2':y='(ih-ih/zoom)*0.7':d=1:s=1080x1920:fps=30,format=rgba,settb=1/30[ph];\
[3:v]format=rgba,fade=t=in:st=0.9:d=0.9:alpha=1,fps=30,settb=1/30[cap];\
[ph][cap]overlay=0:0:format=auto,format=yuv444p[b];\
[a][b]xfade=transition=fade:duration=0.5:offset=${DUR}[v];\
[2:a]afade=t=out:st=98.9:d=0.46[aud]" \
  -map "[v]" -map "[aud]" -c:v libx264 -preset slow -crf 18 -maxrate 9M -bufsize 18M -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of compact "$OUT"
