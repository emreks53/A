// G3 ortak yardımcıları (S07). S-135 "Atmosferik Katmanlar": düz, keskin kenarlı iki-üç ton; kontur yok.
// İçerik: katmanlı log-paralaks kamera, Türk kahvesi fincanı (gövde / ağız / iç duvar / kulp / tabak), gümüş iğne (deliği bir
// "pencere"), uzak düşman atlı silueti, ağaca konan küçük kuş, iki tonlu yaprak, beş taç yapraklı çiçek.
'use strict';
const C = require('../core');
const F = require('../figure');   // figure.js head() düzeltildi (ana ajan): özgün modül doğrudan kullanılır
const { Path2D } = require('@napi-rs/canvas');
const { mix, rgba, clamp, lerp } = C;
const TAU = Math.PI * 2;

const ss = k => { k = clamp(k); return k * k * (3 - 2 * k); };
// hafif taşıp oturan (c1 taşma payı; 0.8 → ~%4, 1.5 → ~%10)
function easeSettle(t, c1 = 0.8) { t = clamp(t); const c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); }
// Hermite eğrisi: ks = [[t, v, v'], ...]
function herm(ks, t) {
  if (t <= ks[0][0]) return ks[0][1] + ks[0][2] * (t - ks[0][0]);
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) {
    const [ta, va, da] = ks[i - 1], [tb, vb, db] = ks[i], h = tb - ta, u = (t - ta) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * va + (u3 - 2 * u2 + u) * h * da + (-2 * u3 + 3 * u2) * vb + (u3 - u2) * h * db;
  }
  const k = ks[ks.length - 1]; return k[1] + k[2] * (t - k[0]);
}

// ---------- LOG-PARALAKS KAMERA ----------
// Dünya noktası A (p=1 katmanında) ekranda S'de, yakınlaşma z. p katmanı: ölçek z^p (uzak katman büyük yakınlaşmada da
// fiziksel olarak az büyür), öteleme paralaksı core.Cam ile aynı (merkez 540 + (cx-540)·p).
class LCam {
  constructor(ax, ay, sx, sy, z) { this.z = z; this.cx = ax - (sx - C.W / 2) / z; this.cy = ay - (sy - C.H / 2) / z; }
  zp(p) { return Math.pow(this.z, p); }
  apply(ctx, p) {
    const zz = this.zp(p), mx = C.W / 2 + (this.cx - C.W / 2) * p, my = C.H / 2 + (this.cy - C.H / 2) * p;
    ctx.translate(C.W / 2, C.H / 2); ctx.scale(zz, zz); ctx.translate(-mx, -my);
  }
  layer(ctx, p, fn) { ctx.save(); this.apply(ctx, p); fn(); ctx.restore(); }
  toScreen(x, y, p = 1) { const zz = this.zp(p), mx = C.W / 2 + (this.cx - C.W / 2) * p, my = C.H / 2 + (this.cy - C.H / 2) * p; return [C.W / 2 + (x - mx) * zz, C.H / 2 + (y - my) * zz]; }
  toWorld(sx, sy, p = 1) { const zz = this.zp(p), mx = C.W / 2 + (this.cx - C.W / 2) * p, my = C.H / 2 + (this.cy - C.H / 2) * p; return [mx + (sx - C.W / 2) / zz, my + (sy - C.H / 2) / zz]; }
}

// ---------- stadyum (iğne deliği) ----------
function stadium(cx, cy, w, h, p) {
  p = p || new Path2D(); const r = w / 2, y0 = cy - h / 2 + r, y1 = cy + h / 2 - r;
  p.moveTo(cx - r, y0); p.arc(cx, y0, r, Math.PI, 0, false); p.lineTo(cx + r, y1); p.arc(cx, y1, r, 0, Math.PI, false); p.closePath();
  return p;
}

// =====================================================================================================================
// TÜRK KAHVESİ FİNCANI — önden, hafif yukarıdan (ağız elipsi b/a ≈ 0.3). Işık sağdan (L=+1). Kulp solda (sx=-1).
// o: {x, y: ağız elipsi merkezi, a (ağız yarıçapı), k (b/a), h (ağızdan gövde dibine), L, sx,
//     rimK 0..1 (kum ağızdan aşağı çekilir: ağız kenarı + iç duvar belirir), handle 0..1 (kulp açılır), saucer: true}
// Biçim: ağızda en geniş, aşağı doğru hafifçe daralan gövde; dipte yuvarlatılmış köşe ve küçük halka ayak; ince altın şerit.
// =====================================================================================================================
const CUP_COL = {
  sh: '#D2D4E0', shDk: '#C3C5D4', mid: '#ECEAE8', lit: '#FFFEFA', hi: '#FFFFFF', refl: '#E9DCCB',
  gold: '#D6A243', goldLit: '#F3CC72', goldSh: '#A5782E',
  inner: '#F4F1EC', innerSh: '#D9D8DF', rim: '#FFFFFF', rimSh: '#E2E2EA',
  sauc: '#F7F5F1', saucSh: '#D4D6E0', saucDk: '#BFC2D0', saucRim: '#FFFFFF', shadow: '#B9BDCD',
};
const CUPK = 0.3;
// v 0 (ağız) → 1 (gövde dibi). yarıçap ve kesit elipsi (alt kesitler perspektifle biraz daha yuvarlak)
function cupR(o, v) { const bot = o.bot || 0.74; const vv = clamp(v); let r = o.a * lerp(1, bot, Math.pow(vv, 1.5)); if (v > 0.86) { const u = (v - 0.86) / 0.14; r *= 1 - 0.16 * u * u; } return r; }
function cupY(o, v) { return o.y + o.h * v; }
function cupK(o, v) { return (o.k || CUPK) + 0.035 * clamp(v); }
// gövde siluetinin yolu
function cupBodyPath(o) {
  const p = new Path2D(), N = 30;
  p.moveTo(o.x - o.a, o.y);
  for (let i = 1; i <= N; i++) { const v = i / N; p.lineTo(o.x - cupR(o, v), cupY(o, v)); }
  const rb = cupR(o, 1), yb = cupY(o, 1), kb = cupK(o, 1);
  for (let i = 0; i <= 28; i++) { const a = Math.PI - Math.PI * i / 28; p.lineTo(o.x + Math.cos(a) * rb, yb + Math.sin(a) * rb * kb); }
  for (let i = N; i >= 0; i--) { const v = i / N; p.lineTo(o.x + cupR(o, v), cupY(o, v)); }
  const k0 = cupK(o, 0);
  for (let i = 0; i <= 36; i++) { const a = Math.PI * i / 36; p.lineTo(o.x + Math.cos(a) * o.a, o.y + Math.sin(a) * o.a * k0); }
  p.closePath();
  return p;
}
// silindir üzerinde θ1..θ2 dikey dilim (önden: x = cx + r·sinθ, y = yv + cosθ·r·k)
function cylBand(o, th1, th2, v0 = -0.02, v1 = 1.12) {
  const p = new Path2D(), N = 30;
  const pt = (v, th) => { const vv = clamp(v); const r = cupR(o, vv), k = cupK(o, vv); const yy = cupY(o, vv) + (v > 1 ? (v - 1) * o.h : 0) + (v < 0 ? v * o.h : 0); return [o.x + r * Math.sin(th), yy + Math.cos(th) * r * k]; };
  for (let i = 0; i <= N; i++) { const q = pt(lerp(v0, v1, i / N), th1); if (i === 0) p.moveTo(q[0], q[1]); else p.lineTo(q[0], q[1]); }
  for (let i = N; i >= 0; i--) { const q = pt(lerp(v0, v1, i / N), th2); p.lineTo(q[0], q[1]); }
  p.closePath(); return p;
}
// gövdeyi saran yatay şerit (yakın yarı): v0..v1
function ringBand(o, v0, v1, grow = 1.004) {
  const p = new Path2D(), N = 44;
  for (let i = 0; i <= N; i++) { const a = Math.PI - Math.PI * i / N; const r = cupR(o, v0) * grow, k = cupK(o, v0); const q = [o.x + Math.cos(a) * r, cupY(o, v0) + Math.sin(a) * r * k]; if (i === 0) p.moveTo(q[0], q[1]); else p.lineTo(q[0], q[1]); }
  for (let i = 0; i <= N; i++) { const a = Math.PI * i / N; const r = cupR(o, v1) * grow, k = cupK(o, v1); p.lineTo(o.x + Math.cos(a) * r, cupY(o, v1) + Math.sin(a) * r * k); }
  p.closePath(); return p;
}
function saucerGeom(o) { const A = o.a * (o.sauc || 1.64), k = cupK(o, 1) + 0.03; const sy = cupY(o, 1) + o.a * cupK(o, 1) * 0.55 + o.h * 0.05; return { x: o.x, y: sy, A, B: A * k, th: o.a * 0.075 }; }
function saucer(ctx, o) {
  const c = o.col || CUP_COL, L = o.L || 1, S = saucerGeom(o);
  // alt kalınlık (yakın kenar, gölgede) → üst yüz → iç çanak (hafif gölgeli) → altın çizgi
  ctx.fillStyle = c.saucDk; ctx.beginPath(); ctx.ellipse(S.x, S.y + S.th * 0.62, S.A * 0.985, S.B * 0.985, 0, 0, Math.PI); ctx.lineTo(S.x - S.A * 0.985, S.y); ctx.fill();
  ctx.beginPath(); ctx.ellipse(S.x, S.y + S.th * 0.62, S.A * 0.985, S.B * 0.985, 0, 0, TAU); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.ellipse(S.x, S.y + S.th * 0.62, S.A * 0.985, S.B * 0.985, 0, 0, TAU); ctx.clip();
  ctx.fillStyle = c.saucSh; ctx.fillRect(S.x + L * S.A * 0.25 - (L > 0 ? 0 : S.A * 2), S.y - 2, S.A * 2, S.B * 2); ctx.restore();
  ctx.fillStyle = c.saucRim; ctx.beginPath(); ctx.ellipse(S.x, S.y, S.A, S.B, 0, 0, TAU); ctx.fill();
  // kenar halkasının gölge yanı (sol-uzak)
  ctx.save(); ctx.beginPath(); ctx.ellipse(S.x, S.y, S.A, S.B, 0, 0, TAU); ctx.clip();
  ctx.fillStyle = c.sauc; ctx.beginPath(); ctx.ellipse(S.x - L * S.A * 0.06, S.y - S.B * 0.05, S.A * 0.97, S.B * 0.94, 0, 0, TAU); ctx.fill();
  // iç çanak: biraz aşağıda, gölgeli uzak yarı (çukur)
  const wA = S.A * 0.74, wB = S.B * 0.72, wy = S.y + S.B * 0.05;
  ctx.fillStyle = c.saucSh; ctx.beginPath(); ctx.ellipse(S.x, wy, wA, wB, 0, 0, TAU); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.ellipse(S.x, wy, wA, wB, 0, 0, TAU); ctx.clip();
  ctx.fillStyle = c.sauc; ctx.beginPath(); ctx.ellipse(S.x + L * wA * 0.05, wy + wB * 0.22, wA * 1.02, wB * 0.95, 0, 0, TAU); ctx.fill();
  ctx.restore();
  ctx.restore();
  // altın çizgi: tabağın dış kenarına yakın ince halka (yakın yay ışıkta, uzak-sol yay gölgede)
  ctx.lineWidth = Math.max(0.8, S.A * 0.0085);
  ctx.strokeStyle = rgba(c.gold, 0.95); ctx.beginPath(); ctx.ellipse(S.x, S.y, S.A * 0.955, S.B * 0.945, 0, 0, TAU); ctx.stroke();
  ctx.strokeStyle = rgba(c.goldLit, 0.85); ctx.beginPath(); ctx.ellipse(S.x, S.y, S.A * 0.955, S.B * 0.945, 0, -Math.PI * 0.45, 0.35); ctx.stroke();
  ctx.strokeStyle = rgba(c.goldSh, 0.6); ctx.beginPath(); ctx.ellipse(S.x, S.y, S.A * 0.955, S.B * 0.945, 0, Math.PI * 0.7, Math.PI * 1.5); ctx.stroke();
  return S;
}
// fincanın gövdesi, kulpu, ağız içi (iç duvar). Kum (iç dünya) bundan sonra sandEllipse içine çizilir, sonra cupRim.
function cupBack(ctx, o) {
  const c = o.col || CUP_COL, L = o.L || 1, s = L;
  if (o.saucer !== false) {
    const S = saucer(ctx, o);
    // fincanın tabağa düşen gölgesi (ışık sağ-üstten → sola): ayak çevresinde düz, keskin kenarlı yumuşak ton
    const rb = cupR(o, 1), kb = cupK(o, 1);
    ctx.save(); ctx.beginPath(); ctx.ellipse(S.x, S.y, S.A, S.B, 0, 0, TAU); ctx.clip();
    ctx.fillStyle = rgba(c.shadow, 0.42); ctx.beginPath(); ctx.ellipse(o.x - L * rb * 0.32, cupY(o, 1) + rb * kb * 0.75, rb * 0.98, rb * kb * 0.95, 0, 0, TAU); ctx.fill();
    ctx.restore();
  }
  // ayak halkası (gövdenin altında kısa, dar)
  const rb = cupR(o, 1), yb = cupY(o, 1), kb = cupK(o, 1), fr = rb * 0.72, fh = o.h * 0.045;
  ctx.fillStyle = c.sh; ctx.beginPath(); ctx.ellipse(o.x, yb + fh, fr, fr * kb, 0, 0, Math.PI); ctx.lineTo(o.x - fr, yb); ctx.lineTo(o.x + fr, yb); ctx.closePath(); ctx.fill();
  ctx.fillStyle = c.mid; ctx.beginPath(); ctx.moveTo(o.x + fr * 0.2 * s, yb); ctx.ellipse(o.x, yb + fh, fr, fr * kb, 0, s > 0 ? 0 : Math.PI * 0.6, s > 0 ? Math.PI * 0.4 : Math.PI); ctx.lineTo(o.x + s * fr * 0.2, yb); ctx.closePath(); ctx.fill();
  const body = cupBodyPath(o);
  if (o.handle > 0.001) cupHandle(ctx, o);
  ctx.fillStyle = c.mid; ctx.fill(body);
  ctx.save(); ctx.clip(body);
  // düz ton dilimleri (S-135 kubbe dilimi gibi): gölge yan, yarı gölge, ışık, ışık kenarı; karşı kenarda kumdan sıcak yansıma
  ctx.fillStyle = c.sh; ctx.fill(cylBand(o, -s * Math.PI / 2 - 0.3, -s * 0.5));
  ctx.fillStyle = c.shDk; ctx.fill(cylBand(o, -s * 1.22, -s * 0.86));
  ctx.fillStyle = mix(c.sh, c.mid, 0.5); ctx.fill(cylBand(o, -s * 0.5, -s * 0.16));
  ctx.fillStyle = rgba(c.refl, 0.9); ctx.fill(cylBand(o, -s * Math.PI / 2 - 0.3, -s * 1.38));
  ctx.fillStyle = c.lit; ctx.fill(cylBand(o, s * 0.2, s * 1.2));
  ctx.fillStyle = c.hi; ctx.fill(cylBand(o, s * 0.5, s * 0.66));
  ctx.fillStyle = mix(c.lit, c.sh, 0.25); ctx.fill(cylBand(o, s * 1.2, s * Math.PI / 2 + 0.3));
  // dipte yuvarlak köşenin altı (yere bakan yüz) bir ton koyu
  ctx.fillStyle = rgba(c.shDk, 0.55); ctx.fill(ringBand(o, 0.93, 1.02, 1.01));
  // altın şerit: dudak altında ince bant
  const g0 = o.gold0 == null ? 0.045 : o.gold0, g1 = o.gold1 == null ? 0.07 : o.gold1;
  const gb = ringBand(o, g0, g1, 1.006);
  ctx.fillStyle = c.gold; ctx.fill(gb);
  ctx.save(); ctx.clip(gb);
  ctx.fillStyle = c.goldSh; ctx.fill(cylBand(o, -s * Math.PI / 2 - 0.3, -s * 0.5));
  ctx.fillStyle = c.goldLit; ctx.fill(cylBand(o, s * 0.2, s * 1.0));
  ctx.restore();
  // ikinci ince altın çizgi (dibe yakın)
  const gl = ringBand(o, 0.885, 0.895, 1.006); ctx.fillStyle = rgba(c.gold, 0.9); ctx.fill(gl);
  ctx.restore();
  if (o.mouth !== false) cupMouth(ctx, o);
}
// ağız içi: iç duvar (kum çekilince uzak yay boyunca görünen hilal)
function cupMouth(ctx, o) {
  const c = o.col || CUP_COL, L = o.L || 1;
  const rk = clamp(o.rimK == null ? 1 : o.rimK);
  if (rk > 0.001) {
    const k0 = cupK(o, 0);
    const mouth = new Path2D(); mouth.ellipse(o.x, o.y, o.a, o.a * k0, 0, 0, TAU);
    ctx.save(); ctx.clip(mouth);
    ctx.fillStyle = c.inner; ctx.fill(mouth);
    // iç duvarın ışıktan uzak (sağ) iç yüzü gölgeli: ışık sağdan gelir → sağ iç duvar güneşe sırtını döner
    ctx.fillStyle = c.innerSh; ctx.beginPath(); ctx.ellipse(o.x + L * o.a * 0.62, o.y - o.a * k0 * 0.1, o.a * 0.72, o.a * k0 * 1.35, 0, 0, TAU); ctx.fill();
    ctx.restore();
  }
}
// kumun (iç dünyanın) dolduğu elips: rimK ile ağızdan aşağı/içeri çekilir
function sandEllipse(o) {
  const rk = clamp(o.rimK == null ? 1 : o.rimK), k0 = cupK(o, 0);
  const d = (o.sandD || 0.145) * o.h * rk;           // kum yüzeyinin ağızdan derinliği
  const lip = (o.lip || 0.03) * o.a * rk;             // dudak kalınlığı
  const r = cupR(o, d / o.h) - lip;
  return { x: o.x, y: o.y + d, a: r, b: r * cupK(o, d / o.h), d, lip };
}
// ağız kenarı (dudak halkası), kum çizildikten sonra
function cupRim(ctx, o) {
  const c = o.col || CUP_COL, L = o.L || 1, rk = clamp(o.rimK == null ? 1 : o.rimK);
  if (rk <= 0.001) return;
  const k0 = cupK(o, 0), t = (o.lip || 0.03) * o.a * rk;
  const ring = new Path2D(); ring.ellipse(o.x, o.y, o.a, o.a * k0, 0, 0, TAU); ring.ellipse(o.x, o.y, o.a - t, (o.a - t) * k0, 0, 0, TAU);
  ctx.save(); ctx.globalAlpha = ss(rk * 1.4);
  ctx.fillStyle = c.rim; ctx.fill(ring, 'evenodd');
  ctx.save(); ctx.clip(ring, 'evenodd'); ctx.fillStyle = c.rimSh; ctx.beginPath(); ctx.ellipse(o.x - L * o.a * 0.7, o.y - o.a * k0 * 0.55, o.a * 0.6, o.a * k0 * 0.95, 0, 0, TAU); ctx.fill(); ctx.restore();
  ctx.restore();
}
// kulp: Türk kahvesi fincanının küçük kulak halkası (üstte gövdeye kalın bağlanır, dışa ve aşağı kıvrılır). handle 0..1 açılır.
function cupHandle(ctx, o) {
  const c = o.col || CUP_COL, L = o.L || 1, sx = o.sx || -1, k = clamp(o.handle);
  const v1 = 0.12, v2 = 0.58; const y1 = cupY(o, v1), y2 = cupY(o, v2);
  const x1 = o.x + sx * cupR(o, v1) * 0.96, x2 = o.x + sx * cupR(o, v2) * 0.96;
  const R = o.a, out = R * 0.3 * k, th = R * 0.08, dy = y2 - y1;
  const P = (u, w) => {
    const ax = x1, ay = y1 + th * 0.2, bx = x1 + sx * out * 1.3, by = y1 - dy * 0.18, cx2 = x2 + sx * out * 1.2, cy2 = y2 - dy * 0.02, dx = x2, dy2 = y2 - th * 0.3;
    const m = 1 - u, X = m * m * m * ax + 3 * m * m * u * bx + 3 * m * u * u * cx2 + u * u * u * dx, Y = m * m * m * ay + 3 * m * m * u * by + 3 * m * u * u * cy2 + u * u * u * dy2;
    const tx = 3 * m * m * (bx - ax) + 6 * m * u * (cx2 - bx) + 3 * u * u * (dx - cx2), ty = 3 * m * m * (by - ay) + 6 * m * u * (cy2 - by) + 3 * u * u * (dy2 - cy2);
    const tl = Math.hypot(tx, ty) || 1; return [X - ty / tl * w * sx, Y + tx / tl * w * sx];
  };
  const W = u => th * (1.2 - 0.55 * u) * (0.3 + 0.7 * k);
  const N = 32, outer = [], inner = [];
  for (let i = 0; i <= N; i++) { const u = i / N; outer.push(P(u, W(u))); inner.push(P(u, -W(u))); }
  const p = new Path2D(); p.moveTo(outer[0][0], outer[0][1]); for (const q of outer) p.lineTo(q[0], q[1]); for (let i = N; i >= 0; i--) p.lineTo(inner[i][0], inner[i][1]); p.closePath();
  ctx.fillStyle = sx * L > 0 ? c.mid : c.sh; ctx.fill(p);
  ctx.save(); ctx.clip(p);
  // üst-dış yarı (göğe bakan) açık, iç-alt yarı gölge; keskin ayrım
  const half = new Path2D(); half.moveTo(outer[0][0], outer[0][1]); for (const q of outer) half.lineTo(q[0], q[1]);
  for (let i = N; i >= 0; i--) { const m = P(i / N, W(i / N) * 0.1); half.lineTo(m[0], m[1]); } half.closePath();
  ctx.fillStyle = sx * L > 0 ? c.lit : c.mid; ctx.fill(half);
  ctx.fillStyle = rgba(c.hi, 0.85); const hl = new Path2D(); for (let i = 3; i <= 13; i++) { const q = P(i / N, W(i / N) * 0.75); if (i === 3) hl.moveTo(q[0], q[1]); else hl.lineTo(q[0], q[1]); }
  for (let i = 13; i >= 3; i--) { const q = P(i / N, W(i / N) * 0.4); hl.lineTo(q[0], q[1]); } hl.closePath(); ctx.fill(hl);
  ctx.restore();
}

// =====================================================================================================================
// İĞNE — dik, gümüş; S-135 düz dilimler (gölge kenarı, gölge, orta, ışık, ince parlaklık, kenar ışığı). Göz: stadyum yarık;
// iç kenar yüzleri (sol iç yüz ışıklı, sağ iç yüz gölgeli) ve gözün üstünde/altında ince oluk.
// o: {x, top, bot, w (gövde eni), eyeY, eyeW, eyeH, L, inner(ctx) → deliğin içi (pencere)}
// =====================================================================================================================
const NEEDLE_COL = { dk: '#434B5B', sh: '#5A6374', mid: '#7D8696', lit: '#A9B2BF', hi: '#E2E8EF', rim: '#757F8E', warm: '#9E8E86', groove: '#5D6676', bevelSh: '#424957', bevelLit: '#98A1AF' };
function needleW(o, y) {
  const u = clamp((y - o.top) / (o.bot - o.top));
  const flare = 1 + 0.16 * Math.exp(-Math.pow((y - o.eyeY) / (o.eyeH * 0.62), 2));
  return o.w / 2 * (1 - 0.1 * u) * flare;
}
function needlePath(o) {
  const p = new Path2D(), x = o.x, top = o.top, bot = o.bot, hw = o.w / 2 * 1.08, headH = o.w * 1.1;
  const n = 140, dy = (bot - (top + headH)) / n;
  p.moveTo(x - needleW(o, top + headH), top + headH);
  p.bezierCurveTo(x - hw, top + headH * 0.3, x - hw * 0.5, top, x, top);
  p.bezierCurveTo(x + hw * 0.5, top, x + hw, top + headH * 0.3, x + needleW(o, top + headH), top + headH);
  for (let i = 0; i <= n; i++) { const y = top + headH + dy * i; p.lineTo(x + needleW(o, y), y); }
  for (let i = n; i >= 0; i--) { const y = top + headH + dy * i; p.lineTo(x - needleW(o, y), y); }
  p.closePath();
  return p;
}
function needle(ctx, o) {
  const c = o.col || NEEDLE_COL, L = o.L || 1, x = o.x, s = L;
  const body = needlePath(o);
  const eye = stadium(x, o.eyeY, o.eyeW, o.eyeH);
  ctx.save(); ctx.clip(body);
  ctx.fillStyle = c.mid; ctx.fill(body);
  const band = (f0, f1, col) => {
    const q = new Path2D(), y0 = o.top - 4, y1 = o.bot + 4, n = 90;
    for (let i = 0; i <= n; i++) { const y = lerp(y0, y1, i / n); const w = needleW(o, Math.max(y, o.top + o.w)); if (i === 0) q.moveTo(x + w * f0, y); else q.lineTo(x + w * f0, y); }
    for (let i = n; i >= 0; i--) { const y = lerp(y0, y1, i / n); const w = needleW(o, Math.max(y, o.top + o.w)); q.lineTo(x + w * f1, y); }
    q.closePath(); ctx.fillStyle = col; ctx.fill(q);
  };
  band(-s * 1.3, -s * 0.42, c.sh);
  band(-s * 1.3, -s * 0.8, c.dk);
  band(-s * 1.3, -s * 0.94, rgba(c.warm, 0.85));      // gölge kenarında kumdan sıcak yansıma
  band(s * 0.46, s * 0.74, c.lit);
  band(s * 0.57, s * 0.605, c.hi);                     // ince parlak çizgi
  band(s * 0.86, s * 1.3, c.rim);
  // baş: yuvarlak tepede küçük parlak benek
  ctx.fillStyle = rgba(c.hi, 0.95); ctx.beginPath(); ctx.ellipse(x + s * o.w * 0.2, o.top + o.w * 0.42, o.w * 0.1, o.w * 0.2, 0, 0, TAU); ctx.fill();
  // göze inen ince oluklar (gözün üstünde kısa, altında uzun)
  ctx.fillStyle = c.groove;
  ctx.fill(stadium(x - s * o.eyeW * 0.04, o.eyeY + o.eyeH * 0.5 + o.eyeH * 0.42, o.eyeW * 0.2, o.eyeH * 0.9));
  ctx.fill(stadium(x - s * o.eyeW * 0.04, o.eyeY - o.eyeH * 0.5 - o.eyeH * 0.14, o.eyeW * 0.2, o.eyeH * 0.32));
  ctx.restore();
  // göz: içi pencere
  if (o.inner) { ctx.save(); ctx.clip(stadium(x, o.eyeY, o.eyeW * 0.88, o.eyeH - o.eyeW * 0.045)); o.inner(ctx); ctx.restore(); }   // iç kenar yüzlerinin altında biter: yarığın dış kenarında yeşil çizgi sızmaz
  // gözün iç kenar yüzleri (yarığın kalınlığı): ışığa bakan iç yüz (sol iç duvar) açık, karşı iç yüz koyu
  const bw = o.eyeW * 0.15;
  ctx.save(); ctx.clip(eye);
  const inEye = (dx, w, h, col) => { ctx.fillStyle = col; ctx.fill(stadium(x + dx, o.eyeY, w, h)); };
  ctx.globalCompositeOperation = 'source-over';
  const r = new Path2D(); r.rect(x - o.eyeW, o.eyeY - o.eyeH, o.eyeW * 2, o.eyeH * 2); stadium(x + s * bw * 0.9, o.eyeY + bw * 0.5, o.eyeW - bw * 0.9, o.eyeH - bw * 1.2, r);
  ctx.fillStyle = s > 0 ? c.bevelLit : c.bevelSh; ctx.fill(r, 'evenodd');
  const r2 = new Path2D(); r2.rect(x - o.eyeW, o.eyeY - o.eyeH, o.eyeW * 2, o.eyeH * 2); stadium(x - s * bw * 0.55, o.eyeY, o.eyeW - bw * 0.55, o.eyeH - bw * 0.5, r2);
  ctx.fillStyle = s > 0 ? c.bevelSh : c.bevelLit; ctx.fill(r2, 'evenodd');
  void inEye;
  ctx.restore();
  return eye;
}

// ---------- DÜŞMAN ATLI SİLUETİ (uzak, sade; mızraklı) ----------
// o: {x, y (toynak hizası), s, dir, col (at), col2 (binici; verilmezse at renginden açılır), colFar (uzak bacaklar), t, ph, step (adım fazı, 1 = tam adım)}
// yerel birim: at ~70 genişlik, toplam boy ~130 (mızrak ucu). Bacaklar eklemli (diz/dirsek + bilek + toynak), dört vuruşlu yürüyüş.
function rider(ctx, o) {
  const s = o.s || 1, d = o.dir || 1, t = o.t || 0, ph = o.ph || 0, st = o.step || 0;
  const col = o.col, c2 = o.col2 || mix(col, '#C3A9B4', 0.36), cf = o.colFar || mix(col, '#D9B08C', 0.3), sp = o.colSpear || col;
  const bob = 0.7 * Math.sin(st * TAU * 2 + ph), hb = 1.5 * Math.sin(st * TAU * 2 + ph + 0.8) + 0.6 * Math.sin(t * 1.3 + ph), flut = Math.sin(t * 3.1 + ph);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * d, s); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  // bir uzuv: üst parça (kalın → ince), alt parça (ince), toynak. Ayak yere y=0'da basar.
  const seg = (x0, y0, x1, y1, w0, w1) => { const dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l; ctx.beginPath(); ctx.moveTo(x0 + nx * w0, y0 + ny * w0); ctx.lineTo(x1 + nx * w1, y1 + ny * w1); ctx.arc(x1, y1, w1, Math.atan2(ny, nx), Math.atan2(-ny, -nx), true); ctx.lineTo(x0 - nx * w0, y0 - ny * w0); ctx.closePath(); ctx.fill(); ctx.beginPath(); ctx.arc(x1, y1, w1, 0, TAU); ctx.fill(); };
  const leg = (hx, hy, f, hind, c) => {
    const u = ((st + f) % 1 + 1) % 1, stance = u < 0.62, k = stance ? u / 0.62 : (u - 0.62) / 0.38;
    const fx = stance ? lerp(9, -9, k) : lerp(-9, 9, k * k * (3 - 2 * k)), lift = stance ? 0 : 7 * Math.sin(Math.PI * k);
    const ax = hx + fx + (hind ? -2 : 1), ay = -2.6 - lift, L1 = hind ? 16 : 14.5, L2 = hind ? 16.5 : 14.5;
    // iki parçalı ters kinematik: ön bacakta diz öne, arka bacakta dirsek (iç diz) arkaya kırılır
    const dx = ax - hx, dy = ay - hy, D = Math.min(Math.hypot(dx, dy), L1 + L2 - 0.05), al = Math.acos(clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1)), b = Math.atan2(dx, dy) + (hind ? -al : al), kx = hx + Math.sin(b) * L1, ky = hy + Math.cos(b) * L1;
    ctx.fillStyle = c; seg(hx, hy, kx, ky, hind ? 5.6 : 4.2, 2.1); seg(kx, ky, ax, ay, 2.1, 1.35);
    ctx.beginPath(); ctx.moveTo(ax - 1.5, ay - 0.6); ctx.lineTo(ax + 1.7, ay - 0.6); ctx.lineTo(ax + 3.1, ay + 2.6); ctx.lineTo(ax - 2.1, ay + 2.6); ctx.closePath(); ctx.fill();
  };
  leg(18.5, -31 + bob * 0.4, 0.75, false, cf); leg(-14, -32 + bob * 0.4, 0.5, true, cf);           // uzak bacaklar (bir ton açık)
  ctx.fillStyle = col;
  // kuyruk
  ctx.beginPath(); ctx.moveTo(-22, -44 + bob); ctx.bezierCurveTo(-30 - flut, -44, -33 - flut * 1.6, -30, -30 - flut * 2, -15); ctx.bezierCurveTo(-27 - flut, -24, -26, -32, -21, -37 + bob); ctx.closePath(); ctx.fill();
  leg(15, -31 + bob * 0.4, 0.25, false, col); leg(-18, -33 + bob * 0.4, 0, true, col);
  // gövde: sağrı, bel, göğüs
  ctx.save(); ctx.translate(0, bob * 0.6);
  ctx.beginPath(); ctx.moveTo(-24.5, -38); ctx.bezierCurveTo(-25, -30, -18, -26.5, -9, -26); ctx.bezierCurveTo(2, -23.5, 12, -24, 20, -29); ctx.bezierCurveTo(26, -34, 24, -44, 16, -46);
  ctx.bezierCurveTo(6, -44.5, -6, -44, -12, -46); ctx.bezierCurveTo(-20, -48, -25, -45, -24.5, -38); ctx.closePath(); ctx.fill();
  // boyun + baş (kulak, çene, burun)
  ctx.beginPath(); ctx.moveTo(11, -45); ctx.bezierCurveTo(16, -52, 19, -60, 26, -65 + hb); ctx.lineTo(26.5, -69.5 + hb); ctx.lineTo(29.6, -65 + hb); ctx.bezierCurveTo(33, -62.5 + hb, 37, -57 + hb, 40, -53.5 + hb);
  ctx.quadraticCurveTo(41, -50 + hb, 37.4, -49.6 + hb); ctx.bezierCurveTo(34, -51 + hb, 31, -53 + hb, 28.6, -53 + hb); ctx.bezierCurveTo(27, -46, 26, -40, 22, -31); ctx.closePath(); ctx.fill();
  // yele
  ctx.beginPath(); ctx.moveTo(26, -66 + hb); ctx.bezierCurveTo(18, -63 - flut * 0.4, 12, -55, 8, -45); ctx.lineTo(14, -45); ctx.bezierCurveTo(16, -54, 20, -60, 26, -66 + hb); ctx.closePath(); ctx.fill();
  // mızrak: üzengide duran dip, elden geçer
  const sw = Math.sin(t * 1.1 + ph * 1.7) * 0.012, SX = 13.2, SY = -62;
  ctx.save(); ctx.translate(SX, SY); ctx.rotate(0.13 + sw); ctx.fillStyle = sp; ctx.fillRect(-0.95, -58, 1.9, 94);
  ctx.beginPath(); ctx.moveTo(0, -71); ctx.quadraticCurveTo(3.4, -63, 0, -56); ctx.quadraticCurveTo(-3.4, -63, 0, -71); ctx.closePath(); ctx.fill(); ctx.restore();
  // binici: rüzgârda pelerin (at tonunda), gövde, bacak, mızrağı tutan kol, sarıklı baş
  ctx.beginPath(); ctx.moveTo(-3.4, -72); ctx.bezierCurveTo(-11, -66, -15 - flut, -56, -21 - flut * 1.6, -45); ctx.quadraticCurveTo(-13, -44, -6, -46); ctx.closePath(); ctx.fill();
  ctx.fillStyle = c2;
  ctx.beginPath(); ctx.moveTo(-6.6, -44); ctx.bezierCurveTo(-8, -55, -6.4, -66, -3.2, -71.5); ctx.lineTo(3.4, -71.5); ctx.bezierCurveTo(6.6, -66, 7, -55, 6, -44); ctx.quadraticCurveTo(0, -41.5, -6.6, -44); ctx.closePath(); ctx.fill();
  seg(-0.5, -45, 9.4, -37.5, 4.6, 3); seg(9.4, -37.5, 6.6, -25, 3, 2);                                      // uyluk, baldır
  ctx.beginPath(); ctx.moveTo(4.6, -26); ctx.lineTo(8.6, -26); ctx.lineTo(12.8, -22.6); ctx.lineTo(4.4, -22.6); ctx.closePath(); ctx.fill();   // ayak (üzengide)
  ctx.fillStyle = col; ctx.fillRect(3.4, -22.6, 9.8, 1.3);
  ctx.fillStyle = c2; seg(1.6, -67.5, 8.2, -58.6, 3, 2.1); seg(8.2, -58.6, SX + 0.2, SY, 2.1, 1.7);       // üst kol, ön kol → el mızrakta
  ctx.beginPath(); ctx.arc(SX, SY, 2.2, 0, TAU); ctx.fill();
  ctx.beginPath(); ctx.ellipse(1.2, -76, 4.2, 5, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-4.4, -76.6); ctx.bezierCurveTo(-5, -84.5, 6.4, -85, 6.4, -78); ctx.quadraticCurveTo(1, -79.6, -4.4, -76.6); ctx.closePath(); ctx.fill();   // sarık
  ctx.restore();
  ctx.restore();
}

// ---------- KÜÇÜK KUŞ (uçarken / konarken) ----------
// o: {x, y (konma noktası: ayak), s, dir, t, k: 0 uçuş → 1 konmuş (kanat katlanır), flap, col, colLit}
function songbird(ctx, o) {
  const s = o.s || 1, d = o.dir || 1, k = clamp(o.k || 0), t = o.t || 0;
  const col = o.col || '#4A4350', lit = o.colLit || '#6E6474', dk = o.colDk || '#3A3440';
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * d, s);
  ctx.rotate(lerp(-0.12, 0.05, k) + (o.tilt || 0));
  if (k > 0.6) { ctx.strokeStyle = dk; ctx.lineWidth = 1.1; ctx.globalAlpha = clamp((k - 0.6) / 0.3); ctx.beginPath(); ctx.moveTo(-1, -5); ctx.lineTo(-2, 0); ctx.moveTo(2, -5); ctx.lineTo(1.5, 0); ctx.stroke(); ctx.globalAlpha = 1; }
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-7, -8); ctx.lineTo(-17, lerp(-10, -5, k)); ctx.lineTo(-16, lerp(-6, -2, k)); ctx.lineTo(-6, -5); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.ellipse(0, -8.5, 8.6, 5.4, -0.12, 0, TAU); ctx.fill();
  ctx.fillStyle = lit; ctx.beginPath(); ctx.ellipse(1.5, -6.8, 6.2, 3.2, -0.1, 0, Math.PI); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.arc(7.6, -13, 4.1, 0, TAU); ctx.fill();
  ctx.fillStyle = '#C9A24A'; ctx.beginPath(); ctx.moveTo(11.2, -14); ctx.lineTo(15, -12.6); ctx.lineTo(11.2, -11.8); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#1E1A22'; ctx.beginPath(); ctx.arc(9, -13.8, 0.85, 0, TAU); ctx.fill();
  const f = Math.sin(t * TAU * (o.flap || 7));
  const up = lerp(f, 0, k);
  ctx.fillStyle = dk;
  if (k < 0.98) {
    ctx.save(); ctx.globalAlpha = 1 - k * 0.6;
    ctx.beginPath(); ctx.moveTo(-3, -10); ctx.quadraticCurveTo(-1, -10 - 13 * up, 5 - 6 * Math.abs(up), -12 - 15 * up); ctx.quadraticCurveTo(4, -10 - 5 * up, 3, -9); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  ctx.globalAlpha = k; ctx.beginPath(); ctx.ellipse(-1.5, -9.4, 6.8, 3.3, -0.08, 0, TAU); ctx.fill(); ctx.globalAlpha = 1;
  ctx.restore();
}

// ---------- S-135 ön plan: iki tonlu sivri yaprak ve beş taç yapraklı beyaz çiçek ----------
function leafBlade(ctx, o) {
  const len = o.len, w = o.w || len * 0.28, a = o.ang, ca = Math.cos(a), sa = Math.sin(a), bend = o.bend || 0.12;
  const P = (u, v) => { const bx = u * len, by = -bend * len * Math.sin(Math.PI * u * 0.9) * 0.6 + v * w; return [o.x + bx * ca - by * sa, o.y + bx * sa + by * ca]; };
  const W = u => Math.pow(Math.sin(Math.PI * Math.min(1, u)), 0.85) * (1 - 0.25 * u);
  const N = 18, up = [], lo = [], mid = [];
  for (let i = 0; i <= N; i++) { const u = i / N; up.push(P(u, -W(u))); lo.push(P(u, W(u))); mid.push(P(u, 0)); }
  const half = (A, B, col) => { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(A[0][0], A[0][1]); for (const q of A) ctx.lineTo(q[0], q[1]); for (let i = B.length - 1; i >= 0; i--) ctx.lineTo(B[i][0], B[i][1]); ctx.closePath(); ctx.fill(); };
  half(up, mid, o.colLit || '#5DB36C'); half(mid, lo, o.col || '#2E9447');
}
function flower5(ctx, o) {
  const s = o.s || 1, rot = o.rot || 0;
  ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(rot); ctx.scale(s, s * (o.tilt || 1));
  const pet = new Path2D(); pet.moveTo(0, 0); pet.bezierCurveTo(-11, -6, -13, -26, 0, -30); pet.bezierCurveTo(13, -26, 11, -6, 0, 0); pet.closePath();
  for (let i = 0; i < 5; i++) {
    ctx.save(); ctx.rotate(i * TAU / 5 + 0.3);
    ctx.fillStyle = o.col || '#FBF9FB'; ctx.fill(pet);
    ctx.save(); ctx.clip(pet); ctx.fillStyle = o.colSh || '#E4DEEA'; ctx.fillRect(-16, -32, 16, 34); ctx.restore();
    ctx.restore();
  }
  ctx.fillStyle = o.ring || '#F2A3B5'; ctx.beginPath(); ctx.arc(0, 0, 8.2, 0, TAU); ctx.fill();
  ctx.fillStyle = o.center || '#F2A81D'; ctx.beginPath(); ctx.arc(0, 0, 4.6, 0, TAU); ctx.fill();
  ctx.fillStyle = '#FFD45A'; ctx.beginPath(); ctx.arc(-1.2, -1.2, 2, 0, TAU); ctx.fill();
  ctx.restore();
}

// =====================================================================================================================
// AĞAÇ (lib_G6'daki meyveli ağacın dili: taç öbekleri, üç ton, kenarda yaprak uçları; gövde/dallar iki tonlu) — meyvesiz, boylu.
// o: {x,y,s,t,light,seed,haze:[c,k],lod(1: uzak),perchSide,sway}. Döner: {perch:[x,y], perch2:[x,y]} kuşların konduğu yan dal (dünya).
// =====================================================================================================================
const TREE_PAL = { trunk: '#5E4031', trunkLit: '#8C6347', back: '#1F6547', leaf: '#2F8A52', leafLit: '#5FAF63', leafHi: '#93CF7C' };
const LOBES = [[0.02, -0.64, 0.42, 0], [-0.46, -0.44, 0.4, 1], [0.5, -0.4, 0.4, 1], [-0.86, -0.06, 0.34, 2], [0.88, -0.02, 0.34, 2], [-0.02, -0.2, 0.46, 1],
  [-0.52, 0.16, 0.37, 3], [0.5, 0.18, 0.36, 3], [0.0, 0.27, 0.32, 4], [-1.1, 0.16, 0.2, 2], [1.13, 0.17, 0.19, 2], [0.28, -0.86, 0.22, 0], [-0.3, -0.84, 0.2, 0]];
function taperP(x0, y0, x1, y1, w0, w1, bend) {
  const p = new Path2D(), dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l, mx = (x0 + x1) / 2 + nx * bend, my = (y0 + y1) / 2 + ny * bend, wm = (w0 + w1) / 2;
  p.moveTo(x0 + nx * w0, y0 + ny * w0); p.quadraticCurveTo(mx + nx * wm, my + ny * wm, x1 + nx * w1, y1 + ny * w1); p.lineTo(x1 - nx * w1, y1 - ny * w1);
  p.quadraticCurveTo(mx - nx * wm, my - ny * wm, x0 - nx * w0, y0 - ny * w0); p.closePath(); return p;
}
function leaf2(ctx, x, y, len, w, ang, a, b) {
  const ca = Math.cos(ang), sa = Math.sin(ang), P = (u, v) => [x + u * ca - v * sa, y + u * sa + v * ca], e = P(len, 0), c1 = P(len * 0.45, -w), c2 = P(len * 0.45, w);
  ctx.fillStyle = a; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(c1[0], c1[1], e[0], e[1]); ctx.closePath(); ctx.fill();
  ctx.fillStyle = b; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(c2[0], c2[1], e[0], e[1]); ctx.closePath(); ctx.fill();
}
function tree(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, sd = o.seed || 1, sw = o.sway == null ? 1 : o.sway, lod = o.lod, P = Object.assign({}, TREE_PAL, o.pal || {});
  const c = k => (o.haze ? mix(P[k], o.haze[0], o.haze[1]) : P[k]), r = C.rnd(sd * 7717 + 3), R = 146, wb = (P0, ph) => { const a = t * TAU / P0 + ph; return 0.72 * Math.sin(a) + 0.28 * Math.sin(a * 1.75 + 1.3); };
  const wv = wb(3.7, sd * 1.7) * sw, cx = wv * 2.2, cy = -262, fx = 3 * Math.sin(sd), fy = -148, out = {};
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  const limb = (x0, y0, x1, y1, w0, w1, b) => {
    const p = taperP(x0, y0, x1, y1, w0, w1, b); ctx.fillStyle = c('trunk'); ctx.fill(p); if (lod) return;
    const dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1; let nx = -dy / l, ny = dx / l; if (nx * L - ny * 0.3 < 0) { nx = -nx; ny = -ny; }
    ctx.save(); ctx.clip(p); ctx.translate(nx * (w0 + w1) * 0.42, ny * (w0 + w1) * 0.42); ctx.fillStyle = c('trunkLit'); ctx.fill(p); ctx.restore();
  };
  // yan dal (kuşlar): tacın altından doğal kıvrımla dışarı
  if (!lod) {
    const sg = o.perchSide || 1, w2 = wb(3.2, sd) * 1.6 * sw, bx = fx + sg * 40, by = fy - 58, ex = sg * 196 + cx, ey = -172 + w2;
    limb(bx, by, ex, ey, 4.6, 1.5, -sg * 15);
    // yan dal eğrisi üzerindeki nokta (d: uçtan geriye yatay uzaklık): yapraklar ve kuşlar dala oturur
    const l = Math.hypot(ex - bx, ey - by), mx = (bx + ex) / 2 + (ey - by) / l * sg * 15, my = (by + ey) / 2 - (ex - bx) / l * sg * 15;
    const on = d => { const u = 1 - d / Math.abs(ex - bx), q = 1 - u; return [q * q * bx + 2 * u * q * mx + u * u * ex, q * q * by + 2 * u * q * my + u * u * ey]; };
    const p1 = on(20), p2 = on(60); out.perch = [o.x + p1[0] * s, o.y + (p1[1] - 1.6) * s]; out.perch2 = [o.x + p2[0] * s, o.y + (p2[1] - 2.2) * s];
    for (const [a, l2, d] of [[-0.45, 21, 0], [0.4, 19, 0], [0.95, 16, 34], [-0.95, 14, 88], [0.85, 16, 82]]) { const aa = (sg > 0 ? a : Math.PI - a) + wb(2.4, a * 7) * 0.12 * sw, e = on(d); leaf2(ctx, e[0], e[1], l2, 6, aa, c(a < 0 ? 'leafLit' : 'leaf'), c(a < 0 ? 'leaf' : 'back')); }
  }
  for (const [lx, ly, w, b] of [[0.05, -0.5, 6.4, 2], [-0.62, -0.1, 7.4, -7], [0.62, -0.08, 7.4, 7]]) limb(fx + lx * 5, fy + 46, cx + lx * R, cy + ly * R * 0.8, w, 3, b);
  { // gövde: dipte kök yayılması, hafif kıvrım
const p = new Path2D(), ty = fy + 26; p.moveTo(-27, 2); p.bezierCurveTo(-15, -6, -14, -34, -12, -66); p.bezierCurveTo(-11, -88, fx - 10, ty + 40, fx - 10, ty + 24); p.quadraticCurveTo(fx - 5, ty + 14, fx, ty + 2); p.quadraticCurveTo(fx + 5, ty + 14, fx + 10, ty + 24); p.bezierCurveTo(fx + 10, ty + 40, 10, -86, 12, -66); p.bezierCurveTo(14, -34, 17, -6, 29, 2); p.quadraticCurveTo(0, 7, -27, 2); p.closePath();
    ctx.fillStyle = c('trunk'); ctx.fill(p); ctx.save(); ctx.clip(p); ctx.fillStyle = c('trunkLit'); ctx.beginPath(); ctx.moveTo(L * 8, 8); ctx.quadraticCurveTo(L * 1, -70, fx + L * 1, ty - 16); ctx.lineTo(L * 60, ty - 16); ctx.lineTo(L * 60, 8); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  const ox = wb(3.3, sd + 1) * 3.2 * sw, oy = wb(2.8, sd + 4) * 1.4 * sw;
  const lobes = LOBES.map(([lx, ly, lr, ord], i) => { const jx = (r() - 0.5) * 0.07, jy = (r() - 0.5) * 0.05, jr = 1 + (r() - 0.5) * 0.1, lw = wb(2.9 + i * 0.23, sd * 3 + i) * sw; return { x: cx + ox * (0.6 + 0.1 * (i % 3)) + (lx + jx) * R + lw * 1.6, y: cy + oy + (ly + jy) * R * 0.84 + lw * 0.8, r: lr * R * jr, i, ord }; });
  const el = (l, dx, dy, kx, ky) => { ctx.beginPath(); ctx.ellipse(l.x + dx * l.r * L, l.y + dy * l.r, l.r * kx, l.r * ky, 0, 0, TAU); };
  const bp = new Path2D(); for (const l of lobes) { const q = new Path2D(); q.ellipse(l.x - L * l.r * 0.05, l.y + l.r * 0.13, l.r * 1.07, l.r * 0.99, 0, 0, TAU); bp.addPath(q); }
  ctx.fillStyle = c('back'); ctx.fill(bp);
  const ord = lobes.slice().sort((a, b) => a.ord - b.ord || a.i - b.i);
  if (!lod) { const rr = C.rnd(sd * 311 + 9); for (const l of ord) for (let j = 0; j < 5; j++) { // taç kenarında yaprak uçları (öbeklerin arkasından çıkar)
    const a = -Math.PI / 2 + (rr() - 0.5) * 4.4, px = l.x + Math.cos(a) * l.r * 0.93, py = l.y + Math.sin(a) * l.r * 0.84;
    if (ord.some(m => m !== l && Math.hypot((px - m.x) / m.r, (py - m.y) / (m.r * 0.92)) < 0.98)) continue;
    const la = a + (rr() - 0.5) * 0.9 + wb(2.2 + j * 0.4, l.i * 5 + j) * 0.16 * sw, up = Math.sin(a) < 0.1 && Math.cos(a) * L > -0.4;
    leaf2(ctx, px, py, 20, 6.4, la, c(up ? 'leafLit' : 'leaf'), c(up ? 'leaf' : 'back'));
  } }
  for (const l of ord) {
    if (!lod && l.ord > 0) { ctx.save(); ctx.clip(bp); ctx.fillStyle = rgba(c('back'), 0.62); el(l, -0.1, 0.15, 1.06, 0.97); ctx.fill(); ctx.restore(); }
    ctx.fillStyle = c('leaf'); el(l, 0, 0, 1.05, 0.95); ctx.fill();
    if (lod) { ctx.fillStyle = c('leafLit'); el(l, 0.2, -0.22, 0.8, 0.7); ctx.fill(); continue; }
    ctx.save(); el(l, 0, 0, 1.05, 0.95); ctx.clip(); ctx.fillStyle = c('leafLit'); el(l, 0.3, -0.34, 1.0, 0.9); ctx.fill();
    ctx.fillStyle = mix(c('leafLit'), c('leafHi'), 0.55); el(l, 0.52, -0.66, 0.64, 0.52); ctx.fill(); ctx.restore();
    // öbeğin üstünde birkaç yaprak lekesi (keskin, iki tonlu; yığın "bulut" gibi okunmasın)
    for (let j = 0; j < 4; j++) { const h1 = C.hash(sd * 5 + l.i * 3.7 + j * 1.9), h2 = C.hash(sd * 2 + l.i * 7.1 + j * 4.3), a = h1 * TAU, d = l.r * 0.62 * Math.sqrt(h2), hi = Math.cos(a) * L - Math.sin(a) > 0; leaf2(ctx, l.x + Math.cos(a) * d, l.y + Math.sin(a) * d, 13, 4.4, -0.9 + h2 * 1.8 + (L > 0 ? 0 : Math.PI), c(hi ? 'leafHi' : 'leafLit'), c(hi ? 'leafLit' : 'leaf')); }
  }
  ctx.restore(); return out;
}

module.exports = { tree, F, ss, easeSettle, herm, LCam, stadium, CUP_COL, cupR, cupY, cupK, cupBodyPath, cupBack, cupMouth, cupRim, cupHandle, sandEllipse, saucer, saucerGeom, NEEDLE_COL, needle, needlePath, needleW, rider, songbird, leafBlade, flower5 };
