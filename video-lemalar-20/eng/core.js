// Çekirdek: tuval, renk, yumuşatma, gürültü, kamera, S-135 "Atmosferik Katmanlar" stil kiti, kelime manaları.
'use strict';
const { createCanvas, GlobalFonts, Path2D } = require('@napi-rs/canvas');
const path = require('path');
GlobalFonts.registerFromPath(path.join(__dirname, 'fonts/CGI-500.ttf'), 'CGI500');
GlobalFonts.registerFromPath(path.join(__dirname, 'fonts/CGI-600.ttf'), 'CGI600');

const W = 1080, H = 1920, FPS = 30;

// ---------- renk ----------
function hex(h) { h = h.replace('#', ''); return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]; }
function toHex(c) { return '#' + c.map(v => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join(''); }
function mix(a, b, t) { const A = typeof a === 'string' ? hex(a) : a, B = typeof b === 'string' ? hex(b) : b; return toHex(A.map((v, i) => v + (B[i] - v) * t)); }
function rgba(c, a) { const C = typeof c === 'string' ? hex(c) : c; return `rgba(${C[0]},${C[1]},${C[2]},${a})`; }
function shade(c, k) { return k >= 0 ? mix(c, '#ffffff', k) : mix(c, '#000000', -k); }

// ---------- zaman ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ss = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const easeInOut = t => { t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const easeOut = t => { t = clamp(t); return 1 - Math.pow(1 - t, 3); };
const easeIn = t => { t = clamp(t); return t * t * t; };
// Hafif taşıp oturan (2. vites küçük öğe girişi)
const easeBack = t => { t = clamp(t); const c1 = 1.5, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
// Kamera yolculuğu: ~%35 hızlanma, %65 yavaşlayarak oturma
function camEase(t) { t = clamp(t); const k = 0.36; return t < k ? t * t / k : k + 2 * (t - k) - (t - k) * (t - k) / (1 - k); }
// bir değişkenin zaman içinde anahtar değerlerle (t, v, ease) ilerlemesi
function keys(t, ks, ease = easeInOut) {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) {
    if (t <= ks[i][0]) { const [t0, v0] = ks[i - 1], [t1, v1, e] = ks[i]; const u = (t - t0) / (t1 - t0); return lerp(v0, v1, (e || ease)(u)); }
  }
  return ks[ks.length - 1][1];
}
const prog = (t, a, d) => clamp((t - a) / d);

// ---------- gürültü ----------
function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
function rnd(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
function vnoise(x, seed = 0) { const i = Math.floor(x), f = x - i; const a = hash(i + seed * 57.3), b = hash(i + 1 + seed * 57.3); const u = f * f * (3 - 2 * f); return a + (b - a) * u; }
function fbm(x, seed = 0, oct = 4) { let s = 0, a = 0.5, f = 1, n = 0; for (let i = 0; i < oct; i++) { s += a * vnoise(x * f, seed + i * 13); n += a; a *= 0.5; f *= 2.03; } return s / n; }

// ---------- kamera ----------
// Dünya koordinatları ekranla aynı ölçekte (1080x1920), kamera (x,y) merkezi, z yakınlaşma.
// Katman derinliği p: 0 = sonsuz uzak (hareketsiz), 1 = odak düzlemi, >1 = yakın ön plan.
class Cam {
  constructor(x = W / 2, y = H / 2, z = 1, rot = 0) { this.x = x; this.y = y; this.z = z; this.rot = rot; }
  apply(ctx, p = 1) {
    const zz = 1 + (this.z - 1) * p;
    ctx.translate(W / 2, H / 2);
    if (this.rot) ctx.rotate(this.rot * p);
    ctx.scale(zz, zz);
    ctx.translate(-(W / 2 + (this.x - W / 2) * p), -(H / 2 + (this.y - H / 2) * p));
  }
  layer(ctx, p, fn) { ctx.save(); this.apply(ctx, p); fn(); ctx.restore(); }
  // dünya noktasının ekran konumu (p katmanında)
  toScreen(x, y, p = 1) { const zz = 1 + (this.z - 1) * p; return [W / 2 + (x - (W / 2 + (this.x - W / 2) * p)) * zz, H / 2 + (y - (H / 2 + (this.y - H / 2) * p)) * zz]; }
}

// ---------- S-135 stil kiti ----------
// Gök: yukarıda berrak, ufukta sıcak pus. stops: [[0,'#..'],[1,'#..']]
function sky(ctx, stops, y0 = 0, y1 = H) {
  const g = ctx.createLinearGradient(0, y0, 0, y1);
  stops.forEach(([o, c]) => g.addColorStop(o, c));
  ctx.fillStyle = g; ctx.fillRect(-4000, -4000, 9000, 9000);
}
function sunDisc(ctx, x, y, r, core = '#FFF6E2', glow = '#FBE7C2', glowR = 3.4, glowA = 0.55) {
  const g = ctx.createRadialGradient(x, y, r * 0.6, x, y, r * glowR);
  g.addColorStop(0, rgba(glow, glowA)); g.addColorStop(0.35, rgba(glow, glowA * 0.35)); g.addColorStop(1, rgba(glow, 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r * glowR, 0, Math.PI * 2); ctx.fill();
  // S-135: diskin çevresinde iki soluk düz halka (yalnız güneşte; ayda ve hale katmanında yok)
  if (r > 20 && r < 90 && /^#/.test(core) && hex(glow)[0] > hex(glow)[2] + 18) for (const [k, al] of [[1.62, 0.16], [1.3, 0.24]]) { ctx.fillStyle = rgba(mix(glow, core, 0.6), al * Math.min(1, glowA * 1.5)); ctx.beginPath(); ctx.arc(x, y, r * k, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = core; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
}
// İnce yatay şerit bulut (S-135 örneğindeki gibi): uzun hap biçimli taban + üstünde kaymış kısa kat + altta küçük kat; tek yol, düz renk
function stripCloud(ctx, x, y, w, h, col, a = 1) {
  const p = new Path2D(), k = hash(Math.round(w * 7.3 + h * 31)), pill = (x0, y0, w0, h0) => p.roundRect(x0, y0, w0, h0, h0 / 2);
  pill(x, y, w, h);
  pill(x + w * (0.2 + 0.12 * k), y - h * 0.52, w * (0.4 + 0.1 * k), h * 0.9);
  if (h > 12) pill(x + w * (0.34 + 0.2 * k), y + h * 0.62, w * 0.36, h * 0.72);
  ctx.fillStyle = rgba(col, a); ctx.fill(p, 'nonzero');
}
// Sırt profili: sinüsler + Gauss tepeleri. Döner: x -> y
function ridgeFn(base, amp, seed, opts = {}) {
  const r = rnd(seed * 9973 + 17);
  const waves = []; const n = opts.waves || 3;
  for (let i = 0; i < n; i++) waves.push([r() * 6.28, (opts.freq || 0.004) * (0.6 + r() * 1.4) * Math.pow(1.7, i), amp * Math.pow(0.55, i) * (0.6 + r() * 0.5)]);
  const bumps = (opts.bumps || []).map(b => b);
  return x => {
    let y = base;
    for (const [ph, f, a] of waves) y -= a * (0.5 + 0.5 * Math.sin(x * f + ph));
    for (const [bx, bw, bh] of bumps) y -= bh * Math.exp(-((x - bx) * (x - bx)) / (2 * bw * bw));
    return y;
  };
}
function fillProfile(ctx, f, x0, x1, bottom, col, step = 6) {
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x0, bottom);
  for (let x = x0; x <= x1 + step; x += step) ctx.lineTo(x, f(x));
  ctx.lineTo(x1 + step, bottom); ctx.closePath(); ctx.fill();
}
// Dikey eğimle dibe doğru sise açılan katman
function fillProfileGrad(ctx, f, x0, x1, bottom, colTop, colBot, yTop, yBot, step = 6) {
  const g = ctx.createLinearGradient(0, yTop, 0, yBot); g.addColorStop(0, colTop); g.addColorStop(1, colBot);
  fillProfile(ctx, f, x0, x1, bottom, g, step);
}
// Tam genişlikte, aşağı doğru yoğunlaşan sis bandı
function fogBand(ctx, yTop, yBot, col, a = 0.85, x0 = -3000, x1 = 6000) {
  const g = ctx.createLinearGradient(0, yTop, 0, yBot);
  g.addColorStop(0, rgba(col, 0)); g.addColorStop(0.55, rgba(col, a * 0.55)); g.addColorStop(1, rgba(col, a));
  ctx.fillStyle = g; ctx.fillRect(x0, yTop, x1 - x0, yBot - yTop + 1);
}
// Kum tepesi: rüzgâr yanı yumuşak, rüzgâraltı yanı dik; tepe çizgisi ışık/gölge yüzünü keskin ayırır.
// dunes: [{x, w, h, skew}] ; light from right(+1) or left(-1)
function duneRow(ctx, base, dunes, colLit, colShade, bottom, lightDir = 1, x0 = -2000, x1 = 4000) {
  // gövde (ışık rengi)
  const prof = x => { let y = base; for (const d of dunes) { const u = (x - d.x) / d.w; const k = u < 0 ? Math.exp(-u * u * (d.skew || 1.6)) : Math.exp(-u * u / (d.skew || 1.6)); y = Math.min(y, base - d.h * k); } return y; };
  fillProfile(ctx, prof, x0, x1, bottom, colLit, 5);
  // gölge yüzleri: her tepeden rüzgâraltı tarafa doğru bir kavis
  ctx.fillStyle = colShade;
  for (const d of dunes) {
    const side = -lightDir; // gölge ışığın ters yanında
    const cx = d.x, top = base - d.h;
    const spread = d.w * (d.sh || 0.9);
    ctx.beginPath();
    ctx.moveTo(cx, top);
    // tepe çizgisi boyunca gölge tarafına
    const steps = 24;
    for (let i = 1; i <= steps; i++) { const x = cx + side * spread * i / steps; ctx.lineTo(x, prof(x)); }
    // aşağı doğru kavisli ayrım çizgisi tepeye geri
    const fx = cx + side * spread, fy = prof(fx);
    ctx.quadraticCurveTo(cx + side * spread * (d.cv || 0.15), top + (fy - top) * 1.05 + d.h * 0.35, cx, top);
    ctx.closePath(); ctx.fill();
  }
  return prof;
}

// ---------- yıldız ----------
function stars(ctx, n, seed, x0, y0, w, h, col = '#FFF4DC', a = 1, tw = 0, t = 0) {
  const r = rnd(seed);
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * w, y = y0 + r() * h * r(), s = 0.8 + r() * r() * 2.4; const ph = r() * 6.28;
    const k = tw ? (0.75 + 0.25 * Math.sin(t * (1.2 + r()) + ph)) : 1;
    ctx.fillStyle = rgba(col, a * k * (0.5 + 0.5 * r())); ctx.beginPath(); ctx.arc(x, y, s, 0, 6.283); ctx.fill();
  }
}

// ---------- kuş (uzak, düz siluet; kanat çırpma döngüsü) ----------
function bird(ctx, x, y, s, t, col, ph = 0) {
  const f = Math.sin(t * 7.5 + ph); const wy = f * 0.55 * s;
  ctx.fillStyle = col; ctx.beginPath();
  ctx.moveTo(x - s, y - wy); ctx.quadraticCurveTo(x - s * 0.45, y - s * 0.35 - wy * 0.4, x, y);
  ctx.quadraticCurveTo(x + s * 0.45, y - s * 0.35 - wy * 0.4, x + s, y - wy);
  ctx.quadraticCurveTo(x + s * 0.4, y - s * 0.05 - wy * 0.2, x, y + s * 0.16);
  ctx.quadraticCurveTo(x - s * 0.4, y - s * 0.05 - wy * 0.2, x - s, y - wy);
  ctx.fill();
}

// ---------- kelime manaları ----------
const ALLAH_RX = /^(Allah|Allah'ın|Allah'a|Allah'tan|Allah'ı|Rab|Rabb|Hak|Yaratıcı)/;
const MANA_Y = 1210, MANA_PX = 80, MANA_MAXW = 700;
function manaLayout(ctx, text) {
  ctx.font = `${MANA_PX}px CGI500`;
  const words = text.split(' ');
  const width = s => ctx.measureText(s).width;
  if (width(text) <= MANA_MAXW) return [words];
  // anlam öbeklerini bölmeyen satır kırılımları (iki satıra sığmayan uzun manalar; metin aynen korunur)
  if (MANA_BREAKS[text]) return MANA_BREAKS[text].map(l => l.split(' '));
  // dengeli iki satır
  let best = null;
  for (let i = 1; i < words.length; i++) {
    const a = words.slice(0, i), b = words.slice(i);
    const wa = width(a.join(' ')), wb = width(b.join(' '));
    if (wa > MANA_MAXW + 60 || wb > MANA_MAXW + 60) continue;
    const sc = Math.abs(wa - wb) + (wa < wb ? 0 : 8);
    if (!best || sc < best[0]) best = [sc, a, b];
  }
  if (best) return [best[1], best[2]];
  // iki satıra sığmıyorsa dengeli üç satır (taşma yerine)
  let b3 = null;
  for (let i = 1; i < words.length - 1; i++) for (let j = i + 1; j < words.length; j++) {
    const L3 = [words.slice(0, i), words.slice(i, j), words.slice(j)], m = Math.max(...L3.map(l => width(l.join(' '))));
    if (!b3 || m < b3[0]) b3 = [m, L3];
  }
  return b3 ? b3[1] : [words];
}
// Kesin kırılımlar: iki satırda güvenli alanı (x 190–890) aşan ya da "geniş / çöl", "iğne / deliği" gibi öbekleri bölen manalar.
// İki karşılıklı mana (fincan / meydan) aynı üç satırlı yapıda: "…birlikte / … / kadar …".
const MANA_BREAKS = {
  'düşmanlarla birlikte geniş çöl bir fincan kadar dardır': ['düşmanlarla birlikte', 'geniş çöl bir fincan', 'kadar dardır'],
  'dostlarla birlikte iğne deliği bir meydan kadar geniştir': ['dostlarla birlikte', 'iğne deliği bir meydan', 'kadar geniştir'],
};
// Yazı işçiliği (kullanıcı, 26 Aralık: "harflerin etrafındaki siyah ince hat çok siyah olunca iyi durmuyor"): harfe yapışık çizgi yok, yalnız yumuşak gölge.
// Gölge her zeminde zeminin KENDİ koyusudur: siyah düşük opaklıkla bindirilince zemin kendi tonunda koyulaşır (Z·(1−a)). Sabit kahve ton (#2B2118)
// yeşilde kahve hâle, açık gökte gri leke bırakıyordu (kör karşılaştırmada üç hakemin üçü de gördü).
// Gölge ve kontur geçişlerinde yazının kendisi tuvalin dışına çizilir (yalnız gölgesi düşer); dolgu en sonda TEK kez basılır (kenar tırtığı olmaz).
const YAZI = { ton: '0,0,0', kontur: 0.336, konturEn: 0.032, konturBul: 7, siki: 0.68, sikiBul: 8, genis: 0.32, genisBul: 18, dolgu: '#FFF8EB' };
function yaziBas(ctx, px, ciz, Y = YAZI) {
  const DIS = 5000, g = (bul, a, oy, f) => { ctx.shadowColor = `rgba(${Y.ton},${a})`; ctx.shadowBlur = bul; ctx.shadowOffsetX = DIS; ctx.shadowOffsetY = oy; ctx.fillStyle = ctx.strokeStyle = '#000000'; ciz(-DIS, f); };
  const dol = (w, x, y) => ctx.fillText(w, x, y), hat = (w, x, y) => ctx.strokeText(w, x, y);
  ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.lineWidth = 2 * px * Y.konturEn;
  g(Y.genisBul, Y.genis, 2, dol); g(Y.sikiBul, Y.siki, 1, dol); g(Y.konturBul, Y.kontur, 0, hat);
  ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetX = ctx.shadowOffsetY = 0; ctx.fillStyle = Y.dolgu; ciz(0, dol); ctx.restore();
}
const _manaCache = new Map();
function manaImage(text) {
  if (_manaCache.has(text)) return _manaCache.get(text);
  const c = createCanvas(W, 520), ctx = c.getContext('2d');
  const lines = manaLayout(ctx, text);
  ctx.font = `${MANA_PX}px CGI500`; ctx.textBaseline = 'alphabetic';
  const lh = MANA_PX * 1.12, space = ctx.measureText(' ').width, rise = MANA_PX * 0.165;
  // MANA_Y alt satırın taban çizgisi; üç satırlı blok, iki satırlı bloğun ortasına ortalanır (bant içinde kalsın)
  const baseY = 400 + (lines.length >= 3 ? lh * 0.5 : 0);
  yaziBas(ctx, MANA_PX, (dx, bas) => lines.forEach((ws, li) => {
    const y = baseY - (lines.length - 1 - li) * lh;
    const tw = ws.reduce((s, w) => s + ctx.measureText(w).width, 0) + space * (ws.length - 1);
    let x = W / 2 - tw / 2;
    for (const w of ws) { const up = ALLAH_RX.test(w) ? rise : 0; /* yalnız lafız, satırdaki öbür kelimelerin hizasından yukarıda */ bas(w, x + dx, y - up); x += ctx.measureText(w).width + space; }
  }));
  const r = { c, oy: MANA_Y - 400 };
  _manaCache.set(text, r); return r;
}
function drawMana(ctx, text, alpha) {
  if (alpha <= 0.001) return;
  const m = manaImage(text);
  ctx.save(); ctx.globalAlpha = alpha; ctx.drawImage(m.c, 0, m.oy); ctx.restore();
}
function manaAlpha(m, t) {
  if (t < m.a || t > m.z) return 0;
  if (t < m.full) return 1 - Math.pow(1 - clamp((t - m.a) / (m.full - m.a)), 2.3);   // başta hızlı: kelimenin ilk sesinde (girişte) ~%75 görünür, okunur
  if (t <= m.b) return 1;
  return 1 - ss((t - m.b) / (m.z - m.b));
}

// ---------- ince titreşim (bantlanmaya karşı) ----------
let _grain = null;
function grain(ctx, frame, amp = 2.2) {
  // RGB'ye ±amp/2 düzeyinde, kareye göre kayan sabit desen (dithering)
  if (!_grain) { _grain = []; for (let k = 0; k < 4; k++) { const c = createCanvas(256, 256), g = c.getContext('2d'); const id = g.createImageData(256, 256); const r = rnd(991 + k); for (let i = 0; i < id.data.length; i += 4) { const v = r() < 0.5 ? 255 : 0; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = Math.round(255 * amp / 255 * 2.2); } g.putImageData(id, 0, 0); _grain.push(c); } }
  ctx.save(); ctx.globalCompositeOperation = 'overlay';
  const pat = ctx.createPattern(_grain[frame % 4], 'repeat'); ctx.fillStyle = pat; ctx.fillRect(0, 0, W, H); ctx.restore();
}

module.exports = { YAZI, yaziBas, _manaTemizle: () => _manaCache.clear(), W, H, FPS, createCanvas, Path2D, hex, toHex, mix, rgba, shade, clamp, lerp, ss, easeInOut, easeOut, easeIn, easeBack, camEase, keys, prog, hash, rnd, vnoise, fbm, Cam, sky, sunDisc, stripCloud, ridgeFn, fillProfile, fillProfileGrad, fogBand, duneRow, stars, bird, drawMana, manaAlpha, manaLayout, grain, MANA_Y };
