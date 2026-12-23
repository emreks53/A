// G6 ortak yardımcıları (S14, S15, S16). S-135 "Atmosferik Katmanlar": düz, keskin kenarlı iki ton; kontur yok.
// Ağaç: S14–S16 boyunca AYNI tür (meyveli ağaç: yuvarlak taç öbekleri, turuncu-kırmızı meyve).
'use strict';
const C = require('../core');
const K = require('../kit');
const F = require('../figure');
const Z = require('../zemin');
const { Path2D } = require('@napi-rs/canvas');
const { mix, rgba, clamp, lerp, hash, rnd } = C;
const TAU = Math.PI * 2;
const hz = (c, h) => (h && h[1]) ? mix(c, h[0], h[1]) : c;
const ss = k => { k = clamp(k); return k * k * (3 - 2 * k); };
const wob = K.wob;

// ---------- sivrilen dal/gövde parçası (Path2D) ----------
function taper(p, x0, y0, x1, y1, w0, w1, bend = 0) {
  const dx = x1 - x0, dy = y1 - y0, Ln = Math.hypot(dx, dy) || 1, nx = -dy / Ln, ny = dx / Ln;
  const mx = (x0 + x1) / 2 + nx * bend, my = (y0 + y1) / 2 + ny * bend, wm = (w0 + w1) / 2;
  p.moveTo(x0 + nx * w0, y0 + ny * w0);
  p.quadraticCurveTo(mx + nx * wm, my + ny * wm, x1 + nx * w1, y1 + ny * w1);
  p.arc(x1, y1, w1, Math.atan2(ny, nx), Math.atan2(ny, nx) - Math.PI, true);   // uç kapağı dışa (ileri) doğru yuvarlak
  p.quadraticCurveTo(mx - nx * wm, my - ny * wm, x0 - nx * w0, y0 - ny * w0);
  p.closePath();
}
// parçanın ışığa bakan yarısını açık tonla boya (keskin ayrım)
function litHalf(ctx, path, x0, y0, x1, y1, Lx, col, off = 0) {
  const dx = x1 - x0, dy = y1 - y0, Ln = Math.hypot(dx, dy) || 1; let nx = -dy / Ln, ny = dx / Ln;
  if (nx * Lx - ny * 0.3 < 0) { nx = -nx; ny = -ny; }
  ctx.save(); ctx.clip(path); ctx.fillStyle = col; ctx.beginPath();
  const ex = 400;
  ctx.moveTo(x0 - dx / Ln * ex + nx * off, y0 - dy / Ln * ex + ny * off); ctx.lineTo(x1 + dx / Ln * ex + nx * off, y1 + dy / Ln * ex + ny * off);
  ctx.lineTo(x1 + dx / Ln * ex + nx * 300, y1 + dy / Ln * ex + ny * 300); ctx.lineTo(x0 - dx / Ln * ex + nx * 300, y0 - dy / Ln * ex + ny * 300); ctx.closePath(); ctx.fill();
  ctx.restore();
}
// iki tonlu sivri yaprak (orta damar boyunca ayrım)
function leafShape(ctx, x, y, len, w, ang, colA, colB) {
  const ca = Math.cos(ang), sa = Math.sin(ang);
  const P = (u, v) => [x + u * ca - v * sa, y + u * sa + v * ca];
  const a = P(0, 0), b = P(len, 0), c1 = P(len * 0.45, -w), c2 = P(len * 0.45, w);
  ctx.fillStyle = colA; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.quadraticCurveTo(c1[0], c1[1], b[0], b[1]); ctx.closePath(); ctx.fill();
  ctx.fillStyle = colB; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.quadraticCurveTo(c2[0], c2[1], b[0], b[1]); ctx.closePath(); ctx.fill();
}

// Kök dibi: yamaç eğimine yatan temas gölgesi (ışığın ters yanına) ve gövdenin önüne birikmiş iki tonlu kum tümseği.
// Sıra: rootShadow → bitki → rootMound. o: {x,y,w (tümsek yarı genişliği),h,slope (dy/dx),light,col (gölge),lit,sh}
function rootShadow(ctx, o) {
  const L = o.light || 1, w = o.w, n = o.len || w * 2.6; ctx.save(); ctx.translate(o.x, o.y); ctx.transform(1, o.slope || 0, 0, 1, 0, 0); ctx.fillStyle = o.col; ctx.beginPath();
  ctx.moveTo(L * w * 0.5, 0); ctx.quadraticCurveTo(-L * n * 0.3, -w * 0.16, -L * n, w * 0.05); ctx.quadraticCurveTo(-L * n * 0.4, w * 0.3, L * w * 0.5, w * 0.12); ctx.closePath(); ctx.fill(); ctx.restore();
}
function rootMound(ctx, o) {
  const L = o.light || 1, w = o.w, h = o.h, p = new Path2D(); ctx.save(); ctx.translate(o.x, o.y); ctx.transform(1, o.slope || 0, 0, 1, 0, 0);
  p.moveTo(-w, h * 0.34); p.bezierCurveTo(-w * 0.62, h * 0.1, -w * 0.4, -h * 0.86, -w * 0.02, -h * 0.9); p.bezierCurveTo(w * 0.36, -h * 0.84, w * 0.6, h * 0.08, w, h * 0.34); p.bezierCurveTo(w * 0.5, h * 0.62, -w * 0.5, h * 0.62, -w, h * 0.34); p.closePath();
  ctx.fillStyle = o.lit; ctx.fill(p); ctx.save(); ctx.clip(p); ctx.fillStyle = o.sh; ctx.beginPath(); ctx.moveTo(-L * w * 0.02, -h * 2); ctx.lineTo(-L * w * 0.02, -h * 0.9); ctx.bezierCurveTo(-L * w * 0.02, -h * 0.4, -L * w * 0.32, -h * 0.2, -L * w * 0.42, h); ctx.lineTo(-L * w * 2, h); ctx.lineTo(-L * w * 2, -h * 2); ctx.closePath(); ctx.fill(); ctx.restore(); ctx.restore();
}

// =====================================================================================================
// MEYVELİ AĞAÇ
// o: {x, y (taban), s, t, light(±1), grow (0 fidan → 1 boylu ağaç; taç öbekleri kademeli açılır), fruits:[k1,k2,k3] (0..1),
//     seed (biçim çeşitlemesi; aynı tür), sway, haze:[c,k], lod (0 tam, 1 uzak: ayrıntısız), pal}
// Yerel birim: s=1'de boy ~300. Döner: {perch:[x,y] (sağdaki çıkık dal ucu, dünya), top, R, crown:[cx,cy]}
// =====================================================================================================
const TREE_PAL = {
  trunk: '#5E4031', trunkLit: '#8C6347',
  back: '#22684A', leaf: '#2F8A52', leafLit: '#63B067', leafHi: '#8CCB78',
  fruit: '#E06A2C', fruitLit: '#F59A45', fruitSh: '#A9442A', stem: '#4E3A2A',
};
// taç öbekleri (taç merkezine göre, R biriminde): [x, y, r, açılış sırası]
const LOBES = [
  [0.02, -0.62, 0.42, 0], [-0.46, -0.4, 0.42, 1], [0.5, -0.38, 0.41, 1],
  [-0.8, -0.02, 0.36, 2], [0.82, 0.0, 0.35, 2], [-0.02, -0.16, 0.48, 1],
  [-0.46, 0.18, 0.4, 3], [0.48, 0.2, 0.38, 3], [0.02, 0.29, 0.31, 4],
];
const OPEN = [3.8, 2.8, 3.2, 1.6, 2.0, 2.4, 0.4, 0.8, 0];   // büyürken açılış sırası (LOBES ile aynı dizin): öndekiler üç dal ucunda ilk açılır, arkadakiler onların ardından yükselir
// meyve yerleri (taç merkezine göre, R biriminde) ve adım grubu
const FRUITS = [
  [-0.62, 0.1, 0], [0.18, 0.12, 0], [0.66, 0.34, 0], [-0.18, -0.5, 0],
  [-0.3, 0.42, 1], [0.44, -0.18, 1], [0.9, 0.12, 1], [-0.86, 0.2, 1],
  [0.12, 0.5, 2], [-0.5, -0.22, 2], [0.36, 0.48, 2], [0.24, -0.64, 2],
];
function fruitTree(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, seed = o.seed || 1, sw = o.sway == null ? 1 : o.sway, h = o.haze, lod = o.lod || 0;
  const P = Object.assign({}, TREE_PAL, o.pal || {});
  const c = k => hz(P[k], h);
  const g = clamp(o.grow == null ? 1 : o.grow);
  const gT = lod ? ss(clamp(g / 0.62)) : lerp(g, ss(g), 0.6);                       // gövde boylanması
  const r = rnd(seed * 7717 + 3);
  const jit = () => (r() - 0.5);
  // ölçüler
  const H = lerp(78, 300, gT);                          // taç merkezi yüksekliği ~
  const fork = 52 * Math.pow(152 / 52, gT);                       // çatal yüksekliği
  const R = 142 * (o.wide || 1);
  const wv = wob(t, 3.7, seed * 1.7) * sw;              // gövde salınımı
  const cx = wv * 2.2 * gT, cy = -76 * Math.pow(262 / 76, gT);
  const out = { perch: null, top: null, R: R * s, crown: null };
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // ---------- gövde + ana dallar (her parça ayrı doldurulur: sarım yönü delik açmasın) ----------
  const trunkW0 = 2.6 * Math.pow(15.5 / 2.6, gT), trunkW1 = 1.8 * Math.pow(9.2 / 1.8, gT);
  const parts = [];                                     // [path, x0,y0,x1,y1]
  const seg = (x0, y0, x1, y1, w0, w1, bend) => { const p = new Path2D(); taper(p, x0, y0, x1, y1, w0, w1, bend); parts.push([p, x0, y0, x1, y1]); };
  const fx = cx * 0.35 + (lod ? 0 : 2 * Math.sin(seed)), fy = -fork;
  if (gT > 0.2) { // kök genişlemesi
    const p = new Path2D(); const rw = trunkW0 * (1 + 0.6 * gT);
    p.moveTo(-rw, 1); p.quadraticCurveTo(-trunkW0 * 0.95, -4, -trunkW0 * 0.9, -24 * gT); p.lineTo(trunkW0 * 0.9, -24 * gT); p.quadraticCurveTo(trunkW0 * 0.95, -4, rw, 1); p.closePath();
    parts.push([p, 0, 2, fx * 0.2, -24 * gT]);
  }
  seg(0, 2, fx, fy + 10, trunkW0, trunkW1, 3 * Math.sin(seed * 2.3));
  const limbK = g >= 1 ? 1 : C.ss((g - 0.02) / 0.84);
  const limbEnds = [];
  if (limbK > 0) {
    // ana dallar gövdenin içinden (çatalın altından) başlar: çatal keskin bir "V" olur, yuvarlak uç görünmez
    const limbs = [[-0.6, -0.46, 0.86, -5, -0.45], [0.04, -0.8, 0.8, 2, 0], [0.62, -0.44, 0.84, 5, 0.45]];
    const spL = lerp(0.4, 1, ss(clamp((g - 0.2) / 0.6)));
    for (const [lx, ly, wk, bd, sx] of limbs) {
      const ex = fx + (cx + lx * R * 0.92 * spL - fx) * limbK, ey = fy + (cy + ly * R * 0.55 * spL - fy) * limbK;
      seg(fx + sx * trunkW1, fy + 16, ex, ey, trunkW1 * wk, trunkW1 * wk * 0.4, bd);
      limbEnds.push([fx + sx * trunkW1, fy + 16, ex, ey]);
    }
  }
  // yana çıkık dal (kuşların konacağı): tacın altından dışarı, ışığın ters yanına uzanır
  const twK = clamp((g - 0.5) / 0.4);
  let perch = null;
  if (twK > 0 && !lod && o.perch !== false) {
    const sd = o.perchSide || -L;
    const lb = limbEnds[sd > 0 ? 2 : 0] || [fx, fy, fx, fy];
    const bx = lerp(lb[0], lb[2], 0.55), by = lerp(lb[1], lb[3], 0.55);   // yan dalın ortasından çıkar
    const ex = bx + sd * R * 1.14 * twK, ey = by - 10 * twK;
    seg(bx, by, ex, ey, trunkW1 * 0.36, 1.6, -9);
    perch = [ex - sd * 12, ey + 3.2]; out.perch2 = [ex - sd * 40, ey + 4.4];
    out.perchTip = [ex, ey];
  }
  if (limbK > 0) { const p = new Path2D(); p.ellipse(fx, fy + 12, trunkW1 * 1.0, trunkW1 * 1.5, 0, 0, TAU); parts.splice(1, 0, [p, fx, fy + 30, fx, fy]); }
  for (const [p] of parts) { ctx.fillStyle = c('trunk'); ctx.fill(p); }
  if (!lod) for (const [p, x0, y0, x1, y1] of parts) litHalf(ctx, p, x0, y0, x1, y1, L, c('trunkLit'), 0.6);
  else if (parts[1]) { const [, x0, y0, x1, y1] = parts[parts.length > 2 ? 1 : 0]; ctx.strokeStyle = c('trunkLit'); ctx.lineWidth = trunkW0 * 0.7; ctx.beginPath(); ctx.moveTo(x0 + L * trunkW0 * 0.45, y0); ctx.lineTo(fx + L * trunkW1 * 0.4, fy + 12); ctx.stroke(); }
  // çıkık dalın ucunda küçük yaprak öbeği
  if (out.perchTip) {
    const [tx, ty] = out.perchTip, sd = o.perchSide || -L, k = twK;
    for (const [a, l] of [[-1.9, 16], [-0.9, 15], [-1.4, 18], [-0.3, 13]]) {
      const aa = (sd > 0 ? a : -Math.PI - a) + wob(t, 2.4, a * 7) * 0.12 * sw;
      const lit = Math.cos(aa) * L > 0 || Math.sin(aa) < -0.7;
      leafShape(ctx, tx, ty, l * k, 5 * k, aa, lit ? c('leafLit') : c('leaf'), lit ? c('leaf') : c('back'));
    }
  }
  // ---------- fidan yaprakları (küçükken) ----------
  const sap = 1 - ss((g - 0.22) / 0.3);
  if (sap > 0.001) {
    const stemTop = [fx, fy];
    const pairs = [[0.55, 0.95, 15], [0.78, 0.75, 13], [1.0, 0.35, 11]];
    for (const [v, spread, len] of pairs) {
      const px = stemTop[0] * v, py = stemTop[1] * v - (v === 1 ? 2 : 0);
      for (const sg of [-1, 1]) {
        if (v === 1 && sg === 1) continue;
        const a = -Math.PI / 2 + sg * spread + wob(t, 2.3, v * 9 + sg) * 0.1 * sw;
        const ll = len * sap * (1 + 0.4 * (1 - g));
        leafShape(ctx, px, py, ll * 1.25, ll * 0.42, a, sg * L > 0 ? c('leafLit') : c('leaf'), sg * L > 0 ? c('leaf') : c('back'));
      }
    }
    // tepe tomurcuğu
    leafShape(ctx, stemTop[0], stemTop[1] - 1, 12 * sap, 4.4 * sap, -Math.PI / 2 + 0.2 * L + wob(t, 2.0, 3) * 0.08, c('leafLit'), c('leaf'));
  }
  // ---------- taç ----------
  const ox = wob(t, 3.3, seed + 1) * 3.2 * sw + wv * 2.5, oy = wob(t, 2.8, seed + 4) * 1.4 * sw;
  const cyG = lerp(fy - 8, cy, limbK);                  // büyürken taç, uzayan dal uçlarıyla birlikte yükselir (havada kopuk öbek olmaz)
  const lobes = LOBES.map(([lx, ly, lr, ord], i) => {
    // öbekler sırayla açılır (önce üç dal ucundaki ön öbekler → yanlar → tepe); her biri kendi dal ucunda yaprak tutamı olarak başlar, büyürken yerine açılır
    const k0 = (lod ? 0.13 : 0.1) + (lod ? ord * 0.085 : OPEN[i] * 0.1), k = clamp((g - k0) / (lod ? 0.32 : 0.46));
    const e = k <= 0 ? 0 : lod ? C.easeBack(k) : ss(k) * (1 + 0.1 * Math.sin(Math.PI * clamp((k - 0.45) / 0.55)));
    const jx = lod ? 0 : jit() * 0.08, jy = lod ? 0 : jit() * 0.06, jr = lod ? 1 : 1 + jit() * 0.1;
    const lw = wob(t, 2.9 + i * 0.23, seed * 3 + i) * sw;
    const sp = lerp(0.4, 1, ss(clamp((g - 0.2) / 0.6)));   // taç açılırken öbekler merkezden dışa yayılır (dallara bağlı kalır)
    let X = cx + ox * (0.6 + 0.1 * i % 3) + (lx + jx) * R * sp + lw * 1.6, Y = cyG + oy + (ly + jy) * R * 0.86 * sp * lerp(0.35, 1, limbK) + lw * 0.8;
    if (!lod && k < 1) { const tip = limbEnds[lx < -0.3 ? 0 : lx > 0.3 ? 2 : 1] || [0, 0, fx, fy - 6], q = ss(k * 1.25); X = lerp(tip[2], X, q); Y = lerp(tip[3], Y, q); }
    return { x: X, y: Y, r: lr * R * jr * e * lerp(0.75, 1, sp), k, i, ord };
  });
  out.crown = [o.x + cx * s, o.y + cy * s];
  const vis = lobes.filter(l => l.r > 0.5);
  if (vis.length) {
    // arka kütle (koyu): bütün öbeklerin biraz şişkin ve aşağı kaymış birleşimi
    const backP = new Path2D();
    for (const l of vis) { backP.moveTo(l.x - L * l.r * 0.06 + l.r * 1.08, l.y + l.r * 0.12); backP.ellipse(l.x - L * l.r * 0.06, l.y + l.r * 0.12, l.r * 1.08, l.r * 1.0, 0, 0, TAU); }
    ctx.fillStyle = c('back'); ctx.fill(backP);
    // açılmakta olan öbeğin çevresinde ışınsal yapraklar (tomurcuk tutamı): öbek dolgunlaştıkça içinde kalır
    if (!lod && g < 1) for (const l of vis) { if (l.k >= 1) continue; const q = ss(l.k / 0.22) * (1 - ss((l.k - 0.5) / 0.5)), ln = lerp(17, 25, l.k) * q; if (ln < 1.5) continue;
      for (let j = 0; j < 9; j++) { const a = -Math.PI / 2 + (j / 9) * TAU + 0.35 * (hash(l.i * 3.1 + j) - 0.5) + l.i, lit = Math.cos(a) * L > -0.15 && Math.sin(a) < 0.35; leafShape(ctx, l.x + Math.cos(a) * l.r * 0.72, l.y + Math.sin(a) * l.r * 0.66, ln * (0.85 + 0.3 * hash(j + l.i * 2.7)), 6.2 * q, a, lit ? c('leafLit') : c('leaf'), lit ? c('leaf') : c('back')); } }
    // öbekler: arka→ön; her biri iki ton (ışığa bakan üst yarı açık, keskin ayrım)
    const order = vis.slice().sort((a, b) => a.ord - b.ord || a.i - b.i);
    for (const l of order) {
      const p = new Path2D(); p.ellipse(l.x, l.y, l.r * 1.06, l.r * 0.96, 0, 0, TAU);
      if (!lod && l.ord > 0) { ctx.save(); ctx.clip(backP); ctx.fillStyle = rgba(c('back'), 0.6); ctx.beginPath(); ctx.ellipse(l.x - L * l.r * 0.12, l.y + l.r * 0.13, l.r * 1.06, l.r * 0.96, 0, 0, TAU); ctx.fill(); ctx.restore(); }
      ctx.fillStyle = c('leaf'); ctx.fill(p);
      if (lod) {   // uzak ağaç: kırpmasız hızlı yol — ışıklı kapak öbeğin içinde kalan küçük elips
        ctx.fillStyle = c('leafLit'); ctx.beginPath(); ctx.ellipse(l.x + L * l.r * 0.22, l.y - l.r * 0.24, l.r * 0.8, l.r * 0.7, 0, 0, TAU); ctx.fill();
        continue;
      }
      ctx.save(); ctx.clip(p);
      ctx.fillStyle = c('leafLit'); ctx.beginPath(); ctx.ellipse(l.x + L * l.r * 0.3, l.y - l.r * 0.34, l.r * 1.02, l.r * 0.92, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = c('leafHi'); ctx.beginPath(); ctx.ellipse(l.x + L * l.r * 0.56, l.y - l.r * 0.66, l.r * 0.62, l.r * 0.5, -0.3 * L, 0, TAU); ctx.globalAlpha = 0.55; ctx.fill(); ctx.globalAlpha = 1;
      ctx.restore();
    }
    // taç kenarında yaprak uçları (silueti kırar; salınır)
    if (!lod) {
      const rr = rnd(seed * 311 + 9);
      for (const l of order) {
        if (l.k < 0.6) { continue; }
        const nL = 3, kE = ss((l.k - 0.6) / 0.4);
        for (let j = 0; j < nL; j++) {
          const a = -Math.PI / 2 + (rr() - 0.5) * 2.6 + (l.x - cx) / R * 0.6;
          const px = l.x + Math.cos(a) * l.r * 0.98, py = l.y + Math.sin(a) * l.r * 0.9;
          const up = Math.sin(a) < -0.2; const skip = !up && rr() < 0.6;
          if (skip || order.some(m => m !== l && Math.hypot((px - m.x) / (m.r * 1.06), (py - m.y) / (m.r * 0.96)) < 0.97)) continue;
          const la = a + (rr() - 0.5) * 0.7 + wob(t, 2.2 + j * 0.4, l.i * 5 + j) * 0.18 * sw;
          const lit = Math.cos(a) * L > -0.1 && Math.sin(a) < 0.3;
          leafShape(ctx, px - Math.cos(la) * 4, py - Math.sin(la) * 4, 17 * kE, 5.4 * Math.sqrt(kE), la, lit ? c('leafLit') : c('leaf'), lit ? c('leaf') : c('back'));
        }
      }
    }
    // meyveler
    const fr = o.fruits;
    if (fr) {
      const ks = Array.isArray(fr) ? fr : [clamp(fr * 3), clamp(fr * 3 - 1), clamp(fr * 3 - 2)];
      const crownK = clamp((g - 0.7) / 0.3);
      for (const [i, [fxr, fyr, grp]] of FRUITS.entries()) {
        const k = ks[grp] * crownK; if (k <= 0) continue;
        if (lod && i % 2) continue;
        const e = C.easeBack(clamp(k)), rad = (lod ? 9.5 : 8.4) * e;
        const fxx = cx + ox + fxr * R + (lod ? 0 : jit() * 0) + wob(t, 2.6, i) * 1.2 * sw, fyy = cy + oy + fyr * R * 0.86 + wob(t, 3.1, i + 2) * 0.8 * sw;
        ctx.fillStyle = c('fruitSh'); ctx.beginPath(); ctx.arc(fxx, fyy, rad, 0, TAU); ctx.fill();
        ctx.save(); ctx.beginPath(); ctx.arc(fxx, fyy, rad, 0, TAU); ctx.clip();
        ctx.fillStyle = c('fruit'); ctx.beginPath(); ctx.arc(fxx + L * rad * 0.34, fyy - rad * 0.36, rad * 1.0, 0, TAU); ctx.fill();
        if (!lod) { ctx.fillStyle = c('fruitLit'); ctx.beginPath(); ctx.arc(fxx + L * rad * 0.55, fyy - rad * 0.55, rad * 0.5, 0, TAU); ctx.fill(); }
        ctx.restore();
        if (!lod && rad > 3) { ctx.fillStyle = c('stem'); ctx.fillRect(fxx - 0.8, fyy - rad - 3.2, 1.6, 3.6); leafShape(ctx, fxx + 0.6, fyy - rad - 2.2, 7 * e, 2.4, -0.5 * L - Math.PI / 2 + 0.9 * L, c('leafLit'), c('leaf')); }
      }
    }
  }
  if (perch) { out.perch = [o.x + perch[0] * s, o.y + perch[1] * s]; out.perch2 = [o.x + out.perch2[0] * s, o.y + out.perch2[1] * s]; }
  out.top = [o.x + cx * s, o.y + (cy - R * 0.9) * s];
  ctx.restore();
  return out;
}
// ağacın yere düşen gölgesi (ışığın ters yanına uzanan yassı elips)
function treeShadow(ctx, o) {
  const s = o.s || 1, k = clamp(o.k == null ? 1 : o.k), L = o.light || 1;
  if (k <= 0.001) return;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  ctx.fillStyle = rgba(o.col || '#8A5A44', (o.a == null ? 0.45 : o.a) * k);
  const w = 150 * (o.w || 1) * lerp(0.25, 1, k), hh = 15 * (o.h || 1) * lerp(0.4, 1, k);
  ctx.beginPath(); ctx.ellipse(-L * w * 0.32, 1, w, hh, 0, 0, TAU); ctx.fill();
  ctx.restore();
}

// =====================================================================================================
// KISA KURU ÇALI (kurur, büzülür, yaprakları tek tek kopup savrulur)
// Biçim: tabandan kubbe gibi açılan ince, çatallı dallar; dallar boyunca ve uçlarında küçük, sivri, iki tonlu yapraklar
// (yuvarlak öbek yok: öbekler kuruyunca mantar gibi okunuyordu). Kurudukça yapraklar zeytin-yeşilden kahveye döner,
// dallar içe kapanıp uçları sarkar, yapraklar kendi eşiklerinde kopar.
// =====================================================================================================
const BUSH_PAL = { twig: '#6A4B36', twigLit: '#9A7050', leaf: '#7F8A4A', leafLit: '#B5B46A', leafDk: '#5C6538', dryLeaf: '#9C7044', dryLit: '#D2A564', dryDk: '#6E4B30' };
function bushGeom(seed) {
  const r = rnd(seed * 4421 + 17), br = [];
  const n = 9;
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1);
    const a = lerp(-1.18, 1.18, u) + (r() - 0.5) * 0.14;
    // kubbe silueti: orta dallar uzun ve dik, yan dallar kısa ve yatık
    const len = 56 * (0.86 + 0.22 * r()) * (1 - 0.34 * Math.pow(Math.abs(u - 0.5) * 2, 1.6));
    const forks = [];
    const nf = 2 + (r() < 0.5 ? 1 : 0);
    for (let j = 0; j < nf; j++) {
      const v = 0.34 + 0.18 * j + r() * 0.08;
      const side = (j % 2 ? 1 : -1) * (i < n / 2 ? -1 : 1) * (r() < 0.2 ? -1 : 1);
      const fl = len * (0.32 + r() * 0.16) * (1 - 0.3 * v);
      const sub = r() < 0.55 ? { v: 0.5 + r() * 0.2, da: -side * (0.35 + r() * 0.2), len: fl * (0.45 + r() * 0.15) } : null;
      forks.push({ v, da: side * (0.42 + r() * 0.3), len: fl, sub });
    }
    br.push({ a, len, forks, ph: r() * TAU, w: 2.3 + r() * 0.6, bend: (r() - 0.5) * 3 - Math.sign(a) * (4 + 4 * Math.abs(a)) });
  }
  // yapraklar: her dal parçasının dış yarısı boyunca karşılıklı, uçta 3'lü
  return br;
}
const _bushG = {};
// o: {x,y,s,t,light,dry(0..1),shrink(0..1),loss(0..1: yaprakların kopma oranı; her yaprak kendi eşiğinde),seed,haze,gust(0..1)}
// Döner: yaprak listesi [{id,x,y,ang,len,w,thr,k}] (dünya) — savrulan yapraklar için (k: 1 yerinde, 0 koptu)
function dryBush(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, seed = o.seed || 1, h = o.haze;
  const dry = clamp(o.dry || 0), shrink = clamp(o.shrink || 0), loss = clamp(o.loss || 0);
  const P = Object.assign({}, BUSH_PAL, o.pal || {});
  const G = _bushG[seed] || (_bushG[seed] = bushGeom(seed));
  const twig = hz(mix(P.twig, '#7C6450', dry * 0.5), h), twigLit = hz(mix(P.twigLit, '#B49C80', dry * 0.55), h);
  const gust = o.gust || 0;
  const out = [];
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  const parts = [], leaves = [];
  let lid = 0;
  // eğri dal noktası (taper ile aynı ikinci derece eğri): v 0..1
  const qpt = (x0, y0, x1, y1, bend, v) => {
    const dx = x1 - x0, dy = y1 - y0, Ln = Math.hypot(dx, dy) || 1, mx = (x0 + x1) / 2 - dy / Ln * bend, my = (y0 + y1) / 2 + dx / Ln * bend, q = 1 - v;
    return [q * q * x0 + 2 * q * v * mx + v * v * x1, q * q * y0 + 2 * q * v * my + v * v * y1, Math.atan2(2 * q * (my - y0) + 2 * v * (y1 - my), 2 * q * (mx - x0) + 2 * v * (x1 - mx))];
  };
  const addLeaves = (x0, y0, x1, y1, bend, from, n, tipN, scale) => {
    for (let k = 0; k < n; k++) {
      const v = from + (1 - from) * (k + 0.5) / n;
      const side = k % 2 ? 1 : -1;
      const [lx, ly, la] = qpt(x0, y0, x1, y1, bend, v);
      leaves.push({ x: lx, y: ly, ang: la + side * (0.75 + 0.2 * hash(seed + lid * 1.7)), len: (8.5 + 2.5 * hash(lid * 3.3 + seed)) * scale, id: lid++ });
    }
    const ang = qpt(x0, y0, x1, y1, bend, 1)[2];
    for (let k = 0; k < tipN; k++) leaves.push({ x: x1, y: y1, ang: ang + (k - (tipN - 1) / 2) * 0.55, len: (9.5 + 2 * hash(lid * 2.9 + seed)) * scale, id: lid++ });
  };
  for (const [i, b] of G.entries()) {
    // büzülme: dallar içe kapanır, kısalır, uçları sarkar; rüzgârda (gust) rüzgâr yönüne yatar
    const sway = wob(t, 2.7, b.ph) * 0.03 * (1 - 0.6 * dry);
    const a = b.a * lerp(1, 0.78, shrink) + sway + gust * 0.1 * (o.wind || 1);
    const len = b.len * lerp(1, 0.84, shrink);
    const droop = shrink * 10 * Math.abs(Math.sin(b.a));
    const ex = Math.sin(a) * len, ey = -Math.cos(a) * len + droop;
    const bx0 = Math.sin(a) * 2.5, bend = b.bend * lerp(1, 1.5, shrink);   // dallar tek noktadan değil, dar bir kök tacından çıkar
    const p = new Path2D(); taper(p, bx0, 1, ex, ey, b.w * 0.66, 0.7, bend); parts.push([p, bx0, 1, ex, ey]);
    addLeaves(bx0, 1, ex, ey, bend, 0.45, 4, 3, 1);
    for (const f of b.forks) {
      const [sx, sy] = qpt(bx0, 1, ex, ey, bend, f.v);
      const aa = a + f.da * lerp(1, 0.6, shrink); const fl = f.len * lerp(1, 0.8, shrink);
      const qx = sx + Math.sin(aa) * fl, qy = sy - Math.cos(aa) * fl + droop * 0.6;
      const fb = -Math.sign(f.da) * 1.5;
      const q = new Path2D(); taper(q, sx, sy, qx, qy, 1.35, 0.55, fb); parts.push([q, sx, sy, qx, qy]);
      addLeaves(sx, sy, qx, qy, fb, 0.3, 2, 2, 0.9);
      if (f.sub) {
        const [ux, uy] = qpt(sx, sy, qx, qy, fb, f.sub.v), ab = aa + f.sub.da, sl = f.sub.len * lerp(1, 0.8, shrink);
        const wx = ux + Math.sin(ab) * sl, wy = uy - Math.cos(ab) * sl + droop * 0.4;
        const w = new Path2D(); taper(w, ux, uy, wx, wy, 0.8, 0.4, 0); parts.push([w, ux, uy, wx, wy, true]);
        addLeaves(ux, uy, wx, wy, 0, 0.5, 0, 2, 0.8);
      }
    }
  }
  for (const [p] of parts) { ctx.fillStyle = twig; ctx.fill(p); }
  for (const [p, x0, y0, x1, y1, thin] of parts) if (!thin) litHalf(ctx, p, x0, y0, x1, y1, L, twigLit, 0.2);   // en ince uçlarda ışık yarısı görünmez
  // yapraklar: her biri kendi kopma eşiğinde; kurudukça renk değişimi yaprağa göre hafif kademeli
  for (const lf of leaves) {
    const thr = hash(seed * 7.3 + lf.id * 1.37) * 0.92 + 0.04;
    const k = loss >= thr ? 0 : 1;
    const ld = clamp(dry * (0.85 + 0.3 * hash(lf.id * 5.1 + seed)));
    const cA = hz(mix(P.leafLit, P.dryLit, ld), h), cB = hz(mix(P.leaf, P.dryLeaf, ld), h), cD = hz(mix(P.leafDk, P.dryDk, ld), h);
    const wl = (2.9 - 0.9 * ld) * (lf.len / 10);
    const ang = lf.ang + wob(t, 2.3, lf.id * 0.9) * 0.08 * (1 - 0.7 * dry) + ld * 0.35 * Math.sign(Math.cos(lf.ang));   // kuruyan yaprak aşağı kıvrılır
    out.push({ id: lf.id, x: o.x + lf.x * s, y: o.y + lf.y * s, ang, len: lf.len * s, w: wl * s, thr, k, cA, cB });
    if (!k) continue;
    const lit = Math.cos(ang) * L > -0.2 && Math.sin(ang) < 0.5;
    leafShape(ctx, lf.x, lf.y, lf.len, wl, ang, lit ? cA : cB, lit ? cB : cD);
  }
  ctx.restore();
  return out;
}
// savrulan kuru yapraklar: her yaprak koptuğu anda rüzgârla (wind ±1) dönerek uçar, sonra yumuşakça kaybolur.
// o: {t (mutlak saniye), leaves (dryBush dönüşü), lossAt(thr) → kopma anı, wind, speed, life, maxY, s}
function flyingLeaves(ctx, o) {
  const t = o.t, wind = o.wind || 1, s = o.s || 1, life = o.life || 1.0;
  for (const lf of o.leaves) {
    const td = o.lossAt(lf.thr);
    const age = t - td; if (age <= 0 || age > life + 0.4) continue;
    const r1 = hash(lf.id * 2.1 + 5), r2 = hash(lf.id * 4.7 + 9), r3 = hash(lf.id * 1.3 + 2);
    const v = (o.speed || 170) * (0.5 + 0.8 * r1);
    const x = lf.x + wind * (v * age + 0.5 * 90 * age * age);
    const y = lf.y - (16 + 34 * r2) * s * (1 - Math.exp(-age * 2.2)) + 10 * s * age * age + 4 * s * Math.sin(age * 6 + r1 * 6);
    let a = Math.min(1, age * 8) * clamp(1 - (age - life) / 0.4);
    if (o.maxY != null) a *= clamp((o.maxY - y) / 24);
    if (a <= 0.01) continue;
    const ang = lf.ang + wind * age * (5 + 6 * r2);
    const flip = 0.25 + 0.75 * Math.abs(Math.cos(age * (6 + 5 * r1) + r3 * 3));
    ctx.globalAlpha = a;
    leafShape(ctx, x, y, lf.len, lf.w * flip, ang, lf.cA, lf.cB);
    ctx.globalAlpha = 1;
  }
}

// =====================================================================================================
// DEVE (uzak; tek hörgüçlü). Sağa bakar (dir ±1). y: ayak tabanı.
// o: {x,y,s,dir,light,dist (alınan yol, dünya px: adım kaymaz),haze,pal, load:true, t}  yerel boy: hörgüç tepesi ~ -228, baş ~ -226
// Biçim: ağır gövde, ayrı hörgüç, aşağı sarkıp yükselen "S" boyun, dudaklı uzun baş; ön bacakta diz, arka bacakta diz + ayak bileği (hock).
// =====================================================================================================
const CAMEL_PAL = { body: '#C08B60', bodyLit: '#DEB384', dk: '#96664A', far: '#A5734F', rug: '#A8453A', rugLit: '#C9634B', rugBand: '#EBCB92', pack: '#83603F', packLit: '#AE8458', rope: '#5E4434' };
function camel(ctx, o) {
  const s = o.s || 1, d = o.dir || 1, L = (o.light || 1) * d, h = o.haze, t = o.t || 0;
  const P = Object.assign({}, CAMEL_PAL, o.pal || {}), c = k => hz(P[k], h);
  const A = 19, BETA = 0.62, CYC = 2 * A / BETA, u0 = o.dist != null ? (o.dist / s) / CYC : 0;
  const bob = Math.cos(u0 * TAU * 2) * 1.3, nod = Math.sin(u0 * TAU * 2 + 0.6) * 1.6;
  const gait = u => { u = ((u % 1) + 1) % 1; if (u < BETA) return [A - 2 * A * (u / BETA), 0]; const k = (u - BETA) / (1 - BETA), e = k * k * (3 - 2 * k); return [-A + 2 * A * e, Math.sin(Math.PI * k) * 10]; };
  const fill = (p, col) => { ctx.fillStyle = col; ctx.fill(p); };
  const T = (x0, y0, x1, y1, w0, w1, b = 0) => { const p = new Path2D(); taper(p, x0, y0, x1, y1, w0, w1, b); return p; };
  const El = (x, y, a, b, r = 0) => { const p = new Path2D(); p.ellipse(x, y, a, b, r, 0, TAU); return p; };
  const foot = (x, y) => { const p = new Path2D(); p.moveTo(x - 5.5, y); p.bezierCurveTo(x - 6.5, y - 6, x - 2, y - 9, x + 2, y - 8.5); p.bezierCurveTo(x + 8, y - 7, x + 11, y - 3, x + 11, y); p.closePath(); return p; };
  const leg = (u, near, front) => {
    const [off, lift] = gait(u), col = near ? c('body') : c('far'), lit = near ? c('bodyLit') : c('far'), ps = [];
    if (front) {
      const sx = 46, sy = -122 + bob, fx = 48 + off, fy = -lift, kx = 48 + off * 0.42 + 3 + lift * 1.1, ky = -60 - lift * 0.8;
      ps.push(T(sx, sy, kx, ky, 13, 6.0, 1.5), El(sx, sy, 13, 12), El(kx + 0.6, ky, 6.6, 7.4), T(kx, ky, fx, fy - 9, 5.0, 3.5), El(fx, fy - 9, 4.2, 4.6), foot(fx, fy));
      ps.line = [kx, ky, fx, fy];
    } else {
      const sx = -52, sy = -126 + bob, fx = -56 + off, fy = -lift, gx = -40 + off * 0.34 + lift * 0.5, gy = -90, kx = -64 + off * 0.62 - lift * 0.1, ky = -50 - lift * 0.9;
      ps.push(T(sx, sy, gx, gy, 24, 13.5, 3), T(gx, gy + 2, kx, ky, 12.5, 5.4, -3), El(kx - 0.6, ky, 5.8, 6.8, 0.3), T(kx, ky, fx, fy - 9, 4.8, 3.5, 1), El(fx, fy - 9, 4.2, 4.6), foot(fx, fy));
    }
    for (const p of ps) fill(p, col);
    if (near) { // ışığa bakan kenar: alt bacakta ince açık yarı
      for (const p of ps.slice(front ? 2 : 1)) { ctx.save(); ctx.clip(p); ctx.translate(L * 5.2, -0.8); ctx.globalAlpha = 0.85; fill(p, lit); ctx.restore(); }
    }
  };
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * d, s);
  leg(u0 + 0.5, false, true); leg(u0 + 0.5, false, false);
  // kuyruk (püsküllü)
  const tw = K.wob(t, 2.1, 1) * 3;
  ctx.strokeStyle = c('dk'); ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-76, -146 + bob); ctx.quadraticCurveTo(-88 + tw * 0.4, -128, -85 + tw, -104); ctx.stroke();
  fill(El(-85 + tw, -98, 3.4, 8, 0.1), c('dk'));
  ctx.save(); ctx.translate(0, bob);
  const b = new Path2D(), n = nod;
  b.moveTo(-79, -140);
  b.bezierCurveTo(-83, -160, -72, -171, -54, -175);          // sağrı
  b.bezierCurveTo(-40, -178, -32, -194, -18, -213);          // hörgücün arkası
  b.bezierCurveTo(-8, -229, 10, -230, 18, -213);             // hörgüç tepesi
  b.bezierCurveTo(25, -197, 34, -181, 52, -176);             // hörgücün önü
  b.bezierCurveTo(66, -172, 74, -160, 86, -153);             // omuz → boyun
  b.bezierCurveTo(98, -147, 104, -158, 108, -174 + n);       // boyun üstü sarkar, yükselir
  b.bezierCurveTo(112, -196 + n, 113, -210 + n, 121, -219 + n);
  b.bezierCurveTo(128, -228 + n, 141, -227 + n, 149, -221 + n);  // tepe
  b.bezierCurveTo(159, -215 + n, 170, -213 + n, 175, -206 + n);  // burun sırtı
  b.bezierCurveTo(178, -200 + n, 175, -196 + n, 170, -196 + n);  // üst dudak
  b.bezierCurveTo(171, -191 + n, 164, -189 + n, 158, -191 + n);  // alt dudak
  b.bezierCurveTo(149, -193 + n, 143, -193 + n, 138, -190 + n);  // çene
  b.bezierCurveTo(131, -180 + n, 130, -160, 122, -140);      // boğaz
  b.bezierCurveTo(113, -119, 96, -108, 78, -108);            // boyun altı
  b.bezierCurveTo(68, -101, 58, -96, 44, -96);               // göğüs
  b.bezierCurveTo(14, -92, -14, -98, -38, -104);             // karın (arkaya doğru çekilir)
  b.bezierCurveTo(-62, -108, -76, -120, -79, -140); b.closePath();
  fill(b, c('body'));
  ctx.save(); ctx.clip(b);
  // ışık üstten: sırt, hörgüç ve boynun üst yarısı açık; ayrım gövdenin kıvrımını izler
  ctx.fillStyle = c('bodyLit'); ctx.beginPath(); ctx.moveTo(-100, -250); ctx.lineTo(200, -250); ctx.lineTo(200, -205 + n);
  ctx.bezierCurveTo(160, -207 + n, 140, -206 + n, 130, -200 + n); ctx.bezierCurveTo(120, -184, 118, -150, 102, -134); ctx.bezierCurveTo(84, -124, 60, -140, 40, -146); ctx.bezierCurveTo(4, -154, -30, -138, -54, -132); ctx.bezierCurveTo(-66, -128, -80, -122, -100, -118); ctx.closePath(); ctx.fill();
  // karın altı gölge
  ctx.fillStyle = c('dk'); ctx.globalAlpha = 0.4; ctx.beginPath(); ctx.moveTo(-90, -104); ctx.bezierCurveTo(-40, -118, 20, -106, 84, -112); ctx.lineTo(90, -80); ctx.lineTo(-90, -80); ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1;
  ctx.restore();
  fill(El(123, -224 + n, 3, 6.4, -0.55), c('dk'));                                        // kulak
  fill(El(145, -213 + n, 2.1, 1.7), hz('#33231E', h));                                    // göz
  ctx.strokeStyle = c('dk'); ctx.lineWidth = 1.3; ctx.beginPath(); ctx.moveTo(174, -198 + n); ctx.quadraticCurveTo(166, -199 + n, 161, -198 + n); ctx.stroke();   // ağız
  // yular: kafalık
  ctx.strokeStyle = c('rug'); ctx.lineWidth = 2.6; ctx.beginPath(); ctx.moveTo(160, -214 + n); ctx.lineTo(157, -191 + n); ctx.moveTo(158, -204 + n); ctx.lineTo(130, -211 + n); ctx.stroke();
  if (o.load !== false) {
    // dokuma örtü: hörgücün üstünden iki yana iner, eteği saçaklı
    const rg = new Path2D(); rg.moveTo(-46, -174); rg.bezierCurveTo(-34, -184, -28, -200, -17, -215); rg.bezierCurveTo(-8, -231, 10, -232, 19, -215); rg.bezierCurveTo(26, -199, 34, -184, 46, -177); rg.bezierCurveTo(48, -158, 47, -146, 48, -132); rg.quadraticCurveTo(2, -122, -45, -132); rg.bezierCurveTo(-43, -148, -44, -160, -46, -174); rg.closePath();
    fill(rg, c('rug')); ctx.save(); ctx.clip(rg);
    ctx.fillStyle = c('rugLit'); ctx.beginPath(); ctx.moveTo(1, -240); ctx.quadraticCurveTo(4, -180, L > 0 ? -6 : 8, -110); ctx.lineTo(L * 90, -110); ctx.lineTo(L * 90, -240); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = c('rugBand'); ctx.lineWidth = 3.4; ctx.beginPath(); ctx.moveTo(-50, -140); ctx.quadraticCurveTo(2, -130, 52, -140); ctx.stroke(); ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(-50, -147); ctx.quadraticCurveTo(2, -137, 52, -147); ctx.stroke(); ctx.restore();
    ctx.strokeStyle = c('rugBand'); ctx.lineWidth = 1.6; for (let i = 0; i < 9; i++) { const x = -42 + i * 11, y = -131 + 4.2 * Math.sin((i + 0.3) / 8.6 * Math.PI); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.sin(u0 * TAU * 2 + i) * 0.8, y + 6); ctx.stroke(); }
    // iki denk: yuvarlanmış yün çuval + küçük testi heybesi, iple bağlı
    const pk = new Path2D(); pk.moveTo(-34, -182); pk.bezierCurveTo(-42, -164, -40, -144, -22, -143); pk.bezierCurveTo(-4, -142, 2, -156, -2, -184); pk.bezierCurveTo(-10, -190, -26, -190, -34, -182); pk.closePath();
    const p2 = new Path2D(); p2.moveTo(8, -180); p2.bezierCurveTo(2, -162, 4, -146, 18, -145); p2.bezierCurveTo(32, -145, 36, -158, 31, -178); p2.bezierCurveTo(24, -184, 14, -185, 8, -180); p2.closePath();
    for (const [q, m] of [[pk, -19], [p2, 18]]) { fill(q, c('pack')); ctx.save(); ctx.clip(q); ctx.fillStyle = c('packLit'); ctx.beginPath(); ctx.moveTo(m, -200); ctx.quadraticCurveTo(m + 5 * L, -165, m - 2, -130); ctx.lineTo(m + L * 40, -130); ctx.lineTo(m + L * 40, -200); ctx.closePath(); ctx.fill(); ctx.strokeStyle = c('rope'); ctx.lineWidth = 1.7; ctx.beginPath(); ctx.moveTo(m - 24, -168); ctx.quadraticCurveTo(m, -162, m + 24, -169); ctx.stroke(); ctx.restore(); }
    ctx.strokeStyle = c('rope'); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-32, -181); ctx.quadraticCurveTo(0, -204, 30, -178); ctx.stroke();
  }
  ctx.restore();
  leg(u0, true, true); leg(u0, true, false);
  // yakın bacakların gövdeye geçişi (omuz/but): gövde tonuyla yumuşak birleşir
  ctx.restore();
  return { halter: [o.x + 159 * s * d, o.y + (-192 + bob + nod) * s] };
}

// =====================================================================================================
// TAÇTAN ÇIKAN YAPRAKLI DAL (kuşlar konar). Ağaçtan ÖNCE çizilir: kökü tacın içinde kalır, ucu doğal kıvrımla dışarı çıkar.
// o: fruitTree ile aynı {x,y,s,grow,t,light,seed,sway,haze} + side (±1), fruit (0..1 uçta sarkan meyve). Döner: {perch, perch2}
// =====================================================================================================
function perchBranch(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, h = o.haze, g = clamp(o.grow == null ? 1 : o.grow), sd = o.side || 1, sw = o.sway == null ? 1 : o.sway;
  const k = ss((g - 0.74) / 0.26), gT = lerp(g, ss(g), 0.6); if (k <= 0.01) return null;
  const c = q => hz(TREE_PAL[q], h), R = 142, cx = wob(t, 3.7, (o.seed || 1) * 1.7) * sw * 2.2 + wob(t, 3.3, (o.seed || 1) + 1) * 2, cy = -76 * Math.pow(262 / 76, gT), dy = wob(t, 3.1, 2) * 1.6 * sw + (o.dip || 0);
  const B = [[62, 0.30], [136, 0.66], [186, 0.40], [240, 0.20]].map(([x, y], i) => [cx + sd * x * lerp(0.55, 1, k), cy + y * R + dy * i / 3]);
  const at = (Q, u) => { const v = 1 - u, f = j => v * v * v * Q[0][j] + 3 * v * v * u * Q[1][j] + 3 * v * u * u * Q[2][j] + u * u * u * Q[3][j], e = j => 3 * v * v * (Q[1][j] - Q[0][j]) + 6 * v * u * (Q[2][j] - Q[1][j]) + 3 * u * u * (Q[3][j] - Q[2][j]); return [f(0), f(1), Math.atan2(e(1), e(0))]; };
  const bough = (Q, w0, w1) => {
    const A = [], D = []; for (let i = 0; i <= 14; i++) { const u = i / 14, [x, y, a] = at(Q, u), w = lerp(w0, w1, Math.pow(u, 0.8)); A.push([x + Math.sin(a) * w, y - Math.cos(a) * w]); D.push([x - Math.sin(a) * w, y + Math.cos(a) * w]); }
    const poly = (X, Y, col) => { ctx.fillStyle = col; ctx.beginPath(); X.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); for (let i = Y.length - 1; i >= 0; i--) ctx.lineTo(Y[i][0], Y[i][1]); ctx.closePath(); ctx.fill(); };
    poly(A, D, c('trunk')); const up = sd > 0 ? A : D; poly(up, up.map((p, i) => { const q = (sd > 0 ? D : A)[i]; return [lerp(p[0], q[0], 0.42), lerp(p[1], q[1], 0.42)]; }), c('trunkLit'));
  };
  const leaf = (x, y, a, l, i) => { a += wob(t, 2.1 + 0.3 * (i % 3), i * 1.9) * 0.09 * sw; const lit = Math.sin(a) * L > -0.35; Z.ovalLeaf(ctx, x, y, a, l * Math.sqrt(k), l * 0.33 * Math.sqrt(k), lit ? c('leaf') : c('back'), lit ? c('leafLit') : c('leaf'), L); };
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // aşağı sarkan yan sürgün
  const q0 = at(B, 0.7), S = [[q0[0], q0[1]], [q0[0] + sd * 9, q0[1] + 9], [q0[0] + sd * 18, q0[1] + 13], [q0[0] + sd * 25, q0[1] + 20]];
  bough(S, 1.7, 0.8);
  for (const [u, sg, l] of [[0.55, 1, 19], [0.8, -1, 18], [1, 1, 20]]) { const p = at(S, u); leaf(p[0], p[1], sd * (Math.PI * 0.62) + sg * 0.62, l, u * 10 + 3); }
  if (o.fruit > 0) { const p = at(S, 0.8), e = C.easeBack(clamp(o.fruit)), r = 8 * e, fx = p[0] - sd * 6, fy = p[1] + 14; ctx.strokeStyle = c('stem'); ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(fx, fy - r); ctx.stroke(); ctx.fillStyle = c('fruitSh'); ctx.beginPath(); ctx.arc(fx, fy, r, 0, TAU); ctx.fill(); ctx.save(); ctx.clip(); ctx.fillStyle = c('fruit'); ctx.beginPath(); ctx.arc(fx + L * r * 0.34, fy - r * 0.36, r, 0, TAU); ctx.fill(); ctx.fillStyle = c('fruitLit'); ctx.beginPath(); ctx.arc(fx + L * r * 0.55, fy - r * 0.55, r * 0.5, 0, TAU); ctx.fill(); ctx.restore(); }
  bough(B, 5.2, 1.3);
  // yapraklar dal boyunca karşılıklı (kuşların durduğu iki yer üstte boş)
  for (const [i, [u, sg, l]] of [[0.4, -1, 22], [0.5, 1, 24], [0.6, 1, 22], [0.8, 1, 23], [0.94, -1, 23], [0.93, 1, 22], [1, 0, 27]].entries()) { const p = at(B, u), dir = p[2] + Math.PI / 2; leaf(p[0], p[1], dir + sg * sd * 0.85, l, i); }
  ctx.restore();
  const P1 = at(B, 0.55), P2 = at(B, 0.8), W = p => [o.x + p[0] * s, o.y + (p[1] - 2.6) * s];
  return { perch: W(P2), perch2: W(P1) };
}

// =====================================================================================================
// KURU DAL (yere saplanmış, yapraksız; önde kurak köşeyi çerçeveler). o: {x,y,s,h,ang,seed,t,light,col,colLit,sway}
// =====================================================================================================
function deadBranch(ctx, o) {
  const s = o.s || 1, L = o.light || 1, col = o.col || '#5B4034', lit = o.colLit || '#A47C5C', r = rnd((o.seed || 1) * 997 + 5), t = o.t || 0, parts = [];
  const grow = (x, y, a, len, w, dep) => {
    const b = (r() - 0.5) * len * 0.22, sway = wob(t, 3.2, dep * 1.3 + (o.seed || 1)) * 0.012 * dep * (o.sway == null ? 1 : o.sway); a += sway;
    const x1 = x + Math.sin(a) * len, y1 = y - Math.cos(a) * len; const p = new Path2D(); taper(p, x, y, x1, y1, w, w * (dep >= 3 ? 0.25 : 0.58), b); parts.push([p, x, y, x1, y1, w]);
    if (dep >= 3) return;
    const n = dep === 0 ? 3 : 2;
    for (let i = 0; i < n; i++) { const u = i === 0 ? 1 : 0.45 + 0.35 * r(), sg = i === 0 ? (r() < 0.5 ? -1 : 1) * 0.35 : (i % 2 ? 1 : -1), bx = lerp(x, x1, u), by = lerp(y, y1, u); const ww = w * (i === 0 ? 0.6 : 0.46); grow(bx, by, a + sg * (0.55 + 0.35 * r()), len * (i === 0 ? 0.74 : 0.6) * (0.85 + 0.3 * r()), ww, dep + 1); }
  };
  grow(0, 4, o.ang || 0, o.h || 60, o.w || 5, 0);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  for (const [p] of parts) { ctx.fillStyle = col; ctx.fill(p); }
  for (const [p, x0, y0, x1, y1, w] of parts) if (w > 0.8) litHalf(ctx, p, x0, y0, x1, y1, L, lit, w * 0.12);
  ctx.restore();
}

// =====================================================================================================
// ÇAYIR DOKUSU: yamaca oturan, sırta paralel sıralarda küçük iki tonlu ot tutamları (kum dalgacığının yeşil karşılığı).
// o: {prof,x0,x1,d0,d1,rows,persp,gap (sıra içi aralık),h,flat,flatY,col,colLit,t,sway,seed,wind}
// =====================================================================================================
function meadow(ctx, o) {
  const t = o.t || 0, seed = o.seed || 1, rows = o.rows || 7, sw = o.sway == null ? 1 : o.sway, flat = o.flat == null ? 0.5 : o.flat, fy = o.flatY == null ? o.prof((o.x0 + o.x1) / 2) : o.flatY;
  const L = o.light || 1, a = new Path2D(), b = new Path2D();
  for (let i = 0; i < rows; i++) {
    const v = rows === 1 ? 0 : i / (rows - 1), d = lerp(o.d0, o.d1, Math.pow(v, o.persp || 1.4)), sc = 0.5 + 0.9 * v, gap = (o.gap || 74) * sc, n = Math.ceil((o.x1 - o.x0) / gap), H = (o.h || 20) * sc;
    for (let j = 0; j < n; j++) {
      const r1 = hash(seed * 5.1 + i * 13.7 + j * 2.3), r2 = hash(seed * 9.3 + i * 3.1 + j * 7.9); if (r1 < 0.24) continue;
      const x = o.x0 + (j + r2) * gap, y = lerp(o.prof(x) + d, fy + d, flat * v) + (r1 - 0.5) * 34 * sc;
      const k = Math.sin(t * 1.9 + x * 0.012 + i) * 0.16 * sw, h = H * (0.7 + 0.6 * r2), w = 2.7 * sc;
      for (const [q, e, hh, P] of [[-1, -0.55, 0.74, a], [1, 0.6, 0.8, a], [0, 0.06, 1, b], [L * 0.8, L * 0.34, 0.62, b]]) { const bx = x + q * w * 1.4, tx = bx + (e + k) * h * hh, ty = y - h * hh; P.moveTo(bx - w, y); P.quadraticCurveTo(bx - w * 0.5 + (e + k) * h * hh * 0.3, y - h * hh * 0.55, tx, ty); P.quadraticCurveTo(bx + w * 0.9 + (e + k) * h * hh * 0.3, y - h * hh * 0.5, bx + w, y); P.closePath(); }
    }
  }
  ctx.fillStyle = o.col; ctx.fill(a); ctx.fillStyle = o.colLit; ctx.fill(b);
}

// =====================================================================================================
// ÇİÇEK ÖBEĞİ (S-135 örneğindeki ön plan): iri iki tonlu oval yapraklar, önde beyaz-pembe çiçekler, tomurcuklu ince dallar.
// o: {x,y,s,seed,t,light, fl:[[dx,dy,r],...], leaves (sayı), spread, len, buds:[[dx,h,ang],...], sway, pal:{leaf,leafLit,dk,pet,petSh}}
// =====================================================================================================
function bloom(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, sd = o.seed || 1, sw = o.sway == null ? 1 : o.sway, P = Object.assign({ dk: '#17663A', leaf: '#1F7F40', leafLit: '#43AE5C', pet: '#FFFFFF', petSh: '#EBDDE6', bud: '#F0809A' }, o.pal || {});
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  for (const [i, [dx, h, a]] of (o.buds || []).entries()) Z.leafy(ctx, { x: dx, y: 4, h, n: 6, lw: 34, ang: a, seed: sd + i * 3, t: t + i * 0.6, light: L, col: P.leaf, colLit: '#5CBB68', stem: '#3F9A55', bud: P.bud, sway: 1.7 * sw });
  const n = o.leaves == null ? 11 : o.leaves, sp = o.spread || 80, len = o.len || 78, r = rnd(sd * 131 + 7), ls = [];
  for (let i = 0; i < n; i++) { const u = n === 1 ? 0 : i / (n - 1) * 2 - 1, back = i % 2 === 0; ls.push({ x: u * sp * (back ? 0.7 : 1) + (r() - 0.5) * 12, y: (back ? -14 : 2) + r() * 8, a: u * (back ? 0.75 : 1.15) + (r() - 0.5) * 0.3, l: len * (back ? 1.18 : 0.92) * (0.85 + 0.3 * r()), back, ph: r() * 6 }); }
  ls.sort((a, b) => (b.back ? 1 : 0) - (a.back ? 1 : 0));
  for (const q of ls) Z.ovalLeaf(ctx, q.x, q.y, q.a + wob(t, 2.6 + q.ph * 0.2, q.ph) * 0.045 * sw, q.l, q.l * 0.31, q.back ? P.dk : P.leaf, q.back ? P.leaf : P.leafLit, L);
  for (const [i, [dx, dy, R]] of (o.fl || []).entries()) {
    const a = wob(t, 2.8 + i * 0.35, sd + i * 2.2) * 0.03 * sw, x = dx + Math.sin(a) * -dy, y = dy;
    ctx.strokeStyle = '#3F9A55'; ctx.lineWidth = Math.max(2.4, R * 0.1); ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(dx * 0.6, 2); ctx.quadraticCurveTo(dx * 0.75, dy * 0.5, x, y); ctx.stroke();
    ctx.fillStyle = rgba('#0F4A2C', 0.28); ctx.beginPath(); ctx.ellipse(x - L * R * 0.16, y + R * 0.2, R * 0.86, R * 0.82, 0, 0, TAU); ctx.fill();   // yapraklara düşen gölge
    Z.petal5(ctx, x, y, R, sd * 0.7 + i * 0.9 + a * 1.5, { light: L, pet: P.pet, petSh: P.petSh });
  }
  ctx.restore();
}

// =====================================================================================================
// KÜÇÜK KUŞ (uçarken / konarken) — sade iki ton siluet. o: {x,y (ayak), s, dir, t, k (0 uçuş → 1 konmuş), flap}
// =====================================================================================================
function songbird(ctx, o) {
  const s = o.s || 1, d = o.dir || 1, k = clamp(o.k || 0), t = o.t || 0, h = o.haze;
  const col = hz(o.col || '#5E4E4A', h), lit = hz(o.colLit || '#8A7468', h), dk = hz(o.colDk || '#45383A', h), breast = hz(o.breast || '#C9925E', h);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * d, s);
  ctx.rotate(lerp(-0.12, 0.04, k) + (o.tilt || 0));
  if (k > 0.6) { ctx.strokeStyle = dk; ctx.lineWidth = 1.2; const q = clamp((k - 0.6) / 0.3); ctx.beginPath(); ctx.moveTo(-1, -5); ctx.lineTo(-1 - q, -5 + 5 * q); ctx.moveTo(2, -5); ctx.lineTo(2 - 0.5 * q, -5 + 5 * q); ctx.stroke(); }
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-7, -8); ctx.lineTo(-17, lerp(-10, -5, k)); ctx.lineTo(-16, lerp(-6, -2, k)); ctx.lineTo(-6, -5); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.ellipse(0, -8.5, 8.6, 5.4, -0.12, 0, TAU); ctx.fill();
  ctx.fillStyle = breast; ctx.beginPath(); ctx.ellipse(3, -6.4, 5.6, 3.2, -0.1, 0, Math.PI); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.arc(7.6, -13, 4.1, 0, TAU); ctx.fill();
  ctx.fillStyle = '#C9A24A'; ctx.beginPath(); ctx.moveTo(11.2, -14); ctx.lineTo(15, -12.6); ctx.lineTo(11.2, -11.8); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#1E1A22'; ctx.beginPath(); ctx.arc(9, -13.8, 0.85, 0, TAU); ctx.fill();
  // kanat: uçuşta her evrede açık (yukarı/aşağı çırpar, geçişte geriye uzanır); konunca küçülerek gövdeye katlanır (saydamlaşma yok)
  const f = Math.sin(t * TAU * (o.flap || 7)), w = 1 - ss(k);
  if (w > 0.04) {
    const tx = -3 - 11 * (1 - Math.abs(f)) - 3 * Math.abs(f), ty = -11 - 17 * f; ctx.save(); ctx.translate(0, -10); ctx.scale(w, w); ctx.translate(0, 10);
    ctx.fillStyle = lit; ctx.beginPath(); ctx.moveTo(5, -10.5); ctx.quadraticCurveTo(4 + 2 * Math.abs(f), -10.5 - 11 * f - 3.5 * (1 - Math.abs(f)), tx, ty); ctx.quadraticCurveTo(-5, -9 - 5 * f + 1.5 * (1 - Math.abs(f)), -4, -8.6); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  if (k > 0.3) { const q = ss((k - 0.3) / 0.7); ctx.fillStyle = dk; ctx.beginPath(); ctx.ellipse(lerp(2, -1.5, q), -9.4, 6.8 * q, 3.3 * q, -0.08, 0, TAU); ctx.fill(); }
  ctx.restore();
}

// =====================================================================================================
// FİLİZ: iki yapraklı fide. o: {x,y,s,k (0..1 fışkırma; easeBack), t, light, haze, tall}
// =====================================================================================================
function sprout(ctx, o) {
  const k = clamp(o.k == null ? 1 : o.k); if (k <= 0.001) return;
  const s = (o.s || 1) * C.easeBack(k), t = o.t || 0, L = o.light || 1, h = o.haze, seed = o.seed || 1;
  const leafC = hz(o.leaf || TREE_PAL.leaf, h), lit = hz(o.leafLit || TREE_PAL.leafLit, h), stem = hz(o.stem || '#4E8A45', h), dk = hz(o.dark || TREE_PAL.back, h);
  const sw = wob(t, 2.2 + hash(seed) * 1.2, seed * 3.1) * 0.08;
  const H = 12.5 * (o.tall || 1);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s); ctx.rotate(sw);
  // dipte küçük kabarık toprak (filiz zemine otursun)
  if (o.mound !== false) { ctx.fillStyle = hz(o.soil || '#B98A62', h); ctx.beginPath(); ctx.ellipse(0, 0.6, 5.2, 1.8, 0, Math.PI, 0); ctx.fill(); }
  ctx.strokeStyle = stem; ctx.lineWidth = 1.7; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(1.5, -H * 0.5, 0, -H); ctx.stroke();
  for (const sg of [-1, 1]) {
    const a = -Math.PI / 2 + sg * (0.95 + 0.15 * hash(seed + sg)) + wob(t, 2.0, seed + sg) * 0.08;
    const lt = sg * L > 0;
    leafShape(ctx, 0, -H + 1, 14, 5.8, a, lt ? lit : leafC, lt ? leafC : dk);
  }
  // ortada yeni çıkan küçük yaprak
  leafShape(ctx, 0, -H + 0.5, 8.5, 3.2, -Math.PI / 2 + 0.25 * L + wob(t, 1.8, seed + 5) * 0.1, lit, leafC);
  ctx.restore();
}
// fışkıran filizin dibinde kısa toprak/kum serpintisi (giriş anı)
function sproutPuff(ctx, o) {
  const age = o.age; if (age <= 0 || age > 0.5) return;
  const u = age / 0.5, col = o.col || '#C99A6E';
  for (let i = 0; i < 5; i++) {
    const a = -Math.PI / 2 + (i - 2) * 0.55, v = 22 * (o.s || 1);
    const x = o.x + Math.cos(a) * v * u, y = o.y + Math.sin(a) * v * u * 0.8 + 30 * u * u * (o.s || 1);
    ctx.fillStyle = rgba(col, 0.7 * (1 - u)); ctx.beginPath(); ctx.arc(x, y, 1.6 * (o.s || 1), 0, TAU); ctx.fill();
  }
}

// yürüyüşe başlama: t0'dan önce 0; ramp sn içinde hız 0 → v (yumuşak); döner: alınan yol
function walkDist(t, t0, ramp, v) {
  const u = t - t0; if (u <= 0) return 0;
  if (u < ramp) return v * (u * u * u / (ramp * ramp) - u * u * u * u / (2 * ramp * ramp * ramp));
  return v * (ramp / 2) + v * (u - ramp);
}

// =====================================================================================================
// ARKADAN GÖRÜNEN YÜRÜYEN YOLCU (yüzü yok): figure.js'teki yolcuyla aynı kıyafet (F.PAL) ve oran (boy 192, omuz −144, kalça −92).
// o: {x,y (ayak),s,light,walk (faz, radyan: F.walkPhase),pouch,haze:[renk,k],pal}
// =====================================================================================================
function backWalker(ctx, o) {
  const s = o.s || 1, L = o.light || 1, w = o.walk || 0, h = o.haze, P = Object.assign({}, F.PAL, o.pal || {}), c = k => hz(P[k], h), S = Math.sin(w), bob = -1.4 * Math.abs(Math.cos(w)), sx = 1.3 * S;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // ayaklar: geride kalan ayağın topuğu kalkar (tabanı görünür), öndeki derinde (biraz yukarıda) basar
  const foot = (x, k) => { const lift = Math.max(0, k), y = -3.4 * Math.max(0, -k) - 7.5 * lift, hh = 9.5 + 4.5 * lift; ctx.fillStyle = c('innerSh'); ctx.fillRect(x - 4.2, y - hh - 9, 8.4, 11);
    ctx.fillStyle = c('shoe'); ctx.beginPath(); ctx.moveTo(x - 5.6, y - hh + 1.5); ctx.quadraticCurveTo(x, y - hh - 2.6, x + 5.6, y - hh + 1.5); ctx.bezierCurveTo(x + 7.6, y - 4, x + 7.2, y + 0.8, x + 4, y + 0.8); ctx.lineTo(x - 4, y + 0.8); ctx.bezierCurveTo(x - 7.2, y + 0.8, x - 7.6, y - 4, x - 5.6, y - hh + 1.5); ctx.closePath(); ctx.fill();
    if (lift > 0.25) { ctx.fillStyle = hz(mix(P.shoe, '#A5805F', 0.35), h); ctx.beginPath(); ctx.ellipse(x, y - hh * 0.42, 3.9, 3.9 * lift, 0, 0, TAU); ctx.fill(); } };
  if (S > 0) { foot(10, -S); foot(-10, S); } else { foot(-10, S); foot(10, -S); }
  ctx.translate(sx, bob);
  const cut = (path, fn) => { ctx.save(); ctx.clip(path); fn(); ctx.restore(); };
  // etek: kalçadan aşağı açılır; adımla sağa sola savrulur
  const sw = 3.2 * S, sk = new Path2D(); sk.moveTo(-21, -96); sk.bezierCurveTo(-23.5, -66, -28 + sw * 0.6, -38, -29.5 + sw, -13); sk.quadraticCurveTo(-29 + sw, -10, -25 + sw, -9.6); sk.quadraticCurveTo(sw * 0.6, -6.6 - 1.6 * S, 25 + sw, -9.6); sk.quadraticCurveTo(29.5 + sw, -10, 29.5 + sw, -13); sk.bezierCurveTo(28 + sw * 0.6, -38, 23.5, -66, 21, -96); sk.closePath();
  ctx.fillStyle = c('robe'); ctx.fill(sk);
  cut(sk, () => {
    ctx.fillStyle = c('robeLit'); ctx.beginPath(); ctx.moveTo(L * 40, -100); ctx.lineTo(L * 3, -100); ctx.bezierCurveTo(L * 2, -70, L * 9 + sw * 0.5, -48, L * 6 + sw * 1.4, 0); ctx.lineTo(L * 44, 0); ctx.closePath(); ctx.fill();
    ctx.fillStyle = c('robeDk');   // iki dikey kıvrım: savrulan yana doğru açılır
    for (const [x0, x1, wd] of [[-L * 9, -L * 13, 3.6], [L * 12, L * 16, 2.4]]) { ctx.globalAlpha = x0 * L > 0 ? 0.42 : 1; ctx.beginPath(); ctx.moveTo(x0, -84); ctx.quadraticCurveTo(lerp(x0, x1, 0.5) + sw * 0.3, -48, x1 - wd + sw * 1.3, -6); ctx.lineTo(x1 + wd + sw * 1.3, -6); ctx.quadraticCurveTo(lerp(x0, x1, 0.6) + 1.5 + sw * 0.3, -48, x0, -84); ctx.closePath(); ctx.fill(); } ctx.globalAlpha = 1;
  });
  // gövde (sırt)
  const bd = new Path2D(); bd.moveTo(-7, -153); bd.bezierCurveTo(-17, -151.5, -23.5, -147, -24, -137); bd.bezierCurveTo(-23, -122, -21, -108, -21.5, -94); bd.lineTo(21.5, -94); bd.bezierCurveTo(21, -108, 23, -122, 24, -137); bd.bezierCurveTo(23.5, -147, 17, -151.5, 7, -153); bd.closePath();
  // boyun + sırt
  ctx.fillStyle = c('skinSh'); ctx.fillRect(-6.4, -163, 12.8, 13);
  ctx.fillStyle = c('robe'); ctx.fill(bd); cut(bd, () => { ctx.fillStyle = c('robeLit'); ctx.beginPath(); ctx.moveTo(L * 40, -160); ctx.lineTo(L * 0.5, -160); ctx.bezierCurveTo(L * 5, -140, -L * 3, -120, L * 3, -92); ctx.lineTo(L * 40, -92); ctx.closePath(); ctx.fill(); });
  ctx.fillStyle = c('inner'); ctx.beginPath(); ctx.moveTo(-7.6, -153.6); ctx.quadraticCurveTo(0, -149.4, 7.6, -153.6); ctx.lineTo(7, -151); ctx.quadraticCurveTo(0, -146.8, -7, -151); ctx.closePath(); ctx.fill();   // yaka
  // kuşak + kese
  ctx.fillStyle = c('sash'); ctx.beginPath(); ctx.moveTo(-22, -98.5); ctx.quadraticCurveTo(0, -95.5, 22, -98.5); ctx.lineTo(22, -88.5); ctx.quadraticCurveTo(0, -85.5, -22, -88.5); ctx.closePath(); ctx.fill();
  ctx.fillStyle = c('sashSh'); ctx.beginPath(); ctx.moveTo(-L * 6, -96.8); ctx.lineTo(-L * 22, -98.5); ctx.lineTo(-L * 22, -88.5); ctx.lineTo(-L * 4, -86.7); ctx.closePath(); ctx.fill();
  if (o.pouch) { ctx.save(); ctx.translate(15 + sw * 0.3, -87); ctx.rotate(-0.05 * S); ctx.fillStyle = c('pouch'); ctx.beginPath(); ctx.moveTo(-5.5, -2); ctx.quadraticCurveTo(-8.5, 11, 0, 14.5); ctx.quadraticCurveTo(8.5, 11, 5.5, -2); ctx.closePath(); ctx.fill(); ctx.fillStyle = c('pouchSh'); ctx.beginPath(); ctx.moveTo(-L * 5.5, -2); ctx.quadraticCurveTo(-L * 8.5, 11, 0, 14.5); ctx.quadraticCurveTo(-L * 3, 7, -L * 1, -2); ctx.closePath(); ctx.fill(); ctx.restore(); }
  // kollar: iki yanda; öne giden kol dirsekten bükülüp kısalır, geride kalan el görünür
  for (const sd of [-1, 1]) {
    const k = sd * S, ex = sd * (27.5 + 1.5 * k), ey = -114 + 1.5 * Math.max(0, -k), wx = sd * (25.5 - 4.5 * Math.max(0, -k) + 1.5 * Math.max(0, k)), wy = -82 - 11 * Math.max(0, -k) - 1.5 * Math.max(0, k), lit = sd * L > 0;
    ctx.fillStyle = lit ? c('skin') : c('skinSh'); ctx.beginPath(); ctx.ellipse(wx, wy + 5.5, 3.9, 5.4, 0, 0, TAU); ctx.fill();
    const a = new Path2D(); a.moveTo(sd * 15, -150); a.bezierCurveTo(sd * 23, -149, sd * 27, -143, sd * 28, -134); a.quadraticCurveTo(ex + sd * 4.6, ey - 6, ex + sd * 4.2, ey + 4); a.lineTo(wx + sd * 6.8, wy + 1.5); a.quadraticCurveTo(wx, wy + 4, wx - sd * 6.4, wy + 1); a.lineTo(ex - sd * 8.6, ey + 2); a.quadraticCurveTo(sd * 17.5, -128, sd * 15, -150); a.closePath();
    ctx.fillStyle = c(lit ? 'robeLit' : 'robe'); ctx.fill(a);
    cut(a, () => { ctx.fillStyle = lit ? c('robe') : c('robeDk'); ctx.beginPath(); if (lit) { ctx.moveTo(sd * 14, -146); ctx.quadraticCurveTo(sd * 20, -128, ex - sd * 4.6, ey + 2); ctx.lineTo(wx - sd * 3.4, wy + 6); ctx.lineTo(sd * 8, wy + 6); ctx.lineTo(sd * 8, -146); } else { ctx.moveTo(sd * 13, -146); ctx.quadraticCurveTo(sd * 18.6, -128, ex - sd * 6.6, ey + 2); ctx.lineTo(wx - sd * 4.6, wy + 6); ctx.lineTo(sd * 8, wy + 6); ctx.lineTo(sd * 8, -146); } ctx.closePath(); ctx.fill();
      ctx.fillStyle = c(lit ? 'inner' : 'innerSh'); ctx.beginPath(); ctx.moveTo(wx - 9, wy - 0.8); ctx.quadraticCurveTo(wx, wy + 1.8, wx + 9, wy - 0.8); ctx.lineTo(wx + 9, wy + 7); ctx.lineTo(wx - 9, wy + 7); ctx.closePath(); ctx.fill(); });
  }
  // baş (arkadan): ense, iki kulak, sakalın yanlardan taşan ucu yok; sarığın arkası çapraz sargılı
  ctx.fillStyle = c('skinSh'); for (const sd of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sd * 12, -167, 2.4, 3.7, sd * 0.12, 0, TAU); ctx.fill(); }
  const hd = new Path2D(); hd.moveTo(-11.6, -172); hd.bezierCurveTo(-12, -161, -8.6, -155.5, 0, -155); hd.bezierCurveTo(8.6, -155.5, 12, -161, 11.6, -172); hd.closePath(); ctx.fillStyle = c('skinSh'); ctx.fill(hd); cut(hd, () => { ctx.fillStyle = c('skin'); ctx.beginPath(); ctx.moveTo(L * 20, -176); ctx.lineTo(-L * 1, -176); ctx.quadraticCurveTo(L * 3.5, -164, L * 1, -150); ctx.lineTo(L * 20, -150); ctx.closePath(); ctx.fill(); });
  const tb = new Path2D(); tb.moveTo(-14.6, -169.5); tb.bezierCurveTo(-19, -181, -13, -192.6, 0, -192.8); tb.bezierCurveTo(13, -192.6, 19, -181, 14.6, -169.5); tb.bezierCurveTo(9, -163.6, -9, -163.6, -14.6, -169.5); tb.closePath();
  ctx.fillStyle = c('turban'); ctx.fill(tb);
  cut(tb, () => { ctx.fillStyle = c('turbanSh'); ctx.beginPath(); ctx.moveTo(-L * 24, -196); ctx.lineTo(-L * 5, -196); ctx.quadraticCurveTo(-L * 10, -180, -L * 4, -160); ctx.lineTo(-L * 24, -160); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = c('turbanSh'); ctx.lineWidth = 1.5; for (const [y0, y1] of [[-172, -181], [-178.5, -187.5]]) { ctx.beginPath(); ctx.moveTo(-17, y0); ctx.quadraticCurveTo(0, y0 - 1.5, 17, y1); ctx.stroke(); }
    ctx.strokeStyle = hz(mix(P.turbanSh, '#8E7F68', 0.3), h); ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(-17, -182); ctx.quadraticCurveTo(-2, -178, 15.5, -167.5); ctx.stroke(); });
  ctx.restore();
}
module.exports = { backWalker, rootShadow, rootMound, C, K, F, hz, ss, taper, litHalf, leafShape, fruitTree, treeShadow, TREE_PAL, dryBush, flyingLeaves, camel, perchBranch, deadBranch, meadow, bloom, Z, songbird, sprout, sproutPuff, walkDist };
