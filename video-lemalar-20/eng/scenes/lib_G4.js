// G4 ortak yardımcıları (S08, S09, S13). S-135 "Atmosferik Katmanlar": düz, keskin kenarlı iki ton; kontur yok, degrade yok
// (gök/sis/su hariç). Üç sahnede AYNI lale: mercan kırmızısı (#E2574C ailesi), aynı biçim, aynı yaprak.
'use strict';
const C = require('../core');
const K = require('../kit');
const { Path2D } = require('@napi-rs/canvas');
const { mix, rgba, clamp, lerp, hash } = C;
const TAU = Math.PI * 2;

const F = require('../figure');

const hz = (c, h) => (h && h[1]) ? mix(c, h[0], h[1]) : c;
const ss = k => { k = clamp(k); return k * k * (3 - 2 * k); };
const wob = K.wob;

// ---------- gök: iki durak listesi arasında yumuşak geçiş (aynı uzunlukta) ----------
function skyMix(A, B, k) { return A.map(([o, c], i) => [lerp(o, B[i][0], k), mix(c, B[i][1], k)]); }
function stopsAt(list, t) { // list: [[t, stops], ...] zaman anahtarlı
  if (t <= list[0][0]) return list[0][1];
  for (let i = 1; i < list.length; i++) if (t <= list[i][0]) { const u = ss((t - list[i - 1][0]) / (list[i][0] - list[i - 1][0])); return skyMix(list[i - 1][1], list[i][1], u); }
  return list[list.length - 1][1];
}
function colAt(list, t) { // [[t, '#rrggbb'], ...]
  if (t <= list[0][0]) return list[0][1];
  for (let i = 1; i < list.length; i++) if (t <= list[i][0]) { const u = ss((t - list[i - 1][0]) / (list[i][0] - list[i - 1][0])); return mix(list[i - 1][1], list[i][1], u); }
  return list[list.length - 1][1];
}

// ---------- ÇÖL LALESİ (mercan) ----------
// Yerel birim: taban (0,0), yukarı -y. Boy ~ 112 (sap 80 + baş 26..30). s ölçek.
// o: {x,y,s,t,open(0 tomurcuk→1 açık yıldız),wilt(0..1 boyun bükümü+solma),lost(0..3 düşmüş taç yaprak sayısı, kesirli: sonuncusu
//     o oranda saydamlaşmaz, düşen yaprak ayrı çizilir), leaves(true), light(±1), haze:[c,k], sway(1), seed, fade(0..1 ek solukluk),
//     out:{} → head{x,y,ang}, petalOut(i): düşen yaprak için baş çerçevesi}
const TUL = {
  col: '#E3564A', colLit: '#F5866A', colSh: '#B13A38', inner: '#EE6650', innerSh: '#A5313A', gold: '#F2A81D', goldSh: '#D98A1A', anther: '#5A2C2A',
  stem: '#4E8A45', stemLit: '#76AE5E', leaf: '#3F8A4E', leafLit: '#6FB062', leafSh: '#2F6E3E',
  dull: '#9A6A5C', dullSh: '#6E4844', dullStem: '#8E8452', dullLeaf: '#9A8E5A',
};
function petalPath(len, wid, curl = 0) {
  const p = new Path2D();
  const tx = curl * len * 0.22;
  p.moveTo(-wid * 0.2, 0);
  p.bezierCurveTo(-wid * 1.0, -len * 0.14, -wid * 1.02 + tx * 0.3, -len * 0.66, tx, -len);
  p.bezierCurveTo(wid * 1.02 + tx * 0.3, -len * 0.66, wid * 1.0, -len * 0.14, wid * 0.2, 0);
  p.closePath();
  return p;
}
// iki tonlu taç yaprak: orta damarın ışık tarafı açık (keskin ayrım)
function petal2(ctx, len, wid, curl, cA, cB, litSide) {
  const p = petalPath(len, wid, curl);
  ctx.fillStyle = cA; ctx.fill(p);
  ctx.save(); ctx.clip(p); ctx.fillStyle = cB; ctx.beginPath();
  const tx = curl * len * 0.22;
  ctx.moveTo(0, 2); ctx.quadraticCurveTo(tx * 0.35 + litSide * wid * 0.08, -len * 0.55, tx, -len - 1);
  ctx.lineTo(tx + litSide * wid * 3, -len - 2); ctx.lineTo(litSide * wid * 3, 2); ctx.closePath(); ctx.fill();
  ctx.restore();
  return p;
}
function tulipHead(ctx, o, L, cols) {
  // o.open, o.wilt, o.lost. Baş çerçevesi: (0,0) çanak tabanı, yukarı -y.
  const op = clamp(o.open == null ? 1 : o.open, 0, 1.12), wl = clamp(o.wilt || 0), lost = o.lost || 0;
  const e = op;
  const { col, colLit, colSh, inner, gold, goldSh, anther } = cols;
  const lenB = lerp(25, 27, e), lenF = lerp(25, 26, e);
  const wid = lerp(5.6, 8.2, e);
  const fanB = lerp(0.07, 0.86, e) + wl * 0.32, fanF = lerp(0.05, 0.56, e) + wl * 0.4;
  const curlB = lerp(0.0, 0.85, e) + wl * 0.6, curlF = lerp(0.0, 0.7, e) + wl * 0.5;
  const sq = lerp(1, 0.9, e); // ön yaprak hafif kısalır
  const litS = a => (Math.cos(a) * L >= 0 ? 1 : -1);
  const P = (ang, len, w, curl, cA, cB, keep = 1) => {
    if (keep <= 0) return;
    ctx.save(); ctx.rotate(ang); if (keep < 1) ctx.globalAlpha *= keep;
    petal2(ctx, len, w, curl * Math.sign(ang || 1e-6), cA, cB, litS(ang)); ctx.restore();
  };
  // arka sıra (iç yüzler görünür): sol, sağ, orta
  const innerA = mix(inner, colSh, 0.2), innerB = mix(inner, '#FFF1E0', 0.1), deep = cols.innerSh;
  P(-fanB, lenB, wid, curlB, deep, innerA, lost >= 3 ? 0 : 1);
  P(fanB, lenB, wid, curlB, deep, innerA, lost >= 2 ? 0 : 1);
  P(0, lenB + 1, wid * 1.02, 0, innerA, innerB);
  // açıkken iç taban: altın leke + başçıklar
  if (e > 0.2) {
    const k = clamp((e - 0.2) / 0.5);
    ctx.save(); ctx.globalAlpha *= k;
    ctx.fillStyle = gold; ctx.beginPath(); ctx.moveTo(-wid * 0.9, -2); ctx.quadraticCurveTo(-wid * 1.2, -9, 0, -11.5); ctx.quadraticCurveTo(wid * 1.2, -9, wid * 0.9, -2); ctx.closePath(); ctx.fill();
    ctx.fillStyle = goldSh; ctx.beginPath(); ctx.moveTo(-wid * 0.9, -2); ctx.quadraticCurveTo(-wid * 1.2, -9, 0, -11.5); ctx.quadraticCurveTo(-wid * 0.3, -7, -wid * 0.1, -2); ctx.closePath(); if (L < 0) ctx.fill();
    // başçıklar: koyu, ince
    ctx.strokeStyle = anther; ctx.lineCap = 'round'; ctx.lineWidth = 1.6;
    for (const [ax, ay] of [[-3.2, -12], [0, -14], [3.2, -12]]) { ctx.beginPath(); ctx.moveTo(ax * 0.3, -6); ctx.lineTo(ax, ay); ctx.stroke(); ctx.fillStyle = anther; ctx.beginPath(); ctx.ellipse(ax, ay - 1, 1.3, 2.2, ax * 0.08, 0, TAU); ctx.fill(); }
    ctx.restore();
  }
  // ön sıra (dış yüzler): sol, sağ, orta-ön
  P(-fanF, lenF, wid * 0.98, curlF, colSh, col);
  P(fanF, lenF, wid * 0.98, curlF, colSh, col, lost >= 1 ? 0 : 1);
  ctx.save(); ctx.scale(1, sq);
  P(0, lenF - 1, wid * 0.92, 0, col, colLit);
  ctx.restore();
}
function tulipCols(o) {
  const wl = clamp(o.wilt || 0), fd = clamp((o.fade || 0) + wl * 0.55);
  const H = o.haze;
  const c = (a, b, k) => hz(mix(a, b, k), H);
  // kurumuş çiçek paleti (opak, zeminden belirgin ayrı üç ton): o.dry = { col, lit, sh, stem, leaf, leafLit, leafSh }
  if (o.dry) { const d = o.dry, h = q => hz(q, H); return { col: h(d.col), colLit: h(d.lit), colSh: h(d.sh), inner: h(mix(d.col, d.sh, 0.35)), innerSh: h(d.sh), gold: h('#B98B4E'), goldSh: h('#8C6638'), anther: h('#4A2A30'), stem: h(d.stem), stemLit: h(d.leafLit), leaf: h(d.leaf), leafLit: h(d.leafLit), leafSh: h(d.leafSh) }; }
  return {
    col: c(TUL.col, TUL.dull, fd), colLit: c(TUL.colLit, mix(TUL.dull, '#C99A88', 0.4), fd), colSh: c(TUL.colSh, TUL.dullSh, fd),
    inner: c(TUL.inner, TUL.dull, fd), innerSh: c(TUL.innerSh, TUL.dullSh, fd), gold: c(TUL.gold, '#A88A5A', fd), goldSh: c(TUL.goldSh, '#86704A', fd), anther: c(TUL.anther, '#4A3634', fd * 0.5),
    stem: c(TUL.stem, TUL.dullStem, wl * 0.8 + (o.fade || 0) * 0.5), stemLit: c(TUL.stemLit, mix(TUL.dullStem, '#C2B27A', 0.4), wl * 0.8 + (o.fade || 0) * 0.5),
    leaf: c(TUL.leaf, TUL.dullLeaf, wl * 0.7 + (o.fade || 0) * 0.5), leafLit: c(TUL.leafLit, mix(TUL.dullLeaf, '#CDBE84', 0.4), wl * 0.7 + (o.fade || 0) * 0.5), leafSh: c(TUL.leafSh, mix(TUL.dullLeaf, '#5E5232', 0.5), wl * 0.7 + (o.fade || 0) * 0.5),
  };
}
// sap + baş (taban 0,0'da). Döner baş çerçevesi {hx,hy,ang} (yerel)
function tulipStemHead(ctx, o, L, cols, H) {
  const t = o.t || 0, wl = clamp(o.wilt || 0), sw = o.sway == null ? 1 : o.sway;
  const sway = wob(t, 2.9, (o.seed || 1) * 1.7) * 0.045 * sw;
  const bend = wl * 1.95 * (o.bendDir || 1);
  const hx = Math.sin(sway + bend * 0.5) * H * 0.42 + bend * 4, hy = -H + Math.abs(bend) * 0.16 * H;
  const c1x = Math.sin(sway) * H * 0.2 + bend * H * 0.05, c1y = -H * 0.62;
  // sap: incelen dolu şerit, ışık yarısı açık
  const N = 16, Lp = [], Rp = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N, a = (1 - u) * (1 - u), b = 2 * u * (1 - u), c = u * u;
    const px = b * c1x + c * hx, py = b * c1y + c * hy;
    const tx = 2 * (1 - u) * c1x + 2 * u * (hx - c1x), ty = 2 * (1 - u) * c1y + 2 * u * (hy - c1y); const tl = Math.hypot(tx, ty) || 1;
    const nx = -ty / tl, ny = tx / tl, w = lerp(2.3, 1.55, u);
    Lp.push([px - nx * w, py - ny * w]); Rp.push([px + nx * w, py + ny * w]); void a;
  }
  const sp = new Path2D(); sp.moveTo(Lp[0][0], Lp[0][1]); for (const p of Lp) sp.lineTo(p[0], p[1]); for (let i = N; i >= 0; i--) sp.lineTo(Rp[i][0], Rp[i][1]); sp.closePath();
  ctx.fillStyle = cols.stem; ctx.fill(sp);
  ctx.save(); ctx.clip(sp); ctx.fillStyle = cols.stemLit; ctx.beginPath();
  const side = L > 0 ? Rp : Lp; ctx.moveTo(side[0][0], side[0][1]);
  for (let i = 0; i <= N; i++) { const u = i / N, b = 2 * u * (1 - u), c = u * u; ctx.lineTo(b * c1x + c * hx + L * 0.2, b * c1y + c * hy); }
  for (let i = N; i >= 0; i--) ctx.lineTo(side[i][0] + L * 3, side[i][1]);
  ctx.closePath(); ctx.fill(); ctx.restore();
  // baş yönü: sapın uç teğeti
  const tx = 2 * (hx - c1x), ty = 2 * (hy - c1y);
  const ang = Math.atan2(tx, -ty);
  ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang);
  // çanak altı: küçük yeşil boğum
  ctx.fillStyle = cols.stem; ctx.beginPath(); ctx.ellipse(0, -0.5, 2.6, 2.2, 0, 0, TAU); ctx.fill();
  tulipHead(ctx, o, L * (Math.cos(ang) >= 0 ? 1 : -1), cols);
  ctx.restore();
  return { hx, hy, ang };
}
// yaprak: orta damar eğrisi boyunca iki yarı (katlı yaprak): ışık tarafı açık, öbürü gölge
function blade(ctx, bx, by, cx, cy, tx, ty, W, colA, colB, N = 18) {
  const A = [], B = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N, a = (1 - u) * (1 - u), b = 2 * u * (1 - u), c = u * u;
    const px = a * bx + b * cx + c * tx, py = a * by + b * cy + c * ty;
    const dx = 2 * (1 - u) * (cx - bx) + 2 * u * (tx - cx), dy = 2 * (1 - u) * (cy - by) + 2 * u * (ty - cy), dl = Math.hypot(dx, dy) || 1;
    const nx = -dy / dl, ny = dx / dl;
    const w = W * Math.pow(Math.sin(Math.PI * Math.min(1, 0.16 + u * 0.84)), 0.75) * (1 - 0.25 * u) * (u < 0.06 ? 0.75 + u * 4 : 1);
    A.push([px + nx * w, py + ny * w, px, py]); B.push([px - nx * w * 0.92, py - ny * w * 0.92]);
  }
  const pa = new Path2D(), pb = new Path2D();
  pa.moveTo(bx, by); for (const q of A) pa.lineTo(q[0], q[1]); for (let i = N; i >= 0; i--) pa.lineTo(A[i][2], A[i][3]); pa.closePath();
  pb.moveTo(bx, by); for (const q of B) pb.lineTo(q[0], q[1]); for (let i = N; i >= 0; i--) pb.lineTo(A[i][2], A[i][3]); pb.closePath();
  ctx.fillStyle = colA; ctx.fill(pa); ctx.fillStyle = colB; ctx.fill(pb);
}
function tulipLeaves(ctx, o, L, cols) {
  const t = o.t || 0, wl = clamp(o.wilt || 0), sw = o.sway == null ? 1 : o.sway, seed = o.seed || 1;
  // [yön, boy, açı, genişlik, faz] — arkadaki kısa yaprak önce
  const leaves = [[1, 40, 0.52, 7.5, 2.1], [-1, 58, 0.34, 9.5, 0.0], [1, 64, 0.24, 10.5, 1.3]];
  for (const [sg, len0, a0, w, ph] of leaves) {
    const a = sg * (a0 + wl * 0.42) + wob(t, 3.3, ph + seed) * 0.03 * sw;
    const len = len0 * (1 - wl * 0.1);
    const tipx = Math.sin(a) * len + sg * len * 0.12 + sg * wl * 12, tipy = -Math.cos(a) * len + len * 0.1 + wl * len * 0.34;
    const cx = Math.sin(a) * len * 0.22, cy = -len * 0.62;
    const lit = sg * L > 0;
    // dış yarı (yaprağın sırtı) ışık yanındaysa açık
    blade(ctx, sg * 1.2, 0, cx, cy, tipx, tipy, w, lit ? cols.leafLit : cols.leaf, lit ? cols.leaf : cols.leafSh);
  }
}
function tulip(ctx, o) {
  const s = o.s || 1, L = o.light || 1, H = o.h || 80;
  const cols = tulipCols(o);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  if (o.sand) { ctx.fillStyle = rgba('#4A2A30', 0.3); ctx.beginPath(); ctx.ellipse(-L * 7, 1.2, 30, 4.2, 0, 0, TAU); ctx.fill(); }   // temas gölgesi
  if (o.leaves !== false) tulipLeaves(ctx, o, L, cols);
  const r = tulipStemHead(ctx, o, L, cols, H);
  if (o.sand) { ctx.fillStyle = o.sand; ctx.beginPath(); ctx.moveTo(-21, 4.6); ctx.bezierCurveTo(-13, 3.6, -10, -3.4, -2, -3.8); ctx.bezierCurveTo(6, -4.2, 10, 2.6, 22, 4.6); ctx.quadraticCurveTo(0, 7, -21, 4.6); ctx.closePath(); ctx.fill(); }   // dibe yığılmış kum
  ctx.restore();
  if (o.out) { o.out.hx = o.x + r.hx * s; o.out.hy = o.y + r.hy * s; o.out.ang = r.ang; o.out.s = s; }
  return r;
}
// düşen / yerdeki tek taç yaprak (laleyle aynı biçim ve renk). rot: yaprak ekseni açısı, flip: -1 iç yüz
function tulipPetal(ctx, o) {
  const s = o.s || 1, cols = tulipCols(o), L = o.light || 1;
  ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(o.rot || 0); ctx.scale(s * (o.sx == null ? 1 : o.sx), s);
  petal2(ctx, 25, 7.8, o.curl == null ? 0.5 : o.curl, cols.colSh, o.inner ? cols.inner : cols.col, Math.cos(o.rot || 0) * L >= 0 ? 1 : -1);
  ctx.restore();
}
// elde tutulan lale (figürün hold fonksiyonu; figür yerel çerçevesinde). Taban yaprağı yok; sapta tek ince yaprak.
function tulipHold(o) {
  return (ctx, x, y) => {
    const s = o.s || 0.72, L = o.light || 1;
    const cols = tulipCols(o);
    ctx.save(); ctx.translate(x + 1, y + 3); ctx.rotate(o.lean || 0.1); ctx.scale(s, s);
    // sapta tek yaprak
    const wl = clamp(o.wilt || 0);
    const lp = new Path2D(); lp.moveTo(0, -22); lp.quadraticCurveTo(-10, -40 + wl * 6, -15 - wl * 6, -58 + wl * 18); lp.quadraticCurveTo(-3, -44, 1.5, -26); lp.closePath();
    ctx.fillStyle = L > 0 ? cols.leaf : cols.leafLit; ctx.fill(lp);
    const r = tulipStemHead(ctx, Object.assign({}, o, { h: o.h || 82 }), L, cols, o.h || 82);
    ctx.restore();
    if (o.out) { o.out.hx = x + 1 + r.hx * s; o.out.hy = y + 3 + r.hy * s; }
  };
}


// ---------- SU: güneş yansıması (yatay kısa ışıltılar sütunu; ufka yakın dar, yakında geniş) ----------
// o: {x, y0, y1, w0, w1, t, k(0..1 güneşin görünen payı), col, n, seed}
function glitter(ctx, o) {
  const k = clamp(o.k == null ? 1 : o.k); if (k <= 0.003) return;
  const n = o.n || 34, t = o.t || 0, col = o.col || '#FFF3D6';
  for (let i = 0; i < n; i++) {
    const r1 = hash(i * 3.71 + (o.seed || 1)), r2 = hash(i * 7.13 + 2.9), r3 = hash(i * 1.97 + 5.3);
    const v = Math.pow(r1, 1.35);                       // ufka yakın sık
    const y = lerp(o.y0, o.y1, v), half = lerp(o.w0, o.w1, v) * (0.35 + 0.65 * r2);
    const x = o.x + (r3 - 0.5) * 2 * half * 0.9 + Math.sin(t * (0.5 + r2) + i) * half * 0.12;
    const len = lerp(6, 30, v) * (0.5 + r3), th = lerp(1.1, 2.6, v);
    const a = k * (0.25 + 0.75 * Math.pow(0.5 + 0.5 * Math.sin(t * (1.1 + 1.4 * r2) + r1 * 20), 2)) * (1 - 0.55 * v);
    if (a < 0.02) continue;
    ctx.fillStyle = rgba(col, a); ctx.beginPath(); ctx.ellipse(x, y, len / 2, th / 2, 0, 0, TAU); ctx.fill();
  }
}
// suda yatay ışık çizgileri (gök yansıması; yavaş kayar): o {x0,x1,y0,y1,t,n,col,a,speed,seed}
function waterStreaks(ctx, o) {
  const n = o.n || 14, t = o.t || 0, span = o.x1 - o.x0;
  for (let i = 0; i < n; i++) {
    const r1 = hash(i * 2.3 + (o.seed || 3)), r2 = hash(i * 5.7 + 1.1), r3 = hash(i * 9.1 + 4.4);
    const v = Math.pow(r1, 1.2), y = lerp(o.y0, o.y1, v), len = lerp(60, 260, v) * (0.5 + r2);
    const x = o.x0 + ((r3 * span + (o.speed || 6) * (0.6 + r2) * t) % (span + len)) - len * 0.5;
    const a = (o.a || 0.3) * (0.4 + 0.6 * r2) * (0.75 + 0.25 * Math.sin(t * (0.7 + r3) + i));
    ctx.fillStyle = rgba(o.col, a); ctx.beginPath(); ctx.ellipse(x, y, len / 2, lerp(1, 2.4, v), 0, 0, TAU); ctx.fill();
  }
}
// ---------- SAZ (vaha kamışı): ince uzun yapraklar + birkaç tüylü başak; salınır ----------
// o: {x,y,s,n,h,t,light,col,colLit,head,seed,sway,haze}
function reeds(ctx, o) { require('../zemin').reeds(ctx, o); } // saplar başağa bağlı (zemin.js)
// ---------- KELEBEK (yandan/üstten sade): K.butterfly'ı renk ve konumla sarar ----------
// o: {x,y,s,rot,open(0 kapalı..1 tam açık),col,colSh,colLit,body,haze}
function butterfly(ctx, o) {
  const s = o.s || 1, f = clamp(o.open == null ? 1 : o.open);
  const col = hz(o.col || '#6F8CCB', o.haze), sh = hz(o.colSh || '#3F5794', o.haze), lit = hz(o.colLit || '#A9C0EA', o.haze), body = hz(o.body || '#2E2630', o.haze);
  ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(o.rot || 0); ctx.scale(s, s);
  const wing = (sg) => {
    ctx.save(); ctx.scale(sg * (0.12 + 0.88 * f), 1);
    // ön kanat
    const fw = new Path2D(); fw.moveTo(0.5, -1); fw.bezierCurveTo(4, -13, 15, -19, 19.5, -13.5); fw.bezierCurveTo(21, -8, 15, -1.5, 0.5, 0.5); fw.closePath();
    ctx.fillStyle = sh; ctx.fill(fw);
    ctx.save(); ctx.clip(fw); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(1, -1); ctx.bezierCurveTo(5, -11, 13, -15, 17, -12); ctx.lineTo(9, -3); ctx.closePath(); ctx.fill();
    ctx.fillStyle = lit; ctx.beginPath(); ctx.ellipse(13.5, -10.5, 3.2, 2.1, -0.5, 0, TAU); ctx.fill(); ctx.restore();
    // arka kanat
    const hw = new Path2D(); hw.moveTo(0.5, 0.5); hw.bezierCurveTo(9, 0, 15, 5, 12.5, 10.5); hw.bezierCurveTo(9, 14, 3, 9, 0.5, 2); hw.closePath();
    ctx.fillStyle = col; ctx.fill(hw);
    ctx.save(); ctx.clip(hw); ctx.fillStyle = sh; ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(5, 4, 8, 9, 6, 14); ctx.lineTo(-2, 14); ctx.closePath(); ctx.fill(); ctx.restore();
    ctx.restore();
  };
  wing(-1); wing(1);
  ctx.fillStyle = body; ctx.beginPath(); ctx.ellipse(0, 1.5, 1.5, 7, 0, 0, TAU); ctx.fill();
  ctx.beginPath(); ctx.arc(0, -5.8, 1.7, 0, TAU); ctx.fill();
  ctx.strokeStyle = body; ctx.lineWidth = 0.8; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-0.5, -6.5); ctx.quadraticCurveTo(-2.4, -10.5, -4.2, -11.6); ctx.moveTo(0.5, -6.5); ctx.quadraticCurveTo(2.4, -10.5, 4.2, -11.6); ctx.stroke();
  ctx.restore();
}

// ---------- HURMA YAPRAĞI (tek, serbest): kit.js frondPath'in aynısı (dışa verilmediği için kopya) ----------
// Yay biçimli yaprak şeridi: (x0,y0)'dan açıyla çıkar, uca doğru sarkar. Döner {up, lo, tip}.
function frondPath(x0, y0, ang, len, droop, wid, serr, seed) {
  const dx = Math.cos(ang), dy = Math.sin(ang);
  const cx = x0 + dx * len * 0.55, cy = y0 + dy * len * 0.55 - len * 0.12;
  const ex = x0 + dx * len, ey = y0 + dy * len + droop;
  const N = 22, P = [], NU = [];
  for (let i = 0; i <= N; i++) {
    const v = i / N, a = (1 - v) * (1 - v), b = 2 * v * (1 - v), c = v * v;
    const px = a * x0 + b * cx + c * ex, py = a * y0 + b * cy + c * ey;
    const tx = 2 * (1 - v) * (cx - x0) + 2 * v * (ex - cx), ty = 2 * (1 - v) * (cy - y0) + 2 * v * (ey - cy); const tl = Math.hypot(tx, ty) || 1;
    let nx = ty / tl, ny = -tx / tl; if (ny > 0) { nx = -nx; ny = -ny; }
    P.push([px, py]); NU.push([nx, ny]);
  }
  const Wf = v => wid * Math.pow(Math.sin(Math.PI * Math.min(1, v * 1.05)), 0.75) * (1 - 0.35 * v) + 0.6;
  const up = new Path2D(), lo = new Path2D();
  up.moveTo(P[0][0], P[0][1]);
  for (let i = 0; i <= N; i++) { const v = i / N; up.lineTo(P[i][0] + NU[i][0] * Wf(v) * 0.85, P[i][1] + NU[i][1] * Wf(v) * 0.85); }
  for (let i = N; i >= 0; i--) up.lineTo(P[i][0], P[i][1]);
  up.closePath();
  lo.moveTo(P[0][0], P[0][1]);
  for (let i = 0; i <= N; i++) {
    const v = i / N; const w = Wf(v) * 1.1;
    if (serr && i > 1 && i < N) {
      const j = i - 0.5, v2 = j / N, pm = [(P[i - 1][0] + P[i][0]) / 2, (P[i - 1][1] + P[i][1]) / 2], nm = [(NU[i - 1][0] + NU[i][0]) / 2, (NU[i - 1][1] + NU[i][1]) / 2];
      const w2 = Wf(v2) * 1.1 * (1.45 + 0.25 * hash(seed + i));
      const tlx = (P[i][0] - P[i - 1][0]) * 0.9, tly = (P[i][1] - P[i - 1][1]) * 0.9;
      lo.lineTo(pm[0] - nm[0] * w2 + tlx, pm[1] - nm[1] * w2 + tly);
    }
    lo.lineTo(P[i][0] - NU[i][0] * w, P[i][1] - NU[i][1] * w);
  }
  for (let i = N; i >= 0; i--) lo.lineTo(P[i][0], P[i][1]);
  lo.closePath();
  return { up, lo, tip: [ex, ey] };
}
// o: {x,y (taban), ang, len, droop, wid, col, colSh, seed} → çizer, ucu döner
function frond(ctx, o) {
  const f = frondPath(o.x, o.y, o.ang, o.len, o.droop, o.wid, true, o.seed || 3);
  ctx.fillStyle = o.colSh; ctx.fill(f.lo); ctx.fillStyle = o.col; ctx.fill(f.up);
  return f.tip;
}

// ---------- HAVUZ TAŞ KENARI: elips boyunca düz iki tonlu yassı taşlar ----------
// o: {cx,cy,w,h (su elipsi yarı eksenleri), half:'far'|'near', light, col, colLit, colSh, seed, rw (taş kalınlığı)}
function rimStones(ctx, o) {
  const L = o.light || 1, rw = o.rw || 16, seed = o.seed || 1, n = o.n || 34;
  const list = [];
  for (let i = 0; i < n; i++) {
    const a = (i + 0.35 * hash(seed * 7 + i)) / n * TAU;
    const far = Math.sin(a) < 0;
    if ((o.half === 'far') !== far) continue;
    const ex = Math.cos(a), ey = Math.sin(a);
    const x = o.cx + ex * (o.w + rw * 0.45), y = o.cy + ey * (o.h + rw * 0.28);
    const sw = (TAU * o.w / n) * (0.62 + 0.3 * hash(seed + i * 3.1)), sh = rw * (0.55 + 0.25 * hash(i * 5.3 + seed));
    list.push({ x, y, sw, sh, i, a });
  }
  list.sort((p, q) => p.y - q.y);
  for (const st of list) {
    const p = new Path2D(); p.ellipse(st.x, st.y, st.sw * 0.55, st.sh * 0.62, Math.cos(st.a) * Math.sin(st.a) * 0.35, 0, TAU);
    ctx.fillStyle = o.colSh; ctx.fill(p);
    ctx.save(); ctx.clip(p); ctx.fillStyle = o.col; ctx.beginPath(); ctx.ellipse(st.x + L * st.sw * 0.06, st.y - st.sh * 0.22, st.sw * 0.55, st.sh * 0.5, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = o.colLit; ctx.beginPath(); ctx.ellipse(st.x + L * st.sw * 0.3, st.y - st.sh * 0.32, st.sw * 0.32, st.sh * 0.3, 0, 0, TAU); ctx.fill(); ctx.restore();
  }
}

// ---------- SU YANSIMASI BOZULMASI: ekran uzayında, kutu içinde, çift doğrusal örnekleme ----------
// src/dst: aynı boyutta tuvaller; box: {x,y,w,h} (ekran); fn(x,y,out) → out[0], out[1] kaydırma (px). (Piksel başına dizi
// ayırmamak için sonuç out'a yazılır; fn bir dizi döndürürse o da kabul edilir.)
const _dOut = [0, 0];
function displace(srcCtx, dstCtx, box, fn) {
  const bx = Math.max(0, Math.floor(box.x)), by = Math.max(0, Math.floor(box.y));
  const bw = Math.min(srcCtx.canvas.width - bx, Math.ceil(box.w)), bh = Math.min(srcCtx.canvas.height - by, Math.ceil(box.h));
  if (bw <= 0 || bh <= 0) return null;
  const S = srcCtx.getImageData(bx, by, bw, bh), D = dstCtx.createImageData(bw, bh), s = S.data, d = D.data;
  for (let y = 0; y < bh; y++) {
    for (let x = 0; x < bw; x++) {
      const r = fn(x + bx, y + by, _dOut) || _dOut;
      let sx = x + r[0], sy = y + r[1];
      sx = sx < 0 ? 0 : sx > bw - 1.001 ? bw - 1.001 : sx; sy = sy < 0 ? 0 : sy > bh - 1.001 ? bh - 1.001 : sy;
      const x0 = sx | 0, y0 = sy | 0, i00 = (y0 * bw + x0) * 4, o = (y * bw + x) * 4, wx = ((sx - x0) * 256) | 0, wy = ((sy - y0) * 256) | 0; // sabit noktalı
      if (wy === 0) { const vx = 256 - wx; d[o] = (s[i00] * vx + s[i00 + 4] * wx) >> 8; d[o + 1] = (s[i00 + 1] * vx + s[i00 + 5] * wx) >> 8; d[o + 2] = (s[i00 + 2] * vx + s[i00 + 6] * wx) >> 8; d[o + 3] = (s[i00 + 3] * vx + s[i00 + 7] * wx) >> 8; continue; }
      const i01 = i00 + bw * 4, a = (256 - wx) * (256 - wy), b = wx * (256 - wy), c = (256 - wx) * wy, e = wx * wy;
      d[o] = (s[i00] * a + s[i00 + 4] * b + s[i01] * c + s[i01 + 4] * e) >> 16; d[o + 1] = (s[i00 + 1] * a + s[i00 + 5] * b + s[i01 + 1] * c + s[i01 + 5] * e) >> 16;
      d[o + 2] = (s[i00 + 2] * a + s[i00 + 6] * b + s[i01 + 2] * c + s[i01 + 6] * e) >> 16; d[o + 3] = (s[i00 + 3] * a + s[i00 + 7] * b + s[i01 + 3] * c + s[i01 + 7] * e) >> 16;
    }
  }
  dstCtx.putImageData(D, bx, by);
  return { x: bx, y: by, w: bw, h: bh };
}

// ---------- YOL KALINTILARI (S13): kırık testi, soğumuş ocak, terk edilmiş çadır ----------
// Hepsi taban (x,y) üstünde, s ölçek, light ±1, haze:[renk,k]. Düz iki ton; kontur yok.
// kırık testi: yere devrilmiş, yarı gömülü pişmiş toprak testi. Dik çerçevede çizilir (yuvarlak karın, omuz, dar boyun, ağız halkası, iki
// ucu bağlı kulp), sonra yatırılır; karnında temiz kenarlı bir kırık, önünde o kırıktan kopmuş üç parça. o.sand: dibine yığılan kumun rengi
function brokenJug(ctx, o) {
  const s = o.s || 1, fl = o.flip || 1, L = (o.light || 1) * fl, H = o.haze;
  const col = hz(o.col || '#CB7F50', H), lit = hz(o.colLit || '#E9A671', H), sh = hz(o.colSh || '#8F4F37', H), dk = hz(o.dark || '#3E2424', H), deep = hz('#6E3A2C', H);
  const TH = 1.1, CX = -7, CY = -18;     // yatış açısı (sağa), karnın yerdeki merkezi
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * fl, s);
  ctx.fillStyle = rgba(hz('#4E2A2C', H), 0.34); ctx.beginPath(); ctx.ellipse(CX + 4 - L * 7, 1.5, 38, 4.6, 0, 0, TAU); ctx.fill();
  const frame = fn => { ctx.save(); ctx.translate(CX, CY); ctx.rotate(TH); ctx.translate(0, 22); fn(); ctx.restore(); };   // testinin dik çerçevesi: dip (0,0), ağız (0,-62)
  const world = fn => { ctx.save(); ctx.translate(0, -22); ctx.rotate(-TH); fn(); ctx.restore(); };                        // karın merkezinde, yere göre dik eksenler (ışık için)
  frame(() => {
    // kulp: boyundan çıkar, omza iner; iki ucu gövdenin içine girer
    const hp = () => { ctx.beginPath(); ctx.moveTo(-4, -55.5); ctx.bezierCurveTo(-22, -60, -27, -44, -13, -35); };
    ctx.lineCap = 'butt'; ctx.lineJoin = 'round'; ctx.strokeStyle = sh; ctx.lineWidth = 5.6; hp(); ctx.stroke();
    ctx.save(); ctx.translate(-0.9, -0.5); ctx.strokeStyle = col; ctx.lineWidth = 3.2; hp(); ctx.stroke(); ctx.restore();
    // gövde
    const b = new Path2D(); b.moveTo(-9, 0); b.bezierCurveTo(-27, -5, -28, -37, -7.6, -44.5); b.quadraticCurveTo(-5.8, -47, -5.8, -51); b.quadraticCurveTo(-5.8, -56, -8.6, -59.5); b.lineTo(8.6, -59.5); b.quadraticCurveTo(5.8, -56, 5.8, -51); b.quadraticCurveTo(5.8, -47, 7.6, -44.5);
    b.bezierCurveTo(28, -37, 27, -5, 9, 0); b.quadraticCurveTo(0, 2.6, -9, 0); b.closePath();
    ctx.fillStyle = sh; ctx.fill(b);
    ctx.save(); ctx.clip(b);
    world(() => {
      ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(L * 5, -8, 23.5, 20.5, L * 0.25, 0, TAU); ctx.fill();
      ctx.fillStyle = lit; ctx.beginPath(); ctx.ellipse(L * 7.5, -14, 13.5, 7.5, L * 0.42, 0, TAU); ctx.fill();
    });
    ctx.fillStyle = sh; ctx.beginPath(); ctx.rect(-12, -64, 26, 18.4); ctx.fill();                                             // boyun: alt yarı gölge
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-12, -64); ctx.lineTo(1.6, -64); ctx.quadraticCurveTo(0.4, -52, 3.6, -43); ctx.lineTo(-12, -43); ctx.closePath(); ctx.fill();
    // omuzda iki çizgi bezeme (karnı saran)
    ctx.strokeStyle = rgba(deep, 0.75); ctx.lineWidth = 1.3;
    for (const [y, w] of [[-38.5, 17], [-35, 20.5]]) { ctx.beginPath(); ctx.moveTo(-w, y); ctx.quadraticCurveTo(0, y + 6.5, w, y); ctx.stroke(); }
    // karındaki kırık: temiz kenarlı delik; kalınlığı (ışık alan kesit) ve içinin karanlığı
    const hole = [[-3, -27], [5, -29.5], [12.5, -24], [11, -16.5], [15, -11], [6.5, -6.5], [0.5, -10.5], [-5.5, -12], [-1.5, -19]];
    const poly = (q, dx, dy) => { ctx.beginPath(); q.forEach(([x, y], i) => (i ? ctx.lineTo(x + dx, y + dy) : ctx.moveTo(x + dx, y + dy))); ctx.closePath(); };
    poly(hole, 0, 0); ctx.fillStyle = lit; ctx.fill(); ctx.save(); poly(hole, 0, 0); ctx.clip(); poly(hole, -1.9, -0.6); ctx.fillStyle = dk; ctx.fill(); ctx.restore();
    ctx.strokeStyle = deep; ctx.lineWidth = 1.1; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-3, -27); ctx.lineTo(-7, -30); ctx.lineTo(-7.6, -34); ctx.stroke();
    ctx.restore();
    // ağız halkası: kalın dudak + elips ağız içi
    ctx.fillStyle = sh; ctx.beginPath(); ctx.ellipse(0, -59.6, 11, 5, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(-0.5, -61, 10.9, 4.9, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = lit; ctx.beginPath(); ctx.ellipse(-0.5, -61, 10.9, 4.9, 0, Math.PI * 0.62, Math.PI * 1.45); ctx.ellipse(-0.4, -61, 7.9, 3.2, 0, Math.PI * 1.45, Math.PI * 0.62, true); ctx.closePath(); ctx.fill();
    ctx.fillStyle = dk; ctx.beginPath(); ctx.ellipse(-0.3, -61, 7.9, 3.2, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = deep; ctx.beginPath(); ctx.ellipse(-0.3, -61, 7.9, 3.2, 0, -0.5, 1.3); ctx.quadraticCurveTo(2.5, -60.4, 6.6, -62.6); ctx.closePath(); ctx.fill();
  });
  // dibine yığılmış kum: gövde yere oturur (yumuşak, alçak tümsek)
  const sd = o.sand ? hz(o.sand, H) : null;
  if (sd) {
    ctx.fillStyle = sd; ctx.beginPath(); ctx.moveTo(-42, 5.5); ctx.bezierCurveTo(-34, 4.5, -31, -3.5, -22, -4.2); ctx.bezierCurveTo(-13, -4.8, -8, 0.6, 2, 0.8); ctx.bezierCurveTo(14, 1, 20, 4.6, 34, 5.5); ctx.quadraticCurveTo(-4, 9, -42, 5.5); ctx.closePath(); ctx.fill();
  }
  // kopmuş parçalar: kavisli, iki tonlu; her biri kendi gölgesinde
  for (const [px, py, r, a] of [[19, 6, 6.2, 0.12], [32, 3, 4.4, -0.35], [7, 9, 3.6, 0.3]]) {
    ctx.save(); ctx.translate(px, py); ctx.fillStyle = rgba(hz('#4E2A2C', H), 0.32); ctx.beginPath(); ctx.ellipse(-L * 1.5, 1.4, r * 1.15, 1.5, 0, 0, TAU); ctx.fill(); ctx.rotate(a);
    ctx.fillStyle = sh; ctx.beginPath(); ctx.moveTo(-r, 1.2); ctx.lineTo(-r * 0.72, -r * 0.42); ctx.quadraticCurveTo(0, -r * 0.95, r * 0.8, -r * 0.35); ctx.lineTo(r, 1.2); ctx.quadraticCurveTo(0, -r * 0.1, -r, 1.2); ctx.closePath(); ctx.fill();
    ctx.fillStyle = lit; ctx.beginPath(); ctx.moveTo(-r * 0.72, -r * 0.42); ctx.quadraticCurveTo(0, -r * 0.95, r * 0.8, -r * 0.35); ctx.quadraticCurveTo(0, -r * 0.5, -r * 0.72, -r * 0.42); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  ctx.restore();
}
// soğumuş ocak: taş halka, gri kül yığını, kömürleşmiş iki odun; alev/kor/duman YOK
function coldHearth(ctx, o) {
  const s = o.s || 1, L = o.light || 1, H = o.haze;
  const stone = hz(o.stone || '#9C8676', H), stoneSh = hz(o.stoneSh || '#66544A', H);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  for (let i = 0; i < 7; i++) { const a = Math.PI + (i / 6) * Math.PI; K.rock(ctx, { x: Math.cos(a) * 34, y: Math.sin(a) * 7 + 1, w: 17, h: 11, light: L, col: stone, colSh: stoneSh, seed: i + 3 }); }
  // kül yığını
  ctx.fillStyle = hz('#7C746E', H); ctx.beginPath(); ctx.ellipse(0, -3, 24, 7, 0, Math.PI, 0); ctx.fill();
  ctx.fillStyle = hz('#A39A92', H); ctx.beginPath(); ctx.ellipse(L * 5, -5, 15, 4.5, 0, Math.PI, 0); ctx.fill();
  // kömürleşmiş odunlar
  const lc = hz('#34282A', H), ll = hz('#5A4840', H);
  ctx.save(); ctx.translate(-4, -6); ctx.rotate(-0.18); ctx.fillStyle = lc; ctx.beginPath(); ctx.roundRect(-24, -4, 44, 7, 3.5); ctx.fill(); ctx.fillStyle = ll; ctx.fillRect(-22, -4, 40, 2); ctx.restore();
  ctx.save(); ctx.translate(6, -4); ctx.rotate(0.3); ctx.fillStyle = lc; ctx.beginPath(); ctx.roundRect(-16, -3.5, 30, 6, 3); ctx.fill(); ctx.restore();
  for (let i = 0; i < 5; i++) { const a = (i / 4) * Math.PI; K.rock(ctx, { x: Math.cos(a) * 38, y: Math.sin(a) * 7 + 5, w: 18, h: 11, light: L, col: stone, colSh: stoneSh, seed: i + 11 }); }
  ctx.restore();
}
// terk edilmiş çadır: çökmüş sırt, eğik direk, yırtık ve rüzgârda sallanan bir şerit; giriş karanlık
function ruinedTent(ctx, o) {
  // L yerel çerçevede: aynalanmış (flip:-1) çadırda ışık yine dünyadaki yönden gelsin
  const s = o.s || 1, t = o.t || 0, L = (o.light || 1) * (o.flip || 1), H = o.haze, sd = o.seed || 1;
  const col = hz(o.col || '#8A6E58', H), sh = hz(o.colSh || '#5E4A3E', H), lit = hz(o.colLit || '#B8987A', H), inside = hz(o.inside || '#2E2420', H), stripe = hz('#D2B48C', H);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * (o.flip || 1), s);
  const fl = K.wob(t, 2.6, sd) * 1;
  // gerili ip (gevşek, sarkık) ve devrik kazık
  ctx.strokeStyle = rgba(sh, 0.85); ctx.lineWidth = 1.3;
  ctx.beginPath(); ctx.moveTo(98, -40); ctx.quadraticCurveTo(128, -8, 150, 0); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-100, -36); ctx.quadraticCurveTo(-134, -4, -152, 2); ctx.stroke();
  // gövde: sol yarı ayakta, sağ yarı çökmüş (sırt aşağı iner)
  const roof = new Path2D();
  roof.moveTo(-118, 0); roof.lineTo(-108, -46); roof.quadraticCurveTo(-62, -58, -26, -90); roof.quadraticCurveTo(-4, -76, 18, -70);
  roof.quadraticCurveTo(54, -44, 102, -30); roof.lineTo(116, 0); roof.closePath();
  ctx.fillStyle = col; ctx.fill(roof);
  ctx.save(); ctx.clip(roof);
  ctx.fillStyle = L > 0 ? lit : sh; ctx.beginPath(); ctx.moveTo(-6, -100); ctx.lineTo(18, -70); ctx.quadraticCurveTo(54, -44, 102, -30); ctx.lineTo(130, 10); ctx.lineTo(4, 10); ctx.closePath(); ctx.fill();
  ctx.fillStyle = L > 0 ? sh : lit; ctx.globalAlpha = 0.6; ctx.beginPath(); ctx.moveTo(-6, -100); ctx.lineTo(-26, -90); ctx.quadraticCurveTo(-62, -58, -108, -46); ctx.lineTo(-130, 10); ctx.lineTo(-10, 10); ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1;
  // solmuş dokuma şeridi (ince, sırtla birlikte sarkar)
  ctx.fillStyle = rgba(stripe, 0.3); ctx.beginPath(); ctx.moveTo(-130, -30); ctx.quadraticCurveTo(-40, -40, 20, -46); ctx.quadraticCurveTo(70, -34, 130, -12); ctx.lineTo(130, -9); ctx.quadraticCurveTo(70, -31, 20, -43); ctx.quadraticCurveTo(-40, -37, -130, -27); ctx.closePath(); ctx.fill();
  // yırtık: sağ yamada, yamaç boyunca uzanan dar, tırtıklı yarık (içi karanlık)
  ctx.fillStyle = inside; ctx.beginPath();
  ctx.moveTo(36, -55); ctx.lineTo(43, -53.5); ctx.lineTo(47, -56); ctx.lineTo(53, -51); ctx.lineTo(59, -50); ctx.lineTo(64, -45.5); ctx.lineTo(71, -43); ctx.lineTo(77, -36);
  ctx.lineTo(70, -37.5); ctx.lineTo(64, -39.5); ctx.lineTo(57, -42.5); ctx.lineTo(51, -44.5); ctx.lineTo(45, -48); ctx.closePath(); ctx.fill();
  ctx.restore();
  // giriş (koyu, yarı kapalı)
  ctx.fillStyle = inside; ctx.beginPath(); ctx.moveTo(-34, 0); ctx.lineTo(-28, -52); ctx.quadraticCurveTo(-12, -60, 4, -50); ctx.lineTo(10, 0); ctx.closePath(); ctx.fill();
  ctx.fillStyle = L > 0 ? col : lit; ctx.beginPath(); ctx.moveTo(-28, -52); ctx.quadraticCurveTo(-36 + fl, -30, -40 + fl * 2, -4); ctx.lineTo(-30, -6); ctx.quadraticCurveTo(-28, -30, -28, -52); ctx.closePath(); ctx.fill();
  // eğik direk ucu
  ctx.strokeStyle = sh; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-26, -90); ctx.lineTo(-30, -104); ctx.stroke();
  // yırtığın üst kenarından sarkan, rüzgârda sallanan bez parçası (aşağı doğru)
  const w1 = K.wob(t, 1.9, sd + 2), w2 = K.wob(t, 1.3, sd + 5);
  // bez, iki yamaç tonundan da ayrılan orta tonda (koyu yarığın önünde okunur); altında ince gölge
  const flap = (dx, dy) => { ctx.beginPath(); ctx.moveTo(47 + dx, -55 + dy); ctx.quadraticCurveTo(50 + w1 * 2 + dx, -42 + dy, 49 + w2 * 4 + dx, -30 + Math.abs(w1) * 1.5 + dy); ctx.lineTo(55 + w2 * 4 + dx, -33 + dy); ctx.quadraticCurveTo(60 + w1 * 2 + dx, -42 + dy, 60 + dx, -49 + dy); ctx.closePath(); ctx.fill(); };
  ctx.fillStyle = rgba(inside, 0.45); flap(1.5, 2);
  ctx.fillStyle = col; flap(0, 0);
  ctx.restore();
}

// ---------- 2. TUR yardımcıları: ön yamaçlar ----------
const Z = require('../zemin');
// yakın katman: görünen dünya aralığı (8'in katına oturur: örnekleme titremez); flow: çok düzlemli ek akış (px/sn, katman p−1 ile orantılı)
function near(ctx, cam, p, yS, flow, fn, zk, yRef = 1400) {
  const nc = { x: cam.x - flow * (p - 1) / p, z: cam.z };
  Z.near(ctx, nc, p, yRef, yS, q => { q.x0 = Math.floor((q.toW(0) - 60) / 8) * 8; q.x1 = Math.ceil((q.toW(1080) + 60) / 8) * 8; q.vis = (xm, ym, len) => xm + len * 0.6 > q.x0 && xm - len * 0.6 < q.x1 && q.toS(xm, ym)[1] < 1990; q.on = (x, w = 160) => x + w > q.x0 && x - w < q.x1; fn(q); }, zk);
}
// görünen aralığa kırpılmış yamaç: gövde yalnız görünen x'lerde, dalgacıklar sabit aralıkta (akış sürekli) ama görünmeyen atlanır
function hump(ctx, q, o) {
  const fix = r => r && Object.assign({ x0: -1400, x1: 2400, vis: q.vis }, r);
  return Z.hump(ctx, Object.assign({}, o, { x0: q.x0, x1: q.x1, ripples: fix(o.ripples), shRipples: fix(o.shRipples), rim: o.rim && Object.assign({ x0: -1400, x1: 2400 }, o.rim) }));
}
// yamacın içindeki ikinci, düşük kontrastlı kıvrım (tepeden aşağı inen yumuşak sırt): pts = kıvrımın bezier noktaları
function fold(ctx, col, a, m, segs, side = 1, bottom = 2800) {
  ctx.fillStyle = rgba(col, a); ctx.beginPath(); ctx.moveTo(m[0], m[1]); for (const c of segs) ctx.bezierCurveTo(...c);
  const e = segs[segs.length - 1]; ctx.lineTo(e[4], bottom); ctx.lineTo(e[4] + side * 4000, bottom); ctx.lineTo(e[4] + side * 4000, m[1] - 400); ctx.lineTo(m[0], m[1] - 400); ctx.closePath(); ctx.fill();
}

module.exports = { Z, near, hump, fold, brokenJug, coldHearth, ruinedTent, frondPath, frond, rimStones, displace, glitter, waterStreaks, reeds, butterfly, blade, F, C, K, hz, ss, wob, skyMix, stopsAt, colAt, TUL, tulip, tulipCols, tulipPetal, tulipHold, petalPath };
