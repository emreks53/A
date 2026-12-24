// S12 (74.85–84.40) "Bekayı isteyen bir kalbe, firak çendan bir saniye de olsa seneler kadar tahribat yapar. Çünkü hadsiz firakları ihtar eder."
// Küçük yeşil bir bahçe (alçak kerpiç duvarla çevrili; genç ağaç, çimen, taş ocak halkası). Yolcu bahçede yandan oturur; göğsünde
// S10'daki sıcaklık (aynı figure.js chestWarm). Güneş alçak, arkada-solda (ışık −1): kameraya bakan yüzler gölgede, kapaklar aydınlık.
// Olaylar: 74.85 kesme · 76.30 ufukta (sağda) toz bulutu kabarır (wind) · 78.70 TEK bir sıcak rüzgâr dalgası bahçeyi sağdan sola
//          süpürür (78.7–79.4) (sand) · 79.75 çimen sararır, ağaç yapraklarını döker (79.75–80.5) · 80.80 arka duvar çatlayıp kısmen
//          yıkılır; göğüsteki ışık kısılır (stone) · 82.00 kamera geri çekilir (82.0–84.3): pusun içinde sonsuza dek uzanan aynı yıkık
//          bahçeler / soğumuş ocak halkaları (hadsiz firaklar) (whoosh).
// Dünya: tek kaçış noktalı düzlem (V, kamera yüksekliği HC). Bahçeler bir ızgarada (satır j, sütun i; satırlar şaşırtmalı) durur;
//   kamera yalnız geri çekilir/yana kayar (ufuk ekranda sabit; göğe dönme/kalkma yok). Kalkıştaki bahçe (0,0) yolcunun bahçesi.
// Toz fırtınası cephesi kabarcıklı, iki tonlu bir duvar; duvar yıkılışı (80.8) yolcu ile ağaç arasında çatlak + devrilen bloklar + moloz.
// Başta bahçenin arkasında pusta uzak kumullar ve tek tük yeşil bahçe (plain); rüzgâr dalgasıyla toza karışır, yerlerinde yıkık bahçeler belirir.
// Mana: ilk üçü bahçenin oturduğu tepenin gölge yüzünde (foreGround); son ikisi yıkık bahçelerin arasındaki koyu kumda okunur: en yakın sıranın
//   ortası boştur, bahçeler yazının iki yanından geçip üstünde durur. En önde çapraz yamaçlar + sol altta yakın yıkık duvar, sağda kuru ağaç (endGround).
'use strict';
const C = require('../core');
const F = require('../figure');
const K = require('../kit');
const G = require('./lib_G5');
const Z = require('../zemin');
const { Path2D } = require('@napi-rs/canvas');
const { mix, rgba, clamp, lerp, hash } = C;
const TAU = Math.PI * 2;

const T0 = 74.85;
const T = { dust: 76.3, wave: 78.7, dry: 79.75, wall: 80.8, pull: 82.0, pullEnd: 84.3 };
const V = { x: 470, y: 520 }, HC = 600;          // kaçış noktası (ufuk) ve kamera yüksekliği (d=1'de px)
const L = -1;                                     // güneş solda-arkada
// arazi: bahçenin önünde zemin izleyiciye doğru alçalır (yakın sıralar karede aşağı iner; kamera yükselmez, ufuk sabit)
const hcAt = d => HC + 100 * Math.max(0, 0.3 - d);
// bahçe ızgarası
const PX = 1320, PD = 0.62, WX = 760, X0 = 40;   // sütun aralığı, parsel derinliği, parsel genişliği
const WALL_H = 160;   // kerpiç duvar (oturan yolcunun omzuna yakın): yıkılışı tek bakışta okunur
// satırlar (ön kenar derinliği, şaşırtma): kendi bahçesi df=1.35; arkası 1.6 arayla; önündekiler kalkış kamerasının GERİSİNDE
// (başta görünmez), son karede yakın zemini dolduracak sıklıkta. En öndeki satırın yalnız arka duvarı alt kenarda görünür.
const OWN_DF = 1.35;
const ROWS = [];
for (let k = 9; k >= 1; k--) ROWS.push({ df: OWN_DF + 1.45 * k, st: k & 1 });
ROWS.push({ df: OWN_DF, st: 0, own: true });
// önceki sıraların ortası bir yol gibi boş: geri çekilirken bahçeler yazının iki yanından geçer, yazı hep aradaki gölgeli kumda kalır;
// yol, yıkık bahçelerin arasından uzaktaki yolcuya götürür. ox: sütunların yoldan dışa kayması (sıralar birbirinin kopyası olmasın)
for (const [df, ox] of [[-0.6, 0], [-1.55, 150], [-2.45, 30], [-3.3, 190], [-4.1, 110]]) ROWS.push({ df, st: 1, ox });

const plotOf = (i, row) => ({ i, row, xc: X0 + i * PX + (row.st ? PX / 2 : 0) + (row.ox ? (i < 0 ? -row.ox : row.ox) : 0), df: row.df });
// yolcu, ağaç, ocak (kendi bahçesinde; parsel merkezine göre)
const FIGP = { dx: -160, dd: 0.2, s: 3.0 }, TREEP = { dx: 175, dd: 0.4 }, HEARTHP = { dx: 10, dd: 0.27 };

// ---------- zaman eğrileri ----------
const ss = C.ss;
const dustK = t => ss(C.prog(t, T.wave, 1.9));                  // rüzgârdan sonra havada asılı toz
const cloudK = t => C.easeOut(C.prog(t, T.dust, 1.1));         // toz bulutunun kabarması
const dryK = t => ss(C.prog(t, T.dry, 0.75));
const clearK = t => ss(C.prog(t, 80.6, 3.4));
const crackK = t => ss(C.prog(t, T.wall, 0.28));
const fallK = t => C.prog(t, T.wall + 0.22, 0.55);
// kamera: 74.85–82.0 hafif itme + yana kayma; 82.0'da YUMUŞAK kalkan geri çekilme: ölçek logaritmik ve camEase ile değişir (algılanan hız
// düzgün: ~0,8 sn hızlanma, ~1,4 sn yavaşlama); sonra sahne sonuna dek yavaş devam
const C_END = 6.1, PULL_D = 2.25;
function camAt(t) {
  const u0 = C.clamp((t - T0) / (T.pull - T0));
  let c = -0.08 * u0, xc = lerp(165, -150, u0);
  if (t > T.pull) {
    const f = 0.975 * C.camEase((t - T.pull) / PULL_D) + 0.025 * C.clamp((t - T.pull) / 2.4);
    c = Math.exp(lerp(Math.log(OWN_DF - 0.08), Math.log(OWN_DF + C_END), f)) - OWN_DF;
    xc = lerp(-150, -100, f);
  }
  return { c, xc };
}
// izdüşüm: dünya (X yanal, d derinlik [kalkış kamerasından], Y yükseklik) → ekran
function P(cam, X, d, Y = 0) { const dc = d + cam.c; return [V.x + (X - cam.xc) / dc, V.y + (hcAt(d) - Y) / dc, 1 / dc, dc]; }

// ---------- renk / pus ----------
const COL = {
  hazeA: '#F4DDC2', hazeB: '#DDB58C', dust: '#D9AE80',
  sand: '#E9BE8C', sandSh: '#C99068', fg: '#E6A671', fgRip: '#A9663F', fgLit: '#FBD3A2',
  berm0: '#7A5050', berm1: '#86595A', bermR: '#5E3B40', cloudSh: '#7A5254',
  lawn: '#79AC52', lawnSh: '#5C8F47', dryLawn: '#C7AA66', dryLawnSh: '#A88B55', dirt: '#CFA77E', dirtSh: '#B58A66',
  wall: '#C48A62', wallLit: '#E8B98A', cap: '#F4D5AA', wallSh: '#A8704F',
};
// pus: uzaklıkla artar; bahçenin ötesi (d_w > 2.3) kalın sıcak puslu (sonra tozlu) havada kaybolur
function hazeAmt(dc, dw, t) {
  const base = 1 - Math.exp(-Math.max(0, dc - 0.7) / 5.2);
  // bahçenin ötesi: başta sıcak pusun içinde neredeyse görünmez; toz yatıştıkça (81–84) puslu siluetler olarak belirir
  const ck = clearK(t), beyond = dw > 1.9 ? 1 - Math.exp(-(dw - 1.9) / (0.22 + 2.6 * ck)) : 0;
  return clamp(1 - (1 - base) * (1 - (1 - 0.08 * ck) * beyond), 0, 1 - 0.05 * ck);
}
function hazeCol(t) { return mix(COL.hazeA, COL.hazeB, dustK(t) * 0.8); }
// toz gölgesi: geri çekilmede görünen yakın zemin (kalkış kamerasının gerisi) bulut gölgesinde
const shadowK = dw => dw > 0.42 ? 0 : 0.18 + 0.82 * ss((-0.5 - dw) / 3);
const _tone = new Map(); let _toneT = -1;
function tone(col, dc, dw, t, extraShade = 0) {
  if (t !== _toneT) { _tone.clear(); _toneT = t; }
  const h = hazeAmt(dc, dw, t), sk = Math.max(shadowK(dw) * 0.62, extraShade);
  const key = col + ((h * 400) | 0) + ':' + ((sk * 200) | 0);
  let r = _tone.get(key); if (r) return r;
  r = toneRaw(col, h, sk, t); _tone.set(key, r); return r;
}
function toneRaw(col, h, sk, t) {
  let c = col;
  if (sk > 0) c = mix(c, '#5A3C42', sk);
  const dk = dustK(t); if (dk > 0) c = mix(c, COL.dust, 0.16 * dk);
  return mix(c, hazeCol(t), h);
}
// ---------- duvar ----------
// tepe profili (0..1 boyunca yükseklik çarpanı). ruin: yıkık parsel; seed
function wallProfile(n, seed, ruin) {
  const r = C.rnd(seed * 7919 + 11), out = new Float32Array(n + 1);
  const gaps = [];
  if (ruin) { const ng = 1 + Math.floor(r() * 2.4); for (let g = 0; g < ng; g++) gaps.push([0.1 + r() * 0.8, 0.08 + r() * 0.16, 0.25 + r() * 0.55]); }
  for (let k = 0; k <= n; k++) {
    const u = k / n; let h = 1 + 0.03 * Math.sin(u * 13 + seed) + 0.02 * Math.sin(u * 37 + seed * 2);
    for (const [c, w, depth] of gaps) { const q = Math.abs(u - c) / w; if (q < 1) { const step = Math.floor((1 - q) * 4) / 4; h -= depth * Math.min(1, step * 1.3 + 0.1); } }
    if (ruin) h *= 0.82 + 0.18 * hash(seed + 3.1);
    out[k] = Math.max(0.05, h);
  }
  return out;
}
const _prof = new Map();
function prof(key, n, seed, ruin) { if (!_prof.has(key)) { let q = wallProfile(n, seed, ruin); if (/^[lr]\d/.test(key)) for (let it = 0; it < 3; it++) q = q.map((v, i) => (q[Math.max(0, i - 1)] + 2 * v + q[Math.min(n, i + 1)]) / 4); _prof.set(key, q); } return _prof.get(key); }

// sabit d'de duvar (arka/ön): X1..X2, yükseklik profili; kameraya bakan yüz gölgede, kapak aydınlık
function wallFront(ctx, cam, t, X1, X2, d, h, pr, dw, opts = {}) {
  const n = pr.length - 1;
  const [ax, ay, s] = P(cam, X1, d), [bx] = P(cam, X2, d), dc = d + cam.c;
  const hc = hcAt(d), top = k => { const u = k / n; return [lerp(ax, bx, u), V.y + (hc - h * pr[k] * (opts.hmul ? opts.hmul(u) : 1)) * s]; };
  const st = s < 0.2 ? 8 : s < 0.4 ? 4 : s < 0.7 ? 2 : 1, ks = []; for (let k = 0; k < n; k += st) ks.push(k); ks.push(n);
  const face = new Path2D(); face.moveTo(ax, ay); for (const k of ks) { const [x, y] = top(k); face.lineTo(x, y); } face.lineTo(bx, ay); face.closePath();
  ctx.fillStyle = tone(COL.wall, dc, dw, t); ctx.fill(face);
  // tuğla sıraları (düşük kontrast)
  if (s > 0.26) {
    ctx.save(); ctx.clip(face); ctx.strokeStyle = rgba(tone(COL.wallSh, dc, dw, t), 0.42); ctx.lineWidth = Math.max(0.6, 2.2 * s);
    const bh = 26 * s; for (let y = ay - bh; y > ay - h * 1.1 * s; y -= bh) { ctx.beginPath(); ctx.moveTo(ax, y); ctx.lineTo(bx, y); ctx.stroke(); }
    const bw = 70 * s; let row = 0;
    for (let y = ay; y > ay - h * 1.1 * s; y -= bh, row++) for (let x = ax + (row % 2) * bw / 2 + hash(row + X1 * 0.01) * 10 * s; x < bx; x += bw) { if (hash(x * 0.37 + row) < 0.6) { ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y - bh); ctx.stroke(); } }
    // dipte toprak bandı
    ctx.fillStyle = rgba(tone(COL.wallSh, dc, dw, t), 0.55); ctx.fillRect(ax - 2, ay - 14 * s, bx - ax + 4, 14 * s);
    ctx.restore();
  }
  // kapak (üst yüz): aydınlık ince şerit (duvar kalınlığı kadar arkaya)
  const th = 0.045, s2 = 1 / (dc + th);
  const capP = new Path2D();
  if (s < 0.07) return face;
  for (const k of ks) { const [x, y] = top(k); if (k === 0) capP.moveTo(x, y); else capP.lineTo(x, y); }
  for (let i = ks.length - 1; i >= 0; i--) { const k = ks[i]; const u = k / n; const X = lerp(X1, X2, u); const x = V.x + (X - cam.xc) * s2, y = V.y + (hcAt(d + th) - h * pr[k] * (opts.hmul ? opts.hmul(u) : 1)) * s2; capP.lineTo(x, y); }
  capP.closePath(); ctx.fillStyle = tone(COL.cap, dc, dw, t); ctx.fill(capP);
  return face;
}
// sabit X'te yan duvar (d1..d2): kameraya bakan yüz; X kameranın solundaysa yüz +X'e bakar (gölge), sağındaysa −X (güneşe: aydınlık)
function wallSide(ctx, cam, t, X, d1, d2, h, pr, dw) {
  const n = pr.length - 1; const lit = X > cam.xc;
  const s0 = 1 / Math.max(0.05, (d1 + d2) / 2 + cam.c), st = s0 < 0.12 ? 6 : s0 < 0.25 ? 3 : 1;
  const pts = []; for (let k = 0; k <= n; k += (k + st > n && k < n ? n - k : st)) { const d = lerp(d1, d2, k / n); const [x, y, s] = P(cam, X, d); pts.push([x, y, y - h * pr[k] * s, s]); }
  const np = pts.length - 1;
  const face = new Path2D(); face.moveTo(pts[0][0], pts[0][1]); for (const p of pts) face.lineTo(p[0], p[2]); for (let k = np; k >= 0; k--) face.lineTo(pts[k][0], pts[k][1]); face.closePath();
  const dc = (d1 + d2) / 2 + cam.c;
  ctx.fillStyle = tone(lit ? COL.wallLit : COL.wallSh, dc, dw, t); ctx.fill(face);
  // kapak
  const off = lit ? -0.6 : 0.6, capW = 18;
  ctx.fillStyle = tone(COL.cap, dc, dw, t); ctx.beginPath();
  if (s0 < 0.07) return;
  for (let k = 0; k <= np; k++) { const p = pts[k]; if (k === 0) ctx.moveTo(p[0], p[2]); else ctx.lineTo(p[0], p[2]); }
  for (let k = np; k >= 0; k--) { const p = pts[k]; ctx.lineTo(p[0] + (X > cam.xc ? capW : -capW) * p[3], p[2] - 1.5 * p[3] * 0); }
  ctx.closePath(); ctx.fill(); void off;
}
// zemin dörtgeni
function groundQuad(ctx, cam, X1, X2, d1, d2, col) {
  const a = P(cam, X1, d1), b = P(cam, X2, d1), c = P(cam, X2, d2), e = P(cam, X1, d2);
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.lineTo(c[0], c[1]); ctx.lineTo(e[0], e[1]); ctx.closePath(); ctx.fill();
}
// taş ocak halkası (soğuk): taşlar + kül
function hearth(ctx, cam, t, X, d, dw, s0 = 1) {
  const [x, y, s] = P(cam, X, d); const dc = d + cam.c; if (s * s0 < 0.04) return;
  const R = 64 * s0;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const ash = tone('#6B5A55', dc, dw, t), ashD = tone('#4A3C3C', dc, dw, t);
  const fl = clamp(0.46 / dc, 0.07, 0.7);   // zemindeki dairenin kısalması (1 derinlik birimi = 1300 yanal birim)
  ctx.fillStyle = ash; ctx.beginPath(); ctx.ellipse(0, 0, R * 0.78, R * 0.78 * fl, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = ashD; ctx.beginPath(); ctx.ellipse(-4, 1, R * 0.4, R * 0.4 * fl, 0, 0, TAU); ctx.fill();
  // kömürleşmiş odun
  ctx.save(); ctx.rotate(-0.18); ctx.fillStyle = tone('#3A2C28', dc, dw, t); ctx.beginPath(); ctx.roundRect(-22, -5, 42, 7, 3.5); ctx.fill(); ctx.restore();
  const stones = 9;
  if (s * s0 < 0.36) {   // uzakta: taşlar tek tek değil, sade halka
    ctx.strokeStyle = tone('#9A887E', dc, dw, t); ctx.lineWidth = 12; ctx.beginPath(); ctx.ellipse(0, 2, R, R * fl, 0, 0, TAU); ctx.stroke();
    ctx.restore(); return;
  }
  for (let k = 0; k < stones; k++) {
    const a = Math.PI + (k / (stones - 1)) * Math.PI * 2; const sx = Math.cos(a) * R, sy = Math.sin(a) * R * fl;
    if (sy > 0) continue;
    K.rock(ctx, { x: sx, y: sy + 3, w: 17, h: 11, light: L, col: tone('#A8968A', dc, dw, t), colSh: tone('#6E5E58', dc, dw, t), seed: k + 3 });
  }
  for (let k = 0; k < stones; k++) {
    const a = (k / (stones - 1)) * Math.PI; const sx = Math.cos(a) * R, sy = Math.sin(a) * R * fl;
    K.rock(ctx, { x: sx, y: sy + 5, w: 19, h: 12, light: L, col: tone('#B8A496', dc, dw, t), colSh: tone('#76645C', dc, dw, t), seed: k + 13 });
  }
  ctx.restore();
}

// ---------- bir parsel (bahçe) ----------
function drawPlot(ctx, cam, t, lt, pl, own, figDraw) {
  const X1 = pl.xc - WX / 2, X2 = pl.xc + WX / 2, df = pl.df, db = df + PD;
  const dcF = df + cam.c; if (db + cam.c < 0.05) return;
  const [, , sB] = P(cam, pl.xc, db); if (sB < 0.006) return;
  // kendi satırındaki komşu (yıkık) bahçeler, açılışta pusun içinde görünmez kalır (ötedeki bahçelerle aynı pus; toz yatışınca belirir)
  const dw = (pl.row.own && !own) ? Math.max(df + 0.4, 2.9) : df + 0.4, seed = own ? 1 : 2 + ((pl.i + (pl.row.st ? 1 : 0)) & 1);   // yıkık bahçeler AYNI (iki aynalı çeşit)
  if (!own && hazeAmt(dcF + 0.3, dw, t) > 0.955) return;   // tamamen pus içinde: çizme
  const dk = own ? dryK(t) : 1;
  const dcm = Math.max(0.05, dcF + 0.5);
  if (pl.row.frag) { wallFront(ctx, cam, t, X1, X2, db, WALL_H, prof('b2', 40, 2, true), dw); return; }
  // zemin (çimen / kuru toprak)
  const dfc = Math.max(df, -cam.c + 0.04);
  // bahçe yere otursun: çevresinde ezilmiş toprak + sağ duvarın dışa ve öne düşen gölgesi
  { const q = P(cam, pl.xc, (dfc + db) / 2); if (q[2] > 0.12 && db + cam.c > 0.2) { const near = pl.row.df < 0, hk = 1 - hazeAmt(dcm, dw, t), hq = near ? 1 : hk, g0 = near ? groundCol(df, dcm, t) : tone('#E0B184', dcm, dw, t);
    groundQuad(ctx, cam, X1 - 30, X2 + 30, Math.max(dfc - 0.04, -cam.c + 0.04), db, rgba(mix(g0, '#6A4038', 0.16 * hq), 0.6 * Math.min(1, 1.3 * hq)));
    const a0 = P(cam, X2, db), a1 = P(cam, X2 + 105, Math.max(db - 0.13, -cam.c + 0.05)), a2 = P(cam, X2 + 105, Math.max(dfc - 0.02, -cam.c + 0.04)), a3 = P(cam, X2, dfc + 0.02);
    ctx.fillStyle = rgba(mix(g0, '#5A343A', 0.42 * hq), near ? 0.42 : 0.6 * Math.min(1, 1.3 * hq));   // gölge, sahibi olan duvarla AYNI pusta
    ctx.beginPath(); ctx.moveTo(a0[0], a0[1]); ctx.lineTo(a1[0], a1[1]); ctx.lineTo(a2[0], a2[1]); ctx.lineTo(a3[0], a3[1]); ctx.closePath(); ctx.fill(); } }
  groundQuad(ctx, cam, X1, X2, dfc, db, tone(own ? mix(COL.lawn, COL.dryLawn, dk) : COL.dirt, dcm, dw, t));
  // arka duvarın gölgesi (kameraya doğru, sağa kayık)
  const shD = 0.2, shX = 90;
  const a = P(cam, X1, db), b = P(cam, X2, db), c2 = P(cam, X2, Math.max(dfc, db - shD)), e = P(cam, X1 + shX, Math.max(dfc, db - shD));
  ctx.fillStyle = tone(own ? mix(COL.lawnSh, COL.dryLawnSh, dk) : COL.dirtSh, dcm, dw, t);
  ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.lineTo(c2[0], c2[1]); ctx.lineTo(e[0], e[1]); ctx.closePath(); ctx.fill();
  // çim/kuru ot benekleri
  if (sB > 0.05) {
    const r = C.rnd(seed * 13 + 5); const n = own ? 34 : 9;
    for (let k = 0; k < n; k++) {
      const X = lerp(X1 + 60, X2 - 60, r()), d = lerp(dfc + 0.04, db - 0.05, r()); if (d < dfc) continue;
      const [x, y, s] = P(cam, X, d); if (s < (own ? 0.2 : 0.34) || y > 2100) continue;
      K.grass(ctx, { x, y, s: s * (own ? 1.1 : 0.9) * (0.7 + 0.5 * r()), t: lt + k * 0.37, light: L, seed: k + seed, n: own ? 7 : 5, h: own ? 34 : 26, spread: 26,
        col: tone(own ? mix('#4E8A45', '#A88E58', dk) : '#9A8256', d + cam.c, dw, t), colLit: tone(own ? mix('#8CC46A', '#D9C084', dk) : '#BFA272', d + cam.c, dw, t), sway: own ? 2.2 + wind(t, x) * 6 : 0.6, dry: own ? dk : 1 });
    }
  }
  if (pl.row.frag) { wallFront(ctx, cam, t, X1, X2, db, WALL_H, prof('b2', 40, 2, true), dw); return; }
  // arka duvar
  const prB = own ? prof('own_b', 60, 7, false) : prof('b' + seed, 40, seed, true);
  const nearL = cam.xc < X1, nearR = cam.xc > X2;
  if (own) ownBackWall(ctx, cam, t, X1, X2, db, prB, dw);
  else wallFront(ctx, cam, t, X1, X2, db, WALL_H, prB, dw);
  // yan duvarlar: uzak olan önce
  const prL = own ? prof('own_l', 30, 8, false) : prof('l' + seed, 30, seed + 1, true), prR = own ? prof('own_r', 30, 9, false) : prof('r' + seed, 30, seed + 2, true);
  const d1 = Math.max(df, -cam.c + 0.05);
  if (!nearL) wallSide(ctx, cam, t, X1, d1, db, WALL_H, prL, dw);
  if (!nearR) wallSide(ctx, cam, t, X2, d1, db, WALL_H, prR, dw);
  // ağaç (+ gölgesi), ocak, yolcu: uzaktan yakına
  const items = [
    { d: df + TREEP.dd, f: () => tree(ctx, cam, t, lt, pl.xc + TREEP.dx, df + TREEP.dd, dw, own, seed) },
    { d: df + HEARTHP.dd, f: () => hearth(ctx, cam, t, pl.xc + HEARTHP.dx, df + HEARTHP.dd, dw) },
  ];
  if (own && figDraw) items.push({ d: df + FIGP.dd, f: () => figDraw(P(cam, pl.xc + FIGP.dx, df + FIGP.dd)) });
  items.sort((p, q) => q.d - p.d).forEach(it => { if (it.d + cam.c > 0.06) it.f(); });
  if (nearL) wallSide(ctx, cam, t, X1, d1, db, WALL_H, prL, dw);
  if (nearR) wallSide(ctx, cam, t, X2, d1, db, WALL_H, prR, dw);
  // ön eşik (alçak kerpiç bordür)
  if (df + cam.c > 0.06 && 1 / (df + cam.c) > 0.1) wallFront(ctx, cam, t, X1, X2, df, own ? 26 : 22, own ? prof('own_f', 40, 5, false) : prof('f' + seed, 40, seed + 4, true), dw);
}
// rüzgâr dalgası: ekran x'inde dalga cephesi (sağdan sola, 78.7–79.4); döner: o noktadaki itme 0..1
function waveFront(t) { return lerp(1350, -350, C.clamp((t - T.wave) / 0.7)); }
function wind(t, x) { const u = t - T.wave; if (u < -0.05 || u > 1.6) return 0; const f = waveFront(t); const dx = x - f; return dx < 0 ? 0 : Math.exp(-dx / 260) * (1 - C.clamp((u - 0.7) / 0.9)); }

function tree(ctx, cam, t, lt, X, d, dw, own, seed) {
  const [x, y, s] = P(cam, X, d); if (s < 0.07) return; const dc = d + cam.c;
  const dk = own ? dryK(t) : 1;
  const w = own ? wind(t, x) : 0;
  // gölge (sağa ve kameraya)
  ctx.fillStyle = rgba(tone(own ? mix(COL.lawnSh, COL.dryLawnSh, dk) : COL.dirtSh, dc, dw, t), 0.9);
  ctx.beginPath(); ctx.ellipse(x + 72 * s, y + 12 * s, 122 * s, 32 * s, 0.06, 0, TAU); ctx.fill();
  ctx.save(); ctx.translate(x, y); ctx.rotate(-0.06 * w); ctx.translate(-x, -y);
  const bare = own ? ss(C.prog(t, T.dry + 0.05, 0.7)) : 1;
  if (!own) { // yıkık bahçelerin kuru ağaçları: aynı tür, her birinin dalları başka
    const v = hash(X * 0.013 + d * 1.7), q = c => tone(c, dc, dw, t);
    G.dryBranch(ctx, { x, y: y + 2 * s, s: s * (0.9 + 0.3 * v), h: 165, w: 44, ang: (v - 0.5) * 0.22, seed: 3 + Math.floor(v * 9), depth: s < 0.2 ? 3 : s < 0.36 ? 4 : 5, t: lt, light: L, sway: 0.7, col: q('#5F4236'), lit: s > 0.2 ? q('#94694E') : null });
    ctx.restore(); return;
  }
  G.dryBranch(ctx, { x, y: y + 2 * s, s, h: 236, w: 46, ang: 0.06, seed: 17, depth: 5, t: lt, light: L, sway: 0.8 + 3 * w, col: tone('#6E4C36', dc, dw, t), lit: tone('#A17452', dc, dw, t) });
  if (bare < 0.99) { const q = c => tone(mix(c, '#C9A850', dk * 0.75), dc, dw, t), R = 262 * s;
    G.crown(ctx, { x: x + K.wob(lt, 3.6, 4) * 2 * s * 2.6 - (14 + 40 * w) * s, y: y - 548 * s, R, t: lt, light: L, k: 1 - bare, sway: 1.4 + 4 * w, back: q('#2F7650'), leaf: q('#469A58'), lit: q('#7CBF66'), hi: q('#A6D67E') }); }
  ctx.restore();
  // düşen yapraklar (yalnız kendi ağacı)
  if (own) {
    const u = t - T.dry; if (u > 0 && u < 2.6) {
      for (let k = 0; k < 22; k++) {
        const r1 = hash(k * 3.1 + 1), r2 = hash(k * 5.7 + 2), r3 = hash(k * 7.3 + 3);
        const st = r1 * 0.6, a = u - st; if (a < 0) continue;
        const fall = a * (95 + 50 * r2), drift = -a * (120 + 90 * r3) - 30 * a * a;
        const lx = x + (r2 - 0.4) * 170 * s * 2.6 + drift * s * 2.6, ly = y - (300 - r3 * 90) * s * 2.6 + fall * s * 2.6 + Math.sin(a * 5 + k) * 8 * s;
        const al = clamp(1 - (a - 1.3) / 0.8) * clamp(a / 0.12);
        if (al <= 0) continue;
        K.leaf(ctx, { x: lx, y: ly, s: 1.15 * s * 2.6 * al, rot: a * (3 + 4 * r1) + k, col: tone(mix('#86C06A', '#D9B85A', clamp(a * 0.8)), dc, dw, t), colSh: tone(mix('#4E9A57', '#A8843E', clamp(a * 0.8)), dc, dw, t) });
      }
    }
  }
}

// kendi bahçesinin arka duvarı: 80.8'de çatlar, bir bölümü yıkılır (tuğlalar öne düşer, dipte yığılır)
const BRK = { u0: 0.47, u1: 0.7 };    // yıkılan bölüm (duvar boyunca; yolcunun dizleri ile ağaç arasında, açıkta görünür)
// yıkılan bölümün blokları: [u merkezi, alt kenar (WALL_H oranı), genişlik (u), yükseklik (oran), gecikme, yön]
const CHUNKS = [[0.505, 0.62, 0.045, 0.36, 0.00, -1], [0.55, 0.55, 0.05, 0.44, 0.05, 1], [0.6, 0.5, 0.055, 0.48, 0.02, -1], [0.65, 0.58, 0.05, 0.4, 0.08, 1],
  [0.525, 0.25, 0.045, 0.3, 0.16, 1], [0.585, 0.18, 0.055, 0.3, 0.12, -1], [0.635, 0.26, 0.045, 0.28, 0.2, 1], [0.675, 0.66, 0.035, 0.28, 0.1, 1]];
// kırık kerpiç parçası: köşeleri kopuk çokgen; ışık dünyaya göre (üst-sol kenar aydınlık, sağ-alt kenar gölge), parça hangi açıda yatarsa yatsın
function rubble(ctx, cx, cy, w, h, rot, sd, s, col) {
  const j = k => (hash(sd * 5.7 + k * 2.3) - 0.5), co = Math.cos(rot), si = Math.sin(rot);
  const L = [[-0.5, -0.36 + j(1) * 0.2], [-0.2 + j(2) * 0.2, -0.5], [0.34 + j(3) * 0.16, -0.46], [0.5, -0.16 + j(4) * 0.2], [0.46 + j(5) * 0.08, 0.5], [-0.3 + j(6) * 0.2, 0.5], [-0.5, 0.26 + j(7) * 0.2]];
  const W2 = L.map(([u, v]) => [cx + u * w * co - v * h * si, cy + u * w * si + v * h * co]);
  const poly = (dx, dy) => { const q = new Path2D(); W2.forEach(([x, y], i) => i ? q.lineTo(x + dx, y + dy) : q.moveTo(x + dx, y + dy)); q.closePath(); return q; };
  ctx.save(); ctx.clip(poly(0, 0));
  ctx.fillStyle = col.cap; ctx.fill(poly(0, 0));
  ctx.fillStyle = col.sh; ctx.fill(poly(2.6 * s, 5.2 * s));                      // üst-solda ince aydınlık kenar kalır
  ctx.save(); ctx.clip(poly(2.6 * s, 5.2 * s)); ctx.fillStyle = col.w; ctx.fill(poly(-7 * s, -3 * s)); ctx.restore();   // sağ-altta gölge yüz kalır
  ctx.strokeStyle = col.sh; ctx.globalAlpha = 0.55; ctx.lineWidth = Math.max(0.8, 1.7 * s); ctx.beginPath();            // tuğla derzi
  ctx.moveTo(cx - 0.6 * w * co, cy - 0.6 * w * si); ctx.lineTo(cx + 0.6 * w * co, cy + 0.6 * w * si); ctx.stroke();
  ctx.restore();
  return W2;
}
const RUB_ROT = [0.55, -0.95, 0.3, -0.5, 1.15, -0.28, 0.8, -1.2];    // yere yatış açıları
// yığının eteğindeki küçük kırıklar: [u, öne kayma, boy, açı]
const CRUMBS = [[0.452, 16, 17, 0.5], [0.487, 24, 12, -0.7], [0.53, 27, 15, 0.2], [0.572, 23, 11, 1.0], [0.612, 28, 16, -0.4], [0.662, 22, 13, 0.7], [0.703, 17, 18, -0.25], [0.728, 21, 10, 0.9]];
function ownBackWall(ctx, cam, t, X1, X2, d, pr, dw) {
  const ck = crackK(t), fk = fallK(t);
  // kalan duvar: kırık kenar basamaklı (tuğla sıraları), ortada en derin
  const lost = u => { if (u < BRK.u0 || u > BRK.u1) return 0; const q = (u - BRK.u0) / (BRK.u1 - BRK.u0); const v = 1 - Math.abs(q - 0.5) * 2; return clamp(Math.floor(clamp(v * 1.5, 0, 1) * 6) / 6 * 0.82 + 0.06, 0, 0.88); };
  const hmul = u => 1 - lost(u) * C.easeIn(clamp(fk * 1.6));
  const face = wallFront(ctx, cam, t, X1, X2, d, WALL_H, pr, dw, { hmul });
  const [ax, ay, s] = P(cam, X1, d), [bx] = P(cam, X2, d), dc = d + cam.c;
  const W = bx - ax;
  // çatlak: tepeden aşağı inen, tuğla derzlerini izleyen basamaklı kırık + bir dal (0,28 sn)
  if (ck > 0 && fk < 1) {
    const bh = 26 * s, bw = 70 * s, r = C.rnd(77); const pts = [[lerp(ax, bx, 0.585), ay - WALL_H * s]];
    for (let k = 0; k < 6; k++) { const [x0, y0] = pts[pts.length - 1]; pts.push([x0, y0 + bh]); pts.push([x0 + (r() - 0.5) * bw * 0.8, y0 + bh]); }
    const br = [[lerp(ax, bx, 0.585), ay - WALL_H * s + bh * 2]]; for (let k = 0; k < 3; k++) { const [x0, y0] = br[br.length - 1]; br.push([x0 + bw * 0.45, y0]); br.push([x0 + bw * 0.45, y0 + bh]); }
    ctx.save(); ctx.clip(face); ctx.strokeStyle = tone('#3E261F', dc, dw, t); ctx.lineWidth = Math.max(1.6, 5 * s); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ctx.globalAlpha = 1 - clamp((fk - 0.3) * 2);
    for (const [P2, k0] of [[pts, ck], [br, clamp(ck * 1.6 - 0.6)]]) {
      const nUse = k0 * (P2.length - 1); if (nUse <= 0) continue;
      ctx.beginPath(); ctx.moveTo(P2[0][0], P2[0][1]);
      for (let k = 1; k <= Math.ceil(nUse); k++) { const f = Math.min(1, nUse - (k - 1)); const [x0, y0] = P2[k - 1], [x1, y1] = P2[k]; ctx.lineTo(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f); }
      ctx.stroke();
    }
    ctx.restore();
  }
  // düşen bloklar: öne (kameraya) devrilip düşer, duvarın dibinde moloz yığını olur
  if (fk > 0) {
    const wC = tone(COL.wall, dc, dw, t), capC = tone(COL.cap, dc, dw, t), shC = tone(COL.wallSh, dc, dw, t);
    // dipte moloz yığını (bloklar indikçe büyür)
    const pile = C.ss(clamp((fk - 0.45) / 0.55));
    if (pile > 0) {
      ctx.fillStyle = shC; ctx.beginPath(); const px0 = lerp(ax, bx, BRK.u0 - 0.03), px1 = lerp(ax, bx, BRK.u1 + 0.03), ph = 34 * s * pile;
      ctx.moveTo(px0, ay + 8 * s); ctx.quadraticCurveTo(lerp(px0, px1, 0.3), ay - ph * 1.1, lerp(px0, px1, 0.55), ay - ph); ctx.quadraticCurveTo(lerp(px0, px1, 0.85), ay - ph * 0.6, px1, ay + 8 * s); ctx.closePath(); ctx.fill();
    }
    const col = { w: wC, cap: capC, sh: shC };
    CHUNKS.map((c, i) => [c, i]).sort((p, q) => q[0][1] - p[0][1]).forEach(([[uc, yb, wu, hh, dl, sg], i]) => {
      const a = clamp((fk - dl) / (0.86 - dl)); if (a <= 0) return;
      const w = wu * W * (0.95 + 0.3 * hash(i * 3.1)), h = hh * WALL_H * s * 0.86, rot = RUB_ROT[i] * (a < 1 ? a : 1);
      const co = Math.abs(Math.cos(RUB_ROT[i])), si = Math.abs(Math.sin(RUB_ROT[i])), half = (w * si + h * co) * 0.47;   // yatarken yarı yükseklik
      const x0 = lerp(ax, bx, uc), y0 = ay - (yb + hh / 2) * WALL_H * s;                                             // duvardaki merkezi
      const back = i < 4 ? 1 : 0;                                                                                      // arkadakiler yığının üstüne, öndekiler yere yatar
      const x1 = x0 + sg * w * (0.35 + 0.25 * hash(i * 7.7)), gy = ay + (back ? -9 : 9 + 9 * hash(uc * 9)) * s, y1 = gy - half;
      const x = lerp(x0, x1, a), y = lerp(y0, y1, a * a);
      if (a > 0.55) { ctx.fillStyle = rgba('#6B4A35', 0.3 * C.ss((a - 0.55) / 0.45)); ctx.beginPath(); ctx.ellipse(x + 4 * s, gy + 1.5 * s, (w * co + h * si) * 0.55, 4.6 * s, 0, 0, TAU); ctx.fill(); }
      rubble(ctx, x, y, w, h, rot, i + 1, s, col);
    });
    CRUMBS.forEach(([u, dy, z, r], i) => {
      const k = C.ss(clamp((fk - 0.5 - 0.03 * i) / 0.2)); if (k <= 0) return;
      const x = lerp(ax, bx, u), y = ay + dy * s - (1 - k) * 26 * s, w = z * 1.35 * s, h = z * 0.85 * s;
      ctx.fillStyle = rgba('#6B4A35', 0.28 * k); ctx.beginPath(); ctx.ellipse(x + 3 * s, ay + (dy + z * 0.42) * s, w * 0.6, 2.8 * s, 0, 0, TAU); ctx.fill();
      rubble(ctx, x, y, w * (0.5 + 0.5 * k), h * (0.5 + 0.5 * k), r, 20 + i, s * 0.8, col);
    });
    // toz bulutçuğu (kısa, sakin; yere vuruşta)
    const pu = clamp((fk - 0.45) / 0.55); if (pu > 0 && pu < 1) {
      const cx = lerp(ax, bx, (BRK.u0 + BRK.u1) / 2), cy = ay - 24 * s;
      for (let k = 0; k < 6; k++) { const rr = (70 + 70 * pu) * s * (0.6 + 0.25 * k / 5), ox = (k - 2.5) * 46 * s * (0.6 + pu); const al = 0.34 * Math.sin(Math.PI * pu) * (1 - k * 0.08);
        const g2 = ctx.createRadialGradient(cx + ox, cy - k * 7 * s, 0, cx + ox, cy - k * 7 * s, rr); g2.addColorStop(0, rgba('#E7C49A', al)); g2.addColorStop(1, rgba('#E7C49A', 0));
        ctx.fillStyle = g2; ctx.beginPath(); ctx.arc(cx + ox, cy - k * 7 * s, rr, 0, TAU); ctx.fill(); }
    }
  }
}

// ---------- gök, uzak sırtlar, toz bulutu ----------
const SKY = [[0, '#86B9DD'], [0.25, '#A9CDE6'], [0.42, '#DCE3EA'], [0.55, '#F7EBD9'], [0.66, '#F8E0C0']];
// uzak kumullar (ufkun üstünde pusta yükselen sıralar) ve bahçenin arkasındaki ovada alçak kumullar: [d, taban ofseti, boy, tohum, genişlik/boy]
const FAR = [[46, 700, 2900, 71, 4.2], [30, 640, 1500, 75, 4.4], [19, 620, 760, 78, 4.6]].map(([d, off, h, sd, w]) => ({ d, off, h, bot: d < 20 ? 640 : 0, items: G.duneItems(sd, { x0: -900 * d, x1: 900 * d, h, w }) }));
const MID = [[11, 600, 330, 81, 4.6], [6.0, 598, 200, 84, 4.9], [3.2, 590, 92, 89, 5.4]].map(([d, off, h, sd, w]) => ({ d, off, h, bot: d < 4 ? 1080 : d < 7 ? 740 : 0, items: G.duneItems(sd, { x0: -1100 * d, x1: 1100 * d, h, w, gap: 1.5 }) }));
// uzakta, kendi hâlinde yeşil bahçeler (rüzgârdan önce): [ekran x, d, tür, boy, tohum]
const FARG = [[-30, 6.4, 't', 1.0, 3], [96, 5.2, 't', 1.1, 5], [160, 7.4, 'p', 1.0, 2], [205, 7.4, 'p', 0.8, 4], [905, 4.4, 't', 1.0, 6], [1010, 6.0, 'p', 1.05, 1], [1056, 6.0, 'p', 0.85, 7], [838, 7.6, 't', 0.95, 8], [1190, 5.0, 't', 1.1, 9]];
function sky(ctx, t, lt, cam) {
  const dk = dustK(t), ck = cloudK(t);
  const sk = SKY.map(([o, c], i) => [o, mix(c, i >= 2 ? '#E8C49C' : '#C9C3B8', dk * (i >= 2 ? 0.55 : 0.4) + ck * (i >= 3 ? 0.12 : 0))]);
  G.skyFill(ctx, sk, -300, V.y + 60, V.y + 10);
  // güneş: alçak, solda; toz kalktıkça soluklaşır
  const sx = 150 - cam.xc * 0.004, sy = 380;
  C.sunDisc(ctx, sx, sy, 150, 'rgba(0,0,0,0)', '#FFF0D2', 3.0, 0.4 * (1 - 0.5 * dk));
  C.sunDisc(ctx, sx, sy, 44, mix('#FFF8EA', '#F6E2C4', dk * 0.7), '#FCE0B0', 4.4, 0.65 * (1 - 0.55 * dk));
  K.skyLayer(ctx, 'golden', { t: lt, sky: false, drift: 11, cloudCol: mix('#FBF5EC', '#EAD3B4', dk), clouds: [[-60, 300, 300, 18, 0.85], [60, 334, 150, 11, 0.7], [600, 230, 260, 16, 0.8], [700, 262, 120, 9, 0.6], [520, 420, 300, 12, 0.5]] });
}
// çok parçalı öğeyi söndürme: grup ayrı tuvale OPAK çizilir, sonra tek alfa ile basılır (iç daireler/bindirmeler görünmez)
let _grpC = null;
function group(ctx, a, y0, y1, fn) {
  if (a >= 0.995) { ctx.save(); fn(ctx); ctx.restore(); return; }
  if (!_grpC) _grpC = C.createCanvas(C.W, 900);
  const h = Math.min(900, Math.ceil(y1 - y0)), g = _grpC.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, C.W, 900);
  g.save(); g.beginPath(); g.rect(0, 0, C.W, h); g.clip(); g.translate(0, -y0); fn(g); g.restore();
  ctx.save(); ctx.globalAlpha = a; ctx.drawImage(_grpC, 0, 0, C.W, h, 0, y0, C.W, h); ctx.restore();
}
function dunesAt(ctx, cam, r, lit, shade, mist, ma) {
  const dc = r.d + cam.c, s = 1 / dc, x0 = cam.xc + (-30 - V.x) * dc, x1 = cam.xc + (1110 - V.x) * dc;
  ctx.save(); ctx.translate(V.x - cam.xc * s, V.y); ctx.scale(s, s);
  G.duneField(ctx, { base: x => r.off + r.h * 0.07 * Math.sin(x / (r.h * 3.4) + r.d), items: r.items, x0, x1, step: 22 * dc, px: dc, bottom: r.bot ? (r.bot - V.y) * dc : r.off + r.h * 1.3 + 20 * dc, lit, shade, light: L, mist: { col: mist, a: ma, y0: r.off - r.h * 0.7, y1: r.off + r.h * 0.62 } });
  ctx.restore();
}
// bahçenin arkasındaki ova: pusta alçak kumullar + tek tük yeşil bahçe; rüzgâr dalgasıyla toza karışıp görünmez olur, sonra yerlerinde yıkık bahçeler belirir
const d0 = r => (r.d < 4 ? 1 : 0.85);
function plain(ctx, t, lt, cam) {
  const vis = 1 - ss(C.prog(t, T.wave + 0.15, 1.5)); if (vis <= 0.01) return; const hz = hazeCol(t);
  group(ctx, vis, 330, 1110, ctx => {
  for (const [i, r] of MID.entries()) {
    const f = [0.62, 0.44, 0.26][i]; dunesAt(ctx, cam, r, mix('#F0C592', hz, f), mix('#D39A70', hz, f), mix(hz, '#EDC498', 0.45), d0(r));
    for (const [x, d, kind, sc, sd] of FARG) {
      if (d > r.d || (i + 1 < MID.length && d <= MID[i + 1].d)) continue;
      const X = (x - V.x) * d, [sx, sy, s] = P(cam, X, d), q = clamp(0.3 + (d - 4) * 0.1, 0.3, 0.66), g = c => mix(c, hz, q);
      ctx.fillStyle = rgba(g('#B98A62'), 0.55); ctx.beginPath(); ctx.ellipse(sx + 60 * s, sy + 6 * s, 210 * s, 24 * s, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = g('#8DB266'); ctx.beginPath(); ctx.ellipse(sx, sy + 2 * s, 170 * s, 20 * s, 0, 0, TAU); ctx.fill();
      if (kind === 't') { const z = 2.1 * sc * s; K.tree(ctx, { x: sx, y: sy, s: z, grow: 0.62, t: lt + sd, light: L, seed: sd, sway: 1, bare: 1, trunk: g('#6E4C36'), trunkLit: g('#9A6E4E') });
        G.crown(ctx, { x: sx, y: sy - z * 258, R: z * (96 + 14 * hash(sd)), t: lt + sd, light: L, lod: true, back: g('#3B7F55'), leaf: g('#4E9A57'), lit: g('#86C06A'), hi: g('#A3D07C') }); }
      else K.palm(ctx, { x: sx, y: sy, s: 1.7 * sc * s, h: 250, t: lt + sd, flat: true, col: g('#5C8A58'), seed: sd, sway: 0.8, lean: sd % 2 ? 0.06 : -0.05 });
    }
  }
  });
}
function farLand(ctx, t, lt, cam) {
  const dk = dustK(t), hz = hazeCol(t);
  const sx = -cam.xc * 0.02;
  for (const [i, r] of FAR.entries()) {
    const f = [0.74, 0.6, 0.46][i] + 0.2 * dk; dunesAt(ctx, cam, r, mix(['#D8CCDA', '#E6CFC6', '#EFCFA8'][i], hz, f), mix(['#BFB3CC', '#CDAFAE', '#D3A585'][i], hz, f), hz, r.bot ? 1 : 0.9);
  }
  // toz fırtınası cephesi (haboob): sağ ufuktan kabarıp yükselen toz duvarı. Üst kenarı çeşitli boyda kabarcıklar; sol uçta
  // yuvarlanarak alçalan cephe; gövde aşağı doğru yoğunlaşıp ufuk pusuna karışır. Işık soldan (güneş): kabarcıkların sol-üstü açık.
  const ck = cloudK(t); if (ck > 0) {
    const adv = C.ss(C.prog(t, T.dust + 1.0, T.wave - T.dust - 0.6));   // yaklaşırken büyür, sola ilerler
    const fade = 1 - C.ss(C.prog(t, T.wave + 0.1, 1.5));               // rüzgârla dağılıp tozlu havaya karışır
    if (fade > 0.01) {
      const base = V.y + 40, H0 = (120 + 150 * adv) * ck, xL = 600 + sx * 3 - 330 * adv;
      const Hx = x => { const u = clamp((x - xL) / (300 + 140 * adv)); return H0 * (0.22 + 0.78 * C.ss(u)) * (0.88 + 0.12 * Math.sin(x * 0.009 + 1.3)); };
      const puffs = []; let x = xL + 20, k = 0;
      while (x < 1300) { const h = Hx(x), r = h * (0.36 + 0.18 * hash(k * 3.1 + 0.7)); const ph = lt * (0.5 + 0.3 * hash(k * 5.3)) + k * 1.7;
        puffs.push([x - Math.sin(ph) * 2.5, base - h + r * 0.92 - Math.max(0, Math.sin(ph * 0.7)) * 3, r * (1 + 0.03 * Math.sin(ph))]);
        x += r * (0.8 + 0.35 * hash(k * 2.3)); k++; }
      const lit = mix('#EDC99E', hz, 0.2), shd = mix('#CC9C70', hz, 0.16), deep = mix('#B9895D', hz, 0.3);
      // gövde: kabarcıkların birleşimi + merkezlerinden tabana inen dolgu (dikdörtgen/düz üst kenar yok)
      const body = new Path2D();
      body.moveTo(puffs[0][0] - puffs[0][2], base + 30); for (const [px, py] of puffs) body.lineTo(px, py); body.lineTo(1400, puffs[puffs.length - 1][1]); body.lineTo(1400, base + 30); body.closePath();
      for (const [px, py, r] of puffs) { body.moveTo(px + r, py); body.arc(px, py, r, 0, TAU); }
      group(ctx, fade, Math.floor(base - 420), Math.ceil(base + 40), ctx => {
      const gb = ctx.createLinearGradient(0, base - H0, 0, base + 10); gb.addColorStop(0, shd); gb.addColorStop(0.55, shd); gb.addColorStop(1, deep);
      ctx.fillStyle = gb; ctx.fill(body, 'nonzero');
      // ışık soldan-yukarıdan: her kabarcığın sol-üst hilali açık (sağdaki kabarcık bir öncekinin hilalini örter → katmanlı kabarma)
      ctx.save(); ctx.clip(body);
      for (let i = 0; i < puffs.length; i++) {
        const [px, py, r] = puffs[i];
        ctx.fillStyle = lit; ctx.beginPath(); ctx.arc(px - r * 0.2, py - r * 0.18, r * 0.86, 0, TAU); ctx.fill();
        if (i + 1 < puffs.length) { const [qx, qy, qr] = puffs[i + 1]; ctx.fillStyle = shd; ctx.beginPath(); ctx.arc(qx, qy, qr, 0, TAU); ctx.fill(); }
      }
      ctx.restore();
      ctx.save(); ctx.clip(body);
      const gb2 = ctx.createLinearGradient(0, base - H0 * 0.55, 0, base + 10); gb2.addColorStop(0, rgba(deep, 0)); gb2.addColorStop(1, rgba(deep, 0.9));
      ctx.fillStyle = gb2; ctx.fillRect(-100, base - H0, 1400, H0 + 40);
      ctx.restore();
      // taban: ufuk pusuna karışır
      C.fogBand(ctx, base - 70, base + 26, hz, 0.8, -400, 1600);
      });
    }
  }
}

// ---------- zemin ----------
function farGround(ctx, cam, t) {
  // zemin: ufuktan aşağı kum; her yüksekliğin rengi o derinliğin pusuyla (parsellerle aynı hava perspektifi)
  const y1 = V.y + 900, g = ctx.createLinearGradient(0, V.y, 0, y1);
  for (let k = 0; k <= 14; k++) { const u = k / 14, y = V.y + 2 + (y1 - V.y) * u * u; const dc = HC / (y - V.y), dw = dc - cam.c; g.addColorStop(u * u, tone(COL.sand, dc, dw, t)); }
  ctx.fillStyle = g; ctx.fillRect(-50, V.y, 1180, 1400);
}
// yakın katman: d derinliğinde, c=cRef'in ekranında tasarlanır; kamera geri çekilince kaçış noktasına doğru küçülür (tek izdüşüm)
function nearAt(ctx, cam, d, cRef, fn) {
  const dc = d + cam.c; if (dc < 0.12) return; const k = (d + cRef) / dc, tx = V.x - cam.xc / dc, v0 = V.x + (-40 - tx) / k, v1 = V.x + (1120 - tx) / k; if (k < 0.075) return;
  ctx.save(); ctx.translate(tx, V.y); ctx.scale(k, k); ctx.translate(-V.x, -V.y); fn({ k, dc, v0, v1, x0: v0 - 20, x1: v1 + 20 }); ctx.restore();
}
// bahçenin oturduğu tepenin sırtı (ortada bahçe, iki yana iner) ve önündeki iki yamaç (tasarım c=0)
const BERM = Z.spline([[-900, 1150], [-220, 1056], [40, 990], [220, 951], [500, 940], [790, 951], [970, 996], [1240, 1076], [1900, 1160]]);
const H1 = Z.spline([[-900, 1540], [-170, 1462], [60, 1392], [236, 1322], [430, 1398], [660, 1498], [920, 1578], [1320, 1650], [2100, 1710]]);
const H2 = Z.spline([[-900, 2100], [60, 2030], [400, 1888], [690, 1738], [950, 1590], [1210, 1476], [1470, 1430], [1820, 1500], [2600, 1600]]);
function foreGround(ctx, cam, t, lt) {
  const dk = dustK(t), dr = dryK(t) * 0.6, tf = (list, P0, d, pal) => { for (const [x, dy, sc, sd, n] of list) { const sx = V.x + (x - V.x) * d / (d + cam.c) - cam.xc / (d + cam.c);
    Z.tuft(ctx, { x, y: P0(x) + dy, s: sc, t: lt + sd * 0.23, light: L, seed: sd, n: n || 10, h: 64, col: tone(pal[0], d + cam.c, d, t), colLit: tone(pal[1], d + cam.c, d, t), sway: 3.1 + 1.4 * dk + 7 * wind(t, sx), dry: dr }); } };
  const T1 = ['#7C8244', '#C9C878'], T2 = ['#66552F', '#DDBC74'];
  // tepe: ışıklı sırt kaması + gölge yüzü (yazının zemini)
  nearAt(ctx, cam, 1.32, 0, e => {
    const q = c => tone(c, e.dc, 1.32, t);
    ctx.fillStyle = q('#E3AE7C'); ctx.fill(Z.body(x => BERM(x) - Math.max(0, 9 * Math.sin(x * 0.0052 + 0.3) + 5 * Math.sin(x * 0.013 + 1.3) - 1), e.x0, e.x1, 2600));
    Z.face(ctx, { prof: BERM, x0: e.x0, x1: e.x1, bottom: 2600, yTop: 940, yMid: 1110, yBot: 1500, c0: q('#7F565F'), c1: q('#6A4246'), c2: q('#8A5A4E'),
      forms: [{ path: (() => { const p = new Path2D(); p.moveTo(640, 900); p.bezierCurveTo(690, 1040, 850, 1090, 880, 1200); p.bezierCurveTo(910, 1320, 1010, 1380, 1060, 1560); p.lineTo(5000, 1560); p.lineTo(5000, 900); p.closePath(); return p; })(), col: q('#8C626A'), a: 0.34 }] });
    if (e.k > 0.4) Z.slopeRipples(ctx, { prof: BERM, x0: e.v0, x1: e.v1, d0: 50, d1: 560, rows: 8, flat: 0.45, flatY: 960, t: lt, speed: -6, col: q('#4E3036'), a: 0.26, thick: 3.4, amp: 5, len: 400, seed: 5, persp: 1.15 });
    if (e.k > 0.3) tf([[96, 10, 0.95, 31, 9], [858, 12, 1.0, 33, 9], [902, 26, 0.7, 34, 7], [1010, 16, 0.85, 35, 8]], BERM, 1.32, T1);
  });
  Z.haze(ctx, { y: V.y + 880 / (1 + cam.c), h: 420 / (1 + cam.c), col: tone('#C98F72', 1 + cam.c, 1, t), a: 0.22 * clamp(1.2 - cam.c), t: lt, x0: -100, x1: 1200 });
  // sol yamaç: güneşe bakan yanı açık, sağ yüzü gölgede (S kıvrımlı sırt)
  nearAt(ctx, cam, 0.58, 0, e => {
    const q = c => tone(c, e.dc, 0.58, t);
    Z.hump(ctx, { prof: H1, peak: 236, x0: e.x0, x1: e.x1, bottom: 3400, light: L, lit: q('#E8AE78'), lit2: q('#D99A68'), shade: q('#A8694F'), shade2: q('#955A49'), rs: 210, cy: 600, t: lt,
      ripples: e.k > 0.32 && { d0: 24, d1: 460, rows: 9, flat: 0.45, flatY: 1420, speed: -9, col: q('#B4714B'), a: 0.5, colLit: q('#FBD7A8'), aLit: 0.5, thick: 5.5, amp: 6, len: 300, seed: 9, persp: 1.3, x0: e.v0, x1: Math.min(e.v1, 330) },
      shRipples: e.k > 0.32 && { d0: 34, d1: 560, rows: 9, flat: 0.4, flatY: 1480, speed: -8, col: q('#7C4839'), a: 0.4, thick: 5.5, amp: 7, len: 360, seed: 23, persp: 1.3, x0: Math.max(e.v0, 0), x1: e.v1 },
      rim: { col: q('#FBD9AC'), w: 5.5, ph: 0.4, x0: e.x0, x1: e.x1 } });
    if (e.k > 0.3) {
      tf([[70, 40, 1.2, 41], [330, 30, 1.0, 43], [505, 70, 1.35, 45, 11], [760, 40, 1.1, 47], [905, 120, 1.4, 49, 11], [180, 190, 1.5, 51, 11], [1080, 20, 1.2, 53], [-90, 60, 1.3, 55]], H1, 0.58, T1);
      Z.pebbles(ctx, { x: 640, y: H1(640) + 78, s: 1.25, light: L, seed: 4, col: q('#C99470'), colSh: q('#7E4F3D') });
      K.sandVeil(ctx, { prof: x => H1(x) + 6, x0: e.v0 - 100, x1: e.v1 + 100, t: lt, k: 0.9, wind: -1, n: 34 + Math.round(12 * dk), h: 50 + 14 * dk, col: q('#FFE2B8'), a: 0.5 + 0.2 * dk, speed: 270, seed: 31, thK: 1.4, lenK: 1.1 });
    }
  });
  // sağ ön yamaç: güneşli
  nearAt(ctx, cam, 0.41, 0, e => {
    const q = c => tone(c, e.dc, 0.41, t);
    Z.hump(ctx, { prof: H2, peak: 1470, x0: e.x0, x1: e.x1, bottom: 3600, light: L, lit: q('#EFB47C'), lit2: q('#DD9A66'), shade: q('#A8694F'), rs: 220, t: lt,
      ripples: e.k > 0.32 && { d0: 26, d1: 560, rows: 11, flat: 0.5, flatY: 1640, speed: -11, col: q('#B4714B'), a: 0.55, colLit: q('#FFDFB0'), aLit: 0.55, thick: 6.5, amp: 7, len: 360, seed: 19, persp: 1.3, x0: e.v0, x1: e.v1 },
      rim: { col: q('#FFE2B6'), w: 6.5, ph: 1.4, x0: e.x0, x1: e.x1 } });
    if (e.k > 0.3) {
      Z.agave(ctx, { x: 1010, y: H2(1010) + 66, s: 1.6, t: lt, light: L, seed: 2, col: tone(mix('#4C7A5E', '#7A7656', dr), e.dc, 0.41, t), colLit: tone(mix('#A3C48C', '#C8BC8A', dr), e.dc, 0.41, t) });
      tf([[820, 40, 1.3, 61, 11], [640, 60, 1.25, 63], [1160, 60, 1.5, 65, 12], [880, 230, 1.8, 67, 12], [470, 40, 1.3, 69]], H2, 0.41, T1);
      K.sandVeil(ctx, { prof: x => H2(x) + 6, x0: e.v0 - 100, x1: e.v1 + 100, t: lt + 1, k: 0.9, wind: -1, n: 30 + Math.round(12 * dk), h: 60 + 20 * dk, col: q('#FFE2B8'), a: 0.5 + 0.2 * dk, speed: 300, seed: 35, thK: 1.6, lenK: 1.2 });
    }
  });
  nearAt(ctx, cam, 0.31, 0, e => { if (e.k > 0.3) tf([[-520, 10, 2.9, 27, 14], [-240, 6, 2.7, 23, 14], [40, 0, 2.9, 11, 15], [250, 26, 2.0, 29, 11], [470, 20, 2.5, 21, 13], [760, 12, 2.6, 17, 13], [1150, 20, 2.4, 19, 12], [1420, 0, 3.0, 25, 15]], () => V.y + 1430 / e.k, 0.31, T2); });
  // geri çekilmede açılan yakın ova: ışıklı uzak kum → izleyiciye yaklaştıkça toz gölgesinde koyulaşan zemin (kıvrık üst kenar, kıvrık gölge sınırı)
  if (0.3 + cam.c > 0.12) {
    const D0 = 0.3, dc = D0 + cam.c, s = 1 / dc, edge = x => { const X = cam.xc + (x - V.x) * dc; return V.y + (hcAt(D0) + 30 - 46 * Math.sin(X * 0.0016 + 0.7) - 22 * Math.sin(X * 0.0043 + 2)) * s; };
    const y0 = V.y + hcAt(D0) * s; if (y0 < 2000) {
      const g = ctx.createLinearGradient(0, y0, 0, 1930);
      for (let i = 0; i <= 14; i++) { const y = lerp(y0, 1930, (i / 14) ** 1.4), o = y - V.y, d = (HC + 30 - o * cam.c) / (o + 100) ; g.addColorStop(clamp((y - y0) / (1930 - y0)), groundCol(Math.min(D0, d), Math.min(D0, d) + cam.c, t)); }
      ctx.fillStyle = g; ctx.fill(Z.body(edge, -30, 1110, 1960));
      for (let i = 0; i < 44; i++) { // zemine yapışık rüzgâr dalgacıkları (perspektifle incelir)
        const d = 0.2 - 5.4 * hash(i * 2.3 + 0.4), dc = d + cam.c; if (dc < 0.25 || dc > 5.5) continue; const X = cam.xc + (hash(i * 5.9 + 1) * 2.4 - 1.2) * 700 * Math.max(1, dc), [x, y, s] = P(cam, X, d), len = (260 + 260 * hash(i * 3.3)) * s;
        if (y > 1960 || x + len < 0 || x - len > 1080) continue; const c0 = groundCol(d, dc, t);
        Z.taper(ctx, x - len / 2, len, (xx, u) => y + Math.sin(u * 5 + i) * 7 * s, 5 * s, 0.4, rgba(mix(c0, '#4A2C30', 0.55), 0.34));
        Z.taper(ctx, x - len / 2, len, (xx, u) => y - 5 * s + Math.sin(u * 5 + i) * 7 * s, 2 * s, 0.4, rgba(mix(c0, '#F3C79A', 0.5), 0.3)); }
    }
  }
}
// yakın ovanın rengi: d azaldıkça (izleyiciye) koyu mor-kahve toz gölgesi
function groundCol(d, dc, t) { const k = ss((0.5 - d) / 0.62); return tone(mix('#C4906C', '#4A2B30', k), Math.max(0.1, dc), 0.42, t); }
// bir ön sıranın çevresindeki kum kabarıkları: sıra yere otursun, zemin düz levha gibi durmasın
function rowMounds(ctx, cam, t, lt, row) {
  const d = row.df - 0.1, dc = d + cam.c; if (dc < 0.2 || row.df > 0 || row.df < -4) return; const s = 1 / dc, hc = hcAt(d), off = X0 + (row.st ? 0 : PX / 2), col = groundCol(d, dc, t), yk = C.ss((dc - 0.5) / 0.6) /* kameraya çok yakınken (kareden kareye ~200 px kayarken) belirmez, uzaklaştıkça belirginleşir: altta kırpışma olmaz */, hi = mix(col, tone('#E0A87C', dc, 0.42, t), (row.df < -3 ? 0.1 : 0.26) * yk), lo = mix(col, '#4A2E34', (row.df < -3 ? 0.05 : 0.1) * yk); if (yk <= 0.01) return;
  const its = []; for (let i = -6; i <= 6; i++) { const r1 = hash(i * 3.1 + row.df), r2 = hash(i * 5.7 + row.df * 2); its.push({ x: off + i * PX + (r1 - 0.5) * 260, h: 46 + 50 * r2, w: 300 + 160 * r1, a: 0.8 + 0.7 * r2, rs: 0.5 }); }
  const x0 = cam.xc + (-30 - V.x) * dc, x1 = cam.xc + (1110 - V.x) * dc;
  ctx.save(); ctx.translate(V.x - cam.xc * s, V.y); ctx.scale(s, s);
  for (const m of its) { if (m.x + m.w * 2 < x0 || m.x - m.w * 2 > x1) continue;
    const f = x => hc + 26 - m.h * G.bumpAt(m, x) + 14 * Math.abs(x - m.x) / m.w, p = new Path2D(), q = new Path2D(), n = 18, a = m.x - m.w * 1.7, b = m.x + m.w * 1.7;
    p.moveTo(a, f(a)); for (let i = 1; i <= n; i++) { const x = lerp(a, b, i / n); p.lineTo(x, f(x)); } p.quadraticCurveTo(m.x, hc + 96, a, f(a)); p.closePath(); ctx.fillStyle = hi; ctx.fill(p);
    q.moveTo(m.x, f(m.x)); for (let i = 1; i <= n; i++) { const x = lerp(m.x, b, i / n); q.lineTo(x, f(x)); } q.quadraticCurveTo(m.x + m.w * 0.6, hc + 84, m.x - m.w * 0.42, hc + 58); q.quadraticCurveTo(m.x - m.w * 0.12, hc - m.h * 0.1, m.x, f(m.x)); q.closePath(); ctx.fillStyle = lo; ctx.fill(q); }
  ctx.restore();
}
// geri çekilmenin sonunda en önde kalanlar: çapraz iki yamaç, solda yakın yıkık duvar, sağda kuru ağaç (yazı kutusunun dışında) — "hadsiz"
const E1 = Z.spline([[-900, 1660], [-160, 1650], [140, 1622], [430, 1560], [700, 1468], [920, 1380], [1130, 1312], [1380, 1280], [2100, 1360]]);
const E2 = Z.spline([[-900, 1500], [-260, 1470], [0, 1520], [200, 1602], [460, 1712], [760, 1812], [1120, 1896], [2000, 1990]]);
function endGround(ctx, cam, t, lt) {
  const endK = (D, t0, w, k0) => { const u = Math.max(0, t - t0) * w, k = Math.exp(Math.log(k0) * (1 + u) * Math.exp(-u)); return { c: D / k - (D - C_END), xc: cam.xc }; };
  if (t < T.pull) return; const tq = (d, c) => mix(tone(c, 0.4, 0.42, t), hazeCol(t), 0.02);
  nearAt(ctx, endK(1.3, 82.85, 3.7, 3.4), 1.3 - C_END, C_END, e => {
    const q = c => tq(1.3, c);
    Z.hump(ctx, { prof: E1, peak: 1380, x0: e.x0, x1: e.x1, bottom: 3200, light: L, lit: q('#B27A5C'), lit2: q('#95604E'), shade: q('#6C4442'), rs: 200, t: lt,
      ripples: { d0: 28, d1: 520, rows: 10, flat: 0.45, flatY: 1560, speed: -9, col: q('#7A4A40'), a: 0.5, colLit: q('#D8A27C'), aLit: 0.4, thick: 5.5, amp: 7, len: 340, seed: 9, persp: 1.3, x0: e.v0, x1: e.v1 },
      rim: { col: q('#EDBE92'), w: 5.5, ph: 0.6, x0: e.x0, x1: e.x1 } });
    G.dryBranch(ctx, { x: 965, y: E1(965) + 70, s: 1.75, h: 74, ang: 0.02, w: 13, seed: 21, depth: 6, t: lt, light: L, col: q('#3C2628'), lit: q('#A87C62'), shadow: q('#4A2E30') });
    for (const [x, dy, s, sd] of [[760, 40, 1.2, 71], [560, 60, 1.35, 73], [1070, 150, 1.6, 75]]) Z.tuft(ctx, { x, y: E1(x) + dy, s, t: lt + sd * 0.2, light: L, seed: sd, n: 10, h: 62, col: q('#5E4836'), colLit: q('#C09A66'), sway: 1.7 });
    Z.pebbles(ctx, { x: 668, y: E1(668) + 120, s: 1.2, light: L, seed: 4, col: q('#A97C66'), colSh: q('#5E3C38') });
    K.sandVeil(ctx, { prof: x => E1(x) + 6, x0: e.v0 - 100, x1: e.v1 + 100, t: lt, k: 0.85, wind: -1, n: 30, h: 44, col: q('#EBC097'), a: 0.42, speed: 280, seed: 31, thK: 1.5, lenK: 1.1 });
  });
  nearAt(ctx, endK(1.02, 82.95, 3.7, 3.4), 1.02 - C_END, C_END, e => {
    const q = c => tq(1.02, c);
    G.ruinWall(ctx, { x: -40, y: E2(80) + 46, s: 1.0, w: 372, tilt: 0.04, light: L, col: q('#8A5D50'), colSh: q('#5E3C3A'), cap: q('#D9AA82'), joint: q('#54333A'), steps: [[-120, 204], [8, 236], [54, 272], [118, 262], [140, 204], [206, 196], [222, 128], [286, 116], [304, 58], [346, 30]] });
    Z.hump(ctx, { prof: E2, peak: -260, x0: e.x0, x1: e.x1, bottom: 3200, light: L, lit: q('#8A5B4C'), shade: q('#5C3B3D'), shade2: q('#452B31'), rs: 180, t: lt,
      shRipples: { d0: 34, d1: 460, rows: 8, flat: 0.4, flatY: 1760, speed: -9, col: q('#3C252B'), a: 0.45, thick: 6, amp: 7, len: 360, seed: 23, persp: 1.3, x0: e.v0, x1: e.v1 },
      rim: { col: q('#D9A680'), w: 6, ph: 1.6, x0: e.x0, x1: e.x1 } });
    for (const [x, y, w] of [[352, 34, 58], [410, 52, 34], [296, 70, 30]]) Z.pebbles(ctx, { x, y: E2(x) + y, s: w / 34, n: 1, light: L, seed: x, col: q('#A07460'), colSh: q('#4E3032') });
    for (const [x, dy, s, sd, n] of [[500, 40, 1.5, 81, 11], [120, 150, 2.0, 83, 13], [820, 60, 1.6, 85, 11]]) Z.tuft(ctx, { x, y: E2(x) + dy, s, t: lt + sd * 0.2, light: L, seed: sd, n, h: 62, col: q('#4A352C'), colLit: q('#B08A58'), sway: 1.8 });
  });
  nearAt(ctx, endK(0.8, 83.05, 3.7, 3.0), 0.8 - C_END, C_END, e => {
    const q = c => tq(0.8, c);
    for (const [x, s, n, sd] of [[1040, 3.0, 15, 91], [330, 2.1, 11, 93], [-30, 2.6, 13, 95]]) Z.tuft(ctx, { x, y: 1955, s, t: lt + sd * 0.3, light: L, seed: sd, n, h: 112, spread: 74, col: q('#35231F'), colLit: q('#A57F50'), sway: 1.9, shadow: false });
  });
}

// ---------- ÇİZİM ----------
function draw(ctx, t, lt) {
  const cam = camAt(t);
  ctx.save(); ctx.fillStyle = '#F2D9B8'; ctx.fillRect(0, 0, C.W, C.H); ctx.restore();
  sky(ctx, t, lt, cam);
  farGround(ctx, cam, t);
  farLand(ctx, t, lt, cam);
  plain(ctx, t, lt, cam);
  // parseller: uzaktan yakına
  const figO = { dir: 1, light: L, breathe: lt, headTilt: 0.1, bow: 0.04 };
  for (const row of ROWS) {
    const df = row.df; if (df + PD + cam.c < 0.06) continue;
    const sRow = 1 / Math.max(0.05, df + cam.c);
    const span = (1300 / sRow) + WX;              // ekranı kaplayan yanal aralık
    const off = X0 + (row.st ? PX / 2 : 0);
    const iMin = Math.floor((cam.xc - span / 2 - off) / PX) - 1, iMax = Math.ceil((cam.xc + span / 2 - off) / PX) + 1;
    const list = []; for (let i = iMin; i <= iMax; i++) list.push(i);
    list.sort((a, b) => Math.abs(plotOf(b, row).xc - cam.xc) - Math.abs(plotOf(a, row).xc - cam.xc));
    rowMounds(ctx, cam, t, lt, row);
    for (const i of list) {
      const pl = plotOf(i, row), own = !!row.own && i === 0;
      drawPlot(ctx, cam, t, lt, pl, own, own ? (pp) => drawTraveler(ctx, cam, t, lt, pp, figO) : null);
    }
    // kendi bahçesinin önündeki set, güneşli kum ve yakın zemin: kendi satırıyla ön satırlar arasında (derinlik sırası)
    if (row.own) foreGround(ctx, cam, t, lt);
  }
  endGround(ctx, cam, t, lt);   // en öndeki yıkıntı ve yamaçlar kendi yolunda, 82.9'dan itibaren alttan yumuşakça yükselir (endK)
  // rüzgâr dalgası: sağdan sola geçen sıcak toz perdesi
  windWave(ctx, cam, t, lt);
  // rüzgârdan sonra havada asılı kalan toz şeritleri (bahçenin üstünde, bandın üstünde; yavaş sola sürüklenir)
  const dk2 = dustK(t) * (1 - ss(C.prog(t, T.pull, 0.6)));
  // (yolcunun ve ağacın önünden geçip gövdeyi şerit gibi kesmesin: yalnız ufkun üstünde ve ufuk hizasında)
  if (dk2 > 0.01) { ctx.save(); ctx.beginPath(); ctx.rect(-50, 0, 1180, 600); ctx.clip();
    K.fog(ctx, { y: 420, h: 200, col: '#EBC9A0', a: 0.42 * dk2, t: lt, speed: 42, dir: -1, n: 9, seed: 41, x0: -300, x1: 1400, wa: 1.2, len: 520, base: false });
    ctx.restore(); }
  // genel toz örtüsü (rüzgârdan sonra; çok hafif)
  const dk = dustK(t); if (dk > 0) { ctx.fillStyle = rgba('#E2B88C', 0.08 * dk); ctx.fillRect(0, 0, C.W, C.H); }
}
function drawTraveler(ctx, cam, t, lt, pp, base) {
  const [x, y, s, dc] = pp; const dw = 1.25;
  const fs = FIGP.s * s;
  const w = wind(t, x);
  const hz = hazeAmt(dc, dw, t);
  const o = Object.assign({}, base, { x, y: y + 2 * s, s: fs, haze: [hazeCol(t), hz * 0.6 + 0.04], headTilt: 0.1 + 0.12 * ss(C.prog(t, T.wave - 0.1, 0.4)) * (1 - 0.4 * ss(C.prog(t, T.wave + 1.2, 1))) + 0.08 * ss(C.prog(t, T.wall + 0.3, 0.8)), bow: 0.04 + 0.05 * ss(C.prog(t, T.wall + 0.3, 0.8)) });
  // gölgesi (sağa-öne)
  ctx.save(); ctx.fillStyle = rgba(tone(mix(COL.lawnSh, COL.dryLawnSh, dryK(t)), dc, dw, t), 0.85); ctx.beginPath(); ctx.ellipse(x + 46 * fs, y + 4 * fs, 70 * fs, 9 * fs, 0, 0, TAU); ctx.fill(); ctx.restore();
  // göğüs sıcaklığı: S10 ile aynı (figure.js chestWarm; yakın koldan önce, gövdeye kırpılı)
  const hk = (1 - 0.62 * ss(C.prog(t, T.wall, 0.8))) * G.heartPulse(lt);
  o.heart = 0.86 * hk * (1 - hz * 0.45);
  F.seated(ctx, o);
  void w;
}
let _waveC = null;
function windWave(ctx, cam, t, lt) {
  const u = t - T.wave; if (u < -0.05 || u > 1.5) return;
  // mana bandına (1075–1345) girmez: dalga bahçenin ve alt ön zeminin üstünden geçer (set yüzü rüzgârı keser).
  // Perde ayrı tuvalde çizilir, sonra dikey yumuşak bir maskeyle (bant çevresinde kenarsız sönerek) aktarılır.
  // perde yarım çözünürlüklü ayrı tuvalde çizilir (toz/kum tülü yumuşak; kare süresi ≤150 ms için), sonra 2× büyütülerek aktarılır
  if (!_waveC) _waveC = C.createCanvas(C.W / 2, C.H / 2);
  const f = waveFront(t);
  // yalnız perdenin kapladığı dikdörtgende çalış (kare süresi): x ≥ cephe−120, y ≥ ufuk−200
  const rx = Math.max(0, Math.floor(f - 130)), ry = V.y - 200; if (rx >= C.W) return;
  const rw = C.W - rx, rh = C.H - ry;
  const w = _waveC.getContext('2d'); w.setTransform(0.5, 0, 0, 0.5, 0, 0); w.globalCompositeOperation = 'source-over'; w.clearRect(rx, ry, rw, rh);
  const env = clamp(u / 0.12) * (1 - ss((u - 0.75) / 0.75));
  // cephenin arkasında (sağında) sıcak toz perdesi: yarı saydam degrade + savrulan kum iplikleri
  const g = w.createLinearGradient(f - 120, 0, f + 1000, 0);
  g.addColorStop(0, rgba('#E9C192', 0)); g.addColorStop(0.42, rgba('#E9C192', 0.3 * env)); g.addColorStop(1, rgba('#E2B486', 0.12 * env));
  w.fillStyle = g; w.fillRect(Math.max(0, f - 120), V.y - 200, 1600, 1600);
  K.sandVeil(w, { y: 880, x0: f - 100, x1: f + 1200, t: lt, k: env, wind: -1, n: 70, h: 300, col: '#F6DDB8', a: 0.75, speed: 1500, seed: 31, thK: 2.6, lenK: 2.4 });
  K.sandVeil(w, { y: 1720, x0: f - 100, x1: f + 1200, t: lt + 3, k: env * 0.8, wind: -1, n: 40, h: 260, col: '#F6DDB8', a: 0.6, speed: 1700, seed: 37, thK: 3, lenK: 2.6 });
  // dikey maske: bant (1075–1345) boyunca sıfır, kenarlarda 70 px'lik yumuşak geçiş
  w.globalCompositeOperation = 'destination-in';
  const m = w.createLinearGradient(0, 0, 0, C.H);
  const st = (y, a) => m.addColorStop(clamp(y / C.H), rgba('#000000', a));
  st(0, 1); st(985, 1); st(1062, 0); st(1380, 0); st(1640, 0.7); st(1920, 0.85);
  w.fillStyle = m; w.fillRect(rx, ry, rw, rh);
  w.globalCompositeOperation = 'source-over';
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(_waveC, rx / 2, ry / 2, rw / 2, rh / 2, rx, ry, rw, rh); ctx.restore();
}
module.exports = { draw, camAt, events: [{ t: 74.85, k: 'cut' }, { t: 76.3, k: 'dust', sfx: 'wind' }, { t: 78.7, k: 'wave', sfx: 'sand' }, { t: 79.75, k: 'dry', sfx: 'none' }, { t: 80.8, k: 'wall', sfx: 'stone' }, { t: 82.0, k: 'camera', sfx: 'whoosh' }] };
