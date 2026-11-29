// S15 — "Onun eline verilen sermaye de ömürdür." (58.50–62.50)
// Mecaz maddileştirilmez: "eline verilen" = sahip kılınan; elde tutulan bir şey yok.
// s13'teki aynı tepe ve aynı kum saati (sabah ışığı biraz ilerlemiş). Adam yanında durur, ona bakar.
// "Onun eline verilen" (59.24–60.14): kamera yavaşça kum saatine ve adama yaklaşır; kum dolu ve durgun.
// "sermaye de" (60.24): adamın dikkatli bakışı kumda gezinir (ne kadar değerli olduğu; parıltı yok).
// "ömürdür" (61.20): kum akmaya başlar — ilk taneler boyundan düşer; adamın yüzünde fark ediş, sonra sakin tefekkür.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const D = require('./_s13_dawn');
const { seg, E, lerp, clamp, rgba, TAU } = C;
const d = C.deg;

const MAN = { x: 300, y: 1318, h: 560 };
const T_FLOW = 61.2;

const STAND = M.pose({ armN: d(3), elbowN: d(10), handN: d(4), armF: d(-3), elbowF: d(9), neck: d(-2), head: d(-24), eye: 0.86, brow: 0.12, mouth: 0.15 });
function poseAt(t) {
  const br = Math.sin(t * 2.2);
  const p = Object.assign({}, STAND, { torso: STAND.torso + d(0.5) * br, py: 0.001 * br });
  // "sermaye de": bakışı kumda gezinir
  p.head += d(3) * Math.sin(Math.PI * seg(t, 60.2, 60.9));
  // "ömürdür": akışı görünce fark eder (gözler açılır, kaşlar kalkar, hafifçe öne eğilir), sonra sakin tefekkür
  const notice = E.inOutSine(seg(t, T_FLOW + 0.05, T_FLOW + 0.35));
  const settle = E.inOutSine(seg(t, T_FLOW + 0.7, T_FLOW + 1.4));
  p.eye = lerp(p.eye, 1, notice * (1 - settle)) ; p.brow = lerp(p.brow, -0.25, notice * (1 - settle)) + 0.45 * settle;
  p.mouth = lerp(0.15, 0, notice); p.torso += d(3) * notice; p.head += d(6) * notice + d(4) * settle; p.neck += d(2) * notice;
  if (settle > 0) p.eye = lerp(p.eye, 0.8, settle);
  if ((t > 59.6 && t < 59.68) || (t > 62.1 && t < 62.18)) p.eye = 0.1;
  return p;
}

module.exports = {
  draw(ctx, t, lt) {
    // kamera: kum saati ve adam; "ömürdür"e doğru boyun ve akışa yaklaşır
    const k = E.inOutSine(seg(t, 58.2, 61.3)), k2 = E.inOutSine(seg(t, 61.1, 63.0));
    const [bx, by] = R.breathe(t, 2.5, 15);
    R.camera(ctx, { zoom: lerp(1.1, 1.15, k) + 0.02 * k2, cx: lerp(660, 668, k) + bx, cy: lerp(940, 915, k) + by });
    ctx.drawImage(D.bgTall(), -D.BG_PAD, 0);
    ctx.drawImage(D.dawnCloud('a', 460, 120, 1391), 600 + t * 6 - 300, 300);
    ctx.drawImage(D.dawnCloud('b', 340, 90, 1392), -80 + t * 4 - 190, 520);
    ctx.drawImage(D.dawnCloud('c', 260, 70, 1393), 760 + t * 5 - 245, 690);
    // sabah biraz ilerlemiş: daha sıcak ışık
    P.glow(ctx, 140, 1150, 900, '#FFD6A0', 0.28, 'screen');
    P.glow(ctx, 540, 900, 1200, '#FFC890', 0.14, 'soft-light');

    // akış başlayınca üst hazne azalır, alt haznede küçük bir yığın büyür (doğal sıcak kum; parıltı yok)
    const top = lerp(1, 0.8, E.outSine(seg(t, T_FLOW + 0.05, 62.9)));
    const flow = clamp((t - T_FLOW) / 0.18);
    D.drawHourglass(ctx, t, { grow: 1, top, flow, glow: 0 });

    ctx.save(); ctx.fillStyle = rgba('#1E2A3A', 0.28); ctx.beginPath(); ctx.ellipse(MAN.x - 26, MAN.y + 4, 100, 13, 0, 0, TAU); ctx.fill(); ctx.restore();
    M.drawMan(ctx, poseAt(t), { x: MAN.x, y: MAN.y, h: MAN.h, light: -2.55 });
    D.flowers(ctx, t, 1);
  },
  sfx: [
    { t: 58.7, type: 'wind', gain: 0.12 },
    { t: 61.22, type: 'sand', gain: 0.3 },
  ],
};
