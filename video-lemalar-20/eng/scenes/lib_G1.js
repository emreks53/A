// lib_G1: S02–S04 ortak öğeleri. Kum saati ÜÇ SAHNEDE BİREBİR AYNI NESNE (tek fonksiyon: hourglass).
// ---------------------------------------------------------------------------------------------------------------
// hourglass(ctx, o)
//   o.x, o.y   taban ortası (dünya; ayak tabanı)          o.s  ölçek (yerel boy 300 birim)
//   o.rot      dönme (rad, merkez etrafında; S04'te 0→−π)  o.lift  merkezin ek yükselmesi (yerel birim; groundContact(rot).h − HULL_REST ile en alt nokta zeminde)
//   o.fA, o.fB üst (yerel -y) / alt hazne kum doluluğu (hazne kapasitesinin 0..1'i)
//   o.crater   üst haznede akıştan oluşan çukur derinliği (0..1, kum yüzeyi → boyun)   o.cone  alt yığın tepe yüksekliği (0..1)
//   o.stream   akış kalınlığı 0..1 (0 = akmıyor)      o.t  saniye (akış/tane döngüsü)
//   o.grain    {k:0..1 kopma, y: boyundan aşağı yol (yerel)} tek tane (S02)
//   o.pal      ışık paleti (HG_PAL.night | warm | dawn ya da karışım: mixPal)
//   o.light    +1 ışık sağdan, -1 soldan (yerel değil DÜNYA; dönerken gölge yüzü dünyaya göre kalır)
// Yerçekimi DÜNYAYA göre: dönerken kum, haznenin dünyada alt kalan yanına yaslanır (alan korunur).
// ---------------------------------------------------------------------------------------------------------------
'use strict';
const C = require('../core');
const { Path2D } = C;
const { mix, rgba, clamp, lerp, hash } = C;
const Z = require('../zemin');
const TAU = Math.PI * 2;

// ---- geometri (yerel birim; taban y=0, yukarı negatif) ----
const G = {
  H: 300, cy: -150,
  gTop: -262, gBot: -38,      // cam uçları (yaka içinde)
  Hb: 112,                    // bir haznenin boyu (boyundan yakaya)
  R: 61, neck: 3.4,           // hazne en geniş yarı genişliği, boyun yarı genişliği
  postX: 78,                  // yan direklerin ekseni (ayak topuzları ve tepelikler de aynı eksende: tek çerçeve)
  seat: 29, plinth: 7,        // direğin oturduğu pervaz yüzü (tabandan) ve kare kaide/başlık yüksekliği
};
// hazne yarı genişliği: u = boyundan uzaklık / Hb (0 boyun → 1 yaka)
function bulbW(u) {
  u = clamp(u);
  const um = 0.6;
  let g;
  if (u <= um) { const v = u / um; g = Math.pow(Math.sin(v * Math.PI / 2), 1.55); }
  else { const v = (u - um) / (1 - um); g = 1 - 0.25 * v * v; }
  return G.neck + (G.R - G.neck) * g;
}
// bir haznenin poligonu (yerel). sgn=-1 üst hazne (y < cy), +1 alt
const BULB = {};
function bulbPoly(sgn) {
  const k = sgn < 0 ? 'A' : 'B'; if (BULB[k]) return BULB[k];
  const N = 46, pts = [];
  for (let i = 0; i <= N; i++) { const u = i / N; pts.push([-bulbW(u), G.cy + sgn * u * G.Hb]); }
  for (let i = N; i >= 0; i--) { const u = i / N; pts.push([bulbW(u), G.cy + sgn * u * G.Hb]); }
  BULB[k] = pts; return pts;
}
function polyArea(p) { let a = 0; for (let i = 0; i < p.length; i++) { const [x1, y1] = p[i], [x2, y2] = p[(i + 1) % p.length]; a += x1 * y2 - x2 * y1; } return Math.abs(a) / 2; }
const BULB_AREA = polyArea(bulbPoly(-1));
function pathOf(pts) { const p = new Path2D(); p.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) p.lineTo(pts[i][0], pts[i][1]); p.closePath(); return p; }
// bütün cam (iki hazne + boyun) tek yol
let GLASS = null;
function glassPath() {
  if (GLASS) return GLASS;
  const N = 46, L = [], Rr = [];
  for (let i = N; i >= 0; i--) { const u = i / N; L.push([-bulbW(u), G.cy - u * G.Hb]); Rr.push([bulbW(u), G.cy - u * G.Hb]); }
  for (let i = 1; i <= N; i++) { const u = i / N; L.push([-bulbW(u), G.cy + u * G.Hb]); Rr.push([bulbW(u), G.cy + u * G.Hb]); }
  GLASS = { pts: L.concat(Rr.reverse()), L, R: Rr };
  GLASS.path = pathOf(GLASS.pts);
  return GLASS;
}

// ---- kum bölgesi: yerçekimi çerçevesinde (s: yatay dünya ekseni, h: yukarı) yüzey eğrisinin altı ----
// sütun örneklemesiyle alan (poligon ∩ {h ≤ surf(s)})
function rot2(x, y, c, s) { return [x * c - y * s, x * s + y * c]; }
function regionArea(polyG, surf) {
  let xmin = 1e9, xmax = -1e9; for (const [x] of polyG) { xmin = Math.min(xmin, x); xmax = Math.max(xmax, x); }
  const n = 90, dx = (xmax - xmin) / n; let A = 0;
  for (let i = 0; i < n; i++) {
    const x = xmin + (i + 0.5) * dx; const ys = [];
    for (let j = 0; j < polyG.length; j++) { const [x1, y1] = polyG[j], [x2, y2] = polyG[(j + 1) % polyG.length]; if ((x1 - x) * (x2 - x) < 0) ys.push(y1 + (y2 - y1) * (x - x1) / (x2 - x1)); }
    ys.sort((a, b) => a - b); const sv = surf(x);
    for (let k = 0; k + 1 < ys.length; k += 2) { const a = ys[k], b = ys[k + 1]; // h = -y (yukarı +): kum h ≤ sv ⇔ y ≥ -sv
      const lo = Math.max(a, -sv); if (b > lo) A += (b - lo) * dx; }
  }
  return A;
}
// f doluluk için seviye (bisection). shape(s) yüzeye eklenen biçim (+ tümsek / − çukur)
function solveLevel(polyG, f, shape) {
  if (f <= 0.0005) return null;
  let ymin = 1e9, ymax = -1e9; for (const [, y] of polyG) { ymin = Math.min(ymin, y); ymax = Math.max(ymax, y); }
  let lo = -ymax - 400, hi = -ymin + 400; const target = f * BULB_AREA;
  for (let it = 0; it < 26; it++) { const m = (lo + hi) / 2; const A = regionArea(polyG, x => m + shape(x)); if (A < target) lo = m; else hi = m; }
  return (lo + hi) / 2;
}

// ---- ışık paletleri ----
const HG_PAL = {
  // serin gece: ay ışığı sağdan (soğuk), ateşten çok zayıf sıcak yansıma
  night: {
    b0: '#17141E', b1: '#3A2E36', b2: '#6C5650', b3: '#9C8470', spec: '#EDE6DA', rib: '#A08C7C',
    glass: '#A3B6D8', glassA: 0.08, glassEdge: 0.18, hi: '#E8EEF8', hiA: 0.55,
    sand0: '#3E3648', sand1: '#6E6072', sandRim: '#A8989E', grain: '#FFE2AE',
  },
  // sıcak ateş ışığı (sağdan, alçaktan)
  warm: {
    b0: '#4A2E22', b1: '#8A5A30', b2: '#D29A4C', b3: '#F2C477', spec: '#FFF0C8', rib: '#E8B868',
    glass: '#FFD9A6', glassA: 0.12, glassEdge: 0.24, hi: '#FFF4DE', hiA: 0.7,
    sand0: '#B8733F', sand1: '#E9AE6B', sandRim: '#FFD7A0', grain: '#FFE7B8',
  },
  // şafak: pastel, ışık sağdan alçak güneş
  dawn: {
    b0: '#6E4E4A', b1: '#A2774F', b2: '#D3A465', b3: '#F0CC8C', spec: '#FFF4DC', rib: '#E9C487',
    glass: '#B49AAE', glassA: 0.08, glassEdge: 0.42, hi: '#FFFFFF', hiA: 0.8,
    sand0: '#C58C6C', sand1: '#EDC096', sandRim: '#FFE6C4', grain: '#FFF0D6',
  },
};
function mixV(a, b, k) { if (typeof a === 'number') return lerp(a, b, k); if (Array.isArray(a)) return a.map((v, i) => mixV(v, b[i], k)); if (typeof a === 'string' && a[0] === '#') return mix(a, b, k); return k < 0.5 ? a : b; }
function mixPal(a, b, k) { const o = {}; for (const key in a) o[key] = mixV(a[key], b[key], k); return o; }

// ---- parçalar ----
// tornalanmış direk profili: v 0..1 (alt → üst), yarıçap
function postR(v) {
  const d = Math.min(v, 1 - v) * 230; // uçtan uzaklık (yerel birim, simetrik)
  const st = (a, w) => C.ss((a - d) / w + 0.5);   // d < a iken 1 (yumuşak basamak)
  let r = 5.0 + 0.9 * Math.exp(-(((d - 58) / 30) ** 2));       // hafif armut şişkinliği
  r += 4.4 * st(7, 1.4) + 1.6 * st(13, 3);                    // uç yakası + kısa koni
  r += 2.6 * Math.exp(-(((d - 21) / 3.6) ** 2));               // halka
  r += 2.4 * Math.exp(-(((d - 110) / 4.2) ** 2));              // orta boncuk
  return r;
}
function postPath(x, y0, y1) {
  const N = 240, p = new Path2D(), L = [], Rr = [];
  for (let i = 0; i <= N; i++) { const v = i / N, y = lerp(y0, y1, v), r = postR(v); L.push([x - r, y]); Rr.push([x + r, y]); }
  p.moveTo(L[0][0], L[0][1]); for (const q of L) p.lineTo(q[0], q[1]); for (let i = Rr.length - 1; i >= 0; i--) p.lineTo(Rr[i][0], Rr[i][1]); p.closePath();
  return p;
}
// silindir gibi yatay tonlama: sol gölge, orta, sağ ışık, ince parlak şerit (Ld: yerel ışık yönü ±1)
function cylShade(ctx, path, xc, hw, pal, Ld, y0, y1) {
  ctx.save(); ctx.clip(path);
  const X = (f) => xc + Ld * f * hw; // f: -1 gölge kenarı → +1 ışık kenarı
  const band = (a, b, col) => { ctx.fillStyle = col; ctx.fillRect(Math.min(X(a), X(b)), y0, Math.abs(X(b) - X(a)), y1 - y0); };
  band(-1.4, 1.4, pal.b1);
  band(-1.4, -0.4, pal.b0);
  band(-1.4, -0.86, mix(pal.b0, pal.b1, 0.45));   // gölge kenarında hafif yansıma
  band(0.14, 1.4, pal.b2);
  band(0.42, 0.66, pal.b3);
  band(0.5, 0.58, rgba(pal.spec, 0.95));
  band(0.9, 1.4, mix(pal.b2, pal.b1, 0.55));       // ışık kenarında koyu çevre yansıması
  ctx.restore();
}
// başlık (kapak): alt kapak yerel y (taban tarafı); mir=true → üst kapak (cy'ye göre ayna)
function capParts(mir) {
  const Y = y => mir ? (2 * G.cy - y) : y;
  // [y_alt, y_üst, yarıGenişlik, köşe]
  return [
    [-9, -22, 97, 5],    // geniş taban levhası
    [-22, -29, 93, 2.5], // pervaz (direklerin kaidesi bunun üstüne tam oturur)
    [-29, -38, 61, 2],   // camı tutan yaka (iki kaidenin arasında)
  ].map(([a, b, hw, r]) => ({ y0: Math.min(Y(a), Y(b)), y1: Math.max(Y(a), Y(b)), hw, r, edgeTop: mir ? Y(a) : Y(b) }));
}

// ---- ANA ÇİZİM ----
function hourglass(ctx, o) {
  const s = o.s || 1, rot = o.rot || 0, pal = o.pal || HG_PAL.night, Lw = o.light == null ? 1 : o.light;
  const t = o.t || 0;
  // yerel ışık yönü: dünya ışığı (Lw) dönmüş çerçevede; yatay bileşen cos(rot) ile işaret değiştirir
  // ışığa bakan yan: yerel +x'in dünyadaki yönü (cos, sin) · ışık (Lw·0.8, −0.6). Geçişte iki gölgeleme harmanlanır (sıçrama yok).
  const dotL = Lw * 0.8 * Math.cos(rot) - 0.6 * Math.sin(rot);
  const wP = C.ss((dotL + 0.18) / 0.36);
  const Ld = wP >= 0.5 ? 1 : -1;
  const both = (fn) => { if (wP >= 0.999) fn(1, 1); else if (wP <= 0.001) fn(-1, 1); else { fn(-1, 1); fn(1, wP); } };
  ctx.save();
  ctx.translate(o.x, o.y); ctx.scale(s, s);
  // dönme merkezi: (0, cy); lift: merkezi yukarı kaldır
  ctx.translate(0, G.cy - (o.lift || 0)); ctx.rotate(rot); ctx.translate(0, -G.cy);

  const gp = glassPath();
  // 2) camın arka yüzü (hafif renk)
  ctx.fillStyle = rgba(pal.glass, pal.glassA); ctx.fill(gp.path);

  // 3) kum (dünya yerçekimiyle)
  const cr = Math.cos(rot), sr = Math.sin(rot);
  // yerel → yerçekimi çerçevesi (dünya yönleri): döndürme matrisi rot
  const toG = ([x, y]) => { const yy = y - G.cy; const [a, b] = rot2(x, yy, cr, sr); return [a, b]; };
  const fromG = ([a, b]) => { const [x, yy] = rot2(a, b, cr, -sr); return [x, yy + G.cy]; };
  const sandBulb = (sgn, f, shape, topLit) => {
    if (f <= 0.0005) return null;
    const poly = bulbPoly(sgn).map(toG);
    const lvl = solveLevel(poly, f, shape);
    if (lvl == null) return null;
    const N = 80, xs0 = -140, xs1 = 140; const up = [];
    for (let i = 0; i <= N; i++) { const a = lerp(xs0, xs1, i / N); up.push([a, -(lvl + shape(a))]); }
    const reg = new Path2D(); const P0 = fromG(up[0]); reg.moveTo(P0[0], P0[1]);
    for (const q of up) { const P = fromG(q); reg.lineTo(P[0], P[1]); }
    for (const q of [[xs1, 400], [xs0, 400]]) { const P = fromG(q); reg.lineTo(P[0], P[1]); }
    reg.closePath();
    const bp = pathOf(bulbPoly(sgn));
    ctx.save(); ctx.clip(bp); ctx.clip(reg);
    // gövde: gölge tonu, ışık yanı açık (dünya düşey ayrımı), yüzeyde ince ışık kenarı
    ctx.fillStyle = pal.sand0; ctx.fillRect(-160, -420, 320, 560);
    const split = new Path2D(); { const q = [[Lw * -6, -400], [Lw * -6, 400], [Lw * 200, 400], [Lw * 200, -400]].map(fromG); split.moveTo(q[0][0], q[0][1]); for (const v of q) split.lineTo(v[0], v[1]); split.closePath(); }
    ctx.fillStyle = pal.sand1; ctx.fill(split);
    // yüzey kenarı (ince açık bant)
    const rim = new Path2D(); { const a0 = fromG(up[0]); rim.moveTo(a0[0], a0[1]); for (const q of up) { const P = fromG(q); rim.lineTo(P[0], P[1]); } for (let i = up.length - 1; i >= 0; i--) { const q = up[i]; const P = fromG([q[0], q[1] + 3.2]); rim.lineTo(P[0], P[1]); } rim.closePath(); }
    ctx.fillStyle = rgba(pal.sandRim, topLit); ctx.fill(rim);
    ctx.restore();
    return lvl;
  };
  const fA = clamp(o.fA || 0), fB = clamp(o.fB || 0);
  const crater = clamp(o.crater || 0), cone = clamp(o.cone || 0);
  const wUp = C.clamp(1 - Math.abs(sr) * 7);   // dikken 1; dönerken biçimler (huni/koni) yumuşakça düzleşir
  const upright = wUp > 0.6;           // akış yalnız dike yakınken (±3°); eğimde incelerek söner
  const upK = C.ss((wUp - 0.6) / 0.38);
  // üst hazne: dik durumda boyun üstünde çukur (huni); alt hazne: akış altında yığın (koni)
  const slope = 0.62;
  const craterShape = (d) => (a) => { const r = 18; return -Math.max(0, d - (Math.sqrt(a * a + r * r) - r) * slope - r * slope * 0.0); };
  const coneShape = (hgt) => (a) => { const r = 24; return Math.max(0, hgt - (Math.sqrt(a * a + r * r) - r) * slope); };
  // dik değilken biçim yok (düz seviye)
  const upIsA = cr > 0; // dünyada üstte kalan hazne A mı?
  const shapeFor = (isTopWorld) => {
    if (wUp <= 0) return () => 0;
    return isTopWorld ? craterShape(crater * 70 * wUp) : coneShape(cone * 44 * wUp);
  };
  const lvA = sandBulb(-1, fA, shapeFor(upIsA), 0.75);
  const lvB = sandBulb(+1, fB, shapeFor(!upIsA), 0.75);

  // 4) akış (yalnız dik): boyundan alt kum yüzeyine
  const st = clamp(o.stream || 0) * upK;
  if (upright && st > 0.002) {
    const dn = cr > 0 ? 1 : -1;   // dünyada aşağı = yerel +y (dik) ya da -y (ters)
    // alt yüzeyin boyun altındaki yüksekliği (yerçekimi çerçevesi): lvB/lvA
    const lvBot = dn > 0 ? lvB : lvA;
    const coneTopH = lvBot == null ? -G.Hb + 2 : (lvBot + (shapeFor(false)(0)));
    const yEnd = Math.max(4, -coneTopH);          // dünya-aşağı (G çerçevesi y)
    const w = 0.7 + 1.5 * st;
    const A = fromG([0, 2]), B = fromG([0, yEnd]);
    const ya = Math.min(A[1], B[1]), L = Math.abs(B[1] - A[1]);
    ctx.fillStyle = rgba(pal.sand1, 0.92); ctx.fillRect(-w, ya, 2 * w, L);
    ctx.fillStyle = rgba(pal.sandRim, 0.55); ctx.fillRect(Ld > 0 ? 0 : -w * 0.6, ya, w * 0.6, L);
    // akışta inen taneler ve yığın tepesinde sıçrayanlar
    ctx.fillStyle = rgba(pal.sandRim, 0.85);
    for (let i = 0; i < 9; i++) { const ph = ((t * (2.4 + hash(i) * 0.8) + hash(i * 3.3)) % 1); const yy = A[1] + dn * ph * L; ctx.fillRect(-w - 0.6 + Math.sin(i * 5.1) * 0.6, yy, 1.4, 2.2); }
    for (let i = 0; i < 5; i++) { const ph = ((t * 1.9 + hash(i * 7.1)) % 1); const dx = (hash(i * 2.2) - 0.5) * 14 * ph; const hy = Math.sin(Math.PI * ph) * 4 * st; const P = fromG([dx, yEnd - hy]); ctx.fillStyle = rgba(pal.sand1, 0.8 * (1 - ph) * Math.min(1, st * 3)); ctx.beginPath(); ctx.arc(P[0], P[1], 1.1, 0, TAU); ctx.fill(); }
  }
  // 5) tek tane (S02): boyunda asılı → kopar → ağır çekimde süzülür
  if (o.grain) {
    const g = o.grain; const P = fromG([0, 1.5 + (g.y || 0)]);
    const k = clamp(g.k == null ? 1 : g.k);
    const gr = 2.6;
    // tane ay ışığını yakalar: küçük yumuşak parıltı + iki tonlu tane (ışık yanı açık). Yukarıdan/aşağıdan ışık huzmesi yok.
    const gg = ctx.createRadialGradient(P[0], P[1], 0, P[0], P[1], gr * 4);
    gg.addColorStop(0, rgba(pal.grain, 0.4 * (0.4 + 0.6 * k))); gg.addColorStop(1, rgba(pal.grain, 0));
    ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(P[0], P[1], gr * 4, 0, TAU); ctx.fill();
    ctx.fillStyle = mix(pal.grain, pal.sand1, 0.45); ctx.beginPath(); ctx.arc(P[0], P[1], gr, 0, TAU); ctx.fill();
    ctx.fillStyle = pal.grain; ctx.beginPath(); ctx.arc(P[0] + 0.5 * Lw * Math.cos(rot), P[1] - 0.5, gr * 0.7, 0, TAU); ctx.fill();
  }

  // 6) camın ön yüzü: kalınlık bandı + parlak çizgiler
  ctx.save(); ctx.clip(gp.path);
  ctx.strokeStyle = rgba(pal.glass, pal.glassEdge); ctx.lineWidth = 7; ctx.stroke(gp.path);
  ctx.strokeStyle = rgba(pal.hi, 0.22); ctx.lineWidth = 2; ctx.stroke(gp.path);
  ctx.restore();
  // parlak uzun çizgi: her haznenin ışık yanında, kontur boyunca içeride
  const hiLine = (sgn, side, u0, u1, inset, wdt, a) => {
    const N = 24, P = [], Q = [];
    for (let i = 0; i <= N; i++) { const u = lerp(u0, u1, i / N); const w = bulbW(u) - inset; const y = G.cy + sgn * u * G.Hb; const tap = Math.sin(Math.PI * i / N); P.push([side * w, y]); Q.push([side * (w - wdt * tap), y]); }
    ctx.fillStyle = rgba(pal.hi, a); ctx.beginPath(); ctx.moveTo(P[0][0], P[0][1]); for (const q of P) ctx.lineTo(q[0], q[1]); for (let i = Q.length - 1; i >= 0; i--) ctx.lineTo(Q[i][0], Q[i][1]); ctx.closePath(); ctx.fill();
  };
  both((d, a) => {
    for (const sgn of [-1, 1]) {
      hiLine(sgn, d, 0.3, 0.93, 7, 5.5, pal.hiA * a);
      hiLine(sgn, d, 0.22, 0.32, 7, 3, pal.hiA * 0.8 * a);
      hiLine(sgn, -d, 0.55, 0.9, 6, 3, pal.hiA * 0.35 * a);
    }
  });

  // 7) yan direkler (ön)
  for (const sx of [-G.postX, G.postX]) {
    // gövde kaideden başlığa kesintisiz; uçlarda pervaza değen kare kaide + başlık (çerçeve tek parça okunur)
    const yb = -G.seat, yt = 2 * G.cy + G.seat, h = G.plinth;
    const pp = postPath(sx, yb - h + 0.6, yt + h - 0.6);
    both((d, a) => { ctx.globalAlpha = a; cylShade(ctx, pp, sx, 9.5, pal, d, yt - 2, yb + 2); ctx.globalAlpha = 1; });
    for (const [a0, a1] of [[yb - h, yb + 1], [yt - 1, yt + h]]) {
      const q = new Path2D(); q.roundRect(sx - 12, a0, 24, a1 - a0, 1.4);
      both((d, a) => { ctx.globalAlpha = a; cylShade(ctx, q, sx, 12, pal, d, a0 - 1, a1 + 1); ctx.globalAlpha = 1; });
      ctx.save(); ctx.clip(q); ctx.fillStyle = rgba(pal.rib, 0.9); ctx.fillRect(sx - 12, cr > 0 ? a0 : a1 - 1.3, 24, 1.3); ctx.restore();
    }
  }
  // 8) kapaklar (alt ve üst, ayna)
  for (const mir of [false, true]) {
    for (const c of capParts(mir)) {
      const p = new Path2D(); p.roundRect(-c.hw, c.y0, 2 * c.hw, c.y1 - c.y0, c.r);
      both((d, a) => { ctx.globalAlpha = a; cylShade(ctx, p, 0, c.hw, pal, d, c.y0 - 1, c.y1 + 1); ctx.globalAlpha = 1; });
      // kenar ışığı (dünyada üste bakan kenar): ince açık çizgi
      const topEdge = (cr > 0) ? c.y0 : c.y1;
      ctx.save(); ctx.clip(p); ctx.fillStyle = rgba(pal.rib, 0.9); ctx.fillRect(-c.hw, cr > 0 ? topEdge : topEdge - 1.6, 2 * c.hw, 1.6); ctx.restore();
    }
    // ayaklar (yuvarlak topuzlar)
    for (const fx of [-G.postX, G.postX]) {
      const fy = mir ? (2 * G.cy - (-5.5)) : -5.5;
      const p = new Path2D(); p.ellipse(fx, fy, 12.5, 6.2, 0, 0, TAU);
      both((d, a) => { ctx.globalAlpha = a; cylShade(ctx, p, fx, 11, pal, d, fy - 7, fy + 7); ctx.globalAlpha = 1; });
    }
  }
  ctx.restore();
}
// yerdeki gölge: tabanda koyu temas lekesi + ışığın ters yanına uzanan düz, yarı saydam gölge (keskin kenar)
function hourglassShadow(ctx, o) {
  const s = o.s || 1, Lw = o.light == null ? 1 : o.light, len = o.len || 40, dep = o.dep || 14;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * (o.sx || 1), s);
  // taban levhasının altı da gölgede (ayaklar arasında görünen zemin): gölge levhanın alt kenarından başlar → kum saatine bağlı okunur
  ctx.fillStyle = o.col || 'rgba(10,12,30,0.32)';
  ctx.beginPath(); ctx.moveTo(-90, -9); ctx.lineTo(90, -9); ctx.lineTo(98, -1);
  ctx.quadraticCurveTo(100 - Lw * len * 0.3, dep * 0.8, 96 - Lw * len, dep);
  ctx.lineTo(-96 - Lw * len, dep); ctx.quadraticCurveTo(-100 - Lw * len * 0.7, dep * 0.4, -98, -1); ctx.closePath(); ctx.fill();
  ctx.fillStyle = o.colC || 'rgba(8,10,24,0.42)';
  ctx.beginPath(); ctx.ellipse(-Lw * 3, -2.5, 96, 6, 0, 0, TAU); ctx.fill();
  ctx.restore();
}
// Kesin dış örtü (merkeze göre, yerel birim): dört topuz ayak (elips) + kapak levhası köşeleri.
const HULL = (() => {
  const P = [];
  for (const sy of [1, -1]) {
    for (const fx of [-G.postX, G.postX]) for (let i = 0; i < 24; i++) { const a = i / 24 * TAU; P.push([fx + 12.5 * Math.cos(a), sy * (150 - 5.5 + 6.2 * Math.sin(a))]); }
    for (const cx of [-97, 97]) for (const yy of [141, 128]) P.push([cx, sy * yy]);
  }
  return P;
})();
const HULL_REST = 150.7;
// rot açısında en alttaki noktanın merkezin altındaki derinliği (h) ve o noktanın yatay konumu (x) — dünya eksenlerinde
function groundContact(rot) {
  const c = Math.cos(rot), s = Math.sin(rot); let h = -1e9, x = 0;
  for (const [px, py] of HULL) { const yy = px * s + py * c; if (yy > h + 1e-6) { h = yy; x = px * c - py * s; } }
  return { h, x };
}

// ---- ekran-uzayında ayrı tuvale çizip renk/ışık uygulama (figüre ateş ışığı vb.) ----
const _off = {};
function offscreen(key, w, h) { const o = _off[key]; if (o && o.w >= w && o.h >= h) return o; const n = { c: C.createCanvas(w, h), w, h }; n.ctx = n.c.getContext('2d'); _off[key] = n; return n; }
// bb: ekran kutusu {x,y,w,h}. draw(ctx2) mevcut dönüşümle çizilir; tint(ctx2) 'source-atop' ile uygulanır.
function drawLit(ctx, key, bb, draw, tint) {
  const bx = Math.floor(bb.x), by = Math.floor(bb.y), bw = Math.ceil(bb.w) + 2, bh = Math.ceil(bb.h) + 2;
  if (bw <= 0 || bh <= 0) return;
  const O = offscreen(key, bw, bh), c2 = O.ctx;
  c2.setTransform(1, 0, 0, 1, 0, 0); c2.globalCompositeOperation = 'source-over'; c2.globalAlpha = 1; c2.clearRect(0, 0, O.w, O.h);
  const m = ctx.getTransform();
  c2.setTransform(m.a, m.b, m.c, m.d, m.e - bx, m.f - by);
  draw(c2);
  if (tint) { c2.save(); c2.globalCompositeOperation = 'source-atop'; tint(c2); c2.restore(); }
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(O.c, 0, 0, bw, bh, bx, by, bw, bh); ctx.restore();
}
// dünya kutusunu (p katmanında) ekran kutusuna çevir
function screenBox(cam, p, x0, y0, x1, y1) { const a = cam.toScreen(x0, y0, p), b = cam.toScreen(x1, y1, p); return { x: Math.min(a[0], b[0]), y: Math.min(a[1], b[1]), w: Math.abs(b[0] - a[0]), h: Math.abs(b[1] - a[1]) }; }

// ---- kilim (minder): yerde perspektifli dikdörtgen, çizgili ----
function rug(ctx, o) {
  const x = o.x, y = o.y, w = o.w || 120, d = o.d || 22, col = o.col || '#8E3B34', st = o.stripe || '#D9A44E', sh = o.shade || mix(col, '#000000', 0.3);
  ctx.save(); ctx.translate(x, y);
  const p = new Path2D(); p.moveTo(-w / 2 + 8, -d / 2); p.lineTo(w / 2 + 8, -d / 2); p.lineTo(w / 2 - 8, d / 2); p.lineTo(-w / 2 - 8, d / 2); p.closePath();
  ctx.fillStyle = sh; ctx.beginPath(); ctx.moveTo(-w / 2 - 8, d / 2); ctx.lineTo(w / 2 - 8, d / 2); ctx.lineTo(w / 2 - 8, d / 2 + 3); ctx.lineTo(-w / 2 - 8, d / 2 + 3); ctx.closePath(); ctx.fill();
  ctx.fillStyle = col; ctx.fill(p);
  ctx.save(); ctx.clip(p);
  ctx.fillStyle = st; for (const f of [-0.36, 0.36]) { ctx.beginPath(); const xx = f * w; ctx.moveTo(xx - 3 + 8 * 1, -d / 2 - 1); ctx.lineTo(xx + 3 + 8, -d / 2 - 1); ctx.lineTo(xx + 3 - 8, d / 2 + 1); ctx.lineTo(xx - 3 - 8, d / 2 + 1); ctx.closePath(); ctx.fill(); }
  ctx.fillStyle = rgba(st, 0.6); ctx.fillRect(-w, -1.2, 2 * w, 2.4);
  ctx.restore();
  // saçaklar
  ctx.strokeStyle = rgba(st, 0.8); ctx.lineWidth = 1.3;
  for (let i = 0; i < 7; i++) { const v = (i + 0.5) / 7; const ax = lerp(-w / 2 + 8, -w / 2 - 8, v), ay = lerp(-d / 2, d / 2, v); ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(ax - 6, ay + 0.5); ctx.stroke(); const bx = lerp(w / 2 + 8, w / 2 - 8, v); ctx.beginPath(); ctx.moveTo(bx, ay); ctx.lineTo(bx + 6, ay + 0.5); ctx.stroke(); }
  ctx.restore();
}


// ---- kum saatinin oturduğu tepe: ayakların arasında tabana değen yumuşak kubbe, iki yana çapraz inen sırt ----
// by: ayak tabanının y'si (crest(cx±148) = by). sl/sr: sol/sağ yamaç eğimi; far: uzakta düzleşme uzaklığı
function domeProf(cx, by, o = {}) {
  const sl = o.sl == null ? 0.2 : o.sl, sr = o.sr == null ? 0.24 : o.sr, F = 148, H = o.bulge || 15, k = H / (F * F), far = o.far || 1500;
  return x => {
    const d = x - cx, a = Math.abs(d), m = d < 0 ? sl : sr, dj = m / (2 * k);          // dj: parabolün eğimi m'ye ulaştığı yer
    const y = a <= dj ? k * a * a : k * dj * dj + m * far * (1 - Math.exp(-(a - dj) / far));
    return by - H + y + 2.2 * Math.sin(x * 0.017 + 0.6) * C.ss((a - 190) / 160);
  };
}
// ayak diplerindeki kum yığınları (kum saati kuma gömülü durur); hx: taban ortası, sc: ölçek
const footHeap = (hx, sc, h = 5.4) => x => { const d = Math.abs(x - hx) / sc; return sc * (h * Math.exp(-(((d - 78) / 22) ** 2)) + 1.2 * Math.exp(-((d / 60) ** 2))); };
// yüz: gölgeli kumul yüzü. İki geçişli: back() arkadan (kum saatinden önce), front() kum yığınlarıyla ayakları örter; biçim ve dalgacıklar en son.
function duneFace(ctx, o) {
  const x0 = -260, x1 = 1330, bot = 2600;   // görünen aralık + pay
  const g = ctx.createLinearGradient(0, o.yTop, 0, o.yBot); g.addColorStop(0, o.c0); g.addColorStop(o.mid || 0.34, o.c1); g.addColorStop(1, o.c2);
  ctx.fillStyle = o.rim; ctx.fill(Z.body(x => o.prof(x) - o.rimW(x), x0, x1, bot, 6));
  ctx.fillStyle = g; ctx.fill(Z.body(o.prof, x0, x1, bot, 6));
  o.object(ctx);
  const front = x => o.prof(x) - o.heap(x);
  const fb = Z.body(front, x0, x1, bot, 4);
  ctx.save(); ctx.clip(fb);
  ctx.fillStyle = g; ctx.fillRect(x0, o.yTop - 200, x1 - x0, bot);
  for (const f of o.forms) { ctx.fillStyle = rgba(f.col, f.a); ctx.beginPath(); ctx.moveTo(f.p[0], f.p[1]); for (const b of f.c) ctx.bezierCurveTo(...b); ctx.lineTo(f.side * 4000, 2600); ctx.lineTo(f.side * 4000, f.p[1] - 400); ctx.closePath(); ctx.fill(); }
  Z.slopeRipples(ctx, Object.assign({ prof: o.prof, x0: -500, x1: 1700, t: o.t }, o.ripples));
  ctx.restore();
  // ışık yanındaki yığının ince hilali (sırtın ışık çizgisine bağlanır)
  ctx.fillStyle = o.heapLit;
  for (const c0 of [78]) {
    const N = 16, X = i => o.hx + (c0 - 3 + 27 * i / N) * o.sc; ctx.beginPath();
    for (let i = 0; i <= N; i++) { if (i) ctx.lineTo(X(i), front(X(i))); else ctx.moveTo(X(i), front(X(i))); }
    for (let i = N; i >= 0; i--) ctx.lineTo(X(i), front(X(i)) + 2.0 * o.sc * Math.sin(Math.PI * i / N));
    ctx.closePath(); ctx.fill();
  }
}
// sırttan savrulan ince kum: iki ucu incelen, rüzgârla (sağdan sola) havalanan birkaç tül
function crestDrift(ctx, prof, cx, t, col, a) {
  for (let j = 0; j < 3; j++) {
    const ph = ((t * (0.42 + 0.11 * j) + hash(cx + j)) % 1), len = 70 + 110 * ph, xs = cx - 60 * ph - len + j * 14;
    Z.taper(ctx, xs, len, (x, u) => prof(x) - 2 - (1 - u) * (8 + 7 * j) - 5 * Math.sin(Math.PI * u), 2.6 - 0.5 * j, 0.6, rgba(col, a * Math.sin(Math.PI * ph)));
  }
}
// Z.near içinde görünen dalgacıkları ayıklar (kare süresi)
const visIn = (q, pad = 60) => { const a = q.toW(-pad), b = q.toW(1080 + pad); return (x, y, len) => x + len / 2 > a && x - len / 2 < b; };

// =====================================================================================================
// KAMP (S02 gece-yalnız / S03 sıcak-dost): AYNI MEKÂN, aynı geometri; yalnız ışık (warm 0..1) ve arkadaş değişir.
// Katmanlar (p): gök 0 · yıldız 0 · ay 0.03 · şerit bulut 0.06 · uzak sırt 0.1 · uzak tepeler 0.18 · tepeler + hurma 0.34 ·
//                kamp düzlüğü 0.7 (yolcu, ateş, kilimler) · orta yamaç 0.84 · KUM SAATİNİN TEPESİ 1.0 (gölge yüzü mananın zemini) ·
//                ön yamaçlar 1.5 (H1, ışıklı) ve 2.0 (H2, gölgede) · köşe otları 2.4
// =====================================================================================================
const F = require('../figure');
const K = require('../kit');
const CAMP = {
  hgX: 300, hgY: 1052, hgS: 2.0,
  yX: 580, fX: 686, frX: 794, gY: 906, fs: 0.86,
  P: { camp: 0.7, mid: 0.84, near: 1.0 },
};
const ridge = domeProf(CAMP.hgX, CAMP.hgY + 1, { sl: 0.2, sr: 0.2, far: 2600 });   // kum saatinin tepesi; sağa doğru çapraz iner
const campTop = x => 872 - 14 * Math.exp(-(((x - 520) / 300) ** 2)) + 6 * Math.sin(x * 0.008 + 1.1) + 18 * C.ss((x - 900) / 500) - 10 * C.ss((-x - 100) / 400);
// ön yamaçlar (Z.near): H1 zirvesi kadrajda, sağ yüzü ay ışığında; H2 solda, bütünüyle gölgede
const H1 = Z.spline([[-500, 1760], [0, 1692], [300, 1590], [520, 1478], [690, 1370], [800, 1306], [842, 1296], [900, 1304], [1060, 1362], [1300, 1440], [1700, 1540]]);
const H2 = Z.spline([[-700, 1300], [-300, 1420], [0, 1545], [250, 1680], [520, 1820], [860, 1945], [1300, 2060]]);
// kamp ile tepe arasında, sağdan gelen orta yamaç
const M1 = Z.spline([[-900, 1190], [200, 1120], [520, 1048], [760, 976], [960, 934], [1040, 928], [1130, 940], [1400, 1000], [2200, 1120]]);
const RFAR = C.ridgeFn(694, 46, 7, { freq: 0.0032, waves: 3, bumps: [[160, 230, 34], [780, 280, 52]] });
const D1 = { base: 748, items: [{ x: -90, w: 240, h: 66, a: 1.5 }, { x: 330, w: 280, h: 86, a: 1.6, rs: 0.45 }, { x: 780, w: 240, h: 74, a: 1.4 }, { x: 1200, w: 260, h: 84, a: 1.5 }] };
const D2 = { base: 812, items: [{ x: 90, w: 230, h: 80, a: 1.6, rs: 0.45 }, { x: 560, w: 270, h: 96, a: 1.7, rs: 0.42 }, { x: 1020, w: 240, h: 86, a: 1.5 }] };
// renk takımları: soğuk gece (warm=0) → sıcak ateş gecesi (warm=1)
const CC = {
  cold: {
    sky: ['#0B132E', '#141F40', '#1E2D52', '#2B3B64', '#3F5079'], star: '#F2EEDF', moon: '#EEEAD8', moonGlow: '#9DB0D2', cloud: '#2A3A62',
    far0: '#36466F', far1: '#485980', d1l: '#34426B', d1s: '#2B3761', d2l: '#2F3C66', d2s: '#252F55', palm: '#1E2747', haze: '#40507A',
    campL: '#33406C', campS: '#2A3459', nearR: '#181D34',
    m1L: '#3A4775', m1L2: '#333F6A', m1S: '#2A345C', m1S2: '#273056', m1Rim: '#7F90C2',
    faceT: '#2B3460', faceM: '#222A4E', faceB: '#2E3459', faceF: '#2C3662', faceD: '#1C2344', faceRip: '#171D3A', faceRim: '#7E8FC0',
    h1L: '#4C5C90', h1L2: '#34416F', h1S: '#242D52', h1S2: '#1D2546', h1Rip: '#222B54', h1RipL: '#8393C6', h1RipS: '#171D3A', h1Rim: '#93A4D2',
    h2T: '#1D2444', h2B: '#161C38', h2Rip: '#10152C', h2Rim: '#5C6CA0', lowHaze: '#3C4878',
    pl: '#141B36', plL: '#5C6EA8', plN: '#10162E', plNL: '#6072AC', ag: '#1A2342', agL: '#4A5E92', stL: '#6E7FB2', stS: '#33406E', veil: '#8292C4', grain: '#A6B2D8', glow: '#FF9A4A',
    rugA: '#5E2A34', rugB: '#9C7A4E', figHaze: '#222B4A', figK: 0.52, fireTint: 0.22, hgShadow: '#0A0C20', hgShA: 0.38,
  },
  warm: {
    sky: ['#14132E', '#221C3E', '#36284A', '#523652', '#6A4558'], star: '#F6E9D6', moon: '#F4E6D2', moonGlow: '#C9A6B4', cloud: '#3A2C4C',
    far0: '#3A2E52', far1: '#5A4060', d1l: '#4A3A5E', d1s: '#3A2D50', d2l: '#5C4460', d2s: '#3E2E4C', palm: '#33263F', haze: '#5E4662',
    campL: '#7A4E50', campS: '#5E3D4C', nearR: '#2F2032',
    m1L: '#8A5650', m1L2: '#6E4650', m1S: '#5C3E50', m1S2: '#4E364A', m1Rim: '#E8A672',
    faceT: '#583A4C', faceM: '#452E42', faceB: '#5E3E46', faceF: '#5E3E4C', faceD: '#38253A', faceRip: '#2C1C2E', faceRim: '#D9946A',
    h1L: '#B07052', h1L2: '#7E4E4C', h1S: '#4C3244', h1S2: '#3C2738', h1Rip: '#54323C', h1RipL: '#E2A074', h1RipS: '#2C1C2E', h1Rim: '#F2B47E',
    h2T: '#3A2638', h2B: '#2A1B2C', h2Rip: '#1E1222', h2Rim: '#A8684E', lowHaze: '#8A5650',
    pl: '#2A1824', plL: '#B4744E', plN: '#221320', plNL: '#C27E52', ag: '#33363C', agL: '#9C8C62', stL: '#C58A6A', stS: '#6E4648', veil: '#D8A07A', grain: '#F0BE94', glow: '#FF9A4A',
    rugA: '#9E3A34', rugB: '#E3AE5A', figHaze: '#3A2632', figK: 0.18, fireTint: 0.5, hgShadow: '#1E0C14', hgShA: 0.42,
  },
};
function campCols(w) { return mixPal(CC.cold, CC.warm, w); }
function ellipseGlow(ctx, x, y, rx, ry, col, a) {
  ctx.save(); ctx.translate(x, y); ctx.scale(1, ry / rx);
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, rx); g.addColorStop(0, rgba(col, a)); g.addColorStop(0.45, rgba(col, a * 0.35)); g.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, rx, 0, TAU); ctx.fill(); ctx.restore();
}
// P: {warm, fireK, hg:{fA,fB,crater,cone,stream,grain}, yolcu:{headTilt,bow,cupK?}, friend:null|{cupK}, t}
function drawCamp(ctx, cam, lt, P) {
  const w = P.warm, Q = campCols(w), L = 1;
  // ---- gök ----
  cam.layer(ctx, 0, () => {
    C.sky(ctx, [[0, Q.sky[0]], [0.3, Q.sky[1]], [0.52, Q.sky[2]], [0.68, Q.sky[3]], [0.78, Q.sky[4]]], -300, 1000);
    C.stars(ctx, 70, 11, -200, -200, 1480, 1000, Q.star, 0.85, 1, lt * 1.4);
    C.stars(ctx, 26, 23, -200, -100, 1480, 760, Q.star, 0.55, 1, lt * 1.1 + 2);
  });
  cam.layer(ctx, 0.03, () => {
    C.sunDisc(ctx, 842, 372, 92, 'rgba(0,0,0,0)', Q.moonGlow, 3.0, 0.16);
    C.sunDisc(ctx, 842, 372, 27, Q.moon, Q.moonGlow, 3.8, 0.4);
  });
  cam.layer(ctx, 0.06, () => {
    K.skyLayer(ctx, Q, { t: lt, sky: false, drift: 6, cloudCol: Q.cloud, clouds: [[620, 404, 330, 14, 0.85], [760, 430, 160, 9, 0.7], [-60, 300, 300, 15, 0.7], [60, 330, 150, 9, 0.55], [300, 560, 280, 11, 0.5]] });
  });
  // ---- uzak katmanlar ----
  cam.layer(ctx, 0.1, () => {
    C.fillProfileGrad(ctx, RFAR, -1600, 2700, 1300, Q.far0, Q.far1, 640, 760);
    K.fog(ctx, { y: 676, h: 110, col: Q.haze, a: 0.85, t: lt, speed: 4, dir: -1, n: 5, seed: 3 });
  });
  cam.layer(ctx, 0.18, () => {
    K.dunes(ctx, Object.assign({ lit: Q.d1l, shade: Q.d1s, light: L, bottom: 1400, x0: -1600, x1: 2700 }, D1));
    K.fog(ctx, { y: 712, h: 104, col: Q.haze, a: 0.82, t: lt, speed: 6, dir: -1, n: 6, seed: 6 });
  });
  cam.layer(ctx, 0.34, () => {
    K.dunes(ctx, Object.assign({ lit: Q.d2l, shade: Q.d2s, light: L, bottom: 1500, x0: -1600, x1: 2700, t: lt, crest: { a: 0.22, len: 90, col: Q.veil, n: 4, th: 2.2, rate: 0.4 }, wind: -1 }, D2));
    [[930, 0.24, 1, 0.07], [968, 0.3, 2, -0.05], [1004, 0.2, 3, 0.1], [1046, 0.26, 4, -0.08]].forEach(([x, sc, sd, ln]) =>
      K.palm(ctx, { x, y: D2.base - 40 + (x - 930) * 0.06, s: sc, h: 250, t: lt, flat: true, col: Q.palm, seed: sd, sway: 0.5, lean: ln }));
    K.fog(ctx, { y: 770, h: 104, col: Q.haze, a: 0.8, t: lt, speed: 9, dir: -1, n: 7, seed: 9, wa: 0.7 });
  });
  // ---- KAMP DÜZLÜĞÜ (p 0.7) ----
  const pc = CAMP.P.camp;
  cam.layer(ctx, pc, () => {
    const x0 = -900, x1 = 2200, bot = 2300;
    const body = new Path2D(); body.moveTo(x0, bot); for (let x = x0; x <= x1; x += 6) body.lineTo(x, campTop(x)); body.lineTo(x1, bot); body.closePath();
    ctx.fillStyle = Q.campL; ctx.fill(body);
    ctx.save(); ctx.clip(body);
    // düzlüğün gölgeli ön yamacı (solda geniş, sağda dar) → derinlik
    ctx.fillStyle = Q.campS; ctx.beginPath(); ctx.moveTo(-900, 905); ctx.bezierCurveTo(-200, 900, 160, 918, 380, 960); ctx.lineTo(1400, 980); ctx.lineTo(1400, 2000); ctx.lineTo(-900, 2000); ctx.closePath(); ctx.fill();
    K.rippleField(ctx, { x0: -500, x1: 1700, y0: 884, y1: 1000, rows: 5, t: lt, speed: -5, col: Q.nearR, a: 0.35, thick: 2, amp: 2.5, len: 220, seed: 4, persp: 1.1 });
    ctx.restore();
    // ateş ışığı yerde (sıcaklık warm ile büyür)
    const gk = P.fireK;
    ellipseGlow(ctx, CAMP.fX, CAMP.gY + 2, 210 + 260 * w, 50 + 50 * w, Q.glow, 0.18 + 0.32 * w * gk);
    // kilimler
    rug(ctx, { x: CAMP.yX + 10, y: CAMP.gY + 4, w: 96, d: 26, col: Q.rugA, stripe: Q.rugB });
    rug(ctx, { x: CAMP.frX - 10, y: CAMP.gY + 4, w: 96, d: 26, col: Q.rugA, stripe: Q.rugB });
    // ateş
    K.fire(ctx, { x: CAMP.fX, y: CAMP.gY + 4, s: 0.9, t: lt, k: P.fireK, light: L, stone: mix('#6E6470', '#9A7A6A', w), stoneSh: mix('#3A3648', '#5E4044', w), smokeCol: mix('#8C96B8', '#C8A8A0', w), smokeA: lerp(0.26, 0.14, w), wind: 0.5 });
  });
  // figürler: ateş tarafından sıcak ışık (ayrı tuvalde boyanıp aktarılır)
  const figs = [];
  const fs = CAMP.fs;
  figs.push({ key: 'y', o: Object.assign({ x: CAMP.yX, y: CAMP.gY, s: fs, dir: 1, light: 1, breathe: lt, haze: [Q.figHaze, Q.figK] }, P.yolcu || {}) });
  if (P.friend) figs.push({ key: 'f', o: Object.assign({ x: CAMP.frX, y: CAMP.gY, s: fs, dir: -1, light: -1, breathe: lt + 1.3, pal: F.PAL2, haze: [Q.figHaze, Q.figK] }, P.friend) });
  for (const fg of figs) {
    const o = fg.o; const d = o.dir;
    const bb = screenBox(cam, pc, o.x - 90 * fs, o.y - 210 * fs, o.x + 90 * fs, o.y + 14 * fs);
    cam.layer(ctx, pc, () => drawLit(ctx, 'fig' + fg.key, bb, (c2) => F.seated(c2, o), (c2) => {
      const fx = CAMP.fX, fy = CAMP.gY - 20;
      const g = c2.createRadialGradient(fx, fy, 10, fx, fy, 150);
      g.addColorStop(0, rgba('#FFB060', Q.fireTint * (0.4 + 0.6 * P.fireK))); g.addColorStop(1, rgba('#FF9040', 0));
      c2.fillStyle = g; c2.fillRect(fx - 200, fy - 220, 400, 300);
    }));
  }
  // ---- ORTA YAMAÇ (p 0.84): kampın önünden sağa yükselen kumul; ay ışığı sağ yüzünde ----
  cam.layer(ctx, CAMP.P.mid, () => {
    Z.hump(ctx, { prof: M1, x0: -320, x1: 1330, peak: 1040, light: L, lit: Q.m1L, lit2: Q.m1L2, shade: Q.m1S, shade2: Q.m1S2, gh: 300, rs: -210, cy: 330, bottom: 2300, t: lt,
      shRipples: { d0: 20, d1: 240, rows: 5, flat: 0.3, flatY: 1180, speed: -5, col: Q.faceRip, a: 0.3, thick: 2.6, amp: 4, len: 240, seed: 41, x0: 100, x1: 1500 },
      rim: { col: Q.m1Rim, w: 3.6, ph: 2.6, x0: 560, x1: 1500 } });
    ellipseGlow(ctx, 640, 1010, 330, 90, Q.glow, 0.13 * w * P.fireK);   // ateşin yamaca vuran ılık yansıması
    Z.tuft(ctx, { x: 905, y: M1(905) + 6, s: 0.62, t: lt, light: L, seed: 51, n: 8, h: 60, col: Q.pl, colLit: Q.plL });
  });
  // ---- KUM SAATİNİN TEPESİ (p 1.0): gölgeli yüzü mananın zemini ----
  cam.layer(ctx, 1.0, () => {
    const hg = P.hg, hx = CAMP.hgX, sc = CAMP.hgS;
    duneFace(ctx, { prof: ridge, t: lt, hx, sc, heap: footHeap(hx, sc, 4.4), yTop: 1030, yBot: 1680, mid: 0.3, c0: Q.faceT, c1: Q.faceM, c2: Q.faceB,
      rim: Q.faceRim, rimW: x => 1.2 + 3.0 * Math.max(0, Math.sin(x * 0.009 - 3.1)), heapLit: rgba(Q.faceRim, 0.75),
      object: c => hourglass(c, Object.assign({ x: hx, y: CAMP.hgY, s: sc, light: 1, t: lt, pal: mixPal(HG_PAL.night, HG_PAL.warm, w) }, hg)),
      forms: [
        { col: Q.faceF, a: 0.5, p: [508, ridge(508) - 14], c: [[560, 1110, 700, 1150, 742, 1262], [790, 1380, 930, 1450, 1010, 1640]], side: 1 },   // sağ yüz: aya/ateşe biraz dönük
        { col: Q.faceD, a: 0.45, p: [92, ridge(92) - 14], c: [[70, 1150, 180, 1230, 196, 1330], [214, 1440, 330, 1530, 360, 1700]], side: -1 },
      ],
      ripples: { d0: 56, d1: 620, rows: 9, flat: 0.45, flatY: 1130, speed: -6, col: Q.faceRip, a: 0.34, thick: 3.2, amp: 5, len: 400, seed: 7, persp: 1.15 } });
    ellipseGlow(ctx, 700, 1112, 300, 46, Q.glow, 0.10 * w * P.fireK);
    // sırttan savrulan ince kum (rüzgâr sağdan; kum saatinin sağında, yazının üstünde değil)
    for (const [cx, k] of [[660, 0.8], [930, 0.7]]) crestDrift(ctx, ridge, cx, lt, Q.faceRim, 0.34 * k);
  });
  // ---- ÖN YAMAÇLAR: H1 (zirvesi kadrajda, sağ yüzü ışıkta) + H2 (solda, gölgede) ----
  Z.haze(ctx, { y: 1500, h: 420, col: Q.lowHaze, a: 0.26, t: lt, x0: -200, x1: 1300 });
  Z.near(ctx, cam, 1.5, 1400, 1400, q => {
    const vis = visIn(q);
    Z.hump(ctx, { prof: H1, x0: -320, x1: 1330, peak: 842, light: L, lit: Q.h1L, lit2: Q.h1L2, shade: Q.h1S, shade2: Q.h1S2, gh: 560, rs: -400, cy: 700, t: lt,
      ripples: { d0: 26, d1: 620, rows: 13, flat: 0.5, flatY: 1470, speed: -11, col: Q.h1Rip, a: 0.5, colLit: Q.h1RipL, aLit: 0.42, thick: 6, amp: 7, len: 340, seed: 9, persp: 1.3, x0: -200, x1: 1700, vis },
      shRipples: { d0: 34, d1: 520, rows: 9, flat: 0.35, flatY: 1640, speed: -9, col: Q.h1RipS, a: 0.42, thick: 5.5, amp: 7, len: 360, seed: 23, persp: 1.25, x0: -300, x1: 1300, vis },
      rim: { col: Q.h1Rim, w: 6.5, x0: 120, x1: 1500, f: x => 0.35 + 0.65 * Math.exp(-(((x - 800) / 260) ** 2)) } });
    Z.tuft(ctx, { x: 596, y: H1(596) + 14, s: 1.15, t: lt + 0.5, light: L, seed: 6, n: 10, h: 64, col: Q.pl, colLit: Q.plL, sway: 1.5 });
    Z.pebbles(ctx, { x: 930, y: H1(930) + 74, s: 1.15, light: L, seed: 4, col: Q.stL, colSh: Q.stS });
    Z.tuft(ctx, { x: 1010, y: H1(1010) + 40, s: 1.3, t: lt + 1.7, light: L, seed: 31, n: 11, h: 66, col: Q.pl, colLit: Q.plL, sway: 1.6 });
    Z.tuft(ctx, { x: 742, y: H1(742) + 196, s: 1.35, t: lt + 2.6, light: L, seed: 33, n: 11, h: 66, col: Q.pl, colLit: Q.plL, sway: 1.6 });
    Z.pebbles(ctx, { x: 470, y: H1(470) + 120, s: 0.95, light: L, seed: 8, n: 3, col: Q.stL, colSh: Q.stS });
    Z.tuft(ctx, { x: 330, y: H1(330) + 70, s: 1.1, t: lt + 3.1, light: L, seed: 37, n: 9, h: 62, col: Q.pl, colLit: Q.plL, sway: 1.6 });
    // çapraz sırttan savrulan ince kum: loş, sırtı izler (yatay beyaz tül değil)
    K.sandVeil(ctx, { prof: x => H1(x) + 6, x0: 100, x1: 1500, t: lt, k: 0.9, wind: -1, n: 26, h: 60, col: Q.veil, a: 0.4, speed: 250, seed: 9, thK: 1.5, lenK: 1.2 });
    K.grains(ctx, { prof: x => H1(x) + 40, x0: -200, x1: 1600, t: lt, n: 46, wind: -1, speed: 115, col: Q.grain, a: 0.5, hop: 8, size: 1.2, seed: 5 });
  });
  Z.near(ctx, cam, 2.0, 1400, 1400, q => {
    Z.hump(ctx, { prof: H2, x0: -320, x1: 1330, peak: 2000, light: L, lit: Q.h2T, lit2: Q.h2B, shade: null, gh: -760, t: lt,
      ripples: { d0: 40, d1: 520, rows: 8, flat: 0.3, flatY: 1760, speed: -10, col: Q.h2Rip, a: 0.55, thick: 6, amp: 7, len: 360, seed: 19, persp: 1.25, x0: -700, x1: 1200, vis: visIn(q) },
      rim: { col: Q.h2Rim, w: 5, x0: -600, x1: 900, f: x => 0.3 + 0.7 * Math.max(0, Math.sin(x * 0.0062 + 1.2)) } });
    Z.agave(ctx, { x: 352, y: H2(352) + 40, s: 1.7, t: lt, light: L, seed: 2, col: Q.ag, colLit: Q.agL, sway: 1.6 });
    Z.tuft(ctx, { x: 30, y: H2(30) + 40, s: 1.5, t: lt + 0.4, light: L, seed: 16, n: 11, h: 70, col: Q.pl, colLit: Q.plL, sway: 1.6 });
  });
  // köşe bitkileri (p 2.1): solda iri ot, sağda başaklı kuru ot
  Z.near(ctx, cam, 2.4, 1920, 1920, () => {
    for (const [x, y, s2, n, sd] of [[-40, 1954, 3.0, 15, 13], [146, 1966, 2.7, 14, 27], [684, 1966, 3.2, 16, 15], [1010, 1958, 3.0, 15, 21]])
      Z.tuft(ctx, { x, y, s: s2, t: lt + sd * 0.37, light: L, seed: sd, n, h: 112, spread: 76, col: Q.plN, colLit: Q.plNL, sway: 2, shadow: false });
  });
}

module.exports = { drawCamp, CAMP, ridge, domeProf, footHeap, duneFace, crestDrift, visIn, campTop, CC, campCols, hourglass, hourglassShadow, groundContact, HULL, HULL_REST, HG_PAL, mixPal, HG: G, bulbW, drawLit, screenBox, rug, offscreen };
