#!/usr/bin/env bash
# Müziğin dış ses dosyalarını bu dizine indirir ve md5 ile denetler (dosyalar depoda tutulmaz).
#   sf/gu.sf2                          GeneralUser GS 2.0.3 BETA (S. Christian Collins; GeneralUser GS License v2.0)
#   kaynak/BDrumNewhit_v3_rr1_Sum.wav  VSCO-2-CE orkestra bas davulu vuruşu (CC0 1.0), kaynak/LICENSE ile birlikte
# FluidR3_GM.sf2 (MIT) ve fluidsynth sistem paketidir:  apt install fluidsynth fluid-soundfont-gm
# Kullanım:  bash kaynak_indir.sh
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p sf kaynak

al() {  # adres  hedef  md5
  if [ -f "$2" ] && [ "$(md5sum < "$2" | cut -d' ' -f1)" = "$3" ]; then
    echo "yerinde : $2"
    return
  fi
  curl -fsSL --retry 3 -o "$2.indiriliyor" "$1"
  if [ "$(md5sum < "$2.indiriliyor" | cut -d' ' -f1)" != "$3" ]; then
    echo "HATA: $2 için indirilen dosyanın md5'i beklenen $3 değil (kaynak değişmiş olabilir); dosya $2.indiriliyor olarak bırakıldı." >&2
    exit 1
  fi
  mv "$2.indiriliyor" "$2"
  echo "indi    : $2"
}

al https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/GeneralUser-GS.sf2 \
   sf/gu.sf2 bfe69fe5b2702ef7c12c44bd0d34f8f1
al https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/Percussion/BDrumNewhit_v3_rr1_Sum.wav \
   kaynak/BDrumNewhit_v3_rr1_Sum.wav eadf241dd061a61d335b08d7499df53e
al https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/LICENSE \
   kaynak/LICENSE 7bae63a234e80ee7c6427dce9fdba6cc

command -v fluidsynth > /dev/null || echo "UYARI: fluidsynth yok  ->  apt install fluidsynth"
[ -f sf/FluidR3_GM.sf2 ] || [ -f /usr/share/sounds/sf2/FluidR3_GM.sf2 ] || echo "UYARI: FluidR3_GM.sf2 yok  ->  apt install fluid-soundfont-gm"
