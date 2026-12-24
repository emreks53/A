// TEK ZAMAN KAYNAĞI. Bütün sahne sınırları burada; kare = round(t*30).
'use strict';
const SCENES = [
  { id: 'S01', t0: 0.00, t1: 5.95, file: 'scenes/S01.js' },
  { id: 'S02', t0: 5.95, t1: 9.55, file: 'scenes/S02.js' },
  { id: 'S03', t0: 9.55, t1: 13.60, file: 'scenes/S03.js' },
  { id: 'S04', t0: 13.60, t1: 16.25, file: 'scenes/S04.js' },
  { id: 'S05', t0: 16.25, t1: 27.00, file: 'scenes/S05.js' },
  { id: 'S06', t0: 27.00, t1: 34.45, file: 'scenes/S06.js' },
  { id: 'S07', t0: 34.45, t1: 44.40, file: 'scenes/S07.js' },
  { id: 'S08', t0: 44.40, t1: 54.90, file: 'scenes/S08.js' },
  { id: 'S09', t0: 54.90, t1: 60.75, file: 'scenes/S09.js' },
  { id: 'S10', t0: 60.75, t1: 68.75, file: 'scenes/S10.js' },
  { id: 'S11', t0: 68.75, t1: 74.85, file: 'scenes/S11.js' },
  { id: 'S12', t0: 74.85, t1: 84.40, file: 'scenes/S12.js' },
  { id: 'S13', t0: 84.40, t1: 91.00, file: 'scenes/S13.js' },
  { id: 'S14', t0: 91.00, t1: 102.60, file: 'scenes/S14.js' },
  { id: 'S15', t0: 102.60, t1: 108.25, file: 'scenes/S15.js' },
  { id: 'S16', t0: 108.25, t1: 113.70, file: 'scenes/S16.js' },   // 112.95'ten sonra kapanışla çapraz geçiş
  { id: 'S17', t0: 112.95, t1: 118.00, file: 'scenes/S17.js' },   // kapanış fotoğrafı + künye
];
const AUDIO_LEN = 112.536;
const END = 118.0;
const XFADE = [112.95, 113.70]; // S16 -> S17 çapraz geçiş (zaman atlaması)
if (Math.abs(SCENES[SCENES.length - 1].t0 - XFADE[0]) > 1e-6 || Math.abs(SCENES[SCENES.length - 2].t1 - XFADE[1]) > 1e-6) throw new Error('XFADE, S16.t1 ve S17.t0 ile aynı olmalı (yoksa kapanış bir an tam görünür)');
module.exports = { SCENES, AUDIO_LEN, END, XFADE };
