// S03 (9.55–13.60) "ve visalin bir senesi, bir saniye kadar kısadır."
// AYNI MEKÂN (S02 ile aynı geometri, lib_G1.drawCamp), SICAK: ateş canlı; karşıdaki kilimde arkadaş (PAL2) oturur;
// iki çay bardağı buharlı. Kum saati aynı nesne.
// Olaylar: 9.55 kesme · 11.05 üst hazne hızla boşalır (11.05–12.0; "bir saniyede bir sene") (sand) ·
//          12.60 arkadaş çay bardağını kaldırır (cloth).
// Döngüler: alev, kıvılcım, duman, çay buharı, nefes, yıldız, sis, sırttan savrulan ince kum, ot salınımı; ateş sesi (bed).
// Kamera: S02'nin son kadrajından başlar (eşleşen kesme); kesintisiz yavaş itme (z 1.16→1.30) + hafif sağa kayma + hafif iniş; kum saati ve iki dost hep tam kadrajda.
// Alt yarı: S02 ile aynı geometri, sıcak palet; ateşe/aya dönük sırt kenarları ılık ışık alır.
'use strict';
const C = require('../core');
const F = require('../figure');
const G = require('./lib_G1');

const T0 = 9.55, DUR = 4.05;
const T = { drain: 11.05, drainEnd: 12.0, cup: 12.6 };
function camAt(lt) {
  // EŞLEŞEN KESME: S03, S02'nin son kadrajından (442, 1028, 1.16) başlar → kum saati yerinde kalır, yalnız ışık ve dost değişir.
  // Sonra kesintisiz yavaş itme (z 1.16→1.30) + hafif sağa kayma + hafif iniş: kum saati ve iki dost birlikte, TAM kadrajda kalır
  // (kum saatinin sol kenarı ekranda hep ≥ 24 px; arkadaş x ≤ ~900).
  const u = lt / DUR, z = 1.16 + 0.14 * u, pan = C.ss((lt - 0.8) / 3.4);
  return new C.Cam(442 + 34 * u + 30 * pan, 1028 + 28 * u, z);
}
const TOTAL = 0.72;
function hgState(t) {
  // boşalmadan önce ince akış (yavaş), 11.05–12.0 hızla boşalır, sonra son taneler
  const pre = C.clamp((t - T0) / (T.drain - T0));
  const dr = C.clamp((t - T.drain) / (T.drainEnd - T.drain));
  const de = dr < 0.5 ? 2 * dr * dr : 1 - Math.pow(-2 * dr + 2, 2) / 2;   // yumuşak başlar, yumuşak biter
  const fA0 = 0.46 - 0.025 * pre;
  const fA = fA0 * (1 - de);
  const stream = t < T.drain ? 0.32 : (t < T.drainEnd ? 0.32 + 0.68 * C.ss(dr * 4) : 1 - C.ss((t - T.drainEnd) / 0.35));
  const crater = t < T.drain ? 0.07 : 0.07 + 0.93 * C.ss(dr * 1.6);   // boşalırken huni derinleşir (yalnız akışla)
  return { fA, fB: TOTAL - fA, crater, cone: 0.85 + 0.15 * de, stream: Math.max(0, stream) };
}
function draw(ctx, t, lt) {
  const cam = camAt(lt);
  const cupK = C.ss(C.prog(t, T.cup, 0.62));
  const yolcu = Object.assign({ headTilt: 0.02, bow: 0.02 }, F.POSE.holdCup(0.08), { hold: F.cup({ steam: lt + 0.6 }) });
  const friend = Object.assign({ headTilt: -0.02 + 0.08 * cupK }, F.POSE.holdCup(0.08 + 0.8 * cupK), { hold: F.cup({ steam: lt }) });
  G.drawCamp(ctx, cam, lt, { warm: 1, fireK: 1, hg: hgState(t), yolcu, friend });
}
module.exports = {
  draw, camAt, T0,
  events: [{ t: 9.55, k: 'cut' }, { t: 11.05, k: 'drain', sfx: 'sand' }, { t: 12.6, k: 'cup', sfx: 'cloth' }],
  beds: [{ t: 9.55, k: 'fireBed', sfx: 'fire', dur: 4.0 }],
};
