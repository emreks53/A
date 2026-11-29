// S09 — "geçmiş lezzetleri ve gelecek belaları düşünmek vasıtasıyla," (27.30–32.00)
// Adam bir taşın üstünde oturur (çayırda zaman çizgisi/sembol yok).
// 27.76 "geçmiş lezzetleri": solda sepya düşünce bulutu (ziyafet sofrası, bahar bahçesi), adam tatlı tatlı hatırlar;
// resim tozlaşıp ufalanır. 29.36 "gelecek belaları": sağda soğuk gri-leylak düşünce bulutu, içinde GERÇEK musibetler:
// aynı adam ihtiyarlamış, hasta yatakta; başucunda ilaçlar, pencerede çıplak kış ağacı (hava mecazı yok: fırtına/
// şimşek/yağmur yok; süs parıltısı yok). Adam endişeyle o buluta bakar. 30.40 "düşünmek": bulutlar söner, adam başını ellerine alır.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const L = require('./_s05_lib');
const TH = require('./_s05_think');
const { seg, E, lerp, clamp, rgba, mix, TAU, rng } = C;
const d = C.deg;

const MAN = { x: 478, y: 1302, h: 600 };
const LA = -2.3;
const HORIZ = 1188;
const SS = 1.25;
const PAST_AT = [326, 566], FUT_AT = [754, 640];

// ---------- pozlar ----------
// uzak ayak 34 px geride (iki ayakkabı üst üste binmesin)
const SIT = M.pose({ py: -0.224, thighN: d(85), kneeN: d(85), thighF: d(84), kneeF: d(98), footF: d(14), torso: d(6), neck: d(6), head: d(10), armN: d(15), elbowN: d(38), handN: d(25), armF: d(10), elbowF: d(42), handF: d(25), eye: 0.9, brow: 0.25 });
// geçmişe dönük (bütün beden sola döner): dik oturuş, baş kalkık, geçmiş bulutuna bakar
const BACK = M.pose(Object.assign({}, SIT, { torso: d(2), neck: d(0), head: d(-18), brow: 0.5, eye: 0.85, armF: d(8), elbowF: d(44) }));
// geleceğe dönük: dik/hafif öne, elleri dizlerini sıkıca kavrar, kaşlar endişeli
const ANX = M.pose(Object.assign({}, SIT, { torso: d(5), neck: d(2), head: d(-14), armN: d(18), elbowN: d(36), handN: d(22), armF: d(13), elbowF: d(40), grip: 0.85, eye: 1, brow: 1, mouth: -0.5 }));
// dönüş anı (taşın üstünde gövdeyle dönerken): öne eğilip elleriyle taşa dayanır, bacaklar toplanır
// dirsekler dizlerde, yüz avuçlarda (klasik çaresizlik duruşu: siluet tek bakışta okunur)
const HANDS = M.pose(Object.assign({}, SIT, { torso: d(40), neck: d(14), head: d(36), armN: d(8), elbowN: d(152), handN: d(-45), armF: d(12), elbowF: d(150), handF: d(-45), eye: 0.1, brow: 1, mouth: -0.6, grip: 0.3 }));

// beden hiç dönmez (ayna yok): geçmişte baş kalkık, gözler yarı kapalı, tatlı bir hatırlayış;
// gelecekte gelecek bulutuna (önünde, sağ üstte) endişeyle bakar
const X_R = MAN.x, X_L = MAN.x + 1;
const DREAM = M.pose(Object.assign({}, SIT, { torso: d(1), neck: d(-2), head: d(-16), eye: 0.35, brow: 0.2, armF: d(8), elbowF: d(44) }));
function expressBack(p, t) {
  // önce tatlı bir anı (hafif gülümseme), ufalanırken hüzün
  const fond = E.smooth(seg(t, 28.0, 28.35)) * (1 - E.smooth(seg(t, 28.75, 29.15)));
  const sad = E.smooth(seg(t, 28.85, 29.2));
  p.mouth = lerp(p.mouth, 0.35, fond) - 0.45 * sad;
  p.brow += 0.6 * sad; p.eye = lerp(p.eye, 0.6, sad); p.head += d(6) * sad;
  return p;
}
function poseAt(t) {
  const dir = 1, x = X_R;
  let p = M.lerpPose(SIT, DREAM, E.inOutCubic(seg(t, 27.72, 28.1)));
  p = expressBack(p, t);
  const a = E.inOutCubic(seg(t, 29.22, 29.58));
  if (a > 0) p = M.lerpPose(p, ANX, a);
  p = Object.assign({}, p);
  const h = E.inOutCubic(seg(t, 30.32, 30.95));
  if (h > 0) p = M.lerpPose(p, HANDS, h);
  // ağırlık: sonra yavaşça daha da çöker
  const sag = E.inOutSine(seg(t, 30.95, 32.2));
  p.torso += d(3) * sag; p.head += d(3) * sag;
  // nefes
  const br = Math.sin(t * 2.6) * (1 - h * 0.5);
  p.torso += d(0.8) * br; p.py += 0.0015 * br;
  if (h > 0.5) p.torso += d(0.7) * Math.sin(t * 7.5) * Math.exp(-Math.max(0, t - 31.0) * 1.5) * (t > 31.0 ? 1 : 0);
  return { p, dir, x };
}

// yakın kolun gövdeye/uyluğa düşen gölgesi: beyaz gömlekli kol beyaz gövdeyle tek leke gibi birleşmesin
function torsoPts(s, h, p) {
  const t = p.torso, up = s.td, fw = [Math.cos(t), Math.sin(t)];
  const at = (k, f) => [s.hip[0] + up[0] * k * M.L.torso * h + fw[0] * f * h, s.hip[1] + up[1] * k * M.L.torso * h + fw[1] * f * h];
  const hu = p.spine;
  return P.smoothPts([at(-0.2, -0.055), at(0.15, -0.062), at(0.55, -0.068 - hu * 0.02), at(0.86, -0.06 - hu * 0.035), at(1.02, -0.035 - hu * 0.02), at(1.06, 0.0), at(1.0, 0.035), at(0.82, 0.066), at(0.6, 0.064), at(0.35, 0.056), at(0.05, 0.062), at(-0.2, 0.058)], true, 6);
}
function armShadow(p, k) {
  return (ctx, s, h) => {
    if (k <= 0.01) return;
    const A = s.armN, cap = M.capsule;
    const clip = L.unionPath([torsoPts(s, h, p), cap(s.legN.hip, s.legN.knee, 0.085 * h, 0.06 * h)]);
    const off = [0.016 * h, 0.014 * h];
    const sh = L.unionPath([cap(A.shoulder, A.elbow, 0.062 * h, 0.05 * h), cap(A.elbow, A.wrist, 0.05 * h, 0.042 * h)].map((q) => q.map(([x, y]) => [x + off[0], y + off[1]])));
    ctx.save(); ctx.clip(clip); ctx.fillStyle = rgba('#7E76A8', 0.5 * k); ctx.fill(sh); ctx.restore();
  };
}
function drawMan(ctx, t) {
  const { p, dir, x } = poseAt(t);
  const mid = armShadow(p, 0.55 + 0.45 * E.smooth(seg(t, 30.4, 30.9)));
  L.seatedMan(ctx, p, { x, y: MAN.y, h: MAN.h, dir, light: LA, mid });
  return { s: M.skeleton(p, MAN.h), dir, x };
}

// ---------- arka plan (önbellek) ----------
function skyCv() {
  const w = C.W + 80, h = HORIZ + 60;
  return L.hcache('s09sky', w, h, SS, (x) => {
    x.fillStyle = P.UNDERPAINT; x.fillRect(0, 0, w, h);
    P.bandFill(x, null, { x0: 0, y0: 0, x1: w, y1: h, w, h }, ['#2C2F6E', '#3E4590', '#6266AC', '#9A92C6', '#D7B9C8', '#F0CFC0'], { seed: 131, wMin: 22, wMax: 42, lMin: 90, lMax: 280, stops: [0, 0.22, 0.45, 0.68, 0.88, 1] });
    // birkaç ince bulut şeridi
    const r = rng(132);
    for (let i = 0; i < 9; i++) { const y = r.range(200, 950), x0 = r.range(-80, w), len = r.range(160, 380); x.save(); x.globalAlpha = 0.75; P.stroke(x, x0, y, x0 + len, y + r.range(-6, 6), r.range(14, 24), r.chance(0.5) ? '#B8AED6' : '#8C86C2', r.int(1, 1e9), { detail: 0.6, taper1: 0.6 }); x.restore(); }
    R.stars(x, w, 600, 26, 133, 0, { maxY: 0.8 });
  });
}
function groundCv() {
  const w = C.W + 80, y0 = HORIZ - 70, h = C.H + 60 - y0;
  return L.hcache('s09ground', w, h, SS, (x) => {
    x.translate(0, -y0);
    // uzak tepeler
    const top = []; for (let i = 0; i <= 60; i++) { const u = i / 60; top.push([u * w, HORIZ - 30 - 26 * Math.sin(u * 6 + 1) - 14 * Math.sin(u * 13 + 2)]); }
    const far = top.concat([[w, HORIZ + 40], [0, HORIZ + 40]]);
    P.toneShape(x, far, { base: '#5C5A9C', dark: '#45437E', light: '#7674B4', seed: 134, shadowW: 0.02, lightW: 0.01, dabs: 12, rimW: 4 });
    // çayır
    const gt = []; for (let i = 0; i <= 60; i++) { const u = i / 60; gt.push([u * w, HORIZ + 6 * Math.sin(u * 5 + 0.3)]); }
    const g = gt.concat([[w, C.H + 60], [0, C.H + 60]]);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 6; x.setLineDash([110, 60, 40, 90]); x.stroke(P.pathOf(gt, false)); x.restore();
    x.save(); x.clip(P.pathOf(g)); x.fillStyle = '#3F7468'; x.fillRect(0, HORIZ - 20, w, 900); x.restore();
    P.bandFill(x, P.pathOf(g), { x0: 0, y0: HORIZ, x1: w, y1: C.H + 60, w, h: C.H + 60 - HORIZ }, ['#6E9C86', '#4F8676', '#3C6E66', '#2F5C5A'], { seed: 135, wMin: 16, wMax: 30, lMin: 80, lMax: 240, stops: [0, 0.15, 0.45, 1] });
    const r = rng(136);
    for (let i = 0; i < 14; i++) { const gx = r.range(20, w - 20); R.grass(x, gx, r.range(HORIZ + 40, 1400), r.range(22, 34), r.int(1, 999), { c1: '#2F5C5A', c2: '#6E9C86' }); }
  });
}
function stoneCv() {
  const w = 300, h = 190, ox = 350, oy = 1140; // dünya koordinatında (350..650, 1140..1330)
  return L.hcache('s09stone', w, h, SS, (x) => {
    x.translate(-ox, -oy);
    // gölge
    x.fillStyle = rgba('#1E2A3A', 0.35); x.beginPath(); x.ellipse(505, 1312, 150, 16, 0, 0, TAU); x.fill();
    const pts = P.smoothPts([[372, 1314], [366, 1252], [390, 1198], [446, 1167], [530, 1163], [592, 1184], [624, 1238], [622, 1314]], true, 8);
    P.toneShape(x, pts, { base: '#9C95BA', dark: '#5E567E', light: '#D4CEE8', seed: 137, shadowW: 0.16, lightW: 0.1, dabs: 14, strokeAng: 0.3 });
    // yosun
    const r = rng(138);
    for (let i = 0; i < 6; i++) { const mx = r.range(390, 600), my = r.range(1180, 1230); P.stroke(x, mx, my, mx + r.range(16, 34), my + r.range(-4, 4), r.range(7, 11), r.chance(0.5) ? '#7CA86A' : '#5E8E5E', r.int(1, 1e9), { detail: 0.4 }); }
    for (let i = 0; i < 7; i++) R.grass(x, r.range(370, 630), 1316, r.range(18, 30), r.int(1, 999), { c1: '#2F5C5A', c2: '#7CA88A' });
  });
}

// ---------- bulutların durumu ----------
function bubbleState(t) {
  const pastPop = C.pop(t, 27.68, 0.55, 1.6), futPop = C.pop(t, 29.28, 0.55, 1.6);
  // bulutlar başın üstüne gelmez; yanlarda kalır ve adam başını ellerine alırken söner
  return {
    past: { x: PAST_AT[0], y: PAST_AT[1] + Math.sin(t * 1.3) * 5, s: pastPop * 0.8, crumble: Math.max(0, t - 28.75), dusty: E.smooth(seg(t, 28.9, 29.7)) },
    // gelecek resmi çok yavaşça yaklaşır (ağırlaşan endişe); titreme/parlama yok
    fut: { x: FUT_AT[0], y: FUT_AT[1] + Math.sin(t * 1.1 + 1) * 5, s: futPop * 0.8, zoom: lerp(1, 1.06, E.inOutSine(seg(t, 29.4, 31.0))) },
  };
}

module.exports = {
  draw(ctx, t) {
    // kamera: yavaş itme; "düşünmek"te başa doğru
    const push = E.inOutCubic(seg(t, 30.3, 31.3));
    const zoom = lerp(1.2, 1.26, E.inOutSine(seg(t, 26.95, 30.3))) + 0.1 * push;
    const [bx, by] = R.breathe(t, 2.5, 91);
    R.camera(ctx, { zoom, cx: lerp(540, 572, push) + bx, cy: lerp(950, 985, push) + by });
    const dim = 0.2 * E.smooth(seg(t, 30.4, 31.4));
    ctx.drawImage(skyCv(), -40, -40, C.W + 80, HORIZ + 60);
    const g0 = HORIZ - 70; ctx.drawImage(groundCv(), -40, g0, C.W + 80, C.H + 60 - g0);
    const bs = bubbleState(t);
    // renk sıcaklığı: geçmiş solda sıcak ışık, gelecek sağda soğuk, solgun gölge (yumuşak)
    const pastVis = clamp(bs.past.s) * (1 - 0.6 * bs.past.dusty), futVis = clamp(bs.fut.s);
    if (pastVis > 0.01) P.glow(ctx, bs.past.x, bs.past.y + 250, 640, '#FFC878', 0.14 * pastVis);
    if (futVis > 0.01) {
      ctx.save(); ctx.globalCompositeOperation = 'multiply';
      const g = ctx.createRadialGradient(bs.fut.x, bs.fut.y + 200, 80, bs.fut.x, bs.fut.y + 200, 760);
      g.addColorStop(0, rgba('#8A8CB4', 0.4 * futVis)); g.addColorStop(1, rgba('#8A8CB4', 0));
      ctx.fillStyle = g; ctx.fillRect(-60, -60, C.W + 120, C.H + 120); ctx.restore();
    }
    ctx.drawImage(stoneCv(), 350, 1140, 300, 190);
    const out = E.smooth(seg(t, 30.45, 31.0));   // "düşünmek": başını ellerine alırken düşünce bulutları söner
    const drawB = (which) => {
      const b = bs[which];
      if (b.s <= 0.01 || out >= 0.99) return;
      ctx.save(); ctx.globalAlpha *= 1 - out;
      TH.bubble(ctx, which === 'past' ? 'past' : 'future', b.x, b.y - 30 * out, { scale: b.s * (1 - 0.15 * out), crumble: b.crumble, dusty: b.dusty, t, zoom: b.zoom, heavy: 0 });
      ctx.restore();
    };
    drawB('past');
    drawB('fut');
    // ortamı karart (ağırlık)
    if (dim > 0.005) { ctx.save(); ctx.fillStyle = rgba('#1A1634', dim); ctx.fillRect(-60, -60, C.W + 120, C.H + 120); ctx.restore(); }
    const man = drawMan(ctx, t);
    // düşünce noktacıkları: baştan buluta
    // noktacıkların kökü: başın dinlenme konumu (dönüş anındaki ayna sıçramasını izlemesin)
    const bk = (man.x - X_R) / (X_L - X_R);
    const hw = [man.x + 35 * (1 - 2 * bk), MAN.y - 403];
    const dotFade = 1 - E.smooth(seg(t, 30.45, 30.9));
    if (dotFade > 0) {
      ctx.save(); ctx.globalAlpha *= dotFade;
      TH.dots(ctx, hw[0] - 10, hw[1] - 70, bs.past.x + 60, bs.past.y + 120, seg(t, 27.45, 27.75), 'past');
      TH.dots(ctx, hw[0] + 20, hw[1] - 70, bs.fut.x - 70, bs.fut.y + 120, seg(t, 29.05, 29.35), 'future');
      ctx.restore();
    }
  },
  sfx: [
    { t: 27.68, type: 'bubble', gain: 0.22 },
    { t: 28.8, type: 'sand', gain: 0.3 },
    { t: 29.28, type: 'bubble', gain: 0.2 },
    { t: 29.75, type: 'heartbeat', gain: 0.2 },
    { t: 30.4, type: 'wind', gain: 0.25 },
  ],
};
