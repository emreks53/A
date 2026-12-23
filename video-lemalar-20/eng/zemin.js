// ZEMİN: karenin alt yarısının ortak dili (yakın kumul yüzü + çapraz ön yamaçlar + ön plan bitkileri).
// ---------------------------------------------------------------------------------------------------------------
// NEDEN: mana yazısının arkasında düz, yatay, iki paralel kenarlı koyu "şerit" OLMAZ (kullanıcı kuralı: kutu/şerit yok).
//   Koyu alan, bir kumulun gölgeli yüzüdür: üst kenarı belirgin kavisli bir sırt, alt kenarı ÇAPRAZ (S kıvrımlı) bir ön yamaç.
//   Ön yamaçlar birbirini örten tek tek tepelerdir (hump): ışığa bakan yüz açık, öbür yüz keskin bir kıvrımla gölge (S-135).
//   Önde (p≈2) ışığa bakan yarısı açık, iri yapraklı ot/bitki kümeleri köşeleri çerçeveler.
//
//   Z.spline([[x,y],...])      monoton kübik eğri → x=>y (uçlarda sabit eğimle sürer). Bütün sırt/yamaç profilleri bununla tanımlanır.
//   Z.face(ctx,o)              gölgeli yüz: {prof, x0,x1,bottom, c0,c1,c2 (tepe/orta/dip renkleri), yMid,yBot, rim:{col,w}, forms:[{pts,col,a}], ripples:{...}, t}
//   Z.hump(ctx,o)              ön yamaç: {prof, peak (tepe x), x0,x1,bottom, lit, shade, light, rs (kıvrımın ışık yanına açılması, px), cy (kıvrım boyu), rim, ripples, t}
//   Z.slopeRipples(ctx,o)      yamaca oturan, sırta paralel kıvrılan, uçları incelen dalgacıklar
//   Z.haze(ctx,o)              iki katman arasında alçak toz pusu (kenarsız): {y,h,col,a,x0,x1,t}
//   Z.tuft(ctx,o)              ot kümesi (her yaprak iki tonlu, dipte toplanır)     {x,y,s,n,h,spread,t,light,col,colLit,sway,seed,dry,haze,heads}
//   Z.reeds(ctx,o)             saz: saplar kalın ve başağa BAĞLI                     {x,y,s,n,h,t,light,col,colLit,head,seed,sway,haze}
//   Z.agave(ctx,o)             iri, etli, sivri yapraklı rozet                      {x,y,s,n,t,light,col,colLit,seed,haze}
//   Z.flower(ctx,o)            S-135 çiçeği (beş taç yaprağı iki tonlu, halka+göbek) {x,y,s,t,light,pet,petSh,ring,core,rot,stem:h,leaf,leafLit,sway,open}
//   Z.leafy(ctx,o)             oval yapraklı dal                                    {x,y,s,h,n,ang,t,light,col,colLit,stem,sway,seed,buds}
//   Z.pebbles(ctx,o)           çakıl öbeği                                          {x,y,s,n,light,col,colSh,seed}
//   Z.near(ctx,cam,p,yRef,yScr,fn,zk)  yakın katman: yatay paralaks gerçek, dikey yer ekranda tutulur (bkz. STYLE_NOTES §8)
// Hepsi deterministik; o.haze=[renk,k] bütün renkleri pusa karıştırır.
'use strict';
const C = require('./core');
const { Path2D } = require('@napi-rs/canvas');
const { mix, rgba, clamp, lerp, hash, rnd } = C;
const TAU = Math.PI * 2;
const hz = (c, o) => (o && o.haze && o.haze[1]) ? mix(c, o.haze[0], o.haze[1]) : c;
const wob = (t, P, ph = 0) => 0.72 * Math.sin(t * TAU / P + ph) + 0.28 * Math.sin(t * TAU / (P * 0.57) + ph * 1.7 + 1.3);
const mod = (a, n) => ((a % n) + n) % n;

// ---------- eğri ----------
function spline(pts) {
  const n = pts.length, X = pts.map(p => p[0]), Y = pts.map(p => p[1]);
  const d = [], m = [];
  for (let i = 0; i < n - 1; i++) d.push((Y[i + 1] - Y[i]) / (X[i + 1] - X[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const k = 3 / Math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; }
  }
  return x => {
    if (x <= X[0]) return Y[0] + m[0] * (x - X[0]);
    if (x >= X[n - 1]) return Y[n - 1] + m[n - 1] * (x - X[n - 1]);
    let i = 0; while (x > X[i + 1]) i++;
    const h = X[i + 1] - X[i], u = (x - X[i]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * Y[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * Y[i + 1] + (u3 - u2) * h * m[i + 1];
  };
}
function body(prof, x0, x1, bottom, step = 8) {
  const p = new Path2D(); p.moveTo(x0, bottom); for (let x = x0; x <= x1 + step; x += step) p.lineTo(x, prof(x)); p.lineTo(x1 + step, bottom); p.closePath(); return p;
}
// uçları incelen şerit: xs..xs+len boyunca yc(x) ekseni, yarı kalınlık th
function taper(ctx, xs, len, yc, th, lo, col, pts = 14) {
  ctx.fillStyle = col; ctx.beginPath();
  for (let k = 0; k <= pts; k++) { const u = k / pts, x = xs + u * len, y = yc(x, u) - th * Math.sin(Math.PI * u); if (k) ctx.lineTo(x, y); else ctx.moveTo(x, y); }
  for (let k = pts; k >= 0; k--) { const u = k / pts, x = xs + u * len; ctx.lineTo(x, yc(x, u) + th * lo * Math.sin(Math.PI * u)); }
  ctx.closePath(); ctx.fill();
}

// ---------- yamaca oturan dalgacıklar ----------
// {prof, x0,x1, d0,d1 (sırttan aşağı uzaklık aralığı), rows, flat (0..1: aşağıda düzleşme), flatY, t, speed, col,a, colLit,aLit, thick, len, amp, seed, persp, gap(0..1 seyreltme)}
function slopeRipples(ctx, o) {
  const rows = o.rows || 8, t = o.t || 0, x0 = o.x0, x1 = o.x1, span = x1 - x0, persp = o.persp == null ? 1.5 : o.persp, seed = o.seed || 1;
  const flat = o.flat == null ? 0.5 : o.flat, fy = o.flatY == null ? o.prof((x0 + x1) / 2) : o.flatY, gap = o.gap == null ? 0.18 : o.gap;
  for (let i = 0; i < rows; i++) {
    const v = rows === 1 ? 0 : i / (rows - 1), d = lerp(o.d0, o.d1, Math.pow(v, persp)), sc = 0.42 + 0.78 * v, fk = flat * v;
    const th = (o.thick || 5) * sc, amp = (o.amp || 6) * sc, len0 = (o.len || 340) * sc, n = Math.ceil(span / (len0 * 0.9)) + 1;
    const base = x => lerp(o.prof(x) + d, fy + d, fk);
    for (let j = 0; j < n; j++) {
      const r1 = hash(seed * 13.1 + i * 7.3 + j * 1.9), r2 = hash(seed * 3.7 + i * 2.1 + j * 5.3), r3 = hash(i * 9.7 + j * 3.1 + seed);
      if (r3 < gap) continue;
      const len = len0 * (0.55 + 0.85 * r1), xs = x0 + mod(j * len0 * 0.9 + r2 * len0 * 0.6 + (o.speed == null ? -6 : o.speed) * sc * t, span + len0) - len0 * 0.5;
      const oy = (r2 - 0.5) * 16 * sc, ph = r2 * 6.28 + t * 0.35;
      const yc = (x, u) => base(x) + oy + Math.sin(u * Math.PI * (1.2 + r1) + ph) * amp - Math.sin(Math.PI * u) * amp * 0.5;
      const xm = xs + len / 2; if (o.vis && !o.vis(xm, yc(xm, 0.5), len)) continue;
      taper(ctx, xs, len, yc, th, 0.35, rgba(o.col, (o.a == null ? 0.4 : o.a) * (0.6 + 0.4 * r3)));
      if (o.colLit) taper(ctx, xs + len * 0.03, len * 0.94, (x, u) => yc(x, u) - th * 1.02 * Math.sin(Math.PI * u), th * 0.34, 0.2, rgba(o.colLit, (o.aLit == null ? 0.5 : o.aLit) * (0.55 + 0.45 * r1)));
    }
  }
}

// ---------- yakın katman kamerası ----------
// Yatayda gerçek paralaks (p); dikeyde taban ekranda tutulur: yakınlaşma ön planı kadrajdan aşağı itmez.
// yRef: dünyadaki taban y'si, yScr: onun ekrandaki yeri; zk: yakınlaşmanın ne kadarı uygulansın (0..1). fn(q): q.toS(x,y) ekran konumu, q.toW(sx) dünya x'i
function near(ctx, cam, p, yRef, yScr, fn, zk = 0.7) {
  const zz = 1 + (cam.z - 1) * p * zk, cx = 540 + (cam.x - 540) * p;
  const q = { zz, cx, toS: (x, y) => [540 + (x - cx) * zz, yScr + (y - yRef) * zz], toW: sx => cx + (sx - 540) / zz };
  if (ctx) { ctx.save(); ctx.translate(540, yScr); ctx.scale(zz, zz); ctx.translate(-cx, -yRef); fn(q); ctx.restore(); }
  return q;
}

// ---------- gölgeli yüz (mana yazısının zemini) ----------
function face(ctx, o) {
  const x0 = o.x0 == null ? -900 : o.x0, x1 = o.x1 == null ? 2200 : o.x1, bottom = o.bottom || 2600;
  const b = body(o.prof, x0, x1, bottom);
  if (o.rim) { // sırtın ışık alan ince kenarı: kalınlığı boyunca değişir
    const w = o.rim.w || 6, f = o.rim.f || (x => Math.max(0, 0.55 + 0.45 * Math.sin(x * 0.006 + (o.rim.ph || 0))));
    ctx.fillStyle = hz(o.rim.col, o); ctx.fill(body(x => o.prof(x) - w * f(x), x0, x1, bottom));
  }
  const g = ctx.createLinearGradient(0, o.yTop, 0, o.yBot);
  g.addColorStop(0, hz(o.c0, o)); g.addColorStop(clamp((o.yMid - o.yTop) / (o.yBot - o.yTop), 0.05, 0.95), hz(o.c1, o)); g.addColorStop(1, hz(o.c2 || o.c1, o));
  ctx.fillStyle = g; ctx.fill(b);
  if (o.forms || o.ripples || o.inside) {
    ctx.save(); ctx.clip(b);
    for (const f of (o.forms || [])) { ctx.fillStyle = rgba(hz(f.col, o), f.a == null ? 0.4 : f.a); ctx.fill(f.path || body(f.prof || spline(f.pts), f.x0 == null ? x0 : f.x0, f.x1 == null ? x1 : f.x1, bottom)); }
    if (o.ripples) slopeRipples(ctx, Object.assign({ prof: o.prof, x0, x1, t: o.t || 0 }, o.ripples, { col: hz(o.ripples.col, o) }));
    if (o.inside) o.inside(ctx);
    ctx.restore();
  }
  return b;
}

// ---------- ön yamaç (tek tepe; ışık yüzü + keskin kıvrımlı gölge yüzü) ----------
function hump(ctx, o) {
  const x0 = o.x0 == null ? -900 : o.x0, x1 = o.x1 == null ? 2200 : o.x1, bottom = o.bottom || 2800, L = o.light || 1;
  const b = body(o.prof, x0, x1, bottom), px = o.peak, py = o.prof(px);
  const lit = hz(o.lit, o), sh = hz(o.shade, o);
  const g = ctx.createLinearGradient(0, py, 0, py + (o.gh || 520)); g.addColorStop(0, lit); g.addColorStop(1, hz(o.lit2 || o.lit, o));
  ctx.fillStyle = g; ctx.fill(b);
  ctx.save(); ctx.clip(b);
  // gölge yüzü: tepeden ışık yanına açılarak inen S kıvrımı
  const rs = o.rs == null ? 220 : o.rs, cy = o.cy || 560;
  const sP = new Path2D(); sP.moveTo(px, py - 40); sP.lineTo(px, py);
  sP.bezierCurveTo(px + L * rs * 0.02, py + cy * 0.22, px + L * rs * 0.62, py + cy * 0.38, px + L * rs * 0.66, py + cy * 0.62);
  sP.bezierCurveTo(px + L * rs * 0.70, py + cy * 0.86, px + L * rs * 0.86, py + cy, px + L * rs, bottom);
  sP.lineTo(px - L * 4000, bottom); sP.lineTo(px - L * 4000, py - 900); sP.lineTo(px, py - 900); sP.closePath();
  if (o.ripples) slopeRipples(ctx, Object.assign({ prof: o.prof, x0, x1, t: o.t || 0 }, o.ripples, { col: hz(o.ripples.col, o), colLit: o.ripples.colLit && hz(o.ripples.colLit, o) }));
  if (o.shade) {
    const gs = ctx.createLinearGradient(0, py, 0, py + (o.gh || 520)); gs.addColorStop(0, sh); gs.addColorStop(1, hz(o.shade2 || o.shade, o));
    ctx.fillStyle = gs; ctx.fill(sP);
    if (o.shRipples) { ctx.save(); ctx.clip(sP); slopeRipples(ctx, Object.assign({ prof: o.prof, x0, x1, t: o.t || 0 }, o.shRipples, { col: hz(o.shRipples.col, o) })); ctx.restore(); }
  }
  if (o.inside) o.inside(ctx, sP);
  ctx.restore();
  if (o.rim) { // yamacın sırtında ince ışık çizgisi (kalınlığı değişir)
    const w = o.rim.w || 4, f = o.rim.f || (x => 0.5 + 0.5 * Math.sin(x * 0.0055 + (o.rim.ph || 0)));
    const xa = o.rim.x0 == null ? x0 : o.rim.x0, xb = o.rim.x1 == null ? x1 : o.rim.x1;
    ctx.fillStyle = hz(o.rim.col, o); ctx.beginPath();
    for (let x = xa; x <= xb; x += 8) { const y = o.prof(x) - 0.8; if (x === xa) ctx.moveTo(x, y); else ctx.lineTo(x, y); }
    for (let x = xb; x >= xa; x -= 8) { const e = Math.min(1, (x - xa) / 160, (xb - x) / 160); ctx.lineTo(x, o.prof(x) + w * f(x) * Math.max(0, e)); }
    ctx.closePath(); ctx.fill();
  }
  return b;
}

// ---------- alçak toz pusu (kenarsız, yatayda dalgalı) ----------
function haze(ctx, o) {
  const x0 = o.x0 == null ? -900 : o.x0, x1 = o.x1 == null ? 2200 : o.x1, a = o.a == null ? 0.35 : o.a, h = o.h || 220, t = o.t || 0;
  const g = ctx.createLinearGradient(0, o.y - h / 2, 0, o.y + h / 2);
  g.addColorStop(0, rgba(o.col, 0)); g.addColorStop(0.5, rgba(o.col, a)); g.addColorStop(1, rgba(o.col, 0));
  ctx.fillStyle = g; ctx.fillRect(x0, o.y - h / 2, x1 - x0, h);
  for (let i = 0; i < (o.n || 0); i++) { // sürüklenen yumuşak tutamlar
    const r1 = hash(i * 3.1 + (o.seed || 1)), r2 = hash(i * 7.7 + 2), w = 300 + 380 * r1, x = x0 + mod(r2 * (x1 - x0) + (o.speed || 14) * (0.6 + r1) * (o.dir || -1) * t, x1 - x0), y = o.y + (r1 - 0.5) * h * 0.5, hh = h * (0.16 + 0.14 * r2);
    const gg = ctx.createRadialGradient(0, 0, 0, 0, 0, 1); gg.addColorStop(0, rgba(o.col, a * 0.7)); gg.addColorStop(1, rgba(o.col, 0));
    ctx.save(); ctx.translate(x, y); ctx.scale(w / 2, hh); ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(0, 0, 1, 0, TAU); ctx.fill(); ctx.restore();
  }
}

// ---------- yaprak ----------
// Eksen iki açıyla kıvrılır (a0 dip, a1 uç; dikeyden radyan), en geniş yeri dibe yakın, uç sivri; ışığa bakan yarı keskin ayrımla açık.
const BW = []; for (let i = 0; i <= 9; i++) { const u = i / 9; BW.push(Math.pow(1 - u, 0.78) * (0.55 + 2.3 * u * (1 - u))); }
function blade(ctx, x0, y0, a0, a1, len, w, col, lit, L) {
  const x1 = x0 + Math.sin(a0) * len * 0.5, y1 = y0 - Math.cos(a0) * len * 0.5, x2 = x1 + Math.sin(a1) * len * 0.5, y2 = y1 - Math.cos(a1) * len * 0.5;
  const A = [], B = [], M = [];
  for (let i = 0; i <= 9; i++) {
    const u = i / 9, q = 1 - u, x = q * q * x0 + 2 * u * q * x1 + u * u * x2, y = q * q * y0 + 2 * u * q * y1 + u * u * y2;
    let tx = 2 * q * (x1 - x0) + 2 * u * (x2 - x1), ty = 2 * q * (y1 - y0) + 2 * u * (y2 - y1); const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
    const k = w * BW[i], nx = -ty * k, ny = tx * k; // sağ normal
    A.push([x + nx * L, y + ny * L]); B.push([x - nx * L, y - ny * L]); M.push([x, y]);
  }
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(A[0][0], A[0][1]); for (let i = 1; i <= 9; i++) ctx.lineTo(A[i][0], A[i][1]); for (let i = 9; i >= 0; i--) ctx.lineTo(B[i][0], B[i][1]); ctx.closePath(); ctx.fill();
  ctx.fillStyle = lit; ctx.beginPath(); ctx.moveTo(M[0][0], M[0][1]); for (let i = 0; i <= 9; i++) ctx.lineTo(A[i][0], A[i][1]); for (let i = 9; i >= 1; i--) ctx.lineTo(M[i][0], M[i][1]); ctx.closePath(); ctx.fill();
  return [x2, y2, a1];
}

// ---------- ot kümesi ----------
function tuft(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, n = Math.max(3, Math.round((o.n || 9) * 1.15)), H = o.h || 60, sp = o.spread || 34, seed = o.seed || 1, sw = o.sway == null ? 1 : o.sway, dry = o.dry || 0;
  const col = hz(mix(o.col || '#3E8A4F', '#B8A06A', dry), o), lit = hz(mix(o.colLit || '#6DB066', '#DCC58C', dry), o);
  const r = rnd(seed * 613 + 1), bl = [];
  for (let i = 0; i < n; i++) {
    const u = n === 1 ? 0 : (i / (n - 1)) * 2 - 1, j = (r() - 0.5) * 0.34, au = Math.abs(u), back = r() < 0.42;
    bl.push({ bx: u * sp * 0.13 + (r() - 0.5) * 3, by: (r() - 0.35) * 2.4, a0: (u + j) * 0.42, a1: (u + j) * (1.05 + 0.35 * r()), len: H * (1.16 - 0.42 * au * au) * (0.62 + r() * 0.48) * (back ? 0.86 : 1), w: (2.1 + r() * 1.5) * (back ? 0.9 : 1), ph: r() * TAU, P: 1.8 + r() * 2.2, back, tone: r() });
  }
  bl.sort((a, b) => (a.back === b.back ? b.len - a.len : (a.back ? -1 : 1)));
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  if (o.shadow !== false) { ctx.fillStyle = rgba(mix(col, '#1a1020', 0.55), 0.22); ctx.beginPath(); ctx.ellipse(-L * sp * 0.2, 1.5, sp * 0.42, 3.2, 0, 0, TAU); ctx.fill(); }
  for (const b of bl) {
    const k = wob(t, b.P, b.ph) * 0.05 * sw;
    const c1 = mix(col, lit, b.back ? 0.05 : 0.12 * b.tone), c2 = b.back ? mix(col, lit, 0.45 + 0.2 * b.tone) : mix(lit, '#ffffff', 0.05 * b.tone);
    const tip = blade(ctx, b.bx, b.by, b.a0 + k * 0.4, b.a1 + k * 1.6, b.len, b.w, c1, c2, L);
    if (o.heads && hash(seed * 7.7 + b.ph) < o.heads) { ctx.save(); ctx.translate(tip[0], tip[1]); ctx.rotate(tip[2]); ctx.fillStyle = hz(o.headCol || '#D9BE86', o); for (let q = 0; q < 5; q++) { ctx.beginPath(); ctx.ellipse((q % 2 ? 1 : -1) * 1.5, 3 + q * 2.8, 1.5, 2.6, (q % 2 ? 0.5 : -0.5), 0, TAU); ctx.fill(); } ctx.restore(); }
  }
  ctx.restore();
}

// ---------- saz ----------
function reeds(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, n = o.n || 9, H = o.h || 120, seed = o.seed || 1, sw = o.sway == null ? 1 : o.sway;
  const col = hz(o.col || '#4F7F4A', o), lit = hz(o.colLit || '#86AE66', o), hd = hz(o.head || '#8A6240', o), hdL = mix(hd, lit === col ? hd : '#E9C79A', lit === col ? 0 : 0.35);
  const r = rnd(seed * 811 + 7), bl = [];
  for (let i = 0; i < n; i++) { const u = n === 1 ? 0 : (i / (n - 1)) * 2 - 1, j = (r() - 0.5) * 0.3; const head = r() < 0.38; bl.push({ bx: u * 9 + (r() - 0.5) * 3, a0: (u + j) * (head ? 0.14 : 0.3), a1: (u + j) * (head ? 0.3 : 0.85), len: H * (head ? 0.92 + r() * 0.22 : 0.5 + r() * 0.42), w: 1.9 + r() * 1.1, ph: r() * TAU, P: 2.2 + r() * 1.8, head }); }
  bl.sort((a, b) => (a.head === b.head ? b.len - a.len : (a.head ? -1 : 1)));
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s); ctx.lineCap = 'round';
  for (const b of bl) {
    const k = wob(t, b.P, b.ph) * 0.045 * sw, a0 = b.a0 + k * 0.5, a1 = b.a1 + k * 1.5;
    if (!b.head) { blade(ctx, b.bx, 0, a0, a1, b.len, b.w, col, lit, L); continue; }
    const x1 = b.bx + Math.sin(a0) * b.len * 0.5, y1 = -Math.cos(a0) * b.len * 0.5, x2 = x1 + Math.sin(a1) * b.len * 0.5, y2 = y1 - Math.cos(a1) * b.len * 0.5;
    ctx.strokeStyle = mix(col, lit, 0.62); ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(b.bx, 0); ctx.quadraticCurveTo(x1, y1, x2, y2); ctx.stroke();
    ctx.save(); ctx.translate(x2, y2); ctx.rotate(a1); // başak sapın üstünde; ucunda ince diken
    ctx.lineWidth = 1.3; ctx.beginPath(); ctx.moveTo(0, 2); ctx.lineTo(0, -11); ctx.stroke();
    ctx.fillStyle = hd; ctx.beginPath(); ctx.moveTo(-3, 12); ctx.bezierCurveTo(-3.6, 4, -3.4, -4, 0, -5.5); ctx.bezierCurveTo(3.4, -4, 3.6, 4, 3, 12); ctx.quadraticCurveTo(0, 14.5, -3, 12); ctx.fill();
    ctx.fillStyle = hdL; ctx.beginPath(); ctx.moveTo(0, 13); ctx.lineTo(0, -5.5); if (L > 0) { ctx.bezierCurveTo(3.4, -4, 3.6, 4, 3, 12); } else { ctx.bezierCurveTo(-3.4, -4, -3.6, 4, -3, 12); } ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  ctx.restore();
}

// ---------- agave: iri, etli, sivri yapraklı rozet ----------
function agave(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, n = o.n || 11, seed = o.seed || 1;
  const col = hz(o.col || '#3F7F6A', o), lit = hz(o.colLit || '#7DB894', o);
  const r = rnd(seed * 419 + 3), bl = [];
  for (let i = 0; i < n; i++) { const u = (i / (n - 1)) * 2 - 1, back = i % 2 === 1; bl.push({ u, back, a0: u * (back ? 0.75 : 1.02), a1: u * (back ? 0.62 : 0.86) - u * 0.1, len: (back ? 74 : 62) * (0.86 + r() * 0.24) * (1 - 0.12 * Math.abs(u)), w: 8.2 * (0.9 + 0.2 * r()), ph: r() * 6 }); }
  bl.sort((a, b) => (a.back === b.back ? Math.abs(b.u) - Math.abs(a.u) : (a.back ? -1 : 1)));
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  ctx.fillStyle = rgba(mix(col, '#1a1020', 0.6), 0.25); ctx.beginPath(); ctx.ellipse(-L * 14, 2, 52, 6, 0, 0, TAU); ctx.fill();
  for (const b of bl) { const k = wob(t, 3.6, b.ph) * 0.012 * (o.sway == null ? 1 : o.sway); blade(ctx, b.u * 7, 0, b.a0 + k, b.a1 + k * 2, b.len, b.w, b.back ? mix(col, '#20303a', 0.16) : col, b.back ? mix(lit, col, 0.35) : lit, L); }
  ctx.restore();
}

// ---------- S-135 çiçeği ----------
function petal5(ctx, x, y, R, rot, o) {
  const L = o.light || 1, pet = hz(o.pet || '#FFFFFF', o), sh = hz(o.petSh || '#E6DAE2', o), op = o.open == null ? 1 : o.open;
  ctx.save(); ctx.translate(x, y);
  for (let i = 0; i < 5; i++) {
    ctx.save(); ctx.rotate(rot + i * TAU / 5); ctx.scale(0.35 + 0.65 * op, 1);
    const half = sg => { ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(sg * R * 0.34, -R * 0.22, sg * R * 0.56, -R * 0.78, 0, -R * (0.72 + 0.28 * op)); ctx.closePath(); ctx.fill(); };
    ctx.fillStyle = pet; half(1); half(-1);
    const a = rot + i * TAU / 5; ctx.fillStyle = sh; half(Math.cos(a) * L > 0 ? -1 : 1); // gölge yarısı ışığın ters yanında
    ctx.restore();
  }
  ctx.fillStyle = hz(o.ring || '#F09CB0', o); ctx.beginPath(); ctx.arc(0, 0, R * 0.27, 0, TAU); ctx.fill();
  ctx.fillStyle = hz(o.core || '#F2A81D', o); ctx.beginPath(); ctx.arc(0, 0, R * 0.16, 0, TAU); ctx.fill();
  ctx.fillStyle = hz('#FFD35E', o); ctx.beginPath(); ctx.arc(L * R * 0.05, -R * 0.05, R * 0.07, 0, TAU); ctx.fill();
  ctx.restore();
}
function ovalLeaf(ctx, x, y, ang, len, wid, col, lit, L) { // ang: dikeyden açı; ovalin ışığa bakan yarısı açık
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
  const half = sg => { ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(sg * wid, -len * 0.28, sg * wid * 0.82, -len * 0.74, 0, -len); ctx.closePath(); ctx.fill(); };
  ctx.fillStyle = col; half(1); half(-1); ctx.fillStyle = lit; half((Math.cos(ang) >= 0 ? 1 : -1) * L); ctx.restore();
}
function flower(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, h = o.stem == null ? 90 : o.stem, sd = o.seed || 1, sw = o.sway == null ? 1 : o.sway;
  const a = wob(t, 2.6 + hash(sd) * 1.4, sd * 2.1) * 0.035 * sw + (o.lean || 0), col = hz(o.leaf || '#2E8B4F', o), lit = hz(o.leafLit || '#63B36A', o);
  const tx = Math.sin(a) * h, ty = -Math.cos(a) * h;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  ctx.strokeStyle = mix(col, lit, 0.35); ctx.lineWidth = 3.2; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(tx * 0.2, ty * 0.55, tx, ty); ctx.stroke();
  if (h > 24) for (const [f, sg] of [[0.18, -1], [0.34, 1], [0.55, -1]]) ovalLeaf(ctx, tx * f * f, ty * f, sg * (0.95 - 0.25 * f) + a, h * 0.42 * (1.1 - 0.4 * f), h * 0.12, col, lit, L);
  petal5(ctx, tx, ty, o.r || 26, (o.rot || 0) + a, o);
  ctx.restore();
}
// Oval yapraklı dal (S-135 örneğindeki sarmaşık dal): gövde boyunca karşılıklı yapraklar, ucunda tomurcuk
function leafy(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, H = o.h || 150, n = o.n || 6, sd = o.seed || 1, sw = o.sway == null ? 1 : o.sway;
  const col = hz(o.col || '#1F7F40', o), lit = hz(o.colLit || '#48B060', o), stem = hz(o.stem || '#4E9E58', o), a0 = o.ang || 0, k = wob(t, 3 + hash(sd) * 1.5, sd) * 0.03 * sw;
  const P = u => { const a = a0 + k * u * 1.4 + (o.curl || 0.25) * u * u * (a0 >= 0 ? 1 : -1); return [Math.sin(a) * H * u, -Math.cos(a) * H * u, a]; };
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  ctx.strokeStyle = stem; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 0); for (let i = 1; i <= 12; i++) { const p = P(i / 12); ctx.lineTo(p[0], p[1]); } ctx.stroke();
  for (let i = 0; i < n; i++) { const u = (i + 0.7) / n, p = P(u * 0.94), sg = i % 2 ? 1 : -1, l = (o.lw || 46) * (1.12 - 0.5 * u) * (0.9 + 0.2 * hash(sd * 3 + i)); ovalLeaf(ctx, p[0], p[1], p[2] + sg * (0.95 - 0.2 * u) + wob(t, 2.2 + hash(i + sd), i * 1.3) * 0.04 * sw, l, l * 0.3, col, lit, L); }
  const e = P(1);
  if (o.bud) { const R = 9; ctx.save(); ctx.translate(e[0], e[1]); ctx.rotate(e[2]); ctx.fillStyle = hz(o.bud, o); ctx.beginPath(); ctx.moveTo(0, 3); ctx.bezierCurveTo(R, 0, R * 0.8, -R * 1.5, 0, -R * 2.3); ctx.bezierCurveTo(-R * 0.8, -R * 1.5, -R, 0, 0, 3); ctx.fill(); ctx.restore(); } else ovalLeaf(ctx, e[0], e[1], e[2], (o.lw || 46) * 0.62, (o.lw || 46) * 0.19, col, lit, L);
  ctx.restore();
}
// ---------- çakıl öbeği ----------
function pebbles(ctx, o) {
  const s = o.s || 1, L = o.light || 1, r = rnd((o.seed || 1) * 77 + 5), col = hz(o.col || '#C99470', o), sh = hz(o.colSh || '#93603F', o);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // taşlar birbirine binmez: her yeni taş, yerleşmişlerden (iki yarı en + pay) kadar uzağa dışa doğru itilir; arkadaki önce çizilir
  const list = []; let net = 0;   // net: iki yana dengeli dağılım (tek yöne dizi olmaz)
  for (let i = 0; i < (o.n || 4); i++) {
    const w = i === 0 ? 34 : 9 + r() * 15, h = w * (0.48 + r() * 0.16), q0 = r() < 0.5 ? -1 : 1, sg = Math.abs(net + q0) > 1 ? -q0 : q0; if (i) net += sg; let x = i === 0 ? 0 : sg * (18 + r() * 26); const y = i === 0 ? 0 : -2 + r() * 11;
    for (let g = 0; g < 8; g++) { const hit = list.find(q => Math.abs(q.x - x) < (q.w + w) / 2 + 4); if (!hit) break; x = hit.x + sg * ((hit.w + w) / 2 + 4.5); }
    list.push({ w, h, x, y });
  }
  list.sort((a, b) => a.y - b.y);
  for (const { w, h, x, y } of list) {
    const p = new Path2D(); p.moveTo(x - w / 2, y); p.bezierCurveTo(x - w * 0.52, y - h * 0.62, x - w * 0.28, y - h, x + w * 0.02, y - h); p.bezierCurveTo(x + w * 0.34, y - h * 0.98, x + w * 0.52, y - h * 0.5, x + w / 2, y); p.quadraticCurveTo(x, y + h * 0.16, x - w / 2, y); p.closePath();
    ctx.fillStyle = rgba(sh, 0.35); ctx.beginPath(); ctx.ellipse(x - L * w * 0.18, y + 1.5, w * 0.62, h * 0.18, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = sh; ctx.fill(p); ctx.save(); ctx.clip(p); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x - L * w * 0.06, y - h * 1.2); ctx.quadraticCurveTo(x - L * w * 0.02, y - h * 0.5, x + L * w * 0.16, y + h * 0.3); ctx.lineTo(x + L * w, y + h * 0.3); ctx.lineTo(x + L * w, y - h * 1.2); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  ctx.restore();
}

module.exports = { near, spline, body, taper, slopeRipples, face, hump, haze, blade, tuft, reeds, agave, flower, petal5, ovalLeaf, leafy, pebbles, wob, mod };
