// S26 — "eğer fazla ağır gelse sabır istemek gerektir." (110.50–114.70)
// Oda, sabah (mood 0.8→1; pencerede sakin, durağan bir sabah, güneş tepelerin üstünde ağır ağır yükselir — hiçbir
// vuruşa bağlı değil). s25'in son pozundan (el kalpte) devam eder. ("ağır gelse" mecazdır: omuza taş YOK; gerçek
// karşılığı hastalığın acısı.) 110.92 "eğer fazla": gözlerini açar, eli iner; 111.22'de bir sancı kaşlarını kaldırır.
// 111.66 "ağır gelse": acı dalgası: büzülür, öne kamburlaşır, elini alnına götürür, gözlerini sıkar, öksürür.
// 112.62 "sabır istemek": doğrulur, gözleri kapalı ellerini avuçları yukarı duaya kaldırır (ışık/parlama YOK).
// 112.98 "istemek": pervazda bir kaya belirir ve çatlar; içinden bir fidan sabırla büyür (sabrın simgesi, ışımaz).
// 113.88 sonrası dingin son kare (motor 114.2'den sonra kaynak kartına çözer).
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const B = require('./_s19_bed');
const { seg, E, lerp, clamp, rgba, mix, TAU, rng } = C;
const d = C.deg;

const T_EGER = 110.92, T_FAZLA = 111.22, T_AGIR = 111.66, T_SABIR = 112.62, T_ISTE = 112.98, T_GEREK = 113.42;
const COUGH = [111.98, 112.24];
// acı: kamburlaşmış, yakın el alında, gözler sıkılı
const PAIN = Object.assign({}, B.BOWED, { armN: d(40), elbowN: d(130), handN: d(-20), grip: 0.1, eye: 0, brow: 1, mouth: -0.6 });

function coughK(t) {
  let k = 0;
  for (const c of COUGH) { const a = t - c; if (a > -0.04 && a < 0.4) k = Math.max(k, a < 0 ? (a + 0.04) / 0.04 : Math.exp(-a * 9)); }
  return k;
}
function manState(t) {
  // s25'in sonu: el kalpte, gözler kapalı, gülümseme
  let q = Object.assign({}, B.HEART, { up: 1, head: d(5), neck: d(6), eye: 0, mouth: 0.55, brow: -0.05 });
  // "eğer fazla": gözler açılır, el iner
  const down = E.inOutCubic(seg(t, T_EGER, T_EGER + 0.42));
  if (down > 0) q = B.mixPose(q, Object.assign({}, B.SIT, { up: 1, head: d(6), eye: 0.9, mouth: 0, brow: 0.3 }), down);
  // 111.22 "fazla": ilk sancı (kısa irkilme)
  const tw = Math.sin(Math.PI * seg(t, T_FAZLA, T_FAZLA + 0.36));
  q.brow += 0.6 * tw; q.eye -= 0.45 * tw; q.mouth -= 0.35 * tw; q.torso += d(4) * tw;
  // "ağır gelse": acı dalgası
  const pain = E.inOutCubic(seg(t, T_AGIR - 0.14, T_AGIR + 0.3));
  if (pain > 0) q = B.mixPose(q, Object.assign({ up: 1 }, PAIN), pain);
  // öksürük: gövde ve baş kısa, sert öne itilir
  const ck = coughK(t) * pain;
  q.torso += d(6) * ck; q.head += d(7) * ck; q.mouth -= 0.2 * ck;
  // "sabır istemek": doğrulur, dua
  const dua = E.inOutCubic(seg(t, T_SABIR - 0.12, T_SABIR + 0.5));
  if (dua > 0) q = B.mixPose(q, Object.assign({}, B.DUA, { up: 1, eye: 0, mouth: 0.05, brow: 0.35 }), dua);
  // yavaşça yatışan yüz
  const serene = E.smooth(seg(t, T_ISTE, T_GEREK + 0.8));
  q.mouth = lerp(q.mouth, 0.32, serene); q.brow = lerp(q.brow, 0.0, serene);
  q.up = 1;
  const br = Math.sin(t * 2.2) * (1 - pain * (1 - dua) * 0.5);
  q.torso += d(0.7) * br; q.head -= d(0.4) * br;
  // acı sırasında hızlı, sığ nefes
  q.torso += d(0.9) * Math.sin(t * 9) * pain * (1 - dua);
  return q;
}

module.exports = {
  draw(ctx, t) {
    const mood = B.dawnMood(t);
    // güneş: sahne boyunca aynı yavaş hızla, tepelerin üstünde (duaya bağlı değil)

    ctx.save();
    B.applyDawnCam(ctx, t);
    B.drawRoom(ctx, t, { mood, clockSpeed: 1, pillow: true });   // pencerede güneş yok: düz, sakin şafak
    B.flowerPot(ctx, t, { mood, bloom: [1, 1, 1] });
    // pervazda kaya belirir, çatlar; fidan sabırla büyür (ışıma yok)
    const rpop = C.pop(t, 112.42, 0.45, 1.6);
    const crack = E.outCubic(seg(t, 112.6, 112.85));
    B.rock(ctx, t, { mood, crack, glow: 0, open: crack, pop: rpop });
    // fidan 112.7'den itibaren sabırla, yavaş büyür
    const g = 0.9 * E.inOutSine(seg(t, 112.72, 114.75)) + 0.1 * seg(t, 114.75, 115.3);
    B.sapling(ctx, t, g);
    const q = manState(t);
    // sıradan sabah ışığı: acı dalgasıyla birlikte söner, dua boyunca adamın üstünde ışık hüzmesi/toz YOK
    B.dawnBeam(ctx, t, 0.85 * (1 - E.smooth(seg(t, 111.3, 112.2))));
    // dua: kollar biraz kısalmış (mitten el küçülür), üstüne çukur avuçlar çizilir
    const duaA = E.smooth(seg(t, T_SABIR + 0.1, T_SABIR + 0.42));
    if (duaA > 0) q.grip = lerp(q.grip ?? 0, 1, duaA);
    const hh = 1 - E.smooth(seg(t, T_EGER - 0.02, T_EGER + 0.16));
    if (hh > 0) q.grip = lerp(q.grip ?? 0, 1, hh);
    B.bedMan(ctx, q, { mood });
    if (hh > 0) B.heartHand(ctx, B.probe(q), hh);
    if (duaA > 0) B.duaHands(ctx, B.probe(q), duaA);
    ctx.restore();
  },
  sfx: [
    { t: 111.22, type: 'heartbeat', gain: 0.18 },
    { t: 111.66, type: 'heartbeat', gain: 0.26 },
    { t: 111.98, type: 'rustle', gain: 0.2 },
    { t: 112.62, type: 'rustle', gain: 0.18 },
    { t: 113.1, type: 'crack', gain: 0.12 },
    { t: 113.9, type: 'birds', gain: 0.14 },
  ],
};
