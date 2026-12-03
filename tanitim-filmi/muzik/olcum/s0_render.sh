#!/usr/bin/env bash
# Bağımsız ölçüm, adım 0: bir yorumu kanallarıyla (--govde) ölçüm dizinine çizer ve md5'ini yerindeki kayıtla karşılaştırır.
# Önce kayıtlar yerinde üretilmiş olmalı:  python3 bestele_a3.py ; python3 bestele.py ; python3 bestele_a4g.py
# Kullanım:  bash olcum/s0_render.sh A3|A4|A4g      (sırayla çalıştırın: her çizim ~8 GB bellek ve ~1 GB disk ister)
set -u
BURADA="$(cd "$(dirname "$0")" && pwd)"
MUZIK="$(dirname "$BURADA")"
OUT="${KENZ_MUZIK_OLCUM:-$MUZIK/_olcum}"
export PYTHONDONTWRITEBYTECODE=1
t="${1:-}"
case "$t" in
  A3)  betik=bestele_a3.py;  ref="$MUZIK/a3/muzik.wav" ;;
  A4)  betik=bestele.py;     ref="$MUZIK/muzik.wav" ;;
  A4g) betik=bestele_a4g.py; ref="$MUZIK/a4g/muzik.wav" ;;
  *)   echo "kullanım: bash s0_render.sh A3|A4|A4g" >&2; exit 2 ;;
esac
D="$OUT/render_$t"
mkdir -p "$D"
s=$(date +%s)
python3 "$MUZIK/$betik" --cikti "$D" --govde > "$D/render.log" 2> "$D/render.err"; rc=$?
e=$(date +%s)
a=$(md5sum < "$D/muzik.wav" | cut -d' ' -f1)
b=$(md5sum < "$ref" | cut -d' ' -f1)
echo "$t rc=$rc seconds=$((e-s)) rendered=$a in_place=$b $([ "$a" = "$b" ] && echo SAME || echo DIFFERENT)" | tee "$D/md5_sonuc.txt"
