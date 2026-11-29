// S13 — "Belki azîm bir sermaye elinde bulunan insan," (48.20–51.70)
// Mecaz maddileştirilmez: "sermaye" = ömür (kum saati kavram simgesi), "elinde bulunan" = sahip olduğu.
// Şafak: adam tepede, gününün/ömrünün başında, ufka bakar; "Belki" (48.80) derin bir nefes alır.
// "azîm" (49.18): yanında (elinde değil) büyük, güzel, altın kumla dolu bir kum saati yerden yükselerek belirir.
// "sermaye" (49.68): kamera geri çekilip kum saatinin büyüklüğünü gösterir; üst haznedeki kum parıldar (dolu, akmıyor).
// "elinde bulunan insan" (50.30–51.30): adam başını kaldırıp ona sakin, düşünceli bakar. Işın, küre, sikke yok.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const D = require('./_s13_dawn');
const { seg, E, lerp, clamp, rgba, TAU } = C;
const d = C.deg;

const MAN = { x: 300, y: 1318, h: 560 };
const T_RISE = 49.12, T_REVEAL = 49.6;

const REST = M.pose({ armN: d(3), elbowN: d(9), handN: d(4), armF: d(-3), elbowF: d(8), neck: d(5), head: d(-1), eye: 0.88, brow: 0.05 });
function poseAt(t) {
  const br = Math.sin(t * 2.3);
  const p = Object.assign({}, REST, { torso: REST.torso + d(0.6) * br, py: 0.0012 * br });
  // "Belki": derin nefes (göğüs açılır, baş hafif kalkar)
  const breath = Math.sin(Math.PI * seg(t, 48.7, 49.2));
  p.torso -= d(2.5) * breath; p.head -= d(4) * breath; p.armN += d(2) * breath; p.armF -= d(1.5) * breath;
  // kum saati belirince başını ona çevirir (hafif şaşkınlık), sonra sakin ve düşünceli bakar
  const look = E.inOutCubic(seg(t, 49.2, 49.6));
  p.head = lerp(p.head, d(-22), look); p.neck = lerp(p.neck, d(-2), look);
  const wonder = Math.sin(Math.PI * seg(t, 49.2, 50.0));
  p.eye = lerp(p.eye, 1, wonder); p.brow = lerp(p.brow, -0.25, wonder); p.torso -= d(2) * wonder;
  const calm = E.inOutSine(seg(t, 50.3, 51.0));
  p.head = lerp(p.head, d(-26), calm); p.mouth = 0.22 * calm; p.eye = lerp(p.eye, 0.86, calm); p.brow = lerp(p.brow, 0.15, calm);
  // "insan": küçük, kabullenen bir baş eğişi
  p.head += d(5) * Math.sin(Math.PI * seg(t, 50.95, 51.45));
  if ((t > 48.5 && t < 48.58) || (t > 51.5 && t < 51.58)) p.eye = 0.1;
  return p;
}

function cam(t) {
  const k = E.inOutCubic(seg(t, T_RISE + 0.05, T_REVEAL + 0.4));
  const k2 = E.inOutSine(seg(t, 50.2, 51.9));
  return {
    zoom: lerp(1.28, 1.02, k) + 0.07 * k2 + 0.015 * seg(t, 47.9, T_RISE),
    cx: lerp(430, 548, k) - 10 * k2,
    cy: lerp(1110, 1060, k) - 22 * k2,
  };
}

// s12'nin son kadrajı s13'ün açılışıyla birebir eşleşsin diye (kaynak ayrıştırmadan) doğrudan okunur
const MATCH = (() => { const c = cam(48.2); return { t: 48.2, zoom: c.zoom, cx: c.cx, cy: c.cy, man: Object.assign({}, MAN), pose: poseAt(48.2), light: -2.55 }; })();

module.exports = {
  MATCH, cam, poseAt, MAN,
  draw(ctx, t, lt) {
    const c = cam(t);
    const [bx, by] = R.breathe(t, 3, 13);
    R.camera(ctx, { zoom: c.zoom, cx: c.cx + bx, cy: c.cy + by });
    ctx.drawImage(D.bgTall(), -D.BG_PAD, 0);
    ctx.save(); ctx.globalAlpha = 0.75 * (1 - 0.7 * seg(t, 47.9, 50.5)); R.stars(ctx, C.W, 560, 34, 1380, t); ctx.restore();
    ctx.drawImage(D.dawnCloud('a', 460, 120, 1391), 600 + t * 6 - 300, 300);
    ctx.drawImage(D.dawnCloud('b', 340, 90, 1392), -80 + t * 4 - 190, 520);
    ctx.drawImage(D.dawnCloud('c', 260, 70, 1393), 760 + t * 5 - 245, 690);
    // şafak ilerledikçe ufuktaki sıcak ışık artar (gün başlıyor)
    P.glow(ctx, 140, 1150, 820, '#FFD6A0', 0.22 * seg(t, 48.2, 51.7), 'screen');

    const grow = seg(t, T_RISE, T_RISE + 0.55);
    D.drawHourglass(ctx, t, { grow, top: 1, flow: 0, glow: 0 });
    D.birthPuff(ctx, t, T_RISE + 0.05);

    // adam ve gölgesi
    ctx.save(); ctx.fillStyle = rgba('#1E2A3A', 0.28); ctx.beginPath(); ctx.ellipse(MAN.x - 30, MAN.y + 4, 100, 13, 0, 0, TAU); ctx.fill(); ctx.restore();
    M.drawMan(ctx, poseAt(t), { x: MAN.x, y: MAN.y, h: MAN.h, light: -2.55 });
    D.flowers(ctx, t, E.inOutSine(seg(t, 49.3, 50.6)));
  },
  sfx: [
    { t: 48.78, type: 'wind', gain: 0.14 },
    { t: 49.14, type: 'swell', gain: 0.3 },
    { t: 49.2, type: 'rustle', gain: 0.22 },
  ],
};
