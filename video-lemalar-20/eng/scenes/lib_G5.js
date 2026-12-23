// G5 ortak yardımcıları (S10, S11, S12). S-135 "Atmosferik Katmanlar": düz, keskin kenarlı iki ton; kontur yok.
// - heartLight: göğüste sıcak ışık (insanın hali; S10 ve S12'de AYNI görünüm). Yukarıdan inen ışık/hale değil, göğüste yumuşak bir kor.
// - pullEase: geri çekilme yolculukları için ön yüklü eğri (S11, S12; mana penceresinden önce yolun çoğu alınır).
// - S11/S12 geri çekilmeleri tek kaçış noktalı izdüşümle kendi dosyalarında: her öğe kendi derinliğinde; kamera yalnız geri
//   çekilir/yana kayar (yükselmez, göğe dönmez).
'use strict';
const C = require('../core');
const K = require('../kit');
const F = require('../figure');
const Z = require('../zemin');
const { Path2D } = require('@napi-rs/canvas');
const { mix, rgba, clamp, lerp, hash } = C;
const TAU = Math.PI * 2;

// ---------- nefes / göğüs ışığı ----------
// figure.js nefesi: sin(t·2π/3.6). Işık nefesle birlikte çok hafif genişler (göğüs dolarken en parlak).
const breath = t => Math.sin(t * TAU / 3.6);
const heartPulse = t => 0.84 + 0.16 * (0.5 + 0.5 * breath(t - 0.25));
// (x,y): göğüs noktası (figürün out.heart'ı), s: figür ölçeği, k: 0..1 şiddet
// Göğsün İÇİNDEN gelen sıcak bir kor gibi: beyaz/sert çekirdek yok (lamba, yıldız, madalyon gibi okunmaz); ışık kumaşı ısıtır.
function heartLight(ctx, x, y, s, k) {
  k = clamp(k); if (k <= 0.003) return;
  ctx.save();
  ctx.globalCompositeOperation = 'screen';
  // geniş, çok soluk sıcak ısınma (göğüs, sakal, kol hafifçe ısınır)
  let g = ctx.createRadialGradient(x, y, 0, x, y, 52 * s);
  g.addColorStop(0, rgba('#FFB060', 0.34 * k)); g.addColorStop(0.3, rgba('#F59A4E', 0.15 * k)); g.addColorStop(0.65, rgba('#E88A48', 0.035 * k)); g.addColorStop(1, rgba('#E88A48', 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 52 * s, 0, TAU); ctx.fill();
  // iç ışık (yumuşak, amber)
  g = ctx.createRadialGradient(x, y, 0, x, y, 15 * s);
  g.addColorStop(0, rgba('#FFD48C', 0.74 * k)); g.addColorStop(0.5, rgba('#FFC274', 0.32 * k)); g.addColorStop(1, rgba('#FFB060', 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 15 * s, 0, TAU); ctx.fill();
  ctx.restore();
  // küçük, sıcak, kenarsız çekirdek (krem-amber; beyaz değil)
  ctx.save();
  g = ctx.createRadialGradient(x, y, 0, x, y, 4.6 * s);
  g.addColorStop(0, rgba('#FFE8BC', 0.78 * k)); g.addColorStop(0.55, rgba('#FFD898', 0.42 * k)); g.addColorStop(1, rgba('#FFC67A', 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 4.6 * s, 0, TAU); ctx.fill();
  ctx.restore();
}
// Oturan figürde göğüs ışığının yeri: göğsün ön yüzü (gömlek şeridi), kolun ÖNÜNDE değil — yakın kol hangi pozda olursa olsun
// ışık kolun üstünde "lamba" gibi durmasın. figure.js seated() gövde çerçevesiyle aynı dönüşüm (nefes + bow).
function heartPos(o) {
  const s = o.s || 1, dir = o.dir || 1;
  const br = o.breathe != null ? Math.sin(o.breathe * TAU / 3.6) : 0, sY = -104 - br * 0.8;
  // göğsün sol-üst kesimi (kalp hizası), gövdenin içinde: kaldırılan ön kolun 15+ birim üstünde kalır
  const bow = (o.bow || 0) + 0.03, lx = 12.5, ly = sY + 23;
  const dx = lx + 4, dy = ly + 26, cb = Math.cos(bow), sb = Math.sin(bow);
  const rx = -4 + dx * cb - dy * sb, ry = -26 + dx * sb + dy * cb;
  return { x: o.x + rx * s * dir, y: o.y + ry * s };
}
// Ateşböceği kıvılcımı: küçük sıcak çekirdek + yumuşak hale (screen). R: hale yarıçapı, k: şiddet
// ateşböceği ışığı sarı-yeşildir: göğüsteki amber ışıktan ayrı okunur (iki "aynı top" görünmez)
function spark(ctx, x, y, R, k, col = '#E6F49A') {
  k = clamp(k); if (k <= 0.003) return;
  ctx.save(); ctx.globalCompositeOperation = 'screen';
  let g = ctx.createRadialGradient(x, y, 0, x, y, R);
  g.addColorStop(0, rgba(col, 0.72 * k)); g.addColorStop(0.22, rgba(col, 0.40 * k)); g.addColorStop(0.55, rgba('#C9E07A', 0.12 * k)); g.addColorStop(1, rgba('#C9E07A', 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, R, 0, TAU); ctx.fill();
  ctx.restore();
  const r = Math.max(1.2, R * 0.075);
  g = ctx.createRadialGradient(x, y, 0, x, y, r * 1.6);
  g.addColorStop(0, rgba('#FBFFE6', k)); g.addColorStop(0.6, rgba('#F0FAC4', 0.9 * k)); g.addColorStop(1, rgba('#E6F49A', 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r * 1.6, 0, TAU); ctx.fill();
}
// yere düşen sıcak ışık (figürün önünde yumuşak elips)
function groundGlow(ctx, x, y, rx, ry, col, a) {
  if (a <= 0.002) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(1, ry / rx); ctx.globalCompositeOperation = 'screen';
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, rx); g.addColorStop(0, rgba(col, a)); g.addColorStop(0.5, rgba(col, a * 0.35)); g.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, rx, 0, TAU); ctx.fill(); ctx.restore();
}

// ---------- avuç açıp kaldırma (oturan) ----------
// F.POSE.palmsUp'un biraz daha yüksek ve göğse yakın hali: avuçlar göğüs ışığının önünde-altında, yukarı açık.
function palmsUp(k) {
  const sy = -104 + 2, e = C.ss(k);
  const restF = [37, -37], restB = [28, -39];
  // uzak avuç yakın avucun hemen arkasında, biraz önde ve üstte: parmak uçları yakın avucun üstünden görünür (iki avuç), kolu gizli kalır
  const upF = [34, sy + 38], upB = [38.5, sy + 34.5];
  return {
    armF: F.ik(5, sy, lerp(restF[0], upF[0], e), lerp(restF[1], upF[1], e), F.UA, F.FA + F.HO, 1),
    armB: F.ik(-5, sy, lerp(restB[0], upB[0], e), lerp(restB[1], upB[1], e), F.UA, F.FA + F.HO, 1),
    handF: k > 0.45 ? 'open' : 'rest', handB: k > 0.45 ? 'open' : 'rest',
  };
}

// ---------- kayan yıldız: ince, uçları incelen iz + küçük parlak baş (flaş yok) ----------
// u: 0..1 geçiş; (x0,y0)→(x1,y1); len: iz boyu (px)
function shootingStar(ctx, u, x0, y0, x1, y1, len, col = '#F4F1E4') {
  if (u <= 0 || u >= 1) return;
  const e = u; // yıldız sabit hızla kayar
  const hx = lerp(x0, x1, e), hy = lerp(y0, y1, e);
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L;
  const a = Math.min(1, u / 0.12) * Math.min(1, (1 - u) / 0.22);
  const ll = len * (0.55 + 0.45 * Math.min(1, u / 0.3));
  const tx = hx - ux * ll, ty = hy - uy * ll, nx = -uy, ny = ux;
  const g = ctx.createLinearGradient(tx, ty, hx, hy);
  g.addColorStop(0, rgba(col, 0)); g.addColorStop(0.7, rgba(col, 0.35 * a)); g.addColorStop(1, rgba(col, 0.9 * a));
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(tx, ty); ctx.lineTo(hx + nx * 1.6, hy + ny * 1.6); ctx.lineTo(hx + ux * 1.5, hy + uy * 1.5); ctx.lineTo(hx - nx * 1.6, hy - ny * 1.6); ctx.closePath(); ctx.fill();
  const gg = ctx.createRadialGradient(hx, hy, 0, hx, hy, 11);
  gg.addColorStop(0, rgba(col, 0.55 * a)); gg.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(hx, hy, 11, 0, TAU); ctx.fill();
  ctx.fillStyle = rgba('#FFFFFF', 0.95 * a); ctx.beginPath(); ctx.arc(hx, hy, 2.1, 0, TAU); ctx.fill();
}

const PE = new Map();
// ön-yüklü yolculuk eğrisi: kısa yumuşak kalkış (r0 payı), sonra uzun üstel yavaşlama. u 0..1 → 0..1
function pullEase(u, r0 = 0.14, a = 3.6) {
  u = clamp(u);
  // hız profili: v(u) = ss(u/r0) · exp(-a·u); sayısal integral (küçük tablo)
  const key = r0 + '|' + a;
  if (!PE.has(key)) {
    const N = 400, tab = new Float64Array(N + 1); let s = 0; tab[0] = 0;
    for (let i = 1; i <= N; i++) { const x = (i - 0.5) / N; const v = C.ss(x / r0) * Math.exp(-a * x); s += v / N; tab[i] = s; }
    for (let i = 0; i <= N; i++) tab[i] /= s;
    PE.set(key, { tab, N });
  }
  const { tab, N } = PE.get(key); const f = u * N, i = Math.floor(f); if (i >= N) return 1;
  return lerp(tab[i], tab[i + 1], f - i);
}

// gök degradesi yalnız görünen dikdörtgene (core.sky 9000² alanı boyar; burada gereksiz)
function skyFill(ctx, stops, y0, y1, yMax = 1940) {
  const g = ctx.createLinearGradient(0, y0, 0, y1); stops.forEach(([o, c]) => g.addColorStop(o, c));
  ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, Math.min(1920, yMax));
}
// ---------- düzensiz kum tepesi sırası (S-135 iki ton): S11 ve S12'nin orta/uzak kumulları ----------
// Her tepe kendi siluetiyle üst üste biner; boy, genişlik, yön (a) ve sırt kıvrımı (rs) tepeye özeldir → eş aralıklı "pul" deseni olmaz.
// o: {base: x=>y (vadi tabanı), items:[{x,h,w,a,rs}], x0,x1,step, bottom, lit, shade, light, mist:{col,a,y0,y1}, px (1 ekran pikselinin tasarımdaki boyu)}
function duneItems(seed, o) { // o: {x0,x1,h,w (genişlik/boy), gap}; bir baş tepe + farklı boyda eşlikçiler
  const r = C.rnd(seed * 7919 + 101), out = []; let x = o.x0 + r() * o.h * 3;
  while (x < o.x1) {
    const q = r(), big = q > 0.72, low = q < 0.3; const h = o.h * (big ? 0.92 + 0.3 * r() : low ? 0.26 + 0.16 * r() : 0.45 + 0.3 * r()), w = h * (o.w || 3.4) * (low ? 1.9 : 1) * (0.8 + 0.5 * r());
    out.push({ x, h, w, a: 0.72 + 1.0 * r(), rs: 0.3 + 0.42 * r() }); x += w * ((o.gap || 1.25) * (0.55 + 1.1 * r()));
  }
  return out;
}
function bumpAt(d, x) { const u = (x - d.x) / d.w, k = u < 0 ? 1 / (d.a || 1) : (d.a || 1), q = Math.abs(u / k); return Math.exp(-Math.pow(q, 1.75)); }
function duneField(ctx, o) {
  const L = o.light || 1, base = o.base, x0 = o.x0, x1 = o.x1, st = o.step, bot = o.bottom, px = o.px || 1;
  const its = o.items.filter(d => d.x + d.w * 3 > x0 && d.x - d.w * 3 < x1).sort((a, b) => a.h - b.h);
  const cv = (d, x) => { const b = bumpAt(d, x), q = Math.abs(x - d.x) / d.w; return base(x) + d.h * 0.3 * (1 - b) - d.h * b + (q > 1.25 ? d.h * 2.6 * (q - 1.25) * (q - 1.25) : 0); };   // etek komşunun altına dalar (dikey kesik yok)
  const top = x => { let y = base(x); for (const d of its) y = Math.min(y, cv(d, x)); return y; };
  const sil = new Path2D(); sil.moveTo(x0, bot); for (let x = x0; x <= x1 + st; x += st) sil.lineTo(x, top(x)); sil.lineTo(x1 + st, bot); sil.closePath();
  ctx.fillStyle = o.lit; ctx.fill(sil);
  // her tepe iki çokgen: ışıklı yan (tepe → ışık yanı eteği) ve gölge yan (öbür etek → tepe → S kıvrımlı sırt çizgisi). Kırpma yok → hızlı.
  const pb = o.mist && o.mist.a >= 1 ? Math.min(bot, o.mist.y1 + 4 * px) : bot;   // tam pusun altı çizilmez
  for (const d of its) {
    const sg = Math.max(d.w / 9, st * 1.5), n = Math.max(6, Math.ceil(d.w * 3 / sg)), tx = d.x, ty = cv(d, tx), rs = (d.rs || 0.42) * d.w, H = d.h * 1.5;
    const sLine = p => { p.lineTo(tx, ty); p.bezierCurveTo(tx + L * rs * 0.06, ty + H * 0.28, tx + L * rs * 0.52, ty + H * 0.42, tx + L * rs * 0.72, ty + H * 0.7); p.bezierCurveTo(tx + L * rs * 0.86, ty + H * 0.9, tx + L * rs, ty + H * 1.1, tx + L * rs * 1.2, Math.max(pb, ty + H * 1.2)); };
    const lp = new Path2D(); lp.moveTo(tx + L * d.w * 3, pb); for (let i = 0; i <= n; i++) { const x = tx + L * d.w * 3 * (1 - i / n); lp.lineTo(x, Math.min(pb, cv(d, x)) - 0.4 * px); } sLine(lp); lp.closePath();
    ctx.fillStyle = o.lit; ctx.fill(lp);
    const sp = new Path2D(); sp.moveTo(tx - L * d.w * 3, pb); for (let i = 0; i <= n; i++) { const x = tx - L * d.w * 3 * (1 - i / n); sp.lineTo(x, Math.min(pb, cv(d, x)) - 0.4 * px); } sLine(sp); sp.closePath();
    ctx.fillStyle = o.shade; ctx.fill(sp);
  }
  if (o.mist) { const m = o.mist, g = ctx.createLinearGradient(0, m.y0, 0, m.y1); g.addColorStop(0, rgba(m.col, 0)); g.addColorStop(0.35, rgba(m.col, m.a * 0.35)); g.addColorStop(1, rgba(m.col, m.a)); ctx.fillStyle = g; ctx.fill(sil); }
  return top;
}
// ---------- kuru dal: kökten çatallanan, incelen, yaprak bırakmış çalı/ağaç dalı (ışığa bakan yanı ince açık) ----------
// {x,y,s,h,ang,seed,col,lit,t,sway,depth,light}
function dryBranch(ctx, o) {
  const s = o.s || 1, L = o.light || 1, r = C.rnd((o.seed || 1) * 331 + 17), t = o.t || 0, sw = o.sway == null ? 1 : o.sway, dep = o.depth || 5;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s); ctx.lineCap = 'round';
  if (o.shadow) { ctx.fillStyle = rgba(o.shadow, 0.35); ctx.beginPath(); ctx.ellipse(-L * 26, 2, 40, 4.5, 0, 0, TAU); ctx.fill(); }
  const go = (x, y, a, len, w, d) => {
    const a1 = a + (r() - 0.5) * 0.36 + (a > 0 ? -0.05 : 0.05), k = Math.sin(t * 1.5 + d * 0.8 + (o.seed || 1)) * 0.012 * sw * (dep - d + 1);
    const mx = x + Math.sin(a + k) * len * 0.5, my = y - Math.cos(a + k) * len * 0.5, ex = mx + Math.sin(a1 + k) * len * 0.5, ey = my - Math.cos(a1 + k) * len * 0.5, w1 = w * 0.66;
    const nx = Math.cos(a), ny = Math.sin(a), n2 = Math.cos(a1), m2 = Math.sin(a1);
    const strip = (p, q, col) => { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x + nx * w * p, y + ny * w * p); ctx.quadraticCurveTo(mx + nx * w * p * 0.85, my + ny * w * p * 0.85, ex + n2 * w1 * p, ey + m2 * w1 * p); ctx.lineTo(ex + n2 * w1 * q, ey + m2 * w1 * q); ctx.quadraticCurveTo(mx + nx * w * q * 0.85, my + ny * w * q * 0.85, x + nx * w * q, y + ny * w * q); ctx.closePath(); ctx.fill(); };
    strip(-0.5, 0.5, o.col); ctx.beginPath(); ctx.arc(ex, ey, w1 * 0.5, 0, TAU); ctx.fill();
    if (o.lit && w > 1.6) strip(L * 0.5, L * 0.14, o.lit);
    if (d <= 1) return;
    const n = d > 2 && r() > 0.55 ? 3 : 2;
    for (let i = 0; i < n; i++) { const sg = n === 2 ? (i ? 1 : -1) : i - 1; go(ex, ey, a1 + sg * (0.34 + 0.3 * r()) + (r() - 0.5) * 0.12, len * (0.62 + 0.2 * r()), w1 * (sg === 0 ? 0.95 : 0.78), d - 1); }
    if (d > 2 && r() > 0.35) { const sg = r() > 0.5 ? 1 : -1; go(mx, my, a + sg * (0.75 + 0.3 * r()), len * 0.42, w * 0.34, Math.min(2, d - 2)); }
  };
  go(0, 0, o.ang || 0, o.h || 70, o.w || 9, dep); ctx.restore();
}
// ---------- yakın yıkık kerpiç duvar parçası (ön plan silueti): basamaklı kırık üst kenar, ışık alan kapak, tuğla derzi, dipte moloz ----------
// {x,y (sol-dip), s, light, col, colSh, cap, joint, steps:[[x,h],...] (soldan sağa sütun başlangıcı ve yüksekliği), w}
function ruinWall(ctx, o) {
  const s = o.s || 1, L = o.light || 1, S = o.steps, w = o.w;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s); ctx.transform(1, o.tilt || 0, 0, 1, 0, 0);
  const p = new Path2D(); p.moveTo(S[0][0], 60); for (const [i, [x, h]] of S.entries()) { p.lineTo(x, -h); p.lineTo(i + 1 < S.length ? S[i + 1][0] : w, -h + (i % 2 ? 3 : -2)); } p.lineTo(w, 60); p.closePath();
  ctx.fillStyle = o.col; ctx.fill(p); ctx.save(); ctx.clip(p);
  ctx.fillStyle = rgba(o.joint, 0.55); const bh = 34, bw = 88;
  for (let r = 0, y = 26; y > -Math.max(...S.map(q => q[1])) - bh; y -= bh, r++) { ctx.fillRect(S[0][0] - 10, y, w - S[0][0] + 20, 2.6); for (let x = S[0][0] - 60 + (r % 2) * bw / 2; x < w; x += bw) if (hash(r * 3.7 + x * 0.013) > 0.25) ctx.fillRect(x + 6 * hash(r + x), y, 2.6, bh); }
  ctx.restore();
  for (const [i, [x, h]] of S.entries()) { // kapak: üst yüz + ışığa bakan kırık yan
    const xe = i + 1 < S.length ? S[i + 1][0] : w, dy = i % 2 ? 3 : -2; ctx.fillStyle = o.cap;
    ctx.beginPath(); ctx.moveTo(x, -h); ctx.lineTo(xe, -h + dy); ctx.lineTo(xe - 3, -h + dy + 9); ctx.lineTo(x + 2, -h + 9); ctx.closePath(); ctx.fill();
    const hn = L > 0 ? (i + 1 < S.length ? S[i + 1][1] : -60) : (i ? S[i - 1][1] : -60); if (h > hn + 4) { const xx = L > 0 ? xe : x; ctx.beginPath(); ctx.moveTo(xx, -h); ctx.lineTo(xx - L * 8, -h + 6); ctx.lineTo(xx - L * 8, -hn); ctx.lineTo(xx, -hn); ctx.closePath(); ctx.fill(); }
  }
  ctx.restore();
}
// ---------- yapraklı taç: üç tonlu öbekler, kenarlarında dışa bakan iki tonlu yapraklar ----------
// {x,y (taç merkezi), R, t, light, k (1 dolu → 0 dökülmüş), back, leaf, lit, hi, sway, seed, lod}
const CROWN = [[-0.62, 0.16, 0.4, 0], [0.64, 0.14, 0.4, 0], [0.02, 0.3, 0.4, 0], [-0.38, -0.3, 0.44, 1], [0.42, -0.32, 0.43, 1], [-0.86, -0.1, 0.32, 1], [0.88, -0.12, 0.31, 1], [0.02, -0.56, 0.42, 2], [-0.36, 0.02, 0.42, 2], [0.32, 0.04, 0.42, 2]];
function crown(ctx, o) {
  const k = o.k == null ? 1 : o.k; if (k <= 0.01) return; const L = o.light || 1, R = o.R, t = o.t || 0, sw = o.sway == null ? 1 : o.sway;
  const A0 = o.alpha == null ? 1 : o.alpha; ctx.save(); ctx.translate(o.x, o.y);
  for (const [i, [lx, ly, lr, z]] of CROWN.entries()) {
    const ki = clamp(k * 1.5 - 0.5 * hash(i * 3.7 + 1)); if (ki <= 0.01) continue;
    const ph = hash(i * 5.1) * TAU, cx = lx * R + K.wob(t, 3.1, ph) * R * 0.02 * sw, cy = ly * R * 0.82 + K.wob(t, 2.6, ph + 2) * R * 0.012 * sw, r = lr * R * (0.55 + 0.45 * ki);
    const base = z === 0 ? o.back : o.leaf, lt = z === 0 ? o.leaf : o.lit; ctx.globalAlpha = clamp(ki * 1.6) * A0;
    const n = o.lod ? 0 : 22;
    for (let j = 0; j < n; j++) { const a = (j / n) * TAU + ph + 0.2 * hash(i * 9 + j), litS = Math.cos(a) * L - Math.sin(a) * 0.7 > -0.1; const l = r * (0.26 + 0.1 * hash(i * 7 + j * 3)) * (0.4 + 0.6 * ki);
      Z.ovalLeaf(ctx, cx + Math.cos(a) * r * 0.9, cy + Math.sin(a) * r * 0.9, a + Math.PI / 2 + (j % 2 ? 0.85 : -0.75) + 0.5 * (hash(i + j * 2.3) - 0.5) + K.wob(t, 2.1, j + ph) * 0.06 * sw, l, l * 0.42, litS ? lt : base, litS ? (z === 2 ? o.hi : o.lit) : o.leaf, L); }
    const p = new Path2D(); p.arc(cx, cy, r, 0, TAU); ctx.fillStyle = base; ctx.fill(p);
    ctx.save(); ctx.clip(p); ctx.fillStyle = lt; ctx.beginPath(); ctx.arc(cx + L * r * 0.3, cy - r * 0.26, r * 0.98, 0, TAU); ctx.fill(); ctx.restore();
    if (!o.lod && z) for (let j = 0; j < 6; j++) { const a = -Math.PI / 2 + L * (0.5 + (hash(i * 4 + j) - 0.5) * 2.4), d = r * (0.2 + 0.55 * hash(i * 6 + j * 5)), l = r * 0.26; Z.ovalLeaf(ctx, cx + Math.cos(a) * d, cy + Math.sin(a) * d, a + Math.PI / 2 + (hash(j + i) - 0.5), l, l * 0.3, lt, o.hi, L); }
  }
  ctx.restore();
}
module.exports = { crown, bumpAt, ruinWall, dryBranch, duneItems, duneField, skyFill, breath, heartPulse, heartLight, heartPos, spark, groundGlow, palmsUp, shootingStar, pullEase };
