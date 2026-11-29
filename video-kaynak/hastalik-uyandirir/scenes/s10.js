// S10 — "hayvana nisbeten en edna bir derecede" (32.00–35.50)
// Mecaz canlandırılmaz (terazi yok): gerçek bir karşılaştırma. Güneşli çayırda kelebekler arasında keyifle otlayan,
// anı yaşayan bir koyun; az ötede ağacın gölgesinde bir taşın üstünde, düşüncelerin ağırlığıyla kederli oturan adam
// (eli alnında) koyuna bakar. 32.38 "hayvana": koyun yakın planı; 32.78 "nisbeten": kamera ikisini birlikte gösterir;
// 34.18 "en edna": kamera mutlu koyundan kederli adama kayar, adamın duruşu çöker (başı ellerine düşer);
// 34.54–35.2 "bir derecede": derin bir iç çekiş, sessiz kalış.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const L = require('./_s05_lib');
const { seg, E, lerp, clamp, rgba, mix, shade, TAU, rng } = C;
const d = C.deg;

const SS = 1.6, LA = -2.3, MG = 50;
// derinlik: mutlu koyun önde ve büyük, kederli adam taşında orta planda
const GROUND = 1010;
const SHEEP_AT = { x: 280, y: 1262, s: 450 };
const MAN = { x: 826, y: 1090, h: 450 };
const SUN = { x: 170, y: 300, R: 84 };

// ---------- pozlar (oturan adam, sola, koyuna dönük) ----------
const SIT = { py: -0.224, thighN: d(85), kneeN: d(85), thighF: d(84), kneeF: d(98), footF: d(14) };
// düşünceli ve kederli: dirsek havada, eli alnında, gözü koyunda
const LOOK = M.pose(Object.assign({}, SIT, { torso: d(28), neck: d(8), head: d(-6), armN: d(40), elbowN: d(137), handN: d(-15), armF: d(14), elbowF: d(36), handF: d(22), eye: 0.85, brow: 1, mouth: -0.5, grip: 0.2 }));
// "en edna": çöker; başı avucuna düşer, gözler kapanır, omuzlar iner
const SINK = M.pose(Object.assign({}, SIT, { torso: d(40), neck: d(14), head: d(36), armN: d(8), elbowN: d(152), handN: d(-45), armF: d(20), elbowF: d(-10), handF: d(5), eye: 0.1, brow: 1, mouth: -0.65, grip: 0.3 }));
function manPose(t) {
  const k = E.inOutCubic(seg(t, 34.1, 34.62));
  const p = M.lerpPose(LOOK, SINK, k);
  // ağır nefes; "bir derecede"de derin iç çekiş (omuzlar kalkıp iner)
  const br = Math.sin(t * 2.2);
  const sigh = Math.sin(Math.PI * seg(t, 34.7, 35.5));
  p.torso += d(0.8) * br - d(3) * sigh; p.py += 0.0015 * br + 0.004 * sigh;
  p.head += d(1.5) * Math.sin(t * 0.9) * (1 - k);
  // bakışı koyunu izler (koyun başını kaldırınca)
  p.head -= d(4) * C.win(t, 32.9, 33.7, 0.25, 0.3) * (1 - k);
  return p;
}

// ---------- önbellekli katmanlar ----------
function skyCv() {
  const w = C.W + 2 * MG, h = 1150;
  return L.hcache('s10nsky', w, h, SS, (x) => {
    x.fillStyle = P.UNDERPAINT; x.fillRect(0, 0, w, h);
    P.bandFill(x, null, { x0: 0, y0: 0, x1: w, y1: h, w, h }, ['#1F4FB0', '#2A6CC8', '#2E8FD2', '#4FBCD4', '#A6DDE6', '#F0F0D2'], { seed: 171, wMin: 22, wMax: 42, lMin: 90, lMax: 280, stops: [0, 0.18, 0.4, 0.62, 0.84, 1] });
    L.cloud2(x, 640 + MG, 210, 96, 5, { lightAng: -2.3 });
    L.cloud2(x, 1000 + MG, 420, 70, 9, { lightAng: -2.3 });
    L.cloud2(x, 330 + MG, 560, 62, 12, { lightAng: -2.3 });
  });
}
const GY0 = 500;
function groundCv() {
  const w = C.W + 2 * MG, y0 = GY0, h = C.H + MG - y0;
  return L.hcache('s10nground', w, h, SS, (x) => {
    x.translate(MG, -y0);
    const X0 = -MG, X1 = C.W + MG;
    const line = (fn) => { const o = []; for (let X = X0; X <= X1; X += 12) o.push([X, fn(X)]); return o; };
    const ft = line((X) => 880 - 34 * Math.sin(X / 160 + 0.8) - 14 * Math.sin(X / 60 + 1));
    P.toneShape(x, ft.concat([[X1, 1100], [X0, 1100]]), { base: '#6FB2A0', dark: '#4E9488', light: '#94CDB4', seed: 172, shadowW: 0.02, lightW: 0.01, dabs: 12, rimW: 5 });
    const mt = line((X) => 935 - 18 * Math.sin(X / 110 + 2.2));
    P.toneShape(x, mt.concat([[X1, 1120], [X0, 1120]]), { base: '#7FBF7A', dark: '#5E9E6A', light: '#A6D68A', seed: 173, shadowW: 0.02, lightW: 0.01, dabs: 10, rimW: 4 });
    const gt = line((X) => GROUND - 40 + 6 * Math.sin(X / 70));
    const g = gt.concat([[X1, C.H + MG], [X0, C.H + MG]]);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 7; x.setLineDash([120, 60, 40, 90]); x.translate(0, -3); x.stroke(P.pathOf(gt, false)); x.restore();
    x.save(); x.clip(P.pathOf(g)); x.fillStyle = '#4DA552'; x.fillRect(X0, 900, X1 - X0, 1200); x.restore();
    P.bandFill(x, P.pathOf(g), { x0: X0, y0: GROUND - 60, x1: X1, y1: C.H + MG, w: X1 - X0, h: C.H + MG - GROUND + 60 }, ['#9AD25A', '#5DB352', '#3E9B4F', '#33904A', '#2A8246'], { seed: 174, wMin: 18, wMax: 34, lMin: 80, lMax: 240, stops: [0, 0.1, 0.3, 0.6, 1] });
    const r = rng(175);
    for (let i = 0; i < 16; i++) { const k = r.int(2, gt.length - 4), p0 = gt[k], p1 = gt[k + 2]; P.stroke(x, p0[0], p0[1] + 10, p1[0], p1[1] + 10, r.range(8, 13), '#B4E06A', r.int(1, 1e9), { detail: 0.5 }); }
    // çiçekli çayır (sırtta; anlam bandı sakin kalsın)
    for (let i = 0; i < 14; i++) { const gx = r.range(X0 + 20, X1 - 20); R.grass(x, gx, GROUND - 20 + r.range(0, 200), r.range(24, 40), r.int(1, 999), { c1: '#2F8A45', c2: '#7CC04B' }); }
    for (let i = 0; i < 16; i++) { const fx = r.range(X0 + 20, X1 - 20); R.flower(x, fx, GROUND - 20 + r.range(0, 210), r.range(8, 13), r.int(1, 99), { color: r.chance(0.5) ? '#FFFFFF' : '#FFD34E', dark: '#B8A9DA', inner: '#F6C83B' }); }
    // ön plan: alt köşelerde iri ot ve kır çiçekleri (anlam bandının altında; boş bir yarım ekran kalmasın)
    for (let i = 0; i < 9; i++) { const side = i % 2 ? 1 : -1, gx = side < 0 ? r.range(X0, 230) : r.range(860, X1), gy = r.range(1640, 1860); R.grass(x, gx, gy, r.range(60, 90), r.int(1, 999), { c1: '#24703E', c2: '#4E9A44' }); }
    for (let i = 0; i < 6; i++) { const side = i % 2 ? 1 : -1, fx = side < 0 ? r.range(X0 + 30, 200) : r.range(880, X1 - 30); R.flower(x, fx, r.range(1620, 1800), r.range(20, 28), r.int(1, 99), { color: r.chance(0.5) ? '#FFFFFF' : '#FFD34E', dark: '#B8A9DA', inner: '#F6C83B' }); }
    // sağda ağaç (adamın üstüne gölge düşüren)
    R.roundTree(x, 1010, GROUND + 30, 200, 7, { base: '#3E9B4F', dark: '#17573A', light: '#8CCB4C' });
  });
}
const ROCK = { ox: MAN.x - 190, oy: MAN.y - 0.276 * MAN.h - 40, w: 340, h: 0.276 * MAN.h + 70 };
function rockCv() {
  const { ox, oy, w, h } = ROCK, k = MAN.h / 500, X = (dx) => MAN.x + dx * k;
  return L.hcache('s10nrock2', w, h, SS, (x) => {
    x.translate(-ox, -oy);
    x.fillStyle = rgba('#1E3A2A', 0.3); x.beginPath(); x.ellipse(X(-12), MAN.y + 2, 150 * k, 14 * k, 0, 0, TAU); x.fill();
    const top = MAN.y - 0.276 * MAN.h + 8;
    const pts = P.smoothPts([[X(-140), MAN.y + 4], [X(-144), top + 50 * k], [X(-112), top + 8], [X(-42), top - 6], [X(38), top + 2], [X(90), top + 40 * k], [X(102), MAN.y + 4]], true, 8);
    P.toneShape(x, pts, { base: '#9C95BA', dark: '#5E567E', light: '#D4CEE8', seed: 176, shadowW: 0.16, lightW: 0.1, dabs: 10, strokeAng: 0.3 });
    const r = rng(177);
    for (let i = 0; i < 5; i++) { const mx = r.range(X(-110), X(70)), my = r.range(top + 4, top + 24); P.stroke(x, mx, my, mx + r.range(16, 30), my + r.range(-3, 3), r.range(6, 10), r.chance(0.5) ? '#7CA86A' : '#5E8E5E', r.int(1, 1e9), { detail: 0.4 }); }
    for (let i = 0; i < 6; i++) R.grass(x, r.range(X(-140), X(100)), MAN.y + 6, r.range(16, 24), r.int(1, 999), { c1: '#2F8A45', c2: '#7CC04B' });
  });
}

// ---------- canlılar ----------
function drawSheep(ctx, t) {
  // çoğunlukla otlar; 32.9'da başını kaldırıp keyifle çiğner, 34.8'de yeniden
  const up = C.win(t, 32.85, 33.75, 0.25, 0.3) + 0.9 * C.win(t, 34.75, 35.9, 0.3, 0.3);
  const graze = lerp(0.95, 0.3, up) + Math.sin(t * 1.9) * 0.04;
  // kuyruk sallanır gibi küçük gövde zıplaması (keyif)
  const hop = Math.max(0, Math.sin((t - 33.0) * TAU * 1.6)) * C.win(t, 33.0, 33.6, 0.1, 0.1) * 10;
  L.sheep(ctx, SHEEP_AT.x, SHEEP_AT.y - hop, SHEEP_AT.s, { dir: 1, graze, chew: t * 10, seed: 3, bob: Math.sin(t * 10) * up });
}
function butterflies(ctx, t) {
  const bs = [[0, 1.0, '#F59A2E', '#FFD45A'], [2.3, 1.25, '#5FA8E8', '#CFEAFF'], [4.1, 0.85, '#F07BB2', '#FCE3EE']];
  for (const [ph, sp, c1, c2] of bs) {
    const x = SHEEP_AT.x + Math.cos(t * 1.4 * sp + ph) * 230 + Math.sin(t * 3.1 + ph) * 26;
    const y = SHEEP_AT.y - 400 + Math.sin(t * 2.1 * sp + ph) * 80;
    L.butterfly(ctx, x, y, 38, t * 16 + ph, { c1, c2, rot: Math.sin(t * 2 + ph) * 0.3 });
  }
}

module.exports = {
  draw(ctx, t) {
    // kamera: koyun → ikili plan (32.78) → kederli adam (33.95–34.7)
    // ikili plan boyunca ikisi de kadrajda: önce koyuna ağırlık, "en edna"da kederli adama doğru itme
    const a = E.inOutCubic(seg(t, 32.6, 33.5)), b = E.inOutCubic(seg(t, 33.95, 34.75));
    const zoom = lerp(lerp(1.1, 1.04, a), 1.3, b) + 0.02 * E.smooth(seg(t, 34.75, 35.8));
    const cx = lerp(lerp(450, 520, a), 655, b), cy = lerp(lerp(1010, 990, a), 985, b);
    const [bx, by] = R.breathe(t, 2.5, 107);
    R.camera(ctx, { zoom, cx: cx + bx, cy: cy + by });
    ctx.drawImage(skyCv(), -MG, -60, C.W + 2 * MG, 1150);
    L.sun2(ctx, SUN.x, SUN.y, SUN.R, t, { seed: 4 });
    ctx.drawImage(groundCv(), -MG, GY0, C.W + 2 * MG, C.H + MG - GY0);
    // koyunun üstünde sıcak güneş; adam ağacın serin gölgesinde (doğal ışık, simge değil)
    P.glow(ctx, SHEEP_AT.x, SHEEP_AT.y - 180, 560, '#FFE7A0', 0.34);
    ctx.save(); ctx.globalCompositeOperation = 'multiply';
    const g = ctx.createRadialGradient(MAN.x + 40, MAN.y - 180, 50, MAN.x + 40, MAN.y - 180, 360);
    g.addColorStop(0, rgba('#7A86B8', 0.42)); g.addColorStop(0.65, rgba('#7A86B8', 0.22)); g.addColorStop(1, rgba('#7A86B8', 0));
    ctx.fillStyle = g; ctx.fillRect(MAN.x - 460, MAN.y - 680, 920, 900); ctx.restore();
    ctx.drawImage(rockCv(), ROCK.ox, ROCK.oy, ROCK.w, ROCK.h);
    // adam (orta planda, gölgede, koyuna bakar)
    L.seatedMan(ctx, manPose(t), { x: MAN.x, y: MAN.y, h: MAN.h, dir: -1, light: LA });
    drawSheep(ctx, t);
    butterflies(ctx, t);
  },
  sfx: [
    { t: 32.4, type: 'birds', gain: 0.14 },
    { t: 32.95, type: 'rustle', gain: 0.16 },
    { t: 34.7, type: 'wind', gain: 0.16 },
  ],
};
