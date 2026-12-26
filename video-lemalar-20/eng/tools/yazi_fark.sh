#!/bin/bash
# İki sürüm arasında YALNIZ yazının değiştiğini doğrular: tools/yazi_fark.sh ESKI.mp4 YENI.mp4
# Yazı bandının dışını (anlatım: üst 0–1010 ve alt 1300–1920; kapanış: 700–1920) kare kare karşılaştırır, sesin bit bit aynı olduğuna bakar.
E=$1; Y=$2
k() { ffmpeg -v error -i "$E" -i "$Y" -filter_complex "[0:v]trim=$1,setpts=PTS-STARTPTS,crop=$2,format=gbrp[a];[1:v]trim=$1,setpts=PTS-STARTPTS,crop=$2,format=gbrp[b];[a][b]psnr=stats_file=-" -f null - 2>/dev/null | python3 -c "
import sys,re
v=[(float(re.search(r'mse_avg:([\d.]+)',l)[1]),int(re.search(r'n:(\d+)',l)[1])) for l in sys.stdin if 'mse_avg' in l]
print('$3: kare %d | ortalama hata %.3f | en büyük %.3f (kare %d) seviye (0–255)'%(len(v),(sum(a for a,_ in v)/len(v))**.5,max(v)[0]**.5,max(v)[1]))"; }
k 0:112.95 1080:1010:0:0 "üst bölüm" & k 0:112.95 1080:620:0:1300 "alt bölüm" & k 113.7:118 1080:1220:0:700 "kapanış, künye altı" & wait
for f in "$E" "$Y"; do ffmpeg -v error -i "$f" -map 0:a -f md5 -; done | sort -u | sed 's/^/ses: /'
