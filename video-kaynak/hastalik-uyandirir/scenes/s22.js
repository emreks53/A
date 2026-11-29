// S22 — "Gururu bırak, seni yaratanı düşün," (90.50–93.80)   [VIDEO-KURALLARI: mecaz maddileşmez, Allah tasvir edilmez]
// Şafak öncesi sakin bir tepe; ışık sabit, hiçbir şey parlamaz/doğmaz.
// 90.94 "Gururu": gerçek beden dili — çene havada, göğüs kabarık, eller belde (kibir).
// 91.32 "bırak": bırakır — omuzlar yumuşar, eller iner, başı eğilir (tevazu).
// 92.36 "seni yaratanı düşün": tefekkür — ayağının dibindeki küçük bir çiçeği fark eder, çömelip yakından,
// hayranlıkla seyreder; elini usulca yaprağa uzatır, bir kelebek çiçeğe konar. Gök yükselişi, güneş, ışın YOK.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const L = require('./_s21_lib');
const L5 = require('./_s05_lib');
const Wk = require('./_s21_walk');
const { seg, E, lerp, clamp, rgba, mix, TAU, rng, shade } = C;
const d = C.deg;

const MAN = { x: 400, y: 1262, h: 660 };
const T = { proud: 90.94, let: 91.3, notice: 92.2, crouch0: 92.36, crouch1: 92.95, touch: 93.05, fly: 92.75, land: 93.2 };
const X0 = -110, X1 = 1190;
const groundY = (x) => MAN.y + 0.00012 * (x - 420) * (x - 420);


// ---------- gök ----------
// şafak: tepede derin kobalt, menekşe, ufukta güçlü pembe-turuncu bant (dağ sırtının hemen üstünde, y≈780–1000)
const SKY_STOPS = [0, 0.195, 0.4, 0.527, 0.618, 0.7, 0.764, 0.836, 1];
function skyCv(kind) {
  const y0 = -760, y1 = 1440;
  const cols = kind === 'dawn'
    ? ['#122070', '#1C3496', '#3448B0', '#7A52AE', '#D45C98', '#FF7E5A', '#FFAE52', '#FFD27E', '#FFE7A8']
    : ['#0B0D2C', '#10153E', '#1A225C', '#283272', '#3A4282', '#504C8A', '#6A5890', '#86669A', '#9A74A0'];
  return L.hcache('s22sky' + kind, X0, y0, X1 - X0, y1 - y0, 1.1, (x) => {
    const g = x.createLinearGradient(0, y0, 0, y1); cols.forEach((c, i) => g.addColorStop(SKY_STOPS[i], c));
    x.fillStyle = g; x.fillRect(X0, y0, X1 - X0, y1 - y0);
    P.bandFill(x, null, { x0: X0, y0, x1: X1, y1, w: X1 - X0, h: y1 - y0 }, cols, { seed: kind === 'dawn' ? 2231 : 2232, stops: SKY_STOPS, wMin: 22, wMax: 42, lMin: 100, lMax: 300, mixJitter: 0.05 });
    // ince bulut şeritleri: şafakta altı pembe-altın, öncesinde koyu mor
    const r = rng(2233);
    for (let i = 0; i < 16; i++) {
      const cy = r.range(80, 880), cx = r.range(X0, X1), len = r.range(220, 520), w = r.range(14, 26);
      const base = kind === 'dawn' ? mix('#5A3A9A', '#E8608A', clamp((cy - 80) / 800)) : mix('#232A62', '#4A4686', clamp((cy - 80) / 800));
      P.stroke(x, cx, cy, cx + len, cy + r.range(-6, 6), w, base, r.int(1, 1e9), { detail: 0.6, taper1: 0.55 });
      if (kind === 'dawn') P.stroke(x, cx + len * 0.1, cy + w * 0.35, cx + len * 0.85, cy + w * 0.35 + r.range(-3, 3), w * 0.35, mix('#FF9A6A', '#FFC878', clamp((cy - 80) / 800)), r.int(1, 1e9), { detail: 0.3, taper1: 0.5 });
    }
  });
}
const STARS = L.starList(2241, 150, { x0: X0, y0: -760, x1: X1, y1: 760 }, { bias: 1.2, bigP: 0.07 });

// ---------- dağlar ----------
function ridge(x, peaks, base, seed) {
  // yumuşak en büyük: tepeler arasındaki vadiler V değil, yuvarlak
  let acc = 0; const K = 26;
  for (const [px, ph, pw] of peaks) { const q = Math.abs(x - px) / pw; acc += Math.exp(ph * Math.max(0, 1 - Math.pow(q, 1.25)) / K); }
  const h = K * Math.log(acc);
  return base - h - (C.noise1(x / 60, seed) - 0.5) * 22 - (C.noise1(x / 17, seed + 3) - 0.5) * 7;
}
const FAR_PEAKS = [[-60, 230, 260], [150, 300, 240], [360, 250, 220], [560, 330, 230], [880, 290, 240], [1080, 240, 230], [1220, 300, 220]];
const MID_PEAKS = [[-40, 140, 260], [260, 170, 280], [520, 110, 220], [820, 150, 260], [1140, 180, 280]];
function mountainCv(kind, layer) {
  const far = layer === 'far';
  const peaks = far ? FAR_PEAKS : MID_PEAKS, base = far ? 1090 : 1215, y0 = far ? 700 : 960, y1 = 1500;
  const dawn = kind === 'dawn';
  const col = far ? (dawn ? ['#46347A', '#3A2C6E', '#2E2362'] : ['#2A2C64', '#23255A', '#1C1E4E'])
    : (dawn ? ['#2A1F56', '#22194A', '#1A133E'] : ['#1C1E4C', '#171844', '#12133A']);
  return L.hcache('s22mt' + layer + kind, X0, y0, X1 - X0, y1 - y0, 1.1, (x) => {
    const top = []; for (let i = 0; i <= 130; i++) { const wx = X0 + (X1 - X0) * i / 130; top.push([wx, ridge(wx, peaks, base, far ? 11 : 23)]); }
    const poly = top.concat([[X1, y1], [X0, y1]]);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 4; x.setLineDash([70, 130, 30, 200]); x.translate(1.5, -1); x.stroke(P.pathOf(top, false)); x.restore();
    x.save(); x.clip(P.pathOf(poly)); x.fillStyle = col[1]; x.fillRect(X0, y0, X1 - X0, y1 - y0); x.restore();
    P.bandFill(x, P.pathOf(poly), { x0: X0, y0: y0, x1: X1, y1, w: X1 - X0, h: y1 - y0 }, col, { seed: far ? 2251 : 2252, stops: [0, 0.35, 1], wMin: 16, wMax: 30, lMin: 60, lMax: 200, angle: 0.03 });
    // yamaç darbeleri: tepeden aşağı inen gölge oluklar
    const r = rng(far ? 2253 : 2254);
    for (const [px, ph, pw] of peaks) {
      for (let k = 0; k < 6; k++) {
        const sx = px + r.range(-0.5, 0.5) * pw * 0.6, sy = ridge(sx, peaks, base, far ? 11 : 23) + 8;
        const ex = sx + r.range(20, 70) * (sx > px ? 1 : -1), ey = sy + r.range(80, 200);
        P.stroke(x, sx, sy, ex, ey * 0.6 + sy * 0.4, r.range(9, 15), rgba(shade(col[2], 0.0), 0.7), r.int(1, 1e9), { detail: 0.5, taper1: 0.3 });
      }
    }
    // şafakta sırt ışığı (güneşe yakın yerde daha güçlü)
    if (dawn) {
      for (let i = 1; i < 128; i += 1) {
        const p0 = top[i], p1 = top[i + 2];
        const near = Math.exp(-Math.pow((p0[0] - SUN.x) / (far ? 330 : 420), 2));
        if (r.next() > 0.25 + 0.75 * near) continue;
        P.stroke(x, p0[0], p0[1] + 3, p1[0], p1[1] + 3, (far ? 6 : 5) * (0.5 + near), rgba(mix('#FF8A5A', '#FFE2A0', near), 0.6 + 0.4 * near), r.int(1, 1e9), { detail: 0, taper1: 0.6 });
      }
    }
  });
}
function nearCv() {
  const y0 = 1180, y1 = 2080;
  return L.hcache('s22near', X0, y0, X1 - X0, y1 - y0, 1.1, (x) => {
    const top = []; for (let i = 0; i <= 80; i++) { const wx = X0 + (X1 - X0) * i / 80; top.push([wx, groundY(wx) + (C.noise1(wx / 40, 31) - 0.5) * 6]); }
    const poly = top.concat([[X1, y1], [X0, y1]]);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 5; x.setLineDash([90, 60, 40, 120]); x.translate(0, -2); x.stroke(P.pathOf(top, false)); x.restore();
    x.save(); x.clip(P.pathOf(poly)); x.fillStyle = '#244656'; x.fillRect(X0, y0, X1 - X0, y1 - y0); x.restore();
    P.bandFill(x, P.pathOf(poly), { x0: X0, y0, x1: X1, y1, w: X1 - X0, h: y1 - y0 }, ['#3E6A6E', '#2C5662', '#22465A', '#1A3650', '#142A44'], { seed: 2261, stops: [0, 0.08, 0.25, 0.55, 1], wMin: 16, wMax: 30, lMin: 70, lMax: 230, angle: 0.02 });
    const r = rng(2262);
    // sırtta ışık darbeleri
    for (let i = 0; i < 26; i++) { const k = r.int(1, 76), p0 = top[k], p1 = top[k + 2]; P.stroke(x, p0[0], p0[1] + 7, p1[0], p1[1] + 7, r.range(7, 11), '#5A8A82', r.int(1, 1e9), { detail: 0.4 }); }
    // taşlar
    for (const [sx, sw] of [[90, 70], [860, 92], [1010, 56], [-40, 60]]) {
      const sy = groundY(sx) + 10;
      const pts = P.smoothPts([[sx - sw * 0.5, sy + 6], [sx - sw * 0.45, sy - sw * 0.3], [sx - sw * 0.1, sy - sw * 0.5], [sx + sw * 0.3, sy - sw * 0.42], [sx + sw * 0.5, sy - sw * 0.1], [sx + sw * 0.52, sy + 6]], true, 6);
      P.toneShape(x, pts, { base: '#5E6A8E', dark: '#363E66', light: '#8A92B6', lightAng: -0.7, seed: sx + 2263, shadowW: 0.2, lightW: 0.12, dabs: 4 });
    }
    // çimen öbekleri ve küçük çiçekler
    for (let i = 0; i < 34; i++) { const gx = r.range(X0, X1); R.grass(x, gx, groundY(gx) + r.range(4, 40), r.range(22, 40), r.int(1, 999), { c1: '#2C5662', c2: '#5E8C7E' }); }
    for (let i = 0; i < 10; i++) { const gx = r.range(X0 + 40, X1 - 40); R.flower(x, gx, groundY(gx) + r.range(20, 120), r.range(8, 12), r.int(1, 99), { color: '#D8D0F0', dark: '#8A7FB8' }); }
  });
}

// ---------- adam ----------
// kibir: göğüs dışarıda, çene yalnız biraz kalkık, burnunun ucundan aşağı (yarı kapalı gözler), küçük kendini beğenmiş
// gülümseme, iki el belde (dirsekler dışarı-geride), geniş duruş. Gözler asla göğe bakmaz.
const POSE0 = M.pose({ torso: d(-6), neck: d(2), head: d(0), eye: 0.42, brow: -0.4, mouth: 0.26 });
function handsOnHips(p, k = 1) {
  // bilekler kalçanın yanında; parmaklar önde kalçayı kavrar; dirsekler geride (uzak dirsek sırtın arkasından görünür)
  let q = Wk.reach(p, [0.025, -0.535], 'N', k, d(95));
  q = Wk.reach(q, [-0.005, -0.545], 'F', k, d(95));
  q.grip = 0.45 * k;
  return q;
}
const PROUD = handsOnHips(POSE0);
const PROUD2 = handsOnHips(M.pose(Object.assign({}, POSE0, { torso: d(-8), neck: d(2), head: d(-1), py: 0.004, eye: 0.34, mouth: 0.32 })));
const HUMBLE = M.pose({ torso: d(8), neck: d(13), head: d(22), armN: d(5), elbowN: d(18), handN: d(6), armF: d(1), elbowF: d(14), py: -0.004, eye: 0.3, brow: 0.32, mouth: -0.05 });
const LOOKUP = M.pose({ torso: d(-3), neck: d(-12), head: d(-34), armN: d(10), elbowN: d(22), handN: d(4), armF: d(6), elbowF: d(18), eye: 1, brow: -0.3, mouth: 0.2 });

// ---------- tefekkür çiçeği ----------
const FL = { x: MAN.x + 0.31 * 660, h: 0.24 * 660 };
FL.y = groundY(FL.x) + 4;
function flowerSway(t) { return 0.035 * Math.sin(t * 1.6) + 0.02 * Math.sin(t * 2.7 + 1) + (t > T.land ? 0.05 * Math.exp(-(t - T.land) * 3) * Math.sin((t - T.land) * 11) : 0); }
// sap boyunca nokta (u: 0 dip .. 1 çiçek)
function stemPt(u, sw) {
  const bend = 0.12 * FL.h * Math.sin(u * Math.PI * 0.9);
  const a = sw * u * 1.4;
  const x = FL.x - bend * 0.6, y = FL.y - FL.h * u;
  return [FL.x + (x - FL.x) * Math.cos(a) - (y - FL.y) * Math.sin(a), FL.y + (x - FL.x) * Math.sin(a) + (y - FL.y) * Math.cos(a)];
}
function drawFlower(ctx, t) {
  const sw = flowerSway(t);
  const line = []; for (let i = 0; i <= 12; i++) line.push(stemPt(i / 12, sw));
  P.curveStroke(ctx, line, (u) => 7 * (1 - u * 0.45), '#4C8A5A', 2281, { bristles: 2 });
  // yapraklar (ince damarlı)
  const lf = (u, len, ang, seed) => { const q = stemPt(u, sw); R.leaf(ctx, q[0], q[1], len, ang + sw, seed, { base: '#4FA060', dark: '#2A6448', light: '#9AD070', vein: '#2A5A3A', lightAng: -1.2 }); };
  lf(0.22, 58, -0.35, 2282); lf(0.4, 50, Math.PI + 0.45, 2283); lf(0.62, 38, -0.6, 2284);
  // tomurcuk
  const bq = stemPt(0.72, sw);
  P.curveStroke(ctx, [bq, [bq[0] + 16, bq[1] - 14], [bq[0] + 26, bq[1] - 30]], 3.5, '#4C8A5A', 2285, { bristles: 1 });
  P.toneShape(ctx, P.ellipsePts(bq[0] + 27, bq[1] - 36, 7, 10, 14), { base: '#E88AB0', dark: '#B0567E', light: '#FFC2D8', rim: false, shadowW: 0.3, dabs: 0, highlights: 1, texture: 0.2, seed: 2286 });
  // çiçek (adama doğru hafif eğik)
  const top = stemPt(1, sw);
  R.flower(ctx, top[0], top[1], 30, 2287, { open: 1, tilt: -0.25 + sw, color: '#FBF2FA', dark: '#C2A6D8', inner: '#F07BB2' });
  return top;
}
// kelebek: sağdan gelir, çiçeğe konar, kanatlarını ağır ağır açıp kapar
function butterflyState(t) {
  const k = seg(t, T.fly, T.land);
  if (k <= 0) return null;
  // çiçeğin yanındaki üst yaprağa konar (çiçeğin üstüne değil)
  const sw = flowerSway(t), q = stemPt(0.62, sw), a = -0.6 + sw;
  const lx = q[0] + Math.cos(a) * 30, ly = q[1] + Math.sin(a) * 30 - 10;
  const e = E.inOutSine(k);
  const sx = lx + 420, sy = ly - 300;
  const x = lerp(sx, lx, e) + Math.sin(k * 9) * 26 * (1 - e), y = lerp(sy, ly, e) + Math.sin(k * 13) * 18 * (1 - e);
  const landed = t >= T.land;
  const ph = landed ? 0.6 + 0.55 * Math.sin((t - T.land) * 3.2) : t * 26;
  return { x, y, ph, s: landed ? 30 : 27, rot: landed ? 0.35 : 0.25 * Math.sin(t * 7) };
}

// ---------- adam ----------
function manState(t) {
  let p = M.lerpPose(PROUD, PROUD2, E.inOutSine(seg(t, T.proud - 0.12, T.proud + 0.25)));
  // "bırak": eller belden iner, omuzlar yumuşar, baş eğilir
  const hk = E.inOutCubic(seg(t, T.let, T.let + 0.55));
  if (hk > 0) p = M.lerpPose(p, HUMBLE, hk);
  // fark eder, çömelir, eğilip bakar
  const nk = E.inOutSine(seg(t, T.notice, T.notice + 0.3));
  const ck = E.inOutCubic(seg(t, T.crouch0, T.crouch1));
  const br = Math.sin(t * 2.2);
  const wide = lerp(0.09, 0.06, Math.max(hk, ck));
  const r = Wk.evalWalker({ D: 0, legs: [{ loc: 0.12, fpA: wide, fpB: 0.6 }, { loc: 0.55, fpA: -wide, fpB: 0.4, opts: { heelRise: 0 } }], age: 0, armAmp: 0,
    lean: (p.torso - d(4)) + d(24) * ck + d(0.7) * br, ext: lerp(0.99, 0.56, ck) });
  let o = Object.assign({}, r.pose);
  for (const k of ['neck', 'head', 'armN', 'elbowN', 'handN', 'armF', 'elbowF', 'handF', 'eye', 'brow', 'mouth', 'grip']) o[k] = p[k];
  o.neck -= d(0.4) * br;
  o.neck = lerp(o.neck, d(20), Math.max(nk * 0.6, ck)); o.head = lerp(o.head, d(30), Math.max(nk * 0.7, ck));
  o.eye = lerp(o.eye, 0.92, nk); o.brow = lerp(o.brow, 0.32, Math.max(nk, ck)); o.mouth = lerp(o.mouth, 0.3, ck);
  // uzak kol dizin üstüne; yakın el usulca yaprağa uzanır
  if (ck > 0.001) {
    const sk = M.skeleton(o, 1), kn = sk.legN.knee[1] < sk.legF.knee[1] ? sk.legN.knee : sk.legF.knee;
    o = Wk.reach(o, [kn[0] - 0.01, kn[1] - 0.045], 'F', ck, d(95));
  }
  const tk = E.inOutSine(seg(t, T.touch, T.touch + 0.45));
  if (tk > 0) {
    const top = stemPt(0.86, flowerSway(t));
    const tgt = [(top[0] - MAN.x) / MAN.h - 0.09, (top[1] - MAN.y) / MAN.h + 0.05];
    o = Wk.reach(o, tgt, 'N', tk * 0.95, d(80));
    o.grip = lerp(o.grip, 0.25, tk);
  }
  if (t > 91.9 && t < 91.97) o.eye = 0.08;
  if (t > 93.42 && t < 93.48) o.eye = 0.1;
  return o;
}

module.exports = {
  init() { skyCv('pre'); mountainCv('pre', 'far'); mountainCv('pre', 'mid'); nearCv(); },
  draw(ctx, t) {
    // kamera: ağır itme; tefekkürde çiçeğe ve yüze doğru yakınlaşma (gök yükselişi yok)
    const push = E.inOutSine(seg(t, 90.4, 92.4)), cz = E.inOutSine(seg(t, 92.3, 93.9));
    const zoom = lerp(lerp(1.08, 1.13, push), 1.5, cz);
    const [bx, by] = R.breathe(t, 3, 22);
    R.camera(ctx, { zoom, cx: lerp(lerp(520, 505, push), 560, cz) + bx, cy: lerp(lerp(985, 990, push), 1050, cz) + by });

    L.putCache(ctx, skyCv('pre'));
    L.drawStars(ctx, STARS, t, 0.8);
    L.putCache(ctx, mountainCv('pre', 'far'));
    L.putCache(ctx, mountainCv('pre', 'mid'));
    L.putCache(ctx, nearCv());

    const p = manState(t);
    const mo = { x: MAN.x, y: MAN.y, h: MAN.h, light: -0.75, rimAlpha: 0.6 };
    const pm = L.prepMan(ctx, p, mo, { x0: MAN.x - 0.45 * MAN.h, y0: MAN.y - 1.12 * MAN.h, x1: MAN.x + 0.62 * MAN.h, y1: MAN.y + 16 }, { slot: 's22man', tint: { c: '#141A4C', a: 0.26, c2: '#FFB070', a2: 0.04 } });
    // temas gölgeleri
    for (const G of [pm.s.legF, pm.s.legN]) { const an = L.W_(pm, G.ankle); ctx.fillStyle = rgba('#0E1A2E', 0.3); ctx.beginPath(); ctx.ellipse(an[0] + 0.04 * MAN.h, MAN.y + 4, 0.085 * MAN.h, 0.013 * MAN.h, 0, 0, TAU); ctx.fill(); }
    ctx.fillStyle = rgba('#0E1A2E', 0.25); ctx.beginPath(); ctx.ellipse(FL.x, FL.y + 2, 26, 5, 0, 0, TAU); ctx.fill();
    // çiçek adamın önünde (yakın taraf), yakın el ondan sonra
    let top = null;
    L.blitMan(ctx, pm, (c) => { top = drawFlower(c, t); });
    const bs = butterflyState(t); void top;
    if (bs) L5.butterfly(ctx, bs.x, bs.y, bs.s, bs.ph, { rot: bs.rot, c1: '#2E86CE', c2: '#7FD4E8', tip: '#1D1B2E' });
  },
  sfx: [
    { t: 91.32, type: 'rustle', gain: 0.16 },
    { t: 92.4, type: 'rustle', gain: 0.2 },
    { t: 92.9, type: 'wind', gain: 0.12 },
  ],
};
